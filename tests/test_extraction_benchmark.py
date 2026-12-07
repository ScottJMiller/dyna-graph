"""Offline extraction-only benchmark regressions; never call real Ollama nodes."""

import asyncio
import json
import shutil
from pathlib import Path

import httpx
import pytest
from pydantic import ValidationError

from benchmarks.extraction import corpus, runner, scoring
from src.config import Settings
from src.network.ollama_client import OllamaClient, OllamaError


@pytest.fixture(autouse=True)
def forbid_real_http(monkeypatch):
    """Synthetic transport must be explicit even if the user's servers are running."""
    async def forbidden(*args, **kwargs):
        raise AssertionError('extraction benchmark tests must stay offline')
    monkeypatch.setattr(httpx.AsyncHTTPTransport, 'handle_async_request', forbidden)


@pytest.fixture
def cases():
    return corpus.load_corpus()[0]


def make_settings(tmp_path):
    """A temporary DB path is configured but must never be initialized."""
    return Settings(_env_file=None, node2_ollama_url='http://192.168.1.20:11434',
                    database_path=tmp_path / 'must-not-exist.db')


def synthetic_server(cases, *, mode='correct'):
    """Generate oracle answers only inside the synthetic test fixture, not the runner."""
    by_text = {case.text: case for case in cases}
    seen = []
    calls = {}
    tags = []

    async def respond(request):
        if request.url.path == '/api/version':
            return httpx.Response(200, json={'version': 'synthetic-test-only'})
        if request.url.path == '/api/tags':
            tags.append(True)
            return httpx.Response(200, json={'models': [{
                'name': 'llama3.2:3b', 'size': 1234,
                'digest': ('b' if mode == 'model_changed' and len(tags) > 1 else 'a') * 64,
                'details': {'quantization_level': 'Q4_K_M'},
            }]})
        payload = json.loads(request.content)
        assert payload['stream'] is False and payload['format'] == 'json'
        assert payload['options']['num_ctx'] == 2048
        assert payload['options']['num_predict'] == 512
        assert payload['options']['temperature'] == 0
        assert 'required' not in payload and 'forbidden' not in payload
        prompt = payload['prompt']
        message, _ = json.JSONDecoder().raw_decode(prompt[prompt.index('{'):])
        assert set(message) == {'message'}
        case = by_text[message['message']]
        assert case.id not in prompt and case.family not in payload['system']
        calls[case.id] = calls.get(case.id, 0) + 1
        seen.append(case)
        if mode == 'fatal':
            return httpx.Response(503, json={'error': 'unavailable'})
        if mode == 'cancel':
            raise asyncio.CancelledError()
        if mode == 'repeat_abort' and len(seen) == 1:
            return httpx.Response(500, json={'error': 'prediction aborted, token repeat limit reached'})
        facts = [label.fact.model_dump() for label in case.required]
        if mode == 'contamination' and case.family == 'unknown-contamination':
            facts += [label.fact.model_dump() for label in case.forbidden]
        if mode == 'document_scope_loss' and case.source and case.source.section == '107-51-b':
            facts = [label.fact.model_dump() for label in case.forbidden]
        response = 'invalid JSON' if mode == 'invalid' else json.dumps({'triples': facts})
        return httpx.Response(200, json={
            'model': payload['model'], 'response': response, 'done': True,
            'done_reason': 'stop', 'prompt_eval_count': None if mode == 'missing' else 12,
            'eval_count': 8, 'total_duration': 1000000,
        })
    return respond, seen


async def execute(tmp_path, cases, mode='correct', split='development', corpus_path=corpus.DEFAULT_CORPUS):
    settings = make_settings(tmp_path)
    handler, seen = synthetic_server(cases, mode=mode)
    async with OllamaClient(settings, transport=httpx.MockTransport(handler),
                            record_prediction_aborts=True) as client:
        result = await runner.run(
            tmp_path / 'output', execute=True, source='synthetic', settings=settings,
            client=client, corpus=corpus_path, split=split, allow_heldout=split == 'heldout',
            reviewed_corpus_sha256=corpus.digest(corpus_path),
        )
    return result, seen


def test_draft_corpus_has_frozen_family_disjoint_splits_and_exact_spans(cases):
    assert len(cases) == 240
    development = [case for case in cases if case.split == 'development']
    heldout = [case for case in cases if case.split == 'heldout']
    assert (len(development), len(heldout)) == (160, 80)
    assert not {case.family for case in development} & {case.family for case in heldout}
    assert len({case.family for case in cases}) == 30
    assert all(case.text[label.span.start:label.span.end] == label.span.text
               for case in cases for label in [*case.required, *case.forbidden])
    assert {case.origin for case in cases} == {'observation', 'agent_output'}


@pytest.mark.parametrize('attack', ['duplicate_id', 'duplicate_text', 'family_split', 'bad_span', 'long_span', 'overlap', 'duplicate_json'])
def test_corpus_rejects_ambiguous_or_invalid_annotations(tmp_path, cases, attack):
    records = [cases[0].model_dump(), cases[1].model_dump()]
    if attack == 'duplicate_id':
        records[1]['id'] = records[0]['id']
    elif attack == 'duplicate_text':
        records[1] = dict(records[0], id=records[1]['id'])
    elif attack == 'family_split':
        records[1]['split'] = 'heldout'
    elif attack == 'bad_span':
        records[0]['required'][0]['span']['start'] = 1
    elif attack == 'long_span':
        records[0]['required'][0]['span']['end'] = 10000
    elif attack == 'overlap':
        records[0]['forbidden'] = records[0]['required']
    path = tmp_path / 'cases.jsonl'
    text = ''.join(json.dumps(record) + '\n' for record in records)
    if attack == 'duplicate_json':
        text = text.replace('"id":', '"id":"ex2-other-00","id":', 1)
    path.write_text(text)
    with pytest.raises((ValueError, ValidationError)):
        corpus.load_cases(path)


def test_default_cli_does_not_load_settings_or_create_output(tmp_path, monkeypatch, capsys):
    def forbidden():
        raise AssertionError('plan-only must not load settings')
    monkeypatch.setattr(runner, 'get_settings', forbidden)
    assert runner.main(['--output', str(tmp_path / 'not-created')]) == 0
    assert 'PLAN ONLY: split=development cases=160 families=20' in capsys.readouterr().out
    assert not (tmp_path / 'not-created').exists()


@pytest.mark.parametrize('kwargs', [
    {}, {'execute': True},
    {'execute': True, 'reviewed_corpus_sha256': '0' * 64},
    {'execute': True, 'split': 'heldout', 'reviewed_corpus_sha256': corpus.digest(corpus.DEFAULT_CORPUS)},
])
def test_execution_gates_precede_settings_http_and_output(tmp_path, monkeypatch, kwargs):
    def forbidden():
        raise AssertionError('failed execution gate must not load settings')
    monkeypatch.setattr(runner, 'get_settings', forbidden)
    with pytest.raises(ValueError):
        asyncio.run(runner.run(tmp_path / 'not-created', **kwargs))
    assert not (tmp_path / 'not-created').exists()


def test_cli_requires_output_before_execution(capsys):
    assert runner.main(['--execute']) == 1
    assert 'requires a fresh --output' in capsys.readouterr().err


@pytest.mark.parametrize('split,count', [('development', 160), ('heldout', 80)])
def test_synthetic_complete_run_reproduces_scores_without_databases(tmp_path, cases, split, count):
    manifest, seen = asyncio.run(execute(tmp_path, cases, split=split))
    summary = runner.analyze_run(tmp_path / 'output')
    assert manifest['status'] == 'COMPLETED' and len(seen) == count
    assert summary['cases'] == count and summary['source'] == 'synthetic'
    assert summary['exact_case_accuracy'] == 1 and summary['required_fact_coverage'] == 1
    assert summary['worker_inference_ram_bytes'] is None
    assert not list(tmp_path.rglob('*.db'))
    with pytest.raises(FileExistsError):
        asyncio.run(execute(tmp_path, cases, split=split))


def test_existing_extractor_still_emits_grounded_unknown_candidate(tmp_path, cases):
    asyncio.run(execute(tmp_path, cases, mode='contamination'))
    summary = runner.analyze_run(tmp_path / 'output')
    assert summary['forbidden_candidates'] == 8
    assert summary['required_fact_coverage'] == 1
    assert summary['exact_case_accuracy'] == 152 / 160
    # Stage 2 measures the candidate hazard; no admission or storage change is hidden here.
    assert summary['false_positive'] == 8


def test_failed_empty_extraction_is_not_a_correct_negative_case(tmp_path, cases):
    asyncio.run(execute(tmp_path, cases, mode='invalid'))
    summary = runner.analyze_run(tmp_path / 'output')
    assert summary['failed_outputs'] == 160 and summary['valid_outputs'] == 0
    assert summary['exact_case_accuracy'] == 0 and summary['negative_case_accuracy'] == 0
    assert summary['required_fact_coverage'] == 0 and summary['retries'] == 160
    assert summary['prompt_tokens'] == 160 * 2 * 12


@pytest.mark.parametrize('mode', ['missing', 'repeat_abort'])
def test_unknown_token_costs_survive_correction_and_totaling(tmp_path, cases, mode):
    asyncio.run(execute(tmp_path, cases, mode=mode))
    summary = runner.analyze_run(tmp_path / 'output')
    assert summary['prompt_tokens'] is None
    assert summary['exact_case_accuracy'] == 1
    if mode == 'repeat_abort':
        assert summary['prompt_counter_coverage'] == 159
        assert summary['generated_tokens'] is None and summary['retries'] == 1


@pytest.mark.parametrize('mode,status,error', [
    ('fatal', 'FAILED', OllamaError), ('cancel', 'CANCELLED', asyncio.CancelledError),
    ('model_changed', 'FAILED', ValueError),
])
def test_partial_or_changed_model_run_is_not_a_complete_result(tmp_path, cases, mode, status, error):
    with pytest.raises(error):
        asyncio.run(execute(tmp_path, cases, mode=mode))
    manifest = corpus.read_json(tmp_path / 'output/manifest.json')
    assert manifest['status'] == status and manifest['failure']
    assert '192.168.1.20' not in json.dumps(manifest)
    with pytest.raises(ValueError):
        runner.analyze_run(tmp_path / 'output')


@pytest.mark.parametrize('attack', ['score', 'raw_response', 'missing_cost', 'case_order', 'labels', 'summary'])
def test_analysis_rejects_tampering_even_with_updated_artifact_hash(tmp_path, cases, attack):
    asyncio.run(execute(tmp_path, cases))
    output = tmp_path / 'output'
    manifest = corpus.read_json(output / 'manifest.json')
    rows = [json.loads(line) for line in (output / 'outcomes.jsonl').read_text().splitlines()]
    if attack == 'score':
        rows[0]['score']['true_positive'] = 0
    elif attack == 'raw_response':
        rows[0]['attempts'][0]['response'] = '{"triples":[]}'
    elif attack == 'missing_cost':
        rows[0]['attempts'][0]['prompt_tokens'] = None
    elif attack == 'case_order':
        rows.reverse()
    elif attack == 'labels':
        records = [json.loads(line) for line in (output / 'cases.jsonl').read_text().splitlines()]
        records[0]['required'] = []
        (output / 'cases.jsonl').write_text(''.join(json.dumps(row) + '\n' for row in records))
    elif attack == 'summary':
        summary = corpus.read_json(output / 'summary.json')
        summary['exact_case_accuracy'] = 0
        runner.write_json(output / 'summary.json', summary)
    (output / 'outcomes.jsonl').write_text(''.join(json.dumps(row) + '\n' for row in rows))
    manifest['artifacts'] = {name: corpus.digest(output / name) for name in manifest['artifacts']}
    runner.write_json(output / 'manifest.json', manifest)
    with pytest.raises(ValueError):
        runner.analyze_run(output)


def test_scoring_accepts_only_declared_aliases_and_preserves_legitimate_names(cases):
    platform = next(case for case in cases if case.family == 'runtime-platform')
    prediction = platform.required[0].equivalents[0].model_dump()
    prediction['subject'] = '  ' + prediction['subject'].upper() + ' '
    assert scoring.score_case(platform, [prediction], valid_output=True)['exact']
    prediction['predicate'] = 'supports'
    assert not scoring.score_case(platform, [prediction], valid_output=True)['exact']
    literal = next(case for case in cases if case.family == 'unknown-title')
    assert scoring.score_case(literal, [literal.required[0].fact.model_dump()], valid_output=True)['exact']


def test_changed_corpus_bytes_fail_the_frozen_manifest_check(tmp_path):
    path = tmp_path / 'corpus.jsonl'
    path.write_bytes(corpus.DEFAULT_CORPUS.read_bytes() + b'\n')
    (tmp_path / 'corpus-manifest.json').write_bytes(
        corpus.DEFAULT_CORPUS.with_name('corpus-manifest.json').read_bytes())
    with pytest.raises(ValueError, match='checksum'):
        runner.plan(path)


def test_analysis_requires_completed_checksums_before_reading_results(tmp_path):
    runner.write_json(tmp_path / 'manifest.json', dict(
        version=1, protocol='extraction-preservation-v1', source='synthetic', status='FAILED'))
    with pytest.raises(ValueError, match='completed'):
        runner.analyze_run(tmp_path)


@pytest.fixture
def document_cases():
    """The document track stays separate from the 240 controlled cases."""
    return corpus.load_corpus(corpus.DOCUMENT_CORPUS)[0]


def test_document_sources_have_frozen_provenance_and_whole_document_splits(document_cases):
    assert len(document_cases) == 30
    assert {split: sum(case.split == split for case in document_cases)
            for split in ('development', 'heldout')} == {'development': 18, 'heldout': 12}
    sources = corpus.load_document_sources(corpus.DOCUMENT_CORPUS, document_cases)
    assert len(sources.documents) == 5
    assert {doc.id for doc in sources.documents if doc.split == 'development'} == {'osha', 'fda', 'niosh'}
    assert {doc.id for doc in sources.documents if doc.split == 'heldout'} == {'nasa', 'faa'}
    for doc in sources.documents:
        cases = [case for case in document_cases if case.source.document_id == doc.id]
        assert len(cases) == len(doc.sections) == 6
        assert {case.split for case in cases} == {doc.split}
        assert doc.download_sha256 and doc.snapshot_sha256 and doc.rights_url and doc.edition
    assert all(len(case.text) <= 2000 and case.required for case in document_cases)
    assert any(case.meaning_checks for case in document_cases)
    assert corpus.digest(corpus.DEFAULT_CORPUS) == '5ba934045730822eb94ea988265e5cfa2d01cd35457d03e4246291918a2d50da'


@pytest.mark.parametrize('split,count,families', [('development', 18, 3), ('heldout', 12, 2)])
def test_document_plan_is_offline_and_does_not_load_settings(tmp_path, monkeypatch, capsys, split, count, families):
    def forbidden():
        raise AssertionError('document plan must not load deployment settings')
    monkeypatch.setattr(runner, 'get_settings', forbidden)
    assert runner.main(['--track', 'documents', '--split', split, '--output', str(tmp_path / 'absent')]) == 0
    assert f'cases={count} families={families}' in capsys.readouterr().out
    assert not (tmp_path / 'absent').exists()


@pytest.mark.parametrize('split,sha', [
    ('development', corpus.digest(corpus.DEFAULT_CORPUS)),
    ('heldout', corpus.digest(corpus.DOCUMENT_CORPUS)),
])
def test_document_execution_needs_its_own_review_ack_and_heldout_opt_in(tmp_path, monkeypatch, split, sha):
    def forbidden():
        raise AssertionError('document gates precede settings and requests')
    monkeypatch.setattr(runner, 'get_settings', forbidden)
    with pytest.raises(ValueError):
        asyncio.run(runner.run(tmp_path / 'absent', corpus=corpus.DOCUMENT_CORPUS,
                               execute=True, split=split, reviewed_corpus_sha256=sha))
    assert not (tmp_path / 'absent').exists()


def rewrite_document_manifest(directory):
    """Rehash edits so tests exercise structural checks beyond byte fingerprints."""
    path = directory / 'corpus.jsonl'
    records = [json.loads(line) for line in path.read_text().splitlines()]
    manifest = corpus.read_json(directory / 'corpus-manifest.json')
    manifest['corpus_sha256'] = corpus.digest(path)
    manifest['sources_sha256'] = corpus.digest(directory / 'sources.json')
    manifest['splits'] = {
        split: dict(cases=sum(record['split'] == split for record in records),
                    families=sorted({record['family'] for record in records if record['split'] == split}))
        for split in ('development', 'heldout')
    }
    runner.write_json(directory / 'corpus-manifest.json', manifest)


@pytest.mark.parametrize('attack', ['catalogue_hash', 'snapshot_hash', 'unsafe_path', 'source_split',
                                    'wrong_offsets', 'missing_ref', 'duplicate_document',
                                    'duplicate_section', 'unused_section', 'source_wording'])
def test_document_source_validation_rejects_corruption_and_leakage(tmp_path, attack):
    directory = tmp_path / 'documents'
    shutil.copytree(corpus.DOCUMENT_CORPUS.parent, directory)
    catalogue = corpus.read_json(directory / 'sources.json')
    path = directory / 'corpus.jsonl'
    records = [json.loads(line) for line in path.read_text().splitlines()]
    if attack == 'catalogue_hash':
        catalogue['documents'][0]['title'] += ' changed'
    elif attack == 'snapshot_hash':
        with (directory / 'sources/osha.txt').open('a') as stream:
            stream.write('changed')
    elif attack == 'unsafe_path':
        catalogue['documents'][0]['snapshot_path'] = '../corpus.jsonl'
    elif attack == 'source_split':
        catalogue['documents'][0]['split'] = 'heldout'
    elif attack == 'wrong_offsets':
        records[0]['source']['start'] += 1
        records[0]['source']['end'] += 1
    elif attack == 'missing_ref':
        records[0]['source'] = None
    elif attack == 'duplicate_document':
        catalogue['documents'].append(catalogue['documents'][0])
    elif attack == 'duplicate_section':
        catalogue['documents'][0]['sections'].append(catalogue['documents'][0]['sections'][0])
    elif attack == 'unused_section':
        records.pop(0)
    elif attack == 'source_wording':
        snapshot = directory / 'sources/osha.txt'
        snapshot.write_text(snapshot.read_text().replace('Before', 'BEFORE', 1))
        catalogue['documents'][0]['snapshot_sha256'] = corpus.digest(snapshot)
    runner.write_json(directory / 'sources.json', catalogue)
    path.write_text(''.join(json.dumps(record) + '\n' for record in records))
    if attack not in ('catalogue_hash', 'snapshot_hash'):
        rewrite_document_manifest(directory)
    with pytest.raises((ValueError, ValidationError)):
        corpus.load_corpus(path)


@pytest.mark.parametrize('split,count', [('development', 18), ('heldout', 12)])
def test_document_run_preserves_sources_and_replays_separate_scores(tmp_path, document_cases, split, count):
    manifest, seen = asyncio.run(execute(tmp_path, document_cases, split=split, corpus_path=corpus.DOCUMENT_CORPUS))
    output = tmp_path / 'output'
    summary = runner.analyze_run(output, corpus=corpus.DOCUMENT_CORPUS)
    assert len(seen) == count and summary['cases'] == count
    assert summary['source'] == 'synthetic' and summary['track'] == 'documents'
    assert summary['exact_case_accuracy'] == 1
    assert sum(item['cases'] for item in summary['by_document'].values()) == count
    assert all(item['cases'] == 6 for item in summary['by_document'].values())
    assert 'NOT SCORED' in summary['meaning_review']
    assert 'correlated excerpts' in summary['note'] and 'synthetic template' not in summary['note']
    expected = corpus.source_artifacts(corpus.DOCUMENT_CORPUS, manifest['corpus'])
    assert len(expected) == 6
    assert all(corpus.digest(output / name) == sha for name, sha in expected.items())
    assert not list(tmp_path.rglob('*.db'))
    # Case text, not source registry, section IDs, meaning prompts or labels, reached inference.
    assert {case.id for case in seen} == {case.id for case in document_cases if case.split == split}


@pytest.mark.parametrize('attack', ['source_artifact', 'source_identity'])
def test_document_replay_rejects_rehashed_source_tampering(tmp_path, document_cases, attack):
    asyncio.run(execute(tmp_path, document_cases, corpus_path=corpus.DOCUMENT_CORPUS))
    output = tmp_path / 'output'
    if attack == 'source_artifact':
        (output / 'sources/osha.txt').write_text('Altered source evidence.')
    else:
        rows = [json.loads(line) for line in (output / 'outcomes.jsonl').read_text().splitlines()]
        rows[0]['document_id'] = 'nasa'
        (output / 'outcomes.jsonl').write_text(''.join(json.dumps(row) + '\n' for row in rows))
    manifest = corpus.read_json(output / 'manifest.json')
    manifest['artifacts'] = {name: corpus.digest(output / name) for name in manifest['artifacts']}
    runner.write_json(output / 'manifest.json', manifest)
    with pytest.raises(ValueError):
        runner.analyze_run(output, corpus=corpus.DOCUMENT_CORPUS)


def test_document_scope_loss_is_counted_even_when_endpoints_are_grounded(tmp_path, document_cases):
    asyncio.run(execute(tmp_path, document_cases, mode='document_scope_loss', split='heldout',
                        corpus_path=corpus.DOCUMENT_CORPUS))
    summary = runner.analyze_run(tmp_path / 'output', corpus=corpus.DOCUMENT_CORPUS)
    assert summary['valid_outputs'] == 12 and summary['failed_outputs'] == 0
    assert summary['forbidden_candidates'] == 1 and summary['false_negative'] == 2
    assert summary['exact_case_accuracy'] == 11 / 12
    assert summary['by_document']['faa']['exact_case_accuracy'] == 5 / 6
    assert 'NOT SCORED' in summary['meaning_review']


def test_document_gold_distinguishes_units_conditions_and_attribution(document_cases):
    cases = {case.source.section: case for case in document_cases}
    speed = cases['107-51-a']
    prediction = speed.required[0].fact.model_dump()
    prediction['object'] = '87 knots'
    assert scoring.score_case(speed, [prediction], valid_output=True)['false_negative'] == 1
    cooling = cases['3-501-14-a']
    assert 'Within a total of 6 hours' in cooling.required[1].fact.object
    assert len(cases['107-51-b'].required) == 2
    assert 'requires_both' in cases['107-51-b'].required[1].fact.predicate
    assert any(label.fact.subject == 'Secondo et al. [2020]' for label in cases['4-4-first'].required)
    assert cases['4-5-hot'].meaning_checks
