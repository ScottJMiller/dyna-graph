"""Offline native framing, quality scoring, cancellation and replay integrity checks."""
import asyncio
from copy import deepcopy
import json
from pathlib import Path
import shutil
import subprocess
import sys
from types import SimpleNamespace

import pytest

from benchmarks.extraction import specialist_protocol as p,specialist_runner as runner,specialist_runtime as runtime
from src.storage.claim_store import digest


@pytest.fixture(scope='module')
def dataset():return runner.plan()


def wire(case):
    value=deepcopy(case['expected'])
    def visit(x):
        if isinstance(x,dict):
            if set(x)=={'start','end'}:return dict(quote=case['source'][x['start']:x['end']])
            return {k:visit(v) for k,v in x.items()}
        if isinstance(x,list):return [visit(v) for v in x]
        return x
    return visit(value)


def test_all_three_candidates_see_all_51_accepted_sources(dataset):
    cases,plan=dataset
    assert len(cases)==51 and sum(len(g['cases']) for g in plan['inputs'].values())==153
    assert len(p.MODELS)==3 and {m['quantization'] for m in p.MODELS}=={'Q8_0'}
    for m in p.MODELS:
        assert len(m['sha256'])==64 and len(m['revision'])==40
        for c,entry in zip(cases,plan['inputs'][m['id']]['cases']):
            assert c['source'] in entry['prompt']
            assert set(entry)=={'prompt','schema','max_tokens','sampler'}
            assert entry['max_tokens']==1024


def test_native_extractive_prompt_and_qwen_nonthinking_frame(dataset):
    case=dataset[0][0]
    for name in ('nuextract15-tiny','nuextract15-smol'):
        prompt=p.job(case,name)['prompt']
        assert prompt.startswith('<|input|>\n### Template:\n') and prompt.endswith('\n\n<|output|>')
        assert '<|im_start|>' not in prompt and 'Vocabulary:' not in prompt
    q=p.job(case,'qwen3-17b')['prompt']
    assert q.count('<|im_start|>')==3 and q.endswith('<think>\n\n</think>\n\n')
    assert 'Vocabulary:' in q and '<|input|>' not in q


def test_declared_task_focus_is_given_to_each_native_template(dataset):
    c=next(c for c in dataset[0] if c['focus'])
    for m in p.MODELS:
        assert '"subject": "'+c['focus']+'"' in p.job(c,m['id'])['prompt']
    assert p.TEMPLATE['claims'][0]['subject']==''


@pytest.mark.parametrize('control',['<|input|>','<|output|>','<|im_start|>','</think>'])
def test_control_injection_is_rejected_without_rewriting_source(control):
    with pytest.raises(ValueError):p.frame('nuextract15-tiny','source '+control,{})


def test_complete_claim_contract_and_missing_qualifiers(dataset):
    c=next(c for c in dataset[0] if c['id']=='gen-dev-bound-template');v=wire(c)
    assert p.evaluate(c,dict(status='ok',text=json.dumps(v)))['quality']['exact']
    v['claims'][0]['scope']=None
    assert not p.evaluate(c,dict(status='ok',text=json.dumps(v)))['quality']['exact']


@pytest.mark.parametrize('status',['truncated','input_limit','operational_failure','not_attempted'])
def test_failures_do_not_become_exact_empty_gold_successes(dataset,status):
    c=next(c for c in dataset[0] if c['id']=='gen-dev-formatting-noise')
    assert not p.evaluate(c,dict(status=status,text='{"claims":[]}'))['quality']['exact']


def test_smoke_scoring_checks_ownership_not_bags_of_values():
    correct=p.SMOKES[1]['expected'];assert p.smoke_score(1,dict(status='ok',text=json.dumps(correct)))
    wrong=deepcopy(correct);wrong['components'][0]['material']='ceramic';wrong['components'][1]['material']='brass'
    assert not p.smoke_score(1,dict(status='ok',text=json.dumps(wrong)))
    assert not p.smoke_score(1,dict(status='truncated',text=json.dumps(correct)))
    assert all(set(e)=={'prompt','schema','max_tokens','sampler'} for e in p.smoke_jobs('nuextract15-tiny'))


def test_export_is_source_only_and_fresh(tmp_path):
    bundle=tmp_path/'bundle';runner.export(bundle);assert len(runner.read_inputs(bundle/'requests.json'))==3
    with pytest.raises(FileExistsError):runner.export(bundle)
    value=json.loads((bundle/'requests.json').read_text());value['inputs']['nuextract15-tiny']['cases'][0]['expected']={}
    (bundle/'requests.json').write_text(json.dumps(value))
    with pytest.raises(ValueError):runner.read_inputs(bundle/'requests.json')


def native_fixture(dataset):
    entry=p.job(dataset[0][0],'nuextract15-tiny');tokens=[100,200,300]
    reply=dict(stop=True,content='{"claims":[]}',timings=dict(predicted_n=5),stop_type='eos')
    result=dict(runtime.old.reply('llama_cpp',reply,1024),input_tokens=3,token_sha256=digest(tokens))
    row=dict(index=0,entry=entry,result=result,wall_ms=5,peak_rss_bytes=10)
    events=[dict(phase='cases',url='http://127.0.0.1:1/tokenize',request=dict(content=entry['prompt'],add_special=False),response=dict(tokens=tokens),status_code=200),
        dict(phase='cases',url='http://127.0.0.1:1/completion',request=p.payload(entry,tokens),response=reply,status_code=200)]
    return row,events


@pytest.mark.parametrize('mutation',['text','schema','sampler','prompt'])
def test_native_evidence_binds_actual_outputs_and_generation_inputs(dataset,mutation):
    row,events=native_fixture(dataset);assert runner.audit([row],events)==1
    if mutation=='text':row['result']['text']='{"claims":[{}]}'
    elif mutation=='schema':events[1]['request']['json_schema']={}
    elif mutation=='sampler':events[1]['request']['temperature']=.7
    else:events[0]['request']['content']='different source'
    with pytest.raises(ValueError):runner.audit([row],events)


def test_tokenizer_uses_original_tokens_and_rejects_metadata_drift(tmp_path):
    async def exercise():
        obj=runtime.Specialist('nuextract15-tiny',dict(ollama_url='http://127.0.0.1:11434'),tmp_path/'audit',None)
        obj.tokenizer=SimpleNamespace(encode=lambda *a,**k:SimpleNamespace(ids=[1,2,3]))
        async def request(*a,**kw):assert a[1]['add_special'] is False;return {'tokens':[1,2,3]}
        obj.request=request
        try:
            assert await obj.tokens('test')==[1,2,3]
            obj.tokenizer=SimpleNamespace(encode=lambda *a,**k:SimpleNamespace(ids=[0,1,2,3]))
            with pytest.raises(ValueError,match='original tokenizer'):await obj.tokens('test')
        finally:await obj.client.aclose()
    asyncio.run(exercise())


def test_attempt_preserves_deadline_failure_and_requires_idle_recovery(monkeypatch):
    class Fake:
        peak_rss=10
        async def generate(self,entry):raise TimeoutError('test')
        async def request(self,path,**kw):return [dict(is_processing=False)]
    row,fatal=asyncio.run(runner.attempt(Fake(),{}))
    assert not fatal and row['result']['error']['type']=='TimeoutError'
    class Unrecovered(Fake):
        async def request(self,*a,**kw):raise RuntimeError('busy')
    row,fatal=asyncio.run(runner.attempt(Unrecovered(),{}))
    assert fatal and row['result']['recovery_error']=='RuntimeError'


def test_pressure_stops_without_prediction_retry():
    class Fake:
        peak_rss=10
        async def generate(self,entry):raise MemoryError('test')
        async def request(self,*a,**kw):raise AssertionError('no recovery generation')
    row,fatal=asyncio.run(runner.attempt(Fake(),{}))
    assert fatal and row['result']['error']['type']=='MemoryError'


def test_partial_replay_retains_denominators_and_rejects_rehashed_predictions(tmp_path,dataset):
    bundle=tmp_path/'bundle';frozen=runner.export(bundle);out=tmp_path/'native';out.mkdir()
    shutil.copyfile(bundle/'requests.json',out/'requests.json');runner.write(out/'lock.json',{'synthetic':True})
    for name in frozen['code_sha256']:
        target=out/'source'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(runner.ROOT/name,target)
    row,events=native_fixture(dataset)
    (out/'cases.jsonl').write_text(json.dumps(row)+'\n');(out/'native.jsonl').write_text('\n'.join(json.dumps(e) for e in events)+'\n');(out/'server.stderr.log').write_text('')
    manifest=dict(protocol=p.PROTOCOL,candidate='nuextract15-tiny',source='synthetic',status='failed',rows=1,smoke_rows=0,cleanup_verified=True,
        code_sha256=frozen['code_sha256'],requests_sha256=frozen['requests_sha256'],lock_sha256=runtime.shared.sha(out/'lock.json'))
    manifest['artifacts']={str(f.relative_to(out)):runtime.shared.sha(f) for f in out.rglob('*') if f.is_file()};runner.write(out/'manifest.json',manifest)
    report=runner.analyze(bundle,out)
    assert report['cases']==51 and len(report['reports']['cases'])==51 and report['model_attempts']==1 and report['source']=='synthetic'
    row['result']['text']='{"claims":[{}]}'
    (out/'cases.jsonl').write_text(json.dumps(row)+'\n');manifest['artifacts']['cases.jsonl']=runtime.shared.sha(out/'cases.jsonl')
    (out/'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError,match='scored text'):runner.analyze(bundle,out)


def test_default_cli_is_offline_without_worker_dependencies():
    result=subprocess.run([sys.executable,'-c','import sys; from benchmarks.extraction.specialist_runner import main; main(); assert not ({"torch","transformers","tokenizers","psutil"} & set(sys.modules))'],capture_output=True,text=True,check=True)
    assert '153 case predictions; offline only' in result.stdout


def test_explicit_execution_inputs_are_required():
    with pytest.raises(SystemExit):runner.main(['--execute'])


def test_native_sampler_profiles_are_frozen():
    assert p.sampler('nuextract15-tiny')['temperature']==0
    assert p.sampler('nuextract15-smol')['repeat_penalty']==1.0
    q=p.sampler('qwen3-17b')
    assert (q['temperature'],q['top_p'],q['top_k'],q['min_p'])==(.7,.8,20,0)
    assert all(p.sampler(m['id'])['seed']==11 for m in p.MODELS)


def test_idle_swap_is_distinguished_from_execution_traffic(tmp_path,monkeypatch):
    async def exercise():
        obj=runtime.Specialist('nuextract15-tiny',dict(ollama_url='http://127.0.0.1:11434'),tmp_path/'audit',None)
        obj.swap_baseline=dict(used=8192,sin=0,sout=8192)
        state=SimpleNamespace(used=8192,sin=0,sout=8192)
        monkeypatch.setitem(sys.modules,'psutil',SimpleNamespace(swap_memory=lambda:state))
        monkeypatch.setattr(runtime.shared.Backend,'sample',lambda self:None)
        try:
            obj.sample()
            state.sout+=4096
            with pytest.raises(MemoryError,match='swap traffic'):obj.sample()
        finally:await obj.client.aclose()
    asyncio.run(exercise())
