"""Compact-record fidelity and bounded response-format execution over mocked native HTTP."""
import asyncio
from copy import deepcopy
import json
from pathlib import Path

import httpx
import pytest

from test_capability_corpus import inventory
from benchmarks.extraction import capability_corpus as corpus
from benchmarks.extraction import format_codec as codec
from benchmarks.extraction import format_protocol as protocol
from benchmarks.extraction import format_runner as runner
from benchmarks.extraction import qualified_runner
from benchmarks.extraction.corpus import digest
from src.config import Settings
from src.extraction.claim_parser import ClaimValidationError, canonical
from src.models.claims import Candidates
from src.storage.claim_store import digest as record_digest


@pytest.mark.parametrize('output', codec.FORMATS)
def test_all_capability_labels_preserve_qualified_meaning_in_every_wire_format(output):
    for case in corpus.load()[0]:
        if not case['level']: continue
        rows = codec.encode(case['expected'], case['source'])
        result, mappings = codec.decode(codec.parse(codec.render(rows, output), output), case['source'], corpus.VOCABULARY)
        assert canonical(result.candidates.model_dump(mode='json')) == canonical(Candidates.model_validate(case['expected']).model_dump(mode='json')), case['id']
        assert mappings and not result.issues


@pytest.mark.parametrize('split', ['development', 'heldout'])
def test_reconciled_document_labels_roundtrip_without_inference_or_reannotation(split):
    selected, _, vocabulary, _ = qualified_runner.plan(split=split)
    for case, label in selected:
        rows = codec.encode(label['expected'], case.text)
        result, _ = codec.decode(codec.parse(codec.render(rows, 'yaml'), 'yaml'), case.text, vocabulary)
        assert canonical(result.candidates.model_dump(mode='json')) == canonical(Candidates.model_validate(label['expected']).model_dump(mode='json')), case.id


@pytest.mark.parametrize('output', codec.FORMATS)
def test_literals_and_delimiters_preserve_unicode_newlines_dates_and_boolean_words(output):
    text = 'α|β\\γ\n\t\r2026-12-09 on yes null \u2028 🧪'
    rows = [dict(type='TEXT', id='v1', text=text)]
    assert codec.parse(codec.render(rows, output), output) == rows
    assert codec.parse('records:\n- type: TEXT\n  id: v1\n  text: on\n', 'yaml')[0]['text'] == 'on'


def test_crlf_record_endings_do_not_change_escaped_literal_carriage_returns():
    rows = [dict(type='TEXT', id='v1', text='a\rb'), dict(type='TEXT', id='v2', text='c')]
    assert codec.parse(codec.render(rows, 'lines').replace('\n', '\r\n') + '\r\n', 'lines') == rows


@pytest.mark.parametrize('output', codec.FORMATS)
def test_explicit_empty_output_is_valid_but_does_not_erase_required_facts(output):
    case = protocol.plan()['cases'][0]
    attempt = {'result': {'response': codec.render([], output), 'error': None, 'done_reason': 'stop'}}
    result = protocol.evaluate(case, attempt, output, corpus.VOCABULARY)
    assert result['status'] == 'valid' and result['quality']['fn'] == 1 and not result['quality']['exact']


@pytest.mark.parametrize('text', ['records: &x []', 'records: [*x]', 'records: !!seq []',
    'records: []\nrecords: []', 'records: []\n---\nrecords: []',
    'records:\n- type: TEXT\n  id: v1\n  text: [nested]',
    'records:\n- type: TEXT\n  id: v1\n  text: x\n  text: y', '%YAML 1.2\n---\nrecords: []'])
def test_yaml_subset_rejects_aliases_tags_duplicates_documents_and_nested_values(text):
    with pytest.raises(ClaimValidationError): codec.parse(text, 'yaml')


@pytest.mark.parametrize('text', ['TEXT|v1|bad\\q', 'TEXT|v1|bad\\', 'TEXT|v1|x|extra',
    'TEXT|v1|x\n\nTEXT|v2|y', '```\nTEXT|v1|x\n```', '', 'TEXT|v1|raw\ttab'])
def test_lines_parser_never_repairs_ambiguous_or_incomplete_records(text):
    with pytest.raises(ClaimValidationError): codec.parse(text, 'lines')


@pytest.mark.parametrize('defect', ['duplicate', 'dangling', 'cycle', 'unowned', 'orphan', 'duplicate_scope', 'wrong_owner'])
def test_record_links_reject_ambiguous_ownership_and_silent_drops(defect):
    case = protocol.plan('seven')['cases'][4]
    rows = codec.encode(case['expected'], case['source'])
    if defect == 'duplicate': rows.append(deepcopy(next(r for r in rows if r['type'] == 'TEXT')))
    elif defect == 'dangling': next(r for r in rows if r['type'] == 'CLAIM')['object'] = 'missing'
    elif defect == 'cycle':
        key = next(r for r in rows if r['type'] == 'CLAIM')['object']
        rows.append(dict(type='GROUP', id='cycle', op='NOT', args='cycle'))
        next(r for r in rows if r['type'] == 'CLAIM')['object'] = 'cycle'
    elif defect == 'unowned': rows.append(dict(type='EVIDENCE', owner='unknown', quote=case['source']))
    elif defect == 'orphan': rows.append(dict(type='TEXT', id='unused', text='active'))
    elif defect == 'duplicate_scope': rows.append(deepcopy(next(r for r in rows if r['type'] == 'LINK')))
    else: rows.append(dict(type='ATTRIBUTION', owner=next(r['id'] for r in rows if r['type'] == 'TEXT'), text='active'))
    with pytest.raises(ClaimValidationError): codec.decode(rows, case['source'], corpus.VOCABULARY)


def test_quantity_nonfinite_and_source_hallucinations_are_rejected():
    case = protocol.plan('seven')['cases'][3]
    rows = codec.encode(case['expected'], case['source'])
    next(r for r in rows if r['type'] == 'QUANTITY')['amount'] = 'NaN'
    with pytest.raises(ClaimValidationError): codec.decode(rows, case['source'], corpus.VOCABULARY)

    case = protocol.plan()['cases'][0]
    rows = codec.encode(case['expected'], case['source'])
    next(r for r in rows if r['type'] == 'CLAIM')['subject'] = 'relation:made_of'
    with pytest.raises(ClaimValidationError): codec.decode(rows, case['source'], corpus.VOCABULARY)


def test_small_reference_graph_cannot_expand_exponentially_before_validation():
    source = 'Unit Wren is made of steel.'
    rows = [dict(type='CLAIM', id='c1', kind='description', subject='Unit Wren', relation='made_of',
        object='g7', modality='asserted', polarity='positive'), dict(type='TEXT', id='v1', text='steel'),
        dict(type='ATOM', id='a1', op='EQ', field='state', value='v1'),
        dict(type='EVIDENCE', owner='c1', quote=source)]
    for index in range(8):
        child = 'a1' if index == 0 else 'g' + str(index - 1)
        rows.append(dict(type='GROUP', id='g' + str(index), op='ALL', args=','.join([child] * 16)))
    with pytest.raises(ClaimValidationError, match='expanded node budget'):
        codec.decode(rows, source, corpus.VOCABULARY)


def test_ambiguous_evidence_widening_preserves_meaning_without_guessing_occurrences():
    source = 'A is steel. B is steel.'
    expected = dict(claims=[dict(kind='description', subject='A', relation='made_of',
        object={'type': 'text', 'text': 'steel'}, modality='asserted', evidence=[{'start': 0, 'end': len(source)}])], unresolved=[])
    rows = codec.encode(expected, source)
    evidence = next(r for r in rows if r['type'] == 'EVIDENCE')
    evidence['quote'] = 'steel'
    with pytest.raises(ClaimValidationError): codec.decode(rows, source, corpus.VOCABULARY)


def test_encoder_widens_repeated_pronoun_evidence_without_changing_binding_meaning():
    source = 'Operator Sam must inspect seals. They must log. They must file.'
    start = source.index('They')
    binding = dict(role='operator', mention='They', evidence={'start': start, 'end': start + 4},
        antecedents=[dict(mention='Operator Sam', evidence={'start': 0, 'end': len('Operator Sam')})])
    expected = dict(claims=[dict(kind='rule', subject='They', subject_binding='operator', relation='action',
        object={'type': 'text', 'text': 'log'}, modality='required', bindings=[binding],
        evidence=[{'start': 0, 'end': len(source)}])], unresolved=[])
    rows = codec.encode(expected, source)
    bid = next(r['id'] for r in rows if r['type'] == 'BINDING')
    quote = next(r['quote'] for r in rows if r['type'] == 'EVIDENCE' and r['owner'] == bid)
    assert quote != 'They' and source.count(quote) == 1
    result, _ = codec.decode(rows, source, corpus.VOCABULARY)
    assert canonical(result.candidates.model_dump(mode='json')) == canonical(Candidates.model_validate(expected).model_dump(mode='json'))


def test_plan_is_offline_fixed_request_all_candidates_and_distinct_native_constraint_arm(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    runner.main([])
    assert '5 candidates; 4 response arms; 20 cells; 60 first-pass cases' in capsys.readouterr().out
    assert not list(tmp_path.iterdir())
    plan = protocol.plan()
    assert len(plan['cells']) == 20 and plan['attempts_per_case'] == 1
    assert plan['output_tokens'] == 512 and plan['timeout_seconds'] == 60
    assert {c['format'] for c in plan['cells']} == set(codec.FORMATS)
    assert protocol.system('json', plan['vocabulary']) == protocol.system('json_schema', plan['vocabulary'])
    assert len({tuple(sorted(c['cases'])) for c in plan['cells']}) == 1
    assert all(c['split'] == 'development' for c in plan['cases'])
    assert protocol.plan('seven')['total_measured_predictions'] == 140


class Cluster:
    """Five installed synthetic artifacts with explicit native constraints and bounded replies."""
    def __init__(self, output, failure=None):
        self.output, self.failure, self.calls, self.timeouts = output, failure, [], []
        self.loaded = {'node1': None, 'node2': None}
        self.pool = {c['model']: c for c in protocol.candidates()}
        self.cases = {c['source']: c for c in protocol.plan('seven')['cases']}

    def installed(self, model):
        return dict(name=model, model=model, size=1000000000, digest=record_digest(model),
            details={'quantization_level': self.pool[model]['quantization']})

    def __call__(self, request):
        node = 'node1' if request.url.host == 'localhost' else 'node2'
        path = request.url.path
        body = json.loads(request.content) if request.method == 'POST' else None
        self.calls.append((node, path, body))
        if path == '/api/version': data = {'version': 'fixture'}
        elif path == '/api/tags': data = {'models': [self.installed(m) for m, c in self.pool.items() if c['node'] == node]}
        elif path == '/api/show':
            candidate = self.pool[body['model']]
            data = dict(template='fixture', parameters='presence_penalty 1.5', capabilities=['completion'] + (['thinking'] if candidate['thinking'] else []),
                details={'quantization_level': candidate['quantization']},
                model_info={'general.architecture': 'fixture', 'tokenizer.ggml.model': 'gpt2', 'fixture.context_length': 8192})
        elif path == '/api/ps': data = {'models': [] if self.loaded[node] is None else [self.installed(self.loaded[node]) | dict(size=1500000000, size_vram=0, context_length=8192)]}
        elif not body['prompt']:
            self.loaded[node] = None if body['keep_alive'] == 0 else body['model']
            data = dict(model=body['model'], response='', done=True)
        else:
            calibration = body.get('format') == corpus.CALIBRATION_SCHEMA
            if calibration: text = '{"ready":true}'
            else:
                self.timeouts.append(request.extensions['timeout']['read'])
                if self.failure == 'timeout': raise httpx.ReadTimeout('synthetic timeout', request=request)
                if self.failure == 'cancel': raise asyncio.CancelledError()
                if self.failure == 'unsupported': return httpx.Response(400, json={'error': 'synthetic unsupported schema'})
                if self.failure == 'repeat': return httpx.Response(500, json={'error': 'prediction aborted, token repeat limit reached'})
                case = self.cases[json.loads(body['prompt'])['message']]
                rows = [] if self.failure == 'empty' else codec.encode(case['expected'], case['source'])
                text = 'invalid' if self.failure == 'invalid' else codec.render(rows, self.output)
            data = dict(model=body['model'], response=text, done=True, done_reason='length' if self.failure == 'length' and not calibration else 'stop',
                prompt_eval_count=100, prompt_eval_cached_count=0, eval_count=10,
                total_duration=1000000, load_duration=0, prompt_eval_duration=500000, eval_duration=500000)
        return httpx.Response(200, json=data)


@pytest.fixture
def settings():
    return Settings(_env_file=None, node1_ollama_url='http://localhost:11434', node2_ollama_url='http://192.168.50.2:11434')


async def inputs(cluster, settings, directory, profile='screen'):
    lock = await runner.inspect(settings=settings, transport=httpx.MockTransport(cluster), provenance='synthetic')
    lock.update(reviewed=True, exclusive_roles=True, tokenizer_and_framing_reviewed=True)
    lockpath = directory / 'lock.json'; lockpath.write_text(json.dumps(lock))
    hw = {'roles': {role: {'worker': inventory()} for role in ('coordinator', 'worker')}}
    hw['roles']['coordinator']['worker']['identity'].update(hostname='coordinator', logical_cpus=8, affinity=list(range(8)), total_ram_bytes=16 * 1024**3)
    hwpath = directory / 'hardware.json'; hwpath.write_text(json.dumps(hw))
    return dict(lock_path=lockpath, hardware_path=hwpath, reviewed_lock_sha256=digest(lockpath),
        reviewed_hardware_sha256=digest(hwpath), reviewed_design_sha256=record_digest(protocol.plan(profile)))


async def execute(cluster, settings, directory, candidate='llama32-1b', profile='screen', **extra):
    args = await inputs(cluster, settings, directory, profile)
    return await runner.run(directory / 'bundle', candidate_id=candidate, output_format=cluster.output,
        execute=True, profile=profile, settings=settings, transport=httpx.MockTransport(cluster), provenance='synthetic', **args, **extra)


@pytest.mark.parametrize('candidate', [c['id'] for c in protocol.candidates()])
@pytest.mark.parametrize('output', codec.FORMATS)
def test_every_model_format_cell_preserves_native_controls_and_replays(settings, tmp_path, candidate, output):
    cluster = Cluster(output)
    result = asyncio.run(execute(cluster, settings, tmp_path, candidate))
    assert result['status'] == 'COMPLETED' and result['completed_cases'] == 3
    report = runner.analyze(tmp_path / 'bundle')
    assert report['exact_deliveries'] == 3 and report['selected_format'] is None
    assert all(v is None for v in cluster.loaded.values())
    assert set(cluster.timeouts) == {60.0}
    predictions = [b for n, path, b in cluster.calls if path == '/api/generate' and b.get('prompt') and b.get('format') != corpus.CALIBRATION_SCHEMA]
    assert len(predictions) == 3
    assert all(('format' in b) == (output == 'json_schema') and b['options']['num_predict'] == 512 for b in predictions)
    if candidate.startswith('qwen35'): assert all(b['think'] is False for b in predictions)


@pytest.mark.parametrize('failure', ['invalid', 'empty'])
def test_invalid_and_empty_deliveries_are_not_repaired_or_rewarded(settings, tmp_path, failure):
    cluster = Cluster('lines', failure)
    asyncio.run(execute(cluster, settings, tmp_path))
    report = runner.analyze(tmp_path / 'bundle')
    assert report['exact_deliveries'] == 0 and report['unknown_accuracy'] == 0
    assert len(cluster.timeouts) == 3
    assert all(v['successes'] == 0 for v in report['deadline_exact'].values())


@pytest.mark.parametrize('failure,exception', [('timeout', ValueError), ('length', ValueError), ('repeat', ValueError), ('unsupported', ValueError), ('cancel', asyncio.CancelledError)])
def test_operational_failures_preserve_unknown_accuracy_and_owned_cleanup(settings, tmp_path, failure, exception):
    cluster = Cluster('yaml', failure)
    with pytest.raises(exception): asyncio.run(execute(cluster, settings, tmp_path))
    report = runner.analyze(tmp_path / 'bundle')
    assert report['status'] in ('FAILED', 'CANCELLED') and all(v is None for v in cluster.loaded.values())
    if failure != 'cancel': assert report['unknown_accuracy'] == 1 and report['scored'] == 0


@pytest.mark.parametrize('field', ['execute', 'provenance', 'reviewed_lock_sha256', 'reviewed_hardware_sha256', 'reviewed_design_sha256'])
def test_review_gates_precede_any_model_load_or_output(settings, tmp_path, field):
    async def scenario():
        cluster = Cluster('json')
        args = await inputs(cluster, settings, tmp_path)
        args.update(execute=True, provenance='synthetic')
        args[field] = False if field == 'execute' else 'measured' if field == 'provenance' else 'unreviewed'
        with pytest.raises(ValueError): await runner.run(tmp_path / 'blocked', candidate_id='llama32-1b', output_format='json', settings=settings,
            transport=httpx.MockTransport(cluster), **args)
        assert not (tmp_path / 'blocked').exists() and not any(cluster.loaded.values())
    asyncio.run(scenario())


def test_seven_case_expansion_requires_matching_exact_reviewed_screen(settings, tmp_path):
    cluster = Cluster('json')
    asyncio.run(execute(cluster, settings, tmp_path))
    async def expanded():
        args = await inputs(cluster, settings, tmp_path, 'seven')
        with pytest.raises(ValueError, match='separate approval'):
            await runner.run(tmp_path / 'blocked', candidate_id='llama32-1b', output_format='json', execute=True, profile='seven',
                settings=settings, transport=httpx.MockTransport(cluster), provenance='synthetic', **args)
        return await runner.run(tmp_path / 'expanded', candidate_id='llama32-1b', output_format='json', execute=True, profile='seven',
            allow_expanded=True, screen_bundle=tmp_path / 'bundle', settings=settings,
            transport=httpx.MockTransport(cluster), provenance='synthetic', **args)
    assert asyncio.run(expanded())['completed_cases'] == 7
    assert runner.analyze(tmp_path / 'expanded')['exact_deliveries'] == 7


@pytest.mark.parametrize('tamper', ['grammar', 'null_format', 'role', 'tokens', 'source', 'reply', 'score'])
def test_rehashed_native_and_delivery_changes_are_rejected(settings, tmp_path, tamper):
    cluster = Cluster('yaml')
    asyncio.run(execute(cluster, settings, tmp_path))
    output = tmp_path / 'bundle'
    name = 'outcomes.jsonl' if tamper == 'score' else 'native.jsonl'
    path = output / name; entries = [json.loads(line) for line in path.read_text().splitlines()]
    if tamper == 'score': entries[0]['quality']['tp'] = 999
    else:
        entry = next(e for e in entries if e['endpoint'] == '/api/generate' and e['phase'] == 'cases')
        if tamper == 'grammar': entry['request']['format'] = 'json'
        elif tamper == 'null_format': entry['request']['format'] = None
        elif tamper == 'role': entry['node'] = 'node1'
        elif tamper == 'tokens': entry['request']['options']['num_predict'] = 2048
        elif tamper == 'source': entry['request']['prompt'] = '{"message":"altered"}'
        else: entry['response']['response'] = 'records: []'
    path.write_text(''.join(json.dumps(e) + '\n' for e in entries))
    manifest = json.loads((output / 'manifest.json').read_text()); manifest['artifacts'][name] = digest(path)
    (output / 'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError): runner.analyze(output)


def test_matched_formats_compare_without_cross_model_ranking(settings, tmp_path):
    paths = []
    for output in ('json', 'yaml'):
        directory = tmp_path / output; directory.mkdir()
        asyncio.run(execute(Cluster(output), settings, directory)); paths.append(directory / 'bundle')
    report = runner.compare(paths)
    assert report['selected_format'] is None and len(report['reports']) == 2
    with pytest.raises(ValueError): runner.compare([paths[0], paths[0]])
