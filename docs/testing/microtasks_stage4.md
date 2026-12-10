# Literal-copy microtasks — Phase 4 verification

Read the [design and limitations](../development/microtasks.md). Implementation
verification uses synthetic HTTP only and does not authorize or launch inference.
No new dependencies are required by this experiment.

## Offline verification

From the repository root:

```bash
source .venv/bin/activate
python3 -m pytest -q tests/test_microtasks.py
python3 -m benchmarks.extraction.microtask_runner
python3 -m benchmarks.extraction.microtask_runner --deterministic
python3 -m pytest -q
python3 docs/testing/verify_refactor_baseline.py
python3 -m pip check
git diff --check
```

Expected dedicated result: **67 passed**. It covers all 20 synthetic
model/arm cells, canonical reconstruction, original strict annotations, local
condition ownership, independent prohibition, signed decimals, repeated passages,
whole-source abstention, pronouns, placeholders, missing fields, source grounding,
source-role mistakes, shared deadlines, partial-delivery rejection, operational
failures/cancellation, owned cleanup, execution hashes and rehashed audit damage.

Expected plan:

```text
PLAN ONLY: 5 candidates; 4 arms; 20 cells; 60 passage opportunities; at most 80 measured requests; no requests or files
DESIGN SHA256: <current design hash>
LIMITS: 60 seconds per passage; 128 output tokens per fact; no repairs
```

The offline control prints `DETERMINISTIC CONTROL:` followed by per-case claims
and a summary with `exact_deliveries: 3`, `tp: 5`, `fp: 0`, `fn: 0`, and
`prediction_requests: 0`. This is a narrow parser result, **not** model performance.

Expected full offline result: **1543 passed, 18 skipped** (1561 collected).
The historical verifier reports 115 unchanged evidence files, six publication
manifests and unchanged 80-turn/960-turn summaries. Pip reports
`No broken requirements found.` The diff check is silent.

## Separately approved preparation

After implementation review, inspect the installed pool without loading models:

```bash
python3 -m benchmarks.extraction.microtask_runner --inspect \
  --output .verification/microtasks-preflight-001.json
```

Expected: `MICROTASK PREFLIGHT: draft, not approved; 5 artifacts inspected; no models loaded`.
Review full model digests, quantizations, defaults, templates/renderers, tokenizer
support, thinking settings, runtime versions, endpoints and threads. Confirm
dedicated inference resources and idle services. Only after actual review set
reviewed, exclusive_roles and tokenizer_and_framing_reviewed true. No download,
eviction or stopping of unrelated workloads occurs automatically.

Collect fresh private role hardware records in the existing
[assignment format](worker_assignments_stage2.md), using each actual node.
VM records include the physical-host inventory and fixed allocation; disclose any
reused/stale host evidence or unmeasured contention. The current collector is
Linux-specific. Keep these files and the real settings outside Git.

Compute acknowledgments **after** reviewing the actual records:

```bash
python3 - <<'PY'
from pathlib import Path
from benchmarks.extraction.corpus import digest
from benchmarks.extraction.microtask_protocol import plan
from src.storage.claim_store import digest as record_digest
print('LOCK SHA256:', digest(Path('.verification/microtasks-preflight-001.json')))
print('HARDWARE SHA256:', digest(Path('.verification/microtasks-hardware-001.json')))
print('DESIGN SHA256:', record_digest(plan()))
PY
```

Set DYNA_MICROTASK_LOCK_SHA, DYNA_MICROTASK_HARDWARE_SHA and
DYNA_MICROTASK_DESIGN_SHA to the reviewed printed values. Hashing does not replace
semantic review. The metadata lock uses the existing pool format; only the new
microtask design hash authorizes this protocol. Preserve corpus approval records.

## Separately approved one-cell execution

Choose fresh bundle/log names. Example:

```bash
python3 -u -m benchmarks.extraction.microtask_runner \
  --execute --candidate llama32-1b --arm split_examples \
  --lock .verification/microtasks-preflight-001.json \
  --hardware .verification/microtasks-hardware-001.json \
  --reviewed-lock-sha256 "$DYNA_MICROTASK_LOCK_SHA" \
  --reviewed-hardware-sha256 "$DYNA_MICROTASK_HARDWARE_SHA" \
  --reviewed-design-sha256 "$DYNA_MICROTASK_DESIGN_SHA" \
  --output data/experiments/extraction-v2/microtasks-llama1b-split-examples-001 \
  > .verification/microtasks-llama1b-split-examples-001.log 2>&1

python3 -m benchmarks.extraction.microtask_runner --analyze \
  data/experiments/extraction-v2/microtasks-llama1b-split-examples-001
```

Expected procedural completion: `MICROTASK FINISHED: COMPLETED 3` and
`MICROTASK ANALYSIS OK:` with the replayed report. Completion need not mean correct
answers. The report must separately expose exact_deliveries, precision/recall,
unknown_accuracy, unattempted, prediction_requests, generated_tokens,
mean_case_seconds and deadline_exact. No split call receives a fresh minute.

Raw paired native requests/replies are in `native.jsonl`. `outcomes.jsonl` retains
each passage's ordered attempts, actual remaining time, normalized claims and
scores. A failed cell still has a finalized manifest and offline replay; preserve
its failure/unknown outcomes. Check owned cleanup and review the first cell before
continuing the separately authorized matrix in its printed order. One cell per
explicit invocation; no unattended sweep is included.

## Matched comparison and decision

For example, after complete identically pinned cells exist:

```bash
python3 -m benchmarks.extraction.microtask_runner --compare \
  data/experiments/extraction-v2/microtasks-llama1b-bundled-examples-001 \
  data/experiments/extraction-v2/microtasks-llama1b-split-examples-001
```

Expected: `MICROTASK COMPARISON OK:` with reports and paired_cases. Compare
bundled/split at a fixed demonstration setting and plain/examples at a fixed
granularity. Preserve failed cells outside complete-arm comparisons. Do not pool
the coordinator reference into a worker model ranking, or infer broad superiority
from one seed and three related passages. A prompt-format win is insufficient if
it merely matches what the deterministic parser already achieves without a model.

No automatic expansion, held-out testing, new source annotations, model selection,
llama.cpp migration, production integration or graph writes are part of Phase 4.

## Commit message

```text
feat: add literal-copy microtask extraction experiment

Compare bundled and split tasks with and without worked examples.
Reconstruct qualified claims on the controller with source-owned evidence.
Add a deterministic control, shared passage deadlines and audited replay.
Preserve canonical scoring, historical protocols and runtime behavior.
```
