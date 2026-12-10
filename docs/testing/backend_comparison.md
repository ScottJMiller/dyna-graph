# Revised investigation — Phase 3: matched Llama backend comparison

This phase builds and executes the matched backend comparison only. The
[completed run and analysis](../development/backend-comparison-001.md) preserve its results. GLiNER work is paused. No specialized model,
production migration, new model download, VM/service reconfiguration or held-out
evaluation belongs to this phase. Production clients remain unchanged.

## Fixed design

All 51 accepted revision-2 development passages remain in every workload's
accuracy denominator. Existing labels, source snapshots, canonical scoring and
vocabulary are unchanged. The old source-only microtask router accepts nine and
abstains on 42. Qualified extraction attempts all 51 with the existing baseline
instructions, quote-based evidence schema and canonical validation, without that
router. The schema supplies the existing controlled, annotation-associated
ontology; this is not unrestricted relation discovery. No expected facts, counts,
claim boundaries, case IDs or source provenance are inserted into model requests.

| Cell | Backend | Workload | Maximum case predictions |
| --- | --- | --- | ---: |
| 1 | Ollama | Native microtask reference | 9 |
| 2 | Ollama | Shared raw microtasks | 9 |
| 3 | Direct llama-server | Shared raw microtasks | 9 |
| 4 | Direct llama-server | Shared raw qualified extraction | 51 |
| 5 | Ollama | Shared raw qualified extraction | 51 |

The fixed order reverses backend order for the two paired workloads, but one
pass is not randomized replication or a confidence interval. There are at most
129 measured predictions, plus one unrelated 32-token warmup per cell. Each case
has a shared 60-second deadline including tokenization audit. Worst-case prediction
budget is 129 minutes, plus readiness, warmup and bounded recovery overhead.
No output repair, prediction retry or fallback is performed. Truncated outputs
are undelivered even if their prefix parses as JSON. On failure, continuation is
allowed only after observing all engine slots idle within five seconds. Pressure
or unverified recovery stops the cell, with remaining cases counted unattempted.

The unchanged bundled/examples microtask prompts/schema and 128 output tokens per
fact are preserved. The qualified arm uses 1024 output tokens per source and the
existing conservative input-byte budget. Sources are never truncated. Schemas,
instructions and framing are frozen before case predictions. The raw qualified
arm is a new broader baseline, not a retrospective reinterpretation of the old
three-passage result. Its actual accuracy must be measured.

## Engine and input matching

Installed Ollama 0.40.21 includes a directly runnable llama-server. Its source
factory starts that server for GGUF inference; the current model's legacy static
runner label is not enough to prove actual dispatch. The experiment observes the
real process, hashes its binary and verifies model path, CPU affinity, four
threads, GPU layers zero, 512 batch/microbatch, per-slot 8192 context and loopback
binding before prediction. Direct execution clones those observed engine arguments,
changing only the private port. No CMake installation or upstream upgrade is needed.

Pinned model: `llama3.2:1b-instruct-q4_K_M`, tag digest
`22bc6b92eb0160c4629782fca05a9032c59d306ab2058b7dacc8a4644fbafa02`.
Exact GGUF SHA256:
`84fffd9ce0ecc7e0a36ec7a3c3aa21bb888213f8bf3db9408d5520a26412f06e`.
The tag and tensor-file digests are distinct. Actual installed files are read
and verified; no equivalent-looking replacement or conversion is accepted.

Both raw paths use the same explicit Llama 3 role headers and system/user content,
with backend templating disabled. Tokenizer preflight found that the installed
engine inserts BOS even though the metadata omits an explicit add-BOS flag. Raw
text therefore omits literal BOS; encoded inputs must have exactly one BOS, three
header pairs and two turn terminators. The initial doubled-BOS preflight failed
before any prediction, released the model, and is preserved. Corrected load/token
checks passed on both paths before measurement. This is a compatibility fix, not
label- or output-driven prompt tuning.

Actual token arrays are recorded and hashed per raw request. Direct completions
receive those IDs; the Ollama raw path uses the same tokenizer with shifting and
truncation disabled. Its pinned implementation performs the same tokenization.
The input plus output budget must fit 8192. JSON schema and greedy/repetition
sampling controls match; sampler defaults are explicit, including seed 11,
temperature zero, repetition penalty 1.1 and last-N 64. Native microtasks remain
a separate framing reference, not the primary paired comparison.

Caches are allowed for both raw paths, with identical warmup/source order and a
fresh model allocation between cells. Prefix reuse is an observed runtime
behavior, not an assumed equal token count. Full token parity is checked; native
cache counters and units are retained without converting missing telemetry to
zero or inventing a common cache-hit ratio. Body/schema compilation, backend
floating-point behavior and process environments can still differ. This is an
API/lifecycle/configuration comparison with a matched observed engine, not proof
of a fundamentally different inference algorithm or bit-identical results.

## Ownership and observations

The existing daemon is borrowed only after an idle check. The runner loads and
unloads only the chosen local artifact and never stops the service. Direct
execution owns a separate process after Ollama is unloaded; cleanup terminates
only that process/tree. Unexpected resident models abort rather than being evicted.
Model use is serial, with no concurrent loaded comparison engines.

The worker's optional psutil monitor uses the existing isolated experiment
environment. Ordinary plans/replay/tests need only the application environment;
no torch, transformer or GLiNER import is required. Readiness needs four available
CPUs, at least 5.5 GiB available RAM and unused swap. A sampled 4.5 GiB engine RSS
cap and 512 MiB system reserve stop pressure events. This is not an OS-enforced
quota. The current observer/process controls target the Linux worker; equivalent
platform observers are still required for a final portable product.

Load/readiness, warmup, tokenization audit, generation HTTP round trip, native
prompt/decode/cache counters, sampled engine RSS and controller validation are
separate observations. Cold means a fresh engine allocation, not a flushed OS
file cache. Worker-local calls exclude LAN/queue latency. Controller validation
is replayed offline and includes gold scoring in its recorded duration; it is
not an isolated live validator benchmark. No end-to-end memory speedup, energy
claim or automatic backend selection follows from this pass.

## Offline verification

```bash
source .venv/bin/activate
python3 -m benchmarks.extraction.backend_runner
python3 -m pytest -q tests/test_backend_comparison.py tests/test_microtasks.py tests/test_extraction_generalization.py
python3 docs/testing/verify_refactor_baseline.py
python3 -m pip check
git diff --check
```

Expected plan:

```text
BACKEND PLAN OK: 51 cases; 9 routable microtasks; 5 cells; at most 129 predictions; offline only
Qualified controller input rejections: 0
```

Dedicated backend suite: **25 passed**; combined focused suites: **127 passed**.
The final combined suite passed after the BOS correction. Fake native replies
are explicitly software checks, not model measurements. Tests cover framing,
control preservation, task scope, grammar/sampling payloads, unknown cache counts,
truncation, qualification loss, resource cancellation, refusal to evict unrelated
models and rejection of rehashed outcomes that contradict native HTTP evidence.

Historical verifier: **115 unchanged evidence files, six publication manifests**,
unchanged **80-turn and 960-turn** summaries. Pip reports
`No broken requirements found.` The diff check is silent. No full-suite rerun is
required for these isolated experiment additions unless a new concern warrants it.

## Preparing another approved run

Default commands never allocate models. On the controller, create a fresh export:

```bash
python3 -m benchmarks.extraction.backend_runner --export .verification/backend-review-001
```

Transfer only requests and fresh code to the dedicated worker. Keep the accepted
corpus/gold and export manifest on the controller. Use an isolated environment
with existing pinned application requirements and `psutil==7.2.2`; the current
worker's experiment environment already has these. Do not install a second model
or replace the production Ollama service.

On the worker, inspect the exact installed GGUF and bundled server using local
paths discovered from the model's Modelfile and installed package:

```bash
python3 -m benchmarks.extraction.backend_runner --inspect --gguf MODEL_GGUF_PATH --server BUNDLED_LLAMA_SERVER_PATH --output native-lock.json
sha256sum requests.json native-lock.json
```

Replace uppercase paths with verified local files. Inspection reads API metadata,
file hashes and versions only; engine-load/token checks remain pending. Review
the native lock before passing its literal hashes to execution. Use a new output
directory for every cell; do not overwrite failed or completed evidence.

```bash
python3 -m benchmarks.extraction.backend_runner --execute --backend ollama --workload native_micro --requests requests.json --lock native-lock.json --reviewed-requests-sha256 REQUEST_SHA256 --reviewed-lock-sha256 LOCK_SHA256 --output 01-ollama-native_micro
python3 -m benchmarks.extraction.backend_runner --execute --backend ollama --workload matched_micro --requests requests.json --lock native-lock.json --reviewed-requests-sha256 REQUEST_SHA256 --reviewed-lock-sha256 LOCK_SHA256 --output 02-ollama-matched_micro
python3 -m benchmarks.extraction.backend_runner --execute --backend llama_cpp --workload matched_micro --requests requests.json --lock native-lock.json --reviewed-requests-sha256 REQUEST_SHA256 --reviewed-lock-sha256 LOCK_SHA256 --engine-from 02-ollama-matched_micro --output 03-llama_cpp-matched_micro
python3 -m benchmarks.extraction.backend_runner --execute --backend llama_cpp --workload qualified --requests requests.json --lock native-lock.json --reviewed-requests-sha256 REQUEST_SHA256 --reviewed-lock-sha256 LOCK_SHA256 --engine-from 02-ollama-matched_micro --output 04-llama_cpp-qualified
python3 -m benchmarks.extraction.backend_runner --execute --backend ollama --workload qualified --requests requests.json --lock native-lock.json --reviewed-requests-sha256 REQUEST_SHA256 --reviewed-lock-sha256 LOCK_SHA256 --output 05-ollama-qualified
```

Run serially, substituting both reviewed hashes. The completed matching Ollama
cell supplies the verified launch arguments. Any failed engine/token prerequisite
must be resolved before predicting cases; it is not an extraction-quality result.
The completed run followed this schedule. No Phase 4 work is included.

## Replay the current study

Artifacts remain private under `.verification/backends-stage3-20261210-001/`.
The corrected controller export is `controller-002`; the original export and
failed BOS preflight are preserved. The progress log is
`.verification/backend-comparison-20261210-001.log`. Original source is saved in
`frozen-code/` and each cell's `source/` directory. Do not copy private hardware
identities or deployment paths into public documentation.

All cells have finished and passed replay. From the controller checkout root:

```bash
python3 -m benchmarks.extraction.backend_runner --analyze .verification/backends-stage3-20261210-001/01-ollama-native_micro --bundle .verification/backends-stage3-20261210-001/controller-002
python3 -m benchmarks.extraction.backend_runner --compare .verification/backends-stage3-20261210-001/02-ollama-matched_micro .verification/backends-stage3-20261210-001/03-llama_cpp-matched_micro --bundle .verification/backends-stage3-20261210-001/controller-002
python3 -m benchmarks.extraction.backend_runner --compare .verification/backends-stage3-20261210-001/05-ollama-qualified .verification/backends-stage3-20261210-001/04-llama_cpp-qualified --bundle .verification/backends-stage3-20261210-001/controller-002
```

Expected native reference replay:
`BACKEND REPLAY: ollama native_micro 8/51 exact; complete`.
Both comparisons report
`BACKEND COMPARISON OK: per-case token parity reported; no backend selected`.
The microtask reports each contain 8/51 exact passages and claim totals
TP 12, FP 0, FN 88. Both qualified reports contain 2/51 exact passages,
TP 3, FP 20, FN 97 and 26 deadline failures. These replay commands allocate no
models and make no inference calls. A `complete` cell means all opportunities
were accounted for and cleanup passed; it does not mean all predictions succeeded.

Each cell stores `requests.json`, `lock.json`, `engine.json`, `properties.json`,
`warmup.json`, `native.jsonl`, `responses.jsonl`, server stderr, archived source
and finalized manifest. Replaying verifies source/input hashes and binds scored
text and counters to native HTTP events. Both successful and failed work stays
in the denominator. Comparison requires completed matching cells, matching
observed engine arguments/affinity beyond the private port, and equality of
available raw token sequences. Per-case missing token evidence stays explicit.
It never selects or migrates a backend automatically.

## Commit message

```text
test: compare matched Llama backends and document extraction limits

Preserve the native microtask reference and freeze paired raw-prompt workloads.
Verify exact weights, observed engine arguments and encoded token sequences.
Measure full-denominator qualified accuracy alongside lifecycle and cache costs.
Record identical paired outputs, deadline failures and negligible timing gains.
Keep production inference unchanged and preserve native replay evidence.
```
