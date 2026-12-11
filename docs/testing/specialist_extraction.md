# Revised investigation — Phase 4: three native extraction candidates

The [completed analysis](../development/specialist-extraction-001.md) records the results.
This phase builds and runs one serial comparison of NuExtract-1.5-tiny,
NuExtract-1.5-smol and Qwen3-1.7B. It does not change production inference,
admission, graph storage or the original studies. Models run locally with the
existing installed llama-server; online access is only for downloading public
artifacts and metadata, not inference.

## Frozen scope

The public [candidate registry](../../benchmarks/extraction/specialist_models.json)
pins upstream and GGUF revisions, weight hashes, file sizes and license metadata.
All three use Q8_0 to favor accuracy and reduce a mixed-quantization confound.
They run serially on the same dedicated CPU worker, four threads, zero GPU layers,
8192 context and batch/microbatch 512, with one loaded model at a time.
Quantization, parameter count, prompt and sampling remain parts of each configured
pipeline; this is not an isolated model-architecture or quantization experiment.

Every candidate receives the **same 51 accepted development passages**, with
unchanged canonical labels, 100 required claims and six required unresolved
fragments. Each also receives two unrelated native smoke checks and one warmup:
153 measured case predictions, six smoke predictions, three warmups. No routing,
source truncation, output repair, retry or fallback is allowed. No held-out source
is used. Every source remains in the denominator, including technical failures,
invalid output and unattempted work after a resource stop.

The two smoke checks test a literal material fact and two correctly paired
component/material records. Their schema, unrelated texts and exact expected
answers are frozen. Answers stay on the controller. A semantic smoke failure is
reported and does not remove a model from the 51-case comparison. An unsafe or
incompatible runtime stops before generation or ends the affected cell.

## Native formats and the deployment contract

- [NuExtract tiny](https://huggingface.co/numind/NuExtract-1.5-tiny) and
  [NuExtract smol](https://huggingface.co/numind/NuExtract-1.5-smol) receive the
  publisher's `<|input|>`, JSON-template and text framing, ending at `<|output|>`.
  Temperature is zero, with no repetition penalty.
- [Qwen3-1.7B](https://huggingface.co/Qwen/Qwen3-1.7B) receives its chat frame with
  the hard nonthinking switch. Temperature 0.7, top-p 0.8, top-k 20 and min-p 0
  follow its nonthinking recommendation. The empty thinking block is already in
  the input; generated reasoning is not stripped or repaired.
- Seed 11, presence/frequency penalties zero and the resource/output limits are
  fixed. Exact sampling payloads are preserved. No sampler tuning follows results.

The full task uses one source-independent, blank qualified-claim template and
its recursive JSON Schema, including evidence quotations, scope, requirements,
exceptions, timing, bindings, references and applicability. The two declared
subject-focused tasks prefill the template's subject from the existing task focus;
this is provided task scope, not an extracted answer. No case IDs, expected facts,
counts, claim boundaries or document provenance enter requests.

The NuExtract prompt retains its native text/template structure; Qwen additionally
receives the existing field/vocabulary instructions. The same controlled ontology
is enforced by the sampler schema. This is explicitly a **qualified-claim deployment
task**, requiring classification and structured qualifiers as well as literal
copying. NuExtract's extractive training does not establish those capabilities.
The native smoke scores distinguish basic literal extraction from this harder
contract. A poor full-contract result is not proof that the model cannot extract
useful literal fields, nor is a good smoke score proof that it can supply graph
memory safely. No second model translates or repairs the output.

The controller only reads strict JSON, resolves unique exact quotations to source
offsets and applies the existing qualified-claim validator/scorer. It does not
invent categorical labels, conditions or missing fields from gold annotations.
Structural validity and source grounding are reported separately from semantic
correctness. Controller validation timing includes gold scoring, so it is not an
isolated live validator or end-to-end pipeline benchmark.

## Preflight and resource policy

Downloaded bytes must match the declared upstream LFS SHA256 and size. The native
lock hashes the installed engine/libraries, exact weights and original tokenizer
files. Native model-code execution and new tensor-loading libraries are not
required; the worker reuses its isolated experiment environment.

Before any prediction, every candidate passed **53 full-prompt token checks**
against its pinned original tokenizer, without context truncation. Qwen's native
frame also matched its original Jinja template with thinking disabled. Full token
arrays are supplied directly to completion; the server tokenizer is audited with
special-token insertion disabled, avoiding dependence on converted GGUF BOS
defaults. Original tokenization still determines the complete actual input.

An initial preflight stopped before loading a model because the zero-swap gate
found 8 KiB of idle swap despite ample available RAM and no observed traffic.
That failed preflight is preserved. Before any predictions, the policy was revised
to permit at most 1 MiB idle swap at readiness while recording its exact baseline.
Any subsequent swap-in/out traffic or more than 64 KiB growth stops execution.
Readiness still requires at least 5.5 GiB available RAM and four available CPUs.
A sampled 4.5 GiB engine RSS cap and 512 MiB system reserve apply during requests;
these are observations/cancellation gates, not OS-enforced quotas.

Each passage has 1024 output tokens and a **60-second deadline**, including its
token audit. Truncated prefixes are undelivered even when parseable. A failure is
not retried. The runner continues only after observing idle engine slots within
five seconds; pressure, token mismatch or unverified recovery stops the cell.
Missing remainder stays scored as unattempted. Owned processes are terminated at
cleanup; the existing Ollama daemon and unrelated models are never stopped or
evicted. Worker-local times exclude LAN, queues and durable memory writes.

Prediction deadlines alone permit up to 153 minutes for the case matrix, plus
up to nine minutes for smokes/warmups and readiness/recovery overhead. The fixed
order and single seed are a development screen, not randomized replication,
confidence intervals or held-out model selection. Load is fresh allocation, not
a guaranteed cold filesystem cache; native cache fields retain native meanings.

## Verification and testing protocol

From the checkout root, activate the existing environment:

```bash
source .venv/bin/activate
python3 -m benchmarks.extraction.specialist_runner
python3 -m pytest -q tests/test_specialist_extraction.py tests/test_backend_comparison.py tests/test_extraction_generalization.py
python3 docs/testing/verify_refactor_baseline.py
python3 -m pip check
git diff --check
```

Expected plan:

```text
SPECIALIST PLAN OK: 3 candidates; 51 cases each; 153 case predictions; offline only
```

Dedicated specialist suite: **26 tests**; combined suites: **86 tests**.
Tests use synthetic replies for software verification, not model measurements.
They cover all-source participation, native framing, task scope, sampler pins,
qualifier loss, native pairing, failed empty-gold cases, original token parity,
pressure/deadline handling, recovery and rejection of rehashed outcomes that
contradict native HTTP evidence. Historical verification must report 115 unchanged
evidence files, six publication manifests and unchanged 80-/960-turn summaries.
Pip should report `No broken requirements found.` The diff check should be silent.

## Current execution and offline replay

Private artifacts: `.verification/specialists-stage4-20261210-001/`.
Progress log: `.verification/specialists-stage4-20261210-001.log`.
The final pre-run export is `controller-002`. The original export and failed
preflight remain preserved. `token-preflight-002/` records all three successful
full token checks. Public documentation omits private worker identities/paths.

All cells have finished and passed replay. Replay without allocating a model:

```bash
specialist_study=.verification/specialists-stage4-20261210-001
python3 -m benchmarks.extraction.specialist_runner --analyze "$specialist_study/01-nuextract15-tiny" --bundle "$specialist_study/controller-002"
python3 -m benchmarks.extraction.specialist_runner --analyze "$specialist_study/02-nuextract15-smol" --bundle "$specialist_study/controller-002"
python3 -m benchmarks.extraction.specialist_runner --analyze "$specialist_study/03-qwen3-17b" --bundle "$specialist_study/controller-002"
```

Each prints `SPECIALIST REPLAY: CANDIDATE X/51 exact; Y/2 native smokes; STATUS`,
with these measured outputs:

```text
SPECIALIST REPLAY: nuextract15-tiny 0/51 exact; 1/2 native smokes; complete
SPECIALIST REPLAY: nuextract15-smol 0/51 exact; 2/2 native smokes; complete
SPECIALIST REPLAY: qwen3-17b 0/51 exact; 2/2 native smokes; complete
```
 `complete` means
all opportunities are recorded and cleanup passed, not that every prediction
succeeded. Every cell preserves connected source-only requests/results in
`cases.jsonl` and `smokes.jsonl`, raw HTTP evidence in `native.jsonl`, warmup,
engine/properties, stderr, runtime lock and a complete archived Python source
inventory. Final manifests hash the evidence. Replay binds scored text, schema,
sampler and tokens to native responses and the frozen controller request bundle.

## Another explicitly requested run

Create fresh paths; never overwrite evidence:

```bash
python3 -m benchmarks.extraction.specialist_runner --export .verification/specialist-review-NEW
```

Transfer only the frozen requests and code to the worker. Downloaded model and
original tokenizer files must match the registry. Inspect them into a fresh lock:

```bash
python3 -m benchmarks.extraction.specialist_runner --inspect --downloaded downloaded.json --server LOCAL_SERVER_PATH --output native-lock-NEW.json
sha256sum requests.json native-lock-NEW.json
```

Review the literal hashes and execute each candidate serially into a fresh output:

```bash
python3 -m benchmarks.extraction.specialist_runner --execute --candidate nuextract15-tiny --requests requests.json --lock native-lock-NEW.json --reviewed-requests-sha256 REQUEST_SHA256 --reviewed-lock-sha256 LOCK_SHA256 --output native-tiny-NEW
python3 -m benchmarks.extraction.specialist_runner --execute --candidate nuextract15-smol --requests requests.json --lock native-lock-NEW.json --reviewed-requests-sha256 REQUEST_SHA256 --reviewed-lock-sha256 LOCK_SHA256 --output native-smol-NEW
python3 -m benchmarks.extraction.specialist_runner --execute --candidate qwen3-17b --requests requests.json --lock native-lock-NEW.json --reviewed-requests-sha256 REQUEST_SHA256 --reviewed-lock-sha256 LOCK_SHA256 --output native-qwen-NEW
```

Uppercase identifiers are reviewed local paths/hashes, not shell commands. Do not
start another run merely to replay the current evidence. Ordinary imports, plans
and tests never download models or contact an inference service.

## Commit message

```text
test: compare three native extraction pipelines on accepted development sources

Pin NuExtract tiny/smol and Qwen3 artifacts, tokenizers and native input formats.
Measure complete qualified claims, native smoke pairing and deadline failures.
Preserve connected requests, raw outputs, resource observations and replay hashes.
Keep production memory and historical experiment evidence unchanged.
```
