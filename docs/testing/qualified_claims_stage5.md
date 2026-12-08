# Qualified claims — Stage 5 model-comparison protocol

Stage 4 was accepted on 2026-12-07; its [approval reference](../development/qualified-stage4-approval.json)
pins the code revision. Stage 5 adds a plan-first comparison runner, native Ollama
metadata/attempt auditing, frozen preflight locks and quality-first shortlisting.
The implementation is verified offline. **No models were downloaded or run.**
Production extraction, ingestion, memory, settings and the existing single-model
runner remain unchanged. All new execution code lives in benchmarks/extraction.
Backend comparisons and batching remain Stages 6–7.

## Candidate scope and exclusions

The user's instruction to drop unsuitable candidates replaces the original
Triplex/NuExtract shortlist for this round:

| Candidate | Exact requested local tag | Intended comparison role |
| --- | --- | --- |
| Llama 3.2 3B | llama3.2:3b, verified Q4_K_M | Existing control artifact. |
| Llama 3.2 1B | llama3.2:1b-instruct-q4_K_M | Smaller instruction model in the control family. |
| Qwen 3.5 0.8B | qwen3.5:0.8b-q8_0 | Small current instruction-model candidate. |
| Qwen 3.5 2B | qwen3.5:2b-q8_0 | Larger candidate from the same Qwen family. |

Tags identify requested configurations; **installed full digests**, quantization,
native templates/renderers, defaults, tokenizer metadata and runtime versions are
pinned during preflight. Availability/compatibility on the actual worker is not
yet verified. The explicit Qwen Q8 variants and Llama Q4 variants make this a
comparison of deployable configurations, not an isolated architecture/parameter
or quantization experiment. No candidate is claimed faster or more accurate.
Official references: [Llama tags](https://ollama.com/library/llama3.2/tags),
[Qwen tags](https://ollama.com/library/qwen3.5/tags),
[Qwen 0.8B model card](https://huggingface.co/Qwen/Qwen3.5-0.8B).

[Triplex](https://huggingface.co/SciPhi/Triplex) targets flat triples; those outputs
cannot be silently converted into our qualified conditions/reference ownership.
The originally suggested [legacy NuExtract](https://huggingface.co/numind/NuExtract)
uses a different extractive template format. Both are dropped from this round;
there are no extra native/transfer arms or lossy converters. Newer NuExtract
versions exist but remain unassessed here. These are scope/representation decisions,
not measured model failures or a claim that an entire family is incapable.

## Files and execution boundary

| File | Responsibility |
| --- | --- |
| [model_comparison.json](../../benchmarks/extraction/model_comparison.json) | Public candidate pool, seeds, threads, allocation limit and quality gates. |
| [model_comparison.py](../../benchmarks/extraction/model_comparison.py) | Offline design, metadata-only inspection, reviewed execution, held-out freeze and full replay. |
| [comparison_client.py](../../benchmarks/extraction/comparison_client.py) | Benchmark-only subclass of the existing client; native prompts/replies, seed/thinking/CPU controls and residency checks. |
| [test_model_comparison.py](../../tests/test_model_comparison.py) | 41 offline preflight, execution, quality, failure, cancellation and tampering checks. |

Default imports/commands do not read .env, contact workers, load/download models
or write run directories. --inspect explicitly reads private-LAN version/tags/show
metadata only and writes an **unapproved** draft. --execute requires reviewed
annotation and lock SHA-256 acknowledgments. The CLI cannot manufacture a reviewed
lock from the draft. Injected mock transports require synthetic provenance; they
cannot produce evidence labelled measured.

The adapter reuses Ollama's native prompt formatting for each installed model,
with the same qualified instructions/vocabulary and source-only JSON input.
It does not force specialized native outputs into the contract. The effective
native template/renderer and defaults are frozen; the installed artifact cannot
change mid-trial. Cloud/remote model artifacts, missing tokenizer metadata,
unreviewable templates and incompatible runtimes fail preflight.

Current budget support requires tokenizer.ggml.model=gpt2 (byte-level BPE), a
text-architecture context of at least 8,192 and explicit framing review. The
operator must verify that native prefix/suffix/BOS/EOS and any automatic framing
fit within the existing 128-token framing allowance for these tool-free text
requests. A metadata label alone does not prove that allowance. If it cannot be
verified, **do not mark the lock reviewed**; a validated tokenizer/framing adapter
is needed first. Unknown tokenizer families are not assumed compatible.

## Frozen design and quality gates

The checked-in default uses four candidates and four seeds (11, 23, 37, 53).
Candidate order rotates, placing every model in every order position. Custom
seed counts must cover whole rotations; duplicate IDs, tags, seeds and artifact
aliases are rejected. Every model uses the same cases and seeds.

| Split | Trials | Passages per trial | Scored passage executions |
| --- | ---: | ---: | ---: |
| Development | 16 | 18 | 288 |
| Held-out | 16 | 12 | 192 |

These are repeated measurements of correlated excerpts from five documents,
not 480 independent samples. Temperature zero can make different seeds produce
identical outputs. No confidence interval or statistical significance claim is
inferred from repeat count. Document-level scores and block timing ranges remain
visible. No metrics are pooled with the original SPO studies.

The same accepted 30-passage/99-claim qualified contract is used. Gold labels,
case IDs, metadata and answers are never passed to the model: the audit replay
checks the exact source-only request and any permitted correction suffix.

Default gates, required in **every block**, are:

- Complete-claim precision at least 0.95 and recall at least 0.95.
- Exact case accuracy at least 0.90.
- Every case containing a rule must match exactly.
- No exhausted invalid outputs; required unresolved fragments must match, with
  no extra unresolved fragments.

Whole-claim matching penalizes missing conditions, modality, bindings, exceptions,
shared clocks and reference attachments. It is structural agreement with reviewed
labels, not proof of full semantic fidelity, current law or generalization.
Gates are frozen before held-out execution; they are not automatically loosened
when a model fails. Any prompt/model/gate/code change requires new development
work and a fresh study. Do not tune after viewing held-out predictions. The
runner records a freeze; it does not maintain a global registry of prior exposure.

Candidates rank by their worst block's recall, then precision, then exact case
accuracy; only then median block wall time and reported allocation. All corrective
attempts and exhausted failures count toward cost/quality. Missing counters remain
null, including unreturned prediction-abort costs. JSON validity alone cannot win.

Development and synthetic results never nominate a model. Measured held-out results
can name candidate_for_review only after all gates pass. selected_model stays null:
semantic/error review and independent worker-memory evidence are still needed
before promotion. No .env edit, deployment or production model switch occurs.

## Timing, memory and fair resource use

Execution requires an exclusive, initially idle worker. The runner refuses to
stop pre-existing models. Each trial loads its own artifact, performs one unscored
calibration request, runs the frozen cases, rechecks metadata and unloads only
its own artifact. Cleanup also settles on cancellation/failure; an uncertain
unreturned generation never becomes successful evidence.

Settings are fixed at four threads, CPU only (num_gpu=0), 8,192 context tokens,
2,048 output tokens, temperature zero, repeat_penalty=1.1 and at most one parser
correction. Thinking is disabled with think=false for candidates that advertise
it; unexpected reasoning output fails the trial. Native stop/default parameters
remain pinned, so these are configurations under one recipe, not each model's
best possible tuning. Ollama's [generation API](https://docs.ollama.com/api/generate)
describes the native controls.

Metadata identity sorts Ollama parameter lines by parameter name because native
map serialization can reorder names across requests or restarts. Values and order
within repeated names remain pinned; original replies remain in the raw audit.

Raw audit files retain load/warmup controls, responses, elapsed times, token/cache
counters and per-generation /api/ps observations. Scored case wall time includes
corrections and allocation-observation overhead; model load and calibration are
separate. An empty resident-model list does not clear OS disk caches or prove a
cold filesystem. No other workload is evicted. Run on the same reviewed worker;
its private endpoint is pinned as well as its operator-supplied identity/RAM.

Memory preflight records actual OS-visible bytes in `worker_ram_bytes`. An
8 GiB VM may expose fewer than 8 billion bytes after guest reservations. In that
case also record `worker_configured_ram_bytes` from the verified hypervisor
configuration (8192 MiB = 8589934592 bytes). The gate requires at least 7 GiB
usable, a documented 8 GiB allocation when usable RAM is below 8 GB, and at least
1 GiB of usable RAM above the model allocation ceiling. This permits guest
reservations without accepting a 4 GiB worker. Available memory, host headroom
and active swapping still require operational review before execution.

The default allocation ceiling is 6 GiB. /api/ps size is **Ollama-reported loaded
allocation**, not worker process RSS, total system memory or a continuous peak.
The runner verifies reported CPU residency/context/digest and records sampled
allocation maxima. Worker peak RSS remains null; coordinator RSS from the child
runner is distinct. Pins and metadata do not certify fit on every 8 GB computer.
Collect OS-level worker/system memory during the eventual experiment and review
spikes, other processes, swap and VM/host contention before selecting a deployment.
This implementation does not add a monitoring service or a hardware-recommendation
subsystem. No performance/hardware claims are made from mock tests.

## 1. Offline implementation verification — run now

From the repository root:

```bash
source .venv/bin/activate
python3 -m pip check
python3 -m benchmarks.extraction.model_comparison
python3 -m benchmarks.extraction.model_comparison --split heldout
python3 -m pytest tests/test_model_comparison.py -q
python3 -m pytest -q
python3 docs/testing/verify_refactor_baseline.py
node docs/testing/architecture-routing.mjs
git diff --check
```

Expected: No broken requirements found.; no whitespace errors. No dependency or
.env changes are required. Plans print exactly:

```text
PLAN ONLY: candidates=4 repetitions=4 cases_per_trial=18 total_cases=288; no model requests or output files
ANNOTATIONS SHA256: 1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44
```

```text
PLAN ONLY: candidates=4 repetitions=4 cases_per_trial=12 total_cases=192; no model requests or output files
ANNOTATIONS SHA256: 1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44
```

Dedicated suite: **41 passed**; full suite: **1200 passed, 18 skipped**. Existing
LAN-only tests remain skipped. New tests use mock HTTP and disposable directories,
including complete development/held-out synthetic matrices, strict lock/freeze
checks, source/prompt isolation, failures/retries, cancellation, cleanup and
rehashed-native-evidence tampering. Synthetic nominations remain null.

The evidence verifier prints:

```text
PUBLISHED EVIDENCE OK: 115 unchanged files; 6 publication manifests
ORIGINAL ANALYSIS OK: 80 turns; full summary unchanged
INTEGRATED ANALYSIS OK: 960 turns; full summary unchanged
REFACTOR BASELINE OK: no inference requests or evidence writes
```

All eight optional atlas geometry/data checks pass. Open docs/architecture.html,
enable Supporting files, search model_comparison.py or comparison_client.py and
inspect the research-only path, execution gates and no-selection limitations.

## 2. Preparation and execution — separately approve first

The following are future operational steps, **not part of offline verification**.
Approval of the implementation does not install/run models or advance to Stage 6.
First agree on artifact availability, worker resource/framing review and execution.

If separately authorized, install any missing exact tags **on the Ollama worker**
using ollama pull; keep the existing control if its inspected digest/quantization
matches. Do not use ollama run just to download, since that leaves a resident model.
The runner never downloads, upgrades Ollama or installs a model automatically.
Use ollama list and stop unrelated resident models explicitly before execution.

From the coordinator, metadata-only inspection is:

```bash
mkdir -p .verification
python3 -m benchmarks.extraction.model_comparison \
  --inspect --output .verification/model-preflight.json
```

Expected: PREFLIGHT DRAFT WRITTEN: review worker/template pins; no model load or generation.
If a candidate is missing/incompatible, inspection fails without generating. Revise
the pool and rotation count before development if needed; do not silently swap a
model during a study. Public tags/older Ollama installations may differ from these
candidate specifications.

Review the draft manually. Confirm its local source/digest/quantization/version,
its effective template and 128-token framing allowance, and a dedicated idle
worker. Record worker_id and worker_ram_bytes from that machine, then set reviewed,
exclusive_worker and tokenizer_and_framing_reviewed to true only after verification.
The draft intentionally leaves them unapproved. Never use a synthetic lock for a
real run. Preserve the exact reviewed file for development and held-out execution.

Print its acknowledgment without any network request:

```bash
python3 -m benchmarks.extraction.model_comparison \
  --lock .verification/model-preflight.json
```

Expected: the development plan and REVIEWED LOCK SHA256 followed by the actual
hash. Copy that reviewed hash into DYNA_COMPARE_LOCK_SHA below; the replacement
value is deliberately not an automatic approval:

```bash
DYNA_COMPARE_LOCK_SHA=replace_with_the_reviewed_lock_hash
DYNA_COMPARE_LABEL_SHA=1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44
python3 -u -m benchmarks.extraction.model_comparison \
  --execute --lock .verification/model-preflight.json \
  --reviewed-lock-sha256 "$DYNA_COMPARE_LOCK_SHA" \
  --reviewed-annotations-sha256 "$DYNA_COMPARE_LABEL_SHA" \
  --output data/experiments/extraction-v2/models-development-001 \
  > .verification/stage5-development.log 2>&1
```

Successful completion ends the log with MODEL COMPARISON OK: COMPLETED 16. It does
not select a model. Output must be fresh; a failure preserves its FAILED/CANCELLED
manifest and native audit. Do not delete or repurpose it as successful evidence.

Review development failures and freeze the final study before separately approving
held-out execution. Keep the same lock, specification, source code and annotations:

```bash
python3 -u -m benchmarks.extraction.model_comparison \
  --execute --split heldout --allow-heldout \
  --development-bundle data/experiments/extraction-v2/models-development-001 \
  --lock .verification/model-preflight.json \
  --reviewed-lock-sha256 "$DYNA_COMPARE_LOCK_SHA" \
  --reviewed-annotations-sha256 "$DYNA_COMPARE_LABEL_SHA" \
  --output data/experiments/extraction-v2/models-heldout-001 \
  > .verification/stage5-heldout.log 2>&1
```

Successful completion ends with MODEL COMPARISON OK: COMPLETED 16. Held-out output
contains the development-manifest freeze receipt. Config/code/lock differences
are refused before creating the held-out output directory. The two splits are
not pooled to choose a winner.

Replay either completed bundle offline:

```bash
python3 -m benchmarks.extraction.model_comparison \
  --analyze data/experiments/extraction-v2/models-development-001
python3 -m benchmarks.extraction.model_comparison \
  --analyze data/experiments/extraction-v2/models-heldout-001
```

Expected prefixes: COMPARISON ANALYSIS OK: measured development and COMPARISON
ANALYSIS OK: measured heldout, followed by reproduced JSON. Replay checks child
scores/costs, actual source prompts, native templates, mode/CPU controls,
load/warmup/unload order, allocations and frozen source artifacts. It never
executes the saved Python source. Hashes and replay establish internal consistency,
not cryptographic proof against an actor replacing an entire bundle.

## Commit message

```text
feat: add gated quality-first extraction model comparisons

Record Stage 4 approval and narrow the pool to small instruction models.
Drop Triplex and legacy NuExtract from this comparison without lossy adapters.
Pin local model digests/native templates and rotate repeated CPU-only trials.
Reuse qualified scoring with separate load/warmup, native audits and replay.
Freeze development before held-out execution; require semantic/RAM review for selection.
Preserve runtime behavior, approved labels, source corpora and published evidence.
```

Phase 5 implementation is complete. Please run the verification protocol above. Once verified, reply with 'Approved' or provide error logs to proceed.

## Guided smoke follow-up

After the first measured comparison was interrupted with candidate validation
failures, use the separate [guided smoke protocol](qualified_claims_stage5_smoke.md)
to investigate instructions, schema constraints and evidence quotations. The
original matrix and its interrupted bundle remain unchanged; the smoke does not
authorize restarting the matrix or advancing to held-out testing.
