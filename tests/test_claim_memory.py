"""Offline qualified retrieval, dependency budgets, lifecycle and restart behavior."""

import asyncio
from dataclasses import asdict
import json

import httpx
import pytest

from benchmarks.extraction import qualified_runner
from src.agents import PlannerAgent
from src.extraction.claim_ingestion import AdmissionPolicy, ClaimIngestor
from src.extraction.claim_parser import validate_response
from src.governance.claim_memory import ClaimMemory, MemoryPolicy
from src.network.ollama_client import OllamaClient
from src.orchestration import StateMachine
from src.retrieval.claim_context import ClaimContext, ClaimContextAssembler, compact
from src.storage.claim_store import ClaimStore
from src.storage.graph_store import GraphStore
from test_claim_ingestion import candidate, count, ingestor, reply, source, TEXT


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    """Reject unintended real HTTP during every lifecycle and controller test."""
    async def forbidden(*args, **kwargs):
        raise AssertionError('Stage 4 cannot call real HTTP')
    monkeypatch.setattr(httpx.AsyncHTTPTransport, 'handle_async_request', forbidden)


async def workspace(tmp_path, callback, **policy):
    """Own one disposable opt-in memory workspace in its original event loop."""
    store = ClaimStore.open(tmp_path / 'memory.db')
    try:
        memory = ClaimMemory(store, policy=MemoryPolicy(**policy))
        return await callback(store, memory)
    finally:
        await store.database.aclose()


async def add(store, object='SQLite', *, identifier='one', text=None, payload=None, **metadata):
    """Admit a reviewed synthetic assertion through production ingestion APIs."""
    text = f'Project Cedar uses {object}.' if text is None else text
    result = await ingestor(store, candidate(text, object=object) if payload is None else payload).ingest(identifier,
        source(text, source_id=identifier, **metadata))
    return result[0]['claim_id']


def assembler(memory, budget=100000, **kwargs):
    """Allow full fixtures unless a test deliberately applies budget pressure."""
    return ClaimContextAssembler(memory, token_budget=budget, **kwargs)


def test_opt_in_indexes_existing_claims_and_new_supports_without_resetting_lifecycle(tmp_path):
    async def scenario():
        store = ClaimStore.open(tmp_path / 'old.db')
        try:
            first = await add(store)
            memory = ClaimMemory(store)
            assert assembler(memory).assemble('SQLite').claim_ids == (first,)
            second = await add(store, 'PostgreSQL', identifier='two')
            memory.invalidate('invalid', first, reason='Reviewed erroneous assertion')
            ClaimMemory(store)
            assert memory.state(first)['status'] == 'INVALIDATED'
            assert assembler(memory).assemble('Project Cedar').claim_ids == (second,)
            assert count(store, 'q_claim_search') == 2
        finally:
            await store.database.aclose()
    asyncio.run(scenario())


@pytest.mark.parametrize('query', ['Cedar', 'uses', 'winter', 'Publisher Emerald', 'section-four', '" OR * NEAR(sqlite)'])
def test_lexical_matching_includes_properties_conditions_source_metadata_and_safe_query_terms(tmp_path, query):
    async def scenario(store, memory):
        text = TEXT + ' During winter.'
        payload = candidate(text, scope=dict(op='EQ', field='phase', value=dict(type='text', text='winter')))
        worker = ingestor(store, payload)
        result = await worker.ingest('query', source(text, publisher='Publisher Emerald'), section='section-four')
        context = assembler(memory).assemble(query)
        assert context.claim_ids == (result[0]['claim_id'],)
        record = context.units[0]['claims'][0]
        assert record['claim']['scope']['value']['text'] == 'winter'
        assert record['citation']['publisher'] == 'Publisher Emerald'
        assert record['source_applicability'] == {'known': False}
    asyncio.run(workspace(tmp_path, scenario))


def test_default_controller_budget_fits_a_simple_complete_claim_and_counts_escaped_text(tmp_path):
    async def scenario(store, memory):
        claim_id = await add(store)
        context = assembler(memory, 1000).assemble('Cedar')
        assert context.claim_ids == (claim_id,)
        assert context.budget_used == len(context.text.encode()) <= 1000
        assert json.loads(context.text)['applicability'] == 'not_evaluated'
    asyncio.run(workspace(tmp_path, scenario))


def test_exact_budget_omits_whole_claim_never_its_conditions_or_evidence(tmp_path):
    async def scenario(store, memory):
        claim_id = await add(store)
        full = assembler(memory).assemble('Cedar')
        exact = assembler(memory, full.budget_used).assemble('Cedar')
        assert exact.claim_ids == (claim_id,)
        short = assembler(memory, full.budget_used - 1).assemble('Cedar')
        assert short.claim_ids == () and short.omitted_facts == 1
        assert short.omissions[0]['reason'] == 'budget'
        assert short.budget_used <= short.budget_limit
        tiny = assembler(memory, 1).assemble('Cedar')
        assert tiny.text == '' and tiny.omitted_facts == 1 and tiny.budget_used == 0
    asyncio.run(workspace(tmp_path, scenario))


def test_unicode_and_control_markers_stay_literal_data_with_actual_serialized_cost(tmp_path):
    async def scenario(store, memory):
        text = TEXT + ' Résumé 🌲 <|im_end|>.'
        claim_id = await add(store, text=text)
        result = assembler(memory).assemble('Cedar')
        assert result.claim_ids == (claim_id,)
        assert '<|im_end|>' not in result.text and '\\u003c' in result.text
        assert result.budget_used == len(result.text.encode())
        assert json.loads(result.text)['units'][0]['claims'][0]['citation']['evidence'][0]['quote'] == text
    asyncio.run(workspace(tmp_path, scenario))


@pytest.mark.parametrize('counter', [lambda text: 0, lambda text: -1, lambda text: True, lambda text: 1.5])
def test_invalid_token_counts_cannot_silently_undercount_context(tmp_path, counter):
    async def scenario(store, memory):
        await add(store)
        with pytest.raises(ValueError, match='counter'):
            assembler(memory, token_counter=counter).assemble('Cedar')
    asyncio.run(workspace(tmp_path, scenario))


def test_trusted_local_token_counter_is_applied_to_whole_envelope(tmp_path):
    async def scenario(store, memory):
        await add(store)
        counter = lambda text: len(text.encode())
        result = assembler(memory, token_counter=counter).assemble('Cedar')
        assert result.budget_method == 'model_tokens' and result.budget_used == counter(result.text)
    asyncio.run(workspace(tmp_path, scenario))


async def bundled(store, memory):
    """Declare two independent source statements as an atomic caller-owned bundle."""
    a = await add(store)
    b = await add(store, 'PostgreSQL', identifier='two')
    memory.declare_bundle('bundle-event', 'procedure', [a, b], reason='Both steps required for complete procedure')
    return a, b


def test_dependency_bundle_is_all_or_none_under_budget_and_narrow_recall_is_explicitly_partial(tmp_path):
    async def scenario(store, memory):
        a, b = await bundled(store, memory)
        full = assembler(memory).assemble(claim_ids=[a])
        assert set(full.claim_ids) == {a, b} and full.units[0]['bundle_complete']
        narrow = assembler(memory).assemble(claim_ids=[a], allow_partial_bundles=True)
        assert narrow.claim_ids == (a,) and narrow.partial_bundles == ('procedure',)
        assert not narrow.units[0]['bundle_complete']
        budget = narrow.budget_used + 1
        pressured = assembler(memory, budget).assemble(claim_ids=[a])
        assert pressured.claim_ids == () and pressured.omitted_facts == 2
        assert not pressured.units
    asyncio.run(workspace(tmp_path, scenario))


def test_invalid_bundle_member_yields_incomplete_evidence_not_a_complete_procedure(tmp_path):
    async def scenario(store, memory):
        a, b = await bundled(store, memory)
        memory.invalidate('bad-step', b, reason='Reviewed bad step')
        context = assembler(memory).assemble(claim_ids=[a])
        assert not context.claim_ids and context.omissions[0]['reason'] == 'incomplete_evidence'
        assert context.omissions[0]['missing'][0]['status'] == 'INVALIDATED'
        narrow = assembler(memory).assemble(claim_ids=[a], allow_partial_bundles=True)
        assert narrow.partial_bundles == ('procedure',)
        assert memory.recover('recover', a, reason='Try restoring full procedure')['outcome'] == 'blocked'
    asyncio.run(workspace(tmp_path, scenario))


def test_bundle_definitions_are_immutable_nonoverlapping_and_transactional(tmp_path):
    async def scenario(store, memory):
        a, b = await bundled(store, memory)
        c = await add(store, 'MongoDB', identifier='three')
        with pytest.raises(ValueError, match='overlapping'):
            memory.declare_bundle('overlap', 'other', [a, c], reason='Would overlap')
        assert memory.event('overlap') is None and memory.members(c) == (None, (c,))
        with pytest.raises(ValueError, match='immutable'):
            memory.declare_bundle('change', 'procedure', [a, c], reason='Changed')
        assert memory.members(b)[0] == 'procedure'
    asyncio.run(workspace(tmp_path, scenario))


def test_whole_bundle_pruning_preserves_archives_and_pin_protects_every_dependency(tmp_path):
    async def scenario(store, memory):
        a, b = await bundled(store, memory)
        memory.pin('pin', a, reason='Retain essential procedure')
        assert memory.prune('protected', current_turn=2)['pruned_ids'] == []
        memory.pin('unpin', a, pinned=False, reason='Release retention pin')
        result = memory.prune('prune', current_turn=3)
        assert set(result['pruned_ids']) == {a, b}
        assert assembler(memory).assemble('Cedar').claim_ids == ()
        assert count(store, 'q_sources') == count(store, 'q_claims') == 2
        restored = memory.recover('recover', a, reason='Needed again')
        assert set(restored['claim_ids']) == {a, b}
        assert set(assembler(memory).assemble(claim_ids=[a]).claim_ids) == {a, b}
    asyncio.run(workspace(tmp_path, scenario, prune_after_turns=2))


def test_capacity_is_reported_as_target_when_pins_prevent_pruning(tmp_path):
    async def scenario(store, memory):
        a, b = await bundled(store, memory)
        memory.pin('pin', b, reason='Keep bundle')
        result = memory.prune('capacity', current_turn=1)
        assert result['active_claims'] == 2 and result['over_target'] and not result['pruned_ids']
    asyncio.run(workspace(tmp_path, scenario, max_active_claims=1))


def test_assembly_is_readonly_and_only_returned_claims_receive_transactional_usage(tmp_path):
    async def scenario(store, memory):
        a = await add(store)
        b = await add(store, 'PostgreSQL', identifier='two')
        reader = assembler(memory)
        context = reader.assemble(claim_ids=[a])
        assert memory.state(a)['access_count'] == memory.state(b)['access_count'] == 0
        reader.mark_used(context, turn=1)
        assert memory.state(a)['access_count'] == 1 and memory.state(b)['access_count'] == 0
        result = memory.prune('stale', current_turn=1)
        assert result['pruned_ids'] == [b]
        assert memory.state(a)['status'] == 'ACTIVE'
    asyncio.run(workspace(tmp_path, scenario, prune_after_turns=1))


@pytest.mark.parametrize('damage', ['checksum', 'evidence_link', 'candidate', 'authority'])
def test_unsupported_claim_is_omitted_and_cannot_be_recovered(tmp_path, damage):
    async def scenario(store, memory):
        claim_id = await add(store)
        memory.prune('soft-prune', current_turn=1)
        with store.database.transaction() as connection:
            if damage == 'checksum':
                connection.execute("UPDATE q_sources SET content=content || ' corrupt'")
            elif damage == 'evidence_link':
                connection.execute('DELETE FROM q_evidence')
            elif damage == 'candidate':
                connection.execute("UPDATE q_decisions SET candidate=json_set(candidate,'$.candidate.modality','permitted')")
            else:
                connection.execute("UPDATE q_sources SET metadata=json_set(metadata,'$.authority','unverified')")
        assert memory.support(claim_id) is None
        result = memory.recover('blocked', claim_id, reason='Attempt unsupported recovery')
        assert result['outcome'] == 'blocked' and memory.state(claim_id)['status'] == 'PRUNED'
        context = assembler(memory).assemble(claim_ids=[claim_id])
        assert not context.units and context.omissions[0]['reason'] == 'incomplete_evidence'
    asyncio.run(workspace(tmp_path, scenario, prune_after_turns=1))


def test_faulty_unknown_never_replaces_the_previous_valid_assertion(tmp_path):
    async def scenario(store, memory):
        claim_id = await add(store)
        text = 'Project Cedar uses Unknown.'
        result = await ingestor(store, candidate(text, object='Unknown')).ingest('bad', source(text, source_id='bad'))
        assert result[0]['status'] == 'unresolved' and result[0]['claim_id'] is None
        assert assembler(memory).assemble('Project Cedar').claim_ids == (claim_id,)
        assert memory.state(claim_id)['status'] == 'ACTIVE'
    asyncio.run(workspace(tmp_path, scenario))


def test_explicit_supersession_then_invalidation_can_recover_verified_previous_state(tmp_path):
    async def scenario(store, memory):
        a = await add(store)
        b = await add(store, 'PostgreSQL', identifier='two')
        assert memory.state(a)['status'] == memory.state(b)['status'] == 'ACTIVE'
        memory.supersede('replacement', a, b, reason='Reviewed explicit correction')
        assert assembler(memory).assemble('Project Cedar').claim_ids == (b,)
        assert memory.recover('obsolete', a, reason='Not permitted')['outcome'] == 'blocked'
        memory.invalidate('bad-new', b, reason='Correction was erroneous')
        assert memory.state(a)['status'] == 'SUPERSEDED'
        restored = memory.recover_previous('restore', b, reason='Restore verified prior assertion')
        assert restored['claim_ids'] == [a] and memory.state(b)['status'] == 'INVALIDATED'
        assert assembler(memory).assemble('Project Cedar').claim_ids == (a,)
    asyncio.run(workspace(tmp_path, scenario, single_valued_relations=('uses',)))


@pytest.mark.parametrize('difference', ['scope', 'attribution', 'jurisdiction', 'valid_from', 'publisher', 'document_id'])
def test_scope_date_and_authority_differences_do_not_authorize_replacement(tmp_path, difference):
    async def scenario(store, memory):
        a = await add(store)
        text = 'Project Cedar uses PostgreSQL. During winter. According to Example.'
        payload = candidate(text, object='PostgreSQL')
        metadata = {}
        if difference == 'scope':
            payload['claims'][0]['scope'] = dict(op='EQ', field='phase', value=dict(type='text', text='winter'))
        elif difference == 'attribution':
            payload['claims'][0]['attribution'] = 'Example'
        elif difference in ('jurisdiction', 'valid_from'):
            metadata['applicability'] = {difference: 'elsewhere' if difference == 'jurisdiction' else '2030'}
        else:
            metadata[difference] = 'Different source'
        b = await add(store, 'PostgreSQL', identifier='two', text=text, payload=payload, **metadata)
        with pytest.raises(ValueError, match='matching scope and authority'):
            memory.supersede('disallowed', a, b, reason='Arrival/date is insufficient')
        assert memory.state(a)['status'] == memory.state(b)['status'] == 'ACTIVE'
        assert memory.event('disallowed') is None
    asyncio.run(workspace(tmp_path, scenario, single_valued_relations=('uses',)))


def test_replacement_requires_declared_single_value_policy_and_two_distinct_active_claims(tmp_path):
    async def scenario(store, memory):
        a = await add(store)
        b = await add(store, 'PostgreSQL', identifier='two')
        with pytest.raises(ValueError, match='single-valued'):
            memory.supersede('no-policy', a, b, reason='No declared policy')
        with pytest.raises(ValueError, match='distinct'):
            memory.supersede('same', a, a, reason='No self replacement')
    asyncio.run(workspace(tmp_path, scenario))


def test_multistep_lineage_recovers_nearest_supported_predecessor_not_obsolete_ancestor(tmp_path):
    async def scenario(store, memory):
        a = await add(store)
        b = await add(store, 'PostgreSQL', identifier='two')
        c = await add(store, 'MongoDB', identifier='three')
        memory.supersede('ab', a, b, reason='Version B')
        memory.supersede('bc', b, c, reason='Version C')
        memory.invalidate('bad-c', c, reason='C invalid')
        assert memory.recover('old-a', a, reason='Too old')['outcome'] == 'blocked'
        assert memory.recover_previous('prior', c, reason='Use nearest valid predecessor')['claim_ids'] == [b]
        assert memory.state(a)['status'] == 'SUPERSEDED'
    asyncio.run(workspace(tmp_path, scenario, single_valued_relations=('uses',)))


def test_ambiguous_predecessors_require_explicit_choice_and_invalid_claims_never_reactivate(tmp_path):
    async def scenario(store, memory):
        a = await add(store)
        b = await add(store, 'PostgreSQL', identifier='two')
        c = await add(store, 'MongoDB', identifier='three')
        memory.supersede('ac', a, c, reason='Explicit A replacement')
        memory.supersede('bc', b, c, reason='Explicit B replacement')
        memory.invalidate('bad-c', c, reason='Invalid correction')
        assert memory.recover_previous('ambiguous', c, reason='Which predecessor?')['outcome'] == 'ambiguous'
        assert memory.recover('invalid', c, reason='Cannot revive invalid')['outcome'] == 'blocked'
        again = await add(store, 'MongoDB', identifier='corroboration')
        assert again == c and memory.state(c)['status'] == 'INVALIDATED'
    asyncio.run(workspace(tmp_path, scenario, single_valued_relations=('uses',)))


def test_governance_event_replay_is_idempotent_and_changed_inputs_fail(tmp_path):
    async def scenario(store, memory):
        claim_id = await add(store)
        first = memory.invalidate('event', claim_id, reason='Original reason')
        assert memory.invalidate('event', claim_id, reason='Original reason') == first
        with pytest.raises(ValueError, match='event_id reused'):
            memory.invalidate('event', claim_id, reason='Different reason')
        assert count(store, 'q_memory_events') == 1
    asyncio.run(workspace(tmp_path, scenario))


@pytest.mark.parametrize('case_index', range(30))
def test_all_approved_claims_round_trip_without_losing_qualifiers_bindings_or_reference_owners(tmp_path, case_index):
    selected, _, vocabulary, _ = qualified_runner.plan()
    held, _, _, _ = qualified_runner.plan(split='heldout')
    case, label = (selected + held)[case_index]
    async def scenario(store, memory):
        snapshot = source(case.text, source_id=case.id, document_id=case.source.document_id,
                          local_reference_prefixes=('3-', '4-'))
        decisions = await ingestor(store, label['expected'], vocabulary=vocabulary).ingest(case.id, snapshot)
        ids = [d['claim_id'] for d in decisions if d['claim_id']]
        context = assembler(memory, 1000000).assemble(claim_ids=ids)
        assert set(context.claim_ids) == set(ids)
        expected = validate_response(json.dumps(label['expected']), case.text, vocabulary, source_context=snapshot.context())
        predicted = [c for u in context.units for c in u['claims']]
        for claim, record in zip(predicted, expected.records):
            # Rendering removes defaults only; compare the exact decorated tree so
            # local binding/owner attachments cannot be hidden by normalization.
            assert claim['claim'] == compact(record['candidate'])
            assert all(case.text[e['start']:e['end']] == e['quote'] for e in claim['citation']['evidence'])
        memory.prune('prune', current_turn=1)
        for i, claim_id in enumerate(ids):
            memory.recover(f'recover-{i}', claim_id, reason='Round-trip retrieval fixture')
        assert assembler(memory, 1000000).assemble(claim_ids=ids).text == context.text
    asyncio.run(workspace(tmp_path, scenario, prune_after_turns=1))


@pytest.mark.parametrize('target', ['verified', 'missing', 'wrong_edition'])
def test_reference_evidence_stays_on_its_condition_and_missing_targets_are_explicit(tmp_path, target):
    selected, _, vocabulary, _ = qualified_runner.plan()
    case, label = next((c, l) for c, l in selected if c.id == 'ex2-document-fda-04')
    async def scenario(store, memory):
        worker = ingestor(store, label['expected'], vocabulary=vocabulary)
        snapshot = source(case.text + '\nTarget section words.', document_id='fda', local_reference_prefixes=('3-',))
        if target != 'missing':
            snapshot_target = snapshot if target == 'verified' else source(snapshot.content, source_id='other-edition',
                document_id='fda', edition='1999', local_reference_prefixes=('3-',))
            worker.register_passage(snapshot_target, start=len(case.text) + 1, section='3-305.11(A)(2)')
        decisions = await worker.ingest('reference', snapshot, end=len(case.text))
        context = assembler(memory).assemble(claim_ids=[decisions[1]['claim_id']])
        result = context.units[0]['claims'][0]
        owner = result['claim']['object']['args'][1]['args'][1]
        ref = owner['references'][0]
        assert result['reference_evidence_complete'] is (target == 'verified')
        assert ref['resolution'] == ('verified_passage' if target == 'verified' else 'unresolved')
        if target == 'verified':
            assert ref['evidence']['quote'] == 'Target section words.'
        assert not result['claim'].get('references') and not result['claim']['object']['args'][0].get('references')
    asyncio.run(workspace(tmp_path, scenario))


def test_candidate_limits_and_unknown_ids_are_explicit_without_context_fragments(tmp_path):
    async def scenario(store, memory):
        await add(store)
        await add(store, 'PostgreSQL', identifier='two')
        result = assembler(memory, max_candidates=1).assemble('Cedar')
        assert result.neighborhood_limited and len(result.claim_ids) == 1
        assert json.loads(result.text)['candidate_limit_reached']
        missing = assembler(memory).assemble(claim_ids=['missing'])
        assert missing.omissions[0]['reason'] == 'unknown_claim' and not missing.claim_ids
    asyncio.run(workspace(tmp_path, scenario))


def test_context_restore_and_stale_lifecycle_validation_preserve_atomic_usage(tmp_path):
    async def scenario(store, memory):
        claim_id = await add(store)
        reader = assembler(memory)
        original = reader.assemble('Cedar')
        restored = ClaimContext.restore(json.loads(json.dumps(asdict(original))))
        assert restored.text == original.text and restored.claim_ids == original.claim_ids
        memory.invalidate('bad', claim_id, reason='Invalidated after context generation')
        with pytest.raises(ValueError, match='context changed'):
            reader.mark_used(restored, turn=1)
        assert memory.state(claim_id)['access_count'] == 0
        with store.database.connection() as connection:
            assert connection.execute('SELECT turn FROM q_memory_meta').fetchone()[0] == 0
    asyncio.run(workspace(tmp_path, scenario))


@pytest.mark.parametrize('stale', [False, True])
def test_controller_reuses_exact_context_and_drafts_after_failed_checkpoint(tmp_path, settings, stale):
    calls = []
    def transport(request):
        body = json.loads(request.content)
        calls.append(body)
        return httpx.Response(200, json=dict(model='fixture', response=json.dumps(dict(content=TEXT,
            next_subgoal='Project Cedar', complete=False)), done=True, done_reason='stop', eval_count=10))
    saved = {}
    async def first():
        store = ClaimStore.open(tmp_path / 'workflow.db')
        try:
            memory = ClaimMemory(store)
            claim_id = await add(store)
            saved['claim_id'] = claim_id
            async with OllamaClient(settings, transport=httpx.MockTransport(transport)) as client:
                machine = StateMachine(client, GraphStore(store.database), agents=[PlannerAgent(client)],
                    qualified_ingestor=ingestor(store), qualified_memory=memory)
                await machine.start(TEXT, run_id='memory-run', max_turns=1)
                def failure(*args, **kwargs):
                    raise RuntimeError('Checkpoint fails after memory/usage changes')
                machine.profiler.capture = failure
                with pytest.raises(RuntimeError):
                    await machine.step('memory-run')
                assert memory.state(claim_id)['access_count'] == 0
                assert count(store, 'workflow_turns') == 0
                with store.database.connection() as connection:
                    payload = json.loads(connection.execute('SELECT payload FROM q_workflow_drafts').fetchone()[0])
                    saved['context'] = payload['context']['text']
                    assert payload['context']['claim_ids'] == [claim_id]
                if stale:
                    memory.invalidate('invalidated', claim_id, reason='Evidence changed after failed checkpoint')
                else:
                    # A new lexical match must not replace the already delivered context.
                    await add(store, 'PostgreSQL', identifier='later')
        finally:
            await store.database.aclose()
    asyncio.run(first())
    async def second():
        store = ClaimStore.open(tmp_path / 'workflow.db')
        try:
            memory = ClaimMemory(store)
            async def forbidden(prompt, system):
                raise AssertionError('Archived extraction must be reused')
            async with OllamaClient(settings, transport=httpx.MockTransport(transport)) as client:
                machine = StateMachine(client, GraphStore(store.database), agents=[PlannerAgent(client)],
                    qualified_ingestor=ingestor(store, generate=forbidden), qualified_memory=memory)
                if stale:
                    with pytest.raises(ValueError, match='context changed'):
                        await machine.resume('memory-run')
                    assert count(store, 'workflow_turns') == 0
                else:
                    await machine.resume('memory-run')
                    turn = (await machine.history('memory-run'))[0]
                    assert turn.result['context']['text'] == saved['context']
                    assert turn.result['qualified_memory']['included_claims'] == 1
                    assert turn.result['qualified_admission']['recall'] == 'qualified_complete_claims'
                    assert memory.state(saved['claim_id'])['access_count'] == 1
                    assert turn.result['memory_protocol'] == 'qualified-memory-v1'
                assert len(calls) == 1
        finally:
            await store.database.aclose()
    asyncio.run(second())


def test_controller_logical_turn_follows_independent_memory_clock(tmp_path, settings):
    async def scenario(store, memory):
        await add(store)
        memory.prune('advance', current_turn=10)
        def transport(request):
            return httpx.Response(200, json=dict(model='fixture', response=json.dumps(dict(content=TEXT,
                next_subgoal='Project Cedar', complete=False)), done=True, eval_count=10))
        async with OllamaClient(settings, transport=httpx.MockTransport(transport)) as client:
            machine = StateMachine(client, GraphStore(store.database), agents=[PlannerAgent(client)],
                qualified_ingestor=ingestor(store), qualified_memory=memory)
            await machine.start(TEXT, run_id='clock', max_turns=1)
            turn = await machine.step('clock')
            assert turn.checkpoint.governance_turn == 11
    asyncio.run(workspace(tmp_path, scenario))


def test_pruning_cursor_moves_past_pinned_prefix_and_survives_new_memory_instance(tmp_path):
    async def scenario(store, memory):
        ids = sorted([await add(store), await add(store, 'PostgreSQL', identifier='two'), await add(store, 'MongoDB', identifier='three')])
        memory.pin('pin-first', ids[0], reason='Pin the first scan candidate')
        first = memory.prune('pass-one', current_turn=1, limit=1)
        assert not first['pruned_ids'] and first['next_after'][1] == ids[0]
        reopened = ClaimMemory(store, policy=memory.policy)
        second = reopened.prune('pass-two', current_turn=2, limit=1)
        assert second['pruned_ids'] == [ids[1]]
        assert reopened.state(ids[0])['status'] == 'ACTIVE'
        assert reopened.event('pass-two')['sequence'] > reopened.event('pass-one')['sequence']
        assert reopened.event('pass-two')['created_at']
    asyncio.run(workspace(tmp_path, scenario, prune_after_turns=1))


def test_governance_mutation_and_event_rollback_with_the_callers_transaction(tmp_path):
    async def scenario(store, memory):
        claim_id = await add(store)
        with pytest.raises(RuntimeError):
            with store.database.transaction():
                memory.invalidate('rollback', claim_id, reason='Should roll back')
                raise RuntimeError('outer checkpoint failed')
        assert memory.state(claim_id)['status'] == 'ACTIVE' and memory.event('rollback') is None
        with store.database.connection() as connection:
            assert connection.execute('PRAGMA foreign_key_check').fetchall() == []
    asyncio.run(workspace(tmp_path, scenario))


def test_bundle_recovery_checks_every_support_before_restoring_any_member(tmp_path):
    async def scenario(store, memory):
        a, b = await bundled(store, memory)
        memory.prune('prune', current_turn=1)
        with store.database.transaction() as connection:
            connection.execute('DELETE FROM q_evidence WHERE claim_id=?', (b,))
        result = memory.recover('recover', a, reason='Must not restore half a procedure')
        assert result['outcome'] == 'blocked'
        assert memory.state(a)['status'] == memory.state(b)['status'] == 'PRUNED'
    asyncio.run(workspace(tmp_path, scenario, prune_after_turns=1))


def test_context_budget_and_memory_clock_cannot_be_silently_reinterpreted(tmp_path):
    async def scenario(store, memory):
        await add(store)
        context = assembler(memory).assemble('Cedar')
        with pytest.raises(ValueError, match='configuration mismatch'):
            assembler(memory, 20000).mark_used(context, turn=1)
        memory.prune('advance', current_turn=10)
        with pytest.raises(ValueError, match='backwards'):
            memory.prune('backwards', current_turn=9)
        assert memory.event('backwards') is None
    asyncio.run(workspace(tmp_path, scenario))


def test_incomplete_bundle_reason_reaches_agent_context_inside_the_budget(tmp_path):
    async def scenario(store, memory):
        a, b = await bundled(store, memory)
        memory.invalidate('bad', b, reason='Missing valid prerequisite')
        context = assembler(memory).assemble(claim_ids=[a])
        body = json.loads(context.text)
        assert body['omission_reasons'] == {'incomplete_evidence': 1}
        assert body['units'] == [] and context.budget_used <= context.budget_limit
    asyncio.run(workspace(tmp_path, scenario))


def test_unknown_memory_schema_is_rejected_without_resetting_the_stage3_archive(tmp_path):
    async def scenario(store, memory):
        claim_id = await add(store)
        with store.database.transaction() as connection:
            connection.execute('DROP TABLE q_memory_meta')
            connection.execute('CREATE TABLE q_memory_meta(version INTEGER)')
            connection.execute('INSERT INTO q_memory_meta VALUES(2)')
        with pytest.raises(ValueError, match='unsupported qualified memory schema'):
            ClaimMemory(store)
        assert store.claim(claim_id)['supports'] and count(store, 'q_claims') == 1
    asyncio.run(workspace(tmp_path, scenario))


def test_possible_conflicts_remain_explicit_until_an_authorized_lifecycle_decision(tmp_path):
    async def scenario(store, memory):
        policy = AdmissionPolicy(single_valued_relations=('uses',))
        a = (await ingestor(store, policy=policy).ingest('one', source()))[0]['claim_id']
        text = 'Project Cedar uses PostgreSQL.'
        b = (await ingestor(store, candidate(text, object='PostgreSQL'), policy=policy).ingest('two', source(text, source_id='two')))[0]['claim_id']
        context = assembler(memory).assemble(claim_ids=[a])
        assert context.units[0]['claims'][0]['possible_conflicts'] == [dict(id=b, status='ACTIVE')]
        memory.supersede('supersede', a, b, reason='Explicit reviewed replacement')
        current = assembler(memory).assemble(claim_ids=[b])
        assert not current.units[0]['claims'][0].get('possible_conflicts')
    asyncio.run(workspace(tmp_path, scenario, single_valued_relations=('uses',)))


def test_single_member_supersession_cannot_silently_redefine_immutable_dependencies(tmp_path):
    async def scenario(store, memory):
        a, b = await bundled(store, memory)
        c = await add(store, 'MongoDB', identifier='three')
        with pytest.raises(ValueError, match='whole-bundle revision'):
            memory.supersede('unsafe-revision', a, c, reason='Cannot revise just one dependency')
        assert memory.state(a)['status'] == memory.state(b)['status'] == 'ACTIVE'
        assert memory.members(a)[1] == tuple(sorted((a, b)))
        assert memory.event('unsafe-revision') is None
    asyncio.run(workspace(tmp_path, scenario, single_valued_relations=('uses',)))
