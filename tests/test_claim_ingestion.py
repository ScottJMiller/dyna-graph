"""Offline source authority, complete-claim storage and interruption regressions."""

import asyncio
import copy
import hashlib
import json
from pathlib import Path
import sqlite3

import httpx
import pytest

from benchmarks.extraction import qualified_runner
from src.agents import PlannerAgent
from src.extraction.claim_extractor import ClaimExtractor
from src.extraction.claim_ingestion import AdmissionPolicy, ClaimIngestor, SourceSnapshot
from src.network.ollama_client import GenerationResult, OllamaClient
from src.orchestration import StateMachine, WorkflowError
from src.storage.claim_store import ClaimStore
from src.storage.database import Database
from src.storage.graph_store import GraphStore

VOCABULARY = dict(relations=['uses'], fields=['phase'], units=[], bound_fields=[])
TEXT = 'Project Cedar uses SQLite.'


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    """Forbid real HTTP even if a fixture accidentally selects a network transport."""
    async def forbidden(*args, **kwargs):
        raise AssertionError('Stage 3 cannot call real HTTP')
    monkeypatch.setattr(httpx.AsyncHTTPTransport, 'handle_async_request', forbidden)


def reply(payload, **changes):
    """Return model-independent synthetic generation data with explicit metrics."""
    fields = dict(node='fixture-worker', model='fixture-model', response=json.dumps(payload) if not isinstance(payload, str) else payload,
        latency_ms=1.0, node_latency_ms=1.0, server_duration_ms=None, generated_tokens=10,
        failed_attempts=(), done_reason='stop', prompt_tokens=20, error=None, http_status=None)
    return GenerationResult(**(fields | changes))


def candidate(text=TEXT, subject='Project Cedar', object='SQLite', **changes):
    """Make one literal fixture with whole-passage support; no inference is involved."""
    claim = dict(kind='description', subject=subject, relation='uses', object=dict(type='entity', text=object),
                 modality='asserted', evidence=[dict(start=0, end=len(text))])
    return dict(claims=[claim | changes], unresolved=[])


def source(content=TEXT, **changes):
    """A reviewed fixture source authorizes assertions, not a claim of semantic truth."""
    return SourceSnapshot(**(dict(source_id='source-1', document_id='manual', edition='1',
        content=content, authority='reviewed', publisher='Fixture publisher') | changes))


def ingestor(store, payload=None, *, generate=None, vocabulary=None, **kwargs):
    """Inject fixed local replies into the production extractor and admission code."""
    async def fixed(prompt, system):
        return reply(candidate() if payload is None else payload)
    return ClaimIngestor(store, ClaimExtractor(fixed if generate is None else generate,
        VOCABULARY if vocabulary is None else vocabulary), model_identity={'model': 'fixture-model', 'digest': 'fixture-digest'}, **kwargs)


def count(store, table):
    """Read a test-selected internal table without changing application state."""
    with store.database.connection() as connection:
        return connection.execute(f'SELECT count(*) FROM {table}').fetchone()[0]


async def use_store(tmp_path, callback):
    """Own and drain a disposable qualified workspace within one event loop."""
    store = ClaimStore.open(tmp_path / 'qualified.db')
    try:
        return await callback(store)
    finally:
        await store.database.aclose()


def test_source_passage_claim_and_audit_survive_reopen_without_duplicate_inference(tmp_path):
    calls = []
    async def generate(prompt, system):
        calls.append(prompt)
        return reply(candidate())
    async def first(store):
        decisions = await ingestor(store, generate=generate).ingest('event', source())
        assert decisions[0]['status'] == 'accepted'
        saved = store.claim(decisions[0]['claim_id'])
        assert saved['supports'][0]['quote'] == TEXT
        assert json.loads(saved['supports'][0]['metadata'])['publisher'] == 'Fixture publisher'
        assert count(store, 'triples') == 0
        return decisions[0]['claim_id']
    claim_id = asyncio.run(use_store(tmp_path, first))
    async def second(store):
        result = await ingestor(store, generate=generate).ingest('event', source())
        assert result[0]['claim_id'] == claim_id
        assert len(calls) == 1
        assert count(store, 'q_claims') == count(store, 'q_decisions') == count(store, 'q_evidence') == 1
        assert store.audit('event')['state'] == 'COMMITTED'
    asyncio.run(use_store(tmp_path, second))


@pytest.mark.parametrize('placeholder', ['Unknown', 'UNKNOWN', 'unspecified', 'not known', 'TBD', 'N/A', 'null', 'none'])
def test_placeholder_contamination_does_not_replace_valid_memory(tmp_path, placeholder):
    async def scenario(store):
        original = (await ingestor(store).ingest('valid', source()))[0]['claim_id']
        text = f'Project Cedar uses {placeholder}.'
        result = await ingestor(store, candidate(text, object=placeholder)).ingest('bad', source(text, source_id='other'))
        assert result[0]['status'] == 'unresolved' and result[0]['reason'] == 'placeholder_value'
        assert count(store, 'q_claims') == 1 and store.claim(original)['supports'][0]['quote'] == TEXT
        assert store.audit('bad')['attempts'][0]['response']
    asyncio.run(use_store(tmp_path, scenario))


@pytest.mark.parametrize('name,allowed,accepted', [('Unknown Product', (), True), ('Unknown', (), False), ('Unknown', ('Unknown',), True)])
def test_placeholder_gate_respects_explicit_proper_names_not_substrings(tmp_path, name, allowed, accepted):
    async def scenario(store):
        text = f'Project Cedar uses {name}.'
        result = await ingestor(store, candidate(text, object=name), policy=AdmissionPolicy(literal_names=allowed)).ingest('name', source(text))
        assert (result[0]['status'] == 'accepted') is accepted
    asyncio.run(use_store(tmp_path, scenario))


@pytest.mark.parametrize('kind,authority,allow,reason', [
    ('document', 'unverified', False, 'unverified_source'),
    ('agent', 'unverified', True, 'unverified_source'),
    ('agent', 'reviewed', False, 'agent_assertion_not_authorized'),
    ('agent', 'reviewed', True, 'agent_assertion'),
])
def test_trusted_metadata_controls_admission_and_agent_citation_is_not_document_support(tmp_path, kind, authority, allow, reason):
    async def scenario(store):
        text = TEXT + ' According to the manual.'
        payload = candidate(text, attribution='the manual')
        result = await ingestor(store, payload, policy=AdmissionPolicy(allow_agent_assertions=allow)).ingest(
            'authority', source(text, kind=kind, authority=authority))
        assert result[0]['reason'] == reason
        if result[0]['claim_id']:
            metadata = json.loads(store.claim(result[0]['claim_id'])['supports'][0]['metadata'])
            assert metadata['kind'] == 'agent'
    asyncio.run(use_store(tmp_path, scenario))


def test_same_claim_keeps_independent_evidence_supports_and_repeated_events_do_not_duplicate(tmp_path):
    async def scenario(store):
        worker = ingestor(store)
        a = await worker.ingest('a', source())
        b = await worker.ingest('b', source(source_id='source-2', publisher='Second publisher'))
        await worker.ingest('b', source(source_id='source-2', publisher='Second publisher'))
        assert a[0]['claim_id'] == b[0]['claim_id']
        assert len(store.claim(a[0]['claim_id'])['supports']) == 2
        assert count(store, 'q_events') == 2
    asyncio.run(use_store(tmp_path, scenario))


def test_different_scopes_applicability_and_dates_never_collapse_or_auto_supersede(tmp_path):
    async def scenario(store):
        text = TEXT + ' During development and production.'
        ids = []
        for index, phase in enumerate(('development', 'production')):
            payload = candidate(text, scope=dict(op='EQ', field='phase', value=dict(type='text', text=phase)))
            ids.append((await ingestor(store, payload).ingest(str(index), source(text, source_id=str(index),
                applicability={'valid_from': str(2030 - index)})))[0]['claim_id'])
        assert len(set(ids)) == 2 and count(store, 'q_claims') == 2
        assert all(store.claim(claim_id)['supports'] for claim_id in ids)
        # Same statement under a different trusted jurisdiction is also distinct.
        result = await ingestor(store).ingest('different-domain', source(source_id='domain', applicability={'jurisdiction': 'elsewhere'}))
        assert result[0]['claim_id'] not in ids and count(store, 'q_claims') == 3
    asyncio.run(use_store(tmp_path, scenario))


def test_passage_offsets_are_unicode_snapshot_offsets_not_excerpt_or_pdf_bytes(tmp_path):
    async def scenario(store):
        prefix = 'Résumé 🌲\n'
        snapshot = source(prefix + TEXT + '\nFooter')
        result = await ingestor(store).ingest('unicode', snapshot, start=len(prefix), end=len(prefix) + len(TEXT), section='2.1')
        support = store.claim(result[0]['claim_id'])['supports'][0]
        assert support['start'] == len(prefix) and support['end'] == len(prefix) + len(TEXT)
        assert snapshot.content[support['start']:support['end']] == support['quote'] == TEXT
    asyncio.run(use_store(tmp_path, scenario))


@pytest.mark.parametrize('attack', ['source_changed', 'metadata_changed', 'event_changed', 'policy_changed', 'span_changed'])
def test_idempotency_keys_cannot_be_reused_for_different_input(tmp_path, attack):
    async def scenario(store):
        worker = ingestor(store)
        await worker.ingest('stable', source())
        if attack == 'source_changed':
            changed = source(TEXT + ' changed')
        elif attack == 'metadata_changed':
            changed = source(publisher='Different publisher')
        else:
            changed = source()
        if attack == 'policy_changed':
            worker = ingestor(store, policy=AdmissionPolicy(allow_agent_assertions=True))
        with pytest.raises(ValueError):
            await worker.ingest('stable', source(source_id='other') if attack == 'event_changed' else changed,
                                **({'start': 1} if attack == 'span_changed' else {}))
        assert count(store, 'q_events') == count(store, 'q_claims') == count(store, 'q_sources') == 1
    asyncio.run(use_store(tmp_path, scenario))


@pytest.mark.parametrize('failure', ['bad_span', 'invented_subject', 'invalid_json', 'truncated', 'unmapped'])
def test_invalid_and_unmapped_outputs_remain_auditable_and_do_not_enter_memory(tmp_path, failure):
    async def scenario(store):
        payload = candidate()
        changes = {}
        if failure == 'bad_span':
            payload['claims'][0]['evidence'][0]['end'] = 10000
        elif failure == 'invented_subject':
            payload['claims'][0]['subject'] = 'Invented'
        elif failure == 'invalid_json':
            payload = '{broken'
        elif failure == 'truncated':
            changes['done_reason'] = 'length'
        else:
            payload['claims'][0]['relation'] = 'unregistered'
        async def generate(prompt, system):
            return reply(payload, **changes)
        decisions = await ingestor(store, generate=generate).ingest('invalid', source())
        assert decisions[0]['status'] == ('unresolved' if failure == 'unmapped' else 'rejected')
        assert count(store, 'q_claims') == 0
        audit = store.audit('invalid')
        assert len(audit['attempts']) == (1 if failure == 'unmapped' else 2)
        assert audit['attempts'][0]['response'] == reply(payload).response
    asyncio.run(use_store(tmp_path, scenario))


def test_valid_empty_extraction_is_distinct_from_failed_extraction(tmp_path):
    async def scenario(store):
        result = await ingestor(store, dict(claims=[], unresolved=[])).ingest('empty', source())
        assert result == []
        assert json.loads(store.audit('empty')['outcome']) == dict(errors=[], valid=True)
    asyncio.run(use_store(tmp_path, scenario))


def test_unresolved_fragments_and_corrective_attempts_are_retained(tmp_path):
    async def scenario(store):
        payload = candidate()
        payload['unresolved'] = [dict(evidence=dict(start=0, end=7), reason='ambiguous', detail='Uncertain referent')]
        replies = iter([reply('{'), reply(payload)])
        async def generate(prompt, system):
            return next(replies)
        result = await ingestor(store, generate=generate).ingest('corrected', source())
        assert [d['status'] for d in result] == ['accepted', 'unresolved']
        assert len(store.audit('corrected')['attempts']) == 2
    asyncio.run(use_store(tmp_path, scenario))


def test_admission_joins_outer_transaction_and_rolls_back_without_losing_raw_attempts(tmp_path):
    async def scenario(store):
        worker = ingestor(store)
        await worker.prepare('atomic', source())
        def fail(connection):
            worker.commit('atomic')
            raise RuntimeError('checkpoint insert failed')
        with pytest.raises(RuntimeError):
            await worker._write(fail)
        assert store.audit('atomic')['state'] == 'EXTRACTED'
        assert count(store, 'q_claims') == count(store, 'q_decisions') == count(store, 'q_evidence') == 0
        assert len(store.audit('atomic')['attempts']) == 1
        result = await worker.ingest('atomic', source())
        assert result[0]['status'] == 'accepted'
    asyncio.run(use_store(tmp_path, scenario))


def test_failed_extraction_preserves_prior_attempt_and_requires_explicit_recovery(tmp_path):
    calls = 0
    async def generate(prompt, system):
        nonlocal calls
        calls += 1
        if calls == 1:
            return reply('{')
        if calls == 2:
            raise RuntimeError('worker unavailable')
        return reply(candidate())
    async def scenario(store):
        worker = ingestor(store, generate=generate)
        with pytest.raises(RuntimeError):
            await worker.ingest('failed', source())
        assert store.audit('failed')['state'] == 'FAILED' and len(store.audit('failed')['attempts']) == 1
        with pytest.raises(ValueError, match='recover'):
            await worker.ingest('failed', source())
        result = await worker.ingest('failed', source(), recover_interrupted=True)
        assert result[0]['status'] == 'accepted' and len(store.audit('failed')['attempts']) == 2
        with store.database.connection() as connection:
            states = [r[0] for r in connection.execute('SELECT state FROM q_transitions ORDER BY sequence')]
            assert 'FAILED' in states and 'INTERRUPTED' in states
    asyncio.run(use_store(tmp_path, scenario))


def test_concurrent_owner_is_rejected_and_cancelled_source_is_retained(tmp_path):
    async def scenario(store):
        entered = asyncio.Event()
        async def generate(prompt, system):
            entered.set()
            await asyncio.Event().wait()
        worker = ingestor(store, generate=generate)
        task = asyncio.create_task(worker.ingest('concurrent', source()))
        await entered.wait()
        with pytest.raises(ValueError, match='recover'):
            await worker.ingest('concurrent', source())
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert store.audit('concurrent')['state'] == 'CANCELLED'
        assert count(store, 'q_sources') == 1 and count(store, 'q_claims') == 0
    asyncio.run(use_store(tmp_path, scenario))


@pytest.mark.parametrize('case_index', range(30))
def test_all_approved_claim_bundles_survive_storage_with_original_evidence(tmp_path, case_index):
    selected, _, vocabulary, _ = qualified_runner.plan()
    held, _, _, _ = qualified_runner.plan(split='heldout')
    case, label = (selected + held)[case_index]
    async def scenario(store):
        snapshot = source(case.text, source_id=case.id, document_id=case.source.document_id,
                          local_reference_prefixes=('3-', '4-'))
        worker = ingestor(store, label['expected'], vocabulary=vocabulary)
        result = await worker.ingest(case.id, snapshot)
        assert sum(d['status'] == 'accepted' for d in result) == len(label['expected']['claims'])
        assert sum(d['status'] == 'unresolved' for d in result) == len(label['expected']['unresolved'])
        for decision in result:
            if decision['claim_id']:
                saved = store.claim(decision['claim_id'])
                assert saved['claim']['statement']['relation']
                assert all(case.text[s['start']:s['end']] == s['quote'] for s in saved['supports'])
        with store.database.connection() as connection:
            assert connection.execute('PRAGMA foreign_key_check').fetchall() == []
            assert connection.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
    asyncio.run(use_store(tmp_path, scenario))


@pytest.mark.parametrize('target_kind', ['same_snapshot', 'wrong_edition', 'wrong_snapshot', 'ambiguous', 'missing'])
def test_reference_resolution_requires_unique_same_snapshot_and_edition_and_retains_owner(tmp_path, target_kind):
    selected, _, vocabulary, _ = qualified_runner.plan()
    case, label = next((c, l) for c, l in selected if c.id == 'ex2-document-fda-04')
    suffix = '\nTarget section text. More target text.'
    async def scenario(store):
        worker = ingestor(store, label['expected'], vocabulary=vocabulary)
        snapshot = source(case.text + suffix, document_id='fda', edition='2022', local_reference_prefixes=('3-', '4-'))
        if target_kind in ('same_snapshot', 'ambiguous'):
            worker.register_passage(snapshot, start=len(case.text) + 1, section='3-305.11(A)(2)')
            if target_kind == 'ambiguous':
                worker.register_passage(snapshot, start=len(case.text) + 2, section='3-305.11(A)(2)')
        elif target_kind in ('wrong_edition', 'wrong_snapshot'):
            wrong = source(case.text + suffix, source_id='other', document_id='fda',
                           edition='1999' if target_kind == 'wrong_edition' else '2022', local_reference_prefixes=('3-', '4-'))
            worker.register_passage(wrong, start=len(case.text) + 1, section='3-305.11(A)(2)')
        decisions = await worker.ingest('ref', snapshot, end=len(case.text))
        record = json.loads(decisions[1]['candidate'])['candidate']
        protection = record['object']['args'][1]['args'][1]
        ref = protection['references'][0]
        assert ref['target']['edition'] == '2022'
        assert ref['resolution'] == ('verified_passage' if target_kind == 'same_snapshot' else 'unresolved')
        assert bool(ref['target']['passage_id']) is (target_kind == 'same_snapshot')
        assert not record['references'] and not record['object']['args'][0]['references']
    asyncio.run(use_store(tmp_path, scenario))


def test_open_refuses_historical_or_foreign_database_before_initializer_changes_bytes(tmp_path):
    path = tmp_path / 'legacy.db'
    with Database(path):
        pass
    before = hashlib.sha256(path.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match='unqualified'):
        ClaimStore.open(path)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == before
    foreign = tmp_path / 'foreign.db'
    with sqlite3.connect(foreign) as connection:
        connection.execute('CREATE TABLE example(value TEXT)')
    before = foreign.read_bytes()
    with pytest.raises(ValueError, match='qualified'):
        ClaimStore.open(foreign)
    assert foreign.read_bytes() == before


def test_attaching_to_populated_legacy_database_is_refused(tmp_path):
    with Database(tmp_path / 'legacy.db') as database:
        GraphStore(database).get_or_create_entity('Legacy')
        with pytest.raises(ValueError, match='fresh'):
            ClaimStore(database)
        with database.connection() as connection:
            assert not connection.execute("SELECT 1 FROM sqlite_master WHERE name='q_meta'").fetchone()


def test_controller_admission_and_checkpoint_are_atomic_and_saved_role_is_reused(tmp_path, settings):
    calls = []
    def transport(request):
        calls.append(request)
        return httpx.Response(200, json=dict(model='fixture', response=json.dumps(dict(content=TEXT,
            next_subgoal='Project Cedar', complete=False)), done=True, done_reason='stop', eval_count=10))
    async def first():
        store = ClaimStore.open(tmp_path / 'workflow.db')
        try:
            async with OllamaClient(settings, transport=httpx.MockTransport(transport)) as client:
                worker = ingestor(store)
                machine = StateMachine(client, GraphStore(store.database), agents=[PlannerAgent(client)], qualified_ingestor=worker)
                await machine.start(TEXT, run_id='qualified', max_turns=1)
                original = machine.profiler.capture
                def fail(*args, **kwargs):
                    raise RuntimeError('checkpoint failed after admission')
                machine.profiler.capture = fail
                with pytest.raises(RuntimeError):
                    await machine.step('qualified')
                assert count(store, 'workflow_turns') == count(store, 'q_decisions') == 0
                assert store.audit('workflow:qualified:1')['state'] == 'EXTRACTED'
                assert count(store, 'q_workflow_drafts') == 1
                machine.profiler.capture = original
        finally:
            await store.database.aclose()
    asyncio.run(first())
    async def reopened():
        store = ClaimStore.open(tmp_path / 'workflow.db')
        try:
            async with OllamaClient(settings, transport=httpx.MockTransport(transport)) as client:
                async def forbidden(prompt, system):
                    raise AssertionError('saved extraction must be reused')
                worker = ingestor(store, generate=forbidden)
                machine = StateMachine(client, GraphStore(store.database), agents=[PlannerAgent(client)], qualified_ingestor=worker)
                await machine.resume('qualified')
                history = await machine.history('qualified')
                assert len(calls) == len(history) == 1
                payload = history[0].result
                assert payload['qualified_admission']['unresolved'] == 1
                assert payload['qualified_admission']['recall'] == 'unavailable_until_stage4'
                assert payload['context']['seed_source'] == 'qualified_recall_unavailable'
                assert payload['fact_ids'] == [] and count(store, 'triples') == 0
                assert store.audit('workflow:qualified:1')['decisions'][0]['reason'] == 'unverified_source'
                assert (await machine.get_checkpoint('qualified')).status == 'COMPLETED'
        finally:
            await store.database.aclose()
    asyncio.run(reopened())


def test_controller_rejects_foreign_store_and_legacy_fact_callback(tmp_path, settings):
    async def scenario(store):
        async with OllamaClient(settings, transport=httpx.MockTransport(lambda request: None)) as client:
            graph = GraphStore(store.database)
            with pytest.raises(ValueError, match='legacy'):
                StateMachine(client, graph, qualified_ingestor=ingestor(store), accept_fact=lambda *args: True)
            with Database(tmp_path / 'other.db') as other:
                with pytest.raises(ValueError, match='same Database'):
                    StateMachine(client, GraphStore(other), qualified_ingestor=ingestor(store))
    asyncio.run(use_store(tmp_path, scenario))


@pytest.mark.parametrize('location', ['subject', 'text_value', 'condition'])
def test_placeholder_policy_checks_context_and_never_drops_just_the_faulty_qualifier(tmp_path, location):
    async def scenario(store):
        text = 'Unknown uses Unknown during Unknown.'
        payload = candidate(text, subject='Unknown', object='Unknown')
        if location == 'text_value':
            payload['claims'][0]['object']['type'] = 'text'
        elif location == 'condition':
            payload['claims'][0]['scope'] = dict(op='EQ', field='phase', value=dict(type='text', text='Unknown'))
        policy = AdmissionPolicy(literal_names=() if location == 'subject' else ('Unknown',))
        result = await ingestor(store, payload, policy=policy).ingest('context', source(text))
        assert result[0]['status'] == 'unresolved'
        assert result[0]['reason'] == ('placeholder_subject' if location == 'subject' else 'placeholder_value')
        assert count(store, 'q_claims') == 0
    asyncio.run(use_store(tmp_path, scenario))


def test_later_verified_reference_keeps_same_claim_identity_and_both_processing_records(tmp_path):
    selected, _, vocabulary, _ = qualified_runner.plan()
    case, label = next((c, l) for c, l in selected if c.id == 'ex2-document-fda-04')
    async def scenario(store):
        worker = ingestor(store, label['expected'], vocabulary=vocabulary)
        snapshot = source(case.text + '\nTarget text.', document_id='fda', local_reference_prefixes=('3-',))
        before = await worker.ingest('before', snapshot, end=len(case.text))
        worker.register_passage(snapshot, start=len(case.text) + 1, section='3-305.11(A)(2)')
        after = await worker.ingest('after', snapshot, end=len(case.text))
        assert before[1]['claim_id'] == after[1]['claim_id']
        saved = store.claim(after[1]['claim_id'])
        assert len(saved['supports']) == 1 and len(saved['assertions']) == 2
        references = [a['candidate']['candidate']['object']['args'][1]['args'][1]['references'][0] for a in saved['assertions']]
        assert {r['resolution'] for r in references} == {'unresolved', 'verified_passage'}
    asyncio.run(use_store(tmp_path, scenario))


def test_source_checksum_mismatch_blocks_admission_and_preserves_raw_response(tmp_path):
    async def scenario(store):
        worker = ingestor(store)
        await worker.prepare('tampered', source())
        with store.database.transaction() as connection:
            connection.execute("UPDATE q_sources SET content=content || ' tampered'")
        with pytest.raises(ValueError, match='checksum'):
            worker.commit('tampered')
        assert count(store, 'q_claims') == 0 and len(store.audit('tampered')['attempts']) == 1
    asyncio.run(use_store(tmp_path, scenario))


def test_cancel_during_accepted_admission_write_waits_for_atomic_commit(tmp_path):
    from threading import Event
    async def scenario(store):
        entered, release = Event(), Event()
        worker = ingestor(store)
        original = worker.commit
        def blocked(event_id):
            entered.set()
            assert release.wait(timeout=10)
            return original(event_id)
        worker.commit = blocked
        task = asyncio.create_task(worker.ingest('cancel_commit', source()))
        assert await asyncio.to_thread(entered.wait, 10)
        task.cancel()
        release.set()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert store.audit('cancel_commit')['state'] == 'COMMITTED'
        assert count(store, 'q_claims') == count(store, 'q_decisions') == count(store, 'q_evidence') == 1
    asyncio.run(use_store(tmp_path, scenario))


def test_oversized_passage_preserves_source_and_is_rejected_without_truncation_or_inference(tmp_path):
    async def scenario(store):
        async def forbidden(prompt, system):
            raise AssertionError('oversized input must not be silently truncated')
        result = await ingestor(store, generate=forbidden).ingest('too_large', source(TEXT * 100))
        assert result[0]['reason'] == 'extraction_invalid'
        audit = store.audit('too_large')
        assert audit['attempts'] == []
        assert json.loads(audit['outcome'])['errors'] == ['source_passage_too_large']
        assert count(store, 'q_sources') == 1
    asyncio.run(use_store(tmp_path, scenario))


def test_model_cannot_invent_source_authority_or_document_identity(tmp_path):
    async def scenario(store):
        payload = candidate()
        payload['claims'][0]['authority'] = 'reviewed'
        payload['claims'][0]['document_id'] = 'manual'
        result = await ingestor(store, payload).ingest('forged', source(kind='agent', authority='unverified'))
        assert result[0]['status'] == 'rejected' and count(store, 'q_claims') == 0
    asyncio.run(use_store(tmp_path, scenario))


def test_mutating_original_vocabulary_does_not_change_frozen_ingestion_contract(tmp_path):
    async def scenario(store):
        vocabulary = copy.deepcopy(VOCABULARY)
        worker = ingestor(store, vocabulary=vocabulary)
        vocabulary['relations'].clear()
        worker.extractor.max_retries = 0
        result = await worker.ingest('frozen', source())
        assert result[0]['status'] == 'accepted'
        assert worker.identity['retries'] == 1
    asyncio.run(use_store(tmp_path, scenario))


def test_unknown_qualified_schema_is_rejected_without_migration(tmp_path):
    path = tmp_path / 'version.db'
    store = ClaimStore.open(path)
    with store.database.transaction() as connection:
        connection.execute('DROP TABLE q_meta')
        connection.execute('CREATE TABLE q_meta(version INTEGER)')
        connection.execute('INSERT INTO q_meta VALUES(2)')
    store.database.close()
    before = path.read_bytes()
    with pytest.raises(ValueError, match='unsupported qualified schema'):
        ClaimStore.open(path)
    assert path.read_bytes() == before


def test_generation_failure_metadata_round_trips_without_deepcopying_exceptions(tmp_path):
    from src.extraction.claim_ingestion import pack_generation, unpack_generation
    from src.network.ollama_client import OllamaError
    error = OllamaError('node1', 'http://localhost:11434', 'timeout', 'fixture timeout', 3.0, retryable=True)
    generation = reply(candidate(), failed_attempts=(error,))
    restored = unpack_generation(pack_generation(generation))
    assert restored.failed_attempts[0].kind == 'timeout'
    assert restored.failed_attempts[0].latency_ms == 3.0
    assert restored.response == generation.response and restored.used_fallback


def test_declared_single_value_disagreement_is_flagged_without_overwriting_either_assertion(tmp_path):
    async def scenario(store):
        policy = AdmissionPolicy(single_valued_relations=('uses',))
        a = await ingestor(store, policy=policy).ingest('old', source())
        text = 'Project Cedar uses PostgreSQL.'
        b = await ingestor(store, candidate(text, object='PostgreSQL'), policy=policy).ingest('new', source(text, source_id='new'))
        assert a[0]['claim_id'] != b[0]['claim_id'] and count(store, 'q_claims') == 2
        assert len(store.claim(a[0]['claim_id'])['conflicts']) == 1
        assert store.claim(b[0]['claim_id'])['conflicts'][0]['reason'].startswith('possible_single_value_conflict')
        assert len(store.claim(a[0]['claim_id'])['supports']) == 1
    asyncio.run(use_store(tmp_path, scenario))


def test_conflict_policy_does_not_compare_different_scopes_or_assume_multi_value_relations_conflict(tmp_path):
    async def scenario(store):
        a = await ingestor(store).ingest('a', source())
        text = 'Project Cedar uses PostgreSQL.'
        await ingestor(store, candidate(text, object='PostgreSQL')).ingest('b', source(text, source_id='other'))
        assert store.claim(a[0]['claim_id'])['conflicts'] == []
        policy = AdmissionPolicy(single_valued_relations=('uses',))
        text += ' During development.'
        scoped = candidate(text, object='PostgreSQL', scope=dict(op='EQ', field='phase', value=dict(type='text', text='development')))
        await ingestor(store, scoped, policy=policy).ingest('scoped', source(text, source_id='scoped'))
        assert count(store, 'q_conflicts') == 0
    asyncio.run(use_store(tmp_path, scenario))
