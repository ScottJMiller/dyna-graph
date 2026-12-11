"""Plan, run one serial specialist cell, and replay source-bound extraction evidence."""
import argparse
import asyncio
from datetime import datetime,timezone
import json
import math
from pathlib import Path
import shutil
from time import perf_counter

from benchmarks.extraction import specialist_protocol as p,specialist_runtime as runtime
from benchmarks.extraction import backend_runtime as shared,backend_protocol as old
from benchmarks.extraction.generalization_corpus import load
from benchmarks.extraction.encoder_runner import approval,write
from src.storage.claim_store import digest

ROOT=Path(__file__).resolve().parents[2]


def code():
    """Freeze Python sources plus the public candidate registry, including imported helpers."""
    paths=[f for folder in ('src','benchmarks') for f in (ROOT/folder).rglob('*.py')]
    paths.append(ROOT/'benchmarks/extraction/specialist_models.json')
    return {str(f.relative_to(ROOT)):shared.sha(f) for f in sorted(paths)}


def plan():
    approval();cases,manifest=load()
    inputs={m['id']:dict(smokes=p.smoke_jobs(m['id']),cases=[p.job(c,m['id']) for c in cases]) for m in p.MODELS}
    return cases,dict(protocol=p.PROTOCOL,specification=p.specification(),cases=51,cases_sha256=digest(cases),
        controls=manifest['controls'],code_sha256=code(),inputs=inputs)


def export(directory):
    _,value=plan();directory.mkdir(parents=True,exist_ok=False)
    write(directory/'requests.json',dict(protocol=p.PROTOCOL,inputs=value.pop('inputs')))
    value['requests_sha256']=shared.sha(directory/'requests.json');write(directory/'manifest.json',value)
    return value


def read_inputs(path):
    if path.stat().st_size>12_000_000:raise ValueError('request limit')
    def pairs(items):
        value={}
        for k,v in items:
            if k in value:raise ValueError('duplicate request key')
            value[k]=v
        return value
    def constant(_):raise ValueError('nonfinite JSON')
    value=json.loads(path.read_text(),object_pairs_hook=pairs,parse_constant=constant)
    if set(value)!={'protocol','inputs'} or value['protocol']!=p.PROTOCOL or list(value['inputs'])!=[m['id'] for m in p.MODELS]:raise ValueError('candidate order differs')
    for identifier,group in value['inputs'].items():
        if set(group)!={'smokes','cases'} or len(group['cases'])!=51 or len(group['smokes'])!=2:raise ValueError('all opportunities required')
        for entry in group['cases']+group['smokes']:
            if set(entry)!={'prompt','schema','max_tokens','sampler'} or entry['sampler']!=p.sampler(identifier) or not isinstance(entry['prompt'],str) or not isinstance(entry['schema'],dict) or type(entry['max_tokens']) is not int or not 1<=entry['max_tokens']<=1024:raise ValueError('nonpublic or invalid request fields')
    return value['inputs']


async def attempt(backend,entry):
    """No prediction retry; continuation requires observed idle slots after failure."""
    started=perf_counter();fatal=False
    try:
        async with asyncio.timeout(p.DEADLINE):result=await backend.generate(entry)
    except asyncio.CancelledError:raise
    except Exception as exc:
        result=dict(status='operational_failure',text=None,error=dict(type=type(exc).__name__,message=str(exc)[:400]))
        if isinstance(exc,(MemoryError,ValueError)):fatal=True
        else:
            recovery=perf_counter()
            try:
                async with asyncio.timeout(5):
                    while True:
                        slots=await backend.request('/slots',guard=False)
                        if isinstance(slots,list) and slots and all(s.get('is_processing') is False for s in slots):break
                        await asyncio.sleep(.1)
            except Exception as exc:result['recovery_error']=type(exc).__name__;fatal=True
            result['recovery_ms']=(perf_counter()-recovery)*1000
    return dict(entry=entry,result=result,wall_ms=(perf_counter()-started)*1000,peak_rss_bytes=backend.peak_rss),fatal


async def run(args):
    """Allocate only after explicit reviewed hashes; keep a failed/interrupted manifest."""
    if shared.sha(args.requests)!=args.reviewed_requests_sha256 or shared.sha(args.lock)!=args.reviewed_lock_sha256:raise ValueError('reviewed input hash differs')
    inputs=read_inputs(args.requests)[args.candidate];lock=json.loads(args.lock.read_text());frozen=code()
    args.output.mkdir(parents=True,exist_ok=False)
    for path in (args.requests,args.lock):shutil.copyfile(path,args.output/('requests.json' if path==args.requests else 'lock.json'))
    for name in frozen:
        target=args.output/'source'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/name,target)
    manifest=dict(protocol=p.PROTOCOL,source='measured',candidate=args.candidate,status='running',rows=0,smoke_rows=0,
        cleanup_verified=False,requests_sha256=args.reviewed_requests_sha256,lock_sha256=args.reviewed_lock_sha256,
        code_sha256=frozen,started_at=datetime.now(timezone.utc).isoformat())
    write(args.output/'initial.json',manifest);(args.output/'native.jsonl').touch();backend=None
    try:
        with (args.output/'server.stderr.log').open('w') as stderr:
            backend=runtime.Specialist(args.candidate,lock,args.output/'native.jsonl',stderr)
            await backend.open();manifest['load_ms']=backend.load_ms;manifest['swap_baseline']=backend.swap_baseline
            write(args.output/'engine.json',backend.engine);write(args.output/'properties.json',backend.properties)
            backend.phase='warmup'
            warm=dict(prompt=p.frame(args.candidate,'Calibration word: ready.',dict(word='')),
                      schema=dict(type='object',properties=dict(word=dict(type='string')),required=['word'],additionalProperties=False),max_tokens=32,sampler=p.sampler(args.candidate))
            row,fatal=await attempt(backend,warm);write(args.output/'warmup.json',row)
            if fatal:raise RuntimeError('warmup resource/token compatibility failure')
            for phase,entries in inputs.items():
                backend.phase=phase
                with (args.output/(phase+'.jsonl')).open('w') as stream:
                    for index,entry in enumerate(entries):
                        backend.peak_rss=0;row,fatal=await attempt(backend,entry);row['index']=index
                        stream.write(json.dumps(row,ensure_ascii=False,allow_nan=False)+'\n');stream.flush()
                        manifest['rows' if phase=='cases' else 'smoke_rows']+=1
                        print(f"SPECIALIST {args.candidate} {phase} {index+1}/{len(entries)} {row['result']['status']} {row['wall_ms']:.1f} ms",flush=True)
                        if fatal:raise RuntimeError('cell stopped after pressure, token mismatch or unverified recovery')
        manifest['status']='complete'
    except BaseException as exc:
        manifest['status']='interrupted' if isinstance(exc,asyncio.CancelledError) else 'failed';manifest['error']=str(exc)[:500];raise
    finally:
        if backend is not None:
            try:await asyncio.shield(backend.close());manifest['cleanup_verified']=True
            except BaseException as exc:manifest['cleanup_error']=str(exc)[:500];manifest['status']='failed'
        manifest['finished_at']=datetime.now(timezone.utc).isoformat()
        manifest['artifacts']={str(f.relative_to(args.output)):shared.sha(f) for f in args.output.rglob('*') if f.is_file() and f.name!='manifest.json'}
        write(args.output/'manifest.json',manifest)
    if code()!=frozen:raise ValueError('source changed during cell')
    return manifest


def audit(rows,events):
    """Bind every scored outcome to tokenizer and native generation events."""
    cursor=0;attempts=0
    def take(path):
        nonlocal cursor
        while cursor<len(events) and events[cursor]['url'].endswith('/slots'):cursor+=1
        if cursor>=len(events) or not events[cursor]['url'].endswith(path):raise ValueError('native event order differs')
        event=events[cursor];cursor+=1;return event
    for row in rows:
        entry=row['entry'];result=row['result'];event=take('/tokenize')
        if event['request']!=dict(content=entry['prompt'],add_special=False):raise ValueError('tokenizer prompt differs')
        if event.get('error') or event.get('status_code',200)>=400:
            if result['status']!='operational_failure':raise ValueError('native failure hidden')
            continue
        tokens=event['response'].get('tokens')
        if not tokens or any(type(v) is not int or v<0 for v in tokens):raise ValueError('invalid token evidence')
        if len(tokens)+entry['max_tokens']>p.CONTEXT:
            if result['status']!='input_limit':raise ValueError('input rejection hidden')
            continue
        if result['status']!='operational_failure' and (result.get('input_tokens')!=len(tokens) or result.get('token_sha256')!=digest(tokens)):raise ValueError('token identity differs')
        event=take('/completion');attempts+=1
        if event['request']!=p.payload(entry,tokens):raise ValueError('native prompt/schema/options differ')
        if event.get('error') or event.get('status_code',200)>=400:
            if result['status']!='operational_failure':raise ValueError('native failure hidden')
            continue
        try:expected=old.reply('llama_cpp',event['response'],entry['max_tokens'])
        except (ValueError,KeyError,TypeError):
            if result['status']!='operational_failure':raise ValueError('malformed native reply hidden')
            continue
        if result['status']=='operational_failure':
            if result.get('error',{}).get('type')!='MemoryError' and row['wall_ms']<59999:raise ValueError('successful native reply replaced')
        elif any(result.get(k)!=v for k,v in expected.items()):raise ValueError('scored text/counters differ from native response')
    while cursor<len(events) and events[cursor]['url'].endswith('/slots'):cursor+=1
    if cursor!=len(events):raise ValueError('unaccounted native event')
    return attempts


def analyze(bundle,directory):
    """Replay against unchanged accepted labels; missing work stays in all denominators."""
    cases,value=plan();inputs=value.pop('inputs');frozen=json.loads((bundle/'manifest.json').read_text())
    if {k:v for k,v in frozen.items() if k!='requests_sha256'}!=value or shared.sha(bundle/'requests.json')!=frozen['requests_sha256'] or read_inputs(bundle/'requests.json')!=inputs:raise ValueError('frozen controller changed')
    manifest=json.loads((directory/'manifest.json').read_text());identifier=manifest['candidate']
    if manifest['protocol']!=p.PROTOCOL or manifest['code_sha256']!=value['code_sha256'] or manifest['requests_sha256']!=frozen['requests_sha256'] or manifest['status'] not in ('complete','failed','interrupted'):raise ValueError('cell identity differs')
    for name,checksum in manifest['artifacts'].items():
        target=directory/name
        if target.is_symlink() or not target.resolve().is_relative_to(directory.resolve()) or shared.sha(target)!=checksum:raise ValueError('native artifact changed')
    required={'requests.json','lock.json','native.jsonl','server.stderr.log'}|{'source/'+n for n in value['code_sha256']}
    if not required<=set(manifest['artifacts']):raise ValueError('missing source/native inventory')
    if shared.sha(directory/'lock.json')!=manifest['lock_sha256'] or shared.sha(directory/'requests.json')!=manifest['requests_sha256']:raise ValueError('native input hash differs')
    for name,checksum in value['code_sha256'].items():
        if shared.sha(directory/'source'/name)!=checksum:raise ValueError('archived code differs')
    events=[json.loads(line) for line in (directory/'native.jsonl').read_text().splitlines()]
    reports={};counts={}
    for phase,total in (('smokes',2),('cases',51)):
        path=directory/(phase+'.jsonl');rows=[json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
        if len(rows)!=manifest['smoke_rows' if phase=='smokes' else 'rows'] or len(rows)>total:raise ValueError('row count differs')
        if manifest['status']=='complete' and (len(rows)!=total or not manifest['cleanup_verified']):raise ValueError('false completion')
        counts[phase]=audit(rows,[e for e in events if e.get('phase')==phase])
        output=[]
        for index in range(total):
            row=rows[index] if index<len(rows) else None
            if row is not None:
                if row['index']!=index or row['entry']!=inputs[identifier][phase][index]:raise ValueError('source/request differs')
                if any(type(row[k]) not in (int,float) or not math.isfinite(row[k]) or row[k]<0 for k in ('wall_ms','peak_rss_bytes')):raise ValueError('invalid observation')
            result=dict(status='not_attempted',text=None) if row is None else row['result']
            before=perf_counter();outcome=p.evaluate(cases[index],result) if phase=='cases' else dict(exact=p.smoke_score(index,result))
            output.append(dict(index=index,**({'id':cases[index]['id'],'stratum':cases[index]['stratum']} if phase=='cases' else {}),
                **outcome,native_result=result,wall_ms=None if row is None else row['wall_ms'],
                peak_rss_bytes=None if row is None else row['peak_rss_bytes'],validation_ms=(perf_counter()-before)*1000))
        reports[phase]=output
    return dict(protocol=p.PROTOCOL,source=manifest['source'],candidate=identifier,status=manifest['status'],
        cleanup_verified=manifest['cleanup_verified'],cases=51,model_attempts=counts['cases'],smoke_attempts=counts['smokes'],
        smoke_exact=sum(r['exact'] for r in reports['smokes']),exact=sum(r['quality']['exact'] for r in reports['cases']),
        claim_totals={k:sum(r['quality'][k] for r in reports['cases']) for k in ('tp','fp','fn')},
        load_ms=manifest.get('load_ms'),reports=reports,selected_model=None)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__);group=parser.add_mutually_exclusive_group()
    group.add_argument('--export',type=Path);group.add_argument('--inspect',action='store_true');group.add_argument('--execute',action='store_true');group.add_argument('--analyze',type=Path)
    for name in ('requests','lock','output','downloaded','server','bundle'):parser.add_argument('--'+name,type=Path)
    parser.add_argument('--candidate',choices=[m['id'] for m in p.MODELS]);parser.add_argument('--ollama-url',default='http://127.0.0.1:11434')
    parser.add_argument('--reviewed-requests-sha256');parser.add_argument('--reviewed-lock-sha256');args=parser.parse_args(argv)
    if args.export:
        value=export(args.export);print('SPECIALIST EXPORT OK: 3 candidates; 51 cases each;',value['requests_sha256'])
    elif args.inspect:
        if not all((args.downloaded,args.server,args.output)):parser.error('inspection needs downloaded metadata, server and fresh output')
        write(args.output,runtime.inspect(args.downloaded,args.server,args.ollama_url));print('SPECIALIST INSPECTION OK: no allocation or prediction')
    elif args.execute:
        if not all((args.requests,args.lock,args.output,args.candidate,args.reviewed_requests_sha256,args.reviewed_lock_sha256)):parser.error('explicit candidate, inputs and reviewed hashes required')
        result=asyncio.run(run(args));print('SPECIALIST CELL FINISHED:',result['status'])
    elif args.analyze:
        if args.bundle is None:parser.error('matching --bundle required')
        result=analyze(args.bundle,args.analyze)
        if args.output:write(args.output,result)
        print(f"SPECIALIST REPLAY: {result['candidate']} {result['exact']}/51 exact; {result['smoke_exact']}/2 native smokes; {result['status']}")
    else:
        plan();print('SPECIALIST PLAN OK: 3 candidates; 51 cases each; 153 case predictions; offline only')


if __name__=='__main__':main()
