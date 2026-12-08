# Stage 5 follow-up: guided extraction smoke comparison

This development-only follow-up responds to an interrupted first comparison:
three completed Llama 3.2 3B cases exhausted both attempts with invalid candidate
shapes. All six responses were syntactically valid JSON. Evidence offsets also
missed supporting text. These partial observations do not rank the model pool.
The interrupted bundle is retained unchanged and is not resumed or merged.

## Scope and protocol

`benchmarks/extraction/guided_extraction.py` is experimental tooling, separate
from the established extractor and its historical replay behavior. The accepted
claim schema, annotations, source passages, validator, admission and scoring are
unchanged. No application database is opened.

- Explicit field types and two invented examples replace compressed instructions.
  Examples are not derived from benchmark annotations. Sources and previous model
  output remain untrusted data, and no annotated answers enter model prompts.
- Ollama receives a JSON schema in `format`, generated from the actual Pydantic
  candidate contract and public relation vocabulary. Schema grammar constrains
  shape, not semantic correctness; ordinary model validators still run afterwards.
- The measured smoke wire format replaces every evidence span with
  `{"quote":"exact source substring"}`, including bindings/antecedents/unresolved
  evidence. The adapter converts only exact, unique matches to Unicode offsets.
  Missing, empty, repeated (including overlapping) or mixed quote/offset evidence
  fails. There is no fuzzy matching or automatic selection of an occurrence.
- Complete supporting quotes must cover claim content. The unchanged parser
  still checks grounding, references, units, expression structure and bindings.
  Quotation matching alone does not prove entailment or complete qualification.
- At most one retry supplies bounded field-specific diagnostics and a bounded
  previous-response prefix, explicitly marked when truncated. The complete
  original source remains in every request. Nothing repairs or admits bad output.
- The offset transport is available for offline comparison tests; this live smoke
  uses quotes only. Prompt, schema and transport change together, so comparison
  against the interrupted run cannot attribute improvement to any one change.

The default smoke uses one seed (11) and the same three **development** cases for all
four installed candidates, in configured candidate order:

| Case | Diagnostic coverage |
| --- | --- |
| `ex2-document-osha-00` | Several independently required knowledge items and shared before-event timing |
| `ex2-document-fda-00` | Grouped numeric limits, paired units and a shared cooling clock |
| `ex2-document-niosh-00` | Descriptive findings with source qualifications |

This gives **12 scored cases**, plus one unscored calibration per model. Settings
remain CPU-only, four threads, 8192-token context, 2048-token scored output limit,
temperature zero, repeat penalty 1.1 and 6 GiB reported allocation ceiling. Model
metadata and native templates use the reviewed resource lock. No models are
pulled or substituted. No batching, backend migration, full matrix, held-out
execution, ranking or automatic model selection is included.

A candidate-specific HTTP 400/500 failure is retained without format fallback;
that candidate stops and the next is attempted after cleanup. Other transport,
metadata or allocation failures stop the smoke. `COMPLETED_WITH_ERRORS` therefore
means the procedure finished with missing candidate cases, not scientific success.

## Offline verification

From the repository root with the existing environment activated:

```bash
python3 -m pytest -q tests/test_guided_extraction.py tests/test_guided_smoke.py
python3 -m benchmarks.extraction.guided_smoke
python3 -m pytest -q tests/test_model_comparison.py
python3 docs/testing/verify_refactor_baseline.py
python3 -m pytest -q
python3 -m pip check
git diff --check
```

Expected dedicated results: **37 passed** for guided extraction/smoke and
**47 passed** for the established comparison tests. The offline plan prints:

```text
PLAN ONLY: development; 4 models x 3 cases = 12; no requests or files
ANNOTATIONS SHA256: 1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44
```

The tests exercise exact/ambiguous Unicode evidence, nested evidence ownership,
unchanged grounding, retry feedback, budget limits, all four mock models,
unsupported schema handling, cancellation/unload, replay and audit tampering.
The evidence verifier must report unchanged historical artifacts. Ordinary tests
skip opt-in LAN/performance cases; no offline command performs real inference.
`pip check` prints `No broken requirements found.`; `git diff --check` is silent.

## Authorized smoke execution

Execution remains explicit. The current user instruction authorizes this small
smoke, not the full comparison or held-out cases. For a future independent run,
first follow the [resource/metadata preflight](qualified_claims_stage5.md), review
the actual worker/template/quantization pins and save a fresh reviewed lock.
Confirm dedicated worker use, stable memory allocation and no active swapping.
Never mark a synthetic lock as measured. Keep endpoints and operational snapshots
in ignored local artifacts.

With the reviewed lock hash and annotation hash copied into the named variables:

```bash
python3 -u -m benchmarks.extraction.guided_smoke \
  --execute --lock .verification/model-preflight.json \
  --reviewed-lock-sha256 "$DYNA_COMPARE_LOCK_SHA" \
  --reviewed-annotations-sha256 "$DYNA_COMPARE_LABEL_SHA" \
  --output data/experiments/extraction-v2/guided-smoke-001 \
  > .verification/stage5-guided-smoke-001.log 2>&1
```

Use fresh output/log names. Progress includes `MODEL ...` and
`CASE 1/12 ... valid|failed tp=... fp=... fn=...`. Expected procedural completion:

```text
SMOKE FINISHED: COMPLETED 12
```

This does not imply acceptable accuracy. A valid response can still omit facts,
misstate conditions or disagree with the reviewed structure. Inspect all semantic
mismatches and unresolved fragments before proposing a full comparison.

Watch the log from another terminal:

```bash
tail -f .verification/stage5-guided-smoke-001.log
```

Ctrl+C stops the **viewer only**. To stop a foreground runner, interrupt its own
terminal. For a background runner, send `kill -INT <verified-runner-PID>` and wait
for its manifest to record cancellation and its final audit to show an empty
worker model list. Do not overwrite a cancelled bundle or treat it as complete.

To inspect remaining candidates after an operational failure, use a **fresh**
bundle with explicit `--candidates qwen35-08b qwen35-2b` (or another known subset).
The offline plan and scored-case denominator reflect that subset. Source passages,
seed, schema and controls are unchanged; unknown/duplicate/empty selections fail.
This is not resumption or pooling of runs. Keep partial summaries separate and
report missing cases rather than treating timeouts as semantic zeroes. If code
changes between diagnostic sessions, retain its frozen source and verified replay
report; replay requires the matching implementation and rejects changed code.

## Offline result review

```bash
python3 -m benchmarks.extraction.guided_smoke \
  --analyze data/experiments/extraction-v2/guided-smoke-001
```

Expected prefix: `SMOKE ANALYSIS OK:` followed by status, completed-case count,
per-model validation/strict claim metrics, retries, token counts and timings.
`selected_model` is always null. Failed/cancelled bundles can replay completed
cases, with unscored native attempts kept separate.

The bundle preserves its design/schema/examples, reviewed lock, selected source
texts/expected annotations, source-context policy, frozen implementation,
wire responses, exact request prompts, quote-to-offset resolutions, diagnostics
and raw native HTTP audit. Replay checks artifact/source hashes, native
schema/CPU/identity controls, wire response correspondence and deterministic
normalization/validation/scoring. Frozen source is never executed automatically;
replay requires the matching implementation.

Allocation observations are not OS RSS or continuous memory peaks. Coordinator
RSS is explicitly unmeasured for this smoke. Review worker/host OS memory and swap
separately before deployment. A three-passage development sample cannot establish
held-out quality, independent statistical confidence or a winning model.

Suggested commit message:

```text
feat: add schema-guided extraction and auditable development smoke tests

Clarify candidate fields with independent examples and actionable retry feedback.
Resolve unique source quotations to offsets through unchanged claim validation.
Add a four-model development-only smoke comparison with raw audit replay.
Preserve historical extractors, annotations, interrupted runs and held-out gates.
```
