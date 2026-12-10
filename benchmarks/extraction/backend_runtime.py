"""Inspect local artifacts, borrow one idle Ollama allocation, or own its matching server directly."""
import asyncio
import hashlib
import json
import os
from pathlib import Path
import platform
import socket
import shutil
import subprocess
from time import perf_counter

import httpx
from benchmarks.extraction import backend_protocol as protocol
from benchmarks.extraction.comparison_client import show_identity
from src.storage.claim_store import digest

RSS_LIMIT=int(4.5*1024**3)


def sha(path):
    value=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):value.update(block)
    return value.hexdigest()


def hardware():
    """Portable CPU/RAM identity; execution requires the worker's optional psutil profile."""
    import psutil
    affinity=psutil.Process().cpu_affinity() if hasattr(psutil.Process(),'cpu_affinity') else None
    return dict(hostname=platform.node(),platform=platform.platform(),python=platform.python_version(),
        total_ram_bytes=psutil.virtual_memory().total,logical_cpus=psutil.cpu_count(),affinity=affinity)


def inspect(ollama_url,gguf,server):
    """No allocation or inference: hash the exact weight and binaries, read local API metadata."""
    import psutil
    url=httpx.URL(ollama_url)
    if url.scheme!='http' or url.host not in ('127.0.0.1','localhost','::1') or url.userinfo:raise ValueError('worker-local unauthenticated HTTP required')
    gguf=Path(gguf).resolve();server=Path(server).resolve()
    with httpx.Client(base_url=ollama_url,timeout=10,trust_env=False) as client:
        def get(path,payload=None):
            response=client.get(path) if payload is None else client.post(path,json=payload)
            response.raise_for_status();return response.json()
        version=get('/api/version')['version'];inventory=get('/api/tags')['models']
        selected=next(m for m in inventory if m['name']==protocol.MODEL)
        show=get('/api/show',dict(model=protocol.MODEL,verbose=False));resident=get('/api/ps')
    if version!=protocol.OLLAMA_VERSION or selected['digest']!=protocol.TAG_SHA256:raise ValueError('frozen Ollama version/model tag differs')
    if show.get('remote_host') or show.get('remote_model') or selected.get('remote_host') or show['details']['quantization_level']!='Q4_K_M' or 'thinking' in show.get('capabilities',[]):raise ValueError('local nonthinking Q4_K_M model required')
    if not show.get('template') or show.get('parameters') not in (None,''):raise ValueError('unexpected native template/default parameters')
    with gguf.open('rb') as stream:magic=stream.read(4)
    if magic!=b'GGUF' or sha(gguf)!=protocol.GGUF_SHA256:raise ValueError('exact installed GGUF required')
    libs={str(p.resolve()):sha(p.resolve()) for p in sorted(server.parent.glob('*.so*')) if p.is_file()}
    build=subprocess.run([str(server),'--version'],capture_output=True,text=True,check=True)
    server_version=(build.stdout+build.stderr).strip()
    if not server_version:raise ValueError('server build identity unavailable')
    ollama_binary=shutil.which('ollama')
    if ollama_binary is None:raise ValueError('installed Ollama executable unavailable')
    identity=hardware()
    if (identity['logical_cpus'] or 0)<4 or identity['affinity'] is not None and len(identity['affinity'])<4:raise ValueError('four worker CPUs required')
    return dict(protocol=protocol.PROTOCOL,ollama_url=str(url).rstrip('/'),ollama_version=version,
        model=protocol.MODEL,tag_sha256=selected['digest'],show=show_identity(show),
        ollama_binary=dict(path=str(Path(ollama_binary).resolve()),sha256=sha(ollama_binary)),
        gguf=dict(path=str(gguf),sha256=sha(gguf),size=gguf.stat().st_size),
        server=dict(path=str(server),sha256=sha(server),version=server_version,libraries_sha256=libs),
        hardware=identity,snapshot=dict(available_ram_bytes=psutil.virtual_memory().available,swap_used_bytes=psutil.swap_memory().used,resident_models=resident['models']),
        load_inspection_pending=True)


def verify_lock(lock):
    """Recheck static files/runtime identity, with live readiness independent of the saved free-RAM snapshot."""
    import psutil
    if lock['protocol']!=protocol.PROTOCOL or lock['model']!=protocol.MODEL or lock['tag_sha256']!=protocol.TAG_SHA256 or lock['ollama_version']!=protocol.OLLAMA_VERSION:raise ValueError('wrong runtime lock')
    if sha(lock['ollama_binary']['path'])!=lock['ollama_binary']['sha256']:raise ValueError('Ollama executable changed')
    if hardware()!=lock['hardware']:raise ValueError('worker hardware identity changed')
    if sha(lock['gguf']['path'])!=protocol.GGUF_SHA256 or sha(lock['server']['path'])!=lock['server']['sha256']:raise ValueError('model/server changed')
    for path,value in lock['server']['libraries_sha256'].items():
        if sha(path)!=value:raise ValueError('installed engine library changed')
    if psutil.virtual_memory().available<int(5.5*1024**3) or psutil.swap_memory().used:raise ValueError('dedicated idle RAM/swap readiness failed')


def flag(argv,name):
    if argv.count(name)!=1 or argv.index(name)+1>=len(argv):raise ValueError('missing/duplicate engine argument: '+name)
    return argv[argv.index(name)+1]


def check_engine(engine,lock):
    """Fail before prediction if Ollama is not using the expected directly runnable CPU engine."""
    argv=engine['argv']
    if Path(argv[0]).resolve()!=Path(lock['server']['path']) or sha(argv[0])!=lock['server']['sha256']:raise ValueError('actual engine binary differs')
    if Path(flag(argv,'--model')).resolve()!=Path(lock['gguf']['path']) or sha(flag(argv,'--model'))!=protocol.GGUF_SHA256:raise ValueError('actual engine weight differs')
    required={'--host':'127.0.0.1','-t':'4','-ngl':'0','-b':'512','-ub':'512'}
    if any(flag(argv,k)!=v for k,v in required.items()) or '--offline' not in argv:raise ValueError('CPU/offline/batch configuration differs')
    parallel=int(flag(argv,'-np'))
    if not 1<=parallel<=16 or int(flag(argv,'-c'))!=8192*parallel:raise ValueError('per-slot context differs')
    if any(x in argv for x in ('--lora','--mmproj','--spec-draft-model','--model-draft')):raise ValueError('adapters/projectors/drafts excluded')
    if engine['affinity']!=lock['hardware']['affinity']:raise ValueError('engine CPU affinity differs')


class Backend:
    """One serial cell, native HTTP audit and sampled resource policy; no global service changes."""
    def __init__(self,backend,lock,audit,stderr,reference=None):
        self.backend=backend;self.lock=lock;self.audit=audit;self.stderr=stderr;self.reference=reference
        self.client=httpx.AsyncClient(timeout=10,trust_env=False)
        self.base=lock['ollama_url'];self.engine_base=None;self.pid=None;self.process=None;self.allocated=False
        self.phase='metadata';self.peak_rss=0;self.engine=None

    def log(self,value):
        with self.audit.open('a',encoding='utf-8') as stream:stream.write(json.dumps(value,ensure_ascii=False,allow_nan=False)+'\n')

    def find_engine(self):
        import psutil
        candidates=[]
        for process in psutil.process_iter(['pid','cmdline']):
            argv=process.info['cmdline'] or []
            try:
                if argv and Path(argv[0]).resolve()==Path(self.lock['server']['path']) and '--model' in argv and Path(flag(argv,'--model')).resolve()==Path(self.lock['gguf']['path']):candidates.append(process)
            except (OSError,ValueError):pass
        if len(candidates)>1:raise ValueError('concurrent matching model engines; dedicated worker required')
        return candidates[0] if candidates else None

    def sample(self):
        import psutil
        if self.pid is None and self.allocated:
            process=self.find_engine()
            if process is not None:self.pid=process.pid
        if self.pid is not None:
            try:
                process=psutil.Process(self.pid);rss=sum(p.memory_info().rss for p in [process]+process.children(recursive=True))
                self.peak_rss=max(self.peak_rss,rss)
                if rss>RSS_LIMIT:raise MemoryError('sampled engine RSS exceeds 4.5 GiB')
            except psutil.NoSuchProcess:pass
        if psutil.virtual_memory().available<512*1024**2:raise MemoryError('system available-memory reserve exhausted')

    async def request(self,path,body=None,*,base=None,timeout=10,guard=True):
        """Cancel the HTTP request on deadline/pressure; preserve complete native responses and errors."""
        target=(base or self.base)+path;started=perf_counter();task=None
        record=dict(phase=self.phase,url=target,request=body)
        try:
            task=asyncio.create_task(self.client.request('GET' if body is None else 'POST',target,json=body,timeout=timeout))
            async with asyncio.timeout(timeout):
                while not task.done():
                    if guard:self.sample()
                    await asyncio.wait([task],timeout=.05)
                response=await task
            if len(response.content)>2_000_000:raise ValueError('native response limit')
            try:value=response.json()
            except ValueError:value=dict(unparsed_body=response.text)
            record.update(response=value,status_code=response.status_code)
            response.raise_for_status()
            if not isinstance(value,dict) and not (path=='/slots' and isinstance(value,list)):raise ValueError('native object required')
            return value
        except BaseException as exc:
            record['error']=dict(type=type(exc).__name__,message=str(exc)[:400]);raise
        finally:
            if task is not None and not task.done():
                task.cancel()
                try:await task
                except BaseException:pass
            record['wall_ms']=(perf_counter()-started)*1000;self.log(record)

    async def idle(self):
        if (await self.request('/api/ps',base=self.lock['ollama_url'],guard=False)).get('models')!=[]:raise ValueError('Ollama worker is not idle; no eviction allowed')

    async def open(self):
        import psutil
        verify_lock(self.lock);await self.idle();self.phase='load';started=perf_counter()
        if self.backend=='ollama':
            show=await self.request('/api/show',dict(model=protocol.MODEL,verbose=False))
            version=await self.request('/api/version')
            tags=await self.request('/api/tags')
            selected=next(m for m in tags['models'] if m['name']==protocol.MODEL)
            if show_identity(show)!=self.lock['show'] or version.get('version')!=protocol.OLLAMA_VERSION or selected['digest']!=protocol.TAG_SHA256:raise ValueError('native metadata changed')
            self.allocated=True
            await self.request('/api/generate',dict(model=protocol.MODEL,prompt='',stream=False,keep_alive='5m',options=dict(num_ctx=8192,num_thread=4,num_gpu=0,num_batch=512),shift=False,truncate=False),timeout=120)
            allocation=(await self.request('/api/ps'))['models']
            if len(allocation)!=1 or allocation[0].get('name')!=protocol.MODEL or allocation[0].get('digest')!=protocol.TAG_SHA256 or allocation[0].get('context_length')!=8192 or allocation[0].get('size_vram')!=0:raise ValueError('resident artifact/GPU/context mismatch')
            process=self.find_engine()
            if process is None:raise ValueError('expected llama-server child not observable; do not assume engine parity')
            self.pid=process.pid;self.engine=dict(argv=process.cmdline(),affinity=process.cpu_affinity())
            parent=process.parent()
            if parent is None or sha(parent.cmdline()[0])!=self.lock['ollama_binary']['sha256']:raise ValueError('actual Ollama parent binary differs')
            self.engine['ollama_parent_sha256']=self.lock['ollama_binary']['sha256']
            check_engine(self.engine,self.lock)
            self.engine_base='http://127.0.0.1:'+flag(self.engine['argv'],'--port')
        else:
            if not self.reference:raise ValueError('verified Ollama engine reference required')
            check_engine(self.reference,self.lock)
            argv=list(self.reference['argv'])
            with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
            argv[argv.index('--port')+1]=str(port)
            self.process=subprocess.Popen(argv,stdout=self.stderr,stderr=self.stderr)
            self.pid=self.process.pid;self.base=self.engine_base=f'http://127.0.0.1:{port}'
            while True:
                if self.process.poll() is not None:raise RuntimeError('owned llama-server exited during load')
                if perf_counter()-started>120:raise TimeoutError('server readiness deadline')
                try:
                    value=await self.request('/health',timeout=2)
                    if value.get('status')=='ok':break
                except (httpx.HTTPError,OSError):await asyncio.sleep(.1)
            process=psutil.Process(self.pid);self.engine=dict(argv=process.cmdline(),affinity=process.cpu_affinity())
            check_engine(self.engine,self.lock)
        self.load_ms=(perf_counter()-started)*1000
        self.properties=await self.request('/props',base=self.engine_base)
        # No measured generation may start unless the tokenizer recognizes the complete frame exactly once.
        calibration=protocol.raw_prompt('Calibration.','Ready.')
        tokens=await self.tokens(calibration);protocol.token_check(tokens)
        return self

    async def tokens(self,prompt):
        result=await self.request('/tokenize',dict(content=prompt,add_special=True),base=self.engine_base)
        tokens=result.get('tokens');protocol.token_check(tokens)
        return tokens

    async def generate(self,entry,workload):
        started=perf_counter();tokens=None;audit_ms=0
        if workload!='native_micro':
            before=perf_counter();tokens=await self.tokens(protocol.raw_prompt(entry['system'],entry['prompt']));audit_ms=(perf_counter()-before)*1000
            if len(tokens)+entry['max_tokens']>8192:return dict(status='input_limit',text=None,input_tokens=len(tokens),token_sha256=digest(tokens),tokenization_audit_ms=audit_ms,wall_ms=(perf_counter()-started)*1000)
        body=protocol.payload(self.backend,workload,entry,tokens);before=perf_counter()
        response=await self.request('/api/generate' if self.backend=='ollama' else '/completion',body,timeout=60)
        result=protocol.reply(self.backend,response,entry['max_tokens'])
        result.update(input_tokens=None if tokens is None else len(tokens),token_sha256=None if tokens is None else digest(tokens),
            tokenization_audit_ms=audit_ms,generation_http_ms=(perf_counter()-before)*1000,wall_ms=(perf_counter()-started)*1000)
        self.sample();return result

    async def close(self):
        self.phase='cleanup'
        try:
            if self.process is not None:
                import psutil
                if self.process.poll() is None:
                    for child in psutil.Process(self.process.pid).children(recursive=True):child.kill()
                    self.process.kill()
                self.process.wait(timeout=10)
                self.log(dict(phase='cleanup',owned_pid=self.process.pid,returncode=self.process.returncode))
            elif self.allocated:
                # Release only the model borrowed after an idle check; never stop the shared daemon.
                resident=(await self.request('/api/ps',guard=False)).get('models',[])
                if resident and any(m.get('name')!=protocol.MODEL for m in resident):raise ValueError('unexpected model residency; cleanup will not evict others')
                await self.request('/api/generate',dict(model=protocol.MODEL,prompt='',stream=False,keep_alive=0),timeout=30,guard=False)
                await self.idle()
        finally:await self.client.aclose()
