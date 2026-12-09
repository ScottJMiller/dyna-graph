"""Bounded first-pass response-format screening; plans and replay are offline."""
import argparse
import asyncio
import json
from pathlib import Path
import shutil
from time import perf_counter

from benchmarks.extraction import assignment_runner as assignments
from benchmarks.extraction import capability_corpus as corpus
from benchmarks.extraction import capability_hardware as hardware
from benchmarks.extraction import format_codec as codec
from benchmarks.extraction import format_protocol as protocol
from benchmarks.extraction.assignment_client import RoleClient, LIMIT
from benchmarks.extraction.comparison_client import NativeGeneration, show_identity
from benchmarks.extraction.corpus import digest, read_json
from benchmarks.extraction.runner import safe_error, timestamp, write_json
from src.extraction.claim_ingestion import settled
from src.network.ollama_client import OllamaClient, OllamaError, generation_evidence
from src.storage.claim_store import digest as record_digest

ROOT = assignments.ROOT
CODE_FILES = (*assignments.CODE_FILES, 'benchmarks/extraction/format_codec.py',
    'benchmarks/extraction/format_protocol.py', 'benchmarks/extraction/format_runner.py',
    'benchmarks/extraction/requirements-formats.txt')


def configured(settings, candidate):
    """Select an installed candidate without editing private settings or aliasing endpoints."""
    node = candidate['node']
    return settings.model_copy(update={f'{node}_ollama_model': candidate['model'],
        f'{node}_ollama_num_threads': candidate['threads'], 'ollama_inference_timeout_seconds': float(protocol.TIMEOUT_SECONDS)})


class FormatClient(RoleClient):
    """Preserve native role auditing while omitting format entirely in unconstrained arms."""

    def __init__(self, *args, output_format, **kwargs):
        if output_format not in codec.FORMATS:
            raise ValueError('unknown output format')
        self.output_format = output_format
        super().__init__(*args, **kwargs)

    async def _request(self, node, endpoint, schema, *, payload=None, timeout_seconds):
        if endpoint != '/api/generate' or not payload or not payload.get('prompt'):
            return await super()._request(node, endpoint, schema, payload=payload, timeout_seconds=timeout_seconds)
        if node != self.node:
            raise ValueError('format client cannot use another physical node')
        payload = dict(payload, options=dict(payload['options'], **protocol.baseline.SAMPLER, seed=11, num_gpu=0))
        if self.phase == 'warmup' or self.output_format == 'json_schema':
            payload['format'] = self.schema
        else:
            payload.pop('format', None)
        if 'thinking' in self.pin['show']['capabilities']:
            payload['think'] = False
        try:
            parsed, latency = await OllamaClient._request(self, node, endpoint, NativeGeneration,
                payload=payload, timeout_seconds=timeout_seconds)
        except BaseException as exc:
            error = dict(type=type(exc).__name__)
            if isinstance(exc, OllamaError):
                error.update(kind=exc.kind, status_code=exc.status_code, server_error=exc.server_error)
            self.audit(dict(endpoint=endpoint, request=payload, error=error))
            raise
        self.audit(dict(endpoint=endpoint, request=payload, response=parsed.model_dump(mode='json'), latency_ms=latency))
        if (not parsed.done or parsed.model != self.pin['model'] or parsed.thinking
                or (parsed.eval_count or 0) > payload['options']['num_predict']
                or (parsed.prompt_eval_count or 0) + (parsed.eval_count or 0) > 8192):
            raise ValueError('native identity/thinking/token budget differs')
        await self.allocation()
        return parsed, latency


async def inspect(*, settings=None, transport=None, provenance='measured'):
    """Read metadata for the five existing artifacts; no downloads, loads or hardware discovery."""
    if provenance not in ('measured', 'synthetic') or (transport is not None and provenance != 'synthetic'):
        raise ValueError('injected transport must be synthetic')
    if settings is None:
        from src.config import get_settings
        settings = get_settings()
    pins = []
    for candidate in protocol.candidates():
        async with RoleClient(configured(settings, candidate), candidate['role'], transport=transport) as client:
            pin = await client.describe()
            if (pin['installed']['quantization_level'] != candidate['quantization']
                    or ('thinking' in pin['show']['capabilities']) != candidate['thinking']):
                raise ValueError('installed artifact differs from candidate configuration')
            pins.append(dict(id=candidate['id'], **pin))
    return dict(protocol=protocol.PROTOCOL, source=provenance, candidate_pool_sha256=record_digest(protocol.candidates()),
        reviewed=False, exclusive_roles=False, tokenizer_and_framing_reviewed=False, candidates=pins)


def check_inputs(lock, inventories, provenance):
    """Require exact pool pins and actual role inventories; reuse the accepted hardware validator."""
    if (lock.get('protocol') != protocol.PROTOCOL or lock.get('source') != provenance
            or lock.get('candidate_pool_sha256') != record_digest(protocol.candidates())
            or any(lock.get(k) is not True for k in ('reviewed', 'exclusive_roles', 'tokenizer_and_framing_reviewed'))
            or [p.get('id') for p in lock.get('candidates', [])] != [c['id'] for c in protocol.candidates()]):
        raise ValueError('reviewed format pool lock required')
    identities = {}
    for role in ('coordinator', 'worker'):
        payload = inventories['roles'][role]
        identities[role] = hardware.fingerprint(payload['worker'], payload.get('host'), payload.get('vm_configuration'))
        role_pins = [p for p in lock['candidates'] if p['role'] == role]
        if len({p['endpoint'] for p in role_pins}) != 1 or len({p['server_version'] for p in role_pins}) != 1:
            raise ValueError('each role must use one endpoint and pinned runtime version')
    if len(set(identities.values())) != 2:
        raise ValueError('role hardware inventories must be distinct')
    for candidate, pin in zip(protocol.candidates(), lock['candidates']):
        worker = inventories['roles'][candidate['role']]['worker']['identity']
        sha = pin['installed'].get('digest', '')
        if (any(pin[k] != candidate[k] for k in ('role', 'node', 'model', 'threads'))
                or pin['show_sha256'] != record_digest(pin['show']) or not pin['server_version']
                or pin['installed'].get('name') != candidate['model']
                or pin['installed'].get('quantization_level') != candidate['quantization']
                or len(sha) != 64 or any(c not in '0123456789abcdef' for c in sha)
                or pin['allocation_limit_bytes'] != LIMIT or worker['total_ram_bytes'] < LIMIT + 1024**3
                or candidate['threads'] > len(worker['affinity'])):
            raise ValueError('candidate artifact/hardware identity differs')
    endpoints = {role: next(p['endpoint'] for p in lock['candidates'] if p['role'] == role) for role in identities}
    if endpoints['worker'] == endpoints['coordinator']:
        raise ValueError('reference and worker endpoints must be distinct')
    return identities


async def run(output, *, candidate_id, output_format, lock_path, hardware_path, reviewed_lock_sha256,
              reviewed_hardware_sha256, reviewed_design_sha256, execute=False, profile='screen',
              allow_expanded=False, screen_bundle=None, settings=None, transport=None, provenance='measured', progress=None):
    """Run one reviewed cell with no repair or format fallback; timeout stops that cell safely."""
    design = protocol.plan(profile)
    if (execute is not True or provenance not in ('measured', 'synthetic')
            or transport is not None and provenance != 'synthetic'):
        raise ValueError('explicit execution required; injected HTTP must be synthetic')
    if (digest(lock_path) != reviewed_lock_sha256 or digest(hardware_path) != reviewed_hardware_sha256
            or record_digest(design) != reviewed_design_sha256):
        raise ValueError('reviewed lock/hardware/design differs')
    codec.yaml_runtime()
    lock, inventories = read_json(lock_path), read_json(hardware_path)
    identities = check_inputs(lock, inventories, provenance)
    candidate = next((c for c in design['candidates'] if c['id'] == candidate_id), None)
    cell = next((c for c in design['cells'] if c['candidate'] == candidate_id and c['format'] == output_format), None)
    if candidate is None or cell is None:
        raise ValueError('unknown candidate/format cell')
    pin = next(p for p in lock['candidates'] if p['id'] == candidate_id)
    frozen = {name: digest(ROOT / name) for name in CODE_FILES}
    if profile == 'seven':
        if not allow_expanded or screen_bundle is None:
            raise ValueError('expanded execution needs separate approval and an exact screen bundle')
        report = await asyncio.to_thread(analyze, screen_bundle)
        previous = read_json(Path(screen_bundle) / 'manifest.json')
        if (report['status'] != 'COMPLETED' or report['exact_deliveries'] != 3
                or previous['profile'] != 'screen' or previous['candidate'] != candidate_id or previous['format'] != output_format
                or previous['code_sha256'] != frozen or previous['lock_sha256'] != reviewed_lock_sha256
                or previous['hardware_sha256'] != reviewed_hardware_sha256 or previous['source'] != provenance):
            raise ValueError('expanded configuration differs from complete exact screen')
    if settings is None:
        from src.config import get_settings
        settings = get_settings()
    settings = configured(settings, candidate)
    if settings.node_url(candidate['node']) != pin['endpoint']:
        raise ValueError('candidate endpoint differs from reviewed role')
    output = Path(output)
    if output.exists():
        raise ValueError('output must be fresh')
    output.mkdir(parents=True)
    for name in frozen:
        path = output / 'source' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, path)
    for name, path in [('lock.json', lock_path), ('hardware.json', hardware_path)]:
        shutil.copyfile(path, output / name)
    write_json(output / 'design.json', design)
    manifest = dict(protocol=protocol.PROTOCOL, source=provenance, candidate=candidate_id, format=output_format,
        profile=profile, status='RUNNING', code_sha256=frozen, hardware_identity=identities,
        lock_sha256=reviewed_lock_sha256, hardware_sha256=reviewed_hardware_sha256, design_sha256=reviewed_design_sha256,
        started_at=timestamp(), finished_at=None, completed_cases=0, current_case=None, failure=None, artifacts={})
    write_json(output / 'manifest.json', manifest)
    rows = []
    try:
        async with FormatClient(settings, candidate['role'], output_format=output_format,
                audit_path=output / 'native.jsonl', transport=transport) as client:
            try:
                client.pin = {k: v for k, v in pin.items() if k != 'id'}
                if await client.describe() != client.pin:
                    raise ValueError('candidate metadata changed since review')
                await client.load()
                client.phase = 'warmup'
                reply = await client.generate('warmup', '{"message":"Return ready=true."}', 'Return only {"ready":true}.',
                    corpus.CALIBRATION_SCHEMA, 32)
                ready = read_json_value(reply)
                if ready != {'ready': True} or type(ready.get('ready')) is not bool:
                    raise ValueError('candidate warmup failed')
                client.phase = 'cases'
                by_id = {c['id']: c for c in design['cases']}
                with (output / 'outcomes.jsonl').open('x') as stream:
                    for case_id in cell['cases']:
                        case = by_id[case_id]
                        manifest['current_case'] = case_id
                        write_json(output / 'manifest.json', manifest)
                        prompt, system = protocol.request(case), protocol.system(output_format, design['vocabulary'])
                        attempt = dict(prompt=prompt, system=system)
                        started = perf_counter()
                        try:
                            reply = await client.generate('extract', prompt, system,
                                codec.schema(design['vocabulary']) if output_format == 'json_schema' else None, design['output_tokens'])
                        except OllamaError as exc:
                            attempt['error'] = safe_error(exc)
                        else:
                            attempt['result'] = generation_evidence(reply)
                        result = protocol.evaluate(case, attempt, output_format, design['vocabulary'])
                        row = dict(case_id=case_id, attempt=attempt, wall_ms=(perf_counter() - started) * 1000, **result)
                        stream.write(json.dumps(row, allow_nan=False) + '\n'); stream.flush(); rows.append(row)
                        manifest['completed_cases'] = len(rows); write_json(output / 'manifest.json', manifest)
                        if progress:
                            progress(f'CASE {len(rows)}/{len(cell["cases"])} {case_id} {row["status"]} wall_s={row["wall_ms"]/1000:.2f}')
                        if row['status'] == 'operational_failure':
                            raise ValueError('undelivered prediction; stop cell, preserve unknown accuracy and unload')
                if await client.describe() != client.pin:
                    raise ValueError('candidate metadata changed during execution')
            finally:
                await settled(client.unload())
        if (frozen != {name: digest(ROOT / name) for name in CODE_FILES} or design != protocol.plan(profile)
                or digest(lock_path) != reviewed_lock_sha256 or digest(hardware_path) != reviewed_hardware_sha256):
            raise ValueError('frozen source/design/inputs changed')
        write_json(output / 'summary.json', protocol.summarize(rows, design, cell))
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


def read_json_value(reply):
    """Require a normally completed calibration before measuring source extraction."""
    if reply.error is not None or reply.done_reason == 'length' or reply.response is None:
        raise ValueError('warmup aborted/truncated')
    return codec.read_json(reply.response)


def analyze(output):
    """Replay immutable wire parsing, canonical scoring, native controls and cleanup offline."""
    output = Path(output)
    manifest, design = read_json(output / 'manifest.json'), read_json(output / 'design.json')
    if (manifest['protocol'] != protocol.PROTOCOL or manifest['status'] not in ('COMPLETED', 'FAILED', 'CANCELLED')
            or design != protocol.plan(manifest['profile']) or record_digest(design) != manifest['design_sha256']):
        raise ValueError('finalized frozen design required')
    codec.yaml_runtime()
    cell = next(c for c in design['cells'] if c['candidate'] == manifest['candidate'] and c['format'] == manifest['format'])
    candidate = next(c for c in design['candidates'] if c['id'] == manifest['candidate'])
    required = {'design.json', 'lock.json', 'hardware.json', 'native.jsonl'}
    if manifest['status'] == 'COMPLETED': required.update(('outcomes.jsonl', 'summary.json'))
    if not required <= set(manifest['artifacts']) or set(manifest['code_sha256']) != set(CODE_FILES):
        raise ValueError('source/evidence inventory differs')
    for name, sha in manifest['artifacts'].items():
        path = (output / name).resolve()
        if not path.is_relative_to(output.resolve()) or digest(path) != sha:
            raise ValueError('artifact identity differs')
    for name, sha in manifest['code_sha256'].items():
        if digest(ROOT / name) != sha or digest(output / 'source' / name) != sha:
            raise ValueError('replay needs matching source snapshot')
    lock, inventories = read_json(output / 'lock.json'), read_json(output / 'hardware.json')
    if (digest(output / 'lock.json') != manifest['lock_sha256'] or digest(output / 'hardware.json') != manifest['hardware_sha256']
            or check_inputs(lock, inventories, manifest['source']) != manifest['hardware_identity']):
        raise ValueError('reviewed input identity differs')
    pin = next(p for p in lock['candidates'] if p['id'] == manifest['candidate'])
    path = output / 'outcomes.jsonl'
    rows = [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
    if (len(rows) != manifest['completed_cases'] or len(rows) > len(cell['cases'])
            or manifest['status'] == 'COMPLETED' and len(rows) != len(cell['cases'])):
        raise ValueError('case count differs')
    by_id = {c['id']: c for c in design['cases']}
    for row, case_id in zip(rows, cell['cases']):
        case = by_id[case_id]; attempt = row['attempt']
        if (row['case_id'] != case_id or attempt['prompt'] != protocol.request(case)
                or attempt['system'] != protocol.system(manifest['format'], design['vocabulary'])
                or any(row[k] != v for k, v in protocol.evaluate(case, attempt, manifest['format'], design['vocabulary']).items())):
            raise ValueError('replayed request/format/claims/quality differs')
        elapsed = attempt['result']['latency_ms'] if 'result' in attempt else attempt['error']['latency_ms']
        if type(row['wall_ms']) not in (int, float) or not 0 <= row['wall_ms'] < float('inf') or row['wall_ms'] + 1 < elapsed:
            raise ValueError('invalid/excluded measured request time')
    native = [json.loads(line) for line in (output / 'native.jsonl').read_text().splitlines()]
    predictions, allocations = [], []
    loads = unloads = warmups = 0
    for entry in native:
        if entry['role'] != candidate['role'] or entry['node'] != candidate['node']:
            raise ValueError('native role identity differs')
        req, response = entry.get('request'), entry.get('response')
        if entry['endpoint'] == '/api/show' and response and show_identity(response) != pin['show']:
            raise ValueError('native template/defaults differ')
        if entry['endpoint'] == '/api/version' and response and response.get('version') != pin['server_version']:
            raise ValueError('native runtime differs')
        if entry['endpoint'] == '/api/ps' and response and response.get('models'):
            models = response['models']; model = models[0]
            if (len(models) != 1 or model.get('name') != pin['model'] or model.get('digest') != pin['installed']['digest']
                    or model.get('context_length') != 8192 or model.get('size_vram') != 0
                    or type(model.get('size')) is not int or not 0 < model['size'] <= LIMIT):
                raise ValueError('native allocation differs')
            allocations.append(model['size'])
        if entry['endpoint'] != '/api/generate' or not req: continue
        if not req.get('prompt'):
            loads += entry['phase'] == 'load'; unloads += entry['phase'] == 'unload'; continue
        expected = dict(design['sampler'], seed=11, num_gpu=0, num_thread=pin['threads'], num_ctx=8192,
            num_predict=32 if entry['phase'] == 'warmup' else design['output_tokens'])
        if (req.get('model') != pin['model'] or req.get('stream') is not False or req.get('options') != expected
                or req.get('think') != (False if 'thinking' in pin['show']['capabilities'] else None)):
            raise ValueError('native generation controls differ')
        if response and (response.get('model') != pin['model'] or response.get('done') is not True or response.get('thinking')):
            raise ValueError('native reply identity differs')
        if entry['phase'] == 'warmup':
            warmups += 1
            if (req.get('format') != corpus.CALIBRATION_SCHEMA or req['prompt'] != '{"message":"Return ready=true."}'
                    or req['system'] != 'Return only {"ready":true}.'):
                raise ValueError('native warmup differs')
            if response:
                ready = codec.read_json(response['response'])
                if ready != {'ready': True} or type(ready.get('ready')) is not bool or response.get('done_reason') == 'length':
                    raise ValueError('native warmup result differs')
        elif entry['phase'] == 'cases':
            if manifest['format'] == 'json_schema':
                if req.get('format') != codec.schema(design['vocabulary']): raise ValueError('native schema differs')
            elif 'format' in req:
                raise ValueError('unconstrained arm must omit native format')
            predictions.append(entry)
        else: raise ValueError('prediction outside declared phases')
    if len(predictions) < len(rows): raise ValueError('missing native case requests')
    for entry, row in zip(predictions, rows):
        attempt = row['attempt']; response = entry.get('response')
        if entry['request']['prompt'] != attempt['prompt'] or entry['request']['system'] != attempt['system']:
            raise ValueError('native request differs')
        if 'result' in attempt:
            result = attempt['result']
            if response is None:
                if (entry.get('error', {}).get('server_error') != 'prediction aborted, token repeat limit reached'
                        or result['error'] != 'token_repeat_limit' or result['response'] is not None):
                    raise ValueError('unaccounted native abort')
            elif (response['response'] != result['response'] or response.get('done_reason') != result['done_reason']
                    or response.get('eval_count') != result['generated_tokens'] or response.get('prompt_eval_count') != result['prompt_tokens']
                    or result['node'] != candidate['node'] or result['model'] != candidate['model'] or result['error'] is not None):
                raise ValueError('native delivered output differs')
        elif entry.get('error', {}).get('kind') != attempt['error']['kind']:
            raise ValueError('native operational failure differs')
    if manifest['status'] == 'COMPLETED' and (len(predictions) != len(rows) or loads != 1 or unloads != 1 or warmups != 1 or not allocations
            or native[-1]['endpoint'] != '/api/ps' or native[-1].get('response') != {'models': []}):
        raise ValueError('missing completion/cleanup evidence')
    report = protocol.summarize(rows, design, cell)
    if (output / 'summary.json').exists() and report != read_json(output / 'summary.json'):
        raise ValueError('summary differs')
    return dict(status=manifest['status'], source=manifest['source'], **report,
        native_metrics=[protocol.baseline.cache_metrics(e['response']) for e in predictions if e.get('response')],
        sampled_reported_allocation_max_bytes=max(allocations) if allocations else None,
        os_peak_rss_bytes=None, unscored_native_attempts=len(predictions) - len(rows))


def compare(bundles):
    """Compare completed arms within one model/hardware profile; never pool different nodes."""
    paths = [Path(p) for p in bundles]
    if len(paths) < 2: raise ValueError('comparison needs at least two cells')
    reports = [analyze(p) for p in paths]
    manifests = [read_json(p / 'manifest.json') for p in paths]
    first = manifests[0]
    if (any(m['status'] != 'COMPLETED' or any(m[k] != first[k] for k in
            ('candidate', 'profile', 'source', 'code_sha256', 'lock_sha256', 'hardware_sha256', 'design_sha256')) for m in manifests)
            or len({m['format'] for m in manifests}) != len(manifests)):
        raise ValueError('comparison needs complete distinct arms of one matching model/hardware profile')
    paired = {}
    for path, manifest in zip(paths, manifests):
        for row in map(json.loads, (path / 'outcomes.jsonl').read_text().splitlines()):
            reply = row['attempt'].get('result', {})
            paired.setdefault(row['case_id'], {})[manifest['format']] = dict(status=row['status'], quality=row['quality'],
                seconds=row['wall_ms'] / 1000, generated_tokens=reply.get('generated_tokens'),
                response_characters=len(reply['response']) if reply.get('response') is not None else None)
    return dict(protocol=protocol.PROTOCOL, candidate=first['candidate'], selected_format=None, reports=reports, paired_cases=paired,
        note='Same logical records and source cases; request text fixed. json_schema adds native constraints. '
             'Source order is rotated; compare per-case data before interpreting timing. No cross-hardware model ranking.')


def main(argv=None):
    """Default matrix plans are offline; metadata and one-cell execution are explicit."""
    p = argparse.ArgumentParser(description=__doc__)
    modes = p.add_mutually_exclusive_group()
    modes.add_argument('--execute', action='store_true'); modes.add_argument('--inspect', action='store_true')
    modes.add_argument('--analyze', type=Path); modes.add_argument('--compare', type=Path, nargs='+')
    p.add_argument('--profile', choices=['screen', 'seven'], default='screen')
    p.add_argument('--candidate', choices=[c['id'] for c in protocol.candidates()])
    p.add_argument('--format', choices=codec.FORMATS, default='json')
    for name in ('output', 'lock', 'hardware', 'screen-bundle'): p.add_argument('--' + name, type=Path)
    for name in ('lock', 'hardware', 'design'): p.add_argument('--reviewed-' + name + '-sha256')
    p.add_argument('--allow-expanded', action='store_true')
    args = p.parse_args(argv)
    if args.analyze: print('FORMAT ANALYSIS OK:', json.dumps(analyze(args.analyze), indent=2))
    elif args.compare: print('FORMAT COMPARISON OK:', json.dumps(compare(args.compare), indent=2))
    elif args.inspect:
        if args.output is None or args.output.exists(): p.error('inspection needs fresh private output')
        lock = asyncio.run(inspect())
        with args.output.open('x') as stream: stream.write(json.dumps(lock, indent=2) + '\n')
        print('FORMAT PREFLIGHT: draft, not approved; 5 artifacts inspected; no models loaded')
    elif args.execute:
        if not all((args.output, args.lock, args.hardware, args.candidate)): p.error('execution needs candidate, fresh output, lock and hardware')
        result = asyncio.run(run(args.output, candidate_id=args.candidate, output_format=args.format,
            profile=args.profile, allow_expanded=args.allow_expanded, screen_bundle=args.screen_bundle,
            lock_path=args.lock, hardware_path=args.hardware, reviewed_lock_sha256=args.reviewed_lock_sha256,
            reviewed_hardware_sha256=args.reviewed_hardware_sha256, reviewed_design_sha256=args.reviewed_design_sha256,
            execute=True, progress=lambda message: print(timestamp(), message, flush=True)))
        print('FORMAT FINISHED:', result['status'], result['completed_cases'])
    else:
        design = protocol.plan(args.profile)
        print(f'PLAN ONLY: {args.profile}; 5 candidates; 4 response arms; 20 cells; {design["total_measured_predictions"]} first-pass cases; no requests or files')
        print('DESIGN SHA256:', record_digest(design))
        print('CASE LIMITS:', design['output_tokens'], 'output tokens;', design['timeout_seconds'], 'seconds; no repairs')
        for cell in design['cells']: print(cell['candidate'], cell['format'], ','.join(cell['cases']))


if __name__ == '__main__': main()
