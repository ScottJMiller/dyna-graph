"""Bounded encoder records and canonical reconstruction; no model imports or gold routing."""
import json
import math
import re

from src.extraction.claim_parser import ClaimValidationError, validate_response
from src.storage.claim_store import digest

PROTOCOL='encoder-screen-v1'
THRESHOLD=.5
MAX_TOKENS=1024
MAX_RECORDS=16
TIMEOUT_SECONDS=60
RSS_LIMIT= int(4.5*1024**3)
SPAN_FIELDS={
    'subject':'Complete literal actor or equipment name',
    'value':'Literal material, positive action, contained substance or complete numeric quantity with unit',
    'evidence':'Complete supporting assertion including its conditions, exceptions and time origin',
    'state':'Literal state in the triggering if/when condition',
    'status':'Literal status in the triggering if/when condition',
    'exception_state':'Literal state in an unless exception',
    'exception_status':'Literal status in an unless exception',
    'time_origin':'Literal event from which the deadline or sequence is measured',
    'time_limit':'Literal number and unit for an explicit within deadline',
}
CHOICES={
    'modality':['asserted','required','permitted','prohibited','recommended'],
    'polarity':['positive','negative'],
    'comparison':['literal','EQ','LE','GE'],
    'connective':['ALL','ANY'],
    'time_relation':['before','after','until','during','within'],
}
TYPES={'material':'made_of','temperature_rule':'temperature','action_rule':'action','contents':'contains'}
FEATURES={
    'condition':r'\b(if|when)\b', 'exception':r'\bunless\b',
    'time':r'\b(before|after|within|until|during)\b',
    'coreference':r'\b(they|their|them|it|its|he|she|his|her)\b',
    'reference':r'§|\bsection\b|\b\d+-\d{3}\.\d+|\b1910\.',
}


def specification():
    """Freeze public field descriptions/choices, not source-derived answers or counts."""
    return dict(protocol=PROTOCOL,structures=list(TYPES),span_fields=SPAN_FIELDS,choices=CHOICES,
        threshold=THRESHOLD,max_tokens=MAX_TOKENS,max_records=MAX_RECORDS,timeout_seconds=TIMEOUT_SECONDS,
        threads=4,inter_op_threads=1,seed=11,dtype='float32',device='cpu',compile=False,
        attention_backend='standard',overlap_policy='nested',rss_limit_bytes=RSS_LIMIT)


def build_schema(factory):
    """Use the pinned supported GLiNER2 record builder; no torch import here."""
    schema=factory()
    for name in TYPES:
        record=schema.structure(name,mode='natural',anchor='subject')
        for field,description in SPAN_FIELDS.items():
            record=record.field(field,dtype='str',description=description,threshold=THRESHOLD,
                cardinality='required_one' if field in ('subject','value','evidence') else 'optional_one')
        for field,choices in CHOICES.items():
            record=record.field(field,dtype='str',choices=choices,threshold=THRESHOLD,
                cardinality='required_one' if field in ('modality','polarity','comparison') else 'optional_one')
        record.build()  # Finalize the current structure before adding the next.
    return schema


def request(source,focus=None):
    """Send intact source/scope and a public schema identity; no labels or source metadata."""
    if not isinstance(source,str) or not source.strip() or len(source)>2000 or '\x00' in source:
        raise ValueError('source must contain 1–2000 non-NUL characters')
    if focus is not None and (not isinstance(focus,str) or not focus.strip()):raise ValueError('invalid scope')
    return dict(protocol=PROTOCOL,message=source,task_scope=focus,schema_sha256=digest(specification()))


def confidence(value):
    if type(value) not in (int,float) or not math.isfinite(value) or not THRESHOLD<=value<=1:
        raise ClaimValidationError('missing, low or invalid confidence')


def span(value,source):
    """Validate exact native half-open Unicode offsets, including repeated mentions."""
    if not isinstance(value,dict) or set(value)!={'text','start','end','confidence'}:
        raise ClaimValidationError('extractive field needs exact native span and confidence')
    start,end=value['start'],value['end'];confidence(value['confidence'])
    if (type(start) is not int or type(end) is not int or not 0<=start<end<=len(source)
            or source[start:end]!=value['text'] or not value['text'].strip()):
        raise ClaimValidationError('invalid native source span')
    return value['text']


def choice(value,name):
    if (not isinstance(value,dict) or set(value) not in ({'text','confidence'}, {'text','confidence','start','end'})
            or value['text'] not in CHOICES[name]):
        raise ClaimValidationError('missing or invalid categorical field: '+name)
    confidence(value['confidence'])
    # Native categorical labels may omit offsets. When supplied, they locate an
    # anchor or schema label, not quoted evidence.
    if 'start' in value and (any(type(value[k]) is not int for k in ('start','end'))
            or not 0<=value['start']<=value['end']):
        raise ClaimValidationError('invalid categorical anchor offsets')
    return value['text']


def quantity(text,vocabulary):
    """Convert explicit source number/unit pairs only; never calculate unit conversions."""
    match=re.fullmatch(r'([+-]?\d+(?:\.\d+)?)\s*(.+)',text)
    if match is None:raise ClaimValidationError('unsupported numeric literal')
    units=[key for key,aliases in vocabulary['units'].items() if match[2] in aliases]
    if len(units)!=1:raise ClaimValidationError('unmapped or ambiguous unit')
    amount=float(match[1])
    if not math.isfinite(amount):raise ClaimValidationError('nonfinite quantity')
    return dict(type='quantity',text=text,amount=amount,unit=units[0])


def reconstruct(raw,source,vocabulary,focus=None,source_context=None):
    """Rebuild complete supported records; every rejected record escalates the whole passage.

    Grounding, source-cue checks and confidence are not general entailment or
    completeness proofs. The unchanged scorer catches role/attachment errors.
    """
    if not isinstance(raw,dict) or set(raw)-set(TYPES) or any(not isinstance(v,list) for v in raw.values()):
        raise ClaimValidationError('native structure layout differs')
    if sum(len(v) for v in raw.values())>MAX_RECORDS:raise ClaimValidationError('record budget exceeded')
    if re.search(FEATURES['coreference'],source,re.I) or re.search(FEATURES['reference'],source,re.I):
        raise ClaimValidationError('coreference or reference needs escalation')
    claims=[];used_spans=[];features=set()
    for name,records in raw.items():
        for record in records:
            if not isinstance(record,dict) or set(record)-set(SPAN_FIELDS)-set(CHOICES)-{'confidence'}:
                raise ClaimValidationError('unknown record fields')
            confidence(record.get('confidence'))
            fields={k:span(v,source) for k,v in record.items() if k in SPAN_FIELDS and v is not None}
            labels={k:choice(v,k) for k,v in record.items() if k in CHOICES and v is not None}
            if not {'subject','value','evidence'}<=set(fields) or not {'modality','polarity','comparison'}<=set(labels):
                raise ClaimValidationError('required record fields missing')
            owner=record['evidence']
            for field in fields:
                part=record[field]
                if not owner['start']<=part['start']<part['end']<=owner['end']:
                    raise ClaimValidationError('field outside owning assertion evidence')
                if field!='evidence':used_spans.append((part['start'],part['end']))
            if re.fullmatch(r'unknown|unspecified|none|null|placeholder',fields['value'],re.I):
                raise ClaimValidationError('explicit missing value needs unresolved handling')
            relation=TYPES[name];modality=labels['modality'];polarity=labels['polarity']
            if name in ('material','contents') and modality!='asserted':raise ClaimValidationError('description modality differs')
            if name.endswith('_rule') and (modality=='asserted' or polarity!='positive'):
                raise ClaimValidationError('rule modality/polarity differs')
            obj=dict(type='text',text=fields['value'])
            if name=='temperature_rule':
                value=quantity(fields['value'],vocabulary)
                obj=value if labels['comparison']=='literal' else dict(op=labels['comparison'],field='temperature',value=value)
            elif labels['comparison']!='literal':raise ClaimValidationError('comparison on nonnumeric record')
            claim=dict(kind='rule' if name.endswith('_rule') else 'description',subject=fields['subject'],
                relation=relation,object=obj,modality=modality,polarity=polarity,
                evidence=[dict(start=owner['start'],end=owner['end'])])
            conditions=[dict(op='EQ',field=k,value=dict(type='text',text=fields[k])) for k in ('state','status') if k in fields]
            if conditions:
                features.add('condition')
                if len(conditions)==2:
                    if labels.get('connective') not in ('ALL','ANY'):raise ClaimValidationError('condition connective missing')
                    claim['scope']=dict(op=labels['connective'],args=conditions)
                else:
                    if 'connective' in labels:raise ClaimValidationError('unexpected condition connective')
                    claim['scope']=conditions[0]
            elif 'connective' in labels:raise ClaimValidationError('connective without conditions')
            exceptions=[dict(op='EQ',field=k.removeprefix('exception_'),value=dict(type='text',text=fields[k]))
                for k in ('exception_state','exception_status') if k in fields]
            if len(exceptions)>1:raise ClaimValidationError('compound exception needs escalation')
            if exceptions:
                features.add('exception');claim['exceptions']=[dict(when=exceptions[0],effect='disapply')]
            if 'time_relation' in labels or 'time_origin' in fields or 'time_limit' in fields:
                if 'time_relation' not in labels or 'time_origin' not in fields:raise ClaimValidationError('time origin/relation missing')
                timing=dict(relation=labels['time_relation'],origin=fields['time_origin'])
                if timing['relation']=='within':
                    if 'time_limit' not in fields:raise ClaimValidationError('deadline limit missing')
                    timing['limit']=quantity(fields['time_limit'],vocabulary)
                elif 'time_limit' in fields:raise ClaimValidationError('unexpected time limit')
                features.add('time');claim['timing']=timing
            claims.append(claim)
    if re.search(r'\b(not|never)\b',source,re.I) and not any(c['polarity']=='negative' or c['modality']=='prohibited' for c in claims):
        raise ClaimValidationError('negative source cue has no negative/prohibited record')
    if re.search(r'\bshould not\b',source,re.I):
        raise ClaimValidationError('recommended negation needs unsupported NOT reconstruction')
    for feature in ('condition','exception','time'):
        if re.search(FEATURES[feature],source,re.I) and feature not in features:
            raise ClaimValidationError('source qualification absent from all records: '+feature)
    for number in re.finditer(r'[+-]?\d+(?:\.\d+)?',source):
        if not any(a<=number.start() and number.end()<=b for a,b in used_spans):
            raise ClaimValidationError('source number omitted from record fields')
    if not claims and re.search(r'\w',source):raise ClaimValidationError('no complete assertion records')
    # Scope filtering is controller policy, after full-source reconstruction.
    if focus is not None:claims=[c for c in claims if c['subject']==focus]
    return validate_response(json.dumps(dict(claims=claims,unresolved=[])),source,vocabulary,source_context=source_context)


def evaluate(raw,case):
    """Complete semantic scoring stays outside the model-facing request path."""
    from pydantic import ValidationError
    from types import SimpleNamespace
    from benchmarks.extraction.qualified_runner import score
    try:
        value=reconstruct(raw,case['source'],case['vocabulary'],case['focus'],case['source_context'])
        if value.issues:raise ClaimValidationError('unmapped vocabulary or binding')
    except (ClaimValidationError,ValidationError) as exc:
        value=None;status='escalate';error=str(exc)[:240]
    else:status='valid';error=None
    return dict(status=status,error=error,candidates=None if value is None else value.candidates.model_dump(mode='json'),
        quality=score(case['expected'],SimpleNamespace(validation=value),case['source']))
