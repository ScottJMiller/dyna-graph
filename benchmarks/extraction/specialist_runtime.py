"""Isolated direct-server cells using the existing installed engine and tokenizer files."""
import asyncio
import json
from pathlib import Path
import socket
import subprocess
from time import perf_counter

from benchmarks.extraction import backend_runtime as shared,backend_protocol as old
from benchmarks.extraction import specialist_protocol as p
from src.storage.claim_store import digest


def inspect(downloaded,server,ollama_url):
    """Hash already downloaded artifacts; no model allocation or inference."""
    server=Path(server).resolve()
    version=subprocess.run([str(server),'--version'],capture_output=True,text=True,check=True)
    records=json.loads(Path(downloaded).read_text());models={}
    for spec,record in zip(p.MODELS,records,strict=True):
        if any(record[k]!=spec[k] for k in ('repo','revision','original','original_revision','license')):raise ValueError('download identity differs')
        weight=Path(record['local_gguf']).resolve()
        if shared.sha(weight)!=spec['sha256'] or weight.stat().st_size!=spec['size']:raise ValueError('weight differs')
        with weight.open('rb') as stream:
            if stream.read(4)!=b'GGUF':raise ValueError('GGUF required')
        tokenizer=Path(record['tokenizer_path']).resolve()
        if any(shared.sha(tokenizer/name)!=value for name,value in record['tokenizer_sha256'].items()):raise ValueError('tokenizer differs')
        models[spec['id']]=dict(gguf=str(weight),tokenizer=str(tokenizer),tokenizer_sha256=record['tokenizer_sha256'])
    return dict(protocol=p.PROTOCOL,server=dict(path=str(server),sha256=shared.sha(server),version=(version.stdout+version.stderr).strip(),
                libraries_sha256={str(f.resolve()):shared.sha(f.resolve()) for f in sorted(server.parent.glob('*.so*')) if f.is_file()}),
                models=models,hardware=shared.hardware(),ollama_url=ollama_url)


def verify(lock,identifier):
    """Recheck file and live resource identity independently of previous measurements."""
    import psutil
    if lock['protocol']!=p.PROTOCOL or shared.hardware()!=lock['hardware']:raise ValueError('runtime identity differs')
    if shared.sha(lock['server']['path'])!=lock['server']['sha256']:raise ValueError('server changed')
    if any(shared.sha(path)!=value for path,value in lock['server']['libraries_sha256'].items()):raise ValueError('engine library changed')
    m=lock['models'][identifier];spec=p.candidate(identifier)
    if shared.sha(m['gguf'])!=spec['sha256']:raise ValueError('model changed')
    if any(shared.sha(Path(m['tokenizer'])/name)!=value for name,value in m['tokenizer_sha256'].items()):raise ValueError('tokenizer changed')
    swap=psutil.swap_memory()
    if psutil.virtual_memory().available<int(5.5*1024**3) or swap.used>1024**2:raise MemoryError('dedicated RAM/swap readiness failed')
    if (psutil.cpu_count() or 0)<4 or len(psutil.Process().cpu_affinity())<4:raise ValueError('four available CPUs required')
    return dict(used=swap.used,sin=swap.sin,sout=swap.sout)


class Specialist(shared.Backend):
    """Own one direct process; retain HTTP audit and bounded resource cancellation."""
    def __init__(self,identifier,lock,audit,stderr):
        super().__init__('llama_cpp',lock,audit,stderr)
        self.identifier=identifier

    async def open(self):
        import psutil
        from tokenizers import Tokenizer
        self.swap_baseline=verify(self.lock,self.identifier);await self.idle();self.phase='load';started=perf_counter()
        model=self.lock['models'][self.identifier]
        self.tokenizer=Tokenizer.from_file(str(Path(model['tokenizer'])/'tokenizer.json'))
        if p.candidate(self.identifier)['family']=='qwen':
            from jinja2.sandbox import ImmutableSandboxedEnvironment
            config=json.loads((Path(model['tokenizer'])/'tokenizer_config.json').read_text())
            raw=p.smoke_jobs(self.identifier)[0]['prompt']
            system,user=raw.split('<|im_start|>system\n',1)[1].split('<|im_end|>\n<|im_start|>user\n',1)
            user=user.split('<|im_end|>\n<|im_start|>assistant\n',1)[0]
            env=ImmutableSandboxedEnvironment(trim_blocks=True,lstrip_blocks=True)
            rendered=env.from_string(config['chat_template']).render(messages=[dict(role='system',content=system),dict(role='user',content=user)],add_generation_prompt=True,enable_thinking=False)
            if rendered!=raw:raise ValueError('Qwen nonthinking frame differs from pinned publisher template')
        with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
        argv=[self.lock['server']['path'],'--model',model['gguf'],'--host','127.0.0.1','--port',str(port),
              '--offline','-t','4','-ngl','0','-b','512','-ub','512','-np','1','-c',str(p.CONTEXT),'--slots']
        self.process=subprocess.Popen(argv,stdout=self.stderr,stderr=self.stderr)
        self.pid=self.process.pid;self.base=self.engine_base=f'http://127.0.0.1:{port}'
        while True:
            if self.process.poll() is not None:raise RuntimeError('owned server exited during load; see stderr')
            if perf_counter()-started>120:raise TimeoutError('server readiness deadline')
            try:
                value=await self.request('/health',timeout=2)
                if value.get('status')=='ok':break
            except (shared.httpx.HTTPError,OSError):await asyncio.sleep(.1)
        process=psutil.Process(self.pid);self.engine=dict(argv=process.cmdline(),affinity=process.cpu_affinity())
        if self.engine['argv']!=argv or self.engine['affinity']!=self.lock['hardware']['affinity']:raise ValueError('observed launch differs')
        self.properties=await self.request('/props');self.load_ms=(perf_counter()-started)*1000
        # This is a token-only compatibility gate, before any generated token.
        await self.tokens(p.smoke_jobs(self.identifier)[0]['prompt'])
        return self

    def sample(self):
        """Retain RSS/system reserves and reject swap traffic against the recorded idle baseline."""
        import psutil
        super().sample()
        swap=psutil.swap_memory()
        if swap.sin>self.swap_baseline['sin'] or swap.sout>self.swap_baseline['sout'] or swap.used>self.swap_baseline['used']+65536:
            raise MemoryError('swap traffic or growth during owned execution')

    async def tokens(self,prompt):
        expected=self.tokenizer.encode(prompt,add_special_tokens=True).ids
        native=await self.request('/tokenize',dict(content=prompt,add_special=False))
        tokens=native.get('tokens')
        if not expected or any(type(v) is not int for v in tokens or []) or tokens!=expected:
            raise ValueError('native token sequence differs from pinned original tokenizer')
        return tokens

    async def generate(self,entry,workload=None):
        started=perf_counter();tokens=await self.tokens(entry['prompt']);audit_ms=(perf_counter()-started)*1000
        if len(tokens)+entry['max_tokens']>p.CONTEXT:
            return dict(status='input_limit',text=None,input_tokens=len(tokens),token_sha256=digest(tokens),tokenization_audit_ms=audit_ms)
        before=perf_counter();response=await self.request('/completion',p.payload(entry,tokens),timeout=p.DEADLINE)
        result=old.reply('llama_cpp',response,entry['max_tokens'])
        result.update(input_tokens=len(tokens),token_sha256=digest(tokens),tokenization_audit_ms=audit_ms,
                      generation_http_ms=(perf_counter()-before)*1000,wall_ms=(perf_counter()-started)*1000)
        self.sample();return result
