"""Plan-first development smoke test; no full matrix, held-out, deployment or fallback."""

import argparse
import asyncio
import json
from pathlib import Path
import shutil
from time import perf_counter
from types import SimpleNamespace

from benchmarks.extraction import guided_extraction as guided
from benchmarks.extraction import model_comparison as comparison
from benchmarks.extraction import qualified_runner as baseline
from benchmarks.extraction.comparison_client import ComparisonClient
from benchmarks.extraction.corpus import DOCUMENT_CORPUS, digest, read_json
from benchmarks.extraction.runner import safe_error, timestamp, write_json
from src.extraction.claim_ingestion import settled
from src.network.ollama_client import OllamaError, generation_evidence

PROTOCOL = 'qualified-guided-smoke-v1'
CASE_IDS = ('ex2-document-osha-00', 'ex2-document-fda-00', 'ex2-document-niosh-00')
CODE_FILES = (*comparison.CODE_FILES, 'benchmarks/extraction/guided_extraction.py',
              'benchmarks/extraction/guided_smoke.py', 'benchmarks/extraction/model_comparison.json')


def plan(candidates=None):
    """Freeze three different development document families without consulting predictions."""
    available = [c.id for c in comparison.specification().candidates]
    if candidates is not None and (not isinstance(candidates, (list, tuple)) or not candidates
            or any(not isinstance(c, str) or c not in available for c in candidates)
            or len(set(candidates)) != len(candidates)):
        raise ValueError('candidate selection must contain unique known development model IDs')
    names = [c for c in available if candidates is None or c in candidates]
    selected, labels, vocabulary, _ = baseline.plan(split='development')
    cases = {case.id: (case, label) for case, label in selected}
    documents = {d['id']: d for d in read_json(DOCUMENT_CORPUS.with_name('sources.json'))['documents']}
    inputs = [dict(case=cases[key][0].model_dump(mode='json'), expected=cases[key][1]['expected'],
        source_context=baseline.reference_context(documents[cases[key][0].source.document_id])) for key in CASE_IDS]
    system = guided.instructions(vocabulary)
    for item in inputs:
        guided.request_prompt(item['case']['text'], system)
    return dict(protocol=PROTOCOL, split='development', evidence_mode='quotes', seed=11,
        cases=list(CASE_IDS), candidates=names, measured_cases=len(inputs) * len(names),
        annotations_sha256=labels['annotations_sha256'], inputs=inputs, vocabulary=vocabulary,
        system=system, schema=guided.output_schema(vocabulary), selected_model=None)


class GuidedClient(ComparisonClient):
    """Use the exact native schema in format, retaining parent CPU/identity/allocation audit."""
    def __init__(self, *args, output_schema, **kwargs):
        super().__init__(*args, **kwargs)
        self.output_schema = output_schema

    async def _request(self, node, endpoint, schema, *, payload=None, timeout_seconds):
        if endpoint == '/api/generate' and payload and payload.get('prompt'):
            payload = dict(payload, format=self.output_schema)
        return await super()._request(node, endpoint, schema, payload=payload, timeout_seconds=timeout_seconds)


def summarize(rows, candidates):
    """Keep validation and complete-claim accuracy distinct; never select on a smoke sample."""
    return dict(protocol=PROTOCOL, selected_model=None, candidates=[dict(candidate_id=c,
        **baseline.summarize_rows([r for r in rows if r['candidate_id'] == c], 'smoke'))
        for c in candidates if any(r['candidate_id'] == c for r in rows)],
        note='Three correlated development excerpts per model; diagnostic only, no ranking or selection. '
             'Prompt, schema and evidence transport changed together; not a controlled attribution of improvements. '
             'Reported model allocation is not worker OS RSS or a continuous memory peak.')


async def run(output, *, lock_path, reviewed_lock_sha256, reviewed_annotations_sha256,
              execute=False, settings=None, transport=None, provenance='measured', progress=None, candidates=None):
    """Run twelve development cases only after explicit lock/label acknowledgments."""
    design = plan(candidates)
    lock_path, output = Path(lock_path), Path(output)
    if (execute is not True or digest(lock_path) != reviewed_lock_sha256
            or reviewed_annotations_sha256 != design['annotations_sha256']):
        raise ValueError('execution requires explicit approval and reviewed lock/annotation hashes')
    if provenance not in ('measured', 'synthetic') or (transport is not None and provenance != 'synthetic'):
        raise ValueError('injected HTTP must be synthetic')
    lock = read_json(lock_path)
    comparison.check_lock(lock, comparison.plan(), provenance=provenance)
    if output.exists():
        raise ValueError('output must be a fresh directory')
    if settings is None:
        from src.config import get_settings
        settings = get_settings()
    if settings.node_url('node2') != lock['worker_endpoint']:
        raise ValueError('worker differs from reviewed endpoint')
    spec = comparison.specification()
    settings = settings.model_copy(update={'node2_ollama_num_threads': spec.threads})
    frozen = {name: digest(comparison.ROOT / name) for name in CODE_FILES}
    output.mkdir(parents=True)
    for name in frozen:
        target = output / 'source' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(comparison.ROOT / name, target)
    shutil.copyfile(lock_path, output / 'lock.json')
    write_json(output / 'design.json', design)
    manifest = dict(protocol=PROTOCOL, status='RUNNING', source=provenance, started_at=timestamp(),
        finished_at=None, completed_cases=0, current_candidate=None, current_case=None,
        lock_sha256=reviewed_lock_sha256, annotations_sha256=reviewed_annotations_sha256,
        code_sha256=frozen, design_sha256=digest(output / 'design.json'), failure=None,
        candidate_errors=[], artifacts={})
    write_json(output / 'manifest.json', manifest)
    pins = {p['id']: p for p in lock['candidates']}
    rows = []
    try:
        with (output / 'outcomes.jsonl').open('x') as stream:
            for candidate in spec.candidates:
                if candidate.id not in design['candidates']:
                    continue
                manifest.update(current_candidate=candidate.id, current_case=None)
                write_json(output / 'manifest.json', manifest)
                if progress:
                    progress(f'MODEL {candidate.id}')
                async with GuidedClient(settings, candidate.model_dump(), seed=design['seed'],
                        allocation_limit=spec.allocation_limit_bytes, output_schema=design['schema'],
                        audit_path=output / 'audits' / f'{candidate.id}.jsonl', transport=transport) as client:
                    try:
                        if await client.describe() != pins[candidate.id]:
                            raise ValueError('model/runtime metadata changed since review')
                        await client.load()
                        client.phase = 'warmup'
                        await client.generate_structured(json.dumps({'message': 'Calibration message with no factual assertions.'}),
                            system=design['system'], max_tokens=128, context_tokens=8192)
                        client.phase = 'cases'
                        async def generate(prompt, system):
                            return await client.generate_structured(prompt, system=system, max_tokens=2048, context_tokens=8192)
                        extractor = guided.GuidedExtractor(generate, design['vocabulary'])
                        for item in design['inputs']:
                            case = item['case']
                            manifest['current_case'] = case['id']
                            write_json(output / 'manifest.json', manifest)
                            started = perf_counter()
                            result = await extractor.extract(case['text'], source_context=item['source_context'])
                            row = dict(candidate_id=candidate.id, case_id=case['id'],
                                status='valid' if result.validation is not None else 'failed',
                                attempts=[generation_evidence(a) for a in result.attempts], errors=list(result.errors),
                                prompts=list(result.prompts), resolutions=list(result.resolutions),
                                score=baseline.score(item['expected'], result, case['text']),
                                wall_ms=(perf_counter() - started) * 1000, coordinator_rss_bytes=None,
                                prompt_tokens=baseline.complete_sum([a.prompt_tokens for a in result.attempts]),
                                generated_tokens=baseline.complete_sum([a.generated_tokens for a in result.attempts]))
                            stream.write(json.dumps(row, allow_nan=False) + '\n'); stream.flush()
                            rows.append(row)
                            manifest['completed_cases'] = len(rows)
                            write_json(output / 'manifest.json', manifest)
                            if progress:
                                progress(f'CASE {len(rows)}/{design["measured_cases"]} {candidate.id} {case["id"]} {row["status"]} '
                                    f'tp={row["score"]["tp"]} fp={row["score"]["fp"]} fn={row["score"]["fn"]}')
                        if await client.describe() != pins[candidate.id]:
                            raise ValueError('model/runtime metadata changed during smoke test')
                    except OllamaError as exc:
                        # Keep model-specific grammar/server failures visible, without fallback.
                        if exc.kind != 'http' or exc.status_code not in (400, 500):
                            raise
                        manifest['candidate_errors'].append(dict(candidate_id=candidate.id,
                            case_id=manifest['current_case'], **safe_error(exc),
                            server_message=str(exc).replace(settings.node_url('node2'), '<worker>')[:1000]))
                        if progress:
                            progress(f'MODEL ERROR {candidate.id} {exc.kind} HTTP {exc.status_code}; retained in audit')
                    finally:
                        await settled(client.unload())
        if (frozen != {name: digest(comparison.ROOT / name) for name in CODE_FILES}
                or digest(lock_path) != reviewed_lock_sha256
                or baseline.plan()[1]['annotations_sha256'] != reviewed_annotations_sha256):
            raise ValueError('code, lock or labels changed during execution')
        write_json(output / 'summary.json', summarize(rows, design['candidates']))
        manifest['status'] = 'COMPLETED' if len(rows) == design['measured_cases'] else 'COMPLETED_WITH_ERRORS'
    except BaseException as exc:
        manifest['status'] = 'CANCELLED' if isinstance(exc, asyncio.CancelledError) else 'FAILED'
        manifest['failure'] = safe_error(exc)
        raise
    finally:
        manifest['finished_at'] = timestamp()
        manifest['artifacts'] = {str(p.relative_to(output)): digest(p) for p in sorted(output.rglob('*'))
                                 if p.is_file() and p.name != 'manifest.json'}
        write_json(output / 'manifest.json', manifest)
    return manifest


def verify_audit(output, manifest, design, rows):
    """Cross-check scored wire attempts and native controls against the raw HTTP audit."""
    lock = read_json(output / 'lock.json')
    if digest(output / 'lock.json') != manifest['lock_sha256']:
        raise ValueError('reviewed lock differs')
    comparison.check_lock(lock, comparison.plan(), provenance=manifest['source'])
    pins = {p['id']: p for p in lock['candidates']}
    if design['candidates'] != [key for key in pins if key in design['candidates']]:
        raise ValueError('candidate inventory differs')
    leftovers = 0
    for candidate in design['candidates']:
        audit = output / 'audits' / f'{candidate}.jsonl'
        if not audit.exists():
            if manifest['status'] in ('COMPLETED', 'COMPLETED_WITH_ERRORS'):
                raise ValueError('candidate audit missing')
            continue
        entries = list(map(baseline.read_json_line, audit.read_text().splitlines()))
        generated = []
        for entry in entries:
            request, response = entry.get('request'), entry.get('response', {})
            if entry['endpoint'] == '/api/show' and response:
                identity = comparison.show_identity(response)
                if identity != pins[candidate]['show']:
                    raise ValueError('native template/defaults differ')
            if entry['endpoint'] == '/api/version' and response:
                if response.get('version') != pins[candidate]['server_version']:
                    raise ValueError('native runtime differs')
            if entry['endpoint'] == '/api/ps' and response.get('models'):
                models = response['models']
                if (len(models) != 1 or models[0].get('digest') != pins[candidate]['installed']['digest']
                        or models[0].get('name') != pins[candidate]['model']
                        or models[0].get('context_length') != 8192 or models[0].get('size_vram') != 0
                        or type(models[0].get('size')) is not int
                        or not 0 < models[0]['size'] <= comparison.specification().allocation_limit_bytes):
                    raise ValueError('native allocation/identity differs')
            if entry['endpoint'] != '/api/generate' or not request.get('prompt'):
                continue
            expected_options = dict(num_predict=128 if entry['phase'] == 'warmup' else 2048,
                num_ctx=8192, num_thread=4, temperature=0, seed=11, num_gpu=0, repeat_penalty=1.1)
            if (request.get('format') != design['schema'] or request.get('system') != design['system']
                    or request.get('model') != pins[candidate]['model'] or request.get('options') != expected_options
                    or request.get('think') != (False if 'thinking' in pins[candidate]['show']['capabilities'] else None)
                    or request.get('stream') is not False):
                raise ValueError('native schema/prompt/CPU controls differ')
            if response and (response.get('done') is not True or response.get('model') != pins[candidate]['model']
                             or response.get('thinking')):
                raise ValueError('native completion identity differs')
            if entry['phase'] == 'cases':
                generated.append(entry)
        expected = [(row, attempt, i) for row in rows if row['candidate_id'] == candidate
                    for i, attempt in enumerate(row['attempts'])]
        if len(generated) < len(expected):
            raise ValueError('missing native attempt')
        for entry, (row, attempt, index) in zip(generated, expected):
            if entry['request']['prompt'] != row['prompts'][index]:
                raise ValueError('native corrective prompt differs')
            native = entry.get('response')
            if native is not None:
                if (native.get('response') != attempt['response'] or native.get('model') != attempt['model']
                        or attempt['node'] != 'node2' or native.get('prompt_eval_count') != attempt['prompt_tokens']
                        or native.get('eval_count') != attempt['generated_tokens']
                        or native.get('done_reason') != attempt['done_reason'] or attempt['error'] is not None):
                    raise ValueError('native reply differs from scored attempt')
            elif (entry.get('error', {}).get('server_error') != 'prediction aborted, token repeat limit reached'
                    or attempt['error'] != 'token_repeat_limit' or attempt['response'] is not None):
                raise ValueError('unaccounted prediction failure')
        leftovers += len(generated) - len(expected)
        if manifest['status'] in ('COMPLETED', 'COMPLETED_WITH_ERRORS'):
            if not entries or entries[-1]['endpoint'] != '/api/ps' or entries[-1].get('response') != {'models': []}:
                raise ValueError('missing successful worker cleanup')
    if manifest['status'] == 'COMPLETED' and (leftovers or len(rows) != design['measured_cases'] or manifest['candidate_errors']):
        raise ValueError('completed smoke omitted attempts or cases')
    return leftovers


def analyze(output):
    """Replay all completed smoke cases offline, including normalization and retry prompts."""
    output = Path(output)
    manifest, design = read_json(output / 'manifest.json'), read_json(output / 'design.json')
    if manifest['protocol'] != PROTOCOL or manifest['status'] == 'RUNNING':
        raise ValueError('not a finalized smoke bundle')
    if manifest['design_sha256'] != digest(output / 'design.json'):
        raise ValueError('design changed')
    if design != json.loads(json.dumps(plan(candidates=design['candidates']))) or manifest['annotations_sha256'] != design['annotations_sha256']:
        raise ValueError('frozen development inputs differ from reviewed corpus')
    for name, sha in manifest['artifacts'].items():
        path = (output / name).resolve()
        if not path.is_relative_to(output.resolve()) or digest(path) != sha:
            raise ValueError('artifact identity differs')
    if set(manifest['code_sha256']) != set(CODE_FILES):
        raise ValueError('source inventory differs')
    for name, sha in manifest['code_sha256'].items():
        if digest(output / 'source' / name) != sha or digest(comparison.ROOT / name) != sha:
            raise ValueError('replay implementation differs from frozen source')
    if (design['cases'] != list(CASE_IDS) or design['split'] != 'development'
            or design['schema'] != guided.output_schema(design['vocabulary'])
            or design['system'] != guided.instructions(design['vocabulary'])):
        raise ValueError('smoke contract differs')
    rows = list(map(baseline.read_json_line, (output / 'outcomes.jsonl').read_text().splitlines()))
    if len(rows) != manifest['completed_cases']:
        raise ValueError('completed-case count differs')
    identities = [(r['candidate_id'], r['case_id']) for r in rows]
    expected_order = [(c, key) for c in design['candidates'] for key in CASE_IDS]
    if len(set(identities)) != len(rows) or identities != [v for v in expected_order if v in identities]:
        raise ValueError('case order or identity differs')
    inputs = {item['case']['id']: item for item in design['inputs']}
    for row in rows:
        item = inputs[row['case_id']]
        replies = iter(row['attempts'])
        seen = []
        async def generate(prompt, system):
            seen.append(prompt)
            if len(seen) > len(row['attempts']):
                raise ValueError('missing correction attempt')
            return SimpleNamespace(**next(replies))
        if (row['prompt_tokens'] != baseline.complete_sum([a['prompt_tokens'] for a in row['attempts']])
                or row['generated_tokens'] != baseline.complete_sum([a['generated_tokens'] for a in row['attempts']])
                or not isinstance(row['wall_ms'], (int, float)) or row['wall_ms'] < 0
                or row['wall_ms'] + 1 < sum(a['latency_ms'] for a in row['attempts'])):
            raise ValueError('case counters or elapsed time differ')
        result = asyncio.run(guided.GuidedExtractor(generate, design['vocabulary']).extract(
            item['case']['text'], source_context=item['source_context']))
        if (len(seen) != len(row['attempts']) or seen != row['prompts'] or list(result.errors) != row['errors']
                or list(result.resolutions) != row['resolutions']
                or baseline.score(item['expected'], result, item['case']['text']) != row['score']
                or row['status'] != ('valid' if result.validation is not None else 'failed')):
            raise ValueError('replayed smoke outcome differs')
    unscored = verify_audit(output, manifest, design, rows)
    summary = summarize(rows, design['candidates'])
    if (output / 'summary.json').exists() and summary != read_json(output / 'summary.json'):
        raise ValueError('summary differs')
    return dict(status=manifest['status'], source=manifest['source'], completed_cases=len(rows),
        unscored_native_generations=unscored, candidate_errors=manifest['candidate_errors'], **summary)


def main(argv=None):
    """Default to an offline plan; require explicit development execution arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--execute', action='store_true')
    modes.add_argument('--analyze', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--candidates', nargs='+', help='optional known candidate IDs; fresh bundle, no resume')
    parser.add_argument('--lock', type=Path)
    parser.add_argument('--reviewed-lock-sha256')
    parser.add_argument('--reviewed-annotations-sha256')
    args = parser.parse_args(argv)
    if args.analyze:
        print('SMOKE ANALYSIS OK:', json.dumps(analyze(args.analyze), indent=2))
    elif args.execute:
        if args.output is None or args.lock is None:
            parser.error('--execute requires --output and --lock')
        manifest = asyncio.run(run(args.output, lock_path=args.lock,
            reviewed_lock_sha256=args.reviewed_lock_sha256,
            reviewed_annotations_sha256=args.reviewed_annotations_sha256, execute=True, candidates=args.candidates,
            progress=lambda message: print(timestamp(), message, flush=True)))
        print('SMOKE FINISHED:', manifest['status'], manifest['completed_cases'])
    else:
        design = plan(args.candidates)
        print(f'PLAN ONLY: development; {len(design["candidates"])} models x 3 cases = {design["measured_cases"]}; no requests or files')
        print('ANNOTATIONS SHA256:', design['annotations_sha256'])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
