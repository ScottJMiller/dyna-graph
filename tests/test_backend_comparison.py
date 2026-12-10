"""Offline source/framing, native API, canonical quality and evidence-integrity tests."""
import asyncio
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

import httpx
import pytest

from benchmarks.extraction import backend_protocol as p,backend_runtime as runtime,backend_runner as runner
from benchmarks.extraction import microtask_protocol as micro
from src.storage.claim_store import digest

TOKENS=[128000,128006,128007,128009,128006,128007,128009,128006,128007]


@pytest.fixture(scope='module')
def dataset():return p.dataset()


def wire_expected(case):
    value=deepcopy(case['expected'])
    for claim in value['claims']:
        claim['evidence']=[{'quote':case['source'][e['start']:e['end']]} for e in claim['evidence']]
    return value


def test_frozen_workloads_cover_all_sources_and_retain_control(dataset):
    cases,plan=dataset
    assert len(cases)==51 and plan['routable_micro']==9 and len(p.CELLS)==5
    assert sum(e is not None for e in plan['inputs']['qualified'])==51
    assert sum(sum(e is not None and 'controller_error' not in e for e in plan['inputs'][c['workload']]) for c in p.CELLS)==129
    first=p.job(cases[0],'native_micro');jobs=micro.route(cases[0]['source'],cases[0]['focus'])
    assert first['system']==micro.system('bundled_examples') and first['prompt']==micro.request(jobs)
    assert first['schema']==micro.schema(jobs) and first['max_tokens']==128
    assert first==p.job(cases[0],'matched_micro')


def test_raw_frame_delegates_bos_once_and_disables_runtime_templates(dataset):
    entry=p.job(dataset[0][0],'matched_micro');raw=p.raw_prompt(entry['system'],entry['prompt'])
    assert raw.count('<|begin_of_text|>')==0 and raw.count('<|start_header_id|>')==3
    a=p.payload('ollama','matched_micro',entry);b=p.payload('llama_cpp','matched_micro',entry,TOKENS)
    assert a['raw'] is True and 'system' not in a and a['shift'] is False and a['truncate'] is False
    assert a['format']==b['json_schema'] and b['prompt']==TOKENS and b['cache_prompt'] is True
    assert all(a['options'][key]==b[key] for key in p.SAMPLER)
    assert a['options']['num_predict']==b['n_predict']==128


@pytest.mark.parametrize('tokens',[[],TOKENS+[128000],TOKENS[1:],[True]+TOKENS[1:],TOKENS+[float('nan')]])
def test_bad_token_framing_rejected(tokens):
    with pytest.raises(ValueError):p.token_check(tokens)


def test_reserved_source_control_tokens_are_not_silently_rewritten():
    with pytest.raises(ValueError):p.raw_prompt('system','untrusted <|eot_id|> text')


def test_full_qualified_contract_validates_without_repairs(dataset):
    case=dataset[0][0];text=json.dumps(wire_expected(case))
    assert p.evaluate(case,'qualified',dict(status='ok',text=text))['quality']['exact']
    assert not p.evaluate(case,'qualified',dict(status='ok',text='```json\n'+text+'\n```'))['quality']['exact']
    assert not p.evaluate(case,'qualified',dict(status='truncated',text=text))['quality']['exact']
    noise=next(c for c in dataset[0] if c['id']=='gen-dev-formatting-noise')
    assert not p.evaluate(noise,'qualified',dict(status='not_attempted',text=None))['quality']['exact']


def test_canonical_scoring_catches_missing_qualification(dataset):
    case=next(c for c in dataset[0] if c['id']=='gen-dev-bound-template');value=wire_expected(case)
    value['claims'][0]['scope']=None
    result=p.evaluate(case,'qualified',dict(status='ok',text=json.dumps(value)))
    assert not result['quality']['exact']


def test_native_counter_semantics_and_unknown_cache_are_preserved():
    a=p.reply('ollama',dict(done=True,model=p.MODEL,response='{}',eval_count=2,prompt_eval_count=9),32)
    assert a['native_metrics']['prompt_eval_cached_count'] is None
    b=p.reply('llama_cpp',dict(stop=True,content='{}',timings=dict(predicted_n=2,prompt_n=9,cache_n=None,prompt_ms=1.5,predicted_ms=2.0)),32)
    assert b['native_metrics']['timings']['cache_n'] is None
    with pytest.raises(ValueError):p.reply('llama_cpp',dict(stop=True,content='{}',timings=dict(predicted_n=2,prompt_ms=float('nan'))),32)
    assert p.reply('llama_cpp',dict(stop=True,stop_type='limit',content='{}',timings=dict(predicted_n=2)),32)['status']=='truncated'


def engine_fixture(tmp_path,monkeypatch):
    server=tmp_path/'llama-server';server.write_text('test');gguf=tmp_path/'model';gguf.write_text('fake')
    lock=dict(server=dict(path=str(server),sha256='engine'),gguf=dict(path=str(gguf)),hardware=dict(affinity=[0,1,2,3]))
    monkeypatch.setattr(runtime,'sha',lambda path:'engine' if Path(path)==server else p.GGUF_SHA256)
    argv=[str(server),'--model',str(gguf),'--host','127.0.0.1','--port','10000','--offline','-t','4','-ngl','0','-b','512','-ub','512','-np','1','-c','8192']
    return lock,dict(argv=argv,affinity=[0,1,2,3])


@pytest.mark.parametrize('field,value',[('-ngl','1'),('-t','8'),('-c','4096'),('--host','0.0.0.0'),('-b','1024')])
def test_actual_engine_configuration_must_match(tmp_path,monkeypatch,field,value):
    lock,engine=engine_fixture(tmp_path,monkeypatch);runtime.check_engine(engine,lock)
    engine['argv'][engine['argv'].index(field)+1]=value
    with pytest.raises(ValueError):runtime.check_engine(engine,lock)


def test_native_evidence_cannot_be_replaced_by_rehashed_outcomes(dataset):
    entry=p.job(dataset[0][0],'matched_micro');reply=dict(done=True,model=p.MODEL,response='{}',eval_count=2)
    result=dict(p.reply('ollama',reply,128),input_tokens=len(TOKENS),token_sha256=digest(TOKENS))
    row=dict(index=0,entry=entry,result=result,wall_ms=10)
    events=[dict(phase='cases',url='http://127.0.0.1:123/tokenize',request=dict(content=p.raw_prompt(entry['system'],entry['prompt']),add_special=True),response=dict(tokens=TOKENS),status_code=200),
        dict(phase='cases',url='http://127.0.0.1:11434/api/generate',request=p.payload('ollama','matched_micro',entry),response=reply,status_code=200)]
    assert runner.audit_predictions([row],events,'ollama','matched_micro')==(1,{0:digest(TOKENS)})
    row['result']['text']='{"claims":[]}'
    with pytest.raises(ValueError,match='scored text'):runner.audit_predictions([row],events,'ollama','matched_micro')


def test_native_schema_or_sampler_tampering_is_rejected(dataset):
    entry=p.job(dataset[0][0],'native_micro');response=dict(done=True,model=p.MODEL,response='{}',eval_count=2)
    row=dict(index=0,entry=entry,result=p.reply('ollama',response,128),wall_ms=10)
    event=dict(phase='cases',url='http://127.0.0.1/api/generate',request=p.payload('ollama','native_micro',entry),response=response,status_code=200)
    event['request']['options']['temperature']=.5
    with pytest.raises(ValueError,match='options'):runner.audit_predictions([row],[event],'ollama','native_micro')


def test_export_is_fresh_and_source_only(tmp_path):
    folder=tmp_path/'bundle';runner.export(folder);inputs=runner.read_inputs(folder/'requests.json')
    assert all(set(e)<= {'system','prompt','schema','max_tokens','controller_error'} for rows in inputs.values() for e in rows if e is not None)
    with pytest.raises(FileExistsError):runner.export(folder)
    data=json.loads((folder/'requests.json').read_text());data['inputs']['qualified'][0]['expected']={}
    (folder/'requests.json').write_text(json.dumps(data))
    with pytest.raises(ValueError):runner.read_inputs(folder/'requests.json')


def test_runtime_allows_slots_array_only_and_audits_failures(tmp_path):
    async def exercise():
        backend=runtime.Backend('ollama',dict(ollama_url='http://127.0.0.1:11434'),tmp_path/'audit',None)
        await backend.client.aclose()
        backend.client=httpx.AsyncClient(transport=httpx.MockTransport(lambda r:httpx.Response(200,json=[dict(is_processing=False)])))
        backend.sample=lambda:None
        try:
            assert await backend.request('/slots')==[dict(is_processing=False)]
            with pytest.raises(ValueError):await backend.request('/api/version')
        finally:await backend.client.aclose()
    asyncio.run(exercise())
    assert json.loads((tmp_path/'audit').read_text().splitlines()[-1])['error']['type']=='ValueError'


def test_resource_stop_cancels_owned_http_request(tmp_path):
    async def exercise():
        backend=runtime.Backend('ollama',dict(ollama_url='http://127.0.0.1:11434'),tmp_path/'audit',None)
        await backend.client.aclose();backend.client=httpx.AsyncClient(transport=httpx.MockTransport(lambda r:httpx.Response(200,json={})))
        def pressure():raise MemoryError('test budget')
        backend.sample=pressure
        try:
            with pytest.raises(MemoryError):await backend.request('/api/generate',{})
        finally:await backend.client.aclose()
    asyncio.run(exercise())
    assert json.loads((tmp_path/'audit').read_text())['error']['type']=='MemoryError'


def test_cleanup_refuses_to_unload_unexpected_model(tmp_path):
    async def exercise():
        calls=[]
        def handle(request):calls.append(request.url.path);return httpx.Response(200,json=dict(models=[dict(name='someone-else')]))
        backend=runtime.Backend('ollama',dict(ollama_url='http://127.0.0.1:11434'),tmp_path/'audit',None)
        await backend.client.aclose();backend.client=httpx.AsyncClient(transport=httpx.MockTransport(handle));backend.allocated=True
        with pytest.raises(ValueError,match='evict'):await backend.close()
        assert calls==['/api/ps']
    asyncio.run(exercise())


def test_execution_cannot_start_without_explicit_reviewed_inputs():
    with pytest.raises(SystemExit):runner.main(['--execute'])


def test_default_cli_does_not_import_runtime_dependencies_or_contact_models():
    result=subprocess.run([sys.executable,'-c','import sys; from benchmarks.extraction.backend_runner import main; main(); assert not ({"torch","gliner2","psutil"} & set(sys.modules))'],capture_output=True,text=True,check=True)
    assert 'at most 129 predictions; offline only' in result.stdout


def test_partial_native_replay_keeps_51_cases_and_detects_rehashed_reply_change(tmp_path,dataset):
    import shutil
    bundle=tmp_path/'bundle';frozen=runner.export(bundle);output=tmp_path/'native';output.mkdir()
    shutil.copyfile(bundle/'requests.json',output/'requests.json');runner.write(output/'lock.json',{'synthetic':True})
    for name in runner.FILES:
        target=output/'source'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(runner.ROOT/name,target)
    entry=p.job(dataset[0][0],'native_micro')
    text=json.dumps({'facts':[{'task':'material','subject':'Module Alder','value':'steel','state':''}]})
    reply=dict(done=True,model=p.MODEL,response=text,eval_count=30)
    result=p.reply('ollama',reply,entry['max_tokens'])
    row=dict(index=0,entry=entry,result=result,wall_ms=10,peak_rss_bytes=100)
    (output/'responses.jsonl').write_text(json.dumps(row)+'\n')
    event=dict(phase='cases',url='http://127.0.0.1/api/generate',request=p.payload('ollama','native_micro',entry),response=reply,status_code=200)
    (output/'native.jsonl').write_text(json.dumps(event)+'\n');(output/'server.stderr.log').write_text('')
    manifest=dict(protocol=p.PROTOCOL,source='synthetic',backend='ollama',workload='native_micro',status='failed',rows=1,cleanup_verified=True,
        code_sha256=frozen['code_sha256'],requests_sha256=frozen['requests_sha256'],lock_sha256=runtime.sha(output/'lock.json'))
    manifest['artifacts']={str(path.relative_to(output)):runtime.sha(path) for path in output.rglob('*') if path.is_file()}
    (output/'manifest.json').write_text(json.dumps(manifest))
    report=runner.analyze(bundle,output)
    assert report['cases']==51 and report['exact']==1 and report['model_attempts']==1 and report['source']=='synthetic'
    row['result']['text']='{"facts":[]}'
    (output/'responses.jsonl').write_text(json.dumps(row)+'\n')
    manifest['artifacts']['responses.jsonl']=runtime.sha(output/'responses.jsonl')
    (output/'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError,match='scored text'):runner.analyze(bundle,output)
