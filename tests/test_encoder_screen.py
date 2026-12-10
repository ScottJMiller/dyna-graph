"""Offline encoder contract, scoring, provenance and execution-boundary regressions."""
from copy import deepcopy
import json
from types import SimpleNamespace

import pytest

from benchmarks.extraction import encoder_protocol as p, encoder_runner as runner
from benchmarks.extraction.generalization_corpus import load
from src.extraction.claim_parser import ClaimValidationError


@pytest.fixture(scope='module')
def cases():
    return load()[0]


def mention(source,text):
    """Construct native-shaped test spans, never model accuracy evidence."""
    start=source.index(text)
    return dict(text=text,start=start,end=start+len(text),confidence=.9)


def label(text):
    return dict(text=text,start=0,end=0,confidence=.9)


def material(source,subject='Module Alder',value='steel'):
    return dict(material=[dict(subject=mention(source,subject),value=mention(source,value),
        evidence=mention(source,source),modality=label('asserted'),polarity=label('positive'),
        comparison=label('literal'),confidence=.9)])


def test_accepted_corpus_and_design(cases):
    assert runner.approval()['decision']=='Accepted'
    assert len(cases)==runner.design()['cases']==51
    assert runner.design()['controls']['model_digest']=='22bc6b92eb0160c4629782fca05a9032c59d306ab2058b7dacc8a4644fbafa02'


def test_label_free_export(tmp_path,cases):
    target=tmp_path/'screen';runner.export(target)
    packets=runner.read_requests(target/'requests.json')
    assert len(packets)==51
    assert packets==[p.request(c['source'],c['focus']) for c in cases]
    assert all(set(r)=={'protocol','message','task_scope','schema_sha256'} for r in packets)
    assert 'expected' not in (target/'requests.json').read_text()
    with pytest.raises(FileExistsError):runner.export(target)


@pytest.mark.parametrize('mutation',['gold','scope','schema'])
def test_rejects_unreviewed_packets(tmp_path,cases,mutation):
    target=tmp_path/'screen';runner.export(target);path=target/'requests.json'
    packet=json.loads(path.read_text())
    if mutation=='gold':packet['requests'][0]['expected']=cases[0]['expected']
    elif mutation=='scope':packet['requests'][0]['task_scope']=''
    else:packet['requests'][0]['schema_sha256']='0'*64
    path.write_text(json.dumps(packet))
    with pytest.raises(ValueError):runner.read_requests(path)


@pytest.mark.parametrize('categorical_offsets',[True,False])
def test_native_shape_reconstructs_complete_description(cases,categorical_offsets):
    case=cases[0];raw=material(case['source'])
    if not categorical_offsets:
        for key in p.CHOICES:
            if key in raw['material'][0]:
                raw['material'][0][key].pop('start');raw['material'][0][key].pop('end')
    result=p.evaluate(raw,case)
    assert result['status']=='valid' and result['quality']['exact']
    assert set(result['candidates'])=={'claims','unresolved'}


@pytest.mark.parametrize('damage',['confidence','span','missing','extra','categorical','owner','list','nan'])
def test_faulty_records_escalate_whole_passage(cases,damage):
    case=cases[0];raw=material(case['source']);record=raw['material'][0]
    if damage=='confidence':record['confidence']=.49
    elif damage=='span':record['value']['start']+=1
    elif damage=='missing':del record['value']
    elif damage=='extra':record['invented']=True
    elif damage=='categorical':record['modality']['text']='obligated'
    elif damage=='owner':record['evidence']=mention(case['source'],'steel')
    elif damage=='list':record['value']=[record['value']]
    else:record['value']['confidence']=float('nan')
    result=p.evaluate(raw,case)
    assert result['status']=='escalate' and result['candidates'] is None
    assert result['quality']['fn']==1 and not result['quality']['exact']


def test_quotes_are_not_entailment(cases):
    case=deepcopy(cases[0]);raw=material(case['source'])
    raw['material'][0]['subject'],raw['material'][0]['value']=raw['material'][0]['value'],raw['material'][0]['subject']
    result=p.evaluate(raw,case)
    # Grounded, mechanically valid fields can still reverse meaning.
    assert not result['quality']['exact']


@pytest.mark.parametrize('cue',['when active','unless repaired','after startup','It'])
def test_missing_qualification_or_binding_escalates(cases,cue):
    case=deepcopy(cases[0]);case['source']+=' '+cue
    result=p.evaluate(material(case['source']),case)
    assert result['status']=='escalate'


def test_number_cannot_hide_in_broad_evidence(cases):
    case=deepcopy(cases[0]);case['source']+=' Temperature must remain below 5 C.'
    result=p.evaluate(material(case['source']),case)
    assert result['status']=='escalate'


def test_unknown_name_differs_from_missing_value(cases):
    vocab=cases[0]['vocabulary']
    source='Unknown Sensor is made of steel.'
    assert p.reconstruct(material(source,'Unknown Sensor'),source,vocab).candidates.claims
    source='Module Alder is made of Unknown.'
    with pytest.raises(ClaimValidationError,match='missing value'):
        p.reconstruct(material(source,value='Unknown'),source,vocab)


def test_empty_output_is_not_empty_gold_success(cases):
    assert not p.evaluate({},cases[0])['quality']['exact']
    case=next(c for c in cases if not c['expected']['claims'] and not c['expected']['unresolved'])
    assert p.evaluate({},case)['quality']['exact']
    assert not p.evaluate({},next(c for c in cases if c['expected']['unresolved']))['quality']['exact']


def test_native_input_limit_keeps_source_intact():
    from benchmarks.extraction.encoder_worker import NativeEncoder
    worker=NativeEncoder.__new__(NativeEncoder)
    seen=[]
    def transform(text,schema,**kwargs):
        seen.append((text,kwargs));return SimpleNamespace(text=text,input_ids=[0]*(p.MAX_TOKENS+1))
    worker.model=SimpleNamespace(processor=SimpleNamespace(transform_record=transform));worker.schema=object()
    packet=p.request('Module Alder is made of steel.')
    assert worker.extract(packet)==dict(status='input_limit',input_tokens=p.MAX_TOKENS+1,raw=None)
    assert seen==[(packet['message'],dict(max_len=None,build_targets=False))]


def test_schema_builder_declares_grouping_and_required_fields():
    class Schema:
        def __init__(self):self.records=[]
        def structure(self,name,**options):
            self.records.append(dict(name=name,options=options,fields={}));return self
        def field(self,name,**options):self.records[-1]['fields'][name]=options;return self
        def build(self):return self.records
    schema=p.build_schema(Schema)
    assert [r['name'] for r in schema.records]==list(p.TYPES)
    assert all(r['options']==dict(mode='natural',anchor='subject') for r in schema.records)
    for record in schema.records:
        assert record['fields']['subject']['cardinality']=='required_one'
        assert record['fields']['state']['cardinality']=='optional_one'
        assert record['fields']['modality']['choices']==p.CHOICES['modality']


def test_measurement_requires_explicit_complete_gate():
    with pytest.raises(SystemExit):runner.main(['--execute'])


def test_offline_default_imports_no_ml_runtime(capsys):
    import subprocess,sys
    result=subprocess.run([sys.executable,'-c',
        'import sys; from benchmarks.extraction.encoder_runner import main; main(); '
        'assert not ({"torch","transformers","gliner2","psutil"} & set(sys.modules))'],
        capture_output=True,text=True,check=True)
    assert '51 accepted development cases; offline only' in result.stdout


def test_deadline_and_owned_process_cleanup(tmp_path):
    import subprocess,sys
    class Memory:
        available=8*1024**3
    class Process:
        def __init__(self,_):pass
        def children(self,**_):return []
        def is_running(self):return True
        def memory_info(self):return SimpleNamespace(rss=1)
    # Exercise actual subprocess lifecycle without the optional psutil package.
    from unittest.mock import patch
    import types
    fake=types.ModuleType('psutil');fake.Process=Process;fake.NoSuchProcess=ProcessLookupError;fake.virtual_memory=lambda:Memory()
    with patch.dict('sys.modules',psutil=fake),(tmp_path/'stderr').open('w') as stderr:
        worker=runner.Worker([sys.executable,'-c','import time; time.sleep(10)'],stderr)
        try:
            with pytest.raises(TimeoutError):worker.receive(.02)
        finally:worker.close()
        assert worker.process.poll() is not None


def test_partial_replay_counts_every_case(tmp_path,monkeypatch,cases):
    bundle=tmp_path/'bundle';frozen=runner.export(bundle);native=tmp_path/'native';native.mkdir()
    row=dict(index=0,type='result',request=p.request(cases[0]['source'],cases[0]['focus']),
        result=dict(status='ok',raw=material(cases[0]['source'])),wall_ms=10,peak_rss_bytes=1024)
    (native/'responses.jsonl').write_text(json.dumps(row)+'\n')
    completion=dict(requests_sha256=frozen['requests_sha256'],source_sha256=frozen['code_sha256'],rows=1,status='failed',
        responses_sha256=runner.file_digest(native/'responses.jsonl'),
        lock=dict(model=frozen['checkpoint']['model'],revision=frozen['checkpoint']['revision'],specification_sha256=runner.digest(p.specification())))
    runner.write(native/'completion.json',completion)
    result=runner.analyze(bundle,native)
    assert result['cases']==51 and result['exact']==1 and result['measurement_status']=='failed'
    assert sum(r['status']=='not_attempted' for r in result['rows'])==50
    row['request']['message']='Changed source'
    (native/'responses.jsonl').write_text(json.dumps(row)+'\n')
    with pytest.raises(ValueError,match='journal'):runner.analyze(bundle,native)


@pytest.mark.parametrize('suffix,extra',[
    ('conditional-action',{'state':'active'}),
    ('unless-exception',{'exception_status':'sealed'}),
    ('condition-all',{'state':'active','status':'ready','connective':'ALL'}),
    ('condition-any',{'state':'active','status':'ready','connective':'ANY'}),
    ('temporal-before',{'time_origin':'opening Module Alder','time_relation':'before'}),
])
def test_qualified_action_survives_reconstruction(cases,suffix,extra):
    case=next(c for c in cases if c['id']=='gen-dev-'+suffix);source=case['source']
    record=dict(subject=mention(source,'Operator Mina'),value=mention(source,'inspect Module Alder'),
        evidence=mention(source,source),modality=label('required'),polarity=label('positive'),
        comparison=label('literal'),confidence=.9)
    for key,value in extra.items():record[key]=label(value) if key in p.CHOICES else mention(source,value)
    result=p.evaluate(dict(action_rule=[record]),case)
    assert result['status']=='valid' and result['quality']['exact'],result


@pytest.mark.parametrize('suffix,value,state,comparison',[
    ('bound-template','40 C','active','LE'),
    ('paraphrase-bound','40 C','active','LE'),
    ('signed-decimal-template','-2.5 C','idle','LE'),
    ('lower-bound','-2.5 C',None,'GE'),
])
def test_numeric_rule_preserves_bound_and_literal(cases,suffix,value,state,comparison):
    case=next(c for c in cases if c['id']=='gen-dev-'+suffix);source=case['source']
    subject='Module Birch' if 'Birch' in source else 'Module Alder'
    record=dict(subject=mention(source,subject),value=mention(source,value),evidence=mention(source,source),
        modality=label('required'),polarity=label('positive'),comparison=label(comparison),confidence=.9)
    if state:record['state']=mention(source,state)
    result=p.evaluate(dict(temperature_rule=[record]),case)
    assert result['status']=='valid' and result['quality']['exact'],result


def test_complete_passage_score_catches_missing_nonnumeric_assertion(cases):
    case=next(c for c in cases if c['id']=='gen-dev-two-materials-template')
    result=p.evaluate(material(case['source']),case)
    assert result['status']=='valid'  # A bounded heuristic cannot prove complete coverage.
    assert result['quality']['tp']==1 and result['quality']['fn']==1
    assert not result['quality']['exact']


def test_partial_categorical_anchor_is_rejected():
    value=label('positive');del value['end']
    with pytest.raises(ClaimValidationError):p.choice(value,'polarity')
