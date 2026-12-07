"""Durable, source-first admission of qualified assertions, never inferred truth.

Only trusted caller metadata can confer source authority. Default-unverified
sources and unknown values are quarantined. No latest-arrival supersession,
pruning, historical recovery or applicability reasoning is performed here.
"""

import asyncio
from dataclasses import fields
import copy
import json
import hashlib
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.extraction.claim_extractor import ClaimExtraction, ClaimExtractor, instructions
from src.extraction.claim_parser import ClaimValidationError, canonical, normalized, validate_response
from src.network.ollama_client import GenerationResult, OllamaError
from src.storage.claim_store import digest, encode


class SourceSnapshot(BaseModel):
    """Immutable caller-supplied snapshot; all offsets index this Unicode text.

    reviewed means a caller explicitly authorizes storing assertions from this
    source. It does not establish legal applicability or semantic correctness.
    Agent assertions retain their agent origin, even when explicitly authorized.
    """

    model_config = ConfigDict(strict=True, frozen=True, extra='forbid')
    source_id: str = Field(min_length=1, max_length=256)
    document_id: str = Field(min_length=1, max_length=256)
    edition: str = Field(min_length=1, max_length=128)
    content: str = Field(min_length=1, max_length=1_000_000)
    kind: Literal['document', 'agent'] = 'document'
    authority: Literal['unverified', 'reviewed'] = 'unverified'
    publisher: str | None = Field(default=None, max_length=512)
    uri: str | None = Field(default=None, max_length=2048)
    retrieved_at: str | None = Field(default=None, max_length=128)
    applicability: dict[str, str] = Field(default_factory=dict, max_length=16)
    local_reference_prefixes: tuple[str, ...] = ()

    @field_validator('source_id', 'document_id', 'edition', 'content')
    @classmethod
    def nonblank(cls, value):
        """Reject empty/NUL identifiers or snapshots without rewriting their bytes."""
        if not value.strip() or '\x00' in value:
            raise ValueError('snapshot fields must be nonblank and non-NUL')
        value.encode('utf-8')
        return value

    def context(self):
        """Expose only trusted document identity and local section namespaces."""
        return dict(document_id=self.document_id, edition=self.edition,
                    local_reference_prefixes=self.local_reference_prefixes if self.kind == 'document' else ())


class AdmissionPolicy(BaseModel):
    """Exact placeholder values are unknown; proper names require explicit allowance."""

    model_config = ConfigDict(strict=True, frozen=True, extra='forbid')
    version: Literal[1] = 1
    allow_agent_assertions: bool = False
    literal_names: tuple[str, ...] = ()
    single_valued_relations: tuple[str, ...] = ()

    def decide(self, claim, source, issues):
        """Check complete candidates, not substring matches or model confidence."""
        if issues:
            return 'unresolved', 'validation_issues'
        placeholders = {'unknown', 'unspecified', 'not known', 'tbd', 'n/a', 'null', 'none'}
        names = {normalized(name) for name in self.literal_names}
        if normalized(claim['subject']) in placeholders and normalized(claim['subject']) not in names:
            return 'unresolved', 'placeholder_subject'
        def contaminated(value):
            """Find exact placeholder values throughout the complete qualified candidate."""
            if isinstance(value, dict):
                if value.get('type') in ('text', 'entity') and normalized(value['text']) in placeholders:
                    return not (value['type'] == 'entity' and normalized(value['text']) in names)
                return any(contaminated(item) for item in value.values())
            if isinstance(value, list):
                return any(contaminated(item) for item in value)
            return False
        if contaminated(claim):
            return 'unresolved', 'placeholder_value'
        if source.authority != 'reviewed':
            return 'unresolved', 'unverified_source'
        if source.kind == 'agent' and not self.allow_agent_assertions:
            return 'unresolved', 'agent_assertion_not_authorized'
        return 'accepted', 'source_assertion' if source.kind == 'document' else 'agent_assertion'


def pack_generation(generation):
    """Persist raw attempts and all counters, including failed routing attempts."""
    result = {field.name: getattr(generation, field.name) for field in fields(generation) if field.name != 'failed_attempts'}
    result['failed_attempts'] = [dict(node=e.node, url=e.url, kind=e.kind, detail=str(e),
        latency_ms=e.latency_ms, retryable=e.retryable, status_code=e.status_code,
        server_error=e.server_error) for e in generation.failed_attempts]
    return result


def unpack_generation(data):
    """Restore local typed telemetry without network activity or executable objects."""
    return GenerationResult(**(data | {'failed_attempts': tuple(OllamaError(**e) for e in data['failed_attempts'])}))


async def settled(operation):
    """Drain accepted durable writes before propagating task cancellation."""
    task = asyncio.create_task(operation)
    try:
        return await asyncio.shield(task)
    except asyncio.CancelledError:
        while not task.done():
            try:
                await asyncio.shield(task)
            except asyncio.CancelledError:
                continue
        if not task.cancelled():
            task.exception()
        raise


class ClaimIngestor:
    """Own no resources; borrow a ClaimStore and model-independent ClaimExtractor.

    prepare() archives source/attempts, then stops before admission. commit() can
    join the controller transaction. ingest() is the standalone convenience API.
    Event IDs are idempotency keys: different inputs under the same key fail.
    Recovery of a RUNNING/failed request requires explicit caller authorization.
    """

    def __init__(self, store, extractor, *, model_identity, configuration=None, policy=None):
        """Freeze the public vocabulary and trusted backend/configuration identity."""
        if not isinstance(extractor, ClaimExtractor):
            raise TypeError('qualified ingestion requires ClaimExtractor')
        if not isinstance(model_identity, dict) or not model_identity.get('model'):
            raise ValueError('explicit model identity is required')
        self.store, self.extractor = store, extractor
        self.policy = AdmissionPolicy() if policy is None else AdmissionPolicy.model_validate(policy)
        self.vocabulary = copy.deepcopy(extractor.vocabulary)
        self.max_retries = extractor.max_retries
        self.identity = dict(protocol='qualified-ingestion-v1', model=copy.deepcopy(model_identity),
            configuration=copy.deepcopy(configuration or {}), vocabulary_sha256=digest(self.vocabulary),
            prompt_sha256=digest(instructions(self.vocabulary)), retries=self.max_retries,
            policy=self.policy.model_dump(mode='json'), normalization_version=1)
        self.configuration_hash = digest(self.identity)

    async def _write(self, callback):
        """Use the caller-owned writer queue and settle every accepted write."""
        return await settled(self.store.database.write_async(callback))

    @staticmethod
    def _transition(connection, event_id, state, detail):
        """Append lifecycle history, including explicitly recovered interruptions."""
        connection.execute('INSERT INTO q_transitions VALUES(?,(SELECT COALESCE(max(sequence),0)+1 '
            'FROM q_transitions WHERE event_id=?),?,?)', (event_id, event_id, state, detail))

    def register_passage(self, source, *, start=0, end=None, section=''):
        """Archive immutable metadata/text and a passage with verified snapshot offsets."""
        source = SourceSnapshot.model_validate(source.model_dump() if isinstance(source, SourceSnapshot) else source)
        end = len(source.content) if end is None else end
        if type(start) is not int or type(end) is not int or not 0 <= start < end <= len(source.content):
            raise ValueError('passage offsets must index the preserved Unicode snapshot')
        if not isinstance(section, str) or len(section) > 256:
            raise ValueError('section must be a bounded caller-supplied identifier')
        metadata = encode(source.model_dump(mode='json', exclude={'content'}))
        content_hash = hashlib.sha256(source.content.encode()).hexdigest()
        passage_id = digest([source.source_id, start, end, section])
        with self.store.database.transaction() as connection:
            existing = connection.execute('SELECT metadata,content,content_sha256 FROM q_sources WHERE id=?', (source.source_id,)).fetchone()
            if existing is not None and tuple(existing) != (metadata, source.content, content_hash):
                raise ValueError('immutable source_id reused with different metadata or content')
            connection.execute('INSERT OR IGNORE INTO q_sources VALUES(?,?,?,?)', (source.source_id, metadata, source.content, content_hash))
            connection.execute('INSERT OR IGNORE INTO q_passages VALUES(?,?,?,?,?)', (passage_id, source.source_id, start, end, section))
        return passage_id

    async def prepare(self, event_id, source, *, start=0, end=None, section='', recover_interrupted=False):
        """Persist each returned model attempt; never run inference while holding SQL."""
        if not isinstance(event_id, str) or not event_id.strip() or len(event_id) > 256:
            raise ValueError('event_id must be a nonblank bounded idempotency key')
        if type(recover_interrupted) is not bool:
            raise ValueError('recover_interrupted must be boolean')
        source = SourceSnapshot.model_validate(source.model_dump() if isinstance(source, SourceSnapshot) else source)
        end = len(source.content) if end is None else end
        owner = uuid4().hex
        request_hash = digest([source.model_dump(mode='json'), start, end, section, self.identity])
        def begin(connection):
            """Register the source and claim extraction ownership or reuse a saved result."""
            passage_id = self.register_passage(source, start=start, end=end, section=section)
            row = connection.execute('SELECT request_hash,state FROM q_events WHERE id=?', (event_id,)).fetchone()
            if row is not None:
                if row['request_hash'] != request_hash:
                    raise ValueError('event_id reused with different inputs or policy')
                if row['state'] in ('EXTRACTED', 'COMMITTED'):
                    return False
                if not recover_interrupted:
                    raise ValueError('event is interrupted/failed; recover only after its previous owner stopped')
                self._transition(connection, event_id, 'INTERRUPTED', 'explicit recovery; in-flight unreturned inference cost is unknown')
                connection.execute("UPDATE q_events SET state='RUNNING',owner=?,error=NULL WHERE id=?", (owner, event_id))
            else:
                connection.execute("INSERT INTO q_events(id,passage_id,request_hash,identity,state,owner) VALUES(?,?,?,?,'RUNNING',?)",
                    (event_id, passage_id, request_hash, encode(self.identity), owner))
            self._transition(connection, event_id, 'RUNNING', 'extraction started')
            return True
        should_extract = await self._write(begin)
        if not should_extract:
            return self.extraction(event_id)
        async def generate(prompt, system):
            """Archive each returned raw generation before validation or correction."""
            reply = await self.extractor.generate(prompt, system)
            def append(connection):
                """Save an attempt only while this request still owns extraction."""
                self._owned(connection, event_id, owner)
                connection.execute('INSERT INTO q_attempts VALUES(?,(SELECT COALESCE(max(sequence),0)+1 '
                    'FROM q_attempts WHERE event_id=?),?)', (event_id, event_id, encode(pack_generation(reply))))
            await self._write(append)
            return reply
        # Freeze public vocabulary; later mutations of the original extractor must
        # not change the contract recorded by this ingestor's configuration hash.
        worker = ClaimExtractor(generate, self.vocabulary, max_retries=self.max_retries)
        try:
            fragment = source.content[start:end]
            if len(fragment) > 2000:
                extracted = ClaimExtraction(None, (), ('source_passage_too_large',))
            else:
                extracted = await worker.extract(fragment, source_context=source.context())
            def saved(connection):
                """Mark archived output ready for a later atomic admission transaction."""
                self._owned(connection, event_id, owner)
                connection.execute("UPDATE q_events SET state='EXTRACTED',owner=NULL,outcome=? WHERE id=?",
                    (encode(dict(errors=extracted.errors, valid=extracted.validation is not None)), event_id))
                self._transition(connection, event_id, 'EXTRACTED', 'raw output archived; admission pending')
            await self._write(saved)
        except BaseException as exc:
            state = 'CANCELLED' if isinstance(exc, asyncio.CancelledError) else 'FAILED'
            def failed(connection):
                """Retain failure history without overwriting another extraction owner."""
                if connection.execute("UPDATE q_events SET state=?,owner=NULL,error=? WHERE id=? AND state='RUNNING' AND owner=?",
                                      (state, f'{type(exc).__name__}: {exc}'[:2048], event_id, owner)).rowcount:
                    self._transition(connection, event_id, state, type(exc).__name__)
            await self._write(failed)
            raise
        return self.extraction(event_id)

    @staticmethod
    def _owned(connection, event_id, owner):
        """Do not allow stale owners to append attempts or finish another request."""
        row = connection.execute('SELECT state,owner FROM q_events WHERE id=?', (event_id,)).fetchone()
        if row is None or tuple(row) != ('RUNNING', owner):
            raise ValueError('extraction ownership changed')

    def _source(self, connection, event_id):
        """Load archived text and metadata rather than trusting a model citation."""
        row = connection.execute('SELECT s.metadata,s.content,s.content_sha256,p.start,p.end,p.id FROM q_events e '
            'JOIN q_passages p ON p.id=e.passage_id JOIN q_sources s ON s.id=p.source_id WHERE e.id=?', (event_id,)).fetchone()
        if row is None:
            raise KeyError(event_id)
        if hashlib.sha256(row['content'].encode()).hexdigest() != row['content_sha256']:
            raise ClaimValidationError('preserved source checksum mismatch')
        metadata = json.loads(row['metadata'])
        metadata['local_reference_prefixes'] = tuple(metadata['local_reference_prefixes'])
        return SourceSnapshot(**metadata, content=row['content']), row['start'], row['end'], row['id']

    def extraction(self, event_id):
        """Replay saved raw output against its immutable source before admission."""
        with self.store.database.connection() as connection:
            event = connection.execute('SELECT state,outcome,identity FROM q_events WHERE id=?', (event_id,)).fetchone()
            if event is None or event['state'] not in ('EXTRACTED', 'COMMITTED'):
                raise ValueError('extraction is not ready')
            if event['identity'] != encode(self.identity):
                raise ValueError('ingestion configuration differs')
            source, start, end, _ = self._source(connection, event_id)
            attempts = tuple(unpack_generation(json.loads(row[0])) for row in connection.execute(
                'SELECT payload FROM q_attempts WHERE event_id=? ORDER BY sequence', (event_id,)))
            outcome = json.loads(event['outcome'])
            validation = None
            if outcome['valid']:
                if not attempts or attempts[-1].error is not None or attempts[-1].done_reason == 'length':
                    raise ValueError('saved successful extraction has no complete attempt')
                validation = validate_response(attempts[-1].response, source.content[start:end], self.vocabulary,
                                               source_context=source.context())
            return ClaimExtraction(validation, attempts, tuple(outcome['errors']))

    def _references(self, connection, record, source):
        """Resolve only unique caller-indexed sections in this exact snapshot/edition.

        This verifies a passage link, not the rule's real-world applicability.
        Missing/ambiguous/external targets retain their owner and unresolved state.
        """
        if isinstance(record, dict):
            for ref in record.get('references', []):
                target = ref['target']
                if (source.kind == 'document' and source.authority == 'reviewed'
                        and target['document_id'] == source.document_id and target['edition'] == source.edition):
                    matches = connection.execute('SELECT id FROM q_passages WHERE source_id=? AND section=?',
                                                 (source.source_id, target['section'])).fetchall()
                    if len(matches) == 1:
                        target['passage_id'] = matches[0][0]
                        ref['resolution'] = 'verified_passage'
            for key, value in record.items():
                if key not in ('references', 'target'):
                    self._references(connection, value, source)
        elif isinstance(record, list):
            for value in record:
                self._references(connection, value, source)

    @staticmethod
    def _logical(record):
        """Exclude processing status/offsets from identity while retaining reference owners."""
        result = canonical(record)
        def strip(value):
            """Remove processing-only reference fields from the logical identity."""
            if isinstance(value, dict):
                value.pop('resolution', None)
                if 'passage_id' in value:
                    value.pop('passage_id')
                for child in value.values():
                    strip(child)
            elif isinstance(value, list):
                for child in value:
                    strip(child)
        strip(result)
        return result

    def commit(self, event_id):
        """Atomically append decisions and supports; safe inside a workflow transaction."""
        with self.store.database.transaction() as connection:
            event = connection.execute('SELECT state FROM q_events WHERE id=?', (event_id,)).fetchone()
            if event is None or event['state'] not in ('EXTRACTED', 'COMMITTED'):
                raise ValueError('extraction is not ready for admission')
            extracted = self.extraction(event_id)
            if event['state'] == 'COMMITTED':
                return self.store.audit(event_id)['decisions']
            source, start, end, passage_id = self._source(connection, event_id)
            validation = extracted.validation
            decisions = []
            if validation is None:
                decisions.append((None, 'rejected', 'extraction_invalid', None))
            else:
                for index, record in enumerate(validation.records):
                    record = copy.deepcopy(record)
                    issues = [issue for issue in validation.issues if issue['claim'] == index]
                    status, reason = self.policy.decide(record['candidate'], source, issues)
                    self._references(connection, record['candidate'], source)
                    claim_id = None
                    if status == 'accepted':
                        logical = dict(statement=self._logical(record['candidate']), source_applicability=source.applicability)
                        # Unbound external references must not merge across source contexts.
                        if self._has_unbound_reference(record['candidate']):
                            logical['unresolved_reference_source'] = source.source_id
                        claim_id = digest(logical)
                        self.store.record_claim(connection, claim_id, logical)
                        self._flag_conflicts(connection, claim_id, logical)
                        for evidence in record['evidence']:
                            absolute_start, absolute_end = start + evidence['start'], start + evidence['end']
                            quote = source.content[absolute_start:absolute_end]
                            if not start <= absolute_start < absolute_end <= end or quote != evidence['quote']:
                                raise ClaimValidationError('evidence snapshot mismatch')
                            connection.execute('INSERT OR IGNORE INTO q_evidence VALUES(?,?,?,?,?,?)',
                                (claim_id, passage_id, absolute_start, absolute_end, quote, event_id))
                    record['issues'] = issues
                    decisions.append((record, status, reason, claim_id))
                for fragment in validation.candidates.unresolved:
                    decisions.append((fragment.model_dump(mode='json'), 'unresolved', 'extractor_' + fragment.reason, None))
            for index, (candidate, status, reason, claim_id) in enumerate(decisions):
                connection.execute('INSERT INTO q_decisions VALUES(?,?,?,?,?,?)',
                    (event_id, index, None if candidate is None else encode(candidate), status, reason, claim_id))
            connection.execute("UPDATE q_events SET state='COMMITTED' WHERE id=?", (event_id,))
            for claim_id in {item[3] for item in decisions if item[3] is not None}:
                self.store.index_claim(connection, claim_id)
            self._transition(connection, event_id, 'COMMITTED', 'admission and evidence links committed')
            return self.store.audit(event_id)['decisions']

    def _flag_conflicts(self, connection, claim_id, logical):
        """Flag structural disagreements only for caller-declared single-valued relations.

        Both assertions and their supports remain available. This is a possible
        conflict, not a semantic adjudication or authority-based replacement.
        Different scope, attribution, timing or applicability is not comparable.
        """
        statement = logical['statement']
        if statement['relation'] not in self.policy.single_valued_relations:
            return
        def envelope(value):
            """Compare scope and qualifications independently of value and polarity."""
            value = copy.deepcopy(value)
            value['statement'].pop('object', None)
            value['statement'].pop('polarity', None)
            return value
        comparable = envelope(logical)
        rows = connection.execute("SELECT id,payload FROM q_claims WHERE id<>? "
            "AND json_extract(payload,'$.statement.subject')=? AND json_extract(payload,'$.statement.relation')=?",
            (claim_id, statement['subject'], statement['relation'])).fetchall()
        for row in rows:
            if envelope(json.loads(row['payload'])) == comparable:
                left, right = sorted((claim_id, row['id']))
                connection.execute('INSERT OR IGNORE INTO q_conflicts VALUES(?,?,?)',
                    (left, right, 'possible_single_value_conflict; no automatic replacement'))

    @staticmethod
    def _has_unbound_reference(value):
        """Keep unresolved external citation contexts separate without inventing targets."""
        if isinstance(value, dict):
            if any(ref['target']['document_id'] is None for ref in value.get('references', [])):
                return True
            return any(ClaimIngestor._has_unbound_reference(child) for child in value.values())
        return isinstance(value, list) and any(ClaimIngestor._has_unbound_reference(child) for child in value)

    async def ingest(self, event_id, source, **passage):
        """Archive, extract and admit a passage without contacting any implicit backend."""
        await self.prepare(event_id, source, **passage)
        return await self._write(lambda connection: self.commit(event_id))
