"""Fixed native smoke tests, single-label span diagnostics and source-only reconstruction."""
from collections import Counter
import json
import hashlib
from time import perf_counter
from pathlib import Path
from types import SimpleNamespace

from benchmarks.extraction import encoder_protocol as base, microtask_protocol as micro
from benchmarks.extraction.generalization_corpus import load as broader
from benchmarks.extraction.qualified_runner import score
from src.extraction.claim_parser import ClaimValidationError,validate_response
from src.storage.claim_store import digest

PROTOCOL='encoder-span-probe-v1'
TASKS=('equipment','material','temperature','action')
FIXTURE=Path(__file__).with_name('encoder')/'probe.json'
CARD='https://huggingface.co/fastino/gliner2.5-small-v1'


def spec():
    """Model-facing labels are generic and identical across all development sources."""
    return dict(protocol=PROTOCOL,tasks=list(TASKS),threshold=.5,max_tokens=1024,overlap_policy='nested',
        per_call_seconds=60,per_passage_seconds=60,retries=0,threads=4,seed=11,
        smokes=['native_entities','native_purchase'],annotation_status='provisional-pre-run-diagnostic')


def schema(task,factory):
    """Use the public entity API or the documented two-field natural purchase schema."""
    if task in TASKS:return factory().entities([task])
    if task=='native_entities':return factory().entities(['company','person','product','location'])
    if task=='native_purchase':
        result=factory();result.structure('purchase',mode='natural',anchor='buyer').field('buyer',dtype='str',cardinality='required_one').field('item',dtype='str',cardinality='required_one').build()
        return result
    raise ValueError('unknown fixed schema')


def packet(source,task):
    """No expected spans, case IDs, fact counts or source-derived templates reach the model."""
    base.request(source)
    if task not in (*TASKS,'native_entities','native_purchase','audit'):raise ValueError('unknown task')
    return dict(protocol=PROTOCOL,message=source,task=task,schema_sha256=digest(spec()))


def load():
    """Read only accepted development sources and pre-frozen auxiliary span annotations."""
    all_cases,_=broader();index={c['id']:c for c in all_cases}
    fixture=json.loads(FIXTURE.read_text());cases=[]
    if fixture['protocol']!=PROTOCOL or len(fixture['development'])!=15:raise ValueError('fixed 15-case diagnostic required')
    for entry in fixture['development']:
        case=index[entry['id']]
        if hashlib.sha256(case['source'].encode()).hexdigest()!=entry['source_sha256'] or set(entry['spans'])!=set(TASKS):raise ValueError('annotation/source identity differs')
        for spans in entry['spans'].values():
            for item in spans:
                if set(item)!={'text','start','end'} or case['source'][item['start']:item['end']]!=item['text']:raise ValueError('ungrounded annotation')
        cases.append(dict(case,spans=entry['spans']))
    if len({c['id'] for c in cases})!=15:raise ValueError('duplicate source')
    return fixture['smokes'],cases


def requests():
    smokes,cases=load()
    return [packet(s['source'],s['task']) for s in smokes]+[packet(c['source'],t) for c in cases for t in TASKS]


def spans(raw,source,task):
    """Validate native source offsets and confidences; empty labels may be omitted by native API."""
    if raw=={}:raw={'entities':{}}
    if not isinstance(raw,dict) or set(raw)!={'entities'} or not isinstance(raw['entities'],dict) or set(raw['entities'])-{task}:
        raise ClaimValidationError('native entity layout differs')
    items=raw['entities'].get(task,[])
    if not isinstance(items,list) or len(items)>128:raise ClaimValidationError('span budget differs')
    for value in items:base.span(value,source)
    return items


def span_score(expected,predicted):
    """Count typed offsets exactly, preserving duplicates and repeated mentions."""
    key=lambda s:(s['start'],s['end'])
    gold=Counter(map(key,expected));actual=Counter(map(key,predicted));tp=sum((gold&actual).values())
    return dict(tp=tp,fp=sum((actual-gold).values()),fn=sum((gold-actual).values()),exact=actual==gold)


def reconstruct(case,predictions):
    """Confirm literal roles within unchanged grammar; no gold-driven repair or partial delivery.

    The grammar supplies modality/bounds/state. It already solves these templates
    without a model; this diagnostic does not claim incremental semantic ability.
    """
    jobs=micro.route(case['source'],case['focus'])
    if not jobs:return None
    facts=[]
    for job in jobs:
        match=micro.PATTERNS[job['task']].fullmatch(job['passage'])
        value_task={'material':'material','upper_bound':'temperature','prohibition':'action'}[job['task']]
        fields={}
        for field,task in [('subject','equipment'),('value',value_task)]:
            a=job['start']+match.start(field);b=job['start']+match.end(field)
            choices=[s for s in predictions[task] if (s['start'],s['end'])==(a,b)]
            if len(choices)!=1:raise ClaimValidationError('required model span absent or ambiguous')
            fields[field]=choices[0]['text']
        facts.append(dict(task=job['task'],**fields,state=match.groupdict().get('state','')))
    return micro.rebuild(dict(facts=facts),jobs,case['source'],case['vocabulary'])


def smoke_score(smoke,raw):
    """Published examples are API smoke checks, not independent accuracy evidence."""
    source=smoke['source']
    if raw=={}:raw={'entities':{}} if smoke['task']=='native_entities' else {'purchase':[]}
    if smoke['task']=='native_entities':
        if not isinstance(raw,dict) or set(raw)!={'entities'} or not isinstance(raw['entities'],dict) or set(raw['entities'])-set(smoke['expected']):raise ClaimValidationError('smoke entity layout differs')
        scores={}
        for task,gold in smoke['expected'].items():
            pred=spans(dict(entities={task:raw['entities'].get(task,[])}),source,task)
            scores[task]=span_score(gold,pred)
        return dict(exact=all(s['exact'] for s in scores.values()),fields=scores)
    if not isinstance(raw,dict) or set(raw)!={'purchase'} or not isinstance(raw['purchase'],list):raise ClaimValidationError('purchase layout differs')
    actual=[]
    for record in raw['purchase']:
        if set(record)!={'buyer','item','confidence'}:raise ClaimValidationError('purchase fields differ')
        base.confidence(record['confidence'])
        for field in ('buyer','item'):base.span(record[field],source)
        actual.append(tuple(record[f][k] for f in ('buyer','item') for k in ('start','end')))
    gold=[tuple(record[f][k] for f in ('buyer','item') for k in ('start','end')) for record in smoke['expected']]
    return dict(exact=Counter(actual)==Counter(gold),records=len(actual))


def evaluate(rows):
    """Keep every source and all four subtasks; errors never disappear from denominators."""
    from pydantic import ValidationError
    smokes,cases=load();packets=requests()
    if len(rows)>len(packets):raise ValueError('unexpected attempt')
    for i,row in enumerate(rows):
        if row['index']!=i or row['request']!=packets[i]:raise ValueError('source/task sequence differs')
    smoke_results=[]
    for i,smoke in enumerate(smokes):
        row=rows[i] if i<len(rows) else None
        try:
            if row is None or row['result']['status']!='ok':raise ClaimValidationError('smoke operational failure')
            result=smoke_score(smoke,row['result']['raw'])
        except ClaimValidationError as exc:result=dict(exact=False,error=str(exc))
        smoke_results.append(dict(id=smoke['id'],**result))
    results=[]
    for i,case in enumerate(cases):
        predictions={};scores={};errors={};timing=[];validation=None;parse_ms=0
        for j,task in enumerate(TASKS):
            offset=2+4*i+j;row=rows[offset] if offset<len(rows) else None;parse_started=perf_counter()
            try:
                if row is None or row['result']['status']!='ok':raise ClaimValidationError('missing or failed model subtask')
                items=spans(row['result']['raw'],case['source'],task)
            except ClaimValidationError as exc:items=[];errors[task]=str(exc)
            parse_ms+=(perf_counter()-parse_started)*1000
            predictions[task]=items;scores[task]=span_score(case['spans'][task],items)
            scores[task]['operational_ok']=task not in errors
            scores[task]['exact']=scores[task]['exact'] and task not in errors
            if row is not None:timing.append(row['wall_ms'])
        controller_started=perf_counter()
        try:
            if errors:raise ClaimValidationError('one or more subtasks failed')
            validation=reconstruct(case,predictions)
            if validation is not None and validation.issues:raise ClaimValidationError('unmapped reconstructed fields')
        except (ClaimValidationError,ValidationError) as exc:validation=None;errors['reconstruction']=str(exc)
        controller_ms=parse_ms+(perf_counter()-controller_started)*1000
        baseline_started=perf_counter();baseline=micro.deterministic(case['source'],case['vocabulary'],case['focus'])
        baseline_ms=(perf_counter()-baseline_started)*1000
        baseline_quality=score(case['expected'],SimpleNamespace(validation=baseline),case['source'])
        quality=score(case['expected'],SimpleNamespace(validation=validation),case['source'])
        results.append(dict(id=case['id'],controller_ms=controller_ms,baseline_ms=baseline_ms,baseline_quality=baseline_quality,span_scores=scores,errors=errors,quality=quality,
            reconstruction='valid' if validation is not None else 'escalate',worker_ms=sum(timing) if len(timing)==4 else None,
            candidates=None if validation is None else validation.candidates.model_dump(mode='json')))
    totals={task:{key:sum(c['span_scores'][task][key] for c in results) for key in ('tp','fp','fn','exact')} for task in TASKS}
    return dict(protocol=PROTOCOL,smokes=smoke_results,cases=15,task_totals=totals,
        complete_passages=sum(r['quality']['exact'] for r in results),claim_totals={k:sum(r['quality'][k] for r in results) for k in ('tp','fp','fn')},rows=results)
