"""Exercise real smoke orchestration/replay over mocked local Ollama HTTP."""
import asyncio
import json
from pathlib import Path

import httpx
import pytest

from benchmarks.extraction import guided_smoke as smoke
from benchmarks.extraction import model_comparison as comparison
from benchmarks.extraction.corpus import digest
from src.config import Settings
from src.storage.claim_store import digest as record_digest


class Worker:
    """Simulate four artifacts, schema generation, CPU residency and optional failures."""
    def __init__(self, failure=None):
        self.spec = comparison.specification()
        self.candidates = {c.model: c for c in self.spec.candidates}
        self.loaded, self.failure, self.calls = None, failure, []
        self.inputs = {i['case']['text']: i for i in smoke.plan()['inputs']}

    def installed(self, model):
        return dict(name=model, model=model, digest=record_digest(model), size=1000000000,
            details={'quantization_level': self.candidates[model].quantization})

    def __call__(self, request):
        body = json.loads(request.content) if request.method == 'POST' else None
        path = request.url.path;self.calls.append((path, body))
        if path == '/api/version': data = {'version': 'fixture'}
        elif path == '/api/tags': data = {'models': [self.installed(m) for m in self.candidates]}
        elif path == '/api/show':
            data = dict(template='fixture', system='', parameters='top_k 20',
                capabilities=['completion'] + (['thinking'] if self.candidates[body['model']].thinking else []),
                details=self.installed(body['model'])['details'],
                model_info={'general.architecture': 'fixture', 'tokenizer.ggml.model': 'gpt2', 'fixture.context_length': 8192})
        elif path == '/api/ps':
            data = {'models': [] if self.loaded is None else [self.installed(self.loaded) | dict(
                size=1500000000, size_vram=0, context_length=8192)]}
        elif path == '/api/generate':
            if not body['prompt']:
                self.loaded = None if body['keep_alive'] == 0 else body['model']
                data = dict(model=body['model'], done=True, response='')
            else:
                assert body['format'] == smoke.plan()['schema']
                message = json.loads(body['prompt'])['message']
                if self.failure == 'schema' and body['model'] == self.spec.candidates[0].model:
                    return httpx.Response(400, json={'error': 'fixture grammar unsupported'})
                if self.failure == 'cancel' and message in self.inputs:
                    raise asyncio.CancelledError()
                expected = self.inputs.get(message, {}).get('expected', {'claims': [], 'unresolved': []})
                def wire(value):
                    if isinstance(value, dict):
                        if set(value) == {'start', 'end'}:
                            return {'quote': message[value['start']:value['end']]}
                        return {k: wire(v) for k, v in value.items()}
                    if isinstance(value, list): return [wire(v) for v in value]
                    return value
                data = dict(model=body['model'], done=True, done_reason='stop', response=json.dumps(wire(expected)),
                    prompt_eval_count=100, eval_count=10, total_duration=2000000,
                    load_duration=0, prompt_eval_duration=1000000, eval_duration=1000000)
        else: raise AssertionError(path)
        return httpx.Response(200, json=data)


@pytest.fixture
def settings():
    return Settings(_env_file=None, node1_ollama_url='http://127.0.0.1:11434', node2_ollama_url='http://192.168.50.2:11434')


async def lock_for(worker, settings, tmp_path):
    lock = await comparison.inspect(settings=settings, transport=httpx.MockTransport(worker), provenance='synthetic')
    lock.update(reviewed=True, exclusive_worker=True, tokenizer_and_framing_reviewed=True,
                worker_id='fixture', worker_ram_bytes=8 * 1024**3)
    path = tmp_path / 'lock.json';path.write_text(json.dumps(lock));return path


async def execute(worker, settings, tmp_path, **kwargs):
    lock = await lock_for(worker, settings, tmp_path)
    return await smoke.run(tmp_path / 'bundle', lock_path=lock, reviewed_lock_sha256=digest(lock),
        reviewed_annotations_sha256=smoke.plan()['annotations_sha256'], execute=True,
        settings=settings, transport=httpx.MockTransport(worker), provenance='synthetic', **kwargs)


def test_plan_is_development_only_and_offline(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert smoke.main([]) == 0
    assert '4 models x 3 cases = 12' in capsys.readouterr().out
    assert not list(tmp_path.iterdir())
    design = smoke.plan()
    assert all(i['case']['split'] == 'development' for i in design['inputs'])
    assert {i['case']['family'] for i in design['inputs']} == {'osha', 'fda', 'niosh'}


def test_all_models_schema_quotes_scores_and_replay(settings, tmp_path):
    worker = Worker()
    manifest = asyncio.run(execute(worker, settings, tmp_path))
    assert manifest['status'] == 'COMPLETED' and manifest['completed_cases'] == 12
    report = smoke.analyze(tmp_path / 'bundle')
    assert report['selected_model'] is None and len(report['candidates']) == 4
    assert all(c['recall'] == c['precision'] == 1 for c in report['candidates'])
    assert worker.loaded is None
    generations = [b for p, b in worker.calls if p == '/api/generate' and b['prompt']]
    assert len(generations) == 16
    assert all(b.get('think') is False for b in generations if 'qwen' in b['model'])


def test_unsupported_schema_is_reported_without_fallback(settings, tmp_path):
    worker = Worker('schema')
    manifest = asyncio.run(execute(worker, settings, tmp_path))
    assert manifest['status'] == 'COMPLETED_WITH_ERRORS' and manifest['completed_cases'] == 9
    assert len(manifest['candidate_errors']) == 1 and worker.loaded is None
    assert smoke.analyze(tmp_path / 'bundle')['completed_cases'] == 9


def test_cancellation_preserves_bundle_and_unloads(settings, tmp_path):
    worker = Worker('cancel')
    with pytest.raises(asyncio.CancelledError): asyncio.run(execute(worker, settings, tmp_path))
    manifest = json.loads((tmp_path / 'bundle/manifest.json').read_text())
    assert manifest['status'] == 'CANCELLED' and worker.loaded is None
    assert smoke.analyze(tmp_path / 'bundle')['completed_cases'] == 0


def test_no_execution_without_approval_or_measured_provenance(settings, tmp_path):
    async def scenario():
        worker = Worker();lock = await lock_for(worker, settings, tmp_path)
        for extra in ({'execute': False, 'provenance': 'synthetic'}, {'execute': True, 'provenance': 'measured'}):
            with pytest.raises(ValueError):
                await smoke.run(tmp_path / 'blocked', lock_path=lock, reviewed_lock_sha256=digest(lock),
                    reviewed_annotations_sha256=smoke.plan()['annotations_sha256'], settings=settings,
                    transport=httpx.MockTransport(worker), **extra)
        assert not (tmp_path / 'blocked').exists() and worker.loaded is None
    asyncio.run(scenario())


def test_mutated_outcome_is_refused(settings, tmp_path):
    asyncio.run(execute(Worker(), settings, tmp_path))
    p=tmp_path / 'bundle/outcomes.jsonl';p.write_text(p.read_text().replace('"tp": 3', '"tp": 99', 1))
    with pytest.raises(ValueError, match='artifact identity'):
        smoke.analyze(tmp_path / 'bundle')


def test_rehashed_native_schema_tampering_is_refused(settings, tmp_path):
    asyncio.run(execute(Worker(), settings, tmp_path))
    bundle = tmp_path / 'bundle'
    audit = next((bundle / 'audits').glob('*.jsonl'))
    rows = [json.loads(line) for line in audit.read_text().splitlines()]
    next(r for r in rows if r['endpoint'] == '/api/generate' and r['request']['prompt'])['request']['format'] = 'json'
    audit.write_text(''.join(json.dumps(r) + '\n' for r in rows))
    manifest = json.loads((bundle / 'manifest.json').read_text())
    manifest['artifacts'][str(audit.relative_to(bundle))] = digest(audit)
    (bundle / 'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match='native schema'):
        smoke.analyze(bundle)


@pytest.mark.parametrize('selection', [[], ['missing'], ['qwen35-08b', 'qwen35-08b'], 'qwen35-08b'])
def test_candidate_selection_rejects_unknown_duplicate_or_empty_requests(selection):
    with pytest.raises(ValueError, match='candidate selection'):
        smoke.plan(selection)


def test_selected_candidates_use_fresh_subset_and_replay(settings, tmp_path):
    worker = Worker()
    manifest = asyncio.run(execute(worker, settings, tmp_path, candidates=['qwen35-08b', 'qwen35-2b']))
    assert manifest['status'] == 'COMPLETED' and manifest['completed_cases'] == 6
    report = smoke.analyze(tmp_path / 'bundle')
    assert [c['candidate_id'] for c in report['candidates']] == ['qwen35-08b', 'qwen35-2b']
    assert all(b['model'].startswith('qwen') for p, b in worker.calls if p == '/api/generate')
