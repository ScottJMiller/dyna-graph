# Stage 5: Extraction and Validation Capability Battery verification

The [battery design](../../benchmarks/extraction/capability/README.md),
[decision checklist](../../benchmarks/extraction/capability/design-review.md),
[development labels](../../benchmarks/extraction/capability/development-review.md)
and [confirmation labels](../../benchmarks/extraction/capability/confirmation-review.md)
are draft review materials. This implementation has not run real inference.
Implementation approval does not authorize the full development or confirmation
profiles. Preserve all existing source corpora, interrupted runs and published
results. No application databases or private `.env` files are changed.

## 1. Offline verification

From the repository root, activate the existing environment and run:

```bash
source .venv/bin/activate
python3 -m pytest -q tests/test_capability_corpus.py tests/test_capability_battery.py
python3 -m benchmarks.extraction.capability_corpus
python3 -m benchmarks.extraction.capability_battery
python3 -m benchmarks.extraction.capability_battery --profile full
python3 -m pytest -q
python3 docs/testing/verify_refactor_baseline.py
python3 -m pip check
git diff --check
```

Expected dedicated result: **35 passed**. The verified full suite reports
**1278 passed, 18 skipped** without opt-in LAN/performance flags.

The dedicated tests cover schema/grounding of all labels, source-family separation,
review preservation, calibrated controls, latency/fidelity tradeoffs, nonmonotonic
frontiers, hardware fingerprints, simulated model execution, confirmation freezes,
source/raw-audit replay, unsupported schemas, cancellation and timeout recovery.
They use synthetic hardware and mocked HTTP, never real inference.

Expected corpus and plan outputs:

```text
CAPABILITY CORPUS OK: 144 {'development': 72, 'confirmation': 72}
PLAN ONLY: screen development; 8 cases per candidate; 1 calibration, 7 extraction; no requests or files
PLAN ONLY: full development; 216 cases per candidate; 9 calibration, 207 extraction; no requests or files
```

Plans also print the actual corpus/configuration SHA-256 values and proposed
1200-second request safety limit. Record the reviewed values; do not copy hashes
from an older revision. The historical verifier must report 115 unchanged files,
six publication manifests, and unchanged 80-turn/960-turn summaries. Ordinary
regression tests skip explicitly opted-in LAN/performance checks. `pip check`
prints `No broken requirements found.`; `git diff --check` is silent.

Review the cases semantically even if tests pass. Review sheets omit optional
fields at defaults for readability. Do not use `--write` on an existing reviewed
corpus. To examine a regenerated draft without overwriting review decisions:

```bash
python3 -m benchmarks.extraction.capability_corpus --write /tmp/capability-draft-NEW
```

Choose a fresh destination. Incorporating human revisions requires reconciling
the generator, labels and checksums together; old measured bundles remain frozen.

## 2. Hardware preparation (before any approved inference)

Use the [existing model preflight](qualified_claims_stage5.md) for installed
artifacts, runtime/template review and a dedicated idle worker. The new battery
uses that reviewed lock; imports and plans never collect hardware automatically.

The hardware collector is standard-library-only. Copy
`benchmarks/extraction/capability_hardware.py` to the worker, then run **on that
worker**, using `vm` or `physical` as appropriate:

```bash
python3 capability_hardware.py --kind vm --output worker-hardware.json
```

For a VM, run it on the physical hypervisor too:

```bash
python3 capability_hardware.py --kind physical --output host-hardware.json
```

Copy the outputs back to the coordinator under ignored `.verification/`. Do not
collect the coordinator's inventory and label it as the worker. The script records
hostname, CPU model/features, logical CPUs, collector affinity, RAM, kernel/OS,
available governors and a memory/swap snapshot. It does not collect serials,
MACs, credentials or endpoints; actual inventories still belong outside Git.

Combine the records in `.verification/capability-hardware.json`:

```json
{
  "worker": {"protocol": "capability-hardware-v1", "identity": "replace with COMPLETE worker record"},
  "host": {"protocol": "capability-hardware-v1", "identity": "replace with COMPLETE host record"},
  "vm_configuration": {
    "memory_bytes": 8589934592,
    "minimum_memory_bytes": 8589934592,
    "vcpus": 4,
    "cpu_type": "host"
  }
}
```

The abbreviated records above are placeholders and deliberately fail validation.
Use the full JSON records, and actual hypervisor configuration values; 8 GiB/four
vCPUs are an illustration. A physical worker needs only `worker`. VM minimum and
maximum memory must match for controlled measurements. Record the actual worker
hostname and usable RAM in the reviewed lock, with configured RAM evidence where
required by the existing baseline gate. The runner compares identity/RAM/affinity
and requires the physical-host inventory for a VM.

Inventory records are not continuous monitoring. Check free memory, swap activity,
service CPU affinity and competing guest/host workloads separately. Fixed identity
fingerprints exclude timestamps/free-memory snapshots so fresh captures can still
identify the same stable configuration at confirmation time.

After manual review, compute acknowledgments without contacting a model:

```bash
python3 - <<'PY'
from pathlib import Path
from benchmarks.extraction.corpus import digest, read_json
from benchmarks.extraction import capability_hardware as h
from benchmarks.extraction import capability_battery as b
p = Path('.verification/capability-hardware.json')
x = read_json(p)
print('HARDWARE IDENTITY:', h.fingerprint(x['worker'], x.get('host'), x.get('vm_configuration')))
print('HARDWARE FILE SHA256:', digest(p))
print('LOCK SHA256:', digest(Path('.verification/model-preflight.json')))
print('CORPUS SHA256:', b.plan()['corpus_sha256'])
print('CONFIG SHA256:', digest(b.CONFIG))
PY
```

Copy reviewed hashes into `DYNA_CAP_LOCK_SHA`, `DYNA_CAP_HARDWARE_SHA`,
`DYNA_CAP_CORPUS_SHA` and `DYNA_CAP_CONFIG_SHA`. Computing hashes is not semantic
approval. Finish case/threshold review and separately authorize inference first.

## 3. Approved single-model screening

Once specifically authorized, run one eight-case screen, with fresh output/log
names and a candidate ID from the reviewed pool:

```bash
python3 -u -m benchmarks.extraction.capability_battery \
  --execute --candidate llama32-3b-control --profile screen \
  --lock .verification/model-preflight.json \
  --hardware .verification/capability-hardware.json \
  --reviewed-lock-sha256 "$DYNA_CAP_LOCK_SHA" \
  --reviewed-hardware-sha256 "$DYNA_CAP_HARDWARE_SHA" \
  --reviewed-corpus-sha256 "$DYNA_CAP_CORPUS_SHA" \
  --reviewed-config-sha256 "$DYNA_CAP_CONFIG_SHA" \
  --output data/experiments/extraction-v2/capability-screen-001 \
  > .verification/capability-screen-001.log 2>&1
```

Expected procedural completion is `CAPABILITY FINISHED: COMPLETED 8`. Accuracy can
still fail. Timeouts, exhausted repetition aborts and output-limit endings retain unknown accuracy.
Recoverable operational failures produce `COMPLETED_WITH_ERRORS` and
unknown-accuracy rows. Unsupported schema/model, metadata/allocation drift, failed
cleanup or warmup failure stops the run and preserves a `FAILED` bundle. No other
model is stopped, no model is downloaded, and no format/backend fallback occurs.

Each case has at most two extraction requests, with at most 1200 seconds per
request. This is a safety limit, not an acceptable interactive delay. Scored
latency includes retries and first validation; cold load, warmup and recovery are
recorded separately in audit. Full profiles can take many hours. Start with a
screen; nothing automatically escalates to a full or multi-model experiment.

## 4. Full development and separate confirmation

After reviewing the screen, a separately authorized full run uses the same command
with `--profile full` and a fresh output directory. It plans 216 cases for that
single candidate. Repeated blocks rotate family positions within cells; seeds
and case order are archived. Do not edit code, prompts, annotations, configuration,
model/runtime or hardware allocation during a run.

Confirmation requires another explicit authorization, plus:

```text
--profile full --split confirmation --allow-confirmation
--development-bundle data/experiments/extraction-v2/capability-full-001
```

Use a fresh output/log and the same reviewed arguments. The development bundle
must be completed without operational unknowns and match candidate, model pin,
stable hardware identity, corpus, configuration and implementation. Timing-related
snapshot values may differ in a fresh inventory; stable hardware may not.
A failed, partial or screening bundle cannot authorize confirmation.

## 5. Offline replay and interpretation

```bash
python3 -m benchmarks.extraction.capability_battery \
  --analyze data/experiments/extraction-v2/capability-screen-001
```

Expected prefix: `CAPABILITY ANALYSIS OK:`. Replay recomputes source-only guided
requests, quote normalization, validation, quality, latency/deadline summaries and
frontiers, then cross-checks native replies, schema/budgets/seed/CPU controls,
metadata and sampled allocation. Checksums cover frozen source, corpus, profile,
private lock/hardware and raw audit. Frozen code is not executed automatically;
replay requires its matching implementation.

A screen always has an empty frontier map. A full profile reports contiguous
observed passing prefixes only on ordered axes, plus deadline-qualified prefixes.
Categorical cells remain separate. Unknown/unattempted cells do not establish
capability; a highest passing sample does not erase lower failures or prove
support above the tested grid. Calibration never receives claim accuracy credit.

Both completed and finalized failed/cancelled bundles can replay closed case
rows. Unfinished native attempts remain explicitly unscored. A live or abruptly
killed process with a `RUNNING` manifest is not a finalized measurement.

Use `tail -f` to watch logs; Ctrl+C stops that viewer only. To stop a background
runner, send SIGINT to its verified PID and wait for cancellation and empty-model
cleanup evidence. Keep partial bundles; do not overwrite or silently resume them.

Suggested commit message:

```text
feat: add extraction and validation capability battery

Add reviewed difficulty axes, synthetic development/confirmation cases,
private hardware fingerprints and a gated single-model measurement runner.
Separate fidelity, deadlines and operational unknowns; retain raw replay evidence.
Preserve previous experiments and require approval before real inference.
```
