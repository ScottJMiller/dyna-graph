# Revised investigation — Phase 2: encoder screen verification

Execution update (2026-12-10): the approved screen completed. See the
[result report and frozen/corrected replay commands](../development/encoder-screen-001.md).
The native categorical-reader correction adds two software regressions; the final
focused suite passed 75 tests. The historical full-run observation below remains
unchanged; the new full count is an expectation, not a repeated full run.

This step records acceptance of the reconciled 51-case revision-2 corpus and adds
one local encoder screen. [Design and limitations](../../benchmarks/extraction/encoder/README.md).
It does not run models, install dependencies, download weights, change private
settings/services or replace production extraction. Existing draft cards and
manifest remain historical; the separate acceptance receipt pins their bytes.

## 1. Ordinary offline verification

From the checkout root with the existing application environment:

```bash
source .venv/bin/activate
python3 -m benchmarks.extraction.encoder_runner
python3 -m pytest -q tests/test_encoder_screen.py tests/test_extraction_generalization.py
python3 -m pytest -q
python3 docs/testing/verify_refactor_baseline.py
python3 -m pip check
git diff --check
```

Expected plan output:

```text
ENCODER PLAN OK: 51 accepted development cases; offline only
Native runtime, weights and inference remain a separate execution gate.
```

The dedicated suites test acceptance identities, source-only export, native output
shape, canonical reconstruction, confidence/span rejection, missing qualifications,
missing numeric assertions, Unknown name/value distinctions, whole-passage
escalation, empty-gold accounting, input-limit rejection without truncation,
explicit execution gates, subprocess deadlines/cleanup and partial-run replay.
Synthetic native-shaped responses are software tests, not model performance.
Ordinary commands must not import torch, Transformers or GLiNER2. No extra package
is needed to run these tests. Expected dedicated result: **75 passed** (40 encoder and 35 corpus tests).
Expected full suite: **1618 passed, 18 skipped** (1636 collected).

Verification performed: the full run passed **1606 tests with 18 skips** in
11 minutes 37 seconds. It collected before ten additional qualified/numeric
regressions were added. The final focused run passed **all 73 tests**, including
those ten additions and the corrected upper-bound guard. The current full-suite
count above includes these additions; it is not a second full-run observation.
The pinned torch-free schema builder also produced four grouped structures
without loading a model. Historical evidence verification, dependency checks
and the final diff check passed.

Historical verifier expectation: **115 unchanged evidence files, six publication
manifests**, unchanged **80-turn and 960-turn** results. Pip prints
`No broken requirements found.` The diff check is silent.

Optional source-only preparation, still without model loading:

```bash
python3 -m benchmarks.extraction.encoder_runner --export .verification/encoder-review-001
python3 -m json.tool .verification/encoder-review-001/manifest.json
```

Expected: `SOURCE-ONLY EXPORT OK: 51 cases; <SHA256>` and a manifest pinning corpus,
source code, checkpoint, schema and frozen controls. The directory must be new;
reusing it must fail rather than overwrite an earlier export. Inspect requests to
confirm they contain only protocol, source, scope and schema hash. Keep this
manifest on the controller. Only `requests.json` is needed by the worker.

## 2. Separate native preparation — wait for execution approval

These commands are documented for the next approval; they were **not run** as
part of implementation. Use Python 3.12+ in an isolated environment on the worker,
with at least four available CPU threads and sufficient idle RAM. The runtime
profile still requires a clean dependency-resolution/native-load check. An
installation incompatibility is a preparation failure, not an extraction result.
No VM/host change or service interruption is implied by these commands.

```bash
python3 -m venv .verification/encoder-venv
source .verification/encoder-venv/bin/activate
python3 -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.15.0
python3 -m pip install -r requirements.txt -r benchmarks/extraction/encoder/requirements.txt
python3 -m pip check
python3 -m pip freeze > .verification/encoder-environment.txt
hf download fastino/gliner2.5-small-v1 --revision b5d42bf7dc7d01c40304ae4ed43c2f13c325a75b --include config.json encoder_config/config.json model.safetensors tokenizer.json tokenizer_config.json --local-dir .verification/encoder-model
python3 -m benchmarks.extraction.encoder_runner --inspect --model-dir .verification/encoder-model --output .verification/encoder-native-lock.json
python3 -m json.tool .verification/encoder-native-lock.json
```

Expected inspection: `NATIVE IDENTITY WRITTEN; no model inference`. It verifies
published file hashes and direct package versions, reports real OS/CPU/RAM and
records a dynamic free-memory snapshot. Stop if identity differs. This does not
prove the full runtime works, and is not a hardware recommendation. Keep the
lock and complete environment record with results. The model loader subsequently
uses these files offline; it must not request remote model code or hosted inference.

## 3. Explicit approved native screen and replay

After transferring `requests.json` to the worker and reviewing the lock:

```bash
sha256sum .verification/encoder-review-001/requests.json .verification/encoder-native-lock.json
python3 -m benchmarks.extraction.encoder_runner --execute --requests .verification/encoder-review-001/requests.json --model-dir .verification/encoder-model --lock .verification/encoder-native-lock.json --reviewed-requests-sha256 REPLACE_WITH_REQUEST_SHA256 --reviewed-lock-sha256 REPLACE_WITH_LOCK_SHA256 --output .verification/encoder-native-001
```

Replace both uppercase placeholders with reviewed literal hashes. No automatic
approval or background launch occurs. Native execution prints one `ENCODER n/51`
line per attempted source. Cold-load/API failures occur before measured sources.
A timeout, pressure event, invalid wire response or cancellation ends the owned
worker and retains partial results; no retry or fallback is hidden. Inspect
`worker.stderr.log` alongside each request/raw response in `responses.jsonl`.

Copy the native output directory to the controller and use its original export:

```bash
source .venv/bin/activate
python3 -m benchmarks.extraction.encoder_runner --analyze .verification/encoder-review-001 --native .verification/encoder-native-001 --output .verification/encoder-analysis-001.json
```

Expected replay format: `ENCODER REPLAY: <exact>/51 exact; <validated> validated;
<complete/failed/interrupted>`. No performance result is predicted in advance.
The JSON includes all cases and unchanged control coverage. Timing is local-worker
round trip, not LAN or complete graph-memory delivery. Native Llama expanded-corpus
quality remains explicitly unmeasured. Bring results back for review before tuning
schema, changing thresholds, selecting a model or starting the next phase.

## Commit message

```text
test: add bounded local encoder extraction screen

Record acceptance of the reconciled 51-case development corpus.
Pin one GLiNER2 boundary checkpoint and isolate optional CPU dependencies.
Add source-only requests, grouped-record reconstruction and whole-passage escalation.
Preserve raw request/output pairs, runtime identities and deadline/RSS observations.
Replay complete-claim scores with all escalations and unfinished cases included.
Keep frozen controls and production memory unchanged; defer native execution.
```
