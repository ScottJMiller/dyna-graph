"""Offline plans/replay and separately authorized, one-cell literal-copy screens."""
import argparse
import asyncio
import json
import math
from pathlib import Path
import shutil
from time import perf_counter

from benchmarks.extraction import capability_corpus as corpus
from benchmarks.extraction import format_runner as pool
from benchmarks.extraction import microtask_protocol as protocol
from benchmarks.extraction.comparison_client import show_identity
from benchmarks.extraction.corpus import digest, read_json
from benchmarks.extraction.runner import safe_error, timestamp, write_json
from src.extraction.claim_ingestion import settled
from src.storage.claim_store import digest as record_digest

ROOT=pool.ROOT
CODE_FILES=(*pool.CODE_FILES,'benchmarks/extraction/microtask_protocol.py','benchmarks/extraction/microtask_runner.py')


def control():
    """Evaluate the source-only grammar offline, exposing model-free delivery."""
    design=protocol.plan(); rows=[]
    for case in design['cases']:
        started=perf_counter()
        validation=protocol.deterministic(case['source'],design['vocabulary'],case['focus'])
        row=dict(case_id=case['id'],status='valid' if validation is not None else 'abstained',
            candidates=None if validation is None else validation.candidates.model_dump(mode='json'),
            attempts=[],wall_ms=(perf_counter()-started)*1000)
        row['quality']=protocol.quality(case,row,design['vocabulary']);rows.append(row)
    return dict(note='Narrow template control, not general extraction or model performance.',
        rows=rows,summary=protocol.summarize(rows,design,dict(candidate='none',arm='deterministic')))


async def run(output, *, candidate_id, arm, lock_path, hardware_path, reviewed_lock_sha256,
              reviewed_hardware_sha256, reviewed_design_sha256, execute=False, settings=None,
              transport=None, provenance='measured', progress=None):
    """Own one model and one frozen cell; preserve failed work and always attempt cleanup."""
    design=protocol.plan()
    if (execute is not True or provenance not in ('synthetic','measured')
            or transport is not None and provenance!='synthetic'):
        raise ValueError('explicit execution required; injected HTTP must be synthetic')
    if (digest(lock_path)!=reviewed_lock_sha256 or digest(hardware_path)!=reviewed_hardware_sha256
            or record_digest(design)!=reviewed_design_sha256):
        raise ValueError('reviewed lock/hardware/design differs')
    lock,hw=read_json(lock_path),read_json(hardware_path)
    identity=pool.check_inputs(lock,hw,provenance)
    candidate=next((c for c in design['candidates'] if c['id']==candidate_id),None)
    cell=next((c for c in design['cells'] if c['candidate']==candidate_id and c['arm']==arm),None)
    if candidate is None or cell is None: raise ValueError('unknown candidate/arm')
    pin=next(p for p in lock['candidates'] if p['id']==candidate_id)
    if settings is None:
        from src.config import get_settings
        settings=get_settings()
    settings=pool.configured(settings,candidate)
    if settings.node_url(candidate['node'])!=pin['endpoint']: raise ValueError('endpoint differs from reviewed role')
    output=Path(output)
    if output.exists(): raise ValueError('output must be fresh')
    frozen={name:digest(ROOT/name) for name in CODE_FILES}
    output.mkdir(parents=True)
    for name in frozen:
        target=output/'source'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/name,target)
    for name,path in [('lock.json',lock_path),('hardware.json',hardware_path)]: shutil.copyfile(path,output/name)
    write_json(output/'design.json',design)
    manifest=dict(protocol=protocol.PROTOCOL,source=provenance,status='RUNNING',candidate=candidate_id,arm=arm,
        code_sha256=frozen,hardware_identity=identity,lock_sha256=reviewed_lock_sha256,
        hardware_sha256=reviewed_hardware_sha256,design_sha256=reviewed_design_sha256,
        started_at=timestamp(),finished_at=None,completed_cases=0,failure=None,artifacts={})
    write_json(output/'manifest.json',manifest);rows=[]
    try:
        async with pool.FormatClient(settings,candidate['role'],output_format='json_schema',
                audit_path=output/'native.jsonl',transport=transport) as client:
            try:
                client.pin={k:v for k,v in pin.items() if k!='id'}
                if await client.describe()!=client.pin: raise ValueError('model metadata changed')
                await client.load();client.phase='warmup'
                ready=await client.generate('warmup','{"message":"Return ready=true."}',
                    'Return only {"ready":true}.',corpus.CALIBRATION_SCHEMA,32)
                calibration=pool.read_json_value(ready)
                if calibration!={'ready':True} or type(calibration.get('ready')) is not bool: raise ValueError('warmup failed')
                client.phase='cases'
                cases={c['id']:c for c in design['cases']}
                with (output/'outcomes.jsonl').open('x') as stream:
                    for case_id in cell['cases']:
                        case=cases[case_id]
                        async def generate(entry):
                            client.settings=settings.model_copy(update={'ollama_inference_timeout_seconds':entry['timeout_seconds']})
                            return await client.generate('copy',entry['prompt'],entry['system'],entry['schema'],entry['max_tokens'])
                        row=await protocol.execute(generate,case['source'],arm,design['vocabulary'],case['focus'])
                        row.update(case_id=case_id,quality=protocol.quality(case,row,design['vocabulary']))
                        stream.write(json.dumps(row,allow_nan=False)+'\n');stream.flush();rows.append(row)
                        manifest['completed_cases']=len(rows);write_json(output/'manifest.json',manifest)
                        if progress: progress(f'CASE {len(rows)}/3 {case_id} {row["status"]} requests={len(row["attempts"])} wall_s={row["wall_ms"]/1000:.2f}')
                        if row['status']=='operational_failure': raise ValueError('undelivered prediction; stop cell and unload')
                if await client.describe()!=client.pin: raise ValueError('model metadata changed')
            finally:
                # Restore metadata timeouts before cleanup after a nearly exhausted deadline.
                client.settings=settings
                await settled(client.unload())
        if (frozen!={name:digest(ROOT/name) for name in CODE_FILES} or design!=protocol.plan()
                or digest(lock_path)!=reviewed_lock_sha256 or digest(hardware_path)!=reviewed_hardware_sha256):
            raise ValueError('frozen source/design/inputs changed')
        write_json(output/'summary.json',protocol.summarize(rows,design,cell));manifest['status']='COMPLETED'
    except BaseException as exc:
        manifest['status']='CANCELLED' if isinstance(exc,asyncio.CancelledError) else 'FAILED'
        manifest['failure']=safe_error(exc);raise
    finally:
        manifest['finished_at']=timestamp()
        manifest['artifacts']={str(p.relative_to(output)):digest(p) for p in sorted(output.rglob('*')) if p.is_file() and p.name!='manifest.json'}
        write_json(output/'manifest.json',manifest)
    return manifest


def analyze(output):
    """Replay source routing, first-pass requests, ownership, canonical scoring and native audit."""
    output=Path(output);manifest=read_json(output/'manifest.json');design=read_json(output/'design.json')
    if (manifest['protocol']!=protocol.PROTOCOL or manifest['status'] not in ('COMPLETED','FAILED','CANCELLED')
            or design!=protocol.plan() or record_digest(design)!=manifest['design_sha256']):
        raise ValueError('finalized frozen design required')
    required={'design.json','lock.json','hardware.json','native.jsonl'}
    if manifest['status']=='COMPLETED': required.update(('outcomes.jsonl','summary.json'))
    if not required<=set(manifest['artifacts']) or set(manifest['code_sha256'])!=set(CODE_FILES): raise ValueError('evidence inventory differs')
    for name,sha in manifest['artifacts'].items():
        target=(output/name).resolve()
        if not target.is_relative_to(output.resolve()) or digest(target)!=sha: raise ValueError('artifact identity differs')
    for name,sha in manifest['code_sha256'].items():
        if digest(ROOT/name)!=sha or digest(output/'source'/name)!=sha: raise ValueError('replay needs matching source snapshot')
    lock,hw=read_json(output/'lock.json'),read_json(output/'hardware.json')
    if (digest(output/'lock.json')!=manifest['lock_sha256'] or digest(output/'hardware.json')!=manifest['hardware_sha256']
            or pool.check_inputs(lock,hw,manifest['source'])!=manifest['hardware_identity']): raise ValueError('reviewed identity differs')
    candidate=next(c for c in design['candidates'] if c['id']==manifest['candidate'])
    pin=next(p for p in lock['candidates'] if p['id']==manifest['candidate'])
    cell=next(c for c in design['cells'] if c['candidate']==manifest['candidate'] and c['arm']==manifest['arm'])
    path=output/'outcomes.jsonl';rows=[json.loads(l) for l in path.read_text().splitlines()] if path.exists() else []
    if len(rows)!=manifest['completed_cases'] or len(rows)>3 or manifest['status']=='COMPLETED' and len(rows)!=3: raise ValueError('case count differs')
    cases={c['id']:c for c in design['cases']};attempts=[]
    for row,case_id in zip(rows,cell['cases']):
        case=cases[case_id]
        result=protocol.replay(case['source'],cell['arm'],row['attempts'],design['vocabulary'],case['focus'])
        if row['case_id']!=case_id or any(row[k]!=v for k,v in result.items()) or row['quality']!=protocol.quality(case,row,design['vocabulary']):
            raise ValueError('replayed tasks/claims/scores differ')
        elapsed=0
        for attempt in row['attempts']:
            wall=attempt['wall_ms'];limit=attempt['timeout_seconds']
            native=attempt.get('result',attempt.get('error',{})).get('latency_ms')
            if (not finite(wall) or not finite(limit) or limit>60 or limit>max(0,60-elapsed/1000)+.001
                    or native is None or wall+1<native): raise ValueError('invalid subtask timing/deadline')
            if attempt.get('local_only',False) and (limit!=0 or attempt.get('error',{}).get('kind')!='deadline'):
                raise ValueError('local deadline differs')
            elapsed+=wall
        if not finite(row['wall_ms']) or row['wall_ms']+1<elapsed: raise ValueError('excluded passage latency')
        attempts.extend(a for a in row['attempts'] if not a.get('local_only',False))
    audit=[json.loads(l) for l in (output/'native.jsonl').read_text().splitlines()]
    predictions=[];allocations=[];loads=unloads=warmups=0
    for audit_index,entry in enumerate(audit):
        if entry['role']!=candidate['role'] or entry['node']!=candidate['node']: raise ValueError('native role differs')
        req,res=entry.get('request'),entry.get('response')
        if entry['endpoint']=='/api/show' and res and show_identity(res)!=pin['show']: raise ValueError('native metadata differs')
        if entry['endpoint']=='/api/version' and res and res.get('version')!=pin['server_version']: raise ValueError('runtime differs')
        if entry['endpoint']=='/api/ps' and res and res.get('models'):
            m=res['models'][0]
            if (len(res['models'])!=1 or m.get('name')!=pin['model'] or m.get('digest')!=pin['installed']['digest']
                    or m.get('context_length')!=8192 or m.get('size_vram')!=0 or type(m.get('size')) is not int
                    or not 0<m['size']<=pool.LIMIT): raise ValueError('native allocation differs')
            allocations.append(m['size'])
        if entry['endpoint']!='/api/generate' or not req: continue
        if not req.get('prompt'):
            if (req.get('model')!=pin['model'] or req.get('stream') is not False or not res or res.get('done') is not True): raise ValueError('native load/unload differs')
            if entry['phase']=='load':
                loads+=1
                if req.get('keep_alive')!='5m' or req.get('options')!=dict(num_ctx=8192,num_gpu=0,num_thread=pin['threads']): raise ValueError('load options differ')
            elif entry['phase']=='unload':
                unloads+=1
                if req.get('keep_alive')!=0: raise ValueError('unload options differ')
            else: raise ValueError('unexpected control request')
            continue
        if entry['phase']=='warmup':
            warmups+=1;budget=32;expected_schema=corpus.CALIBRATION_SCHEMA
            if req['prompt']!='{"message":"Return ready=true."}' or req['system']!='Return only {"ready":true}.': raise ValueError('warmup differs')
            if res:
                calibration=protocol.read_json(res['response'])
                if (calibration!={'ready':True} or type(calibration.get('ready')) is not bool
                        or res.get('done_reason')=='length'): raise ValueError('warmup output differs')
        elif entry['phase']=='cases':
            index=len(predictions)
            if index>=len(attempts):
                if manifest['status']=='COMPLETED' or not entry.get('error'): raise ValueError('unaccounted prediction')
                predictions.append(entry);continue
            attempt=attempts[index];predictions.append(entry)
            budget=attempt['max_tokens'];expected_schema=attempt['schema']
            if req['prompt']!=attempt['prompt'] or req['system']!=attempt['system']: raise ValueError('native request differs')
            if 'result' in attempt:
                result=attempt['result']
                if res is None:
                    if entry.get('error',{}).get('server_error')!='prediction aborted, token repeat limit reached' or result['error']!='token_repeat_limit' or result['response'] is not None:
                        raise ValueError('native abort differs')
                elif (result['response']!=res['response'] or result['generated_tokens']!=res.get('eval_count')
                        or result['prompt_tokens']!=res.get('prompt_eval_count') or result['done_reason']!=res.get('done_reason')
                        or result['node']!=candidate['node'] or result['model']!=pin['model'] or result['error'] is not None
                        or result['latency_ms']+1<entry['latency_ms']): raise ValueError('native reply differs')
            else:
                error=attempt['error'];native_error=entry.get('error',{})
                if error['kind']=='deadline':
                    after=[]
                    for later in audit[audit_index+1:]:
                        if later['endpoint']=='/api/generate' or later['phase']!='cases': break
                        after.append(later)
                    allocation_cancelled=res is not None and any(e['endpoint']=='/api/ps' and e.get('error',{}).get('type')=='CancelledError' for e in after)
                    if native_error.get('type')!='CancelledError' and not allocation_cancelled: raise ValueError('deadline cancellation differs')
                elif error['kind']!=native_error.get('kind'): raise ValueError('native failure differs')
        else: raise ValueError('prediction outside declared phases')
        expected=dict(design['sampler'],seed=11,num_gpu=0,num_thread=pin['threads'],num_ctx=8192,num_predict=budget)
        if (req.get('model')!=pin['model'] or req.get('stream') is not False or req.get('options')!=expected
                or req.get('format')!=expected_schema or req.get('think')!=(False if 'thinking' in pin['show']['capabilities'] else None)):
            raise ValueError('native controls differ')
        if res and (res.get('model')!=pin['model'] or res.get('done') is not True or res.get('thinking')
                or (res.get('eval_count') or 0)>budget or (res.get('prompt_eval_count') or 0)+(res.get('eval_count') or 0)>8192): raise ValueError('native response controls differ')
    if len(predictions)<len(attempts) or len(predictions)>len(attempts)+1: raise ValueError('native attempt count differs')
    if manifest['status']=='COMPLETED' and (len(predictions)!=len(attempts) or loads!=1 or unloads!=1 or warmups!=1 or not allocations): raise ValueError('incomplete native lifecycle')
    if loads and (unloads!=loads or audit[-1]['endpoint']!='/api/ps' or audit[-1].get('response')!={'models':[]}): raise ValueError('cleanup unverified')
    report=protocol.summarize(rows,design,cell)
    if (output/'summary.json').exists() and read_json(output/'summary.json')!=report: raise ValueError('summary differs')
    return dict(protocol=protocol.PROTOCOL,status=manifest['status'],source=manifest['source'],**report,
        native_metrics=[protocol.previous.baseline.cache_metrics(e['response']) for e in predictions if e.get('response')],
        sampled_reported_allocation_max_bytes=max(allocations) if allocations else None,os_peak_rss_bytes=None,
        unscored_native_attempts=len(predictions)-len(attempts))


def finite(value):
    """Reject invalid or negative elapsed values rather than accepting forged deadlines."""
    return type(value) in (int,float) and math.isfinite(value) and value>=0


def compare(bundles):
    """Compare complete distinct arms only within identical model/hardware/source pins."""
    paths=[Path(p) for p in bundles];reports=[analyze(p) for p in paths]
    manifests=[read_json(p/'manifest.json') for p in paths]
    if len(paths)<2 or len({m['arm'] for m in manifests})!=len(paths): raise ValueError('distinct matched arms required')
    keys=('candidate','source','code_sha256','lock_sha256','hardware_sha256','design_sha256')
    if any(m['status']!='COMPLETED' or any(m[k]!=manifests[0][k] for k in keys) for m in manifests): raise ValueError('complete matched configurations required')
    paired={}
    for path,m in zip(paths,manifests):
        for row in map(json.loads,(path/'outcomes.jsonl').read_text().splitlines()):
            paired.setdefault(row['case_id'],{})[m['arm']]=dict(status=row['status'],quality=row['quality'],
                seconds=row['wall_ms']/1000,requests=len(row['attempts']))
    return dict(reports=reports,paired_cases=paired,selected_assignment=None,
        note='Two-factor diagnostic: granularity and demonstrations. All use native JSON Schema. Narrow source grammar and one seed; no cross-node ranking or production selection.')


def main(argv=None):
    """Planning and deterministic controls never access settings or models."""
    parser=argparse.ArgumentParser(description=__doc__);modes=parser.add_mutually_exclusive_group()
    modes.add_argument('--execute',action='store_true');modes.add_argument('--deterministic',action='store_true')
    modes.add_argument('--inspect',action='store_true');modes.add_argument('--analyze',type=Path);modes.add_argument('--compare',type=Path,nargs='+')
    parser.add_argument('--candidate',choices=[c['id'] for c in protocol.plan()['candidates']]);parser.add_argument('--arm',choices=protocol.ARMS)
    for name in ('output','lock','hardware'):parser.add_argument('--'+name,type=Path)
    for name in ('lock','hardware','design'):parser.add_argument('--reviewed-'+name+'-sha256')
    args=parser.parse_args(argv)
    if args.analyze: print('MICROTASK ANALYSIS OK:',json.dumps(analyze(args.analyze),indent=2))
    elif args.compare: print('MICROTASK COMPARISON OK:',json.dumps(compare(args.compare),indent=2))
    elif args.deterministic: print('DETERMINISTIC CONTROL:',json.dumps(control(),indent=2))
    elif args.inspect:
        if args.output is None or args.output.exists():parser.error('inspection needs fresh private output')
        result=asyncio.run(pool.inspect())
        with args.output.open('x') as stream:stream.write(json.dumps(result,indent=2)+'\n')
        print('MICROTASK PREFLIGHT: draft, not approved; 5 artifacts inspected; no models loaded')
    elif args.execute:
        if not all((args.candidate,args.arm,args.output,args.lock,args.hardware)):parser.error('execution needs candidate, arm, fresh output, lock and hardware')
        manifest=asyncio.run(run(args.output,candidate_id=args.candidate,arm=args.arm,lock_path=args.lock,hardware_path=args.hardware,
            reviewed_lock_sha256=args.reviewed_lock_sha256,reviewed_hardware_sha256=args.reviewed_hardware_sha256,
            reviewed_design_sha256=args.reviewed_design_sha256,execute=True,progress=lambda m:print(timestamp(),m,flush=True)))
        print('MICROTASK FINISHED:',manifest['status'],manifest['completed_cases'])
    else:
        design=protocol.plan()
        print('PLAN ONLY: 5 candidates; 4 arms; 20 cells; 60 passage opportunities; at most 80 measured requests; no requests or files')
        print('DESIGN SHA256:',record_digest(design))
        print('LIMITS: 60 seconds per passage; 128 output tokens per fact; no repairs')
        for cell in design['cells']:print(cell['candidate'],cell['arm'],','.join(cell['cases']))


if __name__=='__main__':main()
