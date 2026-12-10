"""Fixed Llama 1B native reference and raw-prompt comparisons; no production backend changes."""
import json
import math
from types import SimpleNamespace

from pydantic import ValidationError
from benchmarks.extraction import baseline_protocol as baseline, microtask_protocol as micro
from benchmarks.extraction.generalization_corpus import load
from benchmarks.extraction.guided_extraction import request_prompt,resolve_evidence
from benchmarks.extraction.qualified_runner import score
from src.extraction.claim_parser import ClaimValidationError,read_json,validate_response
from src.storage.claim_store import digest

PROTOCOL='matched-llama-backends-v1'
MODEL='llama3.2:1b-instruct-q4_K_M'
TAG_SHA256='22bc6b92eb0160c4629782fca05a9032c59d306ab2058b7dacc8a4644fbafa02'
GGUF_SHA256='84fffd9ce0ecc7e0a36ec7a3c3aa21bb888213f8bf3db9408d5520a26412f06e'
OLLAMA_VERSION='0.40.21'
WORKLOADS=('native_micro','matched_micro','qualified')
CELLS=[dict(backend=b,workload=w) for b,w in [('ollama','native_micro'),('ollama','matched_micro'),('llama_cpp','matched_micro'),('llama_cpp','qualified'),('ollama','qualified')]]
SAMPLER=dict(baseline.SAMPLER,seed=11,typical_p=1.0)
SPECIALS=('<|begin_of_text|>','<|start_header_id|>','<|end_header_id|>','<|eot_id|>','<|end_of_text|>')


def specification():
    """Freeze the workload and resource policy before native execution."""
    return dict(protocol=PROTOCOL,model=MODEL,tag_sha256=TAG_SHA256,gguf_sha256=GGUF_SHA256,
        ollama_version=OLLAMA_VERSION,context=8192,threads=4,batch=512,gpu_layers=0,
        sampler=SAMPLER,micro_tokens_per_fact=128,qualified_output_tokens=1024,
        passage_seconds=60,cache_policy='warm-sequential; identical warmup and source order; native counts retained',
        raw_bos='engine-added-once; omit literal BOS and fail on duplicate/absent token',
        cache_isolation='unload/terminate between cells',cells=CELLS,retries=0,
        note='Engine identity and launch arguments verified on load, never inferred from tag metadata.')


def raw_prompt(system,prompt):
    """One Llama 3 frame; the verified engine tokenizer supplies BOS exactly once."""
    if any(token in value for value in (system,prompt) for token in SPECIALS):
        raise ValueError('reserved control token in input; preserve source and reject rather than rewrite')
    return ('<|start_header_id|>system<|end_header_id|>\n\n'
        'Cutting Knowledge Date: December 2023\n\n'+system+'<|eot_id|>'
        '<|start_header_id|>user<|end_header_id|>\n\n'+prompt+'<|eot_id|>'
        '<|start_header_id|>assistant<|end_header_id|>\n\n')


def token_check(tokens):
    """Detect unparsed delimiters and accidental extra BOS before any prediction."""
    if (not isinstance(tokens,list) or not tokens or any(type(t) is not int or t<0 for t in tokens)
            or tokens[0]!=128000 or tokens.count(128000)!=1 or tokens.count(128006)!=3
            or tokens.count(128007)!=3 or tokens.count(128009)!=2):
        raise ValueError('raw token framing mismatch; no inference allowed')


def job(case,workload):
    """Use frozen source-only routing or attempt the full accepted qualified contract."""
    if workload not in WORKLOADS:raise ValueError('unknown workload')
    if workload!='qualified':
        jobs=micro.route(case['source'],case['focus'])
        if not jobs:return None
        return dict(system=micro.system('bundled_examples'),prompt=micro.request(jobs),schema=micro.schema(jobs),max_tokens=128*len(jobs))
    system=baseline.instructions(case['vocabulary'],case['focus'])
    try:prompt=request_prompt(case['source'],system)
    except ValueError:return dict(controller_error='unaltered source plus instructions exceeds frozen input-byte budget')
    return dict(system=system,prompt=prompt,schema=baseline.output_schema(case['vocabulary']),max_tokens=1024)


def options(max_tokens):
    return dict(SAMPLER,num_ctx=8192,num_thread=4,num_gpu=0,num_batch=512,num_predict=max_tokens,num_keep=0,stop=[])


def payload(backend,workload,entry,tokens=None):
    """Translate identical generation controls; JSON Schema compilation is part of each backend."""
    if backend=='ollama':
        result=dict(model=MODEL,stream=False,keep_alive='5m',format=entry['schema'],options=options(entry['max_tokens']),truncate=False,shift=False)
        if workload=='native_micro':result.update(prompt=entry['prompt'],system=entry['system'])
        else:result.update(prompt=raw_prompt(entry['system'],entry['prompt']),raw=True)
        return result
    if backend!='llama_cpp' or workload=='native_micro':raise ValueError('unsupported backend/workload')
    token_check(tokens)
    return dict(prompt=tokens,stream=False,cache_prompt=True,n_predict=entry['max_tokens'],n_keep=0,
        json_schema=entry['schema'],stop=[],**SAMPLER)


def reply(backend,response,max_tokens):
    """Preserve native counters and distinguish truncation from valid JSON delivery."""
    if backend=='ollama':
        if response.get('done') is not True or response.get('model')!=MODEL or response.get('thinking'):raise ValueError('unfinished/wrong-model/thinking reply')
        text=response.get('response');count=response.get('eval_count')
        limited=response.get('done_reason')=='length'
        metrics=baseline.cache_metrics(response)
    else:
        if response.get('stop') is not True or response.get('truncated') is True:raise ValueError('unfinished or context-truncated completion')
        text=response.get('content');count=response.get('timings',{}).get('predicted_n')
        limited=response.get('stopped_limit') is True or response.get('stop_type') in ('limit','length')
        # Keep backend-specific semantics/units, with no fabricated cache ratio.
        metrics={k:response.get(k) for k in ('tokens_evaluated','tokens_cached','tokens_predicted','timings','stop_type','stopped_limit')}
        for key in ('tokens_evaluated','tokens_cached','tokens_predicted'):
            if response.get(key) is not None and (type(response[key]) is not int or response[key]<0):raise ValueError('invalid native counter')
        for key,value in response.get('timings',{}).items():
            if value is not None and (type(value) not in (int,float) or not math.isfinite(value) or value<0):raise ValueError('invalid native timing/cache counter')
    if not isinstance(text,str) or type(count) is not int or not 0<=count<=max_tokens:raise ValueError('missing/invalid native text or generation count')
    return dict(status='truncated' if limited else 'ok',text=text,native_metrics=metrics)


def evaluate(case,workload,result):
    """No repairs, retries or missing-field recovery from labels; all cases remain scored."""
    validation=None;error=None;status=result['status']
    if status=='ok':
        try:
            wire=read_json(result['text'])
            if workload=='qualified':
                normalized,_=resolve_evidence(wire,case['source'])
                validation=validate_response(json.dumps(normalized,ensure_ascii=False),case['source'],case['vocabulary'],source_context=case['source_context'])
            else:validation=micro.rebuild(wire,micro.route(case['source'],case['focus']),case['source'],case['vocabulary'])
            if validation.issues:raise ClaimValidationError('unmapped candidate fields')
        except (ClaimValidationError,ValidationError) as exc:validation=None;status='invalid';error=str(exc)[:300]
        else:status='valid'
    return dict(status=status,error=error,candidates=None if validation is None else validation.candidates.model_dump(mode='json'),
        quality=score(case['expected'],SimpleNamespace(validation=validation),case['source']))


def dataset():
    cases,manifest=load()
    return cases,dict(protocol=PROTOCOL,specification=specification(),cases_sha256=digest(cases),controls=manifest['controls'],
        cases=51,routable_micro=sum(job(c,'matched_micro') is not None for c in cases),
        inputs={w:[job(c,w) for c in cases] for w in WORKLOADS})
