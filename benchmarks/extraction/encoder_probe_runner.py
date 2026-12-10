"""Plan-first bounded native diagnostics, explicit execution and hash-checked offline replay."""
import argparse
from datetime import datetime,timezone
import json
import math
from pathlib import Path
import statistics
import sys
from time import perf_counter

from benchmarks.extraction import encoder_probe as probe,encoder_runner as old
from benchmarks.extraction.encoder_worker import inspect,identity
from benchmarks.extraction.corpus import digest as sha
from src.extraction.claim_parser import read_json
from src.storage.claim_store import digest

ROOT=old.ROOT
PINNED=list(dict.fromkeys(old.PINNED+['benchmarks/extraction/encoder_probe.py','benchmarks/extraction/encoder_probe_worker.py','benchmarks/extraction/encoder_probe_runner.py','benchmarks/extraction/microtask_protocol.py']))


def code():return {name:sha(ROOT/name) for name in PINNED}


def design():
    old.approval();smokes,cases=probe.load()
    return dict(protocol=probe.PROTOCOL,specification=probe.spec(),fixture_sha256=sha(probe.FIXTURE),
        cases_sha256=digest(cases),code_sha256=code(),cases=15,model_requests=62,
        annotation_status='provisional-pre-run-diagnostic',checkpoint=json.loads((probe.FIXTURE.parent/'checkpoint.json').read_text()))


def export(directory):
    plan=design();directory.mkdir(parents=True,exist_ok=False)
    old.write(directory/'requests.json',dict(protocol=probe.PROTOCOL,requests=probe.requests()))
    plan['requests_sha256']=sha(directory/'requests.json');old.write(directory/'manifest.json',plan)
    return plan


def read_requests(path):
    value=read_json(path.read_text())
    if set(value)!={'protocol','requests'} or value['protocol']!=probe.PROTOCOL or not isinstance(value['requests'],list) or len(value['requests'])!=62:raise ValueError('fixed 62-request bundle required')
    for index,request in enumerate(value['requests']):
        if request!=probe.packet(request['message'],request['task']):raise ValueError('nonpublic request')
        expected=('native_entities','native_purchase')[index] if index<2 else probe.TASKS[(index-2)%4]
        if request['task']!=expected:raise ValueError('task order differs')
        if index>=2 and request['message']!=value['requests'][2+4*((index-2)//4)]['message']:raise ValueError('subtasks use different source')
    return value['requests']


def execute(args):
    requests=read_requests(args.requests)
    if sha(args.requests)!=args.reviewed_requests_sha256 or sha(args.lock)!=args.reviewed_lock_sha256:raise ValueError('reviewed hashes differ')
    lock=json.loads(args.lock.read_text());current=inspect(args.model_dir)
    if identity(lock)!=identity(current):raise ValueError('native identity differs')
    if current['snapshot']['available_ram_bytes']<int(5.5*1024**3):raise ValueError('insufficient readiness RAM')
    args.output.mkdir(parents=True,exist_ok=False)
    metadata=dict(protocol=probe.PROTOCOL,requests_sha256=sha(args.requests),code_sha256=code(),lock=lock,
        probe_spec_sha256=digest(probe.spec()),started_at=datetime.now(timezone.utc).isoformat(),status='running',rows=0)
    old.write(args.output/'manifest.json',metadata);worker=None
    try:
        with (args.output/'worker.stderr.log').open('x') as stderr,(args.output/'responses.jsonl').open('x') as journal,(args.output/'audit.jsonl').open('x') as audits:
            started=perf_counter();worker=old.Worker([sys.executable,'-m','benchmarks.extraction.encoder_probe_worker','--model-dir',str(args.model_dir.resolve())],stderr)
            ready=worker.receive(300);metadata['startup_ms']=(perf_counter()-started)*1000
            if ready!=dict(type='ready',identity=identity(current),probe_spec_sha256=digest(probe.spec())):raise ValueError('worker ready identity differs')
            warmup=probe.packet('Device Nova is made of brass.','equipment');worker.send(warmup);answer=worker.receive(60)
            if answer.get('request')!=warmup or answer.get('type')!='result':raise ValueError('warmup response differs')
            old.write(args.output/'warmup.json',answer)
            for index,request in enumerate(requests):
                if index<2 or (index-2)%4==0:deadline=perf_counter()+60
                started=perf_counter();worker.peak=0
                try:
                    worker.send(request);answer=worker.receive(min(60,max(0,deadline-perf_counter())))
                    if answer.get('type')!='result' or answer.get('request')!=request or answer['result']['status'] not in ('ok','input_limit'):raise ValueError('native response differs')
                except (TimeoutError,MemoryError,RuntimeError,ValueError) as exc:
                    answer=dict(type='failure',request=request,result=dict(status='failure',raw=None),error=str(exc))
                row=dict(index=index,**answer,wall_ms=(perf_counter()-started)*1000,peak_rss_bytes=worker.peak)
                journal.write(json.dumps(row,allow_nan=False)+'\n');journal.flush();metadata['rows']+=1
                print(f"SPAN {index+1}/62 {request['task']} {answer['result']['status']} {row['wall_ms']:.1f} ms",flush=True)
                if answer['type']=='failure':raise RuntimeError(answer['error'])
            # Token-only audit has no model forward pass and is excluded from measured calls.
            for index in range(2,len(requests),4):
                request=probe.packet(requests[index]['message'],'audit');worker.send(request);answer=worker.receive(60)
                if answer.get('request')!=request or answer.get('type')!='result' or answer['result']['status']!='audit':raise ValueError('audit response differs')
                audits.write(json.dumps(answer,allow_nan=False)+'\n');audits.flush()
            metadata['status']='complete'
    except BaseException as exc:
        metadata['status']='interrupted' if isinstance(exc,KeyboardInterrupt) else 'failed';metadata['error']=str(exc)[:500];raise
    finally:
        if worker is not None:worker.close()
        metadata['finished_at']=datetime.now(timezone.utc).isoformat()
        metadata['responses_sha256']=sha(args.output/'responses.jsonl')
        metadata['audit_sha256']=sha(args.output/'audit.jsonl')
        old.write(args.output/'completion.json',metadata)


def analyze(bundle,native):
    manifest=json.loads((bundle/'manifest.json').read_text());expected=design()
    if {k:v for k,v in manifest.items() if k!='requests_sha256'}!=expected:raise ValueError('frozen design changed')
    if sha(bundle/'requests.json')!=manifest['requests_sha256'] or read_requests(bundle/'requests.json')!=probe.requests():raise ValueError('source inputs changed')
    completion=json.loads((native/'completion.json').read_text())
    if completion['code_sha256']!=expected['code_sha256'] or completion['requests_sha256']!=manifest['requests_sha256'] or completion['probe_spec_sha256']!=digest(probe.spec()):raise ValueError('native identity differs')
    checkpoint=expected['checkpoint'];lock=completion['lock']
    if lock['model']!=checkpoint['model'] or lock['revision']!=checkpoint['revision'] or lock['files_sha256']['model.safetensors']!=checkpoint['files']['model.safetensors']['sha256']:raise ValueError('native model differs')
    for name in ('responses','audit'):
        if sha(native/(name+'.jsonl'))!=completion[name+'_sha256']:raise ValueError('raw artifact hash differs')
    rows=[read_json(line) for line in (native/'responses.jsonl').read_text().splitlines()]
    if len(rows)!=completion['rows'] or completion['status'] not in ('complete','failed','interrupted') or completion['status']=='complete' and len(rows)!=62:raise ValueError('completion count/status differs')
    for row in rows:
        if any(type(row[k]) not in (int,float) or not math.isfinite(row[k]) or row[k]<0 for k in ('wall_ms','peak_rss_bytes')):raise ValueError('invalid native observation')
    result=probe.evaluate(rows)
    audits=[read_json(line) for line in (native/'audit.jsonl').read_text().splitlines()]
    packets=probe.requests()
    if len(audits)>15 or completion['status']=='complete' and len(audits)!=15:raise ValueError('audit count differs')
    for i,row in enumerate(audits):
        if row['request']!=probe.packet(packets[2+4*i]['message'],'audit') or row['result']['status']!='audit':raise ValueError('audit identity differs')
        for value in row['result']['tokenization'].values():
            if set(value)!={'input_tokens','prefix_tokens','source_region_with_trailer_tokens'} or any(type(v) is not int or v<0 for v in value.values()) or value['input_tokens']!=value['prefix_tokens']+value['source_region_with_trailer_tokens']:raise ValueError('audit counters differ')
    times=[r['wall_ms'] for r in rows[2:] if r['result']['status']=='ok']
    result.update(measurement_status=completion['status'],native_calls=len(rows),startup_ms=completion.get('startup_ms'),
        peak_rss_bytes=max((r['peak_rss_bytes'] for r in rows),default=None),
        dev_call_latency_ms=dict(mean=statistics.mean(times),median=statistics.median(times),max=max(times)) if times else None,
        token_audits=audits,native_identity=lock)
    return result


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__);group=parser.add_mutually_exclusive_group()
    group.add_argument('--export',type=Path);group.add_argument('--execute',action='store_true');group.add_argument('--analyze',type=Path)
    for name in ('model-dir','requests','lock','output','native'):parser.add_argument('--'+name,type=Path)
    parser.add_argument('--reviewed-requests-sha256');parser.add_argument('--reviewed-lock-sha256');args=parser.parse_args(argv)
    if args.export:
        plan=export(args.export);print(f"SPAN PROBE EXPORTED: 15 development passages; 2 native smokes; 62 calls; {plan['requests_sha256']}")
    elif args.execute:
        if not all((args.model_dir,args.requests,args.lock,args.output,args.reviewed_requests_sha256,args.reviewed_lock_sha256)):parser.error('execution needs model, requests, lock, output and both reviewed hashes')
        execute(args)
    elif args.analyze:
        if not args.native:parser.error('--native required')
        result=analyze(args.analyze,args.native)
        if args.output:old.write(args.output,result)
        print(f"SPAN PROBE REPLAY: {sum(s['exact'] for s in result['smokes'])}/2 smoke checks; {result['complete_passages']}/15 complete passages; {result['measurement_status']}")
    else:design();print('SPAN PROBE PLAN OK: 15 development passages; 2 native smokes; 62 model calls; offline only')


if __name__=='__main__':main()
