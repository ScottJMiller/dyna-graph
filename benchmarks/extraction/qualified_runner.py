"""Separate qualified-claim baseline: plan by default, explicitly execute or replay.

No imports load private configuration or call models. Existing SPO runners,
annotations and published studies remain separate from qualified-claims-v2.
"""

import argparse
import asyncio
from dataclasses import asdict
from importlib.metadata import version
import json
import re
import statistics
from pathlib import Path
import shutil
import sys
from time import perf_counter
from types import SimpleNamespace

from benchmarks.extraction.corpus import DOCUMENT_CORPUS, digest, load_corpus, read_json, source_artifacts
from benchmarks.extraction.runner import safe_error, timestamp, write_json
from benchmarks.extraction.scoring import complete_sum, ratio, percentile
from src.config import get_settings
from src.extraction.claim_extractor import ClaimExtractor, instructions
from src.extraction.claim_parser import structural_scores, validate_response
from src.models.claims import Candidates
from src.network.ollama_client import OllamaClient, OllamaError, generation_evidence
from src.telemetry.profiler import process_rss

ROOT = Path(__file__).resolve().parents[2]
DIRECTORY = Path(__file__).with_name('qualified')
CODE_FILES = ('src/models/claims.py', 'src/extraction/claim_parser.py',
              'src/extraction/claim_extractor.py', 'src/network/ollama_client.py',
              'src/config.py', 'src/telemetry/profiler.py',
              'benchmarks/extraction/qualified_runner.py', 'benchmarks/extraction/corpus.py',
              'benchmarks/extraction/scoring.py', 'benchmarks/extraction/runner.py', 'requirements.txt')


def plan(directory=DIRECTORY, split='development'):
    """Pin all 30 source cases and draft labels without configuration or inference."""
    if split not in ('development', 'heldout'):
        raise ValueError('unknown split')
    directory = Path(directory)
    manifest = read_json(directory / 'manifest.json')
    if (manifest.get('protocol') != 'qualified-claims-v2' or type(manifest.get('version')) is not int or manifest.get('version') != 2
            or manifest.get('review_status') != 'reconciled-awaiting-confirmation'):
        raise ValueError('unsupported annotation protocol or review declaration')
    for name, key in [('annotations.jsonl', 'annotations_sha256'), ('vocabulary.json', 'vocabulary_sha256')]:
        if (directory / name).stat().st_size > 2_000_000 or digest(directory / name) != manifest[key]:
            raise ValueError('annotation or vocabulary checksum mismatch')
    cases, source_manifest = load_corpus(DOCUMENT_CORPUS)
    if (manifest['source_corpus_sha256'] != digest(DOCUMENT_CORPUS)
            or manifest['source_manifest_sha256'] != digest(DOCUMENT_CORPUS.with_name('corpus-manifest.json'))):
        raise ValueError('qualified labels changed source corpus identity')
    review_files(directory, manifest)
    vocabulary = read_json(directory / 'vocabulary.json')
    labels = [read_json_line(line) for line in (directory / 'annotations.jsonl').read_text().splitlines()]
    if len(labels) != len(cases) or manifest['cases'] != len(cases):
        raise ValueError('incomplete annotation coverage')
    for case, label in zip(cases, labels):
        if label['case_id'] != case.id or label.get('review_status') != 'reconciled-awaiting-confirmation':
            raise ValueError('duplicate, reordered or unreviewed annotation identity')
        report = validate_response(json.dumps(label['expected']), case.text, vocabulary)
        if report.issues:
            raise ValueError('gold annotation uses unmapped vocabulary or unbound roles')
    accepted = sum(label.get('human_decision') == 'accepted' for label in labels)
    if manifest.get('accepted_cases') != accepted or manifest.get('confirmation_cases') != len(labels) - accepted:
        raise ValueError('human decision counts disagree with reconciled labels')
    receipt = read_json(directory / 'reviews/reconciliation-2026-12-07.json')
    baseline = {row['case_id']: row for row in (read_json_line(line) for line in (directory / 'archive/v1/annotations.jsonl').read_text().splitlines())}
    for label in labels:
        submitted = receipt['submitted_decisions'].get(label['case_id'])
        expected_decision = 'accepted' if submitted == 'Accept' else 'reconciled-awaiting-confirmation'
        if submitted not in ('Accept', 'Revise') or label.get('human_decision') != expected_decision:
            raise ValueError('original human review decisions changed')
        if submitted == 'Accept' and Candidates.model_validate(label['expected']).model_dump() != Candidates.model_validate(baseline[label['case_id']]['expected']).model_dump():
            raise ValueError('an already accepted annotation changed without a new review')
    if manifest['claims'] != sum(len(label['expected']['claims']) for label in labels):
        raise ValueError('declared claim count differs from annotations')
    if manifest['unresolved'] != sum(len(label['expected']['unresolved']) for label in labels):
        raise ValueError('declared unresolved count differs from annotations')
    splits = {key: sum(case.split == key for case in cases) for key in ('development', 'heldout')}
    if manifest['splits'] != splits:
        raise ValueError('qualified split declaration differs from sources')
    return tuple((case, label) for case, label in zip(cases, labels) if case.split == split), manifest, vocabulary, source_manifest


def review_files(directory, manifest):
    """Pin the original human submission and v1 data without claiming v1 replay support."""
    directory = Path(directory)
    path = 'reviews/reconciliation-2026-12-07.json'
    if digest(directory / path) != manifest.get('reconciliation_sha256'):
        raise ValueError('reconciliation receipt checksum mismatch')
    receipt = read_json(directory / path)
    if receipt.get('version') != 1 or receipt.get('reconciled_annotations_sha256') != manifest['annotations_sha256']:
        raise ValueError('receipt does not identify the reconciled annotations')
    submitted = 'reviews/2026-12-07-submitted.md.txt'
    if receipt['submission']['path'] != submitted or digest(directory / submitted) != receipt['submission']['sha256']:
        raise ValueError('original human review changed')
    sections = re.split(r'^## (?=ex2-document-)', (directory / submitted).read_text(), flags=re.M)[1:]
    decisions = {section.splitlines()[0]: re.search(r'Review decision: \*\*([^*]+)', section).group(1) for section in sections}
    if decisions != receipt['submitted_decisions']:
        raise ValueError('receipt decisions differ from the preserved human submission')
    files = {path: directory / path, submitted: directory / submitted}
    if set(receipt['baseline']) != {'annotations.jsonl', 'vocabulary.json', 'manifest.json'}:
        raise ValueError('incomplete v1 input inventory')
    for name, sha in receipt['baseline'].items():
        target = 'archive/v1/' + name
        if digest(directory / target) != sha:
            raise ValueError('archived v1 input checksum mismatch')
        files[target] = directory / target
    return files


def reference_context(document):
    """Supply collection-specific same-document namespaces, never reference contents.

    These namespace policies belong to this five-document benchmark adapter.
    The generic parser defaults to unknown target identity without such context.
    """
    prefixes = {'fda': tuple(f'{i}-' for i in range(1, 9)),
                'osha': ('1910.',), 'faa': ('107.',)}.get(document['id'], ())
    return dict(document_id=document['id'], edition=document['edition'], local_reference_prefixes=prefixes)


def read_json_line(line):
    """Use the same finite, duplicate-free JSON boundary as raw model outputs."""
    from src.extraction.claim_parser import read_json as parse
    return parse(line)


def replay_attempts(case, attempts, vocabulary, context):
    """Use the actual extractor state machine for validation/correction replay."""
    if not 1 <= len(attempts) <= 2:
        raise ValueError('one or two attempts required')
    for attempt in attempts:
        for field in ('prompt_tokens', 'generated_tokens'):
            count = attempt[field]
            if count is not None and (type(count) is not int or count < 0):
                raise ValueError('invalid token counter')
        if type(attempt['latency_ms']) not in (int, float) or not 0 <= attempt['latency_ms'] < float('inf'):
            raise ValueError('invalid attempt latency')
        if attempt['error'] is not None:
            if (attempt['error'] != 'token_repeat_limit' or attempt['http_status'] != 500
                    or attempt['response'] is not None or attempt['prompt_tokens'] is not None
                    or attempt['generated_tokens'] is not None):
                raise ValueError('invalid repetition-abort evidence')
        elif attempt['http_status'] is not None:
            raise ValueError('unexpected HTTP status on valid generation')
    remaining = iter(attempts)
    used = []
    async def generate(_prompt, _system):
        attempt = next(remaining)
        used.append(attempt)
        return SimpleNamespace(**attempt)
    result = asyncio.run(ClaimExtractor(generate, vocabulary, max_retries=len(attempts) - 1).extract(case.text, source_context=context))
    if result.validation is None and len(attempts) != 2:
        raise ValueError('failed response omits its permitted correction attempt')
    if len(used) != len(attempts):
        raise ValueError('correction follows a valid response')
    return result


def score(expected, result, source):
    """Failed and explicit-unresolved outputs stay visible; neither counts as success by default."""
    gold = Candidates.model_validate(expected)
    parsed = None if result.validation is None else result.validation.candidates
    metrics = structural_scores(gold.claims, [] if parsed is None else parsed.claims)
    def unresolved_keys(items):
        return {(item.reason, source[item.evidence.start:item.evidence.end]) for item in items}
    required = unresolved_keys(gold.unresolved)
    actual = set() if parsed is None else unresolved_keys(parsed.unresolved)
    metrics.update(unresolved_required=len(required), unresolved_matched=len(required & actual),
                   unresolved_extra=len(actual - required))
    metrics['exact'] = bool(parsed is not None and not result.validation.issues and metrics['exact'] and required == actual)
    return metrics


def summarize_rows(rows, provenance):
    """Aggregate complete-claim structural fidelity, component diagnostics and all costs."""
    count = len(rows)
    if not count:
        raise ValueError('empty qualified run')
    tp, fp, fn = (sum(row['score'][key] for row in rows) for key in ('tp', 'fp', 'fn'))
    summary = dict(protocol='qualified-claims-v2', source=provenance, cases=count,
        valid_outputs=sum(row['status'] == 'valid' for row in rows),
        failed_outputs=sum(row['status'] != 'valid' for row in rows),
        tp=tp, fp=fp, fn=fn, precision=ratio(tp, tp + fp), recall=ratio(tp, tp + fn),
        f1=ratio(2 * tp, 2 * tp + fp + fn),
        exact_case_accuracy=sum(row['score']['exact'] for row in rows) / count,
        retries=sum(len(row['attempts']) - 1 for row in rows),
        prompt_tokens=complete_sum([row['prompt_tokens'] for row in rows]),
        generated_tokens=complete_sum([row['generated_tokens'] for row in rows]),
        prompt_counter_coverage=sum(row['prompt_tokens'] is not None for row in rows),
        generated_counter_coverage=sum(row['generated_tokens'] is not None for row in rows),
        mean_wall_ms=sum(row['wall_ms'] for row in rows) / count,
        median_wall_ms=statistics.median(row['wall_ms'] for row in rows),
        p95_wall_ms=percentile([row['wall_ms'] for row in rows], .95),
        first_request_wall_ms=rows[0]['wall_ms'],
        subsequent_median_wall_ms=statistics.median(row['wall_ms'] for row in rows[1:]) if count > 1 else None,
        sampled_coordinator_rss_max_bytes=max(row['coordinator_rss_bytes'] for row in rows) if all(row['coordinator_rss_bytes'] is not None for row in rows) else None,
        unresolved_required=sum(row['score']['unresolved_required'] for row in rows),
        unresolved_matched=sum(row['score']['unresolved_matched'] for row in rows),
        unresolved_extra=sum(row['score']['unresolved_extra'] for row in rows),
        worker_inference_ram_bytes=None,
        note='Reconciled-structure agreement only, not semantic truth, current law, admission, retention or answer accuracy. Draft annotation completeness requires human review; source references stay unresolved. Coordinator RSS samples are not peak worker memory.')
    summary['components'] = {
        component: {key: sum(row['score']['components'][component][key] for row in rows) for key in ('tp', 'fp', 'fn')}
        for component in rows[0]['score']['components']}
    return summary


def full_summary(rows, provenance):
    """Keep five correlated documents separate rather than pooling with SPO metrics."""
    result = summarize_rows(rows, provenance)
    result['by_document'] = {key: summarize_rows([row for row in rows if row['document_id'] == key], provenance)
                             for key in sorted({row['document_id'] for row in rows})}
    return result


async def run(output, *, directory=DIRECTORY, split='development', execute=False,
              reviewed_annotations_sha256=None, allow_heldout=False, settings=None,
              client=None, generate=None, provenance='measured', progress=None):
    """Execute an explicitly authorized fresh run; provider injection is synthetic-only."""
    selected, labels_manifest, vocabulary, sources_manifest = plan(directory, split)
    if execute is not True or reviewed_annotations_sha256 != labels_manifest['annotations_sha256']:
        raise ValueError('execution requires explicit approval and the reviewed annotation SHA-256')
    if split == 'heldout' and allow_heldout is not True:
        raise ValueError('heldout execution needs an extra opt-in')
    if provenance not in ('measured', 'synthetic') or (generate is not None and provenance != 'synthetic'):
        raise ValueError('injected generators must be explicitly synthetic')
    output = Path(output)
    if output.exists():
        raise FileExistsError('output must be a fresh directory')
    # Configuration is needed only by the current optional Ollama adapter.
    settings = get_settings() if settings is None and generate is None else settings
    source_catalogue = read_json(DOCUMENT_CORPUS.with_name('sources.json'))
    documents = {doc['id']: doc for doc in source_catalogue['documents']}
    contexts = {key: reference_context(doc) for key, doc in documents.items()}
    source_files = source_artifacts(DOCUMENT_CORPUS, sources_manifest)
    file_map = {name: DOCUMENT_CORPUS.parent / name for name in source_files}
    file_map.update({'annotations.jsonl': Path(directory) / 'annotations.jsonl',
                     'vocabulary.json': Path(directory) / 'vocabulary.json'})
    file_map.update(review_files(directory, labels_manifest))
    artifact_names = {'cases.jsonl', 'outcomes.jsonl', 'summary.json', 'system.txt', *file_map}
    manifest = dict(version=2, protocol='qualified-claims-v2', status='RUNNING', source=provenance,
        started_at=timestamp(), finished_at=None, split=split,
        labels=labels_manifest, source_corpus=sources_manifest,
        reviewed_annotations_sha256=reviewed_annotations_sha256,
        case_order=[case.id for case, _ in selected], completed_cases=0,
        code_sha256={name: digest(ROOT / name) for name in CODE_FILES},
        versions={name: version(name) for name in ('pydantic', 'httpx')},
        generation=dict(context_tokens=8192, max_tokens=2048, temperature=0, retries=1,
                        fallback=False, input_budget='UTF8 upper bound plus 128 framing bytes; current byte-BPE control only'),
        node=None, model=None, inventory=None, server_version=None,
        artifacts={}, failure=None)
    output.mkdir(parents=True, exist_ok=False)
    (output / 'system.txt').write_text(instructions(vocabulary) + '\n')
    for name, path in file_map.items():
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    (output / 'cases.jsonl').write_text(''.join(case.model_dump_json() + '\n' for case, _ in selected))
    write_json(output / 'manifest.json', manifest)
    owned = generate is None and client is None
    rows, current_case = [], None
    try:
        installed = None
        if generate is None:
            client = client or OllamaClient(settings, record_prediction_aborts=True)
            node, model = 'node2', settings.node_model('node2')
            manifest.update(node=node, model=model)
            manifest['generation']['num_thread'] = settings.node_threads(node)
            manifest['server_version'] = (await client.ping(node)).version
            inventory = await client.list_models(node)
            installed = next((item for item in inventory.models if item.name == model), None)
            if installed is None or not installed.digest or len(installed.digest) != 64:
                raise ValueError('configured model must have a pinned installed digest')
            manifest['inventory'] = asdict(installed)
            async def generate(prompt, system):
                return await client.generate_structured(prompt, system=system, node=node,
                                                        max_tokens=2048, context_tokens=8192)
        extractor = ClaimExtractor(generate, vocabulary)
        with (output / 'outcomes.jsonl').open('x') as stream:
            for case, label in selected:
                current_case = case.id
                start = perf_counter()
                result = await extractor.extract(case.text, source_context=contexts[case.source.document_id])
                elapsed = (perf_counter() - start) * 1000
                attempts = [generation_evidence(reply) for reply in result.attempts]
                if installed is not None and any(a['node'] != manifest['node'] or a['model'] != manifest['model'] for a in attempts):
                    raise ValueError('responding model/node changed')
                rss, rss_source = process_rss()
                row = dict(case_id=case.id, document_id=case.source.document_id,
                    status='failed' if result.validation is None else 'valid',
                    attempts=attempts, errors=list(result.errors),
                    records=[] if result.validation is None else list(result.validation.records),
                    issues=[] if result.validation is None else list(result.validation.issues),
                    score=score(label['expected'], result, case.text), wall_ms=elapsed,
                    prompt_tokens=complete_sum([a['prompt_tokens'] for a in attempts]),
                    generated_tokens=complete_sum([a['generated_tokens'] for a in attempts]),
                    coordinator_rss_bytes=rss, rss_source=rss_source)
                stream.write(json.dumps(row, allow_nan=False) + '\n')
                stream.flush()
                rows.append(row)
                manifest['completed_cases'] = len(rows)
                if progress:
                    progress(f'CASE {len(rows)}/{len(selected)} {case.id} {row["status"]}')
        if installed is not None:
            inventory = await client.list_models(manifest['node'])
            if next((item for item in inventory.models if item.name == manifest['model']), None) != installed:
                raise ValueError('installed model changed during evaluation')
        if any(digest(ROOT / name) != sha for name, sha in manifest['code_sha256'].items()):
            raise ValueError('implementation changed during evaluation')
        if plan(directory, split)[1] != labels_manifest:
            raise ValueError('labels changed during evaluation')
        write_json(output / 'summary.json', full_summary(rows, provenance))
        manifest['status'] = 'COMPLETED'
    except BaseException as exc:
        manifest['status'] = 'CANCELLED' if isinstance(exc, asyncio.CancelledError) else 'FAILED'
        manifest['failure'] = dict(case_id=current_case, attempts=[generation_evidence(a) for a in getattr(exc, 'attempts', ())], **safe_error(exc))
        raise
    finally:
        manifest['finished_at'] = timestamp()
        manifest['artifacts'] = {name: digest(output / name) for name in sorted(artifact_names) if (output / name).is_file()}
        write_json(output / 'manifest.json', manifest)
        if owned and client is not None:
            await client.__aexit__(None, None, None)
    return manifest


def analyze(output, *, directory=DIRECTORY):
    """Replay raw responses and require frozen sources/labels, order and accounting."""
    output = Path(output)
    manifest = read_json(output / 'manifest.json')
    if manifest.get('protocol') != 'qualified-claims-v2' or type(manifest.get('version')) is not int or manifest.get('version') != 2 or manifest.get('status') != 'COMPLETED':
        raise ValueError('analysis requires a completed qualified bundle')
    if manifest.get('source') not in ('synthetic', 'measured'):
        raise ValueError('unknown provenance')
    selected, labels_manifest, vocabulary, sources_manifest = plan(directory, manifest['split'])
    if (manifest['labels'] != labels_manifest or manifest['source_corpus'] != sources_manifest
            or manifest['reviewed_annotations_sha256'] != labels_manifest['annotations_sha256']):
        raise ValueError('frozen labels or source identity mismatch')
    originals = {name: DOCUMENT_CORPUS.parent / name for name in source_artifacts(DOCUMENT_CORPUS, sources_manifest)}
    originals.update({'annotations.jsonl': Path(directory) / 'annotations.jsonl', 'vocabulary.json': Path(directory) / 'vocabulary.json'})
    originals.update(review_files(directory, labels_manifest))
    if set(manifest['artifacts']) != {'cases.jsonl', 'outcomes.jsonl', 'summary.json', 'system.txt', *originals}:
        raise ValueError('incomplete artifact inventory')
    for name, sha in manifest['artifacts'].items():
        if digest(output / name) != sha or (name in originals and sha != digest(originals[name])):
            raise ValueError('artifact or frozen evidence checksum mismatch')
    if (output / 'system.txt').read_text() != instructions(vocabulary) + '\n':
        raise ValueError('recorded public extraction contract changed')
    cases = [read_json_line(line) for line in (output / 'cases.jsonl').read_text().splitlines()]
    if cases != [case.model_dump(mode='json') for case, _ in selected]:
        raise ValueError('selected sources changed')
    rows = [read_json_line(line) for line in (output / 'outcomes.jsonl').read_text().splitlines()]
    if ([row['case_id'] for row in rows] != [case.id for case, _ in selected]
            or manifest['case_order'] != [case.id for case, _ in selected] or manifest['completed_cases'] != len(rows)):
        raise ValueError('missing, duplicate or reordered outcomes')
    docs = {doc['id']: doc for doc in read_json(DOCUMENT_CORPUS.with_name('sources.json'))['documents']}
    for (case, label), row in zip(selected, rows):
        if row['document_id'] != case.source.document_id:
            raise ValueError('document identity changed')
        context = reference_context(docs[case.source.document_id])
        if manifest['source'] == 'measured' and any(a['node'] != manifest['node'] or a['model'] != manifest['model'] for a in row['attempts']):
            raise ValueError('attempt model/node identity changed')
        result = replay_attempts(case, row['attempts'], vocabulary, context)
        expected = dict(status='failed' if result.validation is None else 'valid', errors=list(result.errors),
                        records=[] if result.validation is None else list(result.validation.records),
                        issues=[] if result.validation is None else list(result.validation.issues),
                        score=score(label['expected'], result, case.text))
        if any(row[key] != value for key, value in expected.items()):
            raise ValueError('recorded validation/score differs from raw attempts')
        for field in ('prompt_tokens', 'generated_tokens'):
            if row[field] != complete_sum([a[field] for a in row['attempts']]):
                raise ValueError('token costs changed or were imputed')
        if type(row['wall_ms']) not in (int, float) or not 0 <= row['wall_ms'] < float('inf'):
            raise ValueError('invalid elapsed time')
        if row['wall_ms'] + 1 < sum(a['latency_ms'] for a in row['attempts']):
            raise ValueError('elapsed time omits an attempt')
        rss = row['coordinator_rss_bytes']
        if ((rss is not None and (type(rss) is not int or rss < 0))
                or row['rss_source'] not in ('linux_proc_statm', 'unavailable')
                or (rss is None) != (row['rss_source'] == 'unavailable')):
            raise ValueError('invalid RSS evidence')
    summary = full_summary(rows, manifest['source'])
    if summary != read_json(output / 'summary.json'):
        raise ValueError('summary differs from raw attempt replay')
    return summary


def main(argv=None):
    """No-action defaults; annotation review and held-out execution have distinct gates."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--split', choices=('development', 'heldout'), default='development')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--execute', action='store_true')
    group.add_argument('--analyze', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--reviewed-annotations-sha256')
    parser.add_argument('--allow-heldout', action='store_true')
    args = parser.parse_args(argv)
    try:
        if args.analyze:
            result = analyze(args.analyze)
            print(f'QUALIFIED ANALYSIS OK: source={result["source"]} cases={result["cases"]}')
            print(json.dumps(result, indent=2, allow_nan=False))
        elif args.execute:
            if args.output is None:
                raise ValueError('execution requires fresh --output')
            result = asyncio.run(run(args.output, split=args.split, execute=True,
                reviewed_annotations_sha256=args.reviewed_annotations_sha256,
                allow_heldout=args.allow_heldout, progress=lambda text: print(text, flush=True)))
            print('QUALIFIED BENCHMARK OK:', result['status'], result['completed_cases'])
        else:
            selected, manifest, _, _ = plan(split=args.split)
            print(f'PLAN ONLY: qualified-claims-v2 split={args.split} cases={len(selected)}; no model requests or output files')
            print('ANNOTATIONS SHA256:', manifest['annotations_sha256'])
            print('LABEL STATUS:', manifest['review_status'])
    except (OSError, ValueError, KeyError, TypeError, OllamaError) as exc:
        print('ERROR:', str(exc) if type(exc) in (ValueError, FileExistsError) else type(exc).__name__, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
