# Worker utilization — Stage 1: repair the extraction baseline

This stage implements a diagnostic baseline, not task decomposition, new model
selection, backend migration or hardware tuning. Existing application code,
annotations, measured protocols, published results and private settings remain
unchanged. The new entry point is `benchmarks.extraction.baseline_runner`.

## Scope and interpretation

Five arms reuse the same seven development extraction passages, strict canonical
validator, labels, seed 11, CPU allocation, 8192-token context, 2048-token extraction
output budget and request safety timeout from the existing capability profile:

| Arm | Generation schema | Source prompt | Sampler |
| --- | --- | --- | --- |
| `control` | Historical | Historical, with examples | Historical overrides |
| `schema` | Dependent fields constrained | Historical | Historical overrides |
| `source` | Historical | Example-free, source-only policy | Historical overrides |
| `sampler` | Historical | Historical | Explicit shared sampler values |
| `repaired` | Constrained | Example-free | Explicit shared values |

Only compare a single-change arm with a fresh matched control to attribute an
effect. The combined arm measures the resulting configuration, not the cause of
an improvement. Historical timing is context rather than a randomized matched
control. This small screen does not estimate a general capability maximum.

The schema encodes kind/modality and rule-polarity combinations, quantity
amount/unit requirements, numeric-only attributes, timing limits, expression
group/atom alternatives, NOT arity, and quantitative ordered comparisons.
The canonical contract and evidence/grounding checks still run afterward.
Not every semantic validator can be encoded as a generation grammar. Successful
grammar compilation and improved extraction remain unestablished until measured.
Unsupported grammar stops execution; there is no JSON-only fallback.

The example-free prompt identifies message as the sole evidence source and
retains qualifiers, time origins, references and pronoun bindings. This is a
prompt-isolation experiment, not a guarantee against prompt injection or omitted
facts. Valid empty outputs still count as missing required claims.

Shared request values are temperature 0, repetition penalty 1.1, repetition
window 64, presence/frequency penalties 0, top-k 0, top-p 1 and min-p 0. Seed,
CPU threads, context and thinking-off controls remain explicit. Native templates,
stop sequences and defaults remain pinned/audited; these are controlled deployed
configurations, not mathematically identical samplers across model families.
Supported fields are verified against the [pinned Ollama API options](https://github.com/ollama/ollama/blob/v0.40.21/api/types.go).

Two identical requests precede extraction, using the extraction schema and system
prompt but an assertion-free calibration message and a 128-token output budget.
They measure first-versus-repeated requests after loading; the first is not a
guaranteed cold-cache measurement. Record native cached counts, prompt evaluation,
decode and load timings separately. Missing counters mean unknown, not zero.
Native `*_duration` counters are nanoseconds; reported wall/generation summaries
use seconds. Generation elapsed includes client/allocation checks; repair totals
exclude subsequent validation and prompt construction, so they are not total
repair pipeline cost.
Do not infer a universal cache mechanism or a cache-hit denominator from these
counters. Original native replies for every extraction remain in the audit too.
First-pass/final fidelity and retry cost are separate; every attempt is retained.

## 1. Offline verification

From the repository root:

```bash
source .venv/bin/activate
python3 -m pytest -q tests/test_extraction_baseline.py
python3 -m benchmarks.extraction.baseline_runner
python3 -m benchmarks.extraction.baseline_runner --variant control
python3 -m pytest -q
python3 docs/testing/verify_refactor_baseline.py
python3 -m pip check
git diff --check
```

Expected dedicated result: **52 passed**. Expected full result: **1330 passed,
18 skipped** without LAN/performance opt-ins. The tests check every frozen capability label against
the schema alternatives, reject known malformed combinations, preserve control
arms and source strings, exercise actual canonical validation over mocked HTTP,
and test first-pass/retry accounting, missing cache counters, thinking controls,
execution gates, cancellation, transport errors, cleanup and rehashed tampering.
They make no LAN requests and provide no measured model-quality evidence.

Plan output:

```text
PLAN ONLY: repaired; 7 development extractions + 2 cache probes; at most 16 predictions; no requests or files
DESIGN SHA256: <current design hash>
```

The control prints the same line with `control` instead of `repaired` and its own
hash. The full suite must pass with only the existing opt-in skips. The historical
verifier must report 115 unchanged evidence files, six publication manifests and
unchanged 80-turn/960-turn summaries. `pip check` must print
`No broken requirements found.`; `git diff --check` is silent.

## 2. Review before measured inference

Stage implementation is separate from running a new model experiment. Start
with the existing Llama 1B candidate as a diagnostic baseline, not a selected
production model. Review the existing private model lock and hardware inventory
using the [capability protocol](capability_battery.md). Keep the worker dedicated
and fixed-memory; do not stop other workloads automatically or pull new models.
The reviewed hashes must identify actual files and the selected arm.

Compute hashes offline, after reviewing their contents:

```bash
python3 - <<'PY'
from pathlib import Path
from benchmarks.extraction.corpus import digest
from benchmarks.extraction.baseline_runner import plan
from src.storage.claim_store import digest as record_digest
print('LOCK SHA256:', digest(Path('.verification/model-preflight.json')))
print('HARDWARE SHA256:', digest(Path('.verification/capability-hardware.json')))
for variant in ('control', 'schema', 'source', 'sampler', 'repaired'):
    print(variant, 'DESIGN SHA256:', record_digest(plan(variant)))
PY
```

Hash computation does not constitute semantic review. Preserve the existing draft
corpus review status. Set `DYNA_BASELINE_LOCK_SHA`, `DYNA_BASELINE_HARDWARE_SHA`
and `DYNA_BASELINE_DESIGN_SHA` to the reviewed printed values. Each arm has a
different design hash. These environment values contain hashes, not credentials.

## 3. Separately approved execution and replay

Once execution is authorized, this example runs **one control arm** on the
installed Llama 1B candidate. Use a fresh output directory and log name. Redirection
creates the named log, so choose a new filename as well.

```bash
python3 -u -m benchmarks.extraction.baseline_runner \
  --execute --variant control --candidate llama32-1b \
  --lock .verification/model-preflight.json \
  --hardware .verification/capability-hardware.json \
  --reviewed-lock-sha256 "$DYNA_BASELINE_LOCK_SHA" \
  --reviewed-hardware-sha256 "$DYNA_BASELINE_HARDWARE_SHA" \
  --reviewed-design-sha256 "$DYNA_BASELINE_DESIGN_SHA" \
  --output data/experiments/extraction-v2/baseline-control-001 \
  > .verification/baseline-control-001.log 2>&1

python3 -m benchmarks.extraction.baseline_runner \
  --analyze data/experiments/extraction-v2/baseline-control-001
```

Successful procedural completion ends with:

```text
BASELINE FINISHED: COMPLETED 7
BASELINE ANALYSIS OK: {
  ...
}
```

Completion does not require accurate answers. Inspect `first_pass`, `final`,
`repair_requests`, `repairs_to_exact`, `repair_generation_seconds`, `cache_probes`,
`exact_delivery_by_deadline_seconds` and
the native audit. Schema-invalid responses count as failed delivered extraction;
timeouts, repetition aborts and output-limit endings retain unknown accuracy.
Transport/schema-server failures stop the arm and preserve its prefix; owned
residency is released in cleanup. Cancellation may leave an unscored native
attempt, reported explicitly. There are no automatic full/confirmation runs.
At most 16 predictions occur per arm, each bounded by the profile's 1200-second
safety limit; this is not an acceptable application deadline. Arms can take much
longer than simple-fact latency suggests. Do not launch all arms unattended.

Replay requires matching source hashes. Existing measured capability bundles
remain replayable with their original code because their source files are not
modified by this stage. New bundles snapshot every protocol dependency.

## Platform independence and next stages

The final runtime and automated profiler must support equivalent operation across
platforms. Store explicit units, backend identities, capabilities and unavailable
measurements; use OS/backend-specific adapters and capability-based decisions.
Do not assume Linux paths, Proxmox, fixed node numbers, or a particular GPU API
in the eventual profiling policy. Platform-specific collectors must identify
their scope; absent support is unknown rather than a zero-capability claim.

This stage uses the existing Linux hardware evidence adapter and Ollama adapter;
it does not claim Windows/macOS discovery support or refactor production runtime.
Those adapter implementations belong to later stages. No new Linux-only discovery
or remote-shell dependency is added to the baseline protocol.

After Stage 1 verification, the remaining separately approved stages are task
decomposition, promising-assignment/model optimization, execution/backend tuning,
end-to-end memory testing, and automated portable profiling/placement. Compare
Node 1 alone with distributed configurations before declaring Node 2 useful.

## Commit message

```text
feat: add controlled extraction baseline repair diagnostics

Add versioned schema, source-prompt and sampler arms with cache probes.
Separate first-pass fidelity from retry benefit and retain native audit replay.
Preserve historical protocols and document portable profiling requirements.
```
