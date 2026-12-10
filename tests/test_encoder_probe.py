"""Offline checks for frozen span annotations, native API shapes and complete-claim accounting."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

import pytest

from benchmarks.extraction import encoder_probe as p,encoder_probe_runner as runner
from src.extraction.claim_parser import ClaimValidationError


@pytest.fixture(scope='module')
def dataset():return p.load()


def native(items):return [dict(x,confidence=.95) for x in items]


def perfect_rows(dataset):
    smokes,cases=dataset;rows=[]
    for smoke in smokes:
        if smoke['task']=='native_entities':raw=dict(entities={k:native(v) for k,v in smoke['expected'].items()})
        else:raw=dict(purchase=[dict(buyer=dict(r['buyer'],confidence=.95),item=dict(r['item'],confidence=.95),confidence=.95) for r in smoke['expected']])
        rows.append(dict(index=len(rows),request=p.packet(smoke['source'],smoke['task']),result=dict(status='ok',raw=raw),wall_ms=1))
    for case in cases:
        for task in p.TASKS:
            rows.append(dict(index=len(rows),request=p.packet(case['source'],task),result=dict(status='ok',raw=dict(entities={task:native(case['spans'][task])})),wall_ms=1))
    return rows


def test_plan_has_bounded_development_only_sources(dataset):
    smokes,cases=dataset
    assert len(smokes)==2 and len(cases)==15 and len(p.requests())==62
    assert len({c['id'] for c in cases})==15
    assert sum(c['id'].startswith('ex2-document-') for c in cases)==3
    assert all(c['split']=='development' for c in cases)
    assert runner.design()['annotation_status']=='provisional-pre-run-diagnostic'


def test_public_packets_exclude_annotations(tmp_path):
    directory=tmp_path/'bundle';runner.export(directory)
    requests=runner.read_requests(directory/'requests.json')
    assert len(requests)==62
    assert all(set(r)=={'protocol','message','task','schema_sha256'} for r in requests)
    with pytest.raises(FileExistsError):runner.export(directory)


@pytest.mark.parametrize('mutation',['gold','schema','task','source'])
def test_corrupt_public_export_rejected(tmp_path,mutation):
    directory=tmp_path/'bundle';runner.export(directory);path=directory/'requests.json';data=json.loads(path.read_text())
    if mutation=='gold':data['requests'][0]['expected']=[]
    elif mutation=='schema':data['requests'][0]['schema_sha256']='wrong'
    elif mutation=='task':data['requests'][2]['task']='material'
    else:data['requests'][3]['message']='Different source.'
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError):runner.read_requests(path)


def test_perfect_spans_do_not_become_universal_fact_success(dataset):
    result=p.evaluate(perfect_rows(dataset))
    assert all(s['exact'] for s in result['smokes'])
    assert all(s['fp']==0 and s['fn']==0 and s['exact']==15 for s in result['task_totals'].values())
    assert result['complete_passages']==6
    assert sum(row['baseline_quality']['exact'] for row in result['rows'])==6
    assert sum(row['reconstruction']=='escalate' for row in result['rows'])==9


def test_missing_subtask_keeps_all_sources_in_denominator():
    result=p.evaluate([])
    assert result['cases']==15 and result['complete_passages']==0
    assert all(s['exact']==0 for s in result['task_totals'].values())
    assert result['claim_totals']['fn']>0


def test_published_record_pairs_cannot_swap_objects(dataset):
    rows=perfect_rows(dataset);raw=rows[1]['result']['raw'];records=raw['purchase']
    records[0]['item'],records[1]['item']=records[1]['item'],records[0]['item']
    assert not p.smoke_score(dataset[0][1],raw)['exact']


def test_duplicate_and_wrong_offset_spans_are_not_hidden(dataset):
    case=dataset[1][0];expected=case['spans']['equipment'];pred=native(expected)
    assert p.span_score(expected,pred+pred)['fp']==len(expected)
    raw=dict(entities=dict(equipment=pred));raw['entities']['equipment'][0]['start']+=1
    with pytest.raises(ClaimValidationError):p.spans(raw,case['source'],'equipment')


def test_span_presence_requires_correct_owner(dataset):
    case=dataset[1][1];pred={k:native(v) for k,v in case['spans'].items()}
    pred['material']=pred['material'][1:]
    with pytest.raises(ClaimValidationError):p.reconstruct(case,pred)


def test_extra_predicted_span_is_scored_even_if_grammar_filters_it(dataset):
    rows=perfect_rows(dataset);source=rows[2]['request']['message']
    rows[3]['result']['raw']['entities']['material'].append(dict(text='Module Alder',start=0,end=12,confidence=.95))
    result=p.evaluate(rows)
    assert result['task_totals']['material']['fp']==1
    assert result['rows'][0]['quality']['exact']  # Explicit grammar filters unused candidates.


def test_prefix_token_metadata_uses_original_source_after_choice_prefix():
    from types import SimpleNamespace
    from benchmarks.extraction.encoder_probe_worker import ProbeEncoder
    obj=ProbeEncoder.__new__(ProbeEncoder)
    record=SimpleNamespace(text='abc',input_ids=[0]*12,text_tokens=['choice','abc'],start_token_idx=[0],text_word_first_positions=[5,8])
    obj.model=SimpleNamespace(processor=SimpleNamespace(transform_record=lambda *a,**k:record))
    assert obj.tokens('abc',object())==dict(input_tokens=12,prefix_tokens=8,source_region_with_trailer_tokens=4)


def test_native_empty_entities_are_explicit_negative_results():
    assert p.spans({},'a source','material')==[]
    assert p.span_score([],[])['exact']


def test_execution_needs_all_reviewed_inputs():
    with pytest.raises(SystemExit):runner.main(['--execute'])


def test_offline_default_imports_no_tensor_runtime():
    result=subprocess.run([sys.executable,'-c','import sys; from benchmarks.extraction.encoder_probe_runner import main; main(); assert not ({"torch","gliner2","transformers","psutil"} & set(sys.modules))'],capture_output=True,text=True,check=True)
    assert 'offline only' in result.stdout


def test_failed_run_replay_retains_denominators_and_rejects_raw_tampering(tmp_path):
    from src.storage.claim_store import digest
    bundle=tmp_path/'bundle';plan=runner.export(bundle);native_dir=tmp_path/'native';native_dir.mkdir()
    for name in ('responses','audit'):(native_dir/(name+'.jsonl')).write_text('')
    checkpoint=plan['checkpoint']
    completion=dict(code_sha256=plan['code_sha256'],requests_sha256=plan['requests_sha256'],probe_spec_sha256=digest(p.spec()),rows=0,status='failed',
        lock=dict(model=checkpoint['model'],revision=checkpoint['revision'],files_sha256={'model.safetensors':checkpoint['files']['model.safetensors']['sha256']}),
        responses_sha256=runner.sha(native_dir/'responses.jsonl'),audit_sha256=runner.sha(native_dir/'audit.jsonl'))
    runner.old.write(native_dir/'completion.json',completion)
    result=runner.analyze(bundle,native_dir)
    assert result['cases']==15 and result['complete_passages']==0 and result['native_calls']==0
    assert result['measurement_status']=='failed'
    (native_dir/'responses.jsonl').write_text('{}\n')
    with pytest.raises(ValueError,match='artifact hash'):runner.analyze(bundle,native_dir)
