"""Plan or explicitly execute the existing Ollama extractor on a frozen corpus.

No imports or plan-only commands load private settings, contact models or write
artifacts. The benchmark never opens an application or evidence database.
"""

import argparse
import asyncio
from dataclasses import asdict
from datetime import datetime, timezone
from importlib.metadata import version
import json
import shutil
from pathlib import Path
from types import SimpleNamespace
import sys
from time import perf_counter

from benchmarks.extraction.corpus import (DEFAULT_CORPUS, DOCUMENT_CORPUS, Case, digest,
                                          load_corpus, parse_json, read_json, source_artifacts)
from benchmarks.extraction.scoring import complete_sum, score_case, summarize
from src.config import get_settings
from src.extraction.extractor import ExtractionError, Extractor, parse_extraction
from src.extraction.parser import GraphParseError
from src.models.schemas import AgentMessage
from src.network.ollama_client import OllamaClient, OllamaError, generation_evidence
from src.telemetry.profiler import process_rss

ROOT = Path(__file__).resolve().parents[2]
CODE_FILES = (
    'benchmarks/__init__.py', 'benchmarks/extraction/__init__.py',
    'benchmarks/extraction/corpus.py', 'benchmarks/extraction/scoring.py',
    'benchmarks/extraction/runner.py', 'src/config.py', 'src/models/schemas.py',
    'src/extraction/extractor.py', 'src/extraction/parser.py',
    'src/network/ollama_client.py', 'src/telemetry/profiler.py', 'requirements.txt',
)


def write_json(path, value):
    """Replace small metadata atomically; refuse NaN/Infinity serialization."""
    path = Path(path)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')
    temporary.replace(path)


def timestamp():
    """Use explicit UTC timestamps in evidence rather than local clock strings."""
    return datetime.now(timezone.utc).isoformat()


def plan(corpus=DEFAULT_CORPUS, split='development'):
    """Validate all labels and return selected cases without inference or side effects."""
    if split not in ('development', 'heldout'):
        raise ValueError('split must be development or heldout')
    cases, manifest = load_corpus(corpus)
    selected = tuple(case for case in cases if case.split == split)
    if not selected:
        raise ValueError('selected split is empty')
    return selected, manifest


def safe_error(error):
    """Keep failure identity without publishing endpoint URLs or private settings."""
    if isinstance(error, OllamaError):
        return dict(type='OllamaError', kind=error.kind, status=error.status_code,
                    latency_ms=error.latency_ms)
    return dict(type=type(error).__name__)


def validate_attempts(case, attempts, node, model):
    """Replay production parsing and bounded corrections from saved raw responses."""
    if not 1 <= len(attempts) <= 2:
        raise ValueError('an extraction must retain one or two attempts')
    graph = None
    errors = []
    message = AgentMessage(agent_id='benchmark-source', content=case.text)
    for index, attempt in enumerate(attempts):
        if attempt['node'] != node or attempt['model'] != model:
            raise ValueError('attempt changed node/model identity')
        latency = attempt['latency_ms']
        if type(latency) not in (int, float) or not 0 <= latency < float('inf'):
            raise ValueError('invalid attempt latency')
        for field in ('prompt_tokens', 'generated_tokens'):
            count = attempt[field]
            if count is not None and (type(count) is not int or count < 0):
                raise ValueError('invalid or imputed token counter')
        if attempt['error'] is not None:
            if (attempt['error'] != 'token_repeat_limit' or attempt['http_status'] != 500
                    or attempt['response'] is not None or attempt['prompt_tokens'] is not None
                    or attempt['generated_tokens'] is not None):
                raise ValueError('invalid server repetition-abort evidence')
        elif attempt['http_status'] is not None:
            raise ValueError('successful generation has an unexpected HTTP error status')
        elif not isinstance(attempt['response'], str) or len(attempt['response']) > 16384:
            raise ValueError('missing or oversized raw generation')
        try:
            graph = parse_extraction(SimpleNamespace(**attempt), message).graph
        except GraphParseError as error:
            errors.append(dict(kind=error.kind, detail=error.detail))
            graph = None
        else:
            if index != len(attempts) - 1:
                raise ValueError('correction follows an already valid extraction')
    return graph, errors


def build_summary(rows, source, corpus_manifest):
    """Keep document scores separate and expose per-document outcomes for review."""
    is_document = corpus_manifest.get('track') == 'documents'
    def summary(selected):
        return summarize(selected, document_track=is_document)
    result = summary(rows)
    result['source'] = source
    result['by_category'] = {
        category: summary([row for row in rows if row['category'] == category])
        for category in sorted({row['category'] for row in rows})
    }
    if is_document:
        result['track'] = 'documents'
        result['by_document'] = {
            document: summary([row for row in rows if row['document_id'] == document])
            for document in sorted({row['document_id'] for row in rows})
        }
        result['meaning_review'] = 'NOT SCORED: inspect saved raw predictions against each case meaning_checks; exact labels do not establish semantic completeness.'
    return result


async def run(output, *, corpus=DEFAULT_CORPUS, split='development', execute=False,
              reviewed_corpus_sha256=None, allow_heldout=False, settings=None,
              client=None, source='measured', progress=None):
    """Evaluate one split; explicit gates precede settings, output creation and HTTP."""
    cases, corpus_manifest = plan(corpus, split)
    if execute is not True:
        raise ValueError('execution requires execute=True')
    if reviewed_corpus_sha256 != corpus_manifest['corpus_sha256']:
        raise ValueError('acknowledge the reviewed corpus SHA-256 before execution')
    if split == 'heldout' and allow_heldout is not True:
        raise ValueError('heldout execution requires an explicit allow_heldout opt-in')
    if source not in ('measured', 'synthetic'):
        raise ValueError('source must be measured or synthetic')
    output = Path(output)
    if output.exists():
        raise FileExistsError('benchmark output must be a new directory')
    settings = get_settings() if settings is None else settings
    node, model = 'node2', settings.node_model('node2')
    manifest = dict(
        version=1, protocol='extraction-preservation-v1', source=source,
        status='RUNNING', started_at=timestamp(), finished_at=None,
        split=split, reviewed_corpus_sha256=reviewed_corpus_sha256,
        corpus=corpus_manifest, case_order=[case.id for case in cases],
        node=node, requested_model=model, inventory=None, server_version=None,
        code_sha256={name: digest(ROOT / name) for name in CODE_FILES},
        versions={name: version(name) for name in ('pydantic', 'httpx')},
        python=sys.version.split()[0],
        generation=dict(temperature=0, num_ctx=2048, num_predict=512,
                        max_retries=1, num_thread=settings.node_threads(node),
                        keep_alive='5m', allow_fallback=False, record_prediction_aborts=True),
        measurement='Sequential extraction only; per-case wall time includes corrections/parsing. '
                    'No warmup. First-request residency is unknown. No DB or admission writes. '
                    'RSS samples cover coordinator Python only; worker/model RAM is unmeasured.',
        completed_cases=0, failure=None, artifacts={},
    )
    extra_artifacts = source_artifacts(corpus, corpus_manifest)
    output.mkdir(parents=True, exist_ok=False)
    for name in extra_artifacts:
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(Path(corpus).parent / name, target)
    (output / 'cases.jsonl').write_text(''.join(case.model_dump_json() + '\n' for case in cases))
    write_json(output / 'manifest.json', manifest)
    owned = client is None
    rows = []
    current_case = None
    try:
        client = client or OllamaClient(settings, record_prediction_aborts=True)
        health = await client.ping(node)
        manifest['server_version'] = health.version
        inventory = await client.list_models(node)
        installed = next((item for item in inventory.models if item.name == model), None)
        if installed is None or not installed.digest or len(installed.digest) != 64:
            raise ValueError('configured model must be installed with a recorded digest')
        manifest['inventory'] = asdict(installed)
        write_json(output / 'manifest.json', manifest)
        extractor = Extractor(client, max_tokens=512, max_retries=1)
        with (output / 'outcomes.jsonl').open('x') as stream:
            for case in cases:
                current_case = case.id
                started = perf_counter()
                try:
                    result = await extractor.extract(
                        AgentMessage(agent_id='benchmark-source', content=case.text),
                        node=node, allow_fallback=False,
                    )
                    generations = result.attempts
                except ExtractionError as error:
                    generations = error.attempts
                elapsed_ms = (perf_counter() - started) * 1000
                attempts = [generation_evidence(item) for item in generations]
                graph, errors = validate_attempts(case, attempts, node, model)
                predictions = [] if graph is None else graph.model_dump(mode='json')['triples']
                rss, rss_source = process_rss()
                row = dict(
                    case_id=case.id, family=case.family, category=case.category,
                    status='valid' if graph is not None else 'extraction_failed',
                    predictions=predictions, attempts=attempts, validation_errors=errors,
                    score=score_case(case, predictions, valid_output=graph is not None),
                    prompt_tokens=complete_sum([item['prompt_tokens'] for item in attempts]),
                    generated_tokens=complete_sum([item['generated_tokens'] for item in attempts]),
                    wall_ms=elapsed_ms,
                    coordinator_rss_bytes=rss, rss_source=rss_source,
                )
                if case.source is not None:
                    row['document_id'] = case.source.document_id
                stream.write(json.dumps(row, allow_nan=False) + '\n')
                stream.flush()
                rows.append(row)
                manifest['completed_cases'] = len(rows)
                if progress is not None:
                    progress(f'CASE {len(rows)}/{len(cases)} {case.id} status={row["status"]}')
        final_inventory = await client.list_models(node)
        final_model = next((item for item in final_inventory.models if item.name == model), None)
        if final_model != installed:
            raise ValueError('installed model changed during the run')
        if any(digest(ROOT / name) != sha for name, sha in manifest['code_sha256'].items()):
            raise ValueError('benchmark implementation changed during the run')
        if load_corpus(corpus)[1] != corpus_manifest:
            raise ValueError('corpus or source evidence changed during the run')
        summary = build_summary(rows, source, corpus_manifest)
        write_json(output / 'summary.json', summary)
        manifest['status'] = 'COMPLETED'
    except BaseException as error:
        manifest['status'] = 'CANCELLED' if isinstance(error, asyncio.CancelledError) else 'FAILED'
        manifest['failure'] = dict(case_id=current_case, **safe_error(error))
        raise
    finally:
        manifest['finished_at'] = timestamp()
        manifest['artifacts'] = {name: digest(output / name) for name in
                                 ('cases.jsonl', 'outcomes.jsonl', 'summary.json', *extra_artifacts)
                                 if (output / name).is_file()}
        write_json(output / 'manifest.json', manifest)
        if owned and client is not None:
            await client.__aexit__(None, None, None)
    return manifest


def analyze_run(output, *, corpus=DEFAULT_CORPUS):
    """Validate a completed bundle and reproduce its scores without model requests."""
    output = Path(output)
    manifest = read_json(output / 'manifest.json')
    if (manifest.get('version') != 1 or manifest.get('status') != 'COMPLETED'
            or manifest.get('protocol') != 'extraction-preservation-v1'
            or manifest.get('source') not in ('measured', 'synthetic')):
        raise ValueError('analysis requires a completed extraction-v1 bundle')
    expected_cases, corpus_manifest = plan(corpus, manifest['split'])
    if (manifest['corpus'] != corpus_manifest
            or manifest['reviewed_corpus_sha256'] != corpus_manifest['corpus_sha256']):
        raise ValueError('recorded labels differ from the frozen corpus')
    extra_artifacts = source_artifacts(corpus, corpus_manifest)
    expected = {'cases.jsonl', 'outcomes.jsonl', 'summary.json', *extra_artifacts}
    if set(manifest['artifacts']) != expected:
        raise ValueError('incomplete artifact inventory')
    for name, sha in manifest['artifacts'].items():
        if digest(output / name) != sha:
            raise ValueError(f'artifact checksum mismatch: {name}')
    for name, sha in extra_artifacts.items():
        if digest(output / name) != sha:
            raise ValueError('saved source evidence differs from the frozen corpus')
    cases = [Case.model_validate(parse_json(line)) for line in (output / 'cases.jsonl').read_text().splitlines()]
    rows = [parse_json(line) for line in (output / 'outcomes.jsonl').read_text().splitlines()]
    if ([case.model_dump() for case in cases] != [case.model_dump() for case in expected_cases]
            or [case.id for case in cases] != manifest['case_order']
            or [row['case_id'] for row in rows] != manifest['case_order']
            or len(rows) != manifest['completed_cases'] or not rows):
        raise ValueError('missing, reordered or duplicate outcomes')
    for case, row in zip(cases, rows):
        if case.split != manifest['split'] or row['family'] != case.family or row['category'] != case.category:
            raise ValueError('case/split identity mismatch')
        if case.source is not None and row.get('document_id') != case.source.document_id:
            raise ValueError('outcome document identity mismatch')
        graph, errors = validate_attempts(case, row['attempts'], manifest['node'], manifest['requested_model'])
        predictions = [] if graph is None else graph.model_dump(mode='json')['triples']
        status = 'valid' if graph is not None else 'extraction_failed'
        expected_score = score_case(case, predictions, valid_output=graph is not None)
        if (row['status'] != status or row['predictions'] != predictions
                or row['validation_errors'] != errors or row['score'] != expected_score):
            raise ValueError('saved scores or predictions disagree with raw attempts')
        for field in ('prompt_tokens', 'generated_tokens'):
            if row[field] != complete_sum([attempt[field] for attempt in row['attempts']]):
                raise ValueError('unknown or corrected token costs changed')
        rss = row['coordinator_rss_bytes']
        if rss is not None and (type(rss) is not int or rss < 0):
            raise ValueError('invalid coordinator RSS')
        if row['rss_source'] not in ('linux_proc_statm', 'unavailable') or (rss is None) != (row['rss_source'] == 'unavailable'):
            raise ValueError('inconsistent RSS availability')
        if type(row['wall_ms']) not in (int, float) or not 0 <= row['wall_ms'] < float('inf'):
            raise ValueError('invalid elapsed time')
        if row['wall_ms'] + 1 < sum(attempt['latency_ms'] for attempt in row['attempts']):
            raise ValueError('elapsed time omits recorded inference attempts')
    summary = build_summary(rows, manifest['source'], corpus_manifest)
    if summary != read_json(output / 'summary.json'):
        raise ValueError('summary differs from complete recorded outcomes')
    return summary


def main(argv=None):
    """Default to plan-only; never treat stage approval as permission to run models."""
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument('--corpus', type=Path)
    selection.add_argument('--track', choices=('controlled', 'documents'), default=None)
    parser.add_argument('--split', choices=('development', 'heldout'), default='development')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--execute', action='store_true')
    group.add_argument('--analyze', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--reviewed-corpus-sha256')
    parser.add_argument('--allow-heldout', action='store_true')
    args = parser.parse_args(argv)
    corpus = args.corpus or (DOCUMENT_CORPUS if args.track == 'documents' else DEFAULT_CORPUS)
    try:
        if args.analyze:
            summary = analyze_run(args.analyze, corpus=corpus)
            print(f'ANALYSIS OK: source={summary["source"]} cases={summary["cases"]}')
            print(json.dumps(summary, indent=2, allow_nan=False))
        elif args.execute:
            if args.output is None:
                raise ValueError('--execute requires a fresh --output directory')
            result = asyncio.run(run(
                args.output, corpus=corpus, split=args.split, execute=True,
                reviewed_corpus_sha256=args.reviewed_corpus_sha256,
                allow_heldout=args.allow_heldout, progress=lambda value: print(value, flush=True),
            ))
            print(f'BENCHMARK OK: source={result["source"]} split={result["split"]} cases={result["completed_cases"]}')
        else:
            cases, manifest = plan(corpus, args.split)
            print(f'PLAN ONLY: split={args.split} cases={len(cases)} families={len({case.family for case in cases})}; no model requests or output files')
            print('CORPUS SHA256:', manifest['corpus_sha256'])
            print('LABEL STATUS:', manifest['review_status'])
    except (OSError, ValueError, KeyError, TypeError, OllamaError) as error:
        detail = str(error) if type(error) in (ValueError, FileExistsError) else type(error).__name__
        print('ERROR:', detail, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
