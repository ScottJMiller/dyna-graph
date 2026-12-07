# Qualified-claim Stage 2 implementation verification

**Historical Stage 2 protocol.** Phase 2 and the reconciled labels were approved
on 2026-12-07; see the [approval record](../../benchmarks/extraction/qualified/reviews/approval-2026-12-07.json).
The pending-review language and suite counts below describe that implementation
at reconciliation time. Current ingestion/storage verification and suite counts
are in the [Stage 3 protocol](qualified_claims_stage3.md). No real model execution
is authorized by this review approval.

This step implements qualified candidates, validation, draft annotations, an
injected-generator extractor and a separate gated benchmark/replay runner.
It does not implement application ingestion, admission, governed claim storage,
reference-passage resolution, a general applicability evaluator, graph retrieval
or pruning. No measured run has been executed. Existing evidence is preserved.

## Reconciliation status

This protocol now covers qualified-claims-v2. Read the
[reconciliation decisions](../../benchmarks/extraction/qualified/reconciliation.md)
and [current review sheet](../../benchmarks/extraction/qualified/corpus-review.md).
The human submission is preserved verbatim, v1 inputs are archived, nine original
Accept decisions are carried forward and 21 reconciled cases await confirmation.
There is no silent conversion of Revise to Accept. No real inference or commit
has occurred. The original SPO corpora/source snapshots are unchanged.

## 1. Inspect scope and environment

From the repository root:

```bash
source .venv/bin/activate
python3 -m pip check
git branch --show-current
git status --short
git diff --stat
git diff --check
```

Expected: `No broken requirements found.`, branch `development/extraction-v2`,
no whitespace errors. No new dependencies are needed. Review the three new
qualified source modules, separate benchmark/annotations, dedicated tests,
current documentation/atlas, and the small new Ollama JSON-budget method.
Existing `generate_json` behavior, ordinary SPO extractor/controller, database
schema, both SPO datasets, source snapshots and publication evidence are unchanged.
Do not initialize or migrate an evidence database. Keep `.env` and new run outputs ignored.

## 2. Validate both qualified plans offline

```bash
python3 -m benchmarks.extraction.qualified_runner
python3 -m benchmarks.extraction.qualified_runner --split heldout
```

Expected first lines:

```text
PLAN ONLY: qualified-claims-v2 split=development cases=18; no model requests or output files
PLAN ONLY: qualified-claims-v2 split=heldout cases=12; no model requests or output files
```

Both commands print the annotation SHA shown in the
[qualified manifest](../../benchmarks/extraction/qualified/manifest.json), followed
by `LABEL STATUS: reconciled-awaiting-confirmation`. All 30 cases, 99 claims and three
unresolved fragments, the original nine Accept decisions, submitted review and
v1 input hashes are checked against their frozen source corpus, source
registry, spans, quantity pairs, vocabulary, roles and annotation hashes.
No private configuration, HTTP, model downloads or output directories are needed.

The old plans remain separate:

```bash
python3 -m benchmarks.extraction.runner
python3 -m benchmarks.extraction.runner --track documents
```

Expected: legacy controlled **160 cases / 20 families** and document **18 cases /
3 families**. Their dataset bytes and SHA values remain unchanged.

## 3. Run dedicated automated checks

```bash
python3 -m pytest tests/test_qualified_claims.py -q
```

Expected: **86 passed** (the previous 64 plus 22 reconciliation regressions).
Real HTTP transports are forbidden in this suite. It covers:

- All reconciled labels and full development/held-out synthetic runs.
- Independent receipt/refrigeration obligations, scoped roast alternative,
  advisory NOT, exact coreference antecedents and subject properties.
- Local-role key alpha-renaming and preserved nine Accept decisions.
- Audit receipt, original submission and v1 archive integrity, including rehashed
  output tampering; current runner rejects incompatible v1 protocol inputs.
- Strict candidate shape, modality, polarity, resource/depth limits and finite JSON.
- Source evidence, quantity number/unit pairs, literal time origins and role binding.
- Reference-to-condition attachment and trusted namespace-based target identity;
  no model-supplied source metadata or target-resolution claims.
- Canonical ALL/ANY ordering, complete qualification identity and wrong-owner failure.
- Failed/truncated/aborted responses, bounded corrections and interruption evidence.
- Explicit gates before settings/files/HTTP, fresh outputs and model-digest changes.
- Unknown token accounting and raw replay of scores/enriched references/sources.
- Rehashed tampering with labels, source files, responses, costs, order and summaries.
- Current optional Ollama adapter's distinct 8,192/2,048 budget and preflight byte
  ceiling; all current messages including correction text fit that bound.

Synthetic perfect results prove that a fixture can reproduce its annotated
structure. They are not measured extraction performance or a semantic truth test.
The generic extractor receives an async provider callback; tests also exercise
the Ollama path with HTTP MockTransport. No working nodes are required.

## 4. Run full regression and evidence verification

```bash
python3 -m pytest --collect-only -q
python3 -m pytest -q
python3 docs/testing/verify_refactor_baseline.py
```

Expected: **1008 tests collected**; **990 passed, 18 skipped**. Hardware opt-ins
remain off; do not add `--run-lan` or timing-benchmark flags for this verification.
The dedicated evidence verifier prints:

```text
PUBLISHED EVIDENCE OK: 115 unchanged files; 6 publication manifests
ORIGINAL ANALYSIS OK: 80 turns; full summary unchanged
INTEGRATED ANALYSIS OK: 960 turns; full summary unchanged
REFACTOR BASELINE OK: no inference requests or evidence writes
```

Source changes can accompany a new-format benchmark without rewriting historical
measured source identities. These checks reproduce the preserved old analyses.

## 5. Verify documentation and atlas

```bash
node docs/testing/architecture-routing.mjs
git diff --check
```

Expected: **8 checks passed**, **97 components / 180 connections**, no whitespace
errors. Node.js is optional for geometry verification; no npm install is needed.
Open `docs/architecture.html`, enable Supporting files and search
`benchmarks/extraction/qualified_runner.py`. Confirm the new qualified extraction
modules appear and are described as separate from the ordinary application
controller. Search, theme, zoom, details and eight phase buttons should work.
No implementation-status selector is introduced.

## 6. Review annotations; stop before model execution

Read the [new full annotation review](../../benchmarks/extraction/qualified/corpus-review.md)
and [implementation notes](../../benchmarks/extraction/qualified/README.md).
The nine Accept decisions in the submitted full review remain accepted without
semantic changes. The 21 revised cases need confirmation of their reconciled
forms. Review all current claims for completeness, alternatives,
modality, numeric comparisons, time references, scope and correct reference owners.
Three explicit unresolved fragments remain. The holding passage records unseen
referenced provisions rather than asserting that their detailed requirements
or real-world satisfaction are known. Its local exception attachment is reconciled.

Metrics are strict structural agreement. Qualifier/reference movement fails
whole-claim identity even when SPO agrees. Component counts are diagnostic and
can agree across wrongly linked claims; never present them as proof of semantic
correctness. Evidence grounding does not establish source truth, source authority
or real-world applicability. General conflict/unknown-condition evaluation and
admission/storage decisions remain later implementation work.

Keep the 18 development and 12 held-out cases grouped by whole document. Do not
look at held-out model outputs while revising annotations or prompts. Correct
disputed labels before measurement, version and rehash them consistently, and
rerun offline validation. Never overwrite labels associated with a completed run.

Real execution requires a separate approval and the **new annotation SHA**, using
commands in the [qualified README](../../benchmarks/extraction/qualified/README.md).
Legacy SPO acknowledgments do not authorize this new format. Every run needs a
fresh ignored output folder. Held-out execution needs another decision and
`--allow-heldout`. The larger prompt/context budget differs from the old baseline;
its quality, worker RAM and speed have not been measured. Do not claim a controlled
format-only comparison from runs with different budgets.

After a separately approved real development run, offline replay is:

```bash
python3 -m benchmarks.extraction.qualified_runner \
  --analyze data/experiments/extraction-v2/qualified-dev-001
```

Expected first line only for a completed real run:

```text
QUALIFIED ANALYSIS OK: source=measured cases=18
```

The remaining summary is recomputed from saved attempts. Failed/cancelled bundles
are refused. Missing token counters remain null. RSS is coordinator Python only,
not peak or worker/model memory. Source targets stay unresolved; no ingestion into
the application's active graph occurs in this step. Proceed to Stage 3 only after
this implementation, new labels and any required baseline are accepted.

## 7. Commit message

For the complete qualified Stage 2 implementation and reconciliation:

```text
feat: add qualified extraction with reconciled annotation benchmarks

Implement bounded claims, source grounding, coreference and structural scoring.
Add gated baseline/replay tooling and 99 reconciled v2 claims across 30 passages.
Preserve the submitted review and v1 inputs; retain nine original Accept decisions.
Scope receipt/placement, roast alternatives and advisory negation explicitly.
Add 86 offline checks while preserving SPO behavior and published evidence.
```

For a reconciliation-only commit after separately committing the initial
implementation, use `fix: reconcile qualified annotations with the human review`.

Commit and push after verification. No commit, push, installation or measured
model run is performed as part of this implementation.
