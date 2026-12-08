"""Offline model/config identity, quality gates, raw replay and execution safeguards."""

import asyncio
import copy
import json
from pathlib import Path
import shutil

import httpx
import pytest

from benchmarks.extraction import model_comparison as comparison
from benchmarks.extraction import qualified_runner as baseline
from benchmarks.extraction.comparison_client import ComparisonClient
from benchmarks.extraction.corpus import digest
from src.storage.claim_store import digest as record_digest


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    """No test may reach a real Ollama worker or remote inference service."""
    async def forbidden(*args, **kwargs):
        raise AssertionError('Stage 5 tests cannot call real HTTP')
    monkeypatch.setattr(httpx.AsyncHTTPTransport, 'handle_async_request', forbidden)


class Worker:
    """Synthetic worker serving frozen source labels, never a measured model."""

    def __init__(self, spec, *, failure=None):
        """Keep residency, metadata and attempts observable for control/failure checks."""
        self.spec, self.failure = spec, failure
        self.calls, self.loaded, self.inferences = [], None, 0
        self.candidates = {c.model: c for c in spec.candidates}
        dev, *_ = baseline.plan()
        held, *_ = baseline.plan(split='heldout')
        self.labels = {case.text: label['expected'] for case, label in dev + held}
        self.once = set()

    def installed(self, model):
        """Give each synthetic candidate a full deterministic artifact digest."""
        c = self.candidates[model]
        return dict(name=model, model=model, digest=record_digest(model), size=1000000000,
            details=dict(quantization_level=c.quantization))

    def show(self, model):
        """Return a reviewable byte-BPE template and native capability inventory."""
        c = self.candidates[model]
        return dict(template='fixture native template', system='', parameters='stop fixture',
            capabilities=['completion'] + (['thinking'] if c.thinking else []),
            model_info={'general.architecture': 'fixture', 'tokenizer.ggml.model': 'gpt2', 'fixture.context_length': 8192},
            details=dict(quantization_level=c.quantization))

    def __call__(self, request):
        """Model the local metadata/load/generate/unload protocol without external I/O."""
        body = None if request.method == 'GET' else json.loads(request.content)
        path = request.url.path
        self.calls.append((path, body))
        if path == '/api/version':
            result = dict(version='fixture-runtime')
        elif path == '/api/tags':
            result = dict(models=[self.installed(c.model) for c in self.spec.candidates])
        elif path == '/api/show':
            result = self.show(body['model'])
            if self.failure == 'tokenizer':
                result['model_info']['tokenizer.ggml.model'] = 'unknown'
            if self.failure == 'cloud':
                result['remote_host'] = 'https://inference.invalid'
            if self.failure == 'template' and self.inferences:
                result['template'] = 'changed'
        elif path == '/api/ps':
            models = []
            if self.loaded:
                models = [self.installed(self.loaded) | dict(size=1500000000, size_vram=0, context_length=8192)]
                if self.failure == 'allocation':
                    models[0]['size'] = 20 * 1024**3
                if self.failure == 'gpu':
                    models[0]['size_vram'] = 1000000
            result = dict(models=models)
        elif path == '/api/generate':
            if not body['prompt']:
                self.loaded = None if body['keep_alive'] == 0 else body['model']
                result = dict(model=body['model'], done=True, response='')
            else:
                self.inferences += 1
                source = json.JSONDecoder().raw_decode(body['prompt'])[0]['message']
                payload = self.labels.get(source, dict(claims=[], unresolved=[]))
                response = json.dumps(payload)
                key = (body['model'], body['options']['seed'], source)
                if self.failure == 'repeat_once' and source in self.labels and key not in self.once:
                    self.once.add(key)
                    return httpx.Response(500, json={'error': 'prediction aborted, token repeat limit reached'})
                if self.failure == 'invalid_once' and source in self.labels and key not in self.once:
                    self.once.add(key)
                    response = '{'
                if self.failure == 'invalid_all' and source in self.labels:
                    response = '{'
                if self.failure == 'empty' and source in self.labels:
                    response = ''
                if self.failure == 'fatal' and source in self.labels:
                    return httpx.Response(503, json={'error': 'fixture unavailable'})
                result = dict(model=body['model'], done=True, done_reason='stop', response=response,
                    prompt_eval_count=100, eval_count=10, total_duration=2000000,
                    load_duration=0, prompt_eval_duration=1000000, eval_duration=1000000,
                    prompt_eval_cached_count=20)
                if self.failure == 'thinking' and source in self.labels:
                    result['thinking'] = 'unexpected reasoning'
        else:
            raise AssertionError('unexpected endpoint: ' + path)
        return httpx.Response(200, json=result)


@pytest.fixture
def config(tmp_path):
    """Use two actual candidate shapes and two rotating blocks to keep tests focused."""
    spec = json.loads(comparison.CONFIG.read_text())
    spec['candidates'] = [spec['candidates'][0], spec['candidates'][2]]
    spec['seeds'] = [11, 23]
    path = tmp_path / 'comparison.json'
    path.write_text(json.dumps(spec))
    return path


async def reviewed(config, worker, settings, directory):
    """Attest only this explicitly synthetic lock; it can never authorize measured work."""
    lock = await comparison.inspect(config, settings=settings, transport=httpx.MockTransport(worker), provenance='synthetic')
    lock.update(reviewed=True, exclusive_worker=True, tokenizer_and_framing_reviewed=True,
                worker_id='fixture-worker', worker_ram_bytes=8 * 1024**3)
    path = directory / 'lock.json'
    path.write_text(json.dumps(lock))
    return path


async def execute(config, worker, settings, tmp_path, **kwargs):
    """Run the real comparison/qualified runner with mock HTTP and frozen gold fixtures."""
    lock = await reviewed(config, worker, settings, tmp_path)
    output = tmp_path / 'bundle'
    manifest = await comparison.run(output, config=config, lock_path=lock, reviewed_lock_sha256=digest(lock),
        reviewed_annotations_sha256=comparison.plan(config)['annotations_sha256'], execute=True,
        settings=settings, transport=httpx.MockTransport(worker), provenance='synthetic', **kwargs)
    return output, manifest, lock


def test_default_plan_is_offline_and_excludes_incompatible_candidates(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv('NODE2_OLLAMA_URL', raising=False)
    assert comparison.main([]) == 0
    assert 'PLAN ONLY: candidates=4 repetitions=4 cases_per_trial=18 total_cases=288' in capsys.readouterr().out
    assert not list(tmp_path.iterdir())
    spec = comparison.specification()
    assert all('triplex' not in c.model.lower() and 'nuextract' not in c.model.lower() for c in spec.candidates)


def test_balanced_schedule_uses_every_position_and_seed_per_candidate():
    spec = comparison.specification()
    trials = comparison.schedule(spec)
    for candidate in spec.candidates:
        assert [t['seed'] for t in trials if t['candidate_id'] == candidate.id] == spec.seeds
        positions = [i % len(spec.candidates) for i, t in enumerate(trials) if t['candidate_id'] == candidate.id]
        assert set(positions) == set(range(len(spec.candidates)))


def test_inspection_cannot_load_generate_or_autoapprove(config, settings, tmp_path):
    worker = Worker(comparison.specification(config))
    result = asyncio.run(comparison.inspect(config, settings=settings, transport=httpx.MockTransport(worker), provenance='synthetic'))
    assert not result['reviewed'] and result['worker_ram_bytes'] is None
    assert all(path != '/api/generate' for path, _ in worker.calls)
    assert worker.loaded is None


@pytest.mark.parametrize('failure', ['tokenizer', 'cloud'])
def test_incompatible_preflight_never_generates_tokens(config, settings, failure):
    worker = Worker(comparison.specification(config), failure=failure)
    with pytest.raises(ValueError):
        asyncio.run(comparison.inspect(config, settings=settings, transport=httpx.MockTransport(worker), provenance='synthetic'))
    assert not worker.inferences


@pytest.mark.parametrize('gate', ['reviewed', 'exclusive_worker', 'tokenizer_and_framing_reviewed', 'worker_ram_bytes', 'digest', 'template'])
def test_missing_review_or_pins_block_execution_before_output_creation(config, settings, tmp_path, gate):
    async def scenario():
        worker = Worker(comparison.specification(config))
        lock_path = await reviewed(config, worker, settings, tmp_path)
        lock = json.loads(lock_path.read_text())
        if gate in ('digest', 'template'):
            if gate == 'digest':
                lock['candidates'][0]['installed']['digest'] = 'short'
            else:
                lock['candidates'][0]['show']['template'] = 'unreviewed'
        else:
            lock[gate] = None if gate == 'worker_ram_bytes' else False
        lock_path.write_text(json.dumps(lock))
        with pytest.raises(ValueError):
            await comparison.run(tmp_path / 'blocked', config=config, lock_path=lock_path,
                reviewed_lock_sha256=digest(lock_path), reviewed_annotations_sha256=comparison.plan(config)['annotations_sha256'],
                execute=True, settings=settings, transport=httpx.MockTransport(worker), provenance='synthetic')
        assert not (tmp_path / 'blocked').exists() and not worker.inferences
    asyncio.run(scenario())


def test_mock_transport_cannot_claim_measured_provenance(config, settings, tmp_path):
    with pytest.raises(ValueError, match='synthetic'):
        asyncio.run(comparison.inspect(config, settings=settings, transport=httpx.MockTransport(lambda request: None)))


def test_full_synthetic_matrix_preserves_prompts_counts_templates_and_source_labels(config, settings, tmp_path):
    worker = Worker(comparison.specification(config))
    output, manifest, _ = asyncio.run(execute(config, worker, settings, tmp_path))
    summary = comparison.analyze(output)
    assert manifest['status'] == 'COMPLETED' and len(manifest['completed_trials']) == 4
    assert all(c['quality_floor']['recall'] == 1 and c['quality_floor']['precision'] == 1 for c in summary['candidates'])
    assert summary['candidate_for_review'] is None and summary['selected_model'] is None
    assert all(c['sampled_worker_peak_rss_bytes'] is None for c in summary['candidates'])
    assert worker.loaded is None
    generations = [body for path, body in worker.calls if path == '/api/generate' and body['prompt']]
    assert len(generations) == 4 * (18 + 1)
    assert all(body['options']['num_gpu'] == 0 and body['options']['temperature'] == 0 for body in generations)
    assert all(body.get('think') is False for body in generations if 'qwen' in body['model'])
    assert comparison.main(['--analyze', str(output)]) == 0


@pytest.mark.parametrize('failure', ['invalid_once', 'repeat_once', 'invalid_all', 'empty'])
def test_corrections_and_exhausted_outputs_remain_in_quality_and_cost_accounting(config, settings, tmp_path, failure):
    worker = Worker(comparison.specification(config), failure=failure)
    output, _, _ = asyncio.run(execute(config, worker, settings, tmp_path))
    summary = comparison.analyze(output)
    assert all(c['retries'] == 36 for c in summary['candidates'])
    if failure in ('invalid_all', 'empty'):
        assert all(not c['passes_all_blocks'] and c['quality_floor']['recall'] == 0 for c in summary['candidates'])
    else:
        assert all(c['passes_all_blocks'] for c in summary['candidates'])
    if failure == 'repeat_once':
        trials = json.loads((output / 'trials.json').read_text())
        assert all(t['summary']['prompt_tokens'] is None for t in trials)


@pytest.mark.parametrize('failure', ['allocation', 'gpu', 'thinking', 'template', 'fatal'])
def test_fatal_worker_changes_preserve_failed_audit_and_release_owned_model(config, settings, tmp_path, failure):
    async def scenario():
        worker = Worker(comparison.specification(config))
        lock = await reviewed(config, worker, settings, tmp_path)
        worker.failure = failure
        output = tmp_path / 'failed'
        with pytest.raises((ValueError, RuntimeError)):
            await comparison.run(output, config=config, lock_path=lock, reviewed_lock_sha256=digest(lock),
                reviewed_annotations_sha256=comparison.plan(config)['annotations_sha256'], execute=True,
                settings=settings, transport=httpx.MockTransport(worker), provenance='synthetic')
        manifest = json.loads((output / 'manifest.json').read_text())
        assert manifest['status'] == 'FAILED' and manifest['failure']
        assert list((output / 'audits').glob('*.jsonl'))
        assert worker.loaded is None
        with pytest.raises(ValueError, match='completed'):
            comparison.analyze(output)
    asyncio.run(scenario())


def test_busy_worker_is_not_evicted(config, settings, tmp_path):
    async def scenario():
        worker = Worker(comparison.specification(config))
        lock = await reviewed(config, worker, settings, tmp_path)
        worker.loaded = next(iter(worker.candidates))
        before = len(worker.calls)
        with pytest.raises(ValueError, match='resident'):
            await comparison.run(tmp_path / 'busy', config=config, lock_path=lock, reviewed_lock_sha256=digest(lock),
                reviewed_annotations_sha256=comparison.plan(config)['annotations_sha256'], execute=True,
                settings=settings, transport=httpx.MockTransport(worker), provenance='synthetic')
        assert worker.loaded is not None
        assert all(path != '/api/generate' for path, _ in worker.calls[before:])
    asyncio.run(scenario())


@pytest.fixture(scope='module')
def completed(tmp_path_factory):
    """Create one replay fixture; each corruption test gets its own independent copy."""
    from src.config import Settings
    root = tmp_path_factory.mktemp('comparison-replay')
    cfg = json.loads(comparison.CONFIG.read_text())
    cfg['candidates'], cfg['seeds'] = [cfg['candidates'][0], cfg['candidates'][2]], [11, 23]
    config = root / 'config.json'; config.write_text(json.dumps(cfg))
    settings = Settings(_env_file=None, node2_ollama_url='http://192.168.1.20:11434')
    worker = Worker(comparison.specification(config))
    output, _, _ = asyncio.run(execute(config, worker, settings, root))
    return output


def refresh_inventory(output):
    """Simulate an edited manifest so semantic replay, not only hashes, is exercised."""
    manifest = json.loads((output / 'manifest.json').read_text())
    for name in manifest['artifacts']:
        manifest['artifacts'][name] = digest(output / name)
    (output / 'manifest.json').write_text(json.dumps(manifest))


@pytest.mark.parametrize('change', ['prompt', 'seed', 'thinking', 'memory', 'template', 'native_response', 'summary', 'source'])
def test_replay_rejects_rehashed_native_or_summary_tampering(completed, tmp_path, change):
    output = tmp_path / 'edited'; shutil.copytree(completed, output)
    trial = json.loads((output / 'manifest.json').read_text())['completed_trials'][0]
    path = output / trial['audit']
    entries = [json.loads(line) for line in path.read_text().splitlines()]
    generation = next(e for e in entries if e['endpoint'] == '/api/generate' and e['request']['prompt'] and e['phase'] == 'cases')
    if change == 'prompt':
        generation['request']['prompt'] = json.dumps({'message': 'Invented source'})
    elif change == 'seed':
        generation['request']['options']['seed'] = 999
    elif change == 'thinking':
        generation['response']['thinking'] = 'hidden reasoning'
    elif change == 'memory':
        next(e for e in entries if e['endpoint'] == '/api/ps' and e['response']['models'])['response']['models'][0]['size'] = 100 * 1024**3
    elif change == 'template':
        next(e for e in entries if e['endpoint'] == '/api/show')['response']['template'] = 'changed'
    elif change == 'native_response':
        generation['response']['response'] = '{}'
    elif change == 'summary':
        summary = json.loads((output / 'summary.json').read_text()); summary['selected_model'] = 'invented'
        (output / 'summary.json').write_text(json.dumps(summary))
    else:
        source = output / 'source/benchmarks/extraction/comparison_client.py'
        source.write_text(source.read_text() + '\n# edited\n')
    path.write_text(''.join(json.dumps(e) + '\n' for e in entries))
    refresh_inventory(output)
    with pytest.raises(ValueError):
        comparison.analyze(output)


def test_heldout_requires_frozen_development_and_explicit_extra_approval(config, settings, tmp_path):
    async def scenario():
        worker = Worker(comparison.specification(config))
        output, _, lock = await execute(config, worker, settings, tmp_path)
        options = dict(config=config, lock_path=lock, reviewed_lock_sha256=digest(lock),
            reviewed_annotations_sha256=comparison.plan(config)['annotations_sha256'], execute=True,
            settings=settings, transport=httpx.MockTransport(worker), provenance='synthetic', split='heldout')
        with pytest.raises(ValueError, match='heldout'):
            await comparison.run(tmp_path / 'blocked', **options)
        manifest = await comparison.run(tmp_path / 'heldout', **options, allow_heldout=True, development_bundle=output)
        assert manifest['status'] == 'COMPLETED'
        return tmp_path / 'heldout'
    output = asyncio.run(scenario())
    assert comparison.analyze(output)['candidate_for_review'] is None


def test_quality_precedes_speed_and_size_and_development_never_nominates():
    spec = comparison.specification()
    records = []
    for i, c in enumerate(spec.candidates):
        for repeat in range(4):
            summary = dict(recall=1.0 if i == 0 else 0.99, precision=1.0, exact_case_accuracy=1.0,
                median_wall_ms=1000.0 if i == 0 else 1.0, retries=0, by_document={})
            records.append(dict(candidate_id=c.id, repeat=repeat + 1, summary=summary,
                gate_failures=[], reported_allocation_max_bytes=1000000000))
    result = comparison.summarize(records, spec, split='heldout', provenance='measured')
    assert result['candidate_for_review'] == spec.candidates[0].id
    assert result['selected_model'] is None
    assert comparison.summarize(records, spec, split='development', provenance='measured')['candidate_for_review'] is None


def test_worker_endpoint_cannot_change_under_the_same_lock(config, settings, tmp_path):
    async def scenario():
        worker = Worker(comparison.specification(config))
        lock = await reviewed(config, worker, settings, tmp_path)
        changed = settings.model_copy(update={'node2_ollama_url': type(settings.node2_ollama_url)('http://192.168.1.21:11434')})
        with pytest.raises(ValueError, match='endpoint'):
            await comparison.run(tmp_path / 'different-worker', config=config, lock_path=lock, reviewed_lock_sha256=digest(lock),
                reviewed_annotations_sha256=comparison.plan(config)['annotations_sha256'], execute=True,
                settings=changed, transport=httpx.MockTransport(worker), provenance='synthetic')
        assert not (tmp_path / 'different-worker').exists()
    asyncio.run(scenario())


def test_cancelled_generation_keeps_audit_and_releases_only_owned_model(config, settings, tmp_path):
    async def scenario():
        worker = Worker(comparison.specification(config))
        lock = await reviewed(config, worker, settings, tmp_path)
        entered = asyncio.Event()
        async def blocking(request):
            body = None if request.method == 'GET' else json.loads(request.content)
            if request.url.path == '/api/generate' and body['prompt'] and 'Calibration' not in body['prompt']:
                entered.set()
                await asyncio.Event().wait()
            return worker(request)
        output = tmp_path / 'cancelled'
        task = asyncio.create_task(comparison.run(output, config=config, lock_path=lock, reviewed_lock_sha256=digest(lock),
            reviewed_annotations_sha256=comparison.plan(config)['annotations_sha256'], execute=True,
            settings=settings, transport=httpx.MockTransport(blocking), provenance='synthetic'))
        await entered.wait()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert worker.loaded is None
        manifest = json.loads((output / 'manifest.json').read_text())
        assert manifest['status'] == 'CANCELLED'
        audit = next((output / 'audits').glob('*.jsonl')).read_text()
        assert 'CancelledError' in audit and 'unload' in audit
        assert not (output / 'summary.json').exists()
    asyncio.run(scenario())


def test_heldout_rejects_changed_gates_even_after_a_new_lock_review(config, settings, tmp_path):
    async def scenario():
        worker = Worker(comparison.specification(config))
        output, _, _ = await execute(config, worker, settings, tmp_path)
        changed = json.loads(config.read_text()); changed['gates']['recall'] = 0.1
        config.write_text(json.dumps(changed))
        lock = await reviewed(config, worker, settings, tmp_path)
        with pytest.raises(ValueError, match='freeze'):
            await comparison.run(tmp_path / 'heldout', config=config, lock_path=lock, reviewed_lock_sha256=digest(lock),
                reviewed_annotations_sha256=comparison.plan(config)['annotations_sha256'], execute=True,
                settings=settings, transport=httpx.MockTransport(worker), provenance='synthetic',
                split='heldout', allow_heldout=True, development_bundle=output)
        assert not (tmp_path / 'heldout').exists()
    asyncio.run(scenario())


@pytest.mark.parametrize('change', ['warmup_thinking', 'control_order'])
def test_replay_rejects_rehashed_warmup_or_control_order_changes(completed, tmp_path, change):
    output = tmp_path / 'edited'; shutil.copytree(completed, output)
    trial = json.loads((output / 'manifest.json').read_text())['completed_trials'][0]
    path = output / trial['audit']
    entries = [json.loads(line) for line in path.read_text().splitlines()]
    if change == 'warmup_thinking':
        warmup = next(e for e in entries if e['endpoint'] == '/api/generate' and e['phase'] == 'warmup')
        warmup['response']['thinking'] = 'extra reasoning'
    else:
        start = next(i for i, e in enumerate(entries) if e['endpoint'] == '/api/generate' and e['phase'] == 'load')
        end = next(i for i, e in enumerate(entries) if e['endpoint'] == '/api/generate' and e['phase'] == 'unload')
        entries[start], entries[end] = entries[end], entries[start]
    path.write_text(''.join(json.dumps(e) + '\n' for e in entries))
    refresh_inventory(output)
    with pytest.raises(ValueError):
        comparison.analyze(output)


def test_nontext_context_metadata_cannot_disqualify_a_supported_text_window(config, settings, tmp_path):
    async def scenario():
        worker = Worker(comparison.specification(config))
        original = worker.show
        def show(model):
            data = original(model)
            data['model_info']['vision.context_length'] = 512
            return data
        worker.show = show
        lock = await reviewed(config, worker, settings, tmp_path)
        comparison.check_lock(json.loads(lock.read_text()), comparison.plan(config), provenance='synthetic')
    asyncio.run(scenario())


def test_candidate_aliases_cannot_masquerade_as_distinct_models(config, settings, tmp_path):
    async def scenario():
        worker = Worker(comparison.specification(config))
        lock = await reviewed(config, worker, settings, tmp_path)
        data = json.loads(lock.read_text())
        data['candidates'][1]['installed']['digest'] = data['candidates'][0]['installed']['digest']
        with pytest.raises(ValueError, match='same artifact'):
            comparison.check_lock(data, comparison.plan(config), provenance='synthetic')
    asyncio.run(scenario())


def test_repeated_blocks_must_cover_whole_candidate_order_rotations(config):
    data = json.loads(config.read_text()); data['seeds'].append(37)
    config.write_text(json.dumps(data))
    with pytest.raises(ValueError, match='rotations'):
        comparison.plan(config)


@pytest.mark.parametrize('ram,configured,accepted', [
    (7784574976, 8 * 1024**3, True),
    (7784574976, None, False),
    (3639889920, 8 * 1024**3, False),
    (8 * 1024**3, None, True),
    (7 * 1024**3 - 1, 8 * 1024**3, False),
])
def test_guest_memory_reservations_require_documented_capacity(config, settings, tmp_path, ram, configured, accepted):
    """Accept reserved guest memory without admitting undersized workers."""
    worker = Worker(comparison.specification(config))
    path = asyncio.run(reviewed(config, worker, settings, tmp_path))
    lock = json.loads(path.read_text())
    lock.update(worker_ram_bytes=ram, worker_configured_ram_bytes=configured)
    design = comparison.plan(config)
    if accepted:
        comparison.check_lock(lock, design, provenance='synthetic')
    else:
        with pytest.raises(ValueError, match='worker RAM'):
            comparison.check_lock(lock, design, provenance='synthetic')
    if accepted:
        design['specification']['allocation_limit_bytes'] = ram - 1024**3 + 1
        with pytest.raises(ValueError, match='worker RAM'):
            comparison.check_lock(lock, design, provenance='synthetic')


def test_default_parameter_key_order_does_not_change_model_identity():
    """Ollama map order can change across requests; values and repeated-key order matter."""
    from benchmarks.extraction.comparison_client import show_identity
    first = {'parameters': 'top_k 20\ntop_p 0.95\nstop first\nstop second\n'}
    reordered = {'parameters': 'stop first\nstop second\ntop_p 0.95\ntop_k 20'}
    assert show_identity(first) == show_identity(reordered)
    assert first['parameters'].startswith('top_k')
    assert show_identity(first) != show_identity({'parameters': reordered['parameters'].replace('20', '21')})
    assert show_identity(first) != show_identity({'parameters': reordered['parameters'].replace('stop first\nstop second', 'stop second\nstop first')})
