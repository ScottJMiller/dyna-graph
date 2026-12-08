"""Mechanical label checks and capability-metric semantics, without inference."""
import copy
import json
from pathlib import Path

import pytest

from benchmarks.extraction import capability_corpus as corpus
from benchmarks.extraction import capability_battery as battery
from benchmarks.extraction import capability_hardware as hardware


def inventory(kind='physical', name='fixture'):
    return dict(protocol='capability-hardware-v1', identity=dict(hostname=name, kind=kind,
        virtualization='kvm' if kind=='vm' else 'none', cpu_model='fixture CPU', logical_cpus=4,
        affinity=[0,1,2,3], total_ram_bytes=8*1024**3, kernel='fixture-kernel'),
        collected_at='fixture',snapshot={'MemAvailable':7*1024**3})


def test_corpus_labels_splits_and_phrase_families_are_separate():
    cases,manifest=corpus.load()
    assert len(cases)==144 and manifest['splits']=={'development':72,'confirmation':72}
    assert manifest['review_status']=='draft-awaiting-review'
    assert len({c['id'] for c in cases})==144
    assert {c['family'] for c in cases if c['split']=='development'}.isdisjoint(
        {c['family'] for c in cases if c['split']=='confirmation'})
    assert {c['level'] for c in cases}==set(range(8))
    assert {c['value'] for c in cases if c['axis']=='fact_count'}=={1,2,4,8}
    assert {c['value'] for c in cases if c['axis']=='background_chars'}=={0,128,512,1024}
    assert all(len(c['expected']['claims'])==c['value'] for c in cases if c['axis']=='fact_count')


def test_generator_preserves_existing_review(tmp_path):
    corpus.write(tmp_path)
    review=tmp_path/'development-review.md';review.write_text('Human revision: preserve me')
    with pytest.raises(ValueError,match='human review'):corpus.write(tmp_path)
    assert review.read_text()=='Human revision: preserve me'


def test_changed_labels_cannot_silently_change_corpus(tmp_path):
    corpus.write(tmp_path)
    p=tmp_path/'corpus.jsonl';p.write_text(p.read_text().replace('steel','paper',1))
    with pytest.raises(ValueError,match='identity'):corpus.load(tmp_path)


def test_plans_are_offline_and_screen_cannot_establish_frontiers(tmp_path,monkeypatch,capsys):
    monkeypatch.chdir(tmp_path)
    assert battery.main([]) is None
    assert '8 cases per candidate' in capsys.readouterr().out and not list(tmp_path.iterdir())
    assert battery.plan('full')['planned_cases']==216
    assert battery.plan('full')['planned_extractions']==207
    assert battery.plan('full')['planned_calibrations']==9
    assert battery.summarize([],battery.plan())['frontiers']=={}
    with pytest.raises(ValueError):battery.plan('screen','confirmation')


def test_schedule_rotates_families_without_changing_cell_order():
    design=battery.plan('full')
    assert [c['family'] for c in battery.block_cases(design,1)[:3]]==list(corpus.FAMILIES[:3])
    assert [c['family'] for c in battery.block_cases(design,2)[:3]]==list(corpus.FAMILIES[1:3])+[corpus.FAMILIES[0]]
    assert [c['family'] for c in battery.block_cases(design,3)[:3]]==[corpus.FAMILIES[2],*corpus.FAMILIES[:2]]
    assert [c['value'] for c in battery.block_cases(design,1) if c['axis']=='fact_count']==[1]*3+[2]*3+[4]*3+[8]*3


def row_for(case, *, seconds=2, status='valid'):
    count=len(case['expected'].get('claims',[]))
    quality=None if status=='operational_failure' or case['level']==0 else dict(tp=count,fp=0,fn=0,exact=True)
    return dict(case_id=case['id'],status=status,quality=quality,wall_ms=seconds*1000,attempts=[])


def test_slow_correct_output_and_timeout_are_different_from_inaccuracy():
    design=battery.plan();case=next(c for c in design['cases'] if c['axis']=='fact_count' and c['value']==1)
    summary=battery.summarize([row_for(case,seconds=20)],design)
    cell=next(c for c in summary['cells'] if c['axis']=='fact_count' and c['value']==1)
    assert cell['precision']==cell['recall']==1 and cell['observed_pass']
    assert cell['deadline_exact_success']['15']['successes']==0
    assert cell['deadline_exact_success']['30']['successes']==1
    unknown=battery.summarize([row_for(case,seconds=1200,status='operational_failure')],design)
    cell=next(c for c in unknown['cells'] if c['axis']=='fact_count' and c['value']==1)
    assert cell['recall'] is None and cell['unknown_accuracy']==1 and cell['result']=='not_established'
    assert cell['deadline_exact_success']['300']['successes']==0


def test_frontier_requires_contiguous_fidelity_and_each_deadline():
    design=battery.plan('full');rows=[]
    for _ in design['seeds']:
        for c in design['cases']:
            if c['axis']!='fact_count':continue
            r=row_for(c,seconds=2 if c['value']==1 else 20)
            if c['value']==2:r['quality'].update(tp=0,fn=2,exact=False)
            rows.append(r)
    f=battery.summarize(rows,design)['frontiers']['fact_count']
    assert f['observed_passing_values']==[1,4,8] and f['contiguous_observed_pass_through']==1
    assert f['first_nonpass']==2 and f['by_deadline']['5']==1


@pytest.mark.parametrize('payload,valid',[({'ready':True},True),({'ready':1},False),({'ready':False},False),({'ready':True,'extra':0},False)])
def test_calibration_is_a_literal_control_not_claim_accuracy(payload,valid):
    case=battery.plan()['cases'][0]
    attempt=dict(prompt=case['source'],system=corpus.system(case),result=dict(done_reason='stop',response=json.dumps(payload)))
    result=battery.evaluate(case,[attempt],battery.specification())
    assert result['calibration_ok'] is valid and result['quality'] is None


def test_hardware_identity_excludes_dynamic_snapshots_but_includes_kernel_and_affinity():
    a=inventory();b=copy.deepcopy(a);b['snapshot']['MemAvailable']=1;b['collected_at']='later'
    assert hardware.fingerprint(a)==hardware.fingerprint(b)
    b['identity']['kernel']='different';assert hardware.fingerprint(a)!=hardware.fingerprint(b)
    b=copy.deepcopy(a);b['identity']['affinity']=[0,1];assert hardware.fingerprint(a)!=hardware.fingerprint(b)


def test_vm_needs_host_and_fixed_memory_configuration():
    worker,host=inventory('vm'),inventory(name='host')
    with pytest.raises(ValueError,match='physical host'):hardware.fingerprint(worker)
    with pytest.raises(ValueError,match='fixed VM'):hardware.fingerprint(worker,host)
    vm=dict(memory_bytes=8*1024**3,minimum_memory_bytes=8*1024**3,vcpus=4,cpu_type='host')
    assert hardware.fingerprint(worker,host,vm)
    vm['minimum_memory_bytes']=4*1024**3
    with pytest.raises(ValueError,match='fixed VM'):hardware.fingerprint(worker,host,vm)


def test_detected_vm_cannot_be_mislabeled_as_a_physical_worker():
    record=inventory();record['identity']['virtualization']='kvm'
    with pytest.raises(ValueError,match='declared physical'):
        hardware.fingerprint(record)
