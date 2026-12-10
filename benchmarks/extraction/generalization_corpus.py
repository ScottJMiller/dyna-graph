"""Draft development expansion and offline coverage of the frozen microtask control.

No inference entry point, downloads, settings, graph writes or held-out execution.
Gold labels support review/scoring only; public_request excludes annotation data.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
from types import SimpleNamespace

from benchmarks.extraction import capability_corpus as controlled
from benchmarks.extraction import microtask_protocol as micro
from benchmarks.extraction import qualified_runner as qualified
from benchmarks.extraction.corpus import digest, read_json
from src.extraction.claim_parser import validate_response
from src.models.claims import Candidates
from src.storage.claim_store import digest as record_digest

ROOT=Path(__file__).resolve().parents[2]
DIRECTORY=Path(__file__).with_name('generalization')
PROTOCOL='extraction-generalization-corpus-v1'
STRATA={'supported_templates':6,'paraphrases':6,'qualifications':10,'robustness':8}
HASHING=dict(source_sha256='sha256-utf8-exact-v1',task_sha256='sha256-canonical-source-scope-v1')
REVIEW_FILES=('reviews/review-notes-001.md','reviews/reconciliation-001.json',
    'reviews/draft-001/cases.jsonl','reviews/draft-001/manifest.json','reviews/draft-001/corpus-review.md')
DEPENDENCIES=(
    'benchmarks/extraction/microtask_protocol.py','benchmarks/extraction/microtask_runner.py',
    'benchmarks/extraction/qualified/annotations.jsonl','benchmarks/extraction/qualified/vocabulary.json',
    'benchmarks/extraction/qualified/manifest.json','benchmarks/extraction/qualified/reviews/approval-2026-12-07.json',
    'benchmarks/extraction/documents/corpus.jsonl','benchmarks/extraction/documents/corpus-manifest.json',
    'benchmarks/extraction/documents/sources.json',
    *(f'benchmarks/extraction/documents/sources/{name}.txt' for name in ('osha','fda','niosh')))


def controls():
    """Describe the preserved measured configuration without reading private settings."""
    plan=micro.plan()
    return dict(arm='bundled_examples',candidate=next(c for c in plan['candidates'] if c['id']=='llama32-1b'),
        model_digest='22bc6b92eb0160c4629782fca05a9032c59d306ab2058b7dacc8a4644fbafa02',
        server_version='0.40.21',sampler=plan['sampler'],context_tokens=8192,
        timeout_seconds_per_passage=60,tokens_per_fact=128,system_sha256=record_digest(micro.system('bundled_examples')))


def load(directory=DIRECTORY):
    """Validate draft labels and inherited provenance, returning development cases only.

    The existing document verifier checks its complete archive/splits internally;
    only the 18 already-development excerpts enter this expansion. Nothing is
    relabeled as held-out or promoted to Accepted by passing these checks.
    """
    directory=Path(directory);manifest=read_json(directory/'manifest.json')
    if (manifest.get('protocol')!=PROTOCOL or manifest.get('revision')!=2 or manifest.get('review_status')!='draft-awaiting-human-review'
            or manifest.get('split')!='development' or manifest.get('new_synthetic_cases')!=30
            or manifest.get('anchor_cases')!=3 or manifest.get('document_cases')!=18 or manifest.get('total_cases')!=51):
        raise ValueError('draft development manifest required')
    if manifest.get('provenance_hashing')!=HASHING or set(manifest.get('review_artifacts',{}))!=set(REVIEW_FILES):
        raise ValueError('review/hash specification differs')
    for name,sha in manifest['review_artifacts'].items():
        path=directory/name
        if path.is_symlink() or not path.resolve().is_relative_to(directory.resolve()) or digest(path)!=sha:
            raise ValueError('review archive identity differs')
    reconciliation=read_json(directory/'reviews/reconciliation-001.json')
    if reconciliation.get('approval') is not False:
        raise ValueError('review recommendations do not establish final approval')
    if (set(manifest.get('dependencies',{}))!=set(DEPENDENCIES) or manifest.get('controls')!=controls()
            or manifest.get('anchor_design_sha256')!=record_digest(micro.plan())):
        raise ValueError('frozen baseline/reference inventory differs')
    for name,sha in manifest['dependencies'].items():
        path=ROOT/name
        if path.is_symlink() or not path.resolve().is_relative_to(ROOT) or digest(path)!=sha:
            raise ValueError('frozen dependency differs: '+name)
    path=directory/'cases.jsonl'
    if path.is_symlink() or path.stat().st_size>2_000_000 or digest(path)!=manifest['cases_sha256']:
        raise ValueError('draft case identity differs')
    cases=[];new=[qualified.read_json_line(line) for line in path.read_text().splitlines()]
    for case in new:
        if (set(case)!={'id','split','stratum','source','focus','expected','meaning_checks','pair','review_status'}
                or not re.fullmatch(r'gen-dev-[a-z0-9-]+',case['id']) or case['split']!='development'
                or case['review_status']!='draft-awaiting-human-review' or case['stratum'] not in STRATA
                or not isinstance(case['source'],str) or not 1<=len(case['source'])<=2000 or '\x00' in case['source']
                or case['focus'] is not None and (type(case['focus']) is not str or not case['focus'].strip())
                or not isinstance(case['meaning_checks'],list) or not 1<=len(case['meaning_checks'])<=6
                or any(type(c) is not str or not c.strip() for c in case['meaning_checks'])
                or case['pair'] not in (None,'material-alder','bound-alder','prohibition-alder')):
            raise ValueError('invalid new development case')
        cases.append(dict(case,vocabulary=controlled.VOCABULARY,source_context=None,
            provenance=dict(kind='authored-synthetic',**source_identity(case))))
    if len(new)!=30 or Counter(c['stratum'] for c in new)!=Counter(STRATA): raise ValueError('synthetic coverage differs')
    anchors=micro.plan()['cases']
    for anchor in anchors:
        cases.append(dict(id=anchor['id'],split='development',stratum='original_anchors',
            source=anchor['source'],focus=anchor['focus'],expected=anchor['expected'],
            vocabulary=controlled.VOCABULARY,source_context=None,review_status='previously-used-development-anchor',
            meaning_checks=['Original source and canonical annotation are unchanged; this is not a new independent observation.'],
            pair=None,provenance=dict(kind='original-microtask-anchor',**source_identity(anchor))))
    selected,_,vocabulary,_=qualified.plan(split='development')
    approval=read_json(ROOT/'benchmarks/extraction/qualified/reviews/approval-2026-12-07.json')
    if approval['decision']!='Accepted': raise ValueError('existing annotation approval missing')
    for name,sha in approval['artifacts'].items():
        if digest(ROOT/'benchmarks/extraction/qualified'/name)!=sha: raise ValueError('accepted document bytes differ')
    registry=read_json(ROOT/'benchmarks/extraction/documents/sources.json')
    documents={d['id']:d for d in registry['documents']}
    if len(selected)!=18: raise ValueError('development document count differs')
    for source,label in selected:
        document=documents[source.source.document_id]
        if document['id'] not in ('osha','fda','niosh') or source.split!='development': raise ValueError('held-out source in development expansion')
        ref=source.source.model_dump(mode='json')
        snapshot=ROOT/'benchmarks/extraction/documents'/document['snapshot_path']
        if snapshot.read_text()[ref['start']:ref['end']]!=source.text: raise ValueError('source offsets differ')
        cases.append(dict(id=source.id,split='development',stratum='documents_'+document['id'],
            source=source.text,focus=None,expected=label['expected'],vocabulary=vocabulary,
            source_context=qualified.reference_context(document),review_status='existing-labels-accepted-inclusion-pending',
            meaning_checks=source.meaning_checks or ['Check complete assertion coverage and exact ownership of qualifiers, references and bindings against the accepted labels.'],pair=None,
            provenance=dict(kind='existing-document',**source_identity(dict(source=source.text,focus=None)),**ref,title=document['title'],edition=document['edition'],
                url=document['url'],snapshot_sha256=document['snapshot_sha256'],
                annotation_sha256=manifest['dependencies']['benchmarks/extraction/qualified/annotations.jsonl'])))
    if len(cases)!=51 or len({c['id'] for c in cases})!=51: raise ValueError('case identities differ')
    for case in cases:
        result=validate_response(json.dumps(case['expected']),case['source'],case['vocabulary'],source_context=case['source_context'])
        if result.issues: raise ValueError('unmapped gold vocabulary/binding: '+case['id'])
    return cases,manifest


def public_request(case):
    """Expose source/scope only; annotations, expected counts and provenance stay controller-side."""
    return dict(message=case['source'],task_scope=case['focus'])


def source_identity(case):
    """Separate exact source bytes from scope-sensitive logical task identity.

    The task hash is not an inference-cache key: a future cache must also bind
    model/runtime, prompt, schema, vocabulary, sampler and source context.
    """
    return dict(source_sha256=hashlib.sha256(case['source'].encode('utf-8')).hexdigest(),
        task_sha256=record_digest(public_request(case)))


def coverage(directory=DIRECTORY):
    """Measure frozen routing and parser delivery offline, not hypothetical model quality."""
    cases,manifest=load(directory);rows=[];groups=defaultdict(Counter)
    for case in cases:
        result=micro.deterministic(case['source'],case['vocabulary'],case['focus'])
        quality=qualified.score(case['expected'],SimpleNamespace(validation=result),case['source'])
        row=dict(id=case['id'],stratum=case['stratum'],routed=result is not None,
            status='valid' if result is not None else 'abstained',quality=quality)
        rows.append(row);count=groups[case['stratum']]
        count['cases']+=1;count['routed']+=row['routed'];count['abstained']+=not row['routed'];count['exact']+=quality['exact']
    routed=sum(r['routed'] for r in rows)
    return dict(protocol=PROTOCOL,review_status=manifest['review_status'],cases=len(rows),routed=routed,
        abstained=len(rows)-routed,routing_coverage=routed/len(rows),
        exact=sum(r['quality']['exact'] for r in rows),by_stratum=dict(groups),rows=rows,prediction_requests=0,
        note='Provisional draft-label parser/coverage diagnostics, not model accuracy. No routing from labels; no held-out inference.')


def review(directory=DIRECTORY):
    """Render human-review cards from draft labels and unchanged source references."""
    cases,_=load(directory)
    reconciliation=read_json(Path(directory)/'reviews/reconciliation-001.json')
    lines=['# Broader extraction corpus — development review','',
        'Status: **Draft; review required.** Passing mechanical checks does not accept these annotations.',
        '', 'Review 30 new synthetic annotations and inclusion of three original anchors plus 18 already-accepted document excerpts. Original document labels and source snapshots are unchanged. NASA/FAA and capability confirmation families are not included. All cases are development material, not a new held-out test.',
        '', 'For each card, check that required facts are complete, supported and correctly qualified, and that unresolved/no-assertion decisions are justified. Meaning checks are manual prompts, not separate scored labels. The complete canonical claims and unresolved fragments are scored. Update Decision to Accept/Revise and record corrections; annotation changes require reconciliation into JSON plus a new manifest hash before measurements.',
        '', 'Document provenance is controller-owned context, not a claim inferred from the excerpt. Local evidence offsets index the displayed source; provenance start/end identify that excerpt in its normalized document snapshot. No live legal/medical applicability is asserted.',
        '', 'Revision 2 reconciles [submitted notes](reviews/review-notes-001.md); see [reconciliation](reconciliation.md). Recommendations are not final acceptance. source_sha256 hashes exact UTF-8 source bytes with no appended newline. task_sha256 hashes canonical JSON containing message and task_scope; it is not a complete inference-cache key. Draft-001 cards/data are archived for the original JSON-string hashes. Claim evidence granularity and semantic scoring are unchanged.','']
    for case in cases:
        compact=Candidates.model_validate(case['expected']).model_dump(mode='json',exclude_defaults=True)
        lines += [f"## {case['id']}",'',f"Stratum: `{case['stratum']}`. Label status: `{case['review_status']}`.",
            '',f"Task scope: `{case['focus'] or 'all assertions'}`.",'','**Source**','', '```text',case['source'],'```','',
            '**Provenance**','', '```json',json.dumps(case['provenance'],ensure_ascii=False,indent=2),'```','',
            '**Required facts / unresolved fragments**','', '```json',json.dumps(compact,ensure_ascii=False,indent=2),'```','',
            '**Meaning checks — manual, not separately scored**','']
        lines += ['- '+check for check in case['meaning_checks']]
        if case['pair']:lines += ['',f"Equivalent-meaning comparison group: `{case['pair']}`. Source evidence may differ."]
        lines += ['', '**Inclusion / new-label decision:** Pending','', '**Review notes:**','',
            reconciliation['case_notes'].get(case['id'],'')+'\n']
    return '\n'.join(lines)


def main(argv=None):
    """Validate, display routing coverage or render review text; never execute inference."""
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--directory',type=Path,default=DIRECTORY)
    mode=parser.add_mutually_exclusive_group();mode.add_argument('--coverage',action='store_true');mode.add_argument('--review',action='store_true')
    args=parser.parse_args(argv)
    if args.review:print(review(args.directory))
    elif args.coverage:
        report=coverage(args.directory)
        print('OFFLINE COVERAGE:',json.dumps({k:v for k,v in report.items() if k!='rows'},indent=2))
    else:
        cases,manifest=load(args.directory)
        print('CORPUS CHECK OK: 51 development cases; 30 new synthetic + 3 original anchors + 18 accepted document excerpts')
        print('REVIEW STATUS:',manifest['review_status'])
        print('No inference, downloads, graph writes or new held-out evaluation.')


if __name__=='__main__':main()
