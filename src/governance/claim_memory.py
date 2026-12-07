"""Whole-claim lifecycle, explicit replacement and conservative historical recovery.

All mutations are atomic/idempotent. Neither arrival time nor a placeholder can
supersede a claim. Archives are retained; active-memory policy is separate.
"""

import copy
import hashlib
import json
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from src.extraction.claim_ingestion import ClaimIngestor, SourceSnapshot
from src.storage.claim_store import digest, encode


class MemoryPolicy(BaseModel):
    """Caller declares single-valued relations and logical-turn pruning thresholds."""

    model_config = ConfigDict(strict=True, frozen=True, extra='forbid')
    single_valued_relations: tuple[str, ...] = ()
    prune_after_turns: int = Field(default=50, ge=1, le=1_000_000)
    max_active_claims: int | None = Field(default=None, ge=1, le=1_000_000)


class ClaimMemory:
    """Borrow ClaimStore; explicitly enable a separate versioned memory namespace."""

    def __init__(self, store, *, policy=None):
        """Initialize memory/indexes without migrating the Stage 3 or legacy schemas."""
        self.store, self.database = store, store.database
        self.policy = MemoryPolicy() if policy is None else MemoryPolicy.model_validate(policy)
        self.configuration_hash = digest(dict(protocol='qualified-memory-v1', policy=self.policy.model_dump(mode='json')))
        with self.database.transaction() as connection:
            exists = connection.execute("SELECT 1 FROM sqlite_master WHERE name='q_memory_meta'").fetchone()
            if exists:
                rows = connection.execute('SELECT version FROM q_memory_meta').fetchall()
                if len(rows) != 1 or rows[0][0] != 1:
                    raise ValueError('unsupported qualified memory schema')
            else:
                for statement in Path(__file__).parents[1].joinpath('storage/claim_memory.sql').read_text().split(';'):
                    if statement.strip():
                        connection.execute(statement)
                for row in connection.execute('SELECT id,payload FROM q_claims').fetchall():
                    store.record_claim(connection, row['id'], json.loads(row['payload']))
                    store.index_claim(connection, row['id'])

    @staticmethod
    def _text(value, name, maximum=256):
        """Require explicit bounded audit identifiers/reasons without rewriting them."""
        if not isinstance(value, str) or not value.strip() or '\x00' in value or len(value) > maximum:
            raise ValueError(f'{name} must be nonblank and bounded')
        return value

    @staticmethod
    def _turn(turn):
        """Reject negative/nonintegral or boolean logical turns."""
        if type(turn) is not int or not 0 <= turn <= 1_000_000:
            raise ValueError('turn must be an integer in 0..1000000')
        return turn

    def state(self, claim_id):
        """Inspect a claim's lifecycle and usage without changing them."""
        with self.database.connection() as connection:
            row = connection.execute('SELECT * FROM q_memory WHERE claim_id=?', (claim_id,)).fetchone()
            if row is None:
                raise KeyError(claim_id)
            return dict(row)

    def members(self, claim_id):
        """Return an immutable declared bundle or the singleton claim."""
        with self.database.connection() as connection:
            row = connection.execute('SELECT bundle_id FROM q_bundle_members WHERE claim_id=?', (claim_id,)).fetchone()
            if row is None:
                return None, (claim_id,)
            ids = tuple(r[0] for r in connection.execute('SELECT claim_id FROM q_bundle_members WHERE bundle_id=? ORDER BY claim_id', (row[0],)))
            return row[0], ids

    def support(self, claim_id, *, assertion=None):
        """Find an intact admitted assertion with all its original evidence spans.

        Checks checksum, immutable request identity, complete structural identity,
        source authority and exact evidence links. No semantic truth is inferred.
        Corrupt/unsupported assertions are skipped; SQLite failures propagate.
        """
        saved = self.store.claim(claim_id)
        with self.database.connection() as connection:
            for item in saved['assertions']:
                key = (item['event_id'], item['ordinal'])
                if assertion is not None and key != tuple(assertion):
                    continue
                row = connection.execute('SELECT e.state,e.identity,e.request_hash,p.id AS passage_id,p.start,p.end,p.section,'
                    's.metadata,s.content,s.content_sha256 FROM q_events e JOIN q_passages p ON p.id=e.passage_id '
                    'JOIN q_sources s ON s.id=p.source_id WHERE e.id=?', (item['event_id'],)).fetchone()
                try:
                    if row is None or row['state'] != 'COMMITTED':
                        continue
                    metadata = json.loads(row['metadata'])
                    metadata['local_reference_prefixes'] = tuple(metadata['local_reference_prefixes'])
                    source = SourceSnapshot(**metadata, content=row['content'])
                    if source.authority != 'reviewed' or hashlib.sha256(source.content.encode()).hexdigest() != row['content_sha256']:
                        continue
                    if item['reason'] != ('source_assertion' if source.kind == 'document' else 'agent_assertion'):
                        continue
                    if digest([source.model_dump(mode='json'), row['start'], row['end'], row['section'], json.loads(row['identity'])]) != row['request_hash']:
                        continue
                    record = item['candidate']
                    statement = record['candidate']
                    logical = dict(statement=ClaimIngestor._logical(statement), source_applicability=source.applicability)
                    if ClaimIngestor._has_unbound_reference(statement):
                        logical['unresolved_reference_source'] = source.source_id
                    if digest(logical) != claim_id or logical != saved['claim']:
                        continue
                    spans = [(e['start'], e['end']) for e in record['evidence']]
                    if spans != [(e['start'], e['end']) for e in statement['evidence']] or not spans:
                        continue
                    evidence = []
                    for part in record['evidence']:
                        start, end = row['start'] + part['start'], row['start'] + part['end']
                        if not row['start'] <= start < end <= row['end'] or source.content[start:end] != part['quote']:
                            raise ValueError('evidence mismatch')
                        if not connection.execute('SELECT 1 FROM q_evidence WHERE claim_id=? AND passage_id=? AND start=? AND end=? AND quote=?',
                            (claim_id, row['passage_id'], start, end, part['quote'])).fetchone():
                            raise ValueError('evidence link missing')
                        evidence.append(dict(start=start, end=end, quote=part['quote']))
                    citation = dict(source_id=source.source_id, document_id=source.document_id, edition=source.edition,
                        publisher=source.publisher, uri=source.uri, kind=source.kind, authority=source.authority,
                        content_sha256=row['content_sha256'], section=row['section'], evidence=evidence)
                    return dict(assertion=key, claim=copy.deepcopy(statement), citation=citation,
                                source_applicability=source.applicability)
                except (ValueError, TypeError, KeyError):
                    continue
        return None

    def event(self, event_id):
        """Read an idempotent governance outcome and its original request."""
        with self.database.connection() as connection:
            row = connection.execute('SELECT * FROM q_memory_events WHERE id=?', (event_id,)).fetchone()
            return None if row is None else dict(id=row['id'], sequence=row['sequence'], created_at=row['created_at'],
                request=json.loads(row['request']), result=json.loads(row['result']))

    def _change(self, event_id, action, parameters, apply):
        """Commit lifecycle changes and the replayable event in one transaction."""
        self._text(event_id, 'event_id')
        request = encode(dict(action=action, parameters=parameters, configuration=self.configuration_hash))
        with self.database.transaction() as connection:
            existing = connection.execute('SELECT request,result FROM q_memory_events WHERE id=?', (event_id,)).fetchone()
            if existing:
                if existing['request'] != request:
                    raise ValueError('governance event_id reused with different inputs/policy')
                return json.loads(existing['result'])
            result = apply(connection)
            connection.execute('INSERT INTO q_memory_events(id,request,result) VALUES(?,?,?)', (event_id, request, encode(result)))
            return result

    def declare_bundle(self, event_id, bundle_id, claim_ids, *, reason):
        """Declare an immutable nonoverlapping dependency group; never infer one."""
        self._text(bundle_id, 'bundle_id'); self._text(reason, 'reason', 512)
        if not isinstance(claim_ids, (tuple, list)) or not 2 <= len(claim_ids) <= 16 or len(set(claim_ids)) != len(claim_ids):
            raise ValueError('bundle needs 2..16 distinct claim IDs')
        for claim_id in claim_ids:
            self._text(claim_id, 'claim_id')
        ids = sorted(claim_ids)
        def apply(connection):
            """Persist a complete supported bundle or reject the declaration atomically."""
            existing = connection.execute('SELECT reason FROM q_bundles WHERE id=?', (bundle_id,)).fetchone()
            if existing:
                members = [r[0] for r in connection.execute('SELECT claim_id FROM q_bundle_members WHERE bundle_id=? ORDER BY claim_id', (bundle_id,))]
                if members != ids or existing[0] != reason:
                    raise ValueError('bundle definitions are immutable')
            else:
                for claim_id in ids:
                    if self.state(claim_id)['status'] != 'ACTIVE' or self.support(claim_id) is None:
                        raise ValueError('bundle members must be active and supported')
                    if self.members(claim_id)[0] is not None:
                        raise ValueError('overlapping bundles are not supported')
                connection.execute('INSERT INTO q_bundles VALUES(?,?)', (bundle_id, reason))
                connection.executemany('INSERT INTO q_bundle_members VALUES(?,?)', [(bundle_id, i) for i in ids])
            return dict(bundle_id=bundle_id, claim_ids=ids)
        return self._change(event_id, 'bundle', dict(bundle_id=bundle_id, claim_ids=ids, reason=reason), apply)

    def pin(self, event_id, claim_id, *, pinned=True, reason):
        """Protect the entire containing bundle from pruning via any pinned member."""
        if type(pinned) is not bool:
            raise ValueError('pinned must be boolean')
        self._text(reason, 'reason', 512)
        def apply(connection):
            """Change a retention pin without changing assertion validity."""
            self.state(claim_id)
            connection.execute('UPDATE q_memory SET pinned=? WHERE claim_id=?', (int(pinned), claim_id))
            return dict(claim_id=claim_id, pinned=pinned)
        return self._change(event_id, 'pin', dict(claim_id=claim_id, pinned=pinned, reason=reason), apply)

    def invalidate(self, event_id, claim_id, *, reason):
        """Mark a faulty assertion invalid without deleting evidence or reviving history."""
        self._text(reason, 'reason', 512)
        def apply(connection):
            """Keep invalidation distinct from supersession and retention pruning."""
            self.state(claim_id)
            connection.execute("UPDATE q_memory SET status='INVALIDATED' WHERE claim_id=?", (claim_id,))
            return dict(claim_id=claim_id, status='INVALIDATED')
        return self._change(event_id, 'invalidate', dict(claim_id=claim_id, reason=reason), apply)

    def _comparable(self, left, right):
        """Require exact qualifications/applicability and matching verified authority."""
        a, b = self.store.claim(left)['claim'], self.store.claim(right)['claim']
        def envelope(value):
            """Separate the changed value/polarity from all contextual qualifications."""
            result = copy.deepcopy(value)
            result['statement'].pop('object', None); result['statement'].pop('polarity', None)
            return result
        if envelope(a) != envelope(b):
            return False
        supports = [self.support(i) for i in (left, right)]
        if any(s is None for s in supports):
            return False
        fields = ('document_id', 'publisher', 'kind', 'authority')
        return tuple(supports[0]['citation'][f] for f in fields) == tuple(supports[1]['citation'][f] for f in fields)

    def _descendants(self, claim_id):
        """Bound lineage inspection; an overlong lineage cannot authorize recovery."""
        with self.database.connection() as connection:
            return tuple(r[0] for r in connection.execute('WITH RECURSIVE successors(id) AS '
                '(SELECT new_id FROM q_replacements WHERE old_id=? UNION '
                'SELECT r.new_id FROM q_replacements r JOIN successors s ON r.old_id=s.id) SELECT id FROM successors LIMIT 257', (claim_id,)))

    def supersede(self, event_id, old_id, new_id, *, reason):
        """Apply only an explicit caller decision about comparable supported assertions."""
        self._text(reason, 'reason', 512)
        def apply(connection):
            """Retain immutable replacement lineage; never choose by arrival/date alone."""
            if old_id == new_id or self.state(old_id)['status'] != 'ACTIVE' or self.state(new_id)['status'] != 'ACTIVE':
                raise ValueError('supersession requires two distinct active assertions')
            if self.members(old_id)[0] is not None or self.members(new_id)[0] is not None:
                raise ValueError('bundle member replacement requires a whole-bundle revision policy')
            relation = self.store.claim(old_id)['claim']['statement']['relation']
            if relation not in self.policy.single_valued_relations or not self._comparable(old_id, new_id):
                raise ValueError('replacement requires declared single-valued relation, matching scope and authority')
            descendants = self._descendants(new_id)
            if len(descendants) > 256 or old_id in descendants:
                raise ValueError('replacement lineage would cycle or exceed its bound')
            connection.execute("UPDATE q_memory SET status='SUPERSEDED' WHERE claim_id=?", (old_id,))
            connection.execute('INSERT OR IGNORE INTO q_replacements VALUES(?,?,?)', (old_id, new_id, event_id))
            return dict(old_id=old_id, new_id=new_id, status='SUPERSEDED')
        return self._change(event_id, 'supersede', dict(old_id=old_id, new_id=new_id, reason=reason), apply)

    def _recoverable(self, claim_id):
        """Reject invalid/unsupported claims and any still-valid later replacement."""
        state = self.state(claim_id)['status']
        if state not in ('ACTIVE', 'PRUNED', 'SUPERSEDED') or self.support(claim_id) is None:
            return False
        descendants = self._descendants(claim_id)
        return len(descendants) <= 256 and all(self.state(i)['status'] == 'INVALIDATED' for i in descendants)

    def recover(self, event_id, claim_id, *, reason):
        """Restore a whole eligible bundle; never resurrect an obsolete assertion."""
        self._text(reason, 'reason', 512)
        def apply(connection):
            """Recheck support and lineage for every dependency before changing any status."""
            bundle_id, members = self.members(claim_id)
            if not all(self._recoverable(i) for i in members):
                return dict(outcome='blocked', claim_ids=[], reason='invalid_unsupported_or_later_replacement')
            restored = [i for i in members if self.state(i)['status'] != 'ACTIVE']
            connection.executemany("UPDATE q_memory SET status='ACTIVE' WHERE claim_id=?", [(i,) for i in restored])
            return dict(outcome='recovered' if restored else 'already_active', claim_ids=restored, bundle_id=bundle_id)
        return self._change(event_id, 'recover', dict(claim_id=claim_id, reason=reason), apply)

    def recover_previous(self, event_id, invalid_id, *, reason):
        """Recover one unambiguous immediate predecessor only after explicit invalidation."""
        self._text(reason, 'reason', 512)
        def apply(connection):
            """Do not skip a newer eligible predecessor in favor of arbitrarily old memory."""
            if self.state(invalid_id)['status'] != 'INVALIDATED':
                raise ValueError('current assertion must first be explicitly invalidated')
            predecessors = [r[0] for r in connection.execute('SELECT old_id FROM q_replacements WHERE new_id=? ORDER BY old_id', (invalid_id,))]
            eligible = []
            for claim_id in predecessors:
                if self._comparable(claim_id, invalid_id) and all(self._recoverable(i) for i in self.members(claim_id)[1]):
                    eligible.append(claim_id)
            if len(eligible) != 1:
                return dict(outcome='ambiguous' if eligible else 'no_supported_predecessor', claim_ids=[])
            members = self.members(eligible[0])[1]
            restored = [i for i in members if self.state(i)['status'] != 'ACTIVE']
            connection.executemany("UPDATE q_memory SET status='ACTIVE' WHERE claim_id=?", [(i,) for i in restored])
            return dict(outcome='recovered', claim_ids=restored)
        return self._change(event_id, 'recover_previous', dict(invalid_id=invalid_id, reason=reason), apply)

    def advance(self, connection, turn):
        """Advance a monotonic logical memory clock inside the caller's transaction."""
        self._turn(turn)
        previous = connection.execute('SELECT turn FROM q_memory_meta').fetchone()[0]
        if turn < previous:
            raise ValueError('memory turn cannot go backwards')
        connection.execute('UPDATE q_memory_meta SET turn=?', (turn,))

    def prune(self, event_id, *, current_turn, limit=100):
        """Soft-prune stale whole units from one snapshot; keep pins and current usage.

        Optional capacity is a target, not a hard bound: pinned/current units and
        bounded batches may keep active memory over target. Archives never shrink.
        """
        self._turn(current_turn)
        if type(limit) is not int or not 1 <= limit <= 1000:
            raise ValueError('limit must be an integer in 1..1000')
        def apply(connection):
            """Choose units before changing states so a batch never cascades through itself."""
            self.advance(connection, current_turn)
            after_turn, after_id = connection.execute('SELECT prune_after_turn,prune_after_id FROM q_memory_meta').fetchone()
            rows = connection.execute("SELECT claim_id,last_access_turn FROM q_memory WHERE status='ACTIVE' "
                'AND (last_access_turn>? OR (last_access_turn=? AND claim_id>?)) '
                'ORDER BY last_access_turn,claim_id LIMIT ?', (after_turn, after_turn, after_id, limit)).fetchall()
            cursor = (rows[-1]['last_access_turn'], rows[-1]['claim_id']) if len(rows) == limit else (0, '')
            connection.execute('UPDATE q_memory_meta SET prune_after_turn=?,prune_after_id=?', cursor)
            active = connection.execute("SELECT count(*) FROM q_memory WHERE status='ACTIVE'").fetchone()[0]
            seen, prune_ids = set(), []
            for row in rows:
                _, members = self.members(row[0])
                if any(i in seen for i in members):
                    continue
                seen.update(members)
                states = [self.state(i) for i in members]
                if any(s['status'] != 'ACTIVE' or s['pinned'] for s in states):
                    continue
                last = max(s['last_access_turn'] for s in states)
                old = current_turn - last >= self.policy.prune_after_turns
                excess = self.policy.max_active_claims is not None and active - len(prune_ids) > self.policy.max_active_claims
                if last < current_turn and (old or excess):
                    prune_ids.extend(members)
            connection.executemany("UPDATE q_memory SET status='PRUNED' WHERE claim_id=?", [(i,) for i in prune_ids])
            remaining = active - len(prune_ids)
            return dict(pruned_ids=sorted(prune_ids), scanned=len(rows), next_after=list(cursor), active_claims=remaining,
                        over_target=self.policy.max_active_claims is not None and remaining > self.policy.max_active_claims)
        return self._change(event_id, 'prune', dict(current_turn=current_turn, limit=limit), apply)
