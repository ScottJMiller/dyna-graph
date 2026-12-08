"""Plan-first qualified-model comparison; explicit execution and held-out gates.

Research tooling only. No imports download/load models, read private settings,
open graph databases or start network requests. Runtime behavior is unchanged.
"""

import argparse
import asyncio
import copy
import json
from pathlib import Path
import statistics
import shutil
import sys

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from benchmarks.extraction import qualified_runner as baseline
from benchmarks.extraction.comparison_client import ComparisonClient, NativeGeneration, show_identity
from benchmarks.extraction.corpus import digest, read_json
from benchmarks.extraction.runner import safe_error, timestamp, write_json
from src.extraction.claim_extractor import instructions
from src.extraction.claim_ingestion import settled
from src.network.ollama_client import OllamaError
from src.storage.claim_store import digest as record_digest

ROOT = Path(__file__).resolve().parents[2]
CONFIG = Path(__file__).with_suffix('.json')
PROTOCOL = 'qualified-model-comparison-v1'
CODE_FILES = (*baseline.CODE_FILES, 'benchmarks/extraction/model_comparison.py',
              'benchmarks/extraction/comparison_client.py')
WARMUP = json.dumps({'message': 'Calibration message with no factual assertions.'})


class Candidate(BaseModel):
    """One deployable local configuration, not a claim about model-family superiority."""
    model_config = ConfigDict(strict=True, frozen=True, extra='forbid')
    id: str = Field(pattern=r'^[a-z0-9][a-z0-9-]{0,39}$')
    model: str = Field(min_length=1, max_length=128, pattern=r'^[A-Za-z0-9_.:/-]+$')
    quantization: str = Field(min_length=1, max_length=32)
    thinking: bool


class Gates(BaseModel):
    """Freeze quality requirements before held-out predictions are seen."""
    model_config = ConfigDict(strict=True, frozen=True, extra='forbid', allow_inf_nan=False)
    precision: float = Field(ge=0, le=1)
    recall: float = Field(ge=0, le=1)
    exact_case_accuracy: float = Field(ge=0, le=1)
    require_exact_rule_cases: bool = True


class Specification(BaseModel):
    """Shared corpus, CPU settings and balanced repeated blocks for all candidates."""
    model_config = ConfigDict(strict=True, frozen=True, extra='forbid')
    version: int = Field(ge=1, le=1)
    protocol: str = PROTOCOL
    candidates: list[Candidate] = Field(min_length=2, max_length=8)
    seeds: list[int] = Field(min_length=2, max_length=8)
    threads: int = Field(ge=1, le=64)
    allocation_limit_bytes: int = Field(ge=1, le=16 * 1024**3)
    gates: Gates

    @model_validator(mode='after')
    def identities(self):
        """Refuse ambiguous paths, duplicate configurations or repeated pseudo-replicates."""
        if self.protocol != PROTOCOL:
            raise ValueError('unknown comparison protocol')
        if len({c.id for c in self.candidates}) != len(self.candidates) or len({c.model for c in self.candidates}) != len(self.candidates):
            raise ValueError('candidate IDs and models must be unique')
        if len(set(self.seeds)) != len(self.seeds) or any(not 0 <= s <= 2**31 - 1 for s in self.seeds):
            raise ValueError('seeds must be unique nonnegative 31-bit integers')
        if len(self.seeds) % len(self.candidates):
            raise ValueError('seed count must cover whole candidate-order rotations')
        return self


def specification(path=CONFIG):
    """Read public configuration without private environment or model access."""
    return Specification.model_validate(read_json(path))


def schedule(spec):
    """Rotate candidate order by block; each seed is shared by every candidate."""
    result = []
    for repeat, seed in enumerate(spec.seeds):
        offset = repeat % len(spec.candidates)
        for candidate in spec.candidates[offset:] + spec.candidates[:offset]:
            result.append(dict(repeat=repeat + 1, seed=seed, candidate_id=candidate.id,
                path=f'runs/r{repeat + 1:02d}/{candidate.id}', audit=f'audits/r{repeat + 1:02d}-{candidate.id}.jsonl'))
    return result


def plan(config=CONFIG, *, split='development'):
    """Validate frozen labels/spec and return the full design without writing files."""
    spec = specification(config)
    selected, labels, _, _ = baseline.plan(split=split)
    return dict(protocol=PROTOCOL, split=split, candidates=len(spec.candidates), repetitions=len(spec.seeds),
        cases_per_trial=len(selected), measured_cases=len(selected) * len(schedule(spec)),
        specification=spec.model_dump(mode='json'), config_sha256=digest(config),
        annotations_sha256=labels['annotations_sha256'], trials=schedule(spec))


def check_lock(lock, design, *, provenance):
    """Validate explicit operator attestations and exact candidate/model metadata pins."""
    if (lock.get('protocol') != PROTOCOL or lock.get('source') != provenance
            or lock.get('config_sha256') != design['config_sha256']
            or lock.get('annotations_sha256') != design['annotations_sha256']):
        raise ValueError('lock provenance, configuration or annotation identity differs')
    if any(lock.get(key) is not True for key in ('reviewed', 'exclusive_worker', 'tokenizer_and_framing_reviewed')):
        raise ValueError('lock needs explicit review, exclusive worker and tokenizer/framing review')
    if not isinstance(lock.get('worker_id'), str) or not lock['worker_id'].strip():
        raise ValueError('lock must identify the reviewed worker')
    if not isinstance(lock.get('worker_endpoint'), str) or not lock['worker_endpoint']:
        raise ValueError('lock must pin its private worker endpoint')
    ram = lock.get('worker_ram_bytes')
    limit = design['specification']['allocation_limit_bytes']
    configured = lock.get('worker_configured_ram_bytes')
    # Guests reserve RAM: an 8 GiB VM can expose less than 8 billion usable bytes.
    configured_baseline = type(configured) is int and configured >= 8 * 1024**3
    if (type(ram) is not int or ram < 7 * 1024**3
            or (ram < 8 * 1000**3 and not configured_baseline)
            or ram < limit + 1024**3):
        raise ValueError('worker RAM needs the 8 GB baseline (or documented 8 GiB guest), '
                         'at least 7 GiB usable and 1 GiB above the allocation budget')
    pins = lock.get('candidates')
    if not isinstance(pins, list) or [p.get('id') for p in pins] != [c['id'] for c in design['specification']['candidates']]:
        raise ValueError('lock candidate inventory differs')
    for pin, candidate in zip(pins, design['specification']['candidates']):
        if pin['model'] != candidate['model'] or pin.get('show_sha256') != record_digest(pin.get('show')):
            raise ValueError('lock native template/model metadata changed')
        installed = pin.get('installed', {})
        sha = installed.get('digest', '')
        if (len(sha) != 64 or any(c not in '0123456789abcdef' for c in sha)
                or installed.get('name') != candidate['model']
                or installed.get('quantization_level') != candidate['quantization']
                or type(installed.get('size_bytes')) is not int or installed['size_bytes'] <= 0
                or not pin.get('server_version')):
            raise ValueError('lock lacks exact installed model identity')
    if len({p['installed']['digest'] for p in pins}) != len(pins):
        raise ValueError('candidate aliases resolve to the same artifact')
    if len({p['server_version'] for p in pins}) != 1:
        raise ValueError('all candidates must use the same runtime version')


async def inspect(config=CONFIG, *, settings=None, transport=None, provenance='measured'):
    """Read version/tags/show only; return an unapproved lock draft, never load models."""
    if transport is not None and provenance != 'synthetic':
        raise ValueError('injected transport must be explicitly synthetic')
    design = plan(config)
    if settings is None:
        from src.config import get_settings
        settings = get_settings()
    spec = specification(config)
    pins = []
    for candidate in spec.candidates:
        async with ComparisonClient(settings, candidate.model_dump(), transport=transport) as client:
            pins.append(await client.describe())
    return dict(protocol=PROTOCOL, source=provenance, config_sha256=design['config_sha256'],
        annotations_sha256=design['annotations_sha256'], inspected_at=timestamp(),
        reviewed=False, worker_id=None, worker_endpoint=settings.node_url('node2'), worker_ram_bytes=None, exclusive_worker=False,
        tokenizer_and_framing_reviewed=False, candidates=pins)


def code_hashes():
    """Pin comparison and existing validation/scoring code, without runtime graph imports."""
    return {name: digest(ROOT / name) for name in CODE_FILES}


def gate(summary, rows, selected, thresholds):
    """Require preservation, exact rule cases and explicit unknowns, not JSON success alone."""
    reasons = []
    for key in ('precision', 'recall', 'exact_case_accuracy'):
        if summary[key] is None or summary[key] < thresholds[key]:
            reasons.append(key)
    if summary['failed_outputs']:
        reasons.append('invalid_outputs')
    if summary['unresolved_matched'] != summary['unresolved_required'] or summary['unresolved_extra']:
        reasons.append('unresolved_fidelity')
    if thresholds['require_exact_rule_cases'] and any(
        not row['score']['exact'] and any(c['kind'] == 'rule' for c in label['expected']['claims'])
        for row, (_, label) in zip(rows, selected)):
        reasons.append('rule_cases')
    return reasons


def summarize(trials, spec, *, split, provenance):
    """Rank quality first, then latency, then allocation; synthetic/dev never nominate."""
    candidates = []
    for candidate in spec.candidates:
        blocks = [t for t in trials if t['candidate_id'] == candidate.id]
        summaries = [b['summary'] for b in blocks]
        rank = {key: min((s[key] or 0.0) for s in summaries) for key in ('recall', 'precision', 'exact_case_accuracy')}
        record = dict(candidate_id=candidate.id, model=candidate.model, quantization=candidate.quantization,
            quality_floor=rank, passes_all_blocks=all(not b['gate_failures'] for b in blocks),
            failures=[dict(repeat=b['repeat'], reasons=b['gate_failures']) for b in blocks if b['gate_failures']],
            median_block_wall_ms=statistics.median(s['median_wall_ms'] for s in summaries),
            block_median_range_ms=[min(s['median_wall_ms'] for s in summaries), max(s['median_wall_ms'] for s in summaries)],
            retries=sum(s['retries'] for s in summaries),
            reported_allocation_max_bytes=max(b['reported_allocation_max_bytes'] for b in blocks),
            sampled_worker_peak_rss_bytes=None,
            by_document=[dict(repeat=b['repeat'], scores=b['summary']['by_document']) for b in blocks])
        candidates.append(record)
    candidates.sort(key=lambda c: (-c['quality_floor']['recall'], -c['quality_floor']['precision'],
        -c['quality_floor']['exact_case_accuracy'], c['median_block_wall_ms'], c['reported_allocation_max_bytes'], c['candidate_id']))
    eligible = [c for c in candidates if c['passes_all_blocks']]
    proposed = eligible[0]['candidate_id'] if eligible and split == 'heldout' and provenance == 'measured' else None
    return dict(protocol=PROTOCOL, source=provenance, split=split, candidates=candidates,
        candidate_for_review=proposed, selected_model=None,
        selection_status='requires_semantic_and_worker_memory_review' if proposed else 'no_selection',
        note='Structural agreement on correlated document excerpts; repeated blocks are not independent datasets. '
             'Timing includes corrective generations and allocation observation overhead; load/warmup is separate. '
             'Native templates and quantizations differ. Reported allocation is not worker OS RSS or a peak-RAM guarantee. '
             'No production selection/deployment occurs automatically.')


async def run(output, *, lock_path, reviewed_lock_sha256, reviewed_annotations_sha256,
              config=CONFIG, split='development', execute=False, allow_heldout=False,
              development_bundle=None, settings=None, transport=None, provenance='measured', progress=None):
    """Execute a separately authorized fresh comparison with an operator-reviewed lock."""
    design, spec = plan(config, split=split), specification(config)
    if execute is not True or reviewed_annotations_sha256 != design['annotations_sha256']:
        raise ValueError('execution needs explicit approval and reviewed annotation SHA-256')
    if provenance not in ('measured', 'synthetic') or (transport is not None and provenance != 'synthetic'):
        raise ValueError('mock transport cannot produce measured evidence')
    lock_path = Path(lock_path)
    if reviewed_lock_sha256 != digest(lock_path):
        raise ValueError('execution needs the reviewed lock SHA-256')
    lock = read_json(lock_path)
    check_lock(lock, design, provenance=provenance)
    development = None
    if split == 'heldout':
        if allow_heldout is not True or development_bundle is None:
            raise ValueError('heldout execution needs explicit opt-in and frozen development bundle')
        development = await asyncio.to_thread(analyze, development_bundle)
        previous = read_json(Path(development_bundle) / 'manifest.json')
        if (previous['split'] != 'development' or previous['lock_sha256'] != reviewed_lock_sha256
                or previous['design']['config_sha256'] != design['config_sha256'] or previous['code_sha256'] != code_hashes()
                or previous['source'] != provenance):
            raise ValueError('development model/configuration/code freeze differs')
    output = Path(output)
    if output.exists():
        raise FileExistsError('comparison output must be a fresh directory')
    if settings is None:
        from src.config import get_settings
        settings = get_settings()
    if settings.node_url('node2') != lock['worker_endpoint']:
        raise ValueError('worker endpoint differs from the reviewed lock')
    settings = settings.model_copy(update={'node2_ollama_num_threads': spec.threads})
    output.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(config, output / 'specification.json')
    shutil.copyfile(lock_path, output / 'lock.json')
    if development is not None:
        shutil.copyfile(Path(development_bundle) / 'manifest.json', output / 'development-manifest.json')
    frozen = code_hashes()
    for name in frozen:
        target = output / 'source' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    manifest = dict(protocol=PROTOCOL, version=1, status='RUNNING', source=provenance, split=split,
        started_at=timestamp(), finished_at=None, design=design, lock_sha256=reviewed_lock_sha256,
        code_sha256=frozen, worker_id=lock['worker_id'],
        development_manifest_sha256=None if development is None else digest(Path(development_bundle) / 'manifest.json'),
        completed_trials=[], current_trial=None, failure=None, artifacts={})
    write_json(output / 'manifest.json', manifest)
    selected, _, vocabulary, _ = baseline.plan(split=split)
    pins = {pin['id']: pin for pin in lock['candidates']}
    results = []
    try:
        for trial in design['trials']:
            manifest['current_trial'] = trial
            candidate = next(c for c in spec.candidates if c.id == trial['candidate_id'])
            if progress:
                progress(f'TRIAL r{trial["repeat"]} {candidate.id} seed={trial["seed"]}')
            async with ComparisonClient(settings, candidate.model_dump(), seed=trial['seed'],
                allocation_limit=spec.allocation_limit_bytes, audit_path=output / trial['audit'], transport=transport) as client:
                try:
                    if await client.describe() != pins[candidate.id]:
                        raise ValueError('installed artifact, native template or runtime changed since review')
                    await client.load()
                    client.phase = 'warmup'
                    warmup = await client.generate_structured(WARMUP, system=instructions(vocabulary), max_tokens=128)
                    if warmup.error is not None:
                        raise ValueError('warmup prediction aborted')
                    client.phase = 'cases'
                    await baseline.run(output / trial['path'], split=split, execute=True,
                        reviewed_annotations_sha256=reviewed_annotations_sha256, allow_heldout=allow_heldout,
                        settings=client.settings, client=client, provenance=provenance, progress=progress)
                    if await client.describe() != pins[candidate.id]:
                        raise ValueError('candidate metadata changed during trial')
                finally:
                    await settled(client.unload())
            summary = await asyncio.to_thread(baseline.analyze, output / trial['path'])
            rows = [baseline.read_json_line(line) for line in (output / trial['path'] / 'outcomes.jsonl').read_text().splitlines()]
            audit = [baseline.read_json_line(line) for line in (output / trial['audit']).read_text().splitlines()]
            allocations = [entry['response']['models'][0]['size'] for entry in audit
                if entry['endpoint'] == '/api/ps' and entry.get('response', {}).get('models')]
            results.append(trial | dict(summary=summary, gate_failures=gate(summary, rows, selected, spec.gates.model_dump()),
                                       reported_allocation_max_bytes=max(allocations)))
            manifest['completed_trials'].append(trial)
            write_json(output / 'manifest.json', manifest)
        if code_hashes() != frozen or digest(config) != design['config_sha256'] or digest(lock_path) != reviewed_lock_sha256:
            raise ValueError('comparison configuration/code/lock changed during execution')
        write_json(output / 'trials.json', results)
        write_json(output / 'summary.json', summarize(results, spec, split=split, provenance=provenance))
        manifest['status'], manifest['current_trial'] = 'COMPLETED', None
    except BaseException as exc:
        manifest['status'] = 'CANCELLED' if isinstance(exc, asyncio.CancelledError) else 'FAILED'
        manifest['failure'] = safe_error(exc)
        raise
    finally:
        manifest['finished_at'] = timestamp()
        manifest['artifacts'] = {str(p.relative_to(output)): digest(p) for p in sorted(output.rglob('*'))
            if p.is_file() and p != output / 'manifest.json'}
        write_json(output / 'manifest.json', manifest)
    return manifest


def analyze(output):
    """Reproduce comparisons from pinned raw model/native records without inference."""
    output = Path(output)
    manifest = read_json(output / 'manifest.json')
    if manifest.get('protocol') != PROTOCOL or manifest.get('version') != 1 or manifest.get('status') != 'COMPLETED':
        raise ValueError('analysis requires a completed comparison')
    inventory = {str(p.relative_to(output)) for p in output.rglob('*') if p.is_file() and p != output / 'manifest.json'}
    if set(manifest['artifacts']) != inventory:
        raise ValueError('comparison artifact inventory differs')
    for name, sha in manifest['artifacts'].items():
        path = output / name
        if path.is_symlink() or not path.resolve().is_relative_to(output.resolve()) or digest(path) != sha:
            raise ValueError('comparison artifact checksum/path mismatch')
    if manifest['split'] == 'heldout':
        freeze = read_json(output / 'development-manifest.json')
        if (manifest['development_manifest_sha256'] != digest(output / 'development-manifest.json')
                or freeze.get('status') != 'COMPLETED' or freeze.get('split') != 'development'
                or freeze.get('source') != manifest['source'] or freeze.get('lock_sha256') != manifest['lock_sha256']
                or freeze.get('code_sha256') != manifest['code_sha256']):
            raise ValueError('heldout development freeze receipt differs')
    elif manifest.get('development_manifest_sha256') is not None:
        raise ValueError('unexpected development freeze receipt')
    spec = specification(output / 'specification.json')
    design = plan(output / 'specification.json', split=manifest['split'])
    if manifest['design'] != design or manifest['completed_trials'] != schedule(spec):
        raise ValueError('comparison design/order differs')
    if manifest['source'] not in ('synthetic', 'measured') or manifest['lock_sha256'] != digest(output / 'lock.json'):
        raise ValueError('comparison provenance/lock differs')
    lock = read_json(output / 'lock.json')
    check_lock(lock, design, provenance=manifest['source'])
    if set(manifest['code_sha256']) != set(CODE_FILES):
        raise ValueError('comparison source inventory differs')
    for name, sha in manifest['code_sha256'].items():
        if digest(output / 'source' / name) != sha:
            raise ValueError('frozen comparison source changed')
    selected, _, vocabulary, _ = baseline.plan(split=manifest['split'])
    results = []
    for trial in schedule(spec):
        summary = baseline.analyze(output / trial['path'])
        rows = [baseline.read_json_line(line) for line in (output / trial['path'] / 'outcomes.jsonl').read_text().splitlines()]
        audit = [baseline.read_json_line(line) for line in (output / trial['audit']).read_text().splitlines()]
        candidate = next(c for c in spec.candidates if c.id == trial['candidate_id'])
        child = read_json(output / trial['path'] / 'manifest.json')
        if (child['source'] != manifest['source'] or child['model'] != candidate.model or child['node'] != 'node2'
                or child['code_sha256'] != {k: manifest['code_sha256'][k] for k in baseline.CODE_FILES}):
            raise ValueError('child provenance/model/source code differs')
        pin = next(p for p in lock['candidates'] if p['id'] == candidate.id)
        allocations = replay_native(audit, rows, candidate, trial, spec, vocabulary, selected, pin)
        results.append(trial | dict(summary=summary, gate_failures=gate(summary, rows, selected, spec.gates.model_dump()),
                                   reported_allocation_max_bytes=max(allocations)))
    if results != read_json(output / 'trials.json'):
        raise ValueError('trial accounting differs from raw evidence')
    summary = summarize(results, spec, split=manifest['split'], provenance=manifest['source'])
    if summary != read_json(output / 'summary.json'):
        raise ValueError('comparison summary differs from raw replay')
    return summary


def replay_native(audit, rows, candidate, trial, spec, vocabulary, selected, pin):
    """Check native controls, raw attempts, memory observations and prompt isolation."""
    allocations, generated, warmups, loads, unloads = [], [], [], [], []
    cases = {case.id: case for case, _ in selected}
    shows, versions, inventories = 0, 0, 0
    positions = dict(load=[], unload=[], warmup=[], cases=[])
    for position, entry in enumerate(audit):
        response = entry.get('response', {})
        if entry['endpoint'] == '/api/show':
            if show_identity(response) != pin['show']:
                raise ValueError('native template metadata differs from reviewed lock')
            shows += 1
        if entry['endpoint'] == '/api/version':
            if response.get('version') != pin['server_version']:
                raise ValueError('native runtime version changed')
            versions += 1
        if entry['endpoint'] == '/api/tags':
            installed = next((m for m in response['models'] if m['name'] == candidate.model), None)
            if (installed is None or installed.get('digest') != pin['installed']['digest']
                    or installed.get('size') != pin['installed']['size_bytes']
                    or installed.get('details', {}).get('quantization_level') != candidate.quantization
                    or installed.get('remote_host') or installed.get('remote_model')):
                raise ValueError('native installed model changed')
            inventories += 1
        if entry['endpoint'] == '/api/ps' and entry.get('response', {}).get('models'):
            models = entry['response']['models']
            if len(models) != 1 or models[0]['name'] != candidate.model or models[0]['context_length'] != 8192 or models[0]['size_vram'] != 0 or models[0].get('digest') != pin['installed']['digest']:
                raise ValueError('native residency/CPU/context differs')
            size = models[0]['size']
            if type(size) is not int or not 0 < size <= spec.allocation_limit_bytes:
                raise ValueError('native allocation exceeds budget')
            allocations.append(size)
        if entry['endpoint'] != '/api/generate':
            continue
        request = entry['request']
        if request['model'] != candidate.model:
            raise ValueError('native model identity differs')
        if not request['prompt']:
            is_unload = request.get('keep_alive') == 0
            expected_request = dict(model=candidate.model, prompt='', stream=False, keep_alive=0 if is_unload else '5m')
            if not is_unload:
                expected_request['options'] = dict(num_ctx=8192, num_thread=spec.threads, num_gpu=0)
            if request != expected_request or response.get('done') is not True or response.get('response', ''):
                raise ValueError('native load/unload control differs')
            phase = 'unload' if is_unload else 'load'
            if entry['phase'] != phase:
                raise ValueError('native control phase differs')
            positions[phase].append(position)
            (unloads if is_unload else loads).append(entry)
            continue
        if 'response' in entry:
            native = NativeGeneration.model_validate(response)
            if (not native.done or native.model != candidate.model or native.thinking
                    or (native.prompt_eval_count or 0) + (native.eval_count or 0) > 8192):
                raise ValueError('native generation identity/mode/context differs')
        elif entry['phase'] != 'cases':
            raise ValueError('completed run has a failed warmup')
        positions.get(entry['phase'], []).append(position)
        options = request['options']
        if (options != dict(num_predict=128 if entry['phase'] == 'warmup' else 2048, num_ctx=8192,
                num_thread=spec.threads, temperature=0, seed=trial['seed'], num_gpu=0, repeat_penalty=1.1)
                or request.get('think') != (False if candidate.thinking else None)
                or request.get('system') != instructions(vocabulary) or request.get('format') != 'json'
                or request.get('stream') is not False):
            raise ValueError('native generation controls/contract differ')
        if entry['phase'] == 'warmup':
            if request['prompt'] != WARMUP:
                raise ValueError('warmup source changed')
            warmups.append(entry)
        elif entry['phase'] == 'cases':
            generated.append(entry)
        else:
            raise ValueError('generation outside declared phases')
    if not allocations or len(loads) != 1 or len(unloads) != 1 or len(warmups) != 1 or shows < 2 or versions < 2 or inventories < 2:
        raise ValueError('missing native load/warmup/unload/allocation evidence')
    if not (positions['load'][0] < positions['warmup'][0] < positions['cases'][0]
            <= positions['cases'][-1] < positions['unload'][0]):
        raise ValueError('native load/warmup/case/unload order differs')
    expected = [(row, a, i) for row in rows for i, a in enumerate(row['attempts'])]
    if len(generated) != len(expected):
        raise ValueError('native generation count differs from extraction attempts')
    for entry, (row, attempt, index) in zip(generated, expected):
        prompt = entry['request']['prompt']
        suffix = '' if index == 0 else '\nPrevious output was invalid (' + row['errors'][index - 1] + '). Return complete valid source-grounded JSON.'
        if prompt != json.dumps({'message': cases[row['case_id']].text}, ensure_ascii=False) + suffix:
            raise ValueError('native source/corrective prompt differs from frozen case')
        if 'error' in entry:
            error = entry['error']
            if error.get('status_code') != 500 or error.get('server_error') != 'prediction aborted, token repeat limit reached' or attempt['error'] != 'token_repeat_limit':
                raise ValueError('unaccounted native generation failure')
        else:
            native = entry['response']
            if (native.get('thinking') or native['done'] is not True or native['model'] != attempt['model']
                    or native['response'] != attempt['response'] or native.get('prompt_eval_count') != attempt['prompt_tokens']
                    or native.get('eval_count') != attempt['generated_tokens'] or native.get('done_reason') != attempt['done_reason']
                    or attempt['latency_ms'] + 1 < entry['latency_ms']):
                raise ValueError('native response differs from scored attempt')
    return allocations


def main(argv=None):
    """Keep default execution offline; make all network/inference actions explicit."""
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--inspect', action='store_true')
    modes.add_argument('--execute', action='store_true')
    modes.add_argument('--analyze', type=Path)
    parser.add_argument('--config', type=Path, default=CONFIG)
    parser.add_argument('--lock', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--split', choices=('development', 'heldout'), default='development')
    parser.add_argument('--allow-heldout', action='store_true')
    parser.add_argument('--development-bundle', type=Path)
    parser.add_argument('--reviewed-lock-sha256')
    parser.add_argument('--reviewed-annotations-sha256')
    args = parser.parse_args(argv)
    try:
        if args.analyze:
            summary = analyze(args.analyze)
            print('COMPARISON ANALYSIS OK:', summary['source'], summary['split'])
            print(json.dumps(summary, indent=2, allow_nan=False))
        elif args.inspect:
            if args.output is None or args.output.exists():
                raise ValueError('inspection requires a fresh --output file')
            draft = asyncio.run(inspect(args.config))
            args.output.parent.mkdir(parents=True, exist_ok=True)
            write_json(args.output, draft)
            print('PREFLIGHT DRAFT WRITTEN: review worker/template pins; no model load or generation')
        elif args.execute:
            if args.output is None or args.lock is None:
                raise ValueError('execution requires --output and --lock')
            manifest = asyncio.run(run(args.output, lock_path=args.lock, config=args.config, split=args.split,
                execute=True, allow_heldout=args.allow_heldout, development_bundle=args.development_bundle,
                reviewed_lock_sha256=args.reviewed_lock_sha256, reviewed_annotations_sha256=args.reviewed_annotations_sha256,
                progress=lambda message: print(timestamp(), message, flush=True)))
            print('MODEL COMPARISON OK:', manifest['status'], len(manifest['completed_trials']))
        else:
            design = plan(args.config, split=args.split)
            print(f'PLAN ONLY: candidates={design["candidates"]} repetitions={design["repetitions"]} '
                  f'cases_per_trial={design["cases_per_trial"]} total_cases={design["measured_cases"]}; no model requests or output files')
            print('ANNOTATIONS SHA256:', design['annotations_sha256'])
            if args.lock:
                check_lock(read_json(args.lock), design, provenance='measured')
                print('REVIEWED LOCK SHA256:', digest(args.lock))
    except (OSError, ValueError, KeyError, TypeError, ValidationError, OllamaError) as exc:
        print('ERROR:', str(exc) if isinstance(exc, ValueError) else type(exc).__name__, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
