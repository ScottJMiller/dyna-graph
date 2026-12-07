"""Offline qualified-claim contract, scoring, source evidence and runner regressions."""

import asyncio
import copy
import json
from pathlib import Path
import shutil

import httpx
import pytest
from pydantic import ValidationError

from benchmarks.extraction import qualified_runner as runner
from benchmarks.extraction.corpus import DOCUMENT_CORPUS, digest, load_corpus
from src.config import Settings
from src.extraction.claim_extractor import ClaimExtractor, instructions
from src.extraction.claim_parser import ClaimValidationError, canonical, fingerprint, structural_scores, validate_response
from src.models.claims import Candidates
from src.network.ollama_client import GenerationResult, OllamaClient


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    async def forbidden(*args, **kwargs):
        raise AssertionError('qualified tests cannot call real HTTP')
    monkeypatch.setattr(httpx.AsyncHTTPTransport, 'handle_async_request', forbidden)


@pytest.fixture
def data():
    selected, manifest, vocabulary, _ = runner.plan()
    held, _, _, _ = runner.plan(split='heldout')
    return selected + held, manifest, vocabulary


def reply(response, **changes):
    values = dict(node='fixture-worker', model='fixture-model', response=response, latency_ms=0.0,
                  node_latency_ms=0.0, server_duration_ms=None, generated_tokens=10,
                  prompt_tokens=20, failed_attempts=(), done_reason='stop', error=None, http_status=None)
    values.update(changes)
    return GenerationResult(**values)


def sample(data, case_id='ex2-document-fda-04'):
    rows, _, vocabulary = data
    case, label = next((c, l) for c, l in rows if c.id == case_id)
    return case, copy.deepcopy(label['expected']), vocabulary


def validate(case, payload, vocabulary):
    return validate_response(json.dumps(payload), case.text, vocabulary,
                             source_context=dict(document_id=case.source.document_id, edition='fixture edition', local_reference_prefixes=('3-', '4-')))


def test_all_thirty_draft_labels_validate_without_unmapped_terms(data):
    rows, manifest, vocabulary = data
    assert len(rows) == 30 and manifest['claims'] == 99 and manifest['unresolved'] == 3
    assert len({case.source.document_id for case, _ in rows}) == 5
    for case, label in rows:
        report = validate(case, label['expected'], vocabulary)
        assert not report.issues
        assert all(record['validation'] == 'validated' for record in report.records)
    assert digest(DOCUMENT_CORPUS) == '469dab1d673681e3b617096325d4e4698bed83cf0b56753c606c216bf98f7ef2'


def test_reference_is_owned_by_protection_condition_and_never_resolved_by_model(data):
    case, payload, vocabulary = sample(data)
    report = validate(case, payload, vocabulary)
    node = report.records[1]['candidate']['object']['args'][1]['args'][1]
    assert node['field'] == 'overhead_protection' and node['node_id']
    reference = node['references'][0]
    assert reference['resolution'] == 'unresolved'
    assert reference['target'] == dict(document_id='fda', edition='fixture edition',
                                      section='3-305.11(A)(2)', passage_id=None)
    assert not report.records[1]['candidate']['references']
    assert not report.records[1]['candidate']['object']['args'][0]['references']


@pytest.mark.parametrize('attack', ['metadata', 'node_id', 'invented_reference_target', 'kind_modality',
                                   'double_negation', 'bad_span', 'ungrounded_subject', 'ungrounded_value',
                                   'ungrounded_attribution', 'ungrounded_clock', 'unbound_role',
                                   'quantity_number', 'quantity_unit', 'not_arity', 'empty_group', 'depth'])
def test_invalid_candidates_fail_closed(data, attack):
    case, payload, vocabulary = sample(data)
    claim = payload['claims'][1]
    node = claim['object']['args'][1]['args'][1]
    if attack == 'metadata':
        payload['source_document'] = 'invented'
    elif attack == 'node_id':
        node['node_id'] = 'model-assigned-id'
    elif attack == 'invented_reference_target':
        node['references'][0]['target'] = {'document_id': 'fake'}
    elif attack == 'kind_modality':
        claim['kind'] = 'observation'
    elif attack == 'double_negation':
        claim['polarity'] = 'negative'
    elif attack == 'bad_span':
        claim['evidence'][0]['end'] = 100000
    elif attack == 'ungrounded_subject':
        claim['subject'] = 'Invisible submarine'
    elif attack == 'ungrounded_value':
        node['value']['text'] = 'Imaginary protection'
    elif attack == 'ungrounded_attribution':
        claim['attribution'] = 'Invented study'
    elif attack == 'ungrounded_clock':
        claim['timing'] = dict(relation='before', origin='invented clock')
    elif attack == 'unbound_role':
        node['binding'] = 'imaginary_employee'
    elif attack in ('quantity_number', 'quantity_unit'):
        case, payload, vocabulary = sample(data, 'ex2-document-faa-01')
        node = payload['claims'][0]['object']['args'][0]
        if attack == 'quantity_number':
            node['value']['amount'] = 88.0
        else:
            node['value']['unit'] = 'mph'  # Both units occur, but 87 mph is not the quoted pair.
    elif attack == 'not_arity':
        claim['object']['op'] = 'NOT'
    elif attack == 'empty_group':
        claim['object']['args'] = []
    elif attack == 'depth':
        for _ in range(10):
            claim['object'] = dict(op='NOT', args=[claim['object']])
    with pytest.raises((ValueError, ValidationError)):
        validate(case, payload, vocabulary)


@pytest.mark.parametrize('raw', ['{"claims":[],"claims":[]}', '{"claims":[],"x":NaN}', '[' * 60 + ']' * 60, 'x' * 65537])
def test_duplicate_nonfinite_deep_and_oversized_json_are_rejected(raw):
    with pytest.raises(ValueError):
        validate_response(raw, 'source', dict(relations=[], fields=[], units={}, number_words={}))


def test_unmapped_vocabulary_is_retained_as_unresolved_not_silently_accepted(data):
    case, payload, vocabulary = sample(data)
    payload['claims'][0]['relation'] = 'unregistered_relation'
    report = validate(case, payload, vocabulary)
    assert report.issues[0]['kind'] == 'unmapped_relation'
    assert report.records[0]['validation'] == 'unresolved'
    assert report.candidates.claims[0].relation == 'unregistered_relation'


def test_condition_reordering_preserves_identity_but_reference_movement_does_not(data):
    case, payload, vocabulary = sample(data)
    original = Candidates.model_validate(payload).claims[1]
    reordered = original.model_copy(deep=True)
    reordered.object.args.reverse()
    assert fingerprint(original) == fingerprint(reordered)
    moved = original.model_copy(deep=True)
    reference = moved.object.args[1].args[1].references.pop()
    moved.references.append(reference)
    assert fingerprint(original) != fingerprint(moved)
    metrics = structural_scores([original], [moved])
    assert not metrics['exact'] and metrics['fn'] == 1 and metrics['fp'] == 1


@pytest.mark.parametrize('field', ['modality', 'polarity', 'scope', 'requires', 'exceptions', 'timing', 'attribution', 'applicability', 'bindings'])
def test_qualification_loss_changes_identity(data, field):
    rows, _, _ = data
    claims = [Candidates.model_validate(label['expected']).claims for _, label in rows]
    original = next((claim for group in claims for claim in group
                     if getattr(claim, field) and field not in ('polarity', 'applicability')), claims[0][0])
    changed = original.model_copy(deep=True)
    if field == 'modality':
        changed.modality = 'recommended' if original.modality != 'recommended' else 'required'
    elif field == 'polarity':
        changed.polarity = 'negative' if original.polarity == 'positive' else 'positive'
    elif field == 'applicability':
        changed.applicability.jurisdiction = 'different scope'
    elif field in ('exceptions', 'bindings'):
        setattr(changed, field, [])
    else:
        setattr(changed, field, None)
    assert fingerprint(original) != fingerprint(changed)


def test_both_cooling_deadlines_share_origin_and_faa_binds_same_structure(data):
    _, payload, _ = sample(data, 'ex2-document-fda-00')
    atoms = [atom for milestone in payload['claims'][0]['object']['args'] for atom in milestone['args']]
    assert {atom['timing']['origin'] for atom in atoms} == {'from 57ºC (135ºF)'}
    assert {atom['timing']['limit']['amount'] for atom in atoms} == {2.0, 6.0}
    _, payload, _ = sample(data, 'ex2-document-faa-02')
    assert {a['binding'] for a in payload['claims'][0]['object']['args'][1]['args']} == {'structure'}


def test_fake_provider_correction_preserves_costs_and_failed_is_not_empty_success(data):
    case, payload, vocabulary = sample(data)
    for mode in ('corrected', 'failed', 'aborted', 'truncated'):
        seen = []
        async def generate(prompt, system):
            seen.append((prompt, system))
            assert json.JSONDecoder().raw_decode(prompt)[0] == {'message': case.text}
            assert case.id not in prompt and 'case_id' not in system
            if mode == 'failed' or len(seen) == 1:
                if mode == 'aborted':
                    return reply(None, error='token_repeat_limit', http_status=500, prompt_tokens=None, generated_tokens=None)
                return reply('not JSON', done_reason='length' if mode == 'truncated' else 'stop')
            return reply(json.dumps(payload))
        result = asyncio.run(ClaimExtractor(generate, vocabulary).extract(case.text))
        assert len(result.attempts) == 2
        assert (result.validation is None) == (mode == 'failed')
        assert result.attempts[0].prompt_tokens is None if mode == 'aborted' else result.attempts[0].prompt_tokens == 20


def synthetic_generator(data, mode='correct'):
    rows, _, _ = data
    mapping = {case.text: label['expected'] for case, label in rows}
    calls = []
    async def generate(prompt, system):
        message, _ = json.JSONDecoder().raw_decode(prompt)
        assert set(message) == {'message'}
        calls.append(message['message'])
        if mode == 'cancel':
            raise asyncio.CancelledError()
        if mode == 'fatal':
            raise RuntimeError('fixture interruption')
        if mode == 'invalid':
            return reply('invalid')
        return reply(json.dumps(mapping[message['message']]), prompt_tokens=None if mode == 'missing' else 20)
    return generate, calls


def execute(data, output, mode='correct', split='development'):
    generate, calls = synthetic_generator(data, mode)
    manifest = asyncio.run(runner.run(output, execute=True, split=split,
        reviewed_annotations_sha256=data[1]['annotations_sha256'], allow_heldout=split == 'heldout',
        generate=generate, provenance='synthetic'))
    return manifest, calls


@pytest.mark.parametrize('split,count', [('development', 18), ('heldout', 12)])
def test_complete_synthetic_bundle_replays_without_configuration_or_databases(data, tmp_path, split, count):
    output = tmp_path / 'run'
    manifest, calls = execute(data, output, split=split)
    summary = runner.analyze(output)
    assert manifest['status'] == 'COMPLETED' and len(calls) == count
    assert summary['source'] == 'synthetic' and summary['exact_case_accuracy'] == 1
    assert summary['cases'] == count and sum(item['cases'] for item in summary['by_document'].values()) == count
    assert not list(tmp_path.rglob('*.db'))
    assert (output / 'sources/fda.txt').exists() and (output / 'vocabulary.json').exists()
    with pytest.raises(FileExistsError):
        execute(data, output, split=split)


@pytest.mark.parametrize('mode', ['invalid', 'missing'])
def test_failures_and_unknown_costs_remain_in_summary(data, tmp_path, mode):
    execute(data, tmp_path / 'run', mode)
    summary = runner.analyze(tmp_path / 'run')
    if mode == 'invalid':
        assert summary['failed_outputs'] == 18 and summary['exact_case_accuracy'] == 0
        assert summary['retries'] == 18 and summary['prompt_tokens'] == 18 * 2 * 20
    else:
        assert summary['prompt_tokens'] is None and summary['prompt_counter_coverage'] == 0


@pytest.mark.parametrize('mode,status,error', [('cancel', 'CANCELLED', asyncio.CancelledError), ('fatal', 'FAILED', RuntimeError)])
def test_partial_runs_are_not_published_as_success(data, tmp_path, mode, status, error):
    with pytest.raises(error):
        execute(data, tmp_path / 'run', mode)
    manifest = json.loads((tmp_path / 'run/manifest.json').read_text())
    assert manifest['status'] == status
    with pytest.raises(ValueError):
        runner.analyze(tmp_path / 'run')


@pytest.mark.parametrize('attack', ['score', 'raw', 'source', 'labels', 'order', 'cost', 'owner', 'summary'])
def test_replay_rejects_rehashed_tampering(data, tmp_path, attack):
    output = tmp_path / 'run'
    execute(data, output)
    rows = [json.loads(line) for line in (output / 'outcomes.jsonl').read_text().splitlines()]
    if attack == 'score':
        rows[0]['score']['tp'] = 999
    elif attack == 'raw':
        rows[0]['attempts'][0]['response'] = '{"claims":[]}'
    elif attack == 'source':
        (output / 'sources/fda.txt').write_text('changed')
    elif attack == 'labels':
        (output / 'annotations.jsonl').write_text('changed')
    elif attack == 'order':
        rows.reverse()
    elif attack == 'cost':
        rows[0]['attempts'][0]['prompt_tokens'] = None
    elif attack == 'owner':
        row = next(row for row in rows if row['case_id'] == 'ex2-document-fda-04')
        candidate = row['records'][1]['candidate']
        candidate['references'] = candidate['object']['args'][1]['args'][1]['references']
        candidate['object']['args'][1]['args'][1]['references'] = []
    elif attack == 'summary':
        (output / 'summary.json').write_text('{}')
    (output / 'outcomes.jsonl').write_text(''.join(json.dumps(row) + '\n' for row in rows))
    manifest = json.loads((output / 'manifest.json').read_text())
    manifest['artifacts'] = {name: digest(output / name) for name in manifest['artifacts']}
    (output / 'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError):
        runner.analyze(output)


@pytest.mark.parametrize('kwargs', [{}, {'execute': True}, {'execute': True, 'reviewed_annotations_sha256': 'wrong'},
    {'execute': True, 'split': 'heldout', 'reviewed_annotations_sha256': json.loads((runner.DIRECTORY / 'manifest.json').read_text())['annotations_sha256']}])
def test_execution_gates_precede_configuration_and_output(tmp_path, monkeypatch, kwargs):
    def forbidden():
        raise AssertionError('execution gate must precede settings')
    monkeypatch.setattr(runner, 'get_settings', forbidden)
    with pytest.raises(ValueError):
        asyncio.run(runner.run(tmp_path / 'absent', **kwargs))
    assert not (tmp_path / 'absent').exists()


def test_plan_cli_is_offline_and_does_not_create_output(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(runner, 'get_settings', lambda: pytest.fail('plan loaded settings'))
    assert runner.main(['--output', str(tmp_path / 'absent')]) == 0
    assert 'split=development cases=18' in capsys.readouterr().out
    assert not (tmp_path / 'absent').exists()


def test_current_ollama_adapter_has_separate_bounded_budget(tmp_path):
    seen = []
    def respond(request):
        payload = json.loads(request.content)
        seen.append(payload)
        return httpx.Response(200, json=dict(model='llama3.2:3b', response='{"claims":[]}', done=True, done_reason='stop'))
    async def run():
        settings = Settings(_env_file=None, node2_ollama_url='http://192.168.1.20:11434', database_path=tmp_path / 'never.db')
        async with OllamaClient(settings, transport=httpx.MockTransport(respond)) as client:
            await client.generate_structured('source', system='schema')
            with pytest.raises(ValueError):
                await client.generate_structured('x' * 8192, system='schema')
            with pytest.raises(ValueError):
                await client.generate_json('source', system='schema', max_tokens=2048)
    asyncio.run(run())
    assert len(seen) == 1 and seen[0]['options']['num_ctx'] == 8192
    assert seen[0]['options']['num_predict'] == 2048
    assert not (tmp_path / 'never.db').exists()


@pytest.mark.parametrize('mode', ['correct', 'changed_model'])
def test_real_adapter_path_uses_mock_http_and_pins_model_identity(data, tmp_path, mode):
    rows, manifest, _ = data
    mapping = {case.text: label['expected'] for case, label in rows}
    tags, calls = [], []
    def respond(request):
        if request.url.path == '/api/version':
            return httpx.Response(200, json={'version': 'fixture-only'})
        if request.url.path == '/api/tags':
            tags.append(True)
            return httpx.Response(200, json={'models': [dict(name='llama3.2:3b', size=1000,
                digest=('b' if mode == 'changed_model' and len(tags) > 1 else 'a') * 64,
                details={'quantization_level': 'Q4_K_M'})]})
        payload = json.loads(request.content)
        message = json.loads(payload['prompt'])
        calls.append(message)
        assert payload['options']['num_ctx'] == 8192 and payload['options']['num_predict'] == 2048
        assert payload['format'] == 'json' and set(message) == {'message'}
        assert 'case_id' not in payload['system'] and 'expected' not in message
        return httpx.Response(200, json=dict(model='llama3.2:3b', response=json.dumps(mapping[message['message']]),
            done=True, done_reason='stop', prompt_eval_count=20, eval_count=10))
    async def execute():
        settings = Settings(_env_file=None, node2_ollama_url='http://192.168.1.20:11434', database_path=tmp_path / 'never.db')
        async with OllamaClient(settings, transport=httpx.MockTransport(respond)) as client:
            return await runner.run(tmp_path / 'run', execute=True, settings=settings, client=client,
                reviewed_annotations_sha256=manifest['annotations_sha256'])
    if mode == 'changed_model':
        with pytest.raises(ValueError):
            asyncio.run(execute())
        assert json.loads((tmp_path / 'run/manifest.json').read_text())['status'] == 'FAILED'
    else:
        result = asyncio.run(execute())
        assert result['status'] == 'COMPLETED' and result['inventory']['digest'] == 'a' * 64
        assert runner.analyze(tmp_path / 'run')['exact_case_accuracy'] == 1
    assert len(calls) == 18 and not (tmp_path / 'never.db').exists()


@pytest.mark.parametrize('attack', ['annotations_hash', 'source_manifest_hash', 'case_order', 'vocabulary'])
def test_plan_rejects_corrupt_or_inconsistent_annotation_identity(data, tmp_path, attack):
    directory = tmp_path / 'qualified'
    shutil.copytree(runner.DIRECTORY, directory)
    manifest = json.loads((directory / 'manifest.json').read_text())
    if attack == 'annotations_hash':
        (directory / 'annotations.jsonl').write_text('{}\n')
    elif attack == 'source_manifest_hash':
        manifest['source_manifest_sha256'] = '0' * 64
    elif attack == 'case_order':
        lines = (directory / 'annotations.jsonl').read_text().splitlines()
        (directory / 'annotations.jsonl').write_text('\n'.join(reversed(lines)) + '\n')
        manifest['annotations_sha256'] = digest(directory / 'annotations.jsonl')
    else:
        vocabulary = json.loads((directory / 'vocabulary.json').read_text())
        vocabulary['relations'] = []
        (directory / 'vocabulary.json').write_text(json.dumps(vocabulary))
        manifest['vocabulary_sha256'] = digest(directory / 'vocabulary.json')
    (directory / 'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError):
        runner.plan(directory)


def test_http_failure_after_first_attempt_preserves_that_attempt(data, tmp_path):
    _, _, vocabulary = data
    seen = []
    async def generate(prompt, system):
        seen.append(True)
        if len(seen) == 1:
            return reply('invalid JSON')
        raise RuntimeError('fixture interruption after correction')
    case, _, _ = sample(data)
    with pytest.raises(RuntimeError) as error:
        asyncio.run(ClaimExtractor(generate, vocabulary).extract(case.text))
    assert len(error.value.attempts) == 1
    assert error.value.attempts[0].response == 'invalid JSON'


def test_reference_target_identity_is_not_inferred_without_trusted_namespace(data):
    case, payload, vocabulary = sample(data)
    result = validate_response(json.dumps(payload), case.text, vocabulary,
                               source_context=dict(document_id='unrelated', edition='other edition'))
    target = result.records[1]['candidate']['object']['args'][1]['args'][1]['references'][0]['target']
    assert target['document_id'] is None and target['edition'] is None and target['passage_id'] is None


def test_all_sources_fit_current_adapter_budget_without_truncation(data):
    rows, _, vocabulary = data
    system = instructions(vocabulary)
    for case, _ in rows:
        prompt = json.dumps({'message': case.text}, ensure_ascii=False)
        correction = '\nPrevious output was invalid (invalid_candidate). Return complete valid source-grounded JSON.'
        assert len((prompt + correction + system).encode()) + 2048 + 128 <= 8192



def test_reconciliation_preserves_original_decisions_and_v1_inputs(data):
    rows, manifest, _ = data
    assert manifest['version'] == 2 and manifest['protocol'] == 'qualified-claims-v2'
    assert (manifest['accepted_cases'], manifest['confirmation_cases']) == (9, 21)
    archive = runner.DIRECTORY / 'archive/v1'
    assert json.loads((archive / 'manifest.json').read_text())['claims'] == 94
    baseline = {row['case_id']: row for row in map(json.loads, (archive / 'annotations.jsonl').read_text().splitlines())}
    for case, label in rows:
        if label['human_decision'] == 'accepted':
            assert Candidates.model_validate(label['expected']) == Candidates.model_validate(baseline[case.id]['expected'])
    receipt = json.loads((runner.DIRECTORY / 'reviews/reconciliation-2026-12-07.json').read_text())
    assert len(receipt['proposed_json_blocks']) == 36
    assert digest(runner.DIRECTORY / receipt['submission']['path']) == receipt['submission']['sha256']


def test_receipt_is_an_obligation_not_a_guard_on_refrigeration(data):
    _, payload, _ = sample(data, 'ex2-document-fda-02')
    placement = next(c for c in payload['claims'] if c['relation'] == 'placement')
    receipt = next(c for c in payload['claims'] if c['relation'] == 'receipt')
    assert placement['requires'] is None and placement['modality'] == 'required'
    assert placement['timing']['relation'] == 'after' and 'immediately' in placement['object']['text']
    assert receipt['modality'] == 'required' and receipt['references'][0]['text'] == '3-202.11(C)'
    assert not placement['references']


def test_roast_alternative_does_not_disable_all_temperature_branches(data):
    _, payload, _ = sample(data, 'ex2-document-fda-05')
    default = payload['claims'][0]
    assert default['object']['op'] == 'ANY' and len(default['object']['args']) == 3
    roast = default['object']['args'][2]
    assert roast['op'] == 'ALL' and roast['args'][0]['value']['text'] == 'roasts'
    assert len(roast['args'][1]['args']) == 2 and roast['args'][1]['op'] == 'ANY'
    assert {node['value']['amount'] for node in roast['args'][2]['args']} == {54.0, 130.0}
    assert 'roasts' not in json.dumps(default['exceptions'])
    assert any(atom['value'] and atom['value'].get('amount') == 5.0 for atom in default['object']['args'][1]['args'])


def test_advisory_negation_stays_recommended_and_explicit(data):
    _, payload, _ = sample(data, 'ex2-document-niosh-05')
    candidate = payload['claims'][4]
    assert candidate['modality'] == 'recommended' and candidate['polarity'] == 'positive'
    assert candidate['object']['op'] == 'NOT'
    assert candidate['object']['args'][0]['value']['text'] == 'sole method for controlling hazardous exposures'


@pytest.mark.parametrize('case_id,index', [('ex2-document-niosh-02', 1), ('ex2-document-nasa-01', 7), ('ex2-document-osha-05', 0)])
def test_coreference_is_explicit_and_supported_by_exact_antecedents(data, case_id, index):
    case, payload, vocabulary = sample(data, case_id)
    report = validate(case, payload, vocabulary)
    assert not report.issues
    candidate = payload['claims'][index]
    assert any(binding['antecedents'] for binding in candidate['bindings'])
    for binding in candidate['bindings']:
        for antecedent in binding['antecedents']:
            span = antecedent['evidence']
            assert case.text[span['start']:span['end']] == antecedent['mention']
    if case_id.endswith('niosh-02'):
        assert candidate['subject'] == 'Their effectiveness' and candidate['subject_attribute'] == 'effectiveness'
    if case_id.endswith('nasa-01'):
        assert candidate['subject'] == 'This system' and candidate['subject_binding']


@pytest.mark.parametrize('attack', ['missing_role', 'no_antecedent', 'wrong_quote', 'outside_claim', 'unbound_attribute', 'wrong_attribute', 'value_role', 'quantity_role', 'blank_attribute', 'blank_antecedent', 'blank_binding'])
def test_coreference_cannot_bypass_literal_grounding(data, attack):
    case, payload, vocabulary = sample(data, 'ex2-document-niosh-02')
    candidate = payload['claims'][1]
    if attack == 'missing_role':
        candidate['subject_binding'] = 'missing_role'
    elif attack == 'no_antecedent':
        candidate['bindings'][0]['antecedents'] = []
    elif attack == 'wrong_quote':
        candidate['bindings'][0]['antecedents'][0]['mention'] = 'invented antecedent'
    elif attack == 'outside_claim':
        candidate['bindings'][0]['antecedents'][0]['evidence']['end'] = 100000
    elif attack == 'unbound_attribute':
        candidate['subject_binding'] = None
    elif attack == 'wrong_attribute':
        candidate['subject_attribute'] = 'policies'
    elif attack == 'value_role':
        candidate['object']['binding'] = 'missing_role'
    elif attack == 'blank_attribute':
        candidate['subject_attribute'] = ' '
    elif attack == 'blank_antecedent':
        candidate['bindings'][0]['antecedents'][0]['mention'] = ' '
    elif attack == 'blank_binding':
        candidate['bindings'][0]['mention'] = ' '
    elif attack == 'quantity_role':
        case, payload, vocabulary = sample(data, 'ex2-document-faa-01')
        payload['claims'][0]['object']['args'][0]['value']['binding'] = 'not_a_quantity_reference'
    with pytest.raises((ValueError, ValidationError)):
        validate(case, payload, vocabulary)


def test_local_binding_names_are_not_model_specific_accuracy_targets(data):
    _, payload, _ = sample(data, 'ex2-document-nasa-01')
    original = Candidates.model_validate(payload).claims[7]
    renamed = original.model_copy(deep=True)
    renamed.bindings[0].role = 'another_valid_local_key'
    renamed.subject_binding = 'another_valid_local_key'
    renamed.bindings[0].antecedents.reverse()
    assert fingerprint(original) == fingerprint(renamed)
    renamed.bindings[0].antecedents[0].mention = 'different referent'
    assert fingerprint(original) != fingerprint(renamed)


@pytest.mark.parametrize('artifact', ['reviews/2026-12-07-submitted.md.txt', 'archive/v1/annotations.jsonl', 'reviews/reconciliation-2026-12-07.json'])
def test_replay_rejects_changes_to_review_audit_even_after_rehashing(data, tmp_path, artifact):
    output = tmp_path / 'run'
    execute(data, output)
    (output / artifact).write_text('changed audit record')
    manifest = json.loads((output / 'manifest.json').read_text())
    manifest['artifacts'][artifact] = digest(output / artifact)
    (output / 'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError):
        runner.analyze(output)
