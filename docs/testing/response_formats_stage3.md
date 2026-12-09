# Response-format screen — Phase 3 verification

Read the [design and wire contract](../development/response_formats.md) before
approving measured execution. This phase implements response formats only;
request presentation stays fixed. Application code, prior experiment code,
corpora, labels, private settings and published results are unchanged.

## 1. Install the optional benchmark dependency

From the repository root:

```bash
source .venv/bin/activate
python3 -m pip install -r benchmarks/extraction/requirements-formats.txt
python3 -m pip check
```

Expected: PyYAML **6.0.4** is installed or already satisfied, and pip reports
`No broken requirements found.` This dependency is for the YAML benchmark; the
main requirements file remains unchanged. Package installation may need Internet
access; extraction, parsing and evaluation use no cloud service or paid API.

## 2. Offline verification

```bash
python3 -m pytest -q tests/test_response_formats.py
python3 -m benchmarks.extraction.format_runner
python3 -m benchmarks.extraction.format_runner --profile seven
python3 -m pytest -q
python3 docs/testing/verify_refactor_baseline.py
git diff --check
```

Expected dedicated result: **83 passed**. Expected full result: **1476 passed,
18 skipped** without hardware opt-ins.
The dedicated tests cover 552 capability format roundtrips, all 30 document-label
roundtrips, literal escaping, Unicode/CRLF, quantities, conditions, nested groups,
deadlines, binding ownership, repeated evidence, strict YAML parsing, malformed
records, source hallucination rejection, every model/format cell over mocked HTTP,
no native format in unconstrained arms, timeouts, cancellation, cleanup, gates,
expanded-profile freezes and rehashed evidence damage. These tests are not model
performance results and make no LAN requests.

Expected plan headers:

```text
PLAN ONLY: screen; 5 candidates; 4 response arms; 20 cells; 60 first-pass cases; no requests or files
CASE LIMITS: 512 output tokens; 60 seconds; no repairs
PLAN ONLY: seven; 5 candidates; 4 response arms; 20 cells; 140 first-pass cases; no requests or files
```

Each plan also prints the current design hash and the ordered 20-cell schedule.
All screen cells use the same three source IDs, with rotated positions. Requests
are fixed JSON text containing message and task_scope; only response instructions
and the explicitly declared native-grammar arm change. Empty/invalid output does
not earn exact-delivery success. The historical verifier must report 115 unchanged
evidence files, six publication manifests and unchanged 80-turn/960-turn summaries.
The diff check is silent.

## 3. Separately approved preparation

After implementation review, authorized metadata inspection reads the five
installed artifacts without loading models:

```bash
python3 -m benchmarks.extraction.format_runner --inspect \
  --output .verification/formats-preflight-001.json
```

Expected: `FORMAT PREFLIGHT: draft, not approved; 5 artifacts inspected; no models loaded`.
Use a fresh private output. Review actual models, quantizations, full digests,
templates, defaults, thinking capabilities, byte-level BPE support, versions,
endpoints and thread settings. The four workers share one endpoint/runtime; the
coordinator reference is separate. No new model pulls or backend fallback occur.
After actual review and confirming dedicated resources, set reviewed,
exclusive_roles and tokenizer_and_framing_reviewed true in this new record.

Supply fresh private role hardware records in the existing format described by
the [assignment protocol](worker_assignments_stage2.md): roles.coordinator and
roles.worker each contain worker inventory, and host/fixed VM configuration when
the role is virtualized. Capture on the actual machines, not the coordinator
twice. Current inventory collection is Linux-specific. Preserve real endpoints
and inventories outside Git. Require a dedicated idle inference service and fixed
resources; no other workload is stopped automatically.

Compute acknowledgments offline after reviewing the actual files:

```bash
python3 - <<'PY'
from pathlib import Path
from benchmarks.extraction.corpus import digest
from benchmarks.extraction.format_protocol import plan
from src.storage.claim_store import digest as record_digest
print('LOCK SHA256:', digest(Path('.verification/formats-preflight-001.json')))
print('HARDWARE SHA256:', digest(Path('.verification/formats-hardware-001.json')))
print('SCREEN DESIGN SHA256:', record_digest(plan('screen')))
print('SEVEN DESIGN SHA256:', record_digest(plan('seven')))
PY
```

Hash computation does not constitute semantic acceptance. Keep the existing
capability review status; this step does not manufacture corpus approval.
Set DYNA_FORMAT_LOCK_SHA, DYNA_FORMAT_HARDWARE_SHA and DYNA_FORMAT_DESIGN_SHA
to the reviewed printed values for the selected profile.

## 4. Separately approved one-cell execution

Example: one installed Llama 1B candidate using delimited output. Choose fresh
bundle and log names, and run from the unchanged reviewed checkout:

```bash
python3 -u -m benchmarks.extraction.format_runner \
  --execute --candidate llama32-1b --format lines \
  --lock .verification/formats-preflight-001.json \
  --hardware .verification/formats-hardware-001.json \
  --reviewed-lock-sha256 "$DYNA_FORMAT_LOCK_SHA" \
  --reviewed-hardware-sha256 "$DYNA_FORMAT_HARDWARE_SHA" \
  --reviewed-design-sha256 "$DYNA_FORMAT_DESIGN_SHA" \
  --output data/experiments/extraction-v2/formats-llama1b-lines-001 \
  > .verification/formats-llama1b-lines-001.log 2>&1

python3 -m benchmarks.extraction.format_runner \
  --analyze data/experiments/extraction-v2/formats-llama1b-lines-001
```

Expected procedural completion:

```text
FORMAT FINISHED: COMPLETED 3
FORMAT ANALYSIS OK: {
  ...
}
```

Completion does not mean three correct answers. Review exact_deliveries,
precision/recall, wire_parsed, canonical_valid, unknown_accuracy, generated_tokens,
mean_case_seconds and deadline_exact. Raw request/response pairs are in native.jsonl;
outcomes.jsonl groups each original first pass with its normalized candidates,
evidence mappings and scores. There are no retries or partial-output repair.

Native format is absent for json/yaml/lines and is a JSON Schema object only for
json_schema. A null format or generic JSON mode is not an unconstrained control.
All HTTP transport envelopes remain JSON. Unsupported schemas stop the cell and
retain failure evidence; do not silently switch it into another arm.

Run the other candidate/format cells in the printed matrix order only after the
initial cell/cleanup review and within the authorized sweep. Use a fresh bundle
and log for every cell. This implementation does not launch an unattended sweep.
The complete screen has at most 60 measured requests plus 20 warmups. Each
prediction request has a 60-second safety limit; startup/metadata/cleanup overhead
is separate. A timeout/output limit stops that cell, preserving unknown accuracy
and unattempted remaining cases. Confirm owned cleanup before another cell.

## 5. Matched comparison and gated expansion

After complete matching cells exist:

```bash
python3 -m benchmarks.extraction.format_runner --compare \
  data/experiments/extraction-v2/formats-llama1b-json-001 \
  data/experiments/extraction-v2/formats-llama1b-yaml-001 \
  data/experiments/extraction-v2/formats-llama1b-lines-001
```

Expected prefix: `FORMAT COMPARISON OK:`. Compare paired cases as well as totals.
The command requires the same candidate, hardware, model/runtime lock, source code
and profile, with distinct complete format arms. It never pools coordinator
hardware into a worker model ranking. Retain failed cells alongside this report;
do not interpret a comparison of survivors as a complete sweep result.

A seven-case run additionally needs --profile seven, --allow-expanded and
--screen-bundle pointing to a complete three-exact-delivery screen of the same
candidate, format, source, model/runtime and hardware configuration. Use the
seven-profile design hash and a fresh output. Implementation approval alone does
not authorize this expansion. No held-out inference, request-format experiments,
new-model selection or production integration is included in this phase.

## Commit message

```text
feat: add compact JSON YAML and delimited response-format screening

Reassemble qualified claims from source-grounded linked records.
Separate unconstrained serialization from native JSON-schema constraints.
Add bounded first-pass screens for all current candidates with audited replay.
Preserve canonical scoring, historical protocols and runtime dependencies.
```
