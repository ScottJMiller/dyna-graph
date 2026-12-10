"""Review data integrity, qualifier fidelity and honest frozen-control coverage."""
from copy import deepcopy
import hashlib
import json
import re
from pathlib import Path
import shutil
import sqlite3
from types import SimpleNamespace

import httpx
import pytest

from benchmarks.extraction import generalization_corpus as corpus
from benchmarks.extraction import microtask_protocol as micro, qualified_runner as scorer
from benchmarks.extraction.corpus import digest
from src.extraction.claim_parser import canonical, validate_response
from src.storage.claim_store import encode


@pytest.fixture(scope='module')
def cases():return corpus.load()[0]


def case(cases,slug):return next(c for c in cases if c['id']=='gen-dev-'+slug)


def test_default_plan_is_offline_and_creates_no_settings_models_databases_or_files(tmp_path,monkeypatch,capsys):
    def forbidden(*args,**kwargs):raise AssertionError('offline operation attempted external state')
    monkeypatch.chdir(tmp_path);monkeypatch.setattr(sqlite3,'connect',forbidden)
    monkeypatch.setattr(httpx.AsyncClient,'request',forbidden)
    import src.config
    monkeypatch.setattr(src.config,'get_settings',forbidden)
    corpus.main([])
    output=capsys.readouterr().out
    assert '51 development cases' in output and 'draft-awaiting-human-review' in output
    assert not list(tmp_path.iterdir())


def test_sources_labels_and_per_track_vocabularies_validate_without_claiming_human_acceptance(cases):
    assert len(cases)==len({c['id'] for c in cases})==51
    for item in cases:
        result=validate_response(json.dumps(item['expected']),item['source'],item['vocabulary'],source_context=item['source_context'])
        assert not result.issues,item['id']
        assert item['meaning_checks'] and item['review_status']!='Accepted'
    assert corpus.load()[1]['review_status']=='draft-awaiting-human-review'


def test_frozen_router_coverage_counts_all_abstentions_and_negative_cases(cases):
    result=corpus.coverage()
    assert (result['cases'],result['routed'],result['abstained'],result['exact'])==(51,9,42,9)
    assert result['prediction_requests']==0
    assert result['by_stratum']['paraphrases']['routed']==0
    assert all(not row['quality']['exact'] for row in result['rows'] if not row['routed'])
    noise=next(row for row in result['rows'] if row['id']=='gen-dev-formatting-noise')
    assert noise['quality']['fn']==0 and not noise['quality']['exact']


def test_no_heldout_or_confirmation_sources_are_reclassified_as_development(cases):
    assert {c['split'] for c in cases}=={'development'}
    docs=[c for c in cases if c['provenance']['kind']=='existing-document']
    assert len(docs)==18 and {c['provenance']['document_id'] for c in docs}=={'osha','fda','niosh'}
    assert not any('confirmation' in c['id'] or 'heldout' in c['id'] for c in cases)


def test_original_anchors_labels_prompt_and_candidate_are_unchanged(cases):
    plan=micro.plan();actual={c['id']:c for c in cases if c['stratum']=='original_anchors'}
    for old in plan['cases']:
        assert all(actual[old['id']][key]==old[key] for key in ('source','focus','expected'))
    frozen=corpus.load()[1]['controls']
    assert frozen['arm']=='bundled_examples' and frozen['candidate']['model']=='llama3.2:1b-instruct-q4_K_M'
    assert frozen['candidate']['threads']==4 and frozen['sampler']==plan['sampler']
    assert frozen['timeout_seconds_per_passage']==60 and frozen['tokens_per_fact']==128


def test_equivalent_meaning_pairs_keep_exact_source_fields_and_canonical_labels(cases):
    pairs={}
    for item in cases:
        if item['pair']:
            pairs.setdefault(item['pair'],[]).append(canonical(item['expected']))
    assert set(pairs)=={'material-alder','bound-alder','prohibition-alder'}
    assert all(len(values)>1 and all(v==values[0] for v in values) for values in pairs.values())


def test_document_provenance_has_two_distinct_coordinate_systems_and_original_editions(cases):
    for item in cases:
        p=item['provenance']
        if p['kind']!='existing-document':continue
        text=(corpus.ROOT/f"benchmarks/extraction/documents/sources/{p['document_id']}.txt").read_text()
        assert text[p['start']:p['end']]==item['source']
        assert p['edition']==item['source_context']['edition'] and p['url'].startswith('https://')
        for claim in item['expected']['claims']:
            assert all(0<=s['start']<s['end']<=len(item['source']) for s in claim['evidence'])


def test_public_request_never_transports_gold_case_ids_expected_counts_or_provenance(cases):
    for item in cases:
        assert corpus.public_request(item)==dict(message=item['source'],task_scope=item['focus'])
        altered=deepcopy(item);altered['expected']={'claims':[],'unresolved':[]};altered['id']='secret'
        assert corpus.public_request(altered)==corpus.public_request(item)


@pytest.mark.parametrize('defect',['drop_scope','swap_ownership','reverse_bound','lose_negation','drop_fact'])
def test_grounded_semantic_losses_still_fail_unchanged_complete_claim_scoring(cases,defect):
    item=case(cases,'two-owner-conditions' if defect=='swap_ownership' else 'negative-description' if defect=='lose_negation' else 'mixed-template')
    payload=deepcopy(item['expected'])
    if defect=='drop_scope':payload['claims'][0]['scope']=None
    elif defect=='swap_ownership':payload['claims'][0]['scope'],payload['claims'][1]['scope']=payload['claims'][1]['scope'],payload['claims'][0]['scope']
    elif defect=='reverse_bound':payload['claims'][0]['object']['op']='GE'
    elif defect=='lose_negation':payload['claims'][0]['polarity']='positive'
    else:payload['claims']=payload['claims'][:1]
    validation=validate_response(json.dumps(payload),item['source'],item['vocabulary'])
    assert not scorer.score(item['expected'],SimpleNamespace(validation=validation),item['source'])['exact']


def test_unknown_value_and_unknown_named_entity_have_different_required_outcomes(cases):
    missing=case(cases,'unknown-material');named=case(cases,'unknown-proper-name')
    assert not missing['expected']['claims'] and missing['expected']['unresolved'][0]['reason']=='unspecified'
    assert named['expected']['claims'][0]['subject']=='Unknown Sensor'
    assert micro.route(named['source'])==[]  # Exposes the frozen broad lexical blocklist's false abstention.


def test_clear_and_ambiguous_pronouns_preserve_different_binding_requirements(cases):
    clear=case(cases,'clear-pronoun')['expected'];ambiguous=case(cases,'ambiguous-pronoun')['expected']
    assert clear['claims'][1]['subject']=='They' and clear['claims'][1]['bindings'][0]['antecedents'][0]['mention']=='Operator Mina'
    assert len(ambiguous['claims'])==2 and ambiguous['unresolved'][0]['reason']=='ambiguous'


def test_independent_prohibition_and_shared_condition_are_not_equivalent(cases):
    separate=case(cases,'mixed-template')['expected']['claims'][1]
    shared=case(cases,'shared-condition')['expected']['claims'][1]
    assert separate['scope'] is None and shared['scope']['value']['text']=='active'
    assert separate['modality']==shared['modality']=='prohibited'


def test_review_cards_cover_every_case_and_keep_manual_prompts_out_of_scoring(cases):
    document=(corpus.DIRECTORY/'corpus-review.md').read_text()
    for item in cases:assert document.count('## '+item['id']+'\n')==1
    assert 'manual prompts, not separate scored labels' in document
    decisions=re.findall(r'\*\*Inclusion / new-label decision:\*\* (\w+)',document)
    assert len(decisions)==51 and set(decisions)<={'Pending','Accept','Revise'}
    item=case(cases,'material-template');altered=deepcopy(item);altered['meaning_checks']=['Reworded human prompt.']
    assert corpus.public_request(item)==corpus.public_request(altered)


def copy_corpus(tmp_path):
    directory=tmp_path/'corpus';shutil.copytree(corpus.DIRECTORY,directory);return directory


@pytest.mark.parametrize('defect',['duplicate_id','heldout','missing_checks','bad_span','invented_subject','extra_field','fake_acceptance','wrong_baseline','unsafe_dependency'])
def test_rehashed_draft_damage_cannot_bypass_schema_source_and_freeze_checks(tmp_path,defect):
    directory=copy_corpus(tmp_path);path=directory/'cases.jsonl'
    rows=[json.loads(l) for l in path.read_text().splitlines()]
    manifest=json.loads((directory/'manifest.json').read_text())
    if defect=='duplicate_id':rows[1]['id']=rows[0]['id']
    elif defect=='heldout':rows[0]['split']='heldout'
    elif defect=='missing_checks':rows[0]['meaning_checks']=[]
    elif defect=='bad_span':rows[0]['expected']['claims'][0]['evidence'][0]['end']=9999
    elif defect=='invented_subject':rows[0]['expected']['claims'][0]['subject']='Invented Entity'
    elif defect=='extra_field':rows[0]['trusted']=True
    elif defect=='fake_acceptance':manifest['review_status']='Accepted'
    elif defect=='wrong_baseline':manifest['controls']['candidate']['model']='other'
    else:manifest['dependencies']['../../outside']='0'*64
    path.write_text(''.join(json.dumps(r)+'\n' for r in rows));manifest['cases_sha256']=digest(path)
    (directory/'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError):corpus.load(directory)


def test_file_checksum_and_symlink_boundaries_fail_before_case_loading(tmp_path):
    directory=copy_corpus(tmp_path);path=directory/'cases.jsonl';original=path.read_text();path.write_text(original+'\n')
    with pytest.raises(ValueError,match='identity'):corpus.load(directory)
    path.unlink();path.symlink_to(corpus.DIRECTORY/'cases.jsonl')
    with pytest.raises(ValueError,match='identity'):corpus.load(directory)


@pytest.mark.parametrize('argument',['--execute','--heldout'])
def test_this_stage_has_no_inference_or_heldout_execution_entry_point(argument):
    with pytest.raises(SystemExit) as exc:corpus.main([argument])
    assert exc.value.code==2


def test_source_hashes_are_exact_utf8_bytes_and_task_hashes_have_explicit_encoding(cases):
    for item in cases:
        assert item['provenance']['source_sha256']==hashlib.sha256(item['source'].encode('utf-8')).hexdigest()
        assert item['provenance']['task_sha256']==hashlib.sha256(encode(corpus.public_request(item)).encode('utf-8')).hexdigest()
    source='α\r\nβ 🧪'
    record=dict(source=source,focus=None)
    assert corpus.source_identity(record)['source_sha256']==hashlib.sha256(source.encode('utf-8')).hexdigest()
    assert corpus.source_identity(record)['source_sha256']!=hashlib.sha256((source+'\n').encode('utf-8')).hexdigest()


def test_same_source_different_scope_has_distinct_task_identity(cases):
    all_facts=case(cases,'two-materials-template');scoped=case(cases,'focus-multiple-subjects')
    assert all_facts['source']==scoped['source']
    assert all_facts['provenance']['source_sha256']==scoped['provenance']['source_sha256']
    assert all_facts['provenance']['task_sha256']!=scoped['provenance']['task_sha256']


def test_reconciliation_preserves_old_hashes_sources_gold_and_aliases(cases):
    folder=corpus.DIRECTORY/'reviews';receipt=json.loads((folder/'reconciliation-001.json').read_text())
    before=[json.loads(l) for l in (folder/'draft-001/cases.jsonl').read_text().splitlines()]
    now={c['id']:c for c in cases}
    archived_cards=(folder/'draft-001/corpus-review.md').read_text()
    for old in before:
        new=now[receipt['aliases'].get(old['id'],old['id'])]
        assert old['source']==new['source'] and old['focus']==new['focus'] and old['expected']==new['expected']
        assert hashlib.sha256(encode(old['source']).encode('utf-8')).hexdigest() in archived_cards
    assert not receipt['approval'] and 'gen-dev-router-unsupported-tail' in now
    assert 'gen-dev-unsupported-after-supported' not in now


def test_pronoun_binding_keys_are_normalized_but_surface_replacement_is_not(cases):
    item=case(cases,'clear-pronoun');renamed=deepcopy(item['expected'])
    renamed['claims'][1]['subject_binding']='reader_local_name'
    renamed['claims'][1]['bindings'][0]['role']='reader_local_name'
    value=validate_response(json.dumps(renamed),item['source'],item['vocabulary'])
    assert scorer.score(item['expected'],SimpleNamespace(validation=value),item['source'])['exact']
    replaced=deepcopy(item['expected']);replaced['claims'][1]['subject']='Operator Mina'
    replaced['claims'][1]['subject_binding']=None;replaced['claims'][1]['bindings']=[]
    value=validate_response(json.dumps(replaced),item['source'],item['vocabulary'])
    assert not scorer.score(item['expected'],SimpleNamespace(validation=value),item['source'])['exact']


def test_tighter_valid_evidence_does_not_silently_create_a_span_matching_metric(cases):
    item=case(cases,'two-materials-template');tight=deepcopy(item['expected'])
    first_end=item['source'].index('.')+1
    tight['claims'][0]['evidence']=[dict(start=0,end=first_end)]
    tight['claims'][1]['evidence']=[dict(start=first_end+1,end=len(item['source']))]
    value=validate_response(json.dumps(tight),item['source'],item['vocabulary'])
    assert scorer.score(item['expected'],SimpleNamespace(validation=value),item['source'])['exact']


def test_rehashed_review_recommendations_cannot_manufacture_final_approval(tmp_path):
    directory=copy_corpus(tmp_path);path=directory/'reviews/reconciliation-001.json'
    receipt=json.loads(path.read_text());receipt['approval']=True;path.write_text(json.dumps(receipt))
    manifest=json.loads((directory/'manifest.json').read_text())
    manifest['review_artifacts']['reviews/reconciliation-001.json']=digest(path)
    (directory/'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError,match='final approval'):corpus.load(directory)
