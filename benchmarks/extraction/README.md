# Extraction preservation benchmark

This workspace evaluates the existing Ollama extractor independently of the
legacy capstone harnesses. Stage 2 adds a draft corpus, runner and offline tests;
it changes no application extraction, storage, admission or retrieval behavior.
No measured baseline has been executed for this stage. The separate
[document-derived track](documents/README.md) adds 30 source-attributed excerpts
without changing the 240 controlled cases or pooling their scores.

## Qualified-claim design review

The current runner evaluates legacy SPO output. Before treating its long
predicates as a future graph vocabulary, review the
[qualified-claim proposal](../../docs/development/qualified-claims.md) and
[six worked examples](documents/qualified-claims-review.md). The separate
[qualified extraction implementation](qualified/README.md) now validates the
new candidate format and evaluates it offline. Opt-in qualified admission/storage and complete-claim retrieval are now implemented
and accepted; the old SPO runner stays unchanged.
Both existing corpora and their hashes remain unchanged.

## Review the draft labels first

The [annotation guide](ANNOTATIONS.md), [review sheet](corpus-review.md) and
[manifest](corpus-manifest.json) describe **240 synthetic cases: 160 development
cases in 20 families and 80 held-out cases in 10 different families**. Each family
has eight deterministic lexical variants. These are controlled test instances,
not 240 independent workloads. Labels remain draft until reviewed by a person.

From the repository root, with the existing environment activated:

```bash
python3 -m benchmarks.extraction.runner
python3 -m benchmarks.extraction.runner --split heldout
python3 -m pytest tests/test_extraction_benchmark.py -q
```

The first two commands only validate and display plans: 160/20 and 80/10
cases/families respectively. They load no private settings, send no requests and
create no files. The 53 automated checks use synthetic HTTP only. Perfect scores
in these fixtures demonstrate scoring behavior, not model quality.

## Metrics and evidence

Scoring normalizes case and whitespace and otherwise matches exact subject,
predicate and object labels, with only explicitly annotated alternatives. It
reports micro precision/recall/F1, required-fact coverage, whole-positive-case
coverage, exact-case accuracy, negative-case accuracy and forbidden-candidate
counts. Undefined ratios are null. Additional unsupported triples count as false
positives; valid JSON alone earns no credit. Failed extractions remain in the
case denominator and cannot pass negative cases by returning no usable output.

Sequential per-case wall time includes the extractor's parsing and one permitted
correction. Token totals include both attempts; a missing counter makes the
corresponding total unknown, with counter coverage reported. First-request timing
and subsequent median are separated without claiming cold or warm residency.
RSS samples cover coordinator Python only, not peak or worker/model RAM. These
are extraction measurements, not graph survival, retrieval or answer accuracy.

Each fresh run records selected source cases, raw responses, validation errors,
predictions, scores, retries, costs, source hashes, model tag/digest/quantization,
Ollama version and generation settings. The worker is Node 2; fallback is disabled.
Model inventory and source hashes must remain unchanged through completion.
Unrecoverable HTTP failures or cancellation leave a failed/cancelled partial
bundle, never a successful summary. The known repetition-limit HTTP 500 is
recorded as an attempt with unknown token costs, then uses the existing bounded
correction. Invalid outputs after correction count as completed failed cases.
No database is opened or written.

## Explicitly approved execution only

First complete the [offline verification protocol](../../docs/testing/extraction_v2_stage2.md),
review the labels and approve the model-driven baseline separately. These commands
are for that later execution decision, not ordinary Stage 2 verification:

```bash
python3 -m benchmarks.extraction.runner --execute \
  --reviewed-corpus-sha256 5ba934045730822eb94ea988265e5cfa2d01cd35457d03e4246291918a2d50da \
  --output data/experiments/extraction-v2/baseline-dev-001
python3 -m benchmarks.extraction.runner --analyze data/experiments/extraction-v2/baseline-dev-001
```

The SHA acknowledgment identifies the reviewed draft; it does not prove that a
person reviewed it. Correct disputed labels and regenerate the manifest/review
sheet before freezing a revised corpus. Never silently relabel completed runs.
An existing output directory is refused. Outputs stay under the ignored
`data/experiments/extraction-v2/`; published capstone artifacts remain unchanged.

Keep held-out model outputs unseen during development. Evaluating them needs a
separate decision plus both `--split heldout` and `--allow-heldout`, using a fresh
output directory. The evaluator reads labels, but inference receives only source
text and the existing production prompt/correction instructions. No gold facts,
family labels, expected counts or benchmark IDs are sent to the model.

Analysis verifies file hashes and frozen case identity, replays the production
parser on saved attempts, recomputes metrics and compares the entire summary.
It needs no private configuration or inference. Checksums detect inconsistency;
they do not authenticate who produced the evidence. Failed bundles are rejected.
Keep the original corpus/manifest available to analyze its runs; `--corpus` can
select a saved corpus with its companion manifest.

See the [development sequence](../../docs/development/extraction-v2.md) for later
admission, recovery, model, backend and batching stages.

## Stage 5 model comparisons

The [comparison protocol](../../docs/testing/qualified_claims_stage5.md) adds a
separate research entry point. Run this offline plan from the repository root:

```bash
python3 -m benchmarks.extraction.model_comparison
```

The current four-model instruction pool shares the accepted qualified contract.
Triplex and legacy NuExtract are excluded from this round. Native templates and
installed digests are pinned; quality gates precede timing/allocation ranking.
Default plans make no requests or run directories. Downloads, metadata preflight,
development execution and held-out execution are explicit separate operations;
an interrupted initial comparison is retained as diagnostic evidence; no model selection has occurred.

The [guided smoke follow-up](../../docs/testing/qualified_claims_stage5_smoke.md)
adds a separate 12-case development-only entry point after output-contract failures
in the first comparison. Run `python3 -m benchmarks.extraction.guided_smoke` for
an offline plan. Its quote transport normalizes through the accepted claim validator;
it does not alter existing baseline replay or write graph memory.

## Extraction and Validation Capability Battery

The [draft Extraction and Validation Capability Battery](capability/README.md) profiles extraction fidelity
and validated latency across controlled workloads on a recorded model/hardware
configuration. It has 72 development and 72 confirmation cases, a safe offline
eight-case screening plan, explicit deadlines and operational-unknown accounting.
Review the [design decisions](capability/design-review.md), source/label sheets
and [verification protocol](../../docs/testing/capability_battery.md) before
authorizing inference. Dedicated development screens have completed; no full
capability or confirmation profiles have run, and no model has been selected.

## Worker utilization: baseline repair

The [Stage 1 baseline repair protocol](../../docs/testing/extraction_baseline_stage1.md)
adds separately versioned control, schema-only, source-only, sampler-only and
combined diagnostic arms on the existing development sources. It preserves old
measurements and reports first-pass versus retry fidelity plus native cache
telemetry. `python3 -m benchmarks.extraction.baseline_runner` is an offline plan.
No new real-model run is implied by implementation verification.

## Worker utilization: task assignments

The [Phase 2 assignment design](../../docs/development/worker_assignments.md)
compares coordinator-only extraction with complete worker extraction, evidence
selection, grouped fields, candidate checking, specialist routing and a FIFO
background burst. Deterministic and deterministic-first controls test whether
model delegation is needed for narrow easy inputs. All arms retain the same
source requirements and final scorer; no application graph is written.

`python3 -m benchmarks.extraction.assignment_runner` plans offline. The
[verification guide](../../docs/testing/worker_assignments_stage2.md) describes
role metadata/hardware review, separately approved one-arm execution and offline
matched comparison. No real assignment run or production selection is implied
by implementation verification.

## Response-format screen

The [compact-record design](../../docs/development/response_formats.md) adds a
matched JSON/YAML/delimited response comparison, plus a separate native JSON-schema
arm. Node 1 deterministically reconstructs the existing qualified contract. The
four worker candidates and coordinator reference each have a three-passage,
first-pass screen with 512 output tokens and a 60-second request limit.

Install the optional benchmark dependency from `requirements-formats.txt`, then
run `python3 -m benchmarks.extraction.format_runner` for an offline 20-cell plan.
The [verification guide](../../docs/testing/response_formats_stage3.md) covers
metadata review, individual cell execution, matched replay and gated seven-case
expansion. Request-format changes and model selection remain later work.

## Literal-copy microtasks

The [Phase 4 design](../../docs/development/microtasks.md) follows the unsuccessful
compact-record screen with a smaller literal-copy contract. It compares bundled
and split requests, each with/without invented demonstrations, across the same
five model configurations. The controller constructs canonical claims and owning
evidence spans; canonical validation/scoring remain unchanged.

`python3 -m benchmarks.extraction.microtask_runner` plans 20 cells offline.
`--deterministic` reports the narrow source parser's model-free control. That
parser already solves the three screen passages, so matching it does not establish
a model advantage or general extraction capability. See the
[verification guide](../../docs/testing/microtasks_stage4.md) before separately
authorizing metadata inspection or inference. No measured microtask run or
production change is implied by implementation verification.

## Broader development corpus

The [revised investigation order](../../docs/development/extraction-next.md)
begins by expanding sources before adding an encoder or changing runtimes. Its
[draft review corpus](generalization/README.md) has 30 new synthetic cases,
three unchanged microtask anchors and 18 accepted development document excerpts.
The frozen parser and Llama 1B configuration remain controls; unsupported sources
stay visible in routing-coverage accounting. No model inference is included.

Run `python3 -m benchmarks.extraction.generalization_corpus` for offline checks,
or add `--coverage` for the deterministic routing report. Review the
[cards](generalization/corpus-review.md) and
[verification protocol](../../docs/testing/generalization_stage1.md) before
any new measurements. This is development material, not new held-out evidence.
