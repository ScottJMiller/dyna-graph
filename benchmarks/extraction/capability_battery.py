"""Extraction and Validation Capability Battery; default is an offline screening plan."""
import argparse
import asyncio
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import shutil
import statistics
from time import perf_counter
from types import SimpleNamespace

from benchmarks.extraction import capability_corpus as corpus
from benchmarks.extraction import capability_hardware as hardware
from benchmarks.extraction import guided_extraction as guided
from benchmarks.extraction import model_comparison as comparison
from benchmarks.extraction import qualified_runner as baseline
from benchmarks.extraction.corpus import digest, read_json
from benchmarks.extraction.guided_smoke import GuidedClient
from benchmarks.extraction.runner import safe_error, timestamp, write_json
from src.extraction.claim_ingestion import settled
from src.network.ollama_client import OllamaError, generation_evidence

ROOT = comparison.ROOT
CONFIG = corpus.DIRECTORY / 'profile.json'
PROTOCOL = 'capability-battery-v1'
CODE_FILES = (*comparison.CODE_FILES, 'benchmarks/extraction/guided_extraction.py',
    'benchmarks/extraction/guided_smoke.py', 'benchmarks/extraction/capability_corpus.py',
    'benchmarks/extraction/capability_hardware.py', 'benchmarks/extraction/capability_battery.py',
    'benchmarks/extraction/model_comparison.json')


def specification():
    """Reject changed measurement semantics rather than silently accepting unknown settings."""
    spec = read_json(CONFIG)
    if (set(spec) != {'protocol', 'seeds', 'threads', 'context_tokens', 'max_output_tokens',
            'request_timeout_seconds', 'latency_targets_seconds', 'quality_gates'}
            or spec['protocol'] != PROTOCOL or spec['context_tokens'] != 8192 or spec['max_output_tokens'] != 2048
            or type(spec['threads']) is not int or not 1 <= spec['threads'] <= 64
            or type(spec['request_timeout_seconds']) is not int or not 300 <= spec['request_timeout_seconds'] <= 1800
            or not 1 <= len(spec['seeds']) <= 8 or len(spec['seeds']) != len(set(spec['seeds']))
            or any(type(s) is not int or not 0 <= s <= 2**31 - 1 for s in spec['seeds'])
            or not spec['latency_targets_seconds'] or len(set(spec['latency_targets_seconds']))!=len(spec['latency_targets_seconds'])
            or any(type(v) not in (int, float) or not 0 < v <= 3600 for v in spec['latency_targets_seconds'])):
        raise ValueError('invalid capability profile specification')
    comparison.Gates.model_validate(spec['quality_gates'])
    return spec


def plan(profile='screen', split='development'):
    """Plan controlled cells without settings, model requests, hardware reads or writes."""
    if profile not in ('screen', 'full') or split not in ('development', 'confirmation'):
        raise ValueError('unknown profile or split')
    if split == 'confirmation' and profile != 'full':
        raise ValueError('confirmation requires the full profile')
    cases, manifest = corpus.load()
    selected = [c for c in cases if c['split'] == split]
    if profile == 'screen':
        # One example at each pedagogical level is a wire smoke, not a frontier measurement.
        family = selected[0]['family']
        selected = [next(c for c in selected if c['level'] == level and c['family'] == family) for level in range(8)]
    spec = specification()
    seeds = spec['seeds'][:1] if profile == 'screen' else spec['seeds']
    return dict(protocol=PROTOCOL, profile=profile, split=split, review_status=manifest['review_status'],
        corpus_sha256=manifest['corpus_sha256'], config_sha256=digest(CONFIG), specification=spec,
        cases=selected, seeds=seeds, planned_cases=len(selected) * len(seeds),
        planned_extractions=sum(c['level'] != 0 for c in selected) * len(seeds),
        planned_calibrations=sum(c['level'] == 0 for c in selected) * len(seeds),
        extraction_schema=corpus.schema(), selected_model=None)


def evaluate(case, attempts, spec):
    """Replay a delivered candidate independently from its usefulness deadlines."""
    successful = [a for a in attempts if 'result' in a]
    if len(attempts) > 2 or not attempts:
        raise ValueError('one or two measured attempts required')
    if case['level'] == 0:
        if len(attempts)!=1 or attempts[0]['prompt']!=case['source'] or attempts[0]['system']!=corpus.system(case):
            raise ValueError('calibration request differs')
        if 'error' in attempts[-1]: return dict(status='operational_failure', quality=None, errors=[], resolutions=[])
        reply = successful[-1]['result']
        if reply.get('error') is not None or reply.get('done_reason')=='length':
            return dict(status='operational_failure',quality=None,errors=[],resolutions=[])
        try:
            payload=guided.read_json(reply['response'])
            valid = reply['done_reason'] != 'length' and payload == case['expected'] and type(payload.get('ready')) is bool
        except (ValueError, TypeError, AttributeError): valid = False
        return dict(status='valid' if valid else 'invalid', quality=None, calibration_ok=valid, errors=[], resolutions=[])
    class OperationalReplay(Exception): pass
    replies = iter(attempts)
    seen = []
    async def generate(prompt, system):
        try: item = next(replies)
        except StopIteration: raise ValueError('missing guided attempt') from None
        seen.append(prompt)
        if item['prompt'] != prompt or item['system'] != system:
            raise ValueError('attempt differs from source-only guided request')
        if 'error' in item: raise OperationalReplay()
        return SimpleNamespace(**item['result'])
    extractor = guided.GuidedExtractor(generate, corpus.VOCABULARY)
    extractor.system = corpus.system(case)
    try: result = asyncio.run(extractor.extract(case['source']))
    except OperationalReplay:
        if len(seen)!=len(attempts) or 'error' not in attempts[-1]: raise ValueError('misplaced operational error')
        return dict(status='operational_failure', quality=None, errors=[], resolutions=[])
    if len(seen) != len(attempts): raise ValueError('unexpected correction after valid output')
    last=attempts[-1]['result']
    if result.validation is None and (last.get('error') is not None or last.get('done_reason')=='length'):
        return dict(status='operational_failure',quality=None,errors=list(result.errors),resolutions=[])
    return dict(status='valid' if result.validation is not None else 'invalid',
        quality=baseline.score(case['expected'], result, case['source']),
        errors=list(result.errors), resolutions=list(result.resolutions))


def summarize(rows, design):
    """Report conditional accuracy, deadline-qualified utility and missing evidence separately."""
    cells = []
    grouped = {}
    for c in design['cases']: grouped.setdefault((c['axis'], str(c['value'])), []).append(c)
    for (axis, value), cases in grouped.items():
        chosen = [r for r in rows if r['case_id'] in {c['id'] for c in cases}]
        scored = [r for r in chosen if r['quality'] is not None]
        expected = len(cases) * len(design['seeds'])
        unknown = sum(r['status'] == 'operational_failure' for r in chosen)
        tp, fp, fn = (sum(r['quality'][k] for r in scored) for k in ('tp', 'fp', 'fn'))
        precision, recall = baseline.ratio(tp, tp + fp), baseline.ratio(tp, tp + fn)
        exact = sum(r['quality']['exact'] for r in scored) / len(scored) if scored else None
        gates = design['specification']['quality_gates']
        complete = len(chosen) == expected and not unknown
        passed = (complete and len(scored) == expected and all(r['status'] == 'valid' for r in chosen)
                  and precision is not None and precision >= gates['precision']
                  and recall is not None and recall >= gates['recall'] and exact >= gates['exact_case_accuracy'])
        seconds = [r['wall_ms'] / 1000 for r in chosen]
        joint = {str(target): dict(successes=sum(bool(r.get('calibration_ok',r['quality'] and r['quality']['exact'])) and r['wall_ms'] <= target * 1000 for r in chosen),
            attempted_denominator=len(chosen), planned_denominator=expected) for target in design['specification']['latency_targets_seconds']}
        cells.append(dict(axis=axis, value=cases[0]['value'], ordered=cases[0]['ordered'], planned=expected,
            attempted=len(chosen), scored=len(scored), unknown_accuracy=unknown, unattempted=expected - len(chosen),
            valid=sum(r['status'] == 'valid' for r in chosen), tp=tp, fp=fp, fn=fn,
            precision=precision, recall=recall, exact_case_accuracy=exact,
            observed_pass=passed, result='runtime_control' if axis == 'calibration' else ('pass' if passed else 'fail' if complete else 'not_established'),
            mean_seconds=statistics.mean(seconds) if seconds else None,
            median_seconds=statistics.median(seconds) if seconds else None,
            p95_seconds=sorted(seconds)[math.ceil(.95*len(seconds))-1] if seconds else None,
            prompt_tokens=baseline.complete_sum([a.get('result',{}).get('prompt_tokens') for r in chosen for a in r['attempts']]),
            generated_tokens=baseline.complete_sum([a.get('result',{}).get('generated_tokens') for r in chosen for a in r['attempts']]),
            validated_claims_per_second=tp / sum(seconds) if sum(seconds) and axis != 'calibration' else None,
            calibration_successes=sum(r.get('calibration_ok', False) for r in chosen),
            deadline_exact_success=joint))
    frontiers = {}
    if design['profile'] == 'full':
        for axis in sorted({c['axis'] for c in cells if c['ordered']}):
            ordered = sorted([c for c in cells if c['axis'] == axis], key=lambda c: c['value'])
            prefix = None
            for cell in ordered:
                if not cell['observed_pass']: break
                prefix = cell['value']
            frontiers[axis] = dict(contiguous_observed_pass_through=prefix,
                observed_passing_values=[c['value'] for c in ordered if c['observed_pass']],
                first_nonpass=next((c['value'] for c in ordered if not c['observed_pass']), None))
            frontiers[axis]['by_deadline']={}
            for target in design['specification']['latency_targets_seconds']:
                prefix=None
                for cell in ordered:
                    j=cell['deadline_exact_success'][str(target)]
                    if not cell['observed_pass'] or j['successes']/cell['planned'] < design['specification']['quality_gates']['exact_case_accuracy']: break
                    prefix=cell['value']
                frontiers[axis]['by_deadline'][str(target)]=prefix
    return dict(protocol=PROTOCOL, profile=design['profile'], split=design['split'], cells=cells,
        frontiers=frontiers, selected_model=None,
        note='Observed sampled capability under frozen settings, not an intrinsic model maximum. '
             'Small templated cells and repeated blocks are correlated. Strict structural agreement is not semantic truth. '
             'Timeout accuracy is unknown; deadline success requires both exact fidelity and timely delivery. '
             'This measures extraction/validation, not admission, graph retrieval, queueing or production usefulness.')


async def run(output, *, candidate_id, lock_path, hardware_path, reviewed_lock_sha256,
              reviewed_hardware_sha256, reviewed_corpus_sha256, reviewed_config_sha256,
              execute=False, profile='screen', split='development', allow_confirmation=False,
              development_bundle=None, settings=None, transport=None, provenance='measured', progress=None):
    """Measure one reviewed model/worker, preserving failures and recovering only own model."""
    design = plan(profile, split);spec = design['specification']
    if execute is not True or provenance not in ('measured', 'synthetic') or (transport is not None and provenance != 'synthetic'):
        raise ValueError('explicit execution required; injected HTTP must be synthetic')
    if (digest(lock_path) != reviewed_lock_sha256 or digest(hardware_path) != reviewed_hardware_sha256
            or design['corpus_sha256'] != reviewed_corpus_sha256 or design['config_sha256'] != reviewed_config_sha256):
        raise ValueError('reviewed lock/hardware/corpus/configuration acknowledgment differs')
    lock, hw = read_json(lock_path), read_json(hardware_path)
    comparison.check_lock(lock, comparison.plan(), provenance=provenance)
    identity = hardware.fingerprint(hw['worker'], hw.get('host'), hw.get('vm_configuration'))
    worker = hw['worker']['identity']
    if (worker['hostname'] != lock['worker_id'] or worker['total_ram_bytes'] != lock['worker_ram_bytes']
            or len(worker['affinity']) < spec['threads']):
        raise ValueError('reviewed worker identity/RAM/affinity differs')
    candidate = next((c for c in comparison.specification().candidates if c.id == candidate_id), None)
    if candidate is None: raise ValueError('candidate is not in reviewed pool')
    pin = next(p for p in lock['candidates'] if p['id'] == candidate_id)
    frozen = {n: digest(ROOT / n) for n in CODE_FILES}
    if split == 'confirmation':
        if not allow_confirmation or development_bundle is None:
            raise ValueError('confirmation requires separate approval and a full development bundle')
        await asyncio.to_thread(analyze, development_bundle)
        previous = read_json(Path(development_bundle) / 'manifest.json')
        if (previous['status'] != 'COMPLETED' or previous['profile'] != 'full' or previous['split'] != 'development'
                or previous['candidate_id'] != candidate_id or previous['hardware_identity'] != identity
                or previous['model_pin'] != pin or previous['code_sha256'] != frozen
                or previous['corpus_sha256'] != design['corpus_sha256'] or previous['config_sha256'] != design['config_sha256']
                or previous['source'] != provenance):
            raise ValueError('confirmation freeze differs from completed full development')
    output = Path(output)
    if output.exists(): raise ValueError('output must be fresh')
    if settings is None:
        from src.config import get_settings
        settings = get_settings()
    if settings.node_url('node2') != lock['worker_endpoint']: raise ValueError('worker endpoint differs')
    settings = settings.model_copy(update={'node2_ollama_num_threads': spec['threads'],
        'ollama_inference_timeout_seconds': float(spec['request_timeout_seconds'])})
    output.mkdir(parents=True)
    for n in frozen:
        target = output / 'source' / n;target.parent.mkdir(parents=True, exist_ok=True);shutil.copyfile(ROOT / n, target)
    for name, path in [('lock.json', lock_path), ('hardware.json', hardware_path), ('profile.json', CONFIG),
                       ('corpus.jsonl', corpus.DIRECTORY / 'corpus.jsonl')]: shutil.copyfile(path, output / name)
    write_json(output / 'design.json', design)
    manifest = dict(protocol=PROTOCOL, source=provenance, status='RUNNING', profile=profile, split=split,
        candidate_id=candidate_id, model_pin=pin, hardware_identity=identity,
        started_at=timestamp(), finished_at=None, code_sha256=frozen,
        corpus_sha256=design['corpus_sha256'], config_sha256=design['config_sha256'],
        reviewed_lock_sha256=reviewed_lock_sha256, reviewed_hardware_sha256=reviewed_hardware_sha256,
        completed_cases=0, current_case=None, failure=None, artifacts={})
    write_json(output / 'manifest.json', manifest)
    rows=[]
    try:
        async with GuidedClient(settings, candidate.model_dump(), seed=design['seeds'][0],
                allocation_limit=comparison.specification().allocation_limit_bytes,
                output_schema=design['extraction_schema'], audit_path=output/'audit.jsonl', transport=transport) as client:
            try:
                if await client.describe() != pin: raise ValueError('model/runtime metadata changed')
                await client.load()
                with (output/'outcomes.jsonl').open('x') as stream:
                    for block, seed in enumerate(design['seeds'], 1):
                        client.seed = seed;warmed=False
                        for case in block_cases(design,block):
                            manifest['current_case'] = dict(block=block, case_id=case['id']);write_json(output/'manifest.json',manifest)
                            if case['level'] and not warmed:
                                client.phase='warmup';client.output_schema=design['extraction_schema']
                                await client.generate_structured('{"message":"Calibration message with no factual assertions."}',
                                    system=corpus.system(dict(case, focus=None)), max_tokens=128)
                                warmed=True
                            client.phase='cases';client.output_schema=corpus.CALIBRATION_SCHEMA if case['level']==0 else design['extraction_schema']
                            calls=[];started=perf_counter(); operational=None
                            async def generate(prompt, system):
                                attempt=dict(prompt=prompt,system=system)
                                calls.append(attempt)
                                try:
                                    reply=await client.generate_structured(prompt,system=system,max_tokens=128 if case['level']==0 else 2048)
                                except OllamaError as exc:
                                    attempt['error']=safe_error(exc);raise
                                attempt['result']=generation_evidence(reply);return reply
                            try:
                                if case['level']==0:
                                    await generate(case['source'],corpus.system(case))
                                else:
                                    extractor=guided.GuidedExtractor(generate,corpus.VOCABULARY);extractor.system=corpus.system(case)
                                    await extractor.extract(case['source'])
                            except OllamaError as exc:
                                if exc.kind not in ('http','timeout','transport'): raise
                                operational=exc
                            elapsed=(perf_counter()-started)*1000
                            result=await asyncio.to_thread(evaluate,case,calls,spec)
                            row=dict(block=block,seed=seed,case_id=case['id'],attempts=calls,wall_ms=elapsed,**result)
                            stream.write(json.dumps(row,allow_nan=False)+'\n');stream.flush();rows.append(row)
                            manifest['completed_cases']=len(rows);write_json(output/'manifest.json',manifest)
                            if progress: progress(f'CASE {len(rows)}/{design["planned_cases"]} block={block} {case["id"]} {row["status"]} wall_s={elapsed/1000:.2f}')
                            if operational is not None:
                                await settled(client.unload())
                                if operational.status_code in (400,404): raise operational
                                # A fresh load/warmup prevents a timed-out prediction from overlapping the next case.
                                if len(rows)<design['planned_cases']: await client.load()
                                warmed=False
                if await client.describe()!=pin: raise ValueError('model/runtime changed during battery')
                if not client.owns_model: await client.assert_idle()
            finally: await settled(client.unload())
        if (frozen!={n:digest(ROOT/n) for n in CODE_FILES} or digest(CONFIG)!=design['config_sha256'] or digest(corpus.DIRECTORY/'corpus.jsonl')!=design['corpus_sha256']
                or digest(lock_path)!=reviewed_lock_sha256 or digest(hardware_path)!=reviewed_hardware_sha256):
            raise ValueError('code/configuration/corpus changed during measurement')
        write_json(output/'summary.json',summarize(rows,design))
        manifest['status']='COMPLETED_WITH_ERRORS' if any(r['status']=='operational_failure' for r in rows) else 'COMPLETED'
    except BaseException as exc:
        manifest['status']='CANCELLED' if isinstance(exc,asyncio.CancelledError) else 'FAILED'
        manifest['failure']=safe_error(exc);raise
    finally:
        manifest['finished_at']=timestamp()
        manifest['artifacts']={str(p.relative_to(output)):digest(p) for p in sorted(output.rglob('*')) if p.is_file() and p.name!='manifest.json'}
        write_json(output/'manifest.json',manifest)
    return manifest


def block_cases(design, block):
    """Increase cell load in declared order and rotate family positions across blocks."""
    groups={}
    for case in design['cases']: groups.setdefault((case['axis'],str(case['value'])),[]).append(case)
    result=[]
    for group in groups.values():
        shift=(block-1)%len(group)
        result.extend(group[shift:]+group[:shift])
    return result


def analyze(output):
    """Replay static inputs, wire attempts, scoring, native controls and sampled allocations."""
    output=Path(output)
    manifest,design=read_json(output/'manifest.json'),read_json(output/'design.json')
    if manifest['protocol']!=PROTOCOL or manifest['status']=='RUNNING': raise ValueError('battery is not finalized')
    if design!=plan(manifest['profile'],manifest['split']): raise ValueError('frozen design differs')
    required={'design.json','lock.json','hardware.json','profile.json','corpus.jsonl','audit.jsonl'}
    if not required <= set(manifest['artifacts']): raise ValueError('missing evidence artifacts')
    for name,sha in manifest['artifacts'].items():
        path=(output/name).resolve()
        if not path.is_relative_to(output.resolve()) or digest(path)!=sha: raise ValueError('artifact identity differs')
    if set(manifest['code_sha256'])!=set(CODE_FILES): raise ValueError('source inventory differs')
    for name,sha in manifest['code_sha256'].items():
        if digest(ROOT/name)!=sha or digest(output/'source'/name)!=sha: raise ValueError('replay code differs')
    if (digest(output/'profile.json')!=design['config_sha256'] or digest(output/'corpus.jsonl')!=design['corpus_sha256']
            or digest(output/'lock.json')!=manifest['reviewed_lock_sha256']
            or digest(output/'hardware.json')!=manifest['reviewed_hardware_sha256']):
        raise ValueError('reviewed input identity differs')
    lock,hw=read_json(output/'lock.json'),read_json(output/'hardware.json')
    comparison.check_lock(lock,comparison.plan(),provenance=manifest['source'])
    if hardware.fingerprint(hw['worker'],hw.get('host'),hw.get('vm_configuration'))!=manifest['hardware_identity']:
        raise ValueError('hardware identity differs')
    pin=manifest['model_pin']
    if pin!=next(p for p in lock['candidates'] if p['id']==manifest['candidate_id']): raise ValueError('candidate pin differs')
    outcome=output/'outcomes.jsonl'
    rows=list(map(baseline.read_json_line,outcome.read_text().splitlines())) if outcome.exists() else []
    if len(rows)!=manifest['completed_cases']: raise ValueError('case count differs')
    schedule=[(block,seed,c) for block,seed in enumerate(design['seeds'],1) for c in block_cases(design,block)]
    for row,(block,seed,case) in zip(rows,schedule):
        if (row['block'],row['seed'],row['case_id'])!=(block,seed,case['id']): raise ValueError('case schedule differs')
        result=evaluate(case,row['attempts'],design['specification'])
        if any(row[k]!=v for k,v in result.items()): raise ValueError('replayed quality differs')
        if type(row['wall_ms']) not in (int,float) or not 0<=row['wall_ms']<float('inf'): raise ValueError('invalid case elapsed time')
        durations=[a['result']['latency_ms'] if 'result'in a else a['error']['latency_ms'] for a in row['attempts']]
        if row['wall_ms']+1<sum(durations): raise ValueError('case latency excludes an attempt')
    if len(rows)>len(schedule) or (manifest['status'].startswith('COMPLETED') and len(rows)!=len(schedule)):
        raise ValueError('missing or extra completed cases')
    audit=list(map(baseline.read_json_line,(output/'audit.jsonl').read_text().splitlines()))
    native=[];loads=unloads=0;allocations=[]
    for entry in audit:
        request,response=entry.get('request'),entry.get('response',{})
        if entry['endpoint']=='/api/show' and response and comparison.show_identity(response)!=pin['show']:
            raise ValueError('native defaults/template differ')
        if entry['endpoint']=='/api/version' and response and response.get('version')!=pin['server_version']:
            raise ValueError('native runtime differs')
        if entry['endpoint']=='/api/ps' and response.get('models'):
            models=response['models'];model=models[0]
            if (len(models)!=1 or model.get('name')!=pin['model'] or model.get('digest')!=pin['installed']['digest']
                    or model.get('context_length')!=8192 or model.get('size_vram')!=0
                    or type(model.get('size')) is not int or not 0<model['size']<=comparison.specification().allocation_limit_bytes):
                raise ValueError('native memory/CPU identity differs')
            allocations.append(model['size'])
        if entry['endpoint']!='/api/generate' or not request: continue
        if not request.get('prompt'):
            loads+=entry['phase']=='load';unloads+=entry['phase']=='unload';continue
        options=request['options'];spec=design['specification']
        if (request.get('model')!=pin['model'] or request.get('stream') is not False
                or request.get('think')!=(False if 'thinking'in pin['show']['capabilities'] else None)
                or options.get('num_ctx')!=8192 or options.get('num_thread')!=spec['threads']
                or options.get('num_gpu')!=0 or options.get('temperature')!=0 or options.get('repeat_penalty')!=1.1
                or options.get('seed') not in design['seeds']): raise ValueError('native generation controls differ')
        if response and (response.get('model')!=pin['model'] or response.get('done') is not True or response.get('thinking')):
            raise ValueError('native response identity differs')
        if entry['phase']=='cases': native.append(entry)
        elif entry['phase']=='warmup':
            if request['format']!=design['extraction_schema'] or options['num_predict']!=128:
                raise ValueError('warmup schema/budget differs')
        else: raise ValueError('prediction outside declared phases')
    expected=[(row,case,attempt) for row,(_,_,case) in zip(rows,schedule) for attempt in row['attempts']]
    if len(native)<len(expected): raise ValueError('missing native attempts')
    for entry,(row,case,attempt) in zip(native,expected):
        request=entry['request'];spec=design['specification']
        if (request['prompt']!=attempt['prompt'] or request['system']!=attempt['system']
                or request['system']!=corpus.system(case) or request['options']['seed']!=row['seed']
                or request['options']['num_predict']!=(128 if case['level']==0 else 2048)
                or request['format']!=(corpus.CALIBRATION_SCHEMA if case['level']==0 else design['extraction_schema'])):
            raise ValueError('native source/schema/budget differs')
        response=entry.get('response')
        if 'result'in attempt:
            a=attempt['result']
            if response is None:
                if (entry.get('error',{}).get('server_error')!='prediction aborted, token repeat limit reached'
                        or a['error']!='token_repeat_limit' or a['response'] is not None): raise ValueError('unaccounted prediction failure')
            elif (response.get('response')!=a['response'] or response.get('eval_count')!=a['generated_tokens']
                    or response.get('prompt_eval_count')!=a['prompt_tokens'] or response.get('done_reason')!=a['done_reason']
                    or a['node']!='node2' or a['model']!=pin['model'] or a['error'] is not None):
                raise ValueError('native reply differs from scored attempt')
        elif entry.get('error',{}).get('kind')!=attempt['error']['kind']:
            raise ValueError('operational error differs')
    if manifest['status'].startswith('COMPLETED'):
        if (len(native)!=len(expected) or not loads or loads!=unloads or not allocations
                or audit[-1]['endpoint']!='/api/ps' or audit[-1].get('response')!={'models':[]}):
            raise ValueError('missing native completion/cleanup evidence')
    summary=summarize(rows,design)
    if (output/'summary.json').exists() and summary!=read_json(output/'summary.json'): raise ValueError('summary differs')
    return dict(status=manifest['status'],source=manifest['source'],candidate_id=manifest['candidate_id'],
        model_pin=pin,hardware_identity=manifest['hardware_identity'],completed_cases=len(rows),
        sampled_reported_allocation_max_bytes=max(allocations) if allocations else None,
        worker_peak_rss_bytes=None,unscored_native_attempts=len(native)-len(expected),**summary)


def main(argv=None):
    """Explicit plans and replay are offline; inference requires four reviewed hashes."""
    p=argparse.ArgumentParser(description=__doc__)
    modes=p.add_mutually_exclusive_group();modes.add_argument('--execute',action='store_true');modes.add_argument('--analyze',type=Path)
    p.add_argument('--profile',choices=['screen','full'],default='screen')
    p.add_argument('--split',choices=['development','confirmation'],default='development')
    p.add_argument('--candidate');p.add_argument('--output',type=Path);p.add_argument('--lock',type=Path);p.add_argument('--hardware',type=Path)
    for name in ['lock','hardware','corpus','config']:p.add_argument(f'--reviewed-{name}-sha256')
    p.add_argument('--allow-confirmation',action='store_true');p.add_argument('--development-bundle',type=Path)
    args=p.parse_args(argv)
    if args.analyze: print('CAPABILITY ANALYSIS OK:',json.dumps(analyze(args.analyze),indent=2))
    elif args.execute:
        if not all([args.candidate,args.output,args.lock,args.hardware]):p.error('execution needs candidate, fresh output, lock and hardware')
        result=asyncio.run(run(args.output,candidate_id=args.candidate,lock_path=args.lock,hardware_path=args.hardware,
            reviewed_lock_sha256=args.reviewed_lock_sha256,reviewed_hardware_sha256=args.reviewed_hardware_sha256,
            reviewed_corpus_sha256=args.reviewed_corpus_sha256,reviewed_config_sha256=args.reviewed_config_sha256,
            execute=True,profile=args.profile,split=args.split,allow_confirmation=args.allow_confirmation,
            development_bundle=args.development_bundle,progress=lambda msg:print(timestamp(),msg,flush=True)))
        print('CAPABILITY FINISHED:',result['status'],result['completed_cases'])
    else:
        design=plan(args.profile,args.split)
        print(f'PLAN ONLY: {args.profile} {args.split}; {design["planned_cases"]} cases per candidate; '
              f'{design["planned_calibrations"]} calibration, {design["planned_extractions"]} extraction; no requests or files')
        print('CORPUS SHA256:',design['corpus_sha256']);print('CONFIG SHA256:',design['config_sha256'])
        print('PROPOSED request safety limit:',design['specification']['request_timeout_seconds'],'seconds; not a usefulness deadline')


if __name__=='__main__':main()
