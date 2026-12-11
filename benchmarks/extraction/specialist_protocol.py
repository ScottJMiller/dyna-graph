"""Frozen native prompts for three extraction candidates; no inference on import."""
from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace

from pydantic import ValidationError
from benchmarks.extraction import baseline_protocol as baseline
from benchmarks.extraction.guided_extraction import resolve_evidence
from benchmarks.extraction.qualified_runner import score
from src.extraction.claim_parser import ClaimValidationError,read_json,validate_response

PROTOCOL='native-specialists-v1'
MODELS=json.loads(Path(__file__).with_name('specialist_models.json').read_text())
CONTEXT=8192
OUTPUT_TOKENS=1024
DEADLINE=60
SAMPLER=dict(baseline.SAMPLER,repeat_penalty=1.0,seed=11,typical_p=1.0)

def sampler(identifier):
    """Publisher-aligned nonthinking Qwen sampling; deterministic pure extraction."""
    return dict(SAMPLER,**(dict(temperature=.7,top_p=.8,top_k=20) if candidate(identifier)['family']=='qwen' else {}))
# A native extraction template describes fields, not expected answers. Optional
# fields remain optional in the sampler schema. Nested args use its recursive type.
VALUE=dict(type='',text='',amount='',unit='',reference='',binding='')
EXPRESSION=dict(op='',field='',binding='',value=VALUE,args=[],references=[],timing=None)
TEMPLATE=dict(claims=[dict(kind='',subject='',subject_binding='',subject_attribute='',relation='',
    object=VALUE,modality='',polarity='',scope=EXPRESSION,requires=EXPRESSION,
    exceptions=[dict(when=EXPRESSION,effect='')],timing=dict(relation='',origin='',limit=VALUE),
    attribution='',applicability=dict(jurisdiction='',valid_from='',valid_until=''),
    bindings=[dict(role='',mention='',evidence=dict(quote=''),antecedents=[dict(mention='',evidence=dict(quote=''))])],
    references=[dict(relation='',text='')],evidence=[dict(quote='')])],
    unresolved=[dict(evidence=dict(quote=''),reason='',detail='')])
SMOKES=[
 dict(source='Valve Orion is made of brass.',template=dict(components=[dict(name='',material='')]),
      expected=dict(components=[dict(name='Valve Orion',material='brass')])),
 dict(source='Valve Orion is made of brass. Sensor Vega is made of ceramic.',template=dict(components=[dict(name='',material='')]),
      expected=dict(components=[dict(name='Valve Orion',material='brass'),dict(name='Sensor Vega',material='ceramic')]))]


def candidate(identifier):
    """Require a declared candidate rather than an arbitrary remote model."""
    return next(m for m in MODELS if m['id']==identifier)


def frame(identifier,source,template,system=''):
    """Use publisher NuExtract input framing or Qwen's nonthinking chat template."""
    if any(s in source or s in system for s in ('<|input|>','<|output|>','<|im_start|>','<|im_end|>','<think>','</think>')):
        raise ValueError('reserved control text; source is rejected, never rewritten')
    native=json.dumps(template,ensure_ascii=False,indent=4)
    if candidate(identifier)['family']=='nuextract':
        return f'<|input|>\n### Template:\n{native}\n### Text:\n{source}\n\n<|output|>'
    user='Template of available fields (blank values are placeholders):\n'+native+'\nMessage:\n'+source
    return ('<|im_start|>system\n'+(system or 'Extract the requested literal information as JSON.')+
            '<|im_end|>\n<|im_start|>user\n'+user+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n')


def job(case,identifier):
    """Every source is attempted, with no case IDs, labels, provenance or routing hints."""
    template=deepcopy(TEMPLATE)
    if case['focus']:template['claims'][0]['subject']=case['focus']
    return dict(prompt=frame(identifier,case['source'],template,baseline.instructions(case['vocabulary'],case['focus'])),
                schema=baseline.output_schema(case['vocabulary']),max_tokens=OUTPUT_TOKENS,sampler=sampler(identifier))


def smoke_jobs(identifier):
    """Controller-only answers are omitted from the worker's smoke requests."""
    schema=dict(type='object',additionalProperties=False,properties=dict(components=dict(type='array',maxItems=8,
        items=dict(type='object',additionalProperties=False,properties=dict(name=dict(type='string'),material=dict(type='string')),
                   required=['name','material']))),required=['components'])
    return [dict(prompt=frame(identifier,s['source'],s['template']),schema=schema,max_tokens=256,sampler=sampler(identifier)) for s in SMOKES]


def payload(entry,tokens):
    """Shared serial CPU generation controls; model-native token IDs bypass chat defaults."""
    return dict(prompt=tokens,stream=False,cache_prompt=True,n_predict=entry['max_tokens'],n_keep=0,
                json_schema=entry['schema'],stop=[],**entry['sampler'])


def evaluate(case,result):
    """Mechanically resolve quotes and validate; do not repair or invent missing semantics."""
    validation=None;error=None;status=result['status']
    if status=='ok':
        try:
            normalized,_=resolve_evidence(read_json(result['text']),case['source'])
            validation=validate_response(json.dumps(normalized,ensure_ascii=False),case['source'],case['vocabulary'],source_context=case['source_context'])
            if validation.issues:raise ClaimValidationError('unmapped candidate fields')
        except (ClaimValidationError,ValidationError) as exc:validation=None;status='invalid';error=str(exc)[:300]
        else:status='valid'
    return dict(status=status,error=error,candidates=None if validation is None else validation.candidates.model_dump(mode='json'),
                quality=score(case['expected'],SimpleNamespace(validation=validation),case['source']))


def smoke_score(index,result):
    if result['status']!='ok':return False
    try:return read_json(result['text'])==SMOKES[index]['expected']
    except ClaimValidationError:return False


def specification():
    return dict(protocol=PROTOCOL,models=MODELS,context=CONTEXT,threads=4,batch=512,gpu_layers=0,
        max_tokens=OUTPUT_TOKENS,deadline_seconds=DEADLINE,idle_swap_max_bytes=1024**2,swap_growth_limit_bytes=65536,swap_traffic_allowed=False,samplers={m['id']:sampler(m['id']) for m in MODELS},retries=0,
        template=TEMPLATE,order=[m['id'] for m in MODELS],smokes=2,warmups=1,
        note='Native input formats; common qualified-claim deployment task, not pure literal extraction alone. Single development pass.')
