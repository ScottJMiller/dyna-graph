"""Offline plans, explicit one-cell backend execution, and reproducible full-denominator scoring."""
import argparse
import asyncio
from datetime import datetime,timezone
import json
import math
from pathlib import Path
import shutil
from time import perf_counter

from benchmarks.extraction import backend_protocol as protocol,backend_runtime as runtime
from benchmarks.extraction.encoder_runner import approval,write
from src.storage.claim_store import digest

ROOT=Path(__file__).resolve().parents[2]
FILES=('benchmarks/extraction/backend_protocol.py','benchmarks/extraction/backend_runtime.py','benchmarks/extraction/backend_runner.py',
    'benchmarks/extraction/baseline_protocol.py','benchmarks/extraction/guided_extraction.py',
    'benchmarks/extraction/microtask_protocol.py','benchmarks/extraction/generalization_corpus.py',
    'benchmarks/extraction/qualified_runner.py','benchmarks/extraction/comparison_client.py',
    'src/extraction/claim_parser.py','src/models/claims.py','src/storage/claim_store.py')


def code():return {name:runtime.sha(ROOT/name) for name in FILES}


def plan():
    approval();cases,value=protocol.dataset()
    value['code_sha256']=code();value['qualified_input_rejections']=sum(e is not None and 'controller_error' in e for e in value['inputs']['qualified'])
    return cases,value


def export(directory):
    _,value=plan();directory.mkdir(parents=True,exist_ok=False)
    write(directory/'requests.json',dict(protocol=protocol.PROTOCOL,inputs=value.pop('inputs')))
    value['requests_sha256']=runtime.sha(directory/'requests.json');write(directory/'manifest.json',value)
    return value


def read_inputs(path):
    if path.stat().st_size>8_000_000:raise ValueError('bounded request file required')
    def pairs(items):
        result={}
        for key,value in items:
            if key in result:raise ValueError('duplicate request key')
            result[key]=value
        return result
    def constant(_):raise ValueError('nonfinite request JSON')
    value=json.loads(path.read_text(),object_pairs_hook=pairs,parse_constant=constant)
    if set(value)!={'protocol','inputs'} or value['protocol']!=protocol.PROTOCOL or set(value['inputs'])!=set(protocol.WORKLOADS):raise ValueError('request bundle differs')
    for name,entries in value['inputs'].items():
        if len(entries)!=51:raise ValueError('all 51 development opportunities required')
        for entry in entries:
            if entry is None:
                if name=='qualified':raise ValueError('general workload must attempt every source')
                continue
            if set(entry)=={'controller_error'}:continue
            if set(entry)!={'system','prompt','schema','max_tokens'} or not isinstance(entry['schema'],dict) or type(entry['max_tokens']) is not int or not 1<=entry['max_tokens']<=1024:raise ValueError('nonpublic or invalid inference fields')
            if name!='native_micro':protocol.raw_prompt(entry['system'],entry['prompt'])
    return value['inputs']


def engine_source(directory,lock_sha):
    """Only a verified, completed Ollama cell may supply launch arguments for direct execution."""
    manifest=json.loads((directory/'manifest.json').read_text())
    if manifest['status']!='complete' or manifest['backend']!='ollama' or manifest['lock_sha256']!=lock_sha or manifest['code_sha256']!=code():raise ValueError('completed matching Ollama reference required')
    for name,value in manifest['artifacts'].items():
        if runtime.sha(directory/name)!=value:raise ValueError('reference artifact changed')
    return json.loads((directory/'engine.json').read_text())


async def run(args):
    if dict(backend=args.backend,workload=args.workload) not in protocol.CELLS:raise ValueError('unknown planned cell')
    inputs=read_inputs(args.requests)
    if runtime.sha(args.requests)!=args.reviewed_requests_sha256 or runtime.sha(args.lock)!=args.reviewed_lock_sha256:raise ValueError('reviewed inputs differ')
    lock=json.loads(args.lock.read_text());reference=None
    if args.backend=='llama_cpp':
        if args.engine_from is None:raise ValueError('prior Ollama engine reference required')
        reference=engine_source(args.engine_from,args.reviewed_lock_sha256)
    args.output.mkdir(parents=True,exist_ok=False)
    frozen=code();write(args.output/'lock.json',lock);shutil.copyfile(args.requests,args.output/'requests.json')
    for name in FILES:
        target=args.output/'source'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/name,target)
    manifest=dict(protocol=protocol.PROTOCOL,source='measured',backend=args.backend,workload=args.workload,
        lock_sha256=args.reviewed_lock_sha256,requests_sha256=args.reviewed_requests_sha256,code_sha256=frozen,
        started_at=datetime.now(timezone.utc).isoformat(),status='running',rows=0,cleanup_verified=False)
    backend=None;write(args.output/'initial.json',manifest)
    try:
        with (args.output/'server.stderr.log').open('x') as stderr,(args.output/'native.jsonl').open('x'),(args.output/'responses.jsonl').open('x') as stream:
            backend=runtime.Backend(args.backend,lock,args.output/'native.jsonl',stderr,reference)
            await backend.open();write(args.output/'engine.json',backend.engine);write(args.output/'properties.json',backend.properties)
            manifest['load_ms']=backend.load_ms;backend.phase='warmup'
            warm=dict(system='Return only {"ready":true}.',prompt='{"message":"Return ready=true."}',schema=dict(type='object',properties={'ready':dict(type='boolean')},required=['ready'],additionalProperties=False),max_tokens=32)
            async with asyncio.timeout(60):ready=await backend.generate(warm,'native_micro' if args.workload=='native_micro' else 'matched_micro')
            calibration=json.loads(ready['text']) if ready['status']=='ok' else None
            if calibration!={'ready':True} or type(calibration.get('ready')) is not bool:raise ValueError('warmup failed')
            write(args.output/'warmup.json',ready);backend.phase='cases'
            for index,entry in enumerate(inputs[args.workload]):
                started=perf_counter();stop=False;backend.peak_rss=0
                if entry is None:result=dict(status='abstained',text=None)
                elif 'controller_error' in entry:result=dict(status='controller_rejected',text=None,error=entry['controller_error'])
                else:
                    try:
                        async with asyncio.timeout(60):result=await backend.generate(entry,args.workload)
                    except asyncio.CancelledError:raise
                    except Exception as exc:
                        result=dict(status='operational_failure',text=None,error=dict(type=type(exc).__name__,message=str(exc)[:400]))
                        # No retry. Continue only after observing the engine's slots idle.
                        if isinstance(exc,MemoryError):stop=True
                        else:
                            recovery_started=perf_counter()
                            try:
                                async with asyncio.timeout(5):
                                    while True:
                                        slots=await backend.request('/slots',base=backend.engine_base,guard=False)
                                        # Native slots is an array; see request's explicit array support.
                                        if isinstance(slots,list) and slots and all(s.get('is_processing') is False for s in slots):break
                                        await asyncio.sleep(.1)
                            except Exception as recovery:result['recovery_error']=type(recovery).__name__;stop=True
                            result['recovery_ms']=(perf_counter()-recovery_started)*1000
                row=dict(index=index,entry=entry,result=result,wall_ms=(perf_counter()-started)*1000,peak_rss_bytes=backend.peak_rss)
                stream.write(json.dumps(row,allow_nan=False)+'\n');stream.flush();manifest['rows']+=1
                print(f"BACKEND {args.backend} {args.workload} {index+1}/51 {result['status']} {row['wall_ms']:.1f} ms",flush=True)
                if stop:raise RuntimeError('cell stopped after pressure or unverified recovery; no predictions retried')
        manifest['status']='complete'
    except BaseException as exc:
        manifest['status']='interrupted' if isinstance(exc,asyncio.CancelledError) else 'failed';manifest['error']=str(exc)[:500];raise
    finally:
        if backend is not None:
            try:await asyncio.shield(backend.close());manifest['cleanup_verified']=True
            except BaseException as exc:manifest['cleanup_error']=str(exc)[:500];manifest['status']='failed'
        manifest['finished_at']=datetime.now(timezone.utc).isoformat()
        manifest['peak_rss_bytes']=None if backend is None else backend.peak_rss
        manifest['artifacts']={str(path.relative_to(args.output)):runtime.sha(path) for path in args.output.rglob('*') if path.is_file()}
        write(args.output/'manifest.json',manifest)
    if frozen!=code():raise ValueError('source changed during execution')
    return manifest


def analyze(bundle,directory):
    cases,value=plan();inputs=value.pop('inputs');frozen=json.loads((bundle/'manifest.json').read_text())
    if {k:v for k,v in frozen.items() if k!='requests_sha256'}!=value or runtime.sha(bundle/'requests.json')!=frozen['requests_sha256'] or read_inputs(bundle/'requests.json')!=inputs:raise ValueError('frozen controller design changed')
    manifest=json.loads((directory/'manifest.json').read_text())
    if manifest['protocol']!=protocol.PROTOCOL or manifest['status'] not in ('complete','failed','interrupted') or manifest['code_sha256']!=value['code_sha256'] or manifest['requests_sha256']!=frozen['requests_sha256']:raise ValueError('native final identity differs')
    for name,checksum in manifest['artifacts'].items():
        target=directory/name
        if target.is_symlink() or not target.resolve().is_relative_to(directory.resolve()) or runtime.sha(target)!=checksum:raise ValueError('native artifact changed')
    if runtime.sha(directory/'lock.json')!=manifest['lock_sha256'] or runtime.sha(directory/'requests.json')!=manifest['requests_sha256']:raise ValueError('runtime input identity differs')
    required={'lock.json','requests.json','native.jsonl','server.stderr.log'}|{'source/'+name for name in FILES}
    if not required<=set(manifest['artifacts']):raise ValueError('source/evidence inventory incomplete')
    for name,checksum in value['code_sha256'].items():
        if runtime.sha(directory/'source'/name)!=checksum:raise ValueError('archived source changed')
    path=directory/'responses.jsonl';rows=[json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
    if len(rows)!=manifest['rows'] or len(rows)>51 or manifest['status']=='complete' and (len(rows)!=51 or not manifest['cleanup_verified']):raise ValueError('native completion count differs')
    workload=manifest['workload'];results=[]
    events=[json.loads(line) for line in (directory/'native.jsonl').read_text().splitlines()]
    generations,observed_tokens=audit_predictions(rows,events,manifest['backend'],workload)
    for index,case in enumerate(cases):
        row=rows[index] if index<len(rows) else None
        if row is not None:
            if row['index']!=index or row['entry']!=inputs[workload][index] or any(type(row[k]) not in (int,float) or not math.isfinite(row[k]) or row[k]<0 for k in ('wall_ms','peak_rss_bytes')):raise ValueError('native request/observation differs')
        result=dict(status='not_attempted',text=None) if row is None else row['result']
        started=perf_counter();outcome=protocol.evaluate(case,workload,result);validation_ms=(perf_counter()-started)*1000
        results.append(dict(id=case['id'],stratum=case['stratum'],**outcome,native_result=result,observed_token_sha256=observed_tokens.get(index),
            wall_ms=None if row is None else row['wall_ms'],validation_ms=validation_ms))
    return dict(protocol=protocol.PROTOCOL,status=manifest['status'],backend=manifest['backend'],workload=workload,source=manifest['source'],
        cases=51,model_attempts=generations,
        exact=sum(r['quality']['exact'] for r in results),claim_totals={k:sum(r['quality'][k] for r in results) for k in ('tp','fp','fn')},
        load_ms=manifest.get('load_ms'),cleanup_verified=manifest['cleanup_verified'],rows=results,selected_backend=None)



def audit_predictions(rows,events,backend,workload):
    """Bind scored replies to native HTTP evidence, including failed and input-limited work."""
    cases=[e for e in events if e.get('phase')=='cases'];cursor=0;generations=0;observed_tokens={}
    def take(path):
        nonlocal cursor
        while cursor<len(cases) and cases[cursor].get('url','').endswith('/slots'):cursor+=1
        if cursor>=len(cases) or not cases[cursor].get('url','').endswith(path):raise ValueError('native event sequence differs')
        value=cases[cursor];cursor+=1;return value
    def failed(row,event):
        if row['result']['status']!='operational_failure':raise ValueError('native failure not retained')
        if not event.get('error') and event.get('status_code',200)<400:
            try:protocol.reply(backend,event['response'],row['entry']['max_tokens'])
            except (ValueError,KeyError,TypeError):return
            reason=row['result'].get('error',{}).get('type')
            if not (reason=='MemoryError' or row['wall_ms']>=59999):raise ValueError('successful native reply replaced by failure')
    for row in rows:
        entry=row['entry'];result=row['result']
        if entry is None:
            if result['status']!='abstained':raise ValueError('router abstention changed')
            continue
        if 'controller_error' in entry:
            if result['status']!='controller_rejected':raise ValueError('controller rejection changed')
            continue
        tokens=None
        if workload!='native_micro':
            token_event=take('/tokenize')
            if token_event['request']!=dict(content=protocol.raw_prompt(entry['system'],entry['prompt']),add_special=True):raise ValueError('native tokenizer input differs')
            if token_event.get('error') or token_event.get('status_code',200)>=400:
                if result['status']!='operational_failure':raise ValueError('tokenizer error hidden')
                continue
            tokens=token_event['response'].get('tokens')
            try:protocol.token_check(tokens)
            except ValueError:
                if result['status']!='operational_failure':raise ValueError('token framing error hidden')
                continue
            observed_tokens[row['index']]=digest(tokens)
            if result['status']!='operational_failure' and (result.get('token_sha256')!=digest(tokens) or result.get('input_tokens')!=len(tokens)):raise ValueError('observed token identity differs')
            if len(tokens)+entry['max_tokens']>8192:
                if result['status']!='input_limit':raise ValueError('context-budget rejection changed')
                continue
        event=take('/api/generate' if backend=='ollama' else '/completion');generations+=1
        if event['request']!=protocol.payload(backend,workload,entry,tokens):raise ValueError('native generation options/prompt/schema differ')
        if event.get('error') or event.get('status_code',200)>=400:failed(row,event);continue
        try:expected=protocol.reply(backend,event['response'],entry['max_tokens'])
        except (ValueError,KeyError,TypeError):
            if result['status']!='operational_failure':raise ValueError('malformed native reply hidden')
            continue
        if result['status']=='operational_failure':failed(row,event)
        elif any(result.get(k)!=v for k,v in expected.items()):raise ValueError('scored text/counters differ from native response')
    while cursor<len(cases) and cases[cursor].get('url','').endswith('/slots'):cursor+=1
    if cursor!=len(cases):raise ValueError('unaccounted native prediction/event')
    return generations,observed_tokens


def compare(bundle,a,b):
    reports=[analyze(bundle,path) for path in (a,b)];manifests=[json.loads((path/'manifest.json').read_text()) for path in (a,b)]
    if {r['backend'] for r in reports}!={'ollama','llama_cpp'} or reports[0]['workload']!=reports[1]['workload'] or reports[0]['workload']=='native_micro':raise ValueError('two backends, same raw workload required')
    if any(m['source']!='measured' or m['status']!='complete' or not m['cleanup_verified'] for m in manifests) or manifests[0]['lock_sha256']!=manifests[1]['lock_sha256']:raise ValueError('completed matched runtime cells required')
    engines=[json.loads((path/'engine.json').read_text()) for path in (a,b)]
    def normalized(engine):
        argv=list(engine['argv']);argv[argv.index('--port')+1]='PORT';return dict(argv=argv,affinity=engine['affinity'])
    if normalized(engines[0])!=normalized(engines[1]):raise ValueError('engine arguments/affinity differ beyond private port')
    pairs=[]
    for left,right in zip(reports[0]['rows'],reports[1]['rows']):
        aa,bb=left['observed_token_sha256'],right['observed_token_sha256']
        if aa is not None and bb is not None and aa!=bb:raise ValueError('actual raw token sequence differs')
        pairs.append(dict(id=left['id'],left_exact=left['quality']['exact'],right_exact=right['quality']['exact'],
            left_wall_ms=left['wall_ms'],right_wall_ms=right['wall_ms'],token_parity=aa is not None and aa==bb))
    return dict(reports=reports,paired=pairs,selected_backend=None,
        note='One development pass; exact paired token sequences and engine arguments checked. Cache counters remain native, and semantic quality is scored separately. No production migration selected.')


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__);group=parser.add_mutually_exclusive_group()
    group.add_argument('--export',type=Path);group.add_argument('--inspect',action='store_true');group.add_argument('--execute',action='store_true');group.add_argument('--analyze',type=Path);group.add_argument('--compare',type=Path,nargs=2)
    for name in ('requests','lock','output','gguf','server','engine-from','bundle'):parser.add_argument('--'+name,type=Path)
    parser.add_argument('--ollama-url',default='http://127.0.0.1:11434');parser.add_argument('--backend',choices=('ollama','llama_cpp'));parser.add_argument('--workload',choices=protocol.WORKLOADS)
    parser.add_argument('--reviewed-requests-sha256');parser.add_argument('--reviewed-lock-sha256');args=parser.parse_args(argv)
    if args.export:
        value=export(args.export);print(f"BACKEND EXPORT OK: 51 cases; {value['routable_micro']} routable; five cells; {value['requests_sha256']}")
    elif args.inspect:
        if not all((args.gguf,args.server,args.output)):parser.error('inspection needs GGUF, server and fresh output')
        write(args.output,runtime.inspect(args.ollama_url,args.gguf,args.server));print('BACKEND INSPECTION OK: no allocation or prediction; on-load identity/token checks pending')
    elif args.execute:
        if not all((args.requests,args.lock,args.output,args.backend,args.workload,args.reviewed_requests_sha256,args.reviewed_lock_sha256)):parser.error('execution needs inputs, backend/workload, fresh output and reviewed hashes')
        result=asyncio.run(run(args));print('BACKEND CELL FINISHED:',result['status'])
    elif args.analyze or args.compare:
        if args.bundle is None:parser.error('matching controller --bundle required')
        result=compare(args.bundle,*args.compare) if args.compare else analyze(args.bundle,args.analyze)
        if args.output:write(args.output,result)
        if args.compare:print('BACKEND COMPARISON OK: per-case token parity reported; no backend selected')
        else:print(f"BACKEND REPLAY: {result['backend']} {result['workload']} {result['exact']}/51 exact; {result['status']}")
    else:
        _,value=plan();print(f"BACKEND PLAN OK: 51 cases; {value['routable_micro']} routable microtasks; 5 cells; at most 129 predictions; offline only")
        print('Qualified controller input rejections:',value['qualified_input_rejections'])


if __name__=='__main__':main()
