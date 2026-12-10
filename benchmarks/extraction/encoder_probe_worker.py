"""Local-only native span probe using the already pinned encoder runtime."""
import argparse
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys

from benchmarks.extraction import encoder_probe as probe
from benchmarks.extraction.encoder_worker import NativeEncoder,inspect,identity
from benchmarks.extraction.encoder_protocol import RSS_LIMIT,build_schema
from src.extraction.claim_parser import read_json
from src.storage.claim_store import digest


class ProbeEncoder(NativeEncoder):
    """Load once; never use benchmark annotations or infer schema from source labels."""
    def __init__(self,directory):
        super().__init__(directory)
        from gliner2 import Schema
        self.schemas={name:probe.schema(name,Schema) for name in (*probe.TASKS,'native_entities','native_purchase')}
        self.legacy=self.schema

    def tokens(self,text,schema):
        """Measure complete encoded input and prefix before the first original source word."""
        record=self.model.processor.transform_record(text,schema,max_len=None,build_targets=False)
        if record.text!=text:raise ValueError('source changed during preprocessing')
        prefix_words=len(record.text_tokens)-len(record.start_token_idx)
        first=record.text_word_first_positions[prefix_words]
        return dict(input_tokens=len(record.input_ids),prefix_tokens=first,source_region_with_trailer_tokens=len(record.input_ids)-first)

    def extract(self,request):
        if request!=probe.packet(request['message'],request['task']):raise ValueError('nonpublic request')
        source=request['message'];task=request['task']
        with redirect_stdout(sys.stderr):
            if task=='audit':
                return dict(status='audit',tokenization={name:self.tokens(source,schema) for name,schema in [('legacy',self.legacy)]+[(t,self.schemas[t]) for t in probe.TASKS]})
            schema=self.schemas[task];metrics=self.tokens(source,schema)
            if metrics['input_tokens']>1024:return dict(status='input_limit',raw=None,**metrics)
            with self.torch.inference_mode():
                raw=self.model.extract(source,schema,threshold=.5,include_spans=True,include_confidence=True,max_len=None,overlap_policy='nested')
        return dict(status='ok',raw=raw,**metrics)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--model-dir',type=Path,required=True);args=parser.parse_args()
    lock=inspect(args.model_dir)
    if lock['snapshot']['available_ram_bytes']<RSS_LIMIT+1024**3:raise ValueError('insufficient readiness RAM')
    model=ProbeEncoder(args.model_dir)
    print(json.dumps(dict(type='ready',identity=identity(lock),probe_spec_sha256=digest(probe.spec()))),flush=True)
    while True:
        line=sys.stdin.readline(65537)
        if not line:break
        request=read_json(line)
        if request=={'shutdown':True}:break
        result=model.extract(request)
        print(json.dumps(dict(type='result',request=request,result=result),allow_nan=False),flush=True)


if __name__=='__main__':main()
