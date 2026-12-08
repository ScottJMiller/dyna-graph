"""Stage 1 baseline diagnostics: plan/replay offline; execute one reviewed arm explicitly."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil
import statistics
from time import perf_counter
from types import SimpleNamespace

from pydantic import ValidationError

from benchmarks.extraction import baseline_protocol as protocol
from benchmarks.extraction import capability_battery as battery
from benchmarks.extraction import capability_corpus as corpus
from benchmarks.extraction import capability_hardware as hardware
from benchmarks.extraction import guided_extraction as guided
from benchmarks.extraction import model_comparison as comparison
from benchmarks.extraction import qualified_runner as scorer
from benchmarks.extraction.corpus import digest, read_json
from benchmarks.extraction.guided_smoke import GuidedClient
from benchmarks.extraction.runner import safe_error, timestamp, write_json
from src.extraction.claim_ingestion import settled
from src.extraction.claim_parser import ClaimValidationError, validate_response
from src.network.ollama_client import OllamaError, generation_evidence

VARIANTS = ('control', 'schema', 'source', 'sampler', 'repaired')
CODE_FILES = (*battery.CODE_FILES, 'benchmarks/extraction/baseline_protocol.py',
              'benchmarks/extraction/baseline_runner.py')


def system(case, variant):
    """Change source instructions only in the declared source and combined arms."""
    return (protocol.instructions(corpus.VOCABULARY, case['focus'])
            if variant in ('source', 'repaired') else corpus.system(case))


def plan(variant='repaired'):
    """Reuse frozen development sources/labels; no settings, hardware or network access."""
    if variant not in VARIANTS:
        raise ValueError('unknown baseline variant')
    original = battery.plan()
    schema = protocol.output_schema(corpus.VOCABULARY) if variant in ('schema', 'repaired') else corpus.schema()
    if variant in ('schema', 'repaired'):
        schema['$defs']['Value']['anyOf'][0]['properties']['type'] = {'const': 'text'}
    cases = [c for c in original['cases'] if c['level']]
    probe = dict(cases[0], source='Calibration message with no factual assertions.', focus=None)
    for case in [probe, *cases]:
        guided.request_prompt(case['source'], system(case, variant))
    return dict(protocol=protocol.PROTOCOL, variant=variant, split='development', seed=11,
        cases=cases, cache_probe=probe, extraction_schema=schema,
        corpus_sha256=original['corpus_sha256'], specification=original['specification'],
        sampler_overrides=protocol.SAMPLER if variant in ('sampler', 'repaired') else None,
        planned_extractions=len(cases), cache_requests=2, maximum_prediction_requests=2 + 2 * len(cases),
        selected_model=None, review_status=original['review_status'])


def delivery(case, attempt):
    """Score one delivered response independently; operational accuracy stays unknown."""
    errors, resolutions, validation = [], [], None
    if 'error' in attempt:
        return dict(status='operational_failure', quality=None, errors=[], resolutions=[])
    reply = attempt['result']
    if reply['error'] is not None or reply['done_reason'] == 'length':
        return dict(status='operational_failure', quality=None, errors=[], resolutions=[])
    try:
        normalized, resolutions = guided.resolve_evidence(guided.read_json(reply['response']), case['source'])
        validation = validate_response(json.dumps(normalized, ensure_ascii=False), case['source'], corpus.VOCABULARY)
    except (ClaimValidationError, ValidationError) as exc:
        errors = guided.feedback(exc)
    result = SimpleNamespace(validation=validation)
    return dict(status='valid' if validation is not None else 'invalid',
        quality=scorer.score(case['expected'], result, case['source']), errors=errors,
        resolutions=resolutions if validation is not None else [])


def evaluate(case, attempts, variant):
    """Reconstruct correction prompts and keep first-pass accuracy separate from repairs."""
    if not 1 <= len(attempts) <= 2:
        raise ValueError('one or two extraction attempts required')
    previous, errors = None, None
    for index, attempt in enumerate(attempts):
        expected = guided.request_prompt(case['source'], system(case, variant), errors=errors, previous=previous)
        if attempt['prompt'] != expected or attempt['system'] != system(case, variant):
            raise ValueError('source-only request or correction differs')
        measured = delivery(case, attempt)
        if index == 0:
            first = measured
        if index < len(attempts) - 1:
            if measured['status'] == 'valid' or 'error' in attempt:
                raise ValueError('unexpected correction after valid/transport outcome')
            reply = attempt['result']
            if reply['error'] is not None:
                errors = guided.feedback(ClaimValidationError('prediction aborted; return complete source-grounded JSON'))
            elif reply['done_reason'] == 'length':
                errors = guided.feedback(ClaimValidationError('output truncated; return complete bounded JSON without dropping qualifiers'))
            else:
                errors = measured['errors']
            previous = reply['response']
    if len(attempts) == 1 and 'error' not in attempts[0] and measured['status'] != 'valid':
        raise ValueError('missing mandatory correction after invalid delivery')
    return dict(first_pass=first, final=measured, retry_count=len(attempts) - 1)


def summarize(rows, cache_entries):
    """Report delivered fidelity and correction cost without choosing a model."""
    result = dict(protocol=protocol.PROTOCOL, completed_cases=len(rows), selected_model=None,
        cache_probes=[protocol.cache_metrics(e['response']) for e in cache_entries],
        repair_requests=sum(r['retry_count'] for r in rows),
        repair_generation_seconds=sum((a['result']['latency_ms'] if 'result' in a else a['error']['latency_ms']) / 1000
            for r in rows for a in r['attempts'][1:]),
        repairs_to_exact=sum(r['retry_count'] and not bool(r['first_pass']['quality'] and r['first_pass']['quality']['exact'])
            and bool(r['final']['quality'] and r['final']['quality']['exact']) for r in rows),
        note='Diagnostic development screen, not a capability maximum or production selection. '
             'Missing cache counts are unknown; repeat probes do not prove a cache mechanism. '
             'Control vs one-change arms supports attribution; repaired changes several factors. '
             'Model allocation is not OS peak memory. No graph-memory utility is measured.')
    for name in ('first_pass', 'final'):
        scored = [r[name]['quality'] for r in rows if r[name]['quality'] is not None]
        tp, fp, fn = (sum(q[k] for q in scored) for k in ('tp', 'fp', 'fn'))
        result[name] = dict(scored=len(scored), unknown_accuracy=len(rows) - len(scored), tp=tp, fp=fp, fn=fn,
            precision=scorer.ratio(tp, tp + fp), recall=scorer.ratio(tp, tp + fn),
            exact_cases=sum(q['exact'] for q in scored), delivered_cases=len(rows))
    seconds = [r['wall_ms'] / 1000 for r in rows]
    result['mean_case_seconds'] = statistics.mean(seconds) if seconds else None
    result['median_case_seconds'] = statistics.median(seconds) if seconds else None
    result['exact_delivery_by_deadline_seconds'] = {str(target): dict(
        successes=sum(bool(r['final']['quality'] and r['final']['quality']['exact']) and r['wall_ms'] <= target * 1000 for r in rows),
        attempted=len(rows), planned=7) for target in battery.specification()['latency_targets_seconds']}
    return result


async def run(output, *, candidate_id, variant, lock_path, hardware_path,
              reviewed_lock_sha256, reviewed_hardware_sha256, reviewed_design_sha256,
              execute=False, settings=None, transport=None, provenance='measured', progress=None):
    """Measure one local arm; stop on transport failure and always release owned residency."""
    design = plan(variant)
    from src.storage.claim_store import digest as record_digest
    if (execute is not True or provenance not in ('measured', 'synthetic')
            or (transport is not None and provenance != 'synthetic')):
        raise ValueError('explicit execution required; injected HTTP must be synthetic')
    if (digest(lock_path) != reviewed_lock_sha256 or digest(hardware_path) != reviewed_hardware_sha256
            or record_digest(design) != reviewed_design_sha256):
        raise ValueError('reviewed lock/hardware/design differs')
    lock, hw = read_json(lock_path), read_json(hardware_path)
    comparison.check_lock(lock, comparison.plan(), provenance=provenance)
    identity = hardware.fingerprint(hw['worker'], hw.get('host'), hw.get('vm_configuration'))
    worker = hw['worker']['identity']
    if (worker['hostname'] != lock['worker_id'] or worker['total_ram_bytes'] != lock['worker_ram_bytes']
            or len(worker['affinity']) < design['specification']['threads']):
        raise ValueError('reviewed worker identity/RAM/affinity differs')
    candidate = next((c for c in comparison.specification().candidates if c.id == candidate_id), None)
    if candidate is None:
        raise ValueError('candidate is not in reviewed pool')
    pin = next(p for p in lock['candidates'] if p['id'] == candidate_id)
    output = Path(output)
    if output.exists():
        raise ValueError('output must be fresh')
    if settings is None:
        from src.config import get_settings
        settings = get_settings()
    if settings.node_url('node2') != lock['worker_endpoint']:
        raise ValueError('worker endpoint differs')
    settings = settings.model_copy(update={'node2_ollama_num_threads': design['specification']['threads'],
        'ollama_inference_timeout_seconds': float(design['specification']['request_timeout_seconds'])})
    frozen = {name: digest(comparison.ROOT / name) for name in CODE_FILES}
    output.mkdir(parents=True)
    for name in frozen:
        target = output / 'source' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(comparison.ROOT / name, target)
    for name, path in [('lock.json', lock_path), ('hardware.json', hardware_path)]:
        shutil.copyfile(path, output / name)
    write_json(output / 'design.json', design)
    manifest = dict(protocol=protocol.PROTOCOL, variant=variant, source=provenance, status='RUNNING',
        candidate_id=candidate_id, model_pin=pin, hardware_identity=identity,
        design_sha256=reviewed_design_sha256, lock_sha256=reviewed_lock_sha256,
        hardware_sha256=reviewed_hardware_sha256, code_sha256=frozen, completed_cases=0,
        started_at=timestamp(), finished_at=None, failure=None, artifacts={})
    write_json(output / 'manifest.json', manifest)
    rows = []
    client_type = protocol.BaselineClient if design['sampler_overrides'] else GuidedClient
    try:
        async with client_type(settings, candidate.model_dump(), seed=design['seed'],
                allocation_limit=comparison.specification().allocation_limit_bytes,
                output_schema=design['extraction_schema'], audit_path=output / 'audit.jsonl', transport=transport) as client:
            try:
                if await client.describe() != pin:
                    raise ValueError('model/runtime metadata changed')
                await client.load()
                client.phase = 'cache_probe'
                probe = design['cache_probe']
                for _ in range(design['cache_requests']):
                    reply = await client.generate_structured(guided.request_prompt(probe['source'], system(probe, variant)),
                        system=system(probe, variant), max_tokens=128)
                    if reply.error is not None or reply.done_reason == 'length':
                        raise ValueError('cache probe prediction aborted or truncated; see native audit')
                client.phase = 'cases'
                with (output / 'outcomes.jsonl').open('x') as stream:
                    for case in design['cases']:
                        calls = []
                        async def generate(prompt, system):
                            attempt = dict(prompt=prompt, system=system)
                            calls.append(attempt)
                            try:
                                reply = await client.generate_structured(prompt, system=system, max_tokens=2048)
                            except OllamaError as exc:
                                attempt['error'] = safe_error(exc)
                                raise
                            attempt['result'] = generation_evidence(reply)
                            return reply
                        started = perf_counter()
                        operational = None
                        if variant in ('source', 'repaired'):
                            extractor = protocol.BaselineExtractor(generate, corpus.VOCABULARY, focus=case['focus'])
                        else:
                            extractor = guided.GuidedExtractor(generate, corpus.VOCABULARY)
                            extractor.system = system(case, variant)
                        try:
                            await extractor.extract(case['source'])
                        except OllamaError as exc:
                            operational = exc
                        row = dict(case_id=case['id'], attempts=calls, wall_ms=(perf_counter() - started) * 1000,
                            **evaluate(case, calls, variant))
                        stream.write(json.dumps(row, allow_nan=False) + '\n')
                        stream.flush()
                        rows.append(row)
                        manifest['completed_cases'] = len(rows)
                        write_json(output / 'manifest.json', manifest)
                        if progress:
                            progress(f'CASE {len(rows)}/7 {case["id"]} {row["final"]["status"]} wall_s={row["wall_ms"]/1000:.2f}')
                        if operational is not None:
                            raise operational
                if await client.describe() != pin:
                    raise ValueError('model/runtime metadata changed during baseline')
            finally:
                await settled(client.unload())
        if (frozen != {name: digest(comparison.ROOT / name) for name in CODE_FILES}
                or design != plan(variant) or digest(lock_path) != reviewed_lock_sha256
                or digest(hardware_path) != reviewed_hardware_sha256):
            raise ValueError('frozen source/design/inputs changed')
        entries = [json.loads(line) for line in (output / 'audit.jsonl').read_text().splitlines()]
        write_json(output / 'summary.json', summarize(rows, [e for e in entries if e['phase'] == 'cache_probe' and e['endpoint'] == '/api/generate']))
        manifest['status'] = 'COMPLETED'
    except BaseException as exc:
        manifest['status'] = 'CANCELLED' if isinstance(exc, asyncio.CancelledError) else 'FAILED'
        manifest['failure'] = safe_error(exc)
        raise
    finally:
        manifest['finished_at'] = timestamp()
        manifest['artifacts'] = {str(p.relative_to(output)): digest(p) for p in sorted(output.rglob('*'))
                                 if p.is_file() and p.name != 'manifest.json'}
        write_json(output / 'manifest.json', manifest)
    return manifest


def analyze(output):
    """Replay labels, source requests, sampler controls, native counters and cleanup offline."""
    from src.storage.claim_store import digest as record_digest
    output = Path(output)
    manifest, design = read_json(output / 'manifest.json'), read_json(output / 'design.json')
    if manifest['protocol'] != protocol.PROTOCOL or manifest['status'] not in ('COMPLETED', 'FAILED', 'CANCELLED'):
        raise ValueError('baseline is not finalized')
    if design != plan(manifest['variant']) or record_digest(design) != manifest['design_sha256']:
        raise ValueError('frozen design differs')
    required = {'design.json', 'lock.json', 'hardware.json', 'audit.jsonl'}
    if manifest['status'] == 'COMPLETED':
        required.update(('outcomes.jsonl', 'summary.json'))
    if not required <= set(manifest['artifacts']) or set(manifest['code_sha256']) != set(CODE_FILES):
        raise ValueError('missing source/evidence inventory')
    for name, sha in manifest['artifacts'].items():
        path = (output / name).resolve()
        if not path.is_relative_to(output.resolve()) or digest(path) != sha:
            raise ValueError('artifact identity differs')
    for name, sha in manifest['code_sha256'].items():
        if digest(comparison.ROOT / name) != sha or digest(output / 'source' / name) != sha:
            raise ValueError('replay code differs; use matching source snapshot')
    lock, hw = read_json(output / 'lock.json'), read_json(output / 'hardware.json')
    comparison.check_lock(lock, comparison.plan(), provenance=manifest['source'])
    pin = next(p for p in lock['candidates'] if p['id'] == manifest['candidate_id'])
    if (digest(output / 'lock.json') != manifest['lock_sha256'] or pin != manifest['model_pin']
            or digest(output / 'hardware.json') != manifest['hardware_sha256']
            or hardware.fingerprint(hw['worker'], hw.get('host'), hw.get('vm_configuration')) != manifest['hardware_identity']):
        raise ValueError('reviewed model/hardware identity differs')
    path = output / 'outcomes.jsonl'
    rows = [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
    if len(rows) != manifest['completed_cases'] or len(rows) > len(design['cases']):
        raise ValueError('case count differs')
    for row, case in zip(rows, design['cases']):
        if row['case_id'] != case['id'] or any(row[key] != value for key, value in evaluate(case, row['attempts'], design['variant']).items()):
            raise ValueError('replayed source/scores differ')
        if type(row['wall_ms']) not in (int, float) or not 0 <= row['wall_ms'] < float('inf'):
            raise ValueError('invalid case elapsed time')
        durations = [a['result']['latency_ms'] if 'result' in a else a['error']['latency_ms'] for a in row['attempts']]
        if row['wall_ms'] + 1 < sum(durations):
            raise ValueError('case latency excludes an attempt')
    audit = [json.loads(line) for line in (output / 'audit.jsonl').read_text().splitlines()]
    probes, native, allocations = [], [], []
    loads = unloads = 0
    for entry in audit:
        request, response = entry.get('request'), entry.get('response')
        if entry['endpoint'] == '/api/show' and response and comparison.show_identity(response) != pin['show']:
            raise ValueError('native model defaults/template differ')
        if entry['endpoint'] == '/api/version' and response and response.get('version') != pin['server_version']:
            raise ValueError('native runtime differs')
        if entry['endpoint'] == '/api/ps' and response and response.get('models'):
            models = response['models']
            model = models[0]
            if (len(models) != 1 or model.get('name') != pin['model'] or model.get('digest') != pin['installed']['digest']
                    or model.get('context_length') != 8192 or model.get('size_vram') != 0
                    or type(model.get('size')) is not int or not 0 < model['size'] <= comparison.specification().allocation_limit_bytes):
                raise ValueError('native allocation identity differs')
            allocations.append(model['size'])
        if entry['endpoint'] != '/api/generate' or not request:
            continue
        if not request.get('prompt'):
            loads += entry['phase'] == 'load'
            unloads += entry['phase'] == 'unload'
            continue
        expected = dict(seed=design['seed'], num_gpu=0, temperature=0, repeat_penalty=1.1,
            num_ctx=8192, num_thread=design['specification']['threads'],
            num_predict=128 if entry['phase'] == 'cache_probe' else 2048)
        expected.update(design['sampler_overrides'] or {})
        if (request.get('model') != pin['model'] or request.get('stream') is not False
                or request.get('format') != design['extraction_schema']
                or request.get('think') != (False if 'thinking' in pin['show']['capabilities'] else None)
                or request.get('options') != expected):
            raise ValueError('native generation controls differ')
        if response and (response.get('model') != pin['model'] or response.get('done') is not True or response.get('thinking')):
            raise ValueError('native response identity differs')
        if entry['phase'] == 'cache_probe':
            probe = design['cache_probe']
            if (request['system'] != system(probe, design['variant'])
                    or request['prompt'] != guided.request_prompt(probe['source'], request['system'])):
                raise ValueError('cache probe request differs')
            if response:
                protocol.cache_metrics(response)
            probes.append(entry)
        elif entry['phase'] == 'cases':
            native.append(entry)
        else:
            raise ValueError('prediction outside declared phases')
    attempts = [a for row in rows for a in row['attempts']]
    if len(native) < len(attempts):
        raise ValueError('missing native attempts')
    for entry, attempt in zip(native, attempts):
        if entry['request']['prompt'] != attempt['prompt'] or entry['request']['system'] != attempt['system']:
            raise ValueError('native source differs')
        response = entry.get('response')
        if 'result' in attempt:
            result = attempt['result']
            if response is None:
                if (entry.get('error', {}).get('server_error') != 'prediction aborted, token repeat limit reached'
                        or result['error'] != 'token_repeat_limit' or result['response'] is not None):
                    raise ValueError('unaccounted prediction failure')
            elif (response['response'] != result['response'] or response.get('eval_count') != result['generated_tokens']
                    or response.get('prompt_eval_count') != result['prompt_tokens']
                    or response.get('done_reason') != result['done_reason'] or result['error'] is not None
                    or result['node'] != 'node2' or result['model'] != pin['model']):
                raise ValueError('native reply differs from scored attempt')
        elif entry.get('error', {}).get('kind') != attempt['error']['kind']:
            raise ValueError('native operational failure differs')
    completed = manifest['status'] == 'COMPLETED'
    if completed and (len(rows) != 7 or len(native) != len(attempts) or len(probes) != 2
            or any('response' not in p for p in probes) or not loads or loads != unloads or not allocations
            or audit[-1]['endpoint'] != '/api/ps' or audit[-1].get('response') != {'models': []}):
        raise ValueError('missing completion/cleanup evidence')
    report = summarize(rows, [p for p in probes if 'response' in p])
    if (output / 'summary.json').exists() and report != read_json(output / 'summary.json'):
        raise ValueError('summary differs')
    return dict(status=manifest['status'], source=manifest['source'], variant=design['variant'],
        candidate_id=manifest['candidate_id'], hardware_identity=manifest['hardware_identity'],
        sampled_reported_allocation_max_bytes=max(allocations) if allocations else None,
        worker_peak_rss_bytes=None, unscored_native_attempts=len(native) - len(attempts), **report)


def main(argv=None):
    """Plan and analyze without private settings; never automatically advance an arm."""
    from src.storage.claim_store import digest as record_digest
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--execute', action='store_true')
    modes.add_argument('--analyze', type=Path)
    parser.add_argument('--variant', choices=VARIANTS, default='repaired')
    for name in ('candidate', 'reviewed-lock-sha256', 'reviewed-hardware-sha256', 'reviewed-design-sha256'):
        parser.add_argument('--' + name)
    for name in ('output', 'lock', 'hardware'):
        parser.add_argument('--' + name, type=Path)
    args = parser.parse_args(argv)
    if args.analyze:
        print('BASELINE ANALYSIS OK:', json.dumps(analyze(args.analyze), indent=2))
    elif args.execute:
        if not all((args.candidate, args.output, args.lock, args.hardware)):
            parser.error('execution needs candidate, fresh output, lock and hardware')
        result = asyncio.run(run(args.output, candidate_id=args.candidate, variant=args.variant,
            lock_path=args.lock, hardware_path=args.hardware, reviewed_lock_sha256=args.reviewed_lock_sha256,
            reviewed_hardware_sha256=args.reviewed_hardware_sha256, reviewed_design_sha256=args.reviewed_design_sha256,
            execute=True, progress=lambda message: print(timestamp(), message, flush=True)))
        print('BASELINE FINISHED:', result['status'], result['completed_cases'])
    else:
        design = plan(args.variant)
        print(f'PLAN ONLY: {args.variant}; 7 development extractions + 2 cache probes; at most 16 predictions; no requests or files')
        print('DESIGN SHA256:', record_digest(design))


if __name__ == '__main__':
    main()
