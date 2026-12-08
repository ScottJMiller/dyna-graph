# Extraction and Validation Capability Battery (Stage 5)

Status: **draft cases and proposed thresholds; awaiting semantic review**. This is
experimental extraction tooling, separate from the application runtime and the
original document benchmark. No inference is authorized by importing, planning,
validating or reviewing this battery.

A profile describes a model artifact, quantization, runtime, prompt/schema,
thread/context/output settings, hardware and observed workload together. It is
not a universal intelligence score or an intrinsic maximum of a model. Passing
the largest tested load establishes a lower bound; extend the grid in a new,
reviewed configuration if the boundary was not reached.

## Cases and controls

There are **72 development and 72 confirmation cases**, in separate phrasing
families. They are synthetic, not external legal/medical requirements. Modal sentences
are normative equipment instructions rather than predictions. Within a
family, increasing loads and repeated blocks are correlated. Different names
alone do not establish independence. Confirmation includes distinct phrasings,
but these small controlled samples do not establish production generalization.

| Level | Axis / cells | Purpose |
| --- | --- | --- |
| 0 | Fixed JSON; three technical repeats | Runtime control; no claim accuracy credited |
| 1–2 | 1, 2, 4, 8 independent facts | Increase fact count within each phrasing family |
| 3 | Required, permitted, prohibited, recommended, negative description | Distinguish modality from negative factual assertions |
| 4 | Literal quantity, upper bound, shared deadlines | Diagnose numeric representations; separate skill cells, not a single numeric maximum |
| 5 | One condition, ALL, ANY, disapplying exception | Preserve logical grouping; separate operator cells |
| 6 | Pronoun, section reference, shared timing | Bind actors, preserve reference ownership and common time origins |
| 7 | 0, 128, 512, 1024 background characters | Hold two target claims fixed while adding unrelated factual text |

Every extraction cell has three development phrasing variants and three different
confirmation variants. Only fact count and background length have ordered
frontiers. Increasing pedagogical levels combine different skills; a failure at
one does not establish failure at every subsequent level.

The mixed/background track explicitly asks for facts about one named unit.
Background-length values exclude the separating newline. Background statements
about other units are therefore outside the task, not
silently omitted gold facts. Other tracks require all source assertions.

To make representation agreement interpretable, the public policy specifies:
full source identifiers as subjects; `text` for nonnumeric values; typed numeric
values; trigger conditions in `scope`; disapplying `unless` exceptions;
negative descriptive polarity versus prohibited rule modality; literal pronoun
subjects linked to quoted antecedents. These are task conventions, not claims
that other representations are inherently incorrect. Accepted candidates,
grounding and the existing structural scorer are reused unchanged.

Review [development cases](development-review.md) and, before confirmation,
[confirmation cases](confirmation-review.md). Review sheets omit default/null
fields for readability; `corpus.jsonl` holds the complete labels. Correct facts,
missing qualifiers, unjustified inferences and ambiguous wording before approval.
Record decisions/notes in the sheets. Do not regenerate over human edits; the
generator requires fresh destinations. Reconcile revisions into the generator
and corpus together, then publish a new checksum for review.

## Measurements and usefulness

The proposed exploratory deadlines are **5, 15, 30, 60, 120 and 300 seconds**.
They are not approved service requirements. A separate **1200-second per-request
safety limit** allows slower answers to be assessed. An extraction may take two
requests; retry time counts toward case latency. Unknown outcomes at the safety
limit remain operational failures with unknown accuracy, not semantic zeroes.

Per cell, report attempted, unattempted, valid, invalid and unknown-accuracy
counts; complete-claim precision/recall; exact case agreement; mean/median/p95
latency; token counts; and matched validated claims per second including failed
attempt time. A completed invalid candidate is a failed extraction pipeline output. A transport
timeout, exhausted repetition abort or output-limit ending has no completed
extraction to judge; its accuracy remains unknown and its usefulness pass fails.

Deadline success requires **both exact case agreement and delivery by the
chosen deadline**, with attempted and planned denominators shown. Empty or
partial answers cannot earn a useful-speed pass. Accuracy among completed
outputs is reported separately from deadline success and unknown outcomes.

Proposed cell gates: precision/recall at least 0.95, exact case agreement at least
0.90, all cases attempted, no operational unknowns, and all delivered outputs
valid. With three variants and three repeated blocks, these are conservative
small-sample rules, not confidence bounds. Report the highest tested passing
value, the contiguous passing prefix, and a prefix for each usefulness deadline.
A higher passing cell never erases a lower failing or unmeasured cell.

Calibration is a runtime control with separate success/timing counts. Full-schema
warmup, native load/unload and recovery costs are archived separately from
warmed extraction latency. Prompt cache counters and reported model allocation
are retained in raw audit. No filesystem-cold or OS peak-RSS claim is made.
The collector's CPU affinity is its process affinity; verify service affinity
and resource contention operationally. Neither inventory nor `/api/ps` proves a
continuously dedicated CPU or unswapped worker.

This battery measures **extraction plus validation**, not admission/retrieval,
arrival-rate queues or complete agent memory utility. Those require subsequent
end-to-end measurements. No model is selected automatically.

## Execution scope

Default screening is **8 cases for one selected candidate**: one example at each
level, one seed, one calibration and seven extractions. It checks the measurement
path, not a capability frontier.

A full development profile is **216 cases per candidate**: 72 passages × three
seeded blocks, including nine calibration controls and 207 extractions. Family
positions rotate within cells; cell order increases in declared load. These
repetitions are technical measurements, not independent datasets. Up to one
correction per extraction is allowed, with source-only diagnostics and a bounded
previous response. Full profiles may take many hours; there is no automatic
promotion from screening and no automatic multi-model matrix.

The first adapter uses the existing reviewed local Ollama candidate pool,
CPU-only operation, four threads, 8192-token context, 2048-token extraction output
and the existing allocation ceiling. Other models require compatible metadata
and an explicitly revised/reviewed candidate pool. The verified byte-BPE budget
is not a claim of support for every tokenizer or backend.

Execution requires explicit candidate/output, reviewed hashes for corpus,
configuration, worker lock and hardware inventory. A VM also requires physical
host inventory and fixed memory/vCPU/CPU-type configuration. Fingerprints exclude
dynamic free-memory readings but include stable worker/host configuration.
Actual private inventories belong in ignored local artifacts.

Timeout/transport/server failures are recorded before unloading/reloading only
the battery-owned model. Cleanup must succeed before proceeding. Unsupported
schema/model errors stop the run; metadata or allocation drift stops it too.
No unrelated model is evicted and no backend/format fallback occurs.

Confirmation requires a separately approved **full** run, a completed full
development bundle, matching model/hardware/prompt/code/configuration/corpus,
and an explicit confirmation flag. Existing document held-out cases are not part
of this battery. Nothing starts either confirmation set automatically.

See the [review checklist](design-review.md) and
[verification/execution protocol](../../../docs/testing/capability_battery.md).
