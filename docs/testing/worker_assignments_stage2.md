# Worker utilization — Phase 2 verification

This phase adds diagnostic assignment composition and a two-role local Ollama
adapter. It does not alter application runtime, existing corpora, measured
protocols, private settings or published results. Read the
[assignment design](../development/worker_assignments.md) before approving a
measured run. No new model inference is part of ordinary verification.

## 1. Offline verification

From the repository root:

```bash
source .venv/bin/activate
python3 -m pytest -q tests/test_worker_assignments.py
python3 -m benchmarks.extraction.assignment_runner
python3 -m benchmarks.extraction.assignment_runner --arm fields
python3 -m benchmarks.extraction.assignment_runner --arm deterministic
python3 -m pytest -q
python3 docs/testing/verify_refactor_baseline.py
python3 -m pip check
git diff --check
```

Expected dedicated result: **63 passed**. Expected full result: **1393 passed,
18 skipped** without LAN/performance opt-ins.
The dedicated suite uses injected generators and mocked two-role HTTP; it checks
same-source fidelity, conservative routing/abstention, Unicode offsets, field
ownership, candidate coverage, false support/rejection, intact source handoff,
bounded corrections, actual role identities, queue waiting, native replay,
execution gates, cancellation, operational failures, cleanup and rehashed damage.
Successful synthetic answers do not establish real-model extraction quality.

Expected plan lines, each followed by its current design SHA-256:

```text
PLAN ONLY: coordinator; 7 development passages; at most 15 predictions; no requests or files
PLAN ONLY: fields; 7 development passages; at most 30 predictions; no requests or files
PLAN ONLY: deterministic; 7 development passages; at most 0 predictions; no requests or files
```

The historical verifier must report 115 unchanged evidence files, six publication
manifests and unchanged 80-turn/960-turn summaries. Dependency check prints
`No broken requirements found.`; the diff check is silent. No dependency install,
LAN request, model download or application database write is required.

## 2. Separately approved metadata preparation

Implementation approval does not imply measured execution. Once metadata
preparation is authorized, choose installed local models and ensure both inference
machines are dedicated for the eventual run. No other resident workload is evicted
automatically. Preserve the existing `.env`; process overrides may identify a
reviewed installed worker artifact, for example:

```bash
export NODE2_MODEL=llama3.2:1b-instruct-q4_K_M
python3 -m benchmarks.extraction.assignment_runner --inspect \
  --output .verification/assignments-preflight-001.json
```

This example does not pull the model. Retain the same process override for later
execution; otherwise configured model identity will differ. Use a fresh private
file. Inspection reads version/tags/show metadata on both configured endpoints,
loads no model, and prints:

```text
ASSIGNMENT PREFLIGHT: draft, not approved; no models loaded
```

Review each role's actual endpoint, model digest, quantization, template/defaults,
thinking capability, tokenizer, threads and resource budget. Both roles initially
use CPU-only inference, 8192-token context and a 6 GiB reported allocation ceiling.
Models must support the existing conservative byte-level BPE budgeting adapter.
Unsupported metadata/model/grammar fails explicitly; there is no fallback backend.
After actual review, mark `reviewed`, `exclusive_roles` and
`tokenizer_and_framing_reviewed` true in the new private preflight record. Do not
mark these automatically or edit old preflight/results to make a run pass.

## 3. Role hardware evidence

Use the existing [hardware protocol](capability_battery.md) on each actual
inference machine. The collector currently supports Linux; this phase adds no new
discovery implementation and does not claim Windows/macOS inventory support.
For a physical coordinator, collect **on that coordinator**:

```bash
python3 benchmarks/extraction/capability_hardware.py --kind physical \
  --output .verification/coordinator-hardware-001.json
```

For a worker VM, retain fresh guest and physical-host inventories plus fixed RAM,
vCPU and CPU-type evidence in the existing combined hardware format. Stop balloon
changes and competing workloads before controlled measurement. Validate service
CPU affinity separately; collector affinity is not automatically service affinity.
Save private inventories and assemble roles without collecting the coordinator
twice and mislabelling one as the worker:

```bash
python3 - <<'PY'
import json
from pathlib import Path
coordinator = json.loads(Path('.verification/coordinator-hardware-001.json').read_text())
worker = json.loads(Path('.verification/capability-hardware.json').read_text())
record = {'roles': {'coordinator': {'worker': coordinator}, 'worker': worker}}
with Path('.verification/assignments-hardware-001.json').open('x') as stream:
    json.dump(record, stream, indent=2)
PY
```

The coordinator example assumes a physical machine; a coordinator VM needs its
own guest/host/fixed-VM records too. Review guest usable RAM separately from host
RAM. The parser requires at least 1 GiB above each model allocation ceiling;
this is not a live free-memory or OS peak-RSS measurement. Role hardware records
must identify distinct inference machines.

After review, compute hashes offline:

```bash
python3 - <<'PY'
from pathlib import Path
from benchmarks.extraction.corpus import digest
from benchmarks.extraction.assignment_runner import plan
from src.storage.claim_store import digest as record_digest
print('LOCK SHA256:', digest(Path('.verification/assignments-preflight-001.json')))
print('HARDWARE SHA256:', digest(Path('.verification/assignments-hardware-001.json')))
for arm in ('coordinator', 'worker', 'evidence', 'fields', 'check', 'specialist',
            'background', 'deterministic', 'deterministic_first'):
    print(arm, 'DESIGN SHA256:', record_digest(plan(arm)))
PY
```

Set `DYNA_ASSIGN_LOCK_SHA`, `DYNA_ASSIGN_HARDWARE_SHA` and `DYNA_ASSIGN_DESIGN_SHA`
to the reviewed hashes. Each arm has its own design hash. Hash computation is not
semantic approval. The corpus retains its existing draft capability-review status;
no annotation acceptance is manufactured by these commands.

## 4. Separately approved single-arm execution

Begin with the coordinator-only baseline. Pick fresh output and log names:

```bash
python3 -u -m benchmarks.extraction.assignment_runner \
  --execute --arm coordinator \
  --lock .verification/assignments-preflight-001.json \
  --hardware .verification/assignments-hardware-001.json \
  --reviewed-lock-sha256 "$DYNA_ASSIGN_LOCK_SHA" \
  --reviewed-hardware-sha256 "$DYNA_ASSIGN_HARDWARE_SHA" \
  --reviewed-design-sha256 "$DYNA_ASSIGN_DESIGN_SHA" \
  --output data/experiments/extraction-v2/assignments-coordinator-001 \
  > .verification/assignments-coordinator-001.log 2>&1

python3 -m benchmarks.extraction.assignment_runner \
  --analyze data/experiments/extraction-v2/assignments-coordinator-001
```

Expected procedural completion:

```text
ASSIGNMENT FINISHED: COMPLETED 7
ASSIGNMENT ANALYSIS OK: {
  ...
}
```

Completion does not require accurate answers. Inspect precision, recall, exact
cases, unknown accuracy, per-role requests/tokens/time, corrections, controller
CPU, context bytes and deadline success. For `background`, compare readiness with
service latency; enqueue is not delivery. Native allocation is sampled model
allocation, not continuously measured OS peak RAM or CPU utilization. Pending or
rejected facts are not written to graph memory. Candidate checking may accept
wrong claims or reject correct ones; unchanged scoring makes both visible.

Run other arms only after reviewing the baseline, choosing the corresponding
design hash and fresh bundle/log names. Hold models, backend, thread counts,
hardware allocation, sampler settings and source hashes constant across arms.
There is no automatic sweep, full profile or held-out execution. The 1200-second
request timeout is a safety limit, not an application requirement. Up to 30
predictions per two-step arm can take hours on slow hardware. Warmup/load cost is
audited separately. Operational failure stops the arm rather than overlapping
an uncertain request with new work; cancellation preserves an auditable prefix.

The deterministic arm makes zero model requests during execution but retains the
same provenance/review inputs. Its abstentions count as failed deliveries. The
specialist route is a frozen source-only rule, not a model-capability oracle.
No assignment ranking is justified by seven correlated examples. End-to-end graph
admission, retrieval, foreground contention and durable background-job recovery
remain outside this phase.

After two complete, matched bundles exist, compare offline:

```bash
python3 -m benchmarks.extraction.assignment_runner --compare \
  data/experiments/extraction-v2/assignments-coordinator-001 \
  data/experiments/extraction-v2/assignments-worker-001
```

Expected prefix: `ASSIGNMENT COMPARISON OK:`. The comparison requires matching
source code, model/runtime lock and hardware identities. It reports paired scores,
readiness changes and coordinator token/request-time changes, defined as assignment
minus baseline. It never chooses an assignment automatically. Missing token
counters remain unknown. Earlier/reconfigured/partial bundles cannot be combined
to manufacture a matched comparison. `model_response_validation_seconds` covers
model-response parsing/validation, not every deterministic routing or checking
operation; complete controller CPU and service latency retain those other costs.

## Commit message

```text
feat: compare worker task assignments with coordinator-only controls

Add source-grounded evidence and field handoffs, candidate checking,
specialist routing, deterministic controls and FIFO readiness measurement.
Audit real role identities and replay composed deliveries without inference.
Preserve historical evidence and keep experiment code outside the runtime.
```
