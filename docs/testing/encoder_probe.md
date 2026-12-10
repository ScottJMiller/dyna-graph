# Bounded encoder diagnostic — Phase 2 follow-up

Execution completed on 2026-12-10: [results and exact replay commands](../development/encoder-span-001.md).

This approved follow-up builds and runs one fixed diagnostic, without a new model,
backend, threshold sweep, production write or held-out evaluation.

## Frozen design

Two published model-card smoke examples exercise entity extraction and paired
purchase records. Fifteen development passages receive four separate single-label
requests: equipment, material, temperature and action. There are exactly 62 measured model
calls, one additional unrelated warmup call, and fifteen subsequent token-only audits. The audits
compare the earlier record schema with the small schemas without a model forward
pass and are excluded from inference timing. The entire original source is retained.

The [span review cards](../../benchmarks/extraction/encoder/probe-review.md) define
provisional auxiliary boundaries before inference. Their annotations are not a
new human acceptance or independent test set. Accepted complete-claim gold is
unchanged. Six template sources, one paraphrase, three qualified sources, two
robustness sources and three document excerpts form the development subset.
Published smoke examples are API checks, not independent accuracy observations.

Same pinned checkpoint/runtime/CPU profile as the first encoder screen: threshold
0.5, nested overlaps, CPU float32/four threads, no retry. The full-input cap is
1024 tokens; truncation is forbidden. Four sequential subtasks share one 60-second
passage deadline. Sampled RSS/available-memory stopping uses the original worker
supervisor. Cold load and warmup are separate from passage timings. The model and
its environment are reused on disk, with a new owned inference process.

Every task has exact offset scoring, including negatives, repeated mentions and
duplicates. A failed empty-gold task is not a success. Record smoke scoring retains
buyer/item pairing. Required spans and complete claims are distinct metrics.

Reconstruction uses the frozen literal grammar only. It supplies modality,
comparison and state from source text; model spans must cover exact captured
subject/value roles within each sentence. It does not invent missing fields or
use gold labels to repair responses. Unsupported sources escalate whole. Perfect
auxiliary spans can reconstruct only six of the fifteen passages under this
policy. The same grammar already solves those six without a model. Extra model
candidates filtered by grammar still count as span false positives. No incremental
semantic benefit is claimed from confirming what the parser already knows.

Worker time sums all four calls. Offline controller parsing/reconstruction cost
is measured separately, excluding gold scoring. LAN, queueing, a general Node 1
reasoner and graph-memory delivery are not measured. No production acceptance
threshold or model selection follows automatically from this diagnostic.

## Offline verification

```bash
source .venv/bin/activate
python3 -m benchmarks.extraction.encoder_probe_runner
python3 -m pytest -q tests/test_encoder_probe.py tests/test_encoder_screen.py tests/test_extraction_generalization.py
python3 docs/testing/verify_refactor_baseline.py
python3 -m pip check
git diff --check
```

Expected plan: `SPAN PROBE PLAN OK: 15 development passages; 2 native smokes;
62 model calls; offline only`. Dedicated probe suite: **17 passed**; combined
focused suites: **92 passed**. Historical verifier: 115 unchanged evidence files,
six publication manifests and unchanged 80-turn/960-turn analyses. Pip reports no
broken requirements; the diff check is silent. No ML imports/downloads/inference
occur in ordinary verification. Fake native replies are software checks only.

## Explicit native workflow

The user has approved this bounded run. A fresh export freezes code, annotation,
source and model identities before inference. Worker transfer contains code and
source-only requests; the controller fixture and expected outputs stay local.

```bash
python3 -m benchmarks.extraction.encoder_probe_runner --export .verification/encoder-span-review-001
```

On the dedicated worker, use the already prepared isolated encoder environment
and pinned local model files. Copy fresh code and only `requests.json`. Inspect a
new lock with the existing encoder inspector, review package/model/RAM/CPU identity
and calculate SHA256 of requests and lock. Do not modify the application environment.

```bash
python3 -m benchmarks.extraction.encoder_runner --inspect --model-dir MODEL_DIRECTORY --output native-lock.json
sha256sum requests.json native-lock.json
python3 -m benchmarks.extraction.encoder_probe_runner --execute --requests requests.json --model-dir MODEL_DIRECTORY --lock native-lock.json --reviewed-requests-sha256 REQUEST_SHA256 --reviewed-lock-sha256 LOCK_SHA256 --output native
```

Replace uppercase placeholders with inspected local paths and reviewed hashes.
The output directory must be new. The runner writes one `SPAN n/62` progress line
per attempt, with separate raw request/output, warmup, stderr, token-audit and
completion artifacts. On failure it terminates its own worker and retains all
completed rows; every remaining source/task still contributes to the denominator.
No retry, schema adjustment or fallback is concealed.

Copy native artifacts to the controller and replay against the matching export:

```bash
python3 -m benchmarks.extraction.encoder_probe_runner --analyze CONTROLLER_EXPORT --native NATIVE_DIRECTORY --output NEW_ANALYSIS_JSON
```

Expected format: `SPAN PROBE REPLAY: <n>/2 smoke checks; <n>/15 complete passages;
<complete/failed/interrupted>`. No quality result is assumed before execution.
The JSON contains per-task TP/FP/FN, strict offsets, operational failures,
complete claims, parser controls, component timings and the token-prefix audit.
Interpret auxiliary F1 in light of provisional annotation/boundary conventions.
Review errors before any schema change, larger encoder, later backend phase or
production role assignment.

## Commit message

```text
test: add bounded native encoder and literal-span diagnostic

Freeze two published smoke examples and fifteen development span review cards.
Measure four separate extraction tasks without gold-derived worker requests.
Keep complete-claim reconstruction and deterministic parser controls explicit.
Preserve raw outputs, token overhead, resource observations and replay integrity.
```
