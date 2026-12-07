"""Bounded complete-claim context with owner-attached citations and dependencies.

Lexical candidate matching does not evaluate legal/scientific applicability.
Units are packed atomically. No condition, evidence span or required reference
is removed to make an actionable-looking fragment fit a token budget.
"""

import asyncio
from dataclasses import dataclass
import copy
import hashlib
import inspect
import json
import re
from time import perf_counter

from src.retrieval.context_assembler import ContextResult, count_utf8_bound
from src.storage.claim_store import digest


@dataclass(frozen=True)
class ClaimContext(ContextResult):
    """Keep serialized input plus exact units/omissions for checkpointed audit."""

    units: tuple[dict, ...]
    omissions: tuple[dict, ...]
    claim_ids: tuple[str, ...]
    partial_bundles: tuple[str, ...]

    @classmethod
    def restore(cls, data):
        """Restore JSON arrays as tuples; verify the text matches the archived units."""
        data = copy.deepcopy(data)
        for name in ('units', 'omissions', 'claim_ids', 'partial_bundles', 'entity_ids', 'triple_ids', 'seed_ids'):
            data[name] = tuple(data[name])
        result = cls(**data)
        if result.claim_ids != tuple(i['id'] for u in result.units for i in u['claims']):
            raise ValueError('archived context claim IDs differ from its units')
        if result.text and json.loads(result.text)['units'] != list(result.units):
            raise ValueError('archived context text differs from its units')
        if not result.text and result.units:
            raise ValueError('empty context cannot contain included claims')
        return result


def compact(value):
    """Omit only empty/default fields; preserve every nonempty qualifier and owner."""
    if isinstance(value, dict):
        parts = {key: compact(item) for key, item in value.items()}
        return {key: item for key, item in parts.items() if item is not None and item != [] and item != {}}
    if isinstance(value, list):
        return [compact(item) for item in value]
    return value


def serialize(units, omissions, limited):
    """Count the complete escaped JSON block, including caveats and omission counts."""
    reasons = {}
    for item in omissions:
        reasons[item['reason']] = reasons.get(item['reason'], 0) + 1
    envelope = dict(kind='qualified_source_assertions', applicability='not_evaluated',
        units=units, omitted_units=len(omissions), omission_reasons=reasons, candidate_limit_reached=limited)
    return json.dumps(envelope, ensure_ascii=True, separators=(',', ':'), allow_nan=False).replace('<', '\\u003c').replace('>', '\\u003e')


class ClaimContextAssembler:
    """Borrow ClaimMemory; readonly assembly and transactional usage are separate."""

    def __init__(self, memory, *, token_budget=1000, max_candidates=64, token_counter=None):
        """Use a local trusted counter or a conservative UTF-8 byte-level BPE bound."""
        if type(token_budget) is not int or not 1 <= token_budget <= 1_000_000:
            raise ValueError('token_budget must be an integer in 1..1000000')
        if type(max_candidates) is not int or not 1 <= max_candidates <= 256:
            raise ValueError('max_candidates must be an integer in 1..256')
        if token_counter is not None and (not callable(token_counter) or inspect.iscoroutinefunction(token_counter)):
            raise ValueError('token_counter must be synchronous and callable')
        self.memory, self.database = memory, memory.database
        self.token_budget, self.max_candidates = token_budget, max_candidates
        self.counter = count_utf8_bound if token_counter is None else token_counter
        self.method = 'utf8_upper_bound' if token_counter is None else 'model_tokens'

    def _count(self, text):
        """Reject invalid model counter results rather than undercounting silently."""
        count = self.counter(text)
        if inspect.iscoroutine(count):
            count.close()
        if type(count) is not int or count < 0 or (text and count == 0):
            raise ValueError('token counter must return a positive integer for nonempty text')
        return count

    def _candidates(self, connection, query):
        """Search subject/property/qualifier/source text with escaped literal terms."""
        if not isinstance(query, str) or len(query) > 512:
            raise ValueError('query must be a string of at most 512 characters')
        terms = list(dict.fromkeys(re.findall(r'[^\W_]+', query.casefold(), re.UNICODE)))[:12]
        if not terms:
            return [], False
        expression = ' OR '.join('"' + t + '"*' for t in terms)
        rows = connection.execute('SELECT f.claim_id FROM q_claim_search f JOIN q_memory m ON m.claim_id=f.claim_id '
            "WHERE q_claim_search MATCH ? AND m.status='ACTIVE' ORDER BY bm25(q_claim_search,0,5,4,2,1),f.claim_id LIMIT ?",
            (expression, self.max_candidates + 1)).fetchall()
        return [r[0] for r in rows[:self.max_candidates]], len(rows) > self.max_candidates

    def _references(self, value, citation):
        """Attach verified target excerpts to their exact reference owner or mark unknown."""
        if isinstance(value, dict):
            for ref in value.get('references', []):
                target = ref['target']
                ref['resolution'] = 'unresolved'
                target['passage_id'] = None
                if (citation['kind'] != 'document' or target['document_id'] != citation['document_id']
                        or target['edition'] != citation['edition']):
                    continue
                with self.database.connection() as connection:
                    matches = connection.execute('SELECT p.id,p.start,p.end,s.content,s.content_sha256 FROM q_passages p '
                        'JOIN q_sources s ON s.id=p.source_id WHERE p.source_id=? AND p.section=?',
                        (citation['source_id'], target['section'])).fetchall()
                if len(matches) != 1:
                    continue
                row = matches[0]
                if (hashlib.sha256(row['content'].encode()).hexdigest() != row['content_sha256']
                        or not 0 <= row['start'] < row['end'] <= len(row['content'])):
                    continue
                target['passage_id'] = row['id']
                ref['resolution'] = 'verified_passage'
                ref['evidence'] = dict(start=row['start'], end=row['end'], quote=row['content'][row['start']:row['end']])
            for key, item in value.items():
                if key not in ('references', 'target'):
                    self._references(item, citation)
        elif isinstance(value, list):
            for item in value:
                self._references(item, citation)

    @staticmethod
    def _unresolved(value):
        """Report missing referenced evidence without deleting its conditional branch."""
        if isinstance(value, dict):
            return any(r['resolution'] != 'verified_passage' for r in value.get('references', [])) or any(
                ClaimContextAssembler._unresolved(item) for item in value.values())
        return isinstance(value, list) and any(ClaimContextAssembler._unresolved(item) for item in value)

    def _claim(self, claim_id, *, assertion=None):
        """Return an entire supported assertion and citation; never just its SPO."""
        if self.memory.state(claim_id)['status'] != 'ACTIVE':
            return None
        support = self.memory.support(claim_id, assertion=assertion)
        if support is None:
            return None
        self._references(support['claim'], support['citation'])
        with self.database.connection() as connection:
            conflicts = [dict(id=r[0], status=r[1]) for r in connection.execute(
                'SELECT m.claim_id,m.status FROM q_conflicts c JOIN q_memory m ON m.claim_id='
                'CASE WHEN c.left_id=? THEN c.right_id ELSE c.left_id END '
                "WHERE (c.left_id=? OR c.right_id=?) AND m.status IN ('ACTIVE','PRUNED') ORDER BY m.claim_id",
                (claim_id, claim_id, claim_id))]
        return compact(dict(id=claim_id, assertion=list(support['assertion']), claim=support['claim'],
            citation=support['citation'], source_applicability=support['source_applicability'] or {'known': False},
            reference_evidence_complete=not self._unresolved(support['claim']), possible_conflicts=conflicts))

    def _unit(self, selected, *, allow_partial=False, assertions=None):
        """Expand declared dependencies; unavailable components are an explicit omission."""
        bundle_id, members = self.memory.members(selected)
        requested = (selected,) if allow_partial else members
        claims, missing = [], []
        for claim_id in requested:
            key = None if assertions is None else assertions.get(claim_id)
            claim = self._claim(claim_id, assertion=key)
            if claim is None:
                missing.append(dict(id=claim_id, status=self.memory.state(claim_id)['status'], reason='inactive_or_unsupported'))
            else:
                claims.append(claim)
        if missing:
            return None, dict(bundle_id=bundle_id, claim_ids=list(requested), reason='incomplete_evidence', missing=missing)
        partial = bool(bundle_id and set(requested) != set(members))
        return dict(bundle_id=bundle_id, bundle_members=list(members), bundle_complete=not partial,
                    claims=claims), None

    def assemble(self, query='', *, claim_ids=None, allow_partial_bundles=False):
        """Read one snapshot and pack complete units, with explicit budget/coverage loss."""
        if type(allow_partial_bundles) is not bool:
            raise ValueError('allow_partial_bundles must be boolean')
        started = perf_counter()
        with self.database.connection() as connection:
            if claim_ids is None:
                seeds, limited = self._candidates(connection, query)
            else:
                if not isinstance(claim_ids, (tuple, list)) or len(claim_ids) > self.max_candidates:
                    raise ValueError('explicit claim IDs exceed candidate bounds')
                if any(not isinstance(i, str) or not i.strip() or len(i) > 256 for i in claim_ids):
                    raise ValueError('claim IDs must be bounded nonblank strings')
                seeds, limited = list(dict.fromkeys(claim_ids)), False
            units, omissions, seen = [], [], set()
            for claim_id in seeds:
                try:
                    bundle_id, members = self.memory.members(claim_id)
                    key = claim_id if allow_partial_bundles else bundle_id or claim_id
                    if key in seen:
                        continue
                    seen.add(key)
                    unit, omission = self._unit(claim_id, allow_partial=allow_partial_bundles)
                except KeyError:
                    unit, omission = None, dict(claim_ids=[claim_id], reason='unknown_claim')
                if omission is not None:
                    omissions.append(omission)
                else:
                    units.append(unit)
            # Reserve all possible omission metadata before selecting any unit.
            # If a count digit grows, the final checked envelope still fits.
            all_units = units
            # Prefer all units when the actual complete envelope already fits.
            fits_all = self._count(serialize(all_units, omissions, limited)) <= self.token_budget
            units = list(all_units) if fits_all else []
            reserve = omissions + [dict(claim_ids=[c['id'] for c in u['claims']], reason='budget') for u in all_units]
            for unit in ([] if fits_all else all_units):
                if self._count(serialize(units + [unit], reserve, limited)) <= self.token_budget:
                    units.append(unit)
                else:
                    omissions.append(dict(bundle_id=unit['bundle_id'], claim_ids=[c['id'] for c in unit['claims']], reason='budget'))
            text = serialize(units, omissions, limited)
            if self._count(text) > self.token_budget:
                # No assertion is exposed without the header/caveats fitting too.
                for unit in units:
                    omissions.append(dict(claim_ids=[c['id'] for c in unit['claims']], reason='budget'))
                units, text = [], ''
            ids = tuple(c['id'] for unit in units for c in unit['claims'])
            partial = tuple(dict.fromkeys(u['bundle_id'] for u in units if not u['bundle_complete']))
            return ClaimContext(text, 'json', 0 if not text else self._count(text), self.token_budget, self.method,
                (), (), (), 'qualified_lexical' if claim_ids is None else 'qualified_explicit',
                sum(len(o.get('claim_ids', [])) for o in omissions), 0, limited, (perf_counter() - started) * 1000,
                tuple(units), tuple(omissions), ids, partial)

    async def assemble_async(self, query='', **kwargs):
        """Offload readonly SQLite/context work without starting network/model tasks."""
        return await asyncio.to_thread(self.assemble, query, **kwargs)

    def mark_used(self, context, *, turn, now=None):
        """Revalidate the exact delivered units and commit only their usage counters.

        Called within the checkpoint transaction. Changed support, lifecycle,
        dependencies or conflicts invalidate a cached draft rather than silently
        marking a different context used. Unused/omitted claims receive no credit.
        """
        if not isinstance(context, ClaimContext) or context.budget_limit != self.token_budget:
            raise ValueError('qualified context/configuration mismatch')
        if context.text and (self._count(context.text) != context.budget_used or context.budget_used > self.token_budget):
            raise ValueError('qualified context budget mismatch')
        with self.database.transaction() as connection:
            self.memory.advance(connection, turn)
            for old in context.units:
                assertion_keys = {c['id']: c['assertion'] for c in old['claims']}
                unit, missing = self._unit(old['claims'][0]['id'], allow_partial=not old['bundle_complete'], assertions=assertion_keys)
                if missing or digest(unit) != digest(old):
                    raise ValueError('qualified context changed; saved role result requires explicit review')
            for claim_id in dict.fromkeys(context.claim_ids):
                connection.execute('UPDATE q_memory SET last_access_turn=?,access_count=access_count+1 WHERE claim_id=?', (turn, claim_id))
