"""Prepare, run explicitly approved local encoder screens, and replay complete-claim scores."""
import argparse
from datetime import datetime, timezone
import json
import math
import statistics
from pathlib import Path
import queue
import subprocess
import sys
import threading
from time import perf_counter
from types import SimpleNamespace

from benchmarks.extraction import encoder_protocol as protocol
from benchmarks.extraction.corpus import digest as file_digest
from benchmarks.extraction.generalization_corpus import DIRECTORY, load, coverage
from benchmarks.extraction.qualified_runner import score
from src.extraction.claim_parser import read_json
from src.storage.claim_store import digest

ROOT=Path(__file__).resolve().parents[2]
ENCODER=Path(__file__).with_name('encoder')
PINNED=[Path(__file__).relative_to(ROOT).as_posix(),
    'benchmarks/extraction/encoder_protocol.py','benchmarks/extraction/encoder_worker.py',
    'benchmarks/extraction/encoder/checkpoint.json','benchmarks/extraction/encoder/requirements.txt',
    'benchmarks/extraction/generalization_corpus.py','benchmarks/extraction/qualified_runner.py',
    'src/models/claims.py','src/extraction/claim_parser.py','src/storage/claim_store.py']


def write(path, value):
    """Create new artifacts only; refuse to overwrite prior measurements."""
    with Path(path).open('x',encoding='utf-8') as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2,allow_nan=False);stream.write('\n')


def approval():
    """Bind explicit acceptance to reconciled data and review bytes, not draft status flags."""
    receipt=json.loads((DIRECTORY/'reviews/approval-001.json').read_text())
    if receipt['decision']!='Accepted' or receipt['live_inference_authorized'] is not False:
        raise ValueError('corpus approval differs')
    for name,sha in receipt['artifacts'].items():
        if file_digest(DIRECTORY/name)!=sha:raise ValueError('approved artifact changed: '+name)
    return receipt


def design():
    """Freeze code, corpus, control, checkpoint and public schema identities together."""
    approval();cases,manifest=load()
    return dict(protocol=protocol.PROTOCOL,corpus_sha256=digest(cases),
        approval_sha256=file_digest(DIRECTORY/'reviews/approval-001.json'),
        code_sha256={name:file_digest(ROOT/name) for name in PINNED},
        specification=protocol.specification(),checkpoint=json.loads((ENCODER/'checkpoint.json').read_text()),
        controls=manifest['controls'],cases=len(cases))


def export(directory):
    """Export label-free worker inputs and a separate controller-only design manifest."""
    frozen=design();cases,_=load();directory=Path(directory);directory.mkdir(parents=True,exist_ok=False)
    packets=[protocol.request(c['source'],c['focus']) for c in cases]
    write(directory/'requests.json',dict(protocol=protocol.PROTOCOL,requests=packets))
    frozen['requests_sha256']=file_digest(directory/'requests.json');write(directory/'manifest.json',frozen)
    return frozen


def read_requests(path):
    """Reject labels, extra fields, modifications and oversized input lists before model loading."""
    payload=read_json(Path(path).read_text(encoding='utf-8'))
    if set(payload)!={'protocol','requests'} or payload['protocol']!=protocol.PROTOCOL:
        raise ValueError('request bundle differs')
    requests=payload['requests']
    if not isinstance(requests,list) or len(requests)!=51:raise ValueError('expected all 51 development passages')
    for item in requests:
        if item!=protocol.request(item['message'],item['task_scope']):raise ValueError('nonpublic request fields')
    return requests


class Worker:
    """Own one subprocess, monitor sampled RSS, and kill it on timeout, pressure or cancellation."""
    def __init__(self,command,stderr):
        import psutil
        self.psutil=psutil;self.process=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
            stderr=stderr,text=True,encoding='utf-8',cwd=ROOT)
        self.lines=queue.Queue();self.peak=0
        self.reader=threading.Thread(target=self._read,daemon=True);self.reader.start()

    def _read(self):
        """Limit each native output line before parsing and signal EOF reliably."""
        try:
            while True:
                line=self.process.stdout.readline(65537)
                if not line:break
                self.lines.put(line)
                if len(line)>65536:break
        finally:self.lines.put(None)

    def receive(self,timeout):
        """Bound wall time and sample the owned process tree; sampled RSS is not a hard OS quota."""
        deadline=perf_counter()+timeout
        while True:
            remaining=deadline-perf_counter()
            if remaining<=0:raise TimeoutError('owned encoder exceeded deadline')
            try:
                parent=self.psutil.Process(self.process.pid)
                rss=sum(p.memory_info().rss for p in [parent]+parent.children(recursive=True) if p.is_running())
                self.peak=max(self.peak,rss)
                if rss>protocol.RSS_LIMIT:raise MemoryError('sampled encoder RSS budget exceeded')
                if self.psutil.virtual_memory().available<512*1024**2:raise MemoryError('system available memory below reserve')
            except self.psutil.NoSuchProcess:pass
            try:line=self.lines.get(timeout=min(.05,remaining))
            except queue.Empty:continue
            if line is None:raise RuntimeError('encoder exited; inspect worker.stderr.log')
            return read_json(line)

    def send(self,packet):
        """Only the parent writes the reviewed source-only request stream."""
        self.process.stdin.write(json.dumps(packet,allow_nan=False)+'\n');self.process.stdin.flush()

    def close(self):
        """Release only the subprocess created for this screen, including on interruption."""
        if self.process.poll() is None:
            try:
                for child in self.psutil.Process(self.process.pid).children(recursive=True):child.kill()
            except self.psutil.NoSuchProcess:pass
            self.process.kill()
        self.process.wait()
        self.process.stdin.close();self.process.stdout.close();self.reader.join(timeout=1)


def execute(args):
    """Explicit local execution gate; never installs, downloads, changes services or submits graph writes."""
    from benchmarks.extraction.encoder_worker import inspect,identity
    requests=read_requests(args.requests)
    if file_digest(args.requests)!=args.reviewed_requests_sha256 or file_digest(args.lock)!=args.reviewed_lock_sha256:
        raise ValueError('reviewed request/lock hash differs')
    lock=json.loads(args.lock.read_text());current=inspect(args.model_dir)
    if identity(lock)!=identity(current):raise ValueError('reviewed native identity differs')
    if current['snapshot']['available_ram_bytes']<protocol.RSS_LIMIT+1024**3:
        raise ValueError('insufficient available memory')
    args.output.mkdir(parents=True,exist_ok=False)
    metadata=dict(protocol=protocol.PROTOCOL,requests_sha256=file_digest(args.requests),lock=lock,
        source_sha256={n:file_digest(ROOT/n) for n in PINNED},
        started_at=datetime.now(timezone.utc).isoformat(),status='running',rows=0)
    write(args.output/'manifest.json',metadata)
    worker=None
    try:
        with (args.output/'worker.stderr.log').open('x') as stderr,(args.output/'responses.jsonl').open('x') as journal:
            startup=perf_counter()
            worker=Worker([sys.executable,'-m','benchmarks.extraction.encoder_worker','--model-dir',str(args.model_dir.resolve())],stderr)
            ready=worker.receive(300)
            metadata['startup_ms']=(perf_counter()-startup)*1000
            if ready!={'type':'ready','identity':identity(current)}:raise ValueError('worker startup identity differs')
            # Fixed non-corpus warmup, excluded from passage timing and scoring.
            warmup=protocol.request('Widget Copper is made of steel.')
            worker.send(warmup);answer=worker.receive(protocol.TIMEOUT_SECONDS)
            if answer.get('request')!=warmup or answer.get('type')!='result':raise ValueError('warmup protocol differs')
            write(args.output/'warmup.json',answer)
            for index,packet in enumerate(requests):
                worker.peak=0;started=perf_counter();worker.send(packet)
                try:
                    answer=worker.receive(protocol.TIMEOUT_SECONDS)
                    if answer.get('type')!='result' or answer.get('request')!=packet:raise ValueError('native response/request mismatch')
                except (TimeoutError,MemoryError,RuntimeError,ValueError) as exc:
                    answer=dict(type='failure',request=packet,result=dict(status='failure',raw=None),error=str(exc))
                row=dict(index=index,**answer,wall_ms=(perf_counter()-started)*1000,peak_rss_bytes=worker.peak)
                journal.write(json.dumps(row,allow_nan=False)+'\n');journal.flush();metadata['rows']+=1
                print(f"ENCODER {index+1}/51 {answer['result']['status']} {row['wall_ms']:.1f} ms",flush=True)
                if answer['type']=='failure':raise RuntimeError(answer['error'])
            metadata['status']='complete'
    except BaseException as exc:
        metadata['status']='interrupted' if isinstance(exc,KeyboardInterrupt) else 'failed'
        metadata['error']=str(exc)[:500];raise
    finally:
        if worker is not None:worker.close()
        metadata['finished_at']=datetime.now(timezone.utc).isoformat()
        metadata['responses_sha256']=file_digest(args.output/'responses.jsonl') if (args.output/'responses.jsonl').exists() else None
        write(args.output/'completion.json',metadata)


def analyze(bundle,native):
    """Replay canonical results, including all escalated/unattempted cases in the denominator."""
    frozen=json.loads((bundle/'manifest.json').read_text());expected=design()
    if {k:v for k,v in frozen.items() if k!='requests_sha256'}!=expected:raise ValueError('controller design changed')
    if file_digest(bundle/'requests.json')!=frozen['requests_sha256']:raise ValueError('exported requests changed')
    packets=read_requests(bundle/'requests.json');cases,_=load()
    if packets!=[protocol.request(c['source'],c['focus']) for c in cases]:raise ValueError('corpus/request alignment differs')
    manifest=json.loads((native/'completion.json').read_text())
    if manifest['requests_sha256']!=frozen['requests_sha256'] or manifest['source_sha256']!=expected['code_sha256']:
        raise ValueError('native request or software identity differs')
    lock=manifest['lock']
    if lock['model']!=expected['checkpoint']['model'] or lock['revision']!=expected['checkpoint']['revision'] or lock['specification_sha256']!=digest(protocol.specification()):
        raise ValueError('native model/schema differs')
    if file_digest(native/'responses.jsonl')!=manifest['responses_sha256']:raise ValueError('raw response journal changed')
    lines=(native/'responses.jsonl').read_text().splitlines()
    if len(lines)!=manifest['rows'] or len(lines)>len(cases):raise ValueError('native row count differs')
    if manifest['status'] not in ('complete','failed','interrupted') or manifest['status']=='complete' and len(lines)!=len(cases):
        raise ValueError('native completion status differs')
    rows=[]
    for index,case in enumerate(cases):
        row=read_json(lines[index]) if index<len(lines) else None
        if row is not None and (row['index']!=index or row['request']!=packets[index]):raise ValueError('native sequence differs')
        if row is not None:
            for key in ('wall_ms','peak_rss_bytes'):
                if type(row[key]) not in (int,float) or not math.isfinite(row[key]) or row[key]<0:
                    raise ValueError('invalid native observation')
            if row['type'] not in ('result','failure') or row['result']['status'] not in ('ok','input_limit','failure'):
                raise ValueError('invalid native result status')
        if row is not None and row['result']['status']=='ok':result=protocol.evaluate(row['result']['raw'],case)
        else:
            result=dict(status='not_attempted' if row is None else row['result']['status'],
                quality=score(case['expected'],SimpleNamespace(validation=None),case['source']),candidates=None)
        rows.append(dict(id=case['id'],stratum=case['stratum'],**result,
            wall_ms=None if row is None else row['wall_ms'],peak_rss_bytes=None if row is None else row['peak_rss_bytes']))
    groups={}
    for stratum in sorted({r['stratum'] for r in rows}):
        subset=[r for r in rows if r['stratum']==stratum]
        groups[stratum]=dict(cases=len(subset),valid=sum(r['status']=='valid' for r in subset),exact=sum(r['quality']['exact'] for r in subset))
    totals={k:sum(r['quality'][k] for r in rows) for k in ('tp','fp','fn')}
    deadlines={str(seconds):sum(r['quality']['exact'] and r['wall_ms'] is not None and r['wall_ms']<=seconds*1000 for r in rows) for seconds in (1,5,15,60)}
    times=sorted(r['wall_ms'] for r in rows if r['wall_ms'] is not None)
    latency=dict(mean_ms=statistics.mean(times) if times else None,p50_ms=statistics.median(times) if times else None,p95_ms=times[math.ceil(.95*len(times))-1] if times else None)
    return dict(protocol=protocol.PROTOCOL,semantic_totals=totals,worker_exact_within_seconds=deadlines,worker_latency=latency,
        startup_ms=manifest.get('startup_ms'),native_identity=lock,measurement_status=manifest['status'],cases=len(rows),
        exact=sum(r['quality']['exact'] for r in rows),valid=sum(r['status']=='valid' for r in rows),
        strata=groups,rows=rows,deterministic_control=coverage(),
        llama_control=dict(status='unmeasured-on-expanded-corpus',configuration=frozen['controls']),
        timing_note='Warmed local worker round trip; excludes LAN, installation and model startup. No hybrid speed claim.')


def main(argv=None):
    """Offline by default; native loading requires execute plus reviewed identity hashes."""
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group();group.add_argument('--export',type=Path);group.add_argument('--inspect',action='store_true');group.add_argument('--execute',action='store_true');group.add_argument('--analyze',type=Path,metavar='CONTROLLER_BUNDLE')
    parser.add_argument('--model-dir',type=Path);parser.add_argument('--output',type=Path);parser.add_argument('--requests',type=Path);parser.add_argument('--lock',type=Path);parser.add_argument('--reviewed-requests-sha256');parser.add_argument('--reviewed-lock-sha256');parser.add_argument('--native',type=Path)
    args=parser.parse_args(argv)
    if args.export:result=export(args.export);print(f"SOURCE-ONLY EXPORT OK: {result['cases']} cases; {result['requests_sha256']}")
    elif args.inspect:
        if not args.model_dir or not args.output:parser.error('--inspect requires --model-dir and --output')
        from benchmarks.extraction.encoder_worker import inspect
        write(args.output,inspect(args.model_dir));print('NATIVE IDENTITY WRITTEN; no model inference')
    elif args.execute:
        if not all((args.model_dir,args.output,args.requests,args.lock,args.reviewed_requests_sha256,args.reviewed_lock_sha256)):
            parser.error('--execute requires local model, output, requests, lock and both reviewed hashes')
        execute(args)
    elif args.analyze:
        if not args.native:parser.error('--analyze requires --native')
        result=analyze(args.analyze,args.native)
        if args.output:write(args.output,result)
        print(f"ENCODER REPLAY: {result['exact']}/{result['cases']} exact; {result['valid']} validated; {result['measurement_status']}")
    else:
        result=design();print(f"ENCODER PLAN OK: {result['cases']} accepted development cases; offline only")
        print('Native runtime, weights and inference remain a separate execution gate.')


if __name__=='__main__':main()
