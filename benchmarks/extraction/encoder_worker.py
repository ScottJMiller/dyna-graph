"""Local-only GLiNER2 CPU worker. Reads source-only JSON; never loads benchmark labels."""
import argparse
from contextlib import redirect_stdout
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import sys

from benchmarks.extraction import encoder_protocol as protocol
from src.extraction.claim_parser import read_json
from src.storage.claim_store import digest as record_digest

CHECKPOINT=Path(__file__).with_name('encoder')/'checkpoint.json'
VERSIONS={'gliner2':'2.2.0','torch':'2.15.0','transformers':'5.27.0','peft':'0.22.0',
    'safetensors':'0.8.0','huggingface-hub':'2.6.0','numpy':'2.5.5','psutil':'7.2.2'}


def inspect(directory):
    """Read pinned file hashes and installed metadata only; no tensor/model loading."""
    import psutil
    directory=Path(directory).resolve();spec=json.loads(CHECKPOINT.read_text(encoding='utf-8'))
    versions={key:version(key) for key in VERSIONS}
    if any(versions[k].split('+')[0]!=v for k,v in VERSIONS.items()):raise ValueError('optional runtime versions differ')
    files={}
    for name,pin in spec['files'].items():
        path=directory/name
        if path.is_symlink() or not path.resolve().is_relative_to(directory) or path.stat().st_size!=pin['size']:
            raise ValueError('checkpoint file identity differs: '+name)
        if pin['sha256']:
            sha=hashlib.sha256()
            with path.open('rb') as stream:
                for block in iter(lambda:stream.read(1024*1024),b''):sha.update(block)
            sha=sha.hexdigest()
            if sha!=pin['sha256']:raise ValueError('checkpoint SHA256 differs: '+name)
        else:
            blob=path.read_bytes();git=hashlib.sha1(b'blob '+str(len(blob)).encode()+b'\0'+blob).hexdigest()
            if git!=pin['git_blob']:raise ValueError('checkpoint Git blob differs: '+name)
            sha=hashlib.sha256(blob).hexdigest()
        files[name]=sha
    config=json.loads((directory/'config.json').read_text(encoding='utf-8'))
    if config.get('architecture')!='boundary' or config.get('model_name')!='microsoft/deberta-v3-xsmall':
        raise ValueError('wrong checkpoint architecture')
    memory=psutil.virtual_memory()
    affinity=sorted(os.sched_getaffinity(0)) if hasattr(os,'sched_getaffinity') else None
    identity=dict(hostname=platform.node(),platform=platform.platform(),python=platform.python_version(),
        machine=platform.machine(),processor=platform.processor(),logical_cpus=psutil.cpu_count(),affinity=affinity,total_ram_bytes=memory.total)
    if (identity['logical_cpus'] or 0)<4 or affinity is not None and len(affinity)<4:
        raise ValueError('four CPU threads required')
    return dict(model=spec['model'],revision=spec['revision'],files_sha256=files,versions=versions,
        hardware_identity=identity,specification_sha256=record_digest(protocol.specification()),
        snapshot=dict(available_ram_bytes=memory.available),reviewed=False)


def identity(lock):
    """Exclude dynamic free-memory and review flags from reproducible runtime identity."""
    return {k:v for k,v in lock.items() if k not in ('snapshot','reviewed')}


class NativeEncoder:
    """Use only AutoExtractor's pinned, supported CPU API and original-source spans."""
    def __init__(self,directory):
        os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',TOKENIZERS_PARALLELISM='false')
        import torch
        from gliner2 import AutoExtractor,Schema
        torch.set_num_threads(4);torch.set_num_interop_threads(1);torch.manual_seed(11)
        self.torch=torch
        with redirect_stdout(sys.stderr):
            self.model=AutoExtractor.from_pretrained(str(Path(directory).resolve()),local_files_only=True,
                map_location='cpu',quantize=False,compile=False,attention_backend='standard')
            self.model=self.model.float().cpu().eval()
        if self.model.config.architecture!='boundary':raise ValueError('native dispatch differs')
        if any(p.device.type!='cpu' or p.dtype!=torch.float32 for p in self.model.parameters()):
            raise ValueError('native parameter device/dtype differs')
        self.schema=protocol.build_schema(Schema)

    def extract(self,request):
        """Reject oversized full representations before inference, rather than truncate."""
        expected=protocol.request(request['message'],request['task_scope'])
        if request!=expected:raise ValueError('source-only worker request differs')
        with redirect_stdout(sys.stderr):
            record=self.model.processor.transform_record(request['message'],self.schema,max_len=None,build_targets=False)
            count=len(record.input_ids)
            if record.text!=request['message'] or count>protocol.MAX_TOKENS:
                return dict(status='input_limit',input_tokens=count,raw=None)
            with self.torch.inference_mode():
                raw=self.model.extract(request['message'],self.schema,threshold=protocol.THRESHOLD,
                    include_confidence=True,include_spans=True,max_len=None,overlap_policy='nested')
        # Recheck tokenization identity; never use long-text helpers or chunk sources.
        return dict(status='ok',input_tokens=count,raw=raw)


def main(argv=None):
    """Explicit native subprocess mode only; model files must already exist locally."""
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--model-dir',type=Path,required=True)
    args=parser.parse_args(argv)
    pin=inspect(args.model_dir)
    if pin['snapshot']['available_ram_bytes']<protocol.RSS_LIMIT+1024**3:raise ValueError('insufficient available memory')
    encoder=NativeEncoder(args.model_dir)
    print(json.dumps(dict(type='ready',identity=identity(pin))),flush=True)
    while True:
        line=sys.stdin.readline(65537)
        if not line:break
        if len(line)>65536:raise ValueError('request size limit')
        request=read_json(line)
        if request=={'shutdown':True}:break
        result=encoder.extract(request)
        print(json.dumps(dict(type='result',request=request,result=result),allow_nan=False),flush=True)


if __name__=='__main__':main()
