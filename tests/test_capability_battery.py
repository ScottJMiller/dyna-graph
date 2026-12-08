"""End-to-end offline measurement, recovery, confirmation gates and raw-audit replay."""
import asyncio
import json
from pathlib import Path

import httpx
import pytest

from test_guided_smoke import Worker as MetadataWorker
from test_capability_corpus import inventory
from benchmarks.extraction import capability_battery as battery
from benchmarks.extraction import capability_corpus as corpus
from benchmarks.extraction import model_comparison as comparison
from benchmarks.extraction.corpus import digest
from src.config import Settings
from src.network.ollama_client import OllamaError


class Worker(MetadataWorker):
    """Use existing local-metadata fixtures; only generation answers the new corpus."""
    def __init__(self,failure=None):
        super().__init__()
        self.battery_failure=failure;self.once=False
        self.cases={c['source']:c for c in corpus.load()[0] if c['level']}
        self.initialized=[];self.predict_timeouts=[];self.failure_calls=0

    def __call__(self,request):
        body=json.loads(request.content) if request.method=='POST' else None
        if request.url.path!='/api/generate' or not body.get('prompt'):
            return super().__call__(request)
        self.calls.append((request.url.path,body));self.predict_timeouts.append(request.extensions['timeout']['read'])
        calibration=body['format']==corpus.CALIBRATION_SCHEMA
        source=body['prompt'] if calibration else json.loads(body['prompt'])['message']
        case=self.cases.get(source)
        if case and self.battery_failure=='timeout_once' and not self.once:
            self.once=True;raise httpx.ReadTimeout('fixture timeout',request=request)
        if case and self.battery_failure=='timeout_retry' and not self.once:
            self.failure_calls+=1
            if self.failure_calls==2:
                self.once=True;raise httpx.ReadTimeout('fixture retry timeout',request=request)
        if case and self.battery_failure=='timeout_last' and source==battery.plan()['cases'][-1]['source']:
            raise httpx.ReadTimeout('fixture last-case timeout',request=request)
        if case and self.battery_failure=='repeat_abort':
            return httpx.Response(500,json={'error':'prediction aborted, token repeat limit reached'})
        if case and self.battery_failure=='cancel':raise asyncio.CancelledError()
        if self.battery_failure=='unsupported':return httpx.Response(400,json={'error':'fixture unsupported schema'})
        payload={'ready':True} if calibration else case['expected'] if case else {'claims':[],'unresolved':[]}
        def wire(value):
            if isinstance(value,dict):
                if set(value)=={'start','end'}:return {'quote':source[value['start']:value['end']]}
                return {k:wire(v) for k,v in value.items()}
            if isinstance(value,list):return [wire(v) for v in value]
            return value
        response='{}' if case and (self.battery_failure=='invalid' or (self.battery_failure=='timeout_retry' and not self.once)) else json.dumps(wire(payload))
        return httpx.Response(200,json=dict(model=body['model'],done=True,done_reason='length' if case and self.battery_failure=='output_limit' else 'stop',response=response,
            prompt_eval_count=100,eval_count=10,total_duration=2000000,load_duration=0,
            prompt_eval_duration=1000000,eval_duration=1000000))


@pytest.fixture
def settings():
    return Settings(_env_file=None,node1_ollama_url='http://127.0.0.1:11434',node2_ollama_url='http://192.168.50.2:11434')


async def inputs(worker,settings,directory):
    lock=await comparison.inspect(settings=settings,transport=httpx.MockTransport(worker),provenance='synthetic')
    lock.update(reviewed=True,exclusive_worker=True,tokenizer_and_framing_reviewed=True,worker_id='fixture',worker_ram_bytes=8*1024**3)
    lockpath=directory/'lock.json';lockpath.write_text(json.dumps(lock))
    hwpath=directory/'hardware.json';hwpath.write_text(json.dumps({'worker':inventory()}))
    return dict(lock_path=lockpath,hardware_path=hwpath,reviewed_lock_sha256=digest(lockpath),
        reviewed_hardware_sha256=digest(hwpath),reviewed_corpus_sha256=battery.plan()['corpus_sha256'],
        reviewed_config_sha256=digest(battery.CONFIG),candidate_id='llama32-3b-control')


async def execute(worker,settings,tmp_path,**extra):
    args=await inputs(worker,settings,tmp_path)
    if 'candidate_id' in extra:args['candidate_id']=extra.pop('candidate_id')
    return await battery.run(tmp_path/'bundle',**args,execute=True,settings=settings,
        transport=httpx.MockTransport(worker),provenance='synthetic',**extra)


@pytest.mark.parametrize('candidate_id',['llama32-3b-control','llama32-1b','qwen35-08b','qwen35-2b'])
def test_screen_runs_all_levels_and_replays_without_selection(settings,tmp_path,candidate_id):
    worker=Worker();manifest=asyncio.run(execute(worker,settings,tmp_path,candidate_id=candidate_id))
    assert manifest['status']=='COMPLETED' and manifest['completed_cases']==8 and worker.loaded is None
    report=battery.analyze(tmp_path/'bundle')
    assert report['frontiers']=={} and report['selected_model'] is None
    assert all(c['observed_pass'] for c in report['cells'] if c['axis']!='calibration')
    assert report['worker_peak_rss_bytes'] is None
    assert (tmp_path/'bundle/hardware.json').exists()
    assert worker.predict_timeouts and set(worker.predict_timeouts)=={1200.0}


def test_timeout_preserves_unknown_accuracy_and_recovers_owned_model(settings,tmp_path):
    worker=Worker('timeout_once');manifest=asyncio.run(execute(worker,settings,tmp_path))
    assert manifest['status']=='COMPLETED_WITH_ERRORS' and manifest['completed_cases']==8 and worker.loaded is None
    report=battery.analyze(tmp_path/'bundle')
    c=next(c for c in report['cells'] if c['axis']=='fact_count' and c['value']==1)
    assert c['unknown_accuracy']==1 and c['recall'] is None
    loads=[b for p,b in worker.calls if p=='/api/generate' and not b['prompt'] and b['keep_alive']=='5m']
    assert len(loads)==2


def test_invalid_responses_are_retained_in_pipeline_quality(settings,tmp_path):
    manifest=asyncio.run(execute(Worker('invalid'),settings,tmp_path))
    assert manifest['status']=='COMPLETED'
    report=battery.analyze(tmp_path/'bundle')
    assert all(c['recall']==0 for c in report['cells'] if c['axis']!='calibration')
    assert all(c['valid']==0 for c in report['cells'] if c['axis']!='calibration')


def test_cancellation_preserves_prefix_and_unloads(settings,tmp_path):
    worker=Worker('cancel')
    with pytest.raises(asyncio.CancelledError):asyncio.run(execute(worker,settings,tmp_path))
    manifest=json.loads((tmp_path/'bundle/manifest.json').read_text())
    assert manifest['status']=='CANCELLED' and worker.loaded is None
    assert battery.analyze(tmp_path/'bundle')['completed_cases']==1


@pytest.mark.parametrize('field',['execute','reviewed_lock_sha256','reviewed_hardware_sha256','reviewed_corpus_sha256','reviewed_config_sha256'])
def test_review_gates_precede_output_and_model_load(settings,tmp_path,field):
    async def scenario():
        worker=Worker();args=await inputs(worker,settings,tmp_path);args['execute']=True
        args[field]=False if field=='execute' else 'unreviewed'
        with pytest.raises(ValueError):await battery.run(tmp_path/'blocked',**args,settings=settings,transport=httpx.MockTransport(worker),provenance='synthetic')
        assert not (tmp_path/'blocked').exists() and worker.loaded is None
    asyncio.run(scenario())


def test_confirmation_requires_completed_full_development_freeze(settings,tmp_path):
    async def scenario():
        worker=Worker();args=await inputs(worker,settings,tmp_path)
        for extra in ({},{'allow_confirmation':True,'development_bundle':tmp_path/'missing'}):
            with pytest.raises((ValueError,FileNotFoundError)):
                await battery.run(tmp_path/'blocked',**args,execute=True,profile='full',split='confirmation',settings=settings,
                    transport=httpx.MockTransport(worker),provenance='synthetic',**extra)
        assert not (tmp_path/'blocked').exists()
    asyncio.run(scenario())


def test_full_profile_has_replayable_frontiers_and_confirmation(settings,tmp_path):
    worker=Worker();manifest=asyncio.run(execute(worker,settings,tmp_path,profile='full'))
    assert manifest['completed_cases']==216
    report=battery.analyze(tmp_path/'bundle')
    assert report['frontiers']['fact_count']['contiguous_observed_pass_through']==8
    assert report['frontiers']['background_chars']['contiguous_observed_pass_through']==1024
    async def confirm():
        args=await inputs(worker,settings,tmp_path)
        return await battery.run(tmp_path/'confirmation',**args,execute=True,profile='full',split='confirmation',
            allow_confirmation=True,development_bundle=tmp_path/'bundle',settings=settings,
            transport=httpx.MockTransport(worker),provenance='synthetic')
    assert asyncio.run(confirm())['completed_cases']==216
    assert battery.analyze(tmp_path/'confirmation')['split']=='confirmation'


def test_rehashed_native_budget_tampering_is_rejected(settings,tmp_path):
    asyncio.run(execute(Worker(),settings,tmp_path))
    output=tmp_path/'bundle';audit=output/'audit.jsonl'
    entries=[json.loads(l) for l in audit.read_text().splitlines()]
    next(e for e in entries if e['endpoint']=='/api/generate' and e['request']['prompt'])['request']['options']['num_ctx']=16384
    audit.write_text(''.join(json.dumps(e)+'\n' for e in entries))
    m=json.loads((output/'manifest.json').read_text());m['artifacts']['audit.jsonl']=digest(audit)
    (output/'manifest.json').write_text(json.dumps(m))
    with pytest.raises(ValueError,match='native generation controls'):battery.analyze(output)


def test_timeout_after_invalid_response_preserves_both_attempts(settings,tmp_path):
    worker=Worker('timeout_retry');asyncio.run(execute(worker,settings,tmp_path))
    report=battery.analyze(tmp_path/'bundle')
    c=next(c for c in report['cells'] if c['axis']=='fact_count' and c['value']==1)
    assert c['unknown_accuracy']==1 and c['scored']==0
    rows=[json.loads(l) for l in (tmp_path/'bundle/outcomes.jsonl').read_text().splitlines()]
    row=next(r for r in rows if r['status']=='operational_failure')
    assert len(row['attempts'])==2 and 'validation_feedback' in json.loads(row['attempts'][1]['prompt'])


def test_last_case_timeout_does_not_load_an_unused_model(settings,tmp_path):
    worker=Worker('timeout_last');asyncio.run(execute(worker,settings,tmp_path))
    assert battery.analyze(tmp_path/'bundle')['status']=='COMPLETED_WITH_ERRORS'
    loads=[b for p,b in worker.calls if p=='/api/generate' and not b['prompt'] and b['keep_alive']=='5m']
    assert len(loads)==1 and worker.loaded is None


def test_unsupported_schema_stops_and_preserves_diagnostic(settings,tmp_path):
    worker=Worker('unsupported')
    with pytest.raises(OllamaError):asyncio.run(execute(worker,settings,tmp_path))
    report=battery.analyze(tmp_path/'bundle')
    assert report['status']=='FAILED' and report['completed_cases']==1 and worker.loaded is None


def test_injected_http_cannot_claim_measured_hardware_evidence(settings,tmp_path):
    async def scenario():
        worker=Worker();args=await inputs(worker,settings,tmp_path)
        with pytest.raises(ValueError,match='synthetic'):
            await battery.run(tmp_path/'blocked',**args,execute=True,settings=settings,
                transport=httpx.MockTransport(worker),provenance='measured')
        assert not (tmp_path/'blocked').exists()
    asyncio.run(scenario())


@pytest.mark.parametrize('failure',['repeat_abort','output_limit'])
def test_aborted_or_truncated_generations_have_unknown_accuracy(settings,tmp_path,failure):
    worker=Worker(failure);manifest=asyncio.run(execute(worker,settings,tmp_path))
    assert manifest['status']=='COMPLETED_WITH_ERRORS' and worker.loaded is None
    report=battery.analyze(tmp_path/'bundle')
    for cell in report['cells']:
        if cell['axis']=='calibration':continue
        assert cell['unknown_accuracy']==1 and cell['scored']==0 and cell['recall'] is None
        assert cell['deadline_exact_success']['300']['successes']==0
