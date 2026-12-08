"""Offline checks for guided transport, exact evidence and model-independent retries."""
import asyncio
import copy
import json
from types import SimpleNamespace

import pytest

from benchmarks.extraction import guided_extraction as guided
from benchmarks.extraction import qualified_runner as baseline
from src.extraction.claim_parser import ClaimValidationError, validate_response
from src.models.claims import Candidates


@pytest.fixture
def vocabulary():
    return baseline.plan()[2]


def candidate(source):
    return dict(claims=[dict(kind='description', subject='Valve Q', relation='made_of',
        object={'type': 'text', 'text': 'brass'}, modality='asserted', evidence=[{'quote': source}])], unresolved=[])


def reply(payload, **kwargs):
    return SimpleNamespace(response=json.dumps(payload), error=None, done_reason='stop', **kwargs)


@pytest.mark.parametrize('mode', ['quotes', 'offsets'])
def test_schema_and_both_worked_examples_match_real_contract(vocabulary, mode):
    schema = guided.output_schema(vocabulary, evidence_mode=mode)
    text = guided.instructions(vocabulary, evidence_mode=mode)
    examples = json.loads(text.split('Examples (invented, not answers): ')[1].split('\nVocabulary: ')[0])
    assert schema['$defs']['Claim']['properties']['relation']['enum'] == vocabulary['relations']
    for example in examples:
        normalized, _ = guided.resolve_evidence(example['output'], example['message'], evidence_mode=mode)
        assert validate_response(json.dumps(normalized), example['message'], vocabulary).candidates.claims
    assert ('quote' in schema['$defs']['Span']['properties']) == (mode == 'quotes')
    assert Candidates.model_json_schema()['$defs']['Span']['required'] == ['start', 'end']


def test_unicode_offsets_are_exact_and_input_is_not_mutated():
    source = 'α Valve Q is made of brass. 🧪'
    payload = candidate('Valve Q is made of brass.')
    old = copy.deepcopy(payload)
    result, mappings = guided.resolve_evidence(payload, source)
    span = result['claims'][0]['evidence'][0]
    assert source[span['start']:span['end']] == old['claims'][0]['evidence'][0]['quote']
    assert span['start'] == 2 and payload == old
    assert mappings[0]['path'] == '$.claims[0].evidence[0]'


@pytest.mark.parametrize('source,quote', [('aaa', 'aa'), ('x x', 'x'), ('abc', 'ABC'), ('abc', ''), ('abc', ' ')])
def test_quote_resolution_never_guesses_or_normalizes(source, quote):
    with pytest.raises(ClaimValidationError):
        guided.resolve_evidence({'evidence': {'quote': quote}}, source)


@pytest.mark.parametrize('span', [{'quote': 'x', 'start': 0}, {'start': 0, 'end': 1}, 'x', None])
def test_quote_transport_rejects_mixed_or_malformed_spans(span):
    with pytest.raises(ClaimValidationError):
        guided.resolve_evidence({'evidence': span}, 'x')


def test_nested_binding_and_unresolved_evidence_is_resolved():
    payload = {'bindings': [{'evidence': {'quote': 'blue'}, 'antecedents': [{'evidence': {'quote': 'red'}}]}],
               'unresolved': [{'evidence': {'quote': 'green'}}], 'unrelated': {'quote': 'left untouched'}}
    normalized, mappings = guided.resolve_evidence(payload, 'red blue green')
    assert normalized['bindings'][0]['antecedents'][0]['evidence'] == {'start': 0, 'end': 3}
    assert normalized['unresolved'][0]['evidence'] == {'start': 9, 'end': 14}
    assert len(mappings) == 3 and normalized['unrelated'] == payload['unrelated']


def test_actionable_retry_retains_previous_output_and_replaces_whole_response(vocabulary):
    source = 'Valve Q is made of brass.'
    invalid = candidate(source);invalid['claims'][0]['description'] = 'not a contract field'
    calls = []
    async def generate(prompt, system):
        calls.append(json.loads(prompt))
        return reply(invalid if len(calls) == 1 else candidate(source))
    result = asyncio.run(guided.GuidedExtractor(generate, vocabulary).extract(source))
    assert result.validation is not None and len(result.attempts) == 2
    assert result.errors[0][0]['field'] == 'claims.0.description'
    assert result.errors[0][0]['error'] == 'extra_forbidden'
    assert json.loads(calls[1]['previous_output']) == invalid
    assert calls[1]['message'] == source and 'validation_feedback' in calls[1]
    assert 'input' not in result.errors[0][0]


def test_quote_mapping_does_not_bypass_grounding(vocabulary):
    source = 'Valve Q is made of brass.'
    payload = candidate('Valve Q');calls = []
    async def generate(prompt, system):
        calls.append(prompt);return reply(payload)
    result = asyncio.run(guided.GuidedExtractor(generate, vocabulary).extract(source))
    assert result.validation is None and len(calls) == 2
    assert 'absent from its evidence' in result.errors[0][0]['message']


@pytest.mark.parametrize('status', ['truncated', 'prediction_aborted', 'duplicate_json'])
def test_exhausted_attempts_remain_failures(vocabulary, status):
    async def generate(prompt, system):
        r = reply({'claims': [], 'unresolved': []})
        if status == 'truncated': r.done_reason = 'length'
        if status == 'prediction_aborted': r.error = 'token_repeat_limit';r.response = None
        if status == 'duplicate_json': r.response = '{"claims":[],"claims":[]}'
        return r
    result = asyncio.run(guided.GuidedExtractor(generate, vocabulary).extract('A source.'))
    assert result.validation is None and len(result.errors) == len(result.attempts) == 2


def test_feedback_and_previous_response_fit_byte_budget(vocabulary):
    system = guided.instructions(vocabulary)
    prompt = guided.request_prompt('Valve Q is made of brass.', system,
        errors=[{'field': 'object', 'error': 'model_type'}], previous='🧪' * 20000)
    data = json.loads(prompt)
    assert len((system + prompt).encode()) <= guided.INPUT_BYTES
    assert data.get('previous_output_truncated', True)
    with pytest.raises(ValueError, match='input budget'):
        guided.request_prompt('x' * 2000, 'x' * guided.INPUT_BYTES)


@pytest.mark.parametrize('source', ['', ' ', '\x00', 'x' * 2001, None])
def test_bad_source_never_calls_model(vocabulary, source):
    async def generate(*args): raise AssertionError('must not generate')
    with pytest.raises(ValueError):
        asyncio.run(guided.GuidedExtractor(generate, vocabulary).extract(source))


def test_long_development_source_retains_actionable_feedback_within_budget(vocabulary):
    source = next(c.text for c, _ in baseline.plan()[0] if c.id == 'ex2-document-niosh-00')
    errors = [{'field': 'claims.0.' + 'x' * 100, 'error': 'model_type', 'message': 'm' * 140} for _ in range(4)]
    original = copy.deepcopy(errors)
    system = guided.instructions(vocabulary)
    prompt = guided.request_prompt(source, system, errors=errors, previous='x' * 60000)
    body = json.loads(prompt)
    assert body['message'] == source and body['validation_feedback'][0]['error'] == 'model_type'
    assert len((system + prompt).encode()) <= guided.INPUT_BYTES and errors == original
