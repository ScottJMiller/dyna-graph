# Extraction-focused development

The completed capstone is preserved by the annotated Git tag
`capstone-complete`, pointing to revision
`db7a208bb4ea1993eead3f50e387593ad130d79b`.
New work proceeds on `development/extraction-v2`. Stage 1 preserved the
research/development boundary. Stage 2 adds separate draft controlled and document-derived corpora and a
benchmark runner with offline verification. The current runner measures legacy
SPO output. A [qualified-claim contract](qualified-claims.md) and
[six worked examples](../../benchmarks/extraction/documents/qualified-claims-review.md)
are the next representation review. The six examples are accepted with the
condition-bound reference correction; the contract and acceptance scenarios
remain pending. Labels await human review;
no measured baseline has been run. Application behavior remains the completed
implementation; admission gating, recovery, model comparisons, llama.cpp support
and batching remain planned.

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

No application runtime files have been moved or changed in Stage 1 or the
Stage 2 implementation so far. The qualified-claim design is documentation only;
its candidate validator/runner would be a separately approved Stage 2 extension. This keeps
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
| 5 | Compare extraction models using native prompt formats and a shared output representation. Include the current Llama 3.2 3B control, Triplex, NuExtract and one small speed-focused candidate. | Select using held-out fact preservation, precision/recall, retries, latency and memory—not formatting success alone. |
| 6 | Add a small inference-backend interface and compare Ollama with llama.cpp using closely matched models, templates, quantization and resource settings. | Repeatable measured benefit without unacceptable quality loss; cold/warm and cache effects separated. |
| 7 | Evaluate server batching separately from application-level message batching. Preserve source identity, ordering and flush-before-dependent-read behavior. | Throughput improves within declared quality, fact-freshness and memory limits. |
| 8 | Run fresh integrated workloads and targeted ablations for the selected policies/model/runtime/batching configuration. | Trace required facts through the complete workflow; report failures and costs with outcomes, without pooling old and new studies. |

The Triplex/NuExtract labels here identify planned model families, not installed
or selected artifacts. Exact versions, quantizations, prompt templates and
compatibility must be pinned during model preflight. Older NuExtract variants
are not assumed to be current or automatically superior. Stage 1 installs or
benchmarks no models. Stage 2 implementation verification likewise uses only
synthetic HTTP; real baseline execution remains a separate approval.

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

See the [Stage 1 verification protocol](../testing/extraction_v2_stage1.md).
Stage 2 implementation verification is documented in the
[Stage 2 protocol](../testing/extraction_v2_stage2.md). Review the
[draft annotations](../../benchmarks/extraction/ANNOTATIONS.md) before authorizing
any measured execution. The
[worked qualified-claim examples](../../benchmarks/extraction/documents/qualified-claims-review.md)
are accepted. Continue with the [contract](qualified-claims.md) and
[review protocol](../testing/qualified_claims_review.md); both remain pending. Keep held-out
predictions unseen until the evaluation contract/configuration is frozen.
Stage 3 waits for acceptance of the reviewed representation and its Stage 2
implementation, not approval of these documents or old offline checks alone.
A legacy SPO diagnostic run can be authorized separately; it does not validate
the proposed claim format or authorize later-stage implementation.
