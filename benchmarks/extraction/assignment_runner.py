"""Plan-first, one-arm worker assignment comparison with deterministic offline replay."""
import argparse
import asyncio
from contextlib import AsyncExitStack
import json
from pathlib import Path
import shutil
from time import perf_counter, process_time
from types import SimpleNamespace

from benchmarks.extraction import assignment_protocol as protocol
from benchmarks.extraction import baseline_protocol as extraction
from benchmarks.extraction import baseline_runner as baseline
from benchmarks.extraction import capability_corpus as corpus
from benchmarks.extraction import capability_hardware as hardware
from benchmarks.extraction import qualified_runner as scorer
from benchmarks.extraction.model_comparison import ROOT
from benchmarks.extraction.assignment_client import RoleClient, ROLE_NODES, LIMIT
from benchmarks.extraction.comparison_client import show_identity
from benchmarks.extraction.corpus import digest, read_json
from benchmarks.extraction.runner import safe_error, timestamp, write_json
from src.extraction.claim_ingestion import settled
from src.network.ollama_client import OllamaError
from src.storage.claim_store import digest as record_digest

CODE_FILES = tuple(dict.fromkeys((*baseline.CODE_FILES, 'src/config.py',
    'benchmarks/extraction/assignment_protocol.py', 'benchmarks/extraction/assignment_client.py',
    'benchmarks/extraction/assignment_runner.py')))


def plan(arm='coordinator'):
    """Freeze the same seven development passages; no hardware/settings/model access."""
    base = baseline.plan()
    roles = protocol.roles(arm)
    tasks = 2 if arm in ('evidence', 'fields', 'check') else 1
    return dict(protocol=protocol.PROTOCOL, arm=arm, split='development', cases=base['cases'],
        corpus_sha256=base['corpus_sha256'], vocabulary=corpus.VOCABULARY, roles=list(roles),
        context_tokens=8192, extract_tokens=2048, intermediate_tokens=1024, seed=11,
        sampler=extraction.SAMPLER, allocation_limit_bytes=LIMIT, timeout_seconds=1200,
        deadline_seconds=base['specification']['latency_targets_seconds'], planned_cases=7,
        maximum_prediction_requests=0 if not roles else 7 * tasks * 2 + len(roles),
        queue_policy='seven-job burst, serial service, FIFO' if arm == 'background' else 'serial request/response',
        selected_assignment=None, review_status=base['review_status'])


async def inspect(*, settings=None, transport=None, provenance='measured'):
    """Read metadata on configured local roles; do not load models or collect hardware."""
    if provenance not in ('measured', 'synthetic') or (transport is not None and provenance != 'synthetic'):
        raise ValueError('injected transport must be synthetic')
    if settings is None:
        from src.config import get_settings
        settings = get_settings()
    pins = {}
    for role in ROLE_NODES:
        async with RoleClient(settings, role, transport=transport) as client:
            pins[role] = await client.describe()
    return dict(protocol=protocol.PROTOCOL, source=provenance, reviewed=False,
        exclusive_roles=False, tokenizer_and_framing_reviewed=False, roles=pins)


def check_inputs(lock, inventories, design, provenance):
    """Require role identities and hardware budgets without platform-specific discovery."""
    if (lock.get('protocol') != protocol.PROTOCOL or lock.get('source') != provenance
            or any(lock.get(key) is not True for key in ('reviewed', 'exclusive_roles', 'tokenizer_and_framing_reviewed'))
            or set(lock.get('roles', {})) != set(ROLE_NODES) or set(inventories.get('roles', {})) != set(ROLE_NODES)):
        raise ValueError('reviewed role lock/hardware inventory required')
    identities = {}
    for role, node in ROLE_NODES.items():
        pin, hw = lock['roles'][role], inventories['roles'][role]
        identities[role] = hardware.fingerprint(hw['worker'], hw.get('host'), hw.get('vm_configuration'))
        worker = hw['worker']['identity']
        if (pin['role'] != role or pin['node'] != node or pin['show_sha256'] != record_digest(pin['show'])
                or pin['allocation_limit_bytes'] != LIMIT or not pin['server_version']
                or type(pin['threads']) is not int or not 1 <= pin['threads'] <= len(worker['affinity'])
                or worker['total_ram_bytes'] < LIMIT + 1024**3):
            raise ValueError('role identity/RAM/affinity budget differs')
        sha = pin['installed'].get('digest', '')
        if (len(sha) != 64 or any(c not in '0123456789abcdef' for c in sha)
                or pin['installed'].get('name') != pin['model'] or not pin['installed'].get('quantization_level')):
            raise ValueError('installed role artifact identity is incomplete')
    if lock['roles']['coordinator']['endpoint'] == lock['roles']['worker']['endpoint']:
        raise ValueError('first comparison requires distinct role endpoints')
    if len(set(identities.values())) != len(identities):
        raise ValueError('role hardware inventories must identify distinct inference machines')
    return identities


def outcome(result, case):
    """Keep rejected work and exact fidelity; operational accuracy is unknown."""
    return dict(status=result.status, route=result.route, error=result.error, trace=result.trace,
        rejected=result.rejected, candidates=None if result.validation is None else result.validation.candidates.model_dump(mode='json'),
        score=None if result.status == 'operational_failure' else scorer.score(case['expected'], result, case['source']))


def summary(rows, design):
    """Report whole-workflow usefulness and coordinator cost, never rank partial runs."""
    scored = [r['score'] for r in rows if r['score'] is not None]
    tp, fp, fn = (sum(q[k] for q in scored) for k in ('tp', 'fp', 'fn'))
    role_metrics = {}
    for role in ROLE_NODES:
        calls = [e for row in rows for e in row['trace'] if e['role'] == role]
        role_metrics[role] = dict(requests=len(calls), corrections=sum(e['attempt'] > 1 for e in calls),
            request_seconds=sum(e['wall_ms'] for e in calls) / 1000,
            prompt_tokens=scorer.complete_sum([e.get('result', {}).get('prompt_tokens') for e in calls]) if calls else 0,
            generated_tokens=scorer.complete_sum([e.get('result', {}).get('generated_tokens') for e in calls]) if calls else 0)
    return dict(protocol=protocol.PROTOCOL, arm=design['arm'], completed_cases=len(rows), planned_cases=7,
        selected_assignment=None, tp=tp, fp=fp, fn=fn, precision=scorer.ratio(tp, tp + fp), recall=scorer.ratio(tp, tp + fn),
        scored=len(scored), unknown_accuracy=len(rows) - len(scored), exact_cases=sum(q['exact'] for q in scored),
        abstentions=sum(r['status'] == 'abstained' for r in rows), roles=role_metrics,
        mean_service_seconds=sum(r['wall_ms'] for r in rows) / len(rows) / 1000 if rows else None,
        mean_ready_seconds=sum(r['ready_ms'] for r in rows) / len(rows) / 1000 if rows else None,
        controller_process_cpu_seconds=sum(r['controller_process_cpu_seconds'] for r in rows),
        model_response_validation_seconds=sum(e.get('validation_ms', 0) for r in rows for e in r['trace']) / 1000,
        context_bytes_sent=sum(len(json.dumps(json.loads(e['prompt']).get('context'), ensure_ascii=False).encode())
            for r in rows for e in r['trace'] if 'context' in json.loads(e['prompt'])),
        deadline_success={str(t): dict(successes=sum(bool(r['score'] and r['score']['exact']) and r['ready_ms'] <= t * 1000 for r in rows),
            attempted=len(rows), planned=7) for t in design['deadline_seconds']},
        note='Seven correlated development passages; no assignment selection or general frontier. '
             'Context bytes exclude HTTP framing/schema/source duplication. Request seconds include client checks, not CPU utilization. '
             'Controller CPU excludes separate model processes. Background readiness includes FIFO queue age; enqueue is not delivery. '
             'No graph writes, foreground interference, throughput under concurrency or downstream retrieval is measured.')


async def run(output, *, arm, lock_path, hardware_path, reviewed_lock_sha256, reviewed_hardware_sha256,
              reviewed_design_sha256, execute=False, settings=None, transport=None, provenance='measured', progress=None):
    """Run one fresh arm, serially; no new models, automatic arm progression or shared databases."""
    design = plan(arm)
    if (execute is not True or provenance not in ('measured', 'synthetic')
            or (transport is not None and provenance != 'synthetic')):
        raise ValueError('explicit execution required; injected HTTP must be synthetic')
    if (digest(lock_path) != reviewed_lock_sha256 or digest(hardware_path) != reviewed_hardware_sha256
            or record_digest(design) != reviewed_design_sha256):
        raise ValueError('reviewed lock/hardware/design differs')
    lock, inventories = read_json(lock_path), read_json(hardware_path)
    identities = check_inputs(lock, inventories, design, provenance)
    if settings is None:
        from src.config import get_settings
        settings = get_settings()
    for role, node in ROLE_NODES.items():
        pin = lock['roles'][role]
        if (settings.node_url(node) != pin['endpoint'] or settings.node_model(node) != pin['model']
                or settings.node_threads(node) != pin['threads']):
            raise ValueError('configured role endpoint/model/threads differ')
    settings = settings.model_copy(update={'ollama_inference_timeout_seconds': float(design['timeout_seconds'])})
    output = Path(output)
    if output.exists():
        raise ValueError('output must be fresh')
    frozen = {name: digest(ROOT / name) for name in CODE_FILES}
    output.mkdir(parents=True)
    for name in frozen:
        target = output / 'source' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    for name, path in [('lock.json', lock_path), ('hardware.json', hardware_path)]:
        shutil.copyfile(path, output / name)
    write_json(output / 'design.json', design)
    manifest = dict(protocol=protocol.PROTOCOL, source=provenance, arm=arm, status='RUNNING',
        design_sha256=reviewed_design_sha256, lock_sha256=reviewed_lock_sha256,
        hardware_sha256=reviewed_hardware_sha256, hardware_identity=identities, code_sha256=frozen,
        completed_cases=0, current_case=None, started_at=timestamp(), finished_at=None, failure=None, artifacts={})
    write_json(output / 'manifest.json', manifest)
    rows = []
    try:
        async with AsyncExitStack() as stack:
            clients = {}
            for role in design['roles']:
                client = await stack.enter_async_context(RoleClient(settings, role, audit_path=output / f'{role}.jsonl', transport=transport))
                clients[role] = client
                # Register cleanup immediately; partial startup must release earlier roles too.
                stack.push_async_callback(settled_cleanup, client)
                client.pin = lock['roles'][role]
                if await client.describe() != client.pin:
                    raise ValueError('role metadata changed since review')
                await client.load()
                client.phase = 'warmup'
                reply = await client.generate('warmup', '{"message":"Return ready=true."}', 'Return only {"ready":true}.',
                    corpus.CALIBRATION_SCHEMA, 32)
                ready = protocol.read_json(reply.response) if reply.response is not None else {}
                if reply.error is not None or reply.done_reason == 'length' or ready != {'ready': True} or type(ready.get('ready')) is not bool:
                    raise ValueError('role warmup failed')
                client.phase = 'cases'

            async def generate(role, task, prompt, system, schema, budget):
                return await clients[role].generate(task, prompt, system, schema, budget)

            engine = protocol.AssignmentEngine(generate, design['vocabulary'])
            # A finite burst gives every background job a real common submission time.
            # Service remains serial; this is a queue experiment, not a concurrency claim.
            submitted = perf_counter()
            with (output / 'outcomes.jsonl').open('x') as stream:
                for case in design['cases']:
                    manifest['current_case'] = case['id']
                    write_json(output / 'manifest.json', manifest)
                    started, cpu_started = perf_counter(), process_time()
                    result = await engine.execute(case['source'], arm, focus=case['focus'])
                    finished = perf_counter()
                    row = dict(case_id=case['id'], wall_ms=(finished - started) * 1000,
                        ready_ms=(finished - (submitted if arm == 'background' else started)) * 1000,
                        controller_process_cpu_seconds=process_time() - cpu_started, **outcome(result, case))
                    stream.write(json.dumps(row, allow_nan=False) + '\n')
                    stream.flush()
                    rows.append(row)
                    manifest['completed_cases'] = len(rows)
                    write_json(output / 'manifest.json', manifest)
                    if progress:
                        progress(f'CASE {len(rows)}/7 {case["id"]} {result.status} ready_s={row["ready_ms"]/1000:.2f}')
                    if result.status == 'operational_failure':
                        raise ValueError('operational failure; preserved prefix, no automatic recovery/fallback')
            for role, client in clients.items():
                if await client.describe() != lock['roles'][role]:
                    raise ValueError('role metadata changed during execution')
        if (frozen != {name: digest(ROOT / name) for name in CODE_FILES} or design != plan(arm)
                or digest(lock_path) != reviewed_lock_sha256 or digest(hardware_path) != reviewed_hardware_sha256):
            raise ValueError('frozen source/design/inputs changed')
        write_json(output / 'summary.json', summary(rows, design))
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


async def settled_cleanup(client):
    """Shield owned cleanup from cancellation before closing the role HTTP pool."""
    await settled(client.unload())


def analyze(output):
    """Re-execute assignment decisions from raw attempts, without inference or settings."""
    output = Path(output)
    manifest, design = read_json(output / 'manifest.json'), read_json(output / 'design.json')
    if (manifest['protocol'] != protocol.PROTOCOL or manifest['status'] not in ('COMPLETED', 'FAILED', 'CANCELLED')
            or design != plan(manifest['arm']) or record_digest(design) != manifest['design_sha256']):
        raise ValueError('finalized frozen design required')
    required = {'design.json', 'lock.json', 'hardware.json'}
    if manifest['status'] == 'COMPLETED':
        required.update(('outcomes.jsonl', 'summary.json', *(f'{role}.jsonl' for role in design['roles'])))
    if not required <= set(manifest['artifacts']) or set(manifest['code_sha256']) != set(CODE_FILES):
        raise ValueError('missing source/evidence inventory')
    for name, sha in manifest['artifacts'].items():
        path = (output / name).resolve()
        if not path.is_relative_to(output.resolve()) or digest(path) != sha:
            raise ValueError('artifact identity differs')
    for name, sha in manifest['code_sha256'].items():
        if digest(ROOT / name) != sha or digest(output / 'source' / name) != sha:
            raise ValueError('replay requires matching source snapshot')
    lock, inventories = read_json(output / 'lock.json'), read_json(output / 'hardware.json')
    if (digest(output / 'lock.json') != manifest['lock_sha256'] or digest(output / 'hardware.json') != manifest['hardware_sha256']
            or check_inputs(lock, inventories, design, manifest['source']) != manifest['hardware_identity']):
        raise ValueError('reviewed role/hardware identity differs')
    path = output / 'outcomes.jsonl'
    rows = [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
    if len(rows) != manifest['completed_cases'] or len(rows) > 7 or (manifest['status'] == 'COMPLETED' and len(rows) != 7):
        raise ValueError('case count differs')
    for row, case in zip(rows, design['cases']):
        async def replay():
            attempts = iter(row['trace'])
            async def generate(role, task, prompt, system, schema, budget):
                entry = next(attempts)
                if (role, task, prompt, system, schema, budget) != tuple(entry[k] for k in ('role', 'task', 'prompt', 'system', 'schema', 'max_tokens')):
                    raise ValueError('replayed assignment request differs')
                if 'error' in entry:
                    error = entry['error']
                    raise OllamaError(ROLE_NODES[role], '<role>', error['kind'], 'replayed error',
                        error['latency_ms'], status_code=error['status_code'])
                return SimpleNamespace(**entry['result'])
            result = await protocol.AssignmentEngine(generate, design['vocabulary']).execute(case['source'], design['arm'], focus=case['focus'])
            if next(attempts, None) is not None:
                raise ValueError('extra assignment attempts')
            return outcome(result, case)
        measured = asyncio.run(replay())
        def untimed(trace):
            return [{k: v for k, v in entry.items() if k not in ('wall_ms', 'validation_ms')} for entry in trace]
        if (row['case_id'] != case['id'] or untimed(row['trace']) != untimed(measured['trace'])
                or any(row[k] != v for k, v in measured.items() if k != 'trace')):
            raise ValueError('replayed route/ownership/delivery/score differs')
        for key in ('wall_ms', 'ready_ms', 'controller_process_cpu_seconds'):
            if type(row[key]) not in (int, float) or not 0 <= row[key] < float('inf'):
                raise ValueError('invalid measured time')
        for entry in row['trace']:
            for key in ('wall_ms', 'validation_ms'):
                value = entry.get(key, 0)
                if type(value) not in (int, float) or not 0 <= value < float('inf'):
                    raise ValueError('invalid subtask elapsed time')
            native_latency = entry['result']['latency_ms'] if 'result' in entry else entry['error']['latency_ms']
            if entry['wall_ms'] + 1 < native_latency:
                raise ValueError('subtask excludes native generation time')
        if row['ready_ms'] < row['wall_ms'] or row['wall_ms'] + 1 < sum(e['wall_ms'] + e.get('validation_ms', 0) for e in row['trace']):
            raise ValueError('delivery excludes pipeline work')
        if design['arm'] != 'background' and row['ready_ms'] != row['wall_ms']:
            raise ValueError('foreground readiness differs from service')
    if design['arm'] == 'background':
        for prior, row in zip(rows, rows[1:]):
            if row['ready_ms'] + 1 < prior['ready_ms'] + row['wall_ms']:
                raise ValueError('background readiness excludes FIFO waiting')
    audit_report = audit_native(output, manifest, design, lock, rows)
    report = summary(rows, design)
    if (output / 'summary.json').exists() and read_json(output / 'summary.json') != report:
        raise ValueError('summary differs')
    return dict(status=manifest['status'], source=manifest['source'], **report, **audit_report)


def audit_native(output, manifest, design, lock, rows):
    """Bind scored attempts to native role requests and enforce cleanup and budgets."""
    metrics, unscored = {}, 0
    for role in design['roles']:
        path = output / f'{role}.jsonl'
        if not path.exists():
            continue
        entries = [json.loads(line) for line in path.read_text().splitlines()]
        pin, native, allocations = lock['roles'][role], [], []
        loads = unloads = warmups = 0
        for entry in entries:
            if entry['role'] != role or entry['node'] != pin['node']:
                raise ValueError('native role identity differs')
            request, response = entry.get('request'), entry.get('response')
            if entry['endpoint'] == '/api/show' and response and show_identity(response) != pin['show']:
                raise ValueError('native template/defaults differ')
            if entry['endpoint'] == '/api/version' and response and response.get('version') != pin['server_version']:
                raise ValueError('native runtime differs')
            if entry['endpoint'] == '/api/ps' and response and response.get('models'):
                models = response['models']
                m = models[0]
                if (len(models) != 1 or m.get('name') != pin['model'] or m.get('digest') != pin['installed']['digest']
                        or m.get('context_length') != 8192 or m.get('size_vram') != 0
                        or type(m.get('size')) is not int or not 0 < m['size'] <= LIMIT):
                    raise ValueError('native allocation identity differs')
                allocations.append(m['size'])
            if entry['endpoint'] != '/api/generate' or not request:
                continue
            if not request.get('prompt'):
                loads += entry['phase'] == 'load'
                unloads += entry['phase'] == 'unload'
                continue
            expected = dict(design['sampler'], seed=11, num_gpu=0, num_thread=pin['threads'], num_ctx=8192,
                num_predict=32 if entry['phase'] == 'warmup' else 2048 if entry['task'] == 'extract' else 1024)
            if (request.get('model') != pin['model'] or request.get('stream') is not False
                    or request.get('options') != expected
                    or request.get('think') != (False if 'thinking' in pin['show']['capabilities'] else None)):
                raise ValueError('native generation controls differ')
            if response and (response.get('done') is not True or response.get('model') != pin['model'] or response.get('thinking')):
                raise ValueError('native response identity differs')
            if entry['phase'] == 'cases':
                native.append(entry)
            elif entry['phase'] == 'warmup':
                if request['format'] != corpus.CALIBRATION_SCHEMA or request['prompt'] != '{"message":"Return ready=true."}' or request['system'] != 'Return only {"ready":true}.':
                    raise ValueError('native warmup differs')
                if response:
                    ready = protocol.read_json(response['response'])
                    if ready != {'ready': True} or type(ready.get('ready')) is not bool or response.get('done_reason') == 'length':
                        raise ValueError('native warmup result differs')
                warmups += 1
            else:
                raise ValueError('prediction outside declared phases')
        expected_entries = [e for row in rows for e in row['trace'] if e['role'] == role]
        if len(native) < len(expected_entries):
            raise ValueError('missing native assignment attempts')
        for actual, expected in zip(native, expected_entries):
            req, resp = actual['request'], actual.get('response')
            if (actual['task'] != expected['task'] or req['prompt'] != expected['prompt']
                    or req['system'] != expected['system'] or req['format'] != expected['schema']):
                raise ValueError('native task/source/schema differs')
            if 'result' in expected:
                result = expected['result']
                if resp is None:
                    if actual.get('error', {}).get('server_error') != 'prediction aborted, token repeat limit reached' or result['error'] != 'token_repeat_limit' or result['response'] is not None:
                        raise ValueError('unaccounted native prediction failure')
                elif (resp['response'] != result['response'] or resp.get('eval_count') != result['generated_tokens']
                        or resp.get('prompt_eval_count') != result['prompt_tokens'] or resp.get('done_reason') != result['done_reason']
                        or result['node'] != pin['node'] or result['model'] != pin['model'] or result['error'] is not None):
                    raise ValueError('native reply differs from delivered attempt')
            elif actual.get('error', {}).get('kind') != expected['error']['kind']:
                raise ValueError('native operational failure differs')
        if manifest['status'] == 'COMPLETED' and (len(native) != len(expected_entries) or loads != 1 or unloads != 1 or warmups != 1 or not allocations
                or entries[-1]['endpoint'] != '/api/ps' or entries[-1].get('response') != {'models': []}):
            raise ValueError('missing native completion/cleanup evidence')
        unscored += len(native) - len(expected_entries)
        metrics[role] = dict(sampled_reported_allocation_max_bytes=max(allocations) if allocations else None,
            worker_peak_rss_bytes=None, native_prediction_metrics=[dict(task=e['task'], **extraction.cache_metrics(e['response']))
                for e in native if e.get('response')])
    return dict(native_roles=metrics, unscored_native_attempts=unscored)


def compare(coordinator_bundle, assignment_bundle):
    """Describe matched differences; require complete, identically pinned configurations."""
    base, candidate = Path(coordinator_bundle), Path(assignment_bundle)
    base_report, candidate_report = analyze(base), analyze(candidate)
    a, b = read_json(base / 'manifest.json'), read_json(candidate / 'manifest.json')
    if (base_report['arm'] != 'coordinator' or any(m['status'] != 'COMPLETED' for m in (a, b))
            or any(a[k] != b[k] for k in ('source', 'lock_sha256', 'hardware_sha256', 'hardware_identity', 'code_sha256'))):
        raise ValueError('comparison requires a complete matched coordinator baseline and assignment')
    base_rows, candidate_rows = ([json.loads(line) for line in (path / 'outcomes.jsonl').read_text().splitlines()] for path in (base, candidate))
    paired = []
    for left, right in zip(base_rows, candidate_rows):
        if left['case_id'] != right['case_id']:
            raise ValueError('comparison source schedule differs')
        paired.append(dict(case_id=left['case_id'], coordinator_score=left['score'], assignment_score=right['score'],
            coordinator_ready_seconds=left['ready_ms'] / 1000, assignment_ready_seconds=right['ready_ms'] / 1000,
            readiness_change_seconds=(right['ready_ms'] - left['ready_ms']) / 1000))
    def difference(metric):
        x, y = base_report['roles']['coordinator'][metric], candidate_report['roles']['coordinator'][metric]
        return y - x if x is not None and y is not None else None
    return dict(protocol=protocol.PROTOCOL, baseline_arm='coordinator', assignment_arm=candidate_report['arm'],
        selected_assignment=None, paired_cases=paired,
        exact_case_change=candidate_report['exact_cases'] - base_report['exact_cases'],
        coordinator_request_seconds_change=difference('request_seconds'),
        coordinator_prompt_tokens_change=difference('prompt_tokens'),
        coordinator_generated_tokens_change=difference('generated_tokens'),
        mean_ready_seconds_change=candidate_report['mean_ready_seconds'] - base_report['mean_ready_seconds'],
        baseline=base_report, assignment=candidate_report,
        note='Changes are assignment minus baseline. Descriptive matched development cases, '
             'not a randomized/repeated causal comparison, statistical significance or production selection. '
             'Lower latency with fewer exact deliveries is not automatically an improvement.')


def main(argv=None):
    """Default plans are offline; metadata preflight and execution are explicit modes."""
    p = argparse.ArgumentParser(description=__doc__)
    modes = p.add_mutually_exclusive_group()
    modes.add_argument('--execute', action='store_true')
    modes.add_argument('--inspect', action='store_true')
    modes.add_argument('--analyze', type=Path)
    modes.add_argument('--compare', type=Path, nargs=2, metavar=('COORDINATOR', 'ASSIGNMENT'))
    p.add_argument('--arm', choices=protocol.ARMS, default='coordinator')
    for name in ('output', 'lock', 'hardware'):
        p.add_argument('--' + name, type=Path)
    for name in ('lock', 'hardware', 'design'):
        p.add_argument('--reviewed-' + name + '-sha256')
    args = p.parse_args(argv)
    if args.compare:
        print('ASSIGNMENT COMPARISON OK:', json.dumps(compare(*args.compare), indent=2))
    elif args.analyze:
        print('ASSIGNMENT ANALYSIS OK:', json.dumps(analyze(args.analyze), indent=2))
    elif args.inspect:
        if args.output is None or args.output.exists():
            p.error('inspection needs a fresh private --output file')
        result = asyncio.run(inspect())
        with args.output.open('x') as stream:
            stream.write(json.dumps(result, indent=2) + '\n')
        print('ASSIGNMENT PREFLIGHT: draft, not approved; no models loaded')
    elif args.execute:
        if not all((args.output, args.lock, args.hardware)):
            p.error('execution needs fresh output, reviewed lock and hardware')
        result = asyncio.run(run(args.output, arm=args.arm, lock_path=args.lock, hardware_path=args.hardware,
            reviewed_lock_sha256=args.reviewed_lock_sha256, reviewed_hardware_sha256=args.reviewed_hardware_sha256,
            reviewed_design_sha256=args.reviewed_design_sha256, execute=True,
            progress=lambda message: print(timestamp(), message, flush=True)))
        print('ASSIGNMENT FINISHED:', result['status'], result['completed_cases'])
    else:
        design = plan(args.arm)
        print(f'PLAN ONLY: {args.arm}; 7 development passages; at most {design["maximum_prediction_requests"]} predictions; no requests or files')
        print('DESIGN SHA256:', record_digest(design))


if __name__ == '__main__':
    main()
