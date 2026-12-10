# Extraction-focused development

The completed capstone is preserved by the annotated Git tag
`capstone-complete`, pointing to revision
`db7a208bb4ea1993eead3f50e387593ad130d79b`.
New work proceeds on `development/extraction-v2`. The legacy SPO benchmarks and
qualified-claim design are accepted. Stage 2 now adds the
[qualified extraction implementation](../../benchmarks/extraction/qualified/README.md):
candidate contracts, validation, model-independent provider injection and separate
baseline/replay tooling. All 30 document passages now have reconciled v2 annotations;
nine original Accept decisions are preserved. The user accepted Phase 2 and all
reconciled annotations on 2026-12-07; the [approval record](../../benchmarks/extraction/qualified/reviews/approval-2026-12-07.json)
pins the reviewed bytes. Stage 3 now adds opt-in source archives, admission,
qualified storage and atomic controller integration, accepted on 2026-12-07.
Stage 4 now adds complete qualified retrieval, explicit dependency bundles,
soft pruning and guarded recovery; use the
[Stage 4 protocol](../testing/qualified_claims_stage4.md). Stage 4 was accepted
on 2026-12-07. Stage 5 now adds a separate gated model-comparison implementation;
use its [protocol](../testing/qualified_claims_stage5.md). The first measured
development comparison was interrupted after three completed
cases failed candidate validation. Its bundle is preserved. The separate
[guided smoke follow-up](../testing/qualified_claims_stage5_smoke.md) tests schema
constraints, actionable feedback and unique-quote evidence without changing
accepted annotations or the historical extractor. Backend/batching comparisons
remain Stages 6–7.

## Governing priorities

Accuracy comes first, speed second, size third. Preserve meaning, evidence and
explicit uncertainty before optimizing throughput or compactness. Auditability
must explain source, extraction, validation/admission and subsequent changes.
The final system should support interchangeable models/backends and arbitrary
participating worker counts. Hardware discovery and recent, evidence-based model
recommendations remain future work; optional public metadata refresh must not
create mandatory cloud inference, paid services or online runtime dependencies.
The dual-node N100-or-better / 8–16 GB baseline remains an acceptance target.

Once behavior stabilizes, keep the runtime concise and isolate research machinery
and historical evidence from runtime imports. Keep focused regression tests.
Distinguish active-memory bounds from archive growth; preserve complete qualified
units, durability, conflict/unknown handling, trust boundaries and reproducible
measurement throughout development.

## Research boundary

The capstone snapshot is a maintenance baseline, not a replacement for the source
references recorded by the measured experiments:

| Record | Reference |
| --- | --- |
| Completed capstone snapshot | `capstone-complete` / `db7a208bb4ea1993eead3f50e387593ad130d79b` |
| [Original A/B study](../results/study-20261111-002/README.md) | Its manifest source hashes and source patch against `a416592604dc766d2dd7c8a17a6edc33650cc3c5`. |
| [Integrated study](../results/integrated-004/README.md) | Measured source revision `8753b25b36a3a41094c6642d4ffaf504387cc3e3` and its manifest hashes. |

Keep published bundles, SQLite evidence, reports, figures, manifests and the
[pre-refactor inventory](../testing/refactor_baseline.json) unchanged. Do not
migrate evidence databases with the application initializer. New measurements
need fresh directories and their own source/model/configuration identities.
The [existing evidence verifier](../testing/verify_refactor_baseline.py) reproduces
both complete historical summaries without inference or evidence writes.

## Active and legacy work

- `src/` remains the application implementation.
- `tests/` retains the nine capstone subsystem suites, adds the extraction
  benchmark suite and keeps shared setup. Existing
  failure checks remain useful for new development.
- [benchmarks/extraction/](../../benchmarks/extraction/README.md) is the new
  benchmark workspace. Stage 2 supplies 240 draft synthetic cases, family-separated
  splits, plus a separate 30-passage track from five public documents split by source. Exact-label scoring, raw-attempt replay and source
  checks run locally; model execution requires explicit approval.
- `experiments/` is the legacy capstone harness/analysis package. It remains
  available for regression and historical evidence analysis; it is not the
  default driver for new extraction iterations.
- `docs/results/` remains the published capstone record, at its original paths
  so checksum checks and published links remain valid.
- New local benchmark artifacts will go under the already ignored
  `data/experiments/extraction-v2/`. Each run must use a fresh child directory.
  Plan-only commands create no run directories or artifacts.
- New disposable checks use the already ignored `.verification/` directory.

Stage 2 adds separate qualified source modules and a new bounded JSON method
without changing the legacy SPO controller, schema or extraction behavior.
The candidate validator/runner does not write application memory. This keeps
legacy imports and verification commands working while separating the new
development entry point. The Stage 2 runner evaluates extraction only: it never
opens the application database or implements admission/recovery.

## Operating constraints

Retain local-only operation on two LAN nodes, with an Intel N100-or-better and
8–16 GB RAM baseline per node. Node 1 owns coordination and local SQLite; Node 2
serves worker inference. No paid services or external cloud APIs are introduced.
Dependency/model downloads may need Internet access; inference and evaluation
must run locally after installation. Keep actual endpoints in the private `.env`.
Preserve private settings and existing application data during development.

Continue with one implemented stage at a time. Each stage requires its own
verification protocol, expected outputs, commit message and approval before the
next stage starts. Model-driven evaluations require a separate execution decision
once their runner and protocol have passed offline verification. Imports and
ordinary tests must not launch inference or model downloads.

## Development sequence

| Stage | Scope | Acceptance before advancing |
| --- | --- | --- |
| 1 | Preserve the capstone, create the development branch and separate the new benchmark workspace. | Correct Git refs; runtime/configuration/tests unchanged; offline regression and evidence checks pass. |
| 2 | Preserve the existing SPO benchmark: 240 controlled cases and 30 document-derived passages, scored separately. Review the qualified-claim contract; then separately implement its validator, versioned full annotations and scoring before new-format measurements. | Reviewed representation and labels, reproducible splits and metrics; offline contract/runner checks before separately approved inference. Legacy SPO runs remain diagnostic and separate. |
| 3 | Add qualified-claim ingestion, evidence links, governed storage and admission. Apply contextual placeholder rejection and explicit source authority; preserve raw sources, extraction/admission events and distinct scopes. | Known contamination causes no destructive writes; multiple evidence supports and scoped claims survive retries/restarts; all decisions remain auditable. |
| 4 | Add provenance-aware historical recovery and complete-claim retrieval/pruning. Distinguish invalidation, scoped supersession and soft-pruning; preserve all indispensable qualifications and evidence under token budgets. | Retrieval never silently detaches required conditions; dependent bundles are complete or explicitly partial; recovery does not resurrect obsolete or unsupported claims. |
| 5 | Compare small instruction models using their pinned native Ollama templates and the same qualified contract. Current pool: Llama 3.2 3B/1B and Qwen 3.5 0.8B/2B. Triplex and legacy NuExtract were dropped from this round by the user's suitability instruction. | Frozen development before held-out evaluation; preservation/precision/recall before retries, latency and memory. Semantic and worker-memory review precede promotion. |
| 6 | Add a small inference-backend interface and compare Ollama with llama.cpp using closely matched models, templates, quantization and resource settings. | Repeatable measured benefit without unacceptable quality loss; cold/warm and cache effects separated. |
| 7 | Evaluate server batching separately from application-level message batching. Preserve source identity, ordering and flush-before-dependent-read behavior. | Throughput improves within declared quality, fact-freshness and memory limits. |
| 8 | Run fresh integrated workloads and targeted ablations for the selected policies/model/runtime/batching configuration. | Trace required facts through the complete workflow; report failures and costs with outcomes, without pooling old and new studies. |

The initial Triplex/NuExtract shortlist was revised on 2026-12-07 after the user
allowed unsuitable candidates to be dropped. Flat native triples and the legacy
extractive template are not silently promoted to qualified claims. Newer NuExtract
variants remain unassessed; no measured claim about their quality is made.
The current candidates, exact local tags/quantizations, gates and exclusions are
in the Stage 5 protocol. Preflight must pin actual installed digests, effective
native templates, byte-BPE metadata, worker endpoint and runtime. All verification
so far uses synthetic HTTP; downloads and real execution need separate approval.

## What “facts survive” will mean

Measure three distinct outcomes in subsequent stages:

1. **Extraction preservation:** the required supported assertion was recovered
   from its source, including correct relationship attribution.
2. **Memory preservation:** that assertion remains valid and available through
   admission, updates, pruning and any justified recovery.
3. **Answer correctness:** an agent correctly uses supplied evidence.

Retain raw sources so an extraction omission does not erase the opportunity for
later reprocessing. Do not equate valid JSON, verbatim entity names or an
extractor's self-reported confidence with semantic truth. Numerical quality and
speed gates must be declared before held-out evaluation. These are future
requirements, not claims that the current implementation already satisfies them.

## Current review gate

The six worked examples and design are accepted. Review the
[new full qualified annotation set](../../benchmarks/extraction/qualified/corpus-review.md)
and run the [qualified Stage 2 verification protocol](../testing/qualified_claims_stage2.md).
Keep held-out predictions unseen while revising labels or prompts. Model-driven
execution needs a separate decision and fresh output directory. Phase 2 was
accepted on 2026-12-07, authorizing Stage 3 implementation with offline fixtures.
This does not authorize a model run or validate measured extraction quality.
Stage 3 was accepted on 2026-12-07; its [approval record](qualified-stage3-approval.json)
pins the implementation reference. Stage 4 was subsequently accepted; its
[approval record](qualified-stage4-approval.json) authorizes Stage 5 implementation.
The Stage 5 comparison was approved and development execution authorized.
The interrupted run prompted a separately authorized guided smoke follow-up.
Implementation approval alone does not
authorize model downloads or execution and does not skip the comparison stage.
Separately approve preparation/development runs, then freeze and approve held-out
execution. Stage 6 waits for reviewed model-comparison results, including semantic
and worker-memory evidence. No complete qualified model comparison or model selection exists.

## Stage 5 extraction and validation capability profiling

The guided smoke showed that schema validity alone does not establish useful
extraction. The next Stage 5 step is the [Extraction and Validation Capability Battery](../../benchmarks/extraction/capability/README.md):
record model/runtime/hardware identity and measure skill-specific fidelity and
latency, preserving slow-but-correct and operationally unknown outcomes separately.
Its cases and thresholds are draft review material, with separate development
and confirmation families. Four dedicated eight-case development screens have
completed; they did not establish adequate qualified extraction or select a model.
No full or confirmation profiles have run. Review the
[design checklist](../../benchmarks/extraction/capability/design-review.md) and
[verification protocol](../testing/capability_battery.md). Application runtime,
existing corpora/results, backend migration and batching remain unchanged.

## Worker-utilization investigation

The next investigation broadens the question from full extraction on a worker to
which assignments improve the complete memory pipeline. Its six stages are:

1. Repair the measurement baseline: dependent generation fields, source-only
   prompting, explicit sampler controls and cache diagnostics.
2. Compare complete extraction, evidence selection, field extraction, candidate
   checking, specialized work and background work against Node 1 alone.
3. Optimize promising assignments through model/template/format/quantization
   comparisons while preserving the same fidelity requirements.
4. Compare execution backends, available accelerators, batching, concurrency and
   cache reuse with explicit configuration identities.
5. Verify ingestion-to-retrieval fidelity, updates, freshness and net coordinator
   cost, rather than inferring utility from isolated worker throughput.
6. Automate bounded calibration and task placement using portable capability
   records and platform/backend adapters.

These are investigation stages, separate from the earlier numbered development
sequence. Investigation Phase 1 was verified and accepted. Its
[baseline protocol](../testing/extraction_baseline_stage1.md) remains unchanged.
Phase 2 assignment tools were verified and accepted. The initial measured
coordinator/worker comparison exposed worker output burden and validation
failures; its private bundles remain unchanged. Phase 3's
[response-format screen](response_formats.md) was approved and executed across all
20 candidate/format cells. Of 60 planned passage opportunities, 41 were attempted:
24 wire failures, four canonical-contract failures and 13 timeouts, with no exact
delivery; 19 opportunities remained unattempted under its stop rule. Private
evidence remains unchanged. These are diagnostic counts across separate hardware
strata, not a pooled model accuracy estimate.

Investigation Phase 4's [literal-copy microtasks](microtasks.md) were approved
and executed across all 20 cells and 60 passage opportunities, without timeout.
Llama 1B with bundled requests and examples delivered all three passages exactly
at about 7.9 seconds per passage. The deterministic template control also solves
these forms, so model parity alone does not justify delegation or establish
general extraction capability.

The user accepted a [revised order](extraction-next.md): broaden the development
corpus, screen one encoder, compare backends using the same Llama 1B artifact,
then assess one specialized extractor. The revised Phase 1 now adds a separate
[accepted revision-2 corpus and routing review](../../benchmarks/extraction/generalization/README.md)
with [offline verification](../testing/generalization_stage1.md). It does not
change the frozen controls or run inference. Annotation review, new experiment
implementation and measured execution remain separate gates. Historical protocols,
source snapshots, labels and result bundles remain unchanged.

Platform independence is an explicit final-system requirement for DynaGraph and
the profiler: equivalent supported operation across operating systems, model
backends and node counts. Discovery adapters may be platform-specific, but
scheduling and capability records must not assume Linux, Proxmox, one GPU API,
or fixed node identities. Unknown/unavailable measurements remain explicit.
Recommendations distinguish locally measured evidence from compatibility-based
candidates, with no mandatory online metadata or cloud inference dependency.
