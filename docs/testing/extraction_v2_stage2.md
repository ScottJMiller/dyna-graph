# Extraction v2 — Stage 2 verification

Stage 2 implements separate controlled and document-derived draft corpora and
a runner for the existing extractor. This protocol verifies software without model inference, downloads,
application database changes or published-evidence writes. Admission, recovery,
model comparisons, llama.cpp and batching remain later stages.

## Qualified-claim design review extension

The existing commands below verify the legacy SPO runner. Start the next review
with the [six qualified-claim examples](../../benchmarks/extraction/documents/qualified-claims-review.md),
[proposed contract](../development/qualified-claims.md) and
[documentation review protocol](qualified_claims_review.md). The design is accepted. The
[qualified implementation protocol](qualified_claims_stage2.md) now covers its
separate candidate validator/runner and structural metrics. Original SPO labels
and scoring remain unchanged. The new 30-case qualified annotations await review;
model execution still needs a separate approval.

## 1. Activate the existing environment and inspect the scope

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
and no whitespace errors. Changes are limited to the new benchmark package,
its corpus/review documentation, one new test suite and current navigation /
architecture documentation. The original SPO step preserved application source,
configuration, dependencies, existing tests and publication evidence. The later
qualified extension adds separate source modules and a bounded Ollama method;
see its protocol for that expanded current scope. Legacy behavior and datasets
remain unchanged, and no packages need to be installed for Stage 2. Do not commit private `.env` or benchmark outputs.

## 2. Validate both tracks without executing models

```bash
python3 -m benchmarks.extraction.runner
python3 -m benchmarks.extraction.runner --split heldout
python3 -m benchmarks.extraction.runner --track documents
python3 -m benchmarks.extraction.runner --track documents --split heldout
```

Expected first lines, respectively:

```text
PLAN ONLY: split=development cases=160 families=20; no model requests or output files
PLAN ONLY: split=heldout cases=80 families=10; no model requests or output files
PLAN ONLY: split=development cases=18 families=3; no model requests or output files
PLAN ONLY: split=heldout cases=12 families=2; no model requests or output files
```

The controlled commands also print:

```text
CORPUS SHA256: 5ba934045730822eb94ea988265e5cfa2d01cd35457d03e4246291918a2d50da
LABEL STATUS: draft-awaiting-label-review
```

Document plans show **18 cases / 3 families** and **12 cases / 2 families**;
each family is a whole document. They print document SHA-256
`469dab1d673681e3b617096325d4e4698bed83cf0b56753c606c216bf98f7ef2` and the same draft review status. The 30
passages are sourced from OSHA, FDA, NIOSH, NASA and FAA.

The controlled loader validates all 240 cases, exact source spans, input/output limits,
unique identities/texts, explicit alternatives, family-separated splits and the
companion manifest. The document loader additionally checks the source catalogue
hash, five local snapshot hashes, exact source offsets/wording, section coverage and whole-document
split isolation. No source downloads, settings, HTTP or output directory are
needed for either plan.

## 3. Run the dedicated offline suite

```bash
python3 -m pytest tests/test_extraction_benchmark.py -q
```

Expected: **53 passed**. The suite refuses real HTTP transports and tests:

- Corpus validation, duplicate/overlap/span attacks and split leakage.
- Default plan-only behavior and execution/label-review/held-out gates before
  settings loading, output creation or requests.
- Complete development and held-out runs using explicitly synthetic responses.
  Fixture-perfect scores are not experimental results.
- Supported-fact omission, negative cases and grounded placeholder contamination
  through the unchanged extractor; extra `Unknown` candidates are counted, not
  filtered by a new policy.
- Bounded corrections, failed outputs, missing counters and the known repetition
  abort. Unknown costs stay null instead of becoming zero.
- Fatal HTTP failures, cancellation, model changes and fresh-directory refusal.
- Replay of raw attempts and rejection of edited labels, responses, scores,
  costs, ordering and summary data, including rehashed inconsistent artifacts.

The additional 21 document-track checks cover provenance corruption, unsafe
paths, changed sources, missing/duplicate sections, cross-track review
acknowledgments, document split leakage, raw replay and source tampering even
after rehashing. Both document splits run only against synthetic HTTP. A fixture
with grounded endpoints but a lost altitude exception counts as a failed exact
case; manual meaning review remains explicitly NOT SCORED.

Test outputs use temporary directories. The runner never initializes the
configured database. Real-node options are not required.

## 4. Run the full offline regression suite and evidence verifier

```bash
python3 -m pytest --collect-only -q
python3 -m pytest -q
python3 docs/testing/verify_refactor_baseline.py
```

Expected: **1008 tests collected**; **990 passed, 18 skipped**. Timing varies by
computer. The 18 hardware-dependent checks remain skipped; do not add `--run-lan`
or benchmark timing options for this verification. The evidence verifier prints:

```text
PUBLISHED EVIDENCE OK: 115 unchanged files; 6 publication manifests
ORIGINAL ANALYSIS OK: 80 turns; full summary unchanged
INTEGRATED ANALYSIS OK: 960 turns; full summary unchanged
REFACTOR BASELINE OK: no inference requests or evidence writes
```

This verifies old evidence and analyses, not a new extraction-v2 measurement.

## 5. Verify the updated architecture inventory

Optional Node.js check, with no npm installation:

```bash
node docs/testing/architecture-routing.mjs
```

Expected: **8 checks pass, 0 failures** for all 97 components / 180 connections.
Open `docs/architecture.html` locally. The initial view still has 32 core cards.
Enable Supporting files and search `benchmarks/extraction/runner.py`; inspect its
extraction-only description and connections. Confirm the eight phase buttons,
zoom and theme toggle still work, with no console errors. See the
[full atlas protocol](architecture.md) for additional interaction checks.

## 6. Review labels and stop before inference

Read the [annotation guide](../../benchmarks/extraction/ANNOTATIONS.md) and
[complete review sheet](../../benchmarks/extraction/corpus-review.md). All labels
are draft. Confirm supported assertions, exclusions, alternatives and spans;
resolve disputed cases before freezing the corpus. Also review the
[document-specific policy](../../benchmarks/extraction/documents/README.md),
[30-case review sheet](../../benchmarks/extraction/documents/corpus-review.md) and
[source records](../../benchmarks/extraction/documents/sources.json). Check the
original sections against normalized selections, including units, exceptions,
attribution and sequence. The three development documents and two held-out
documents must stay disjoint. Review procedural semantics manually; strict label
scores do not prove complete meaning preservation. Keep document and controlled
results separate. Eight lexical variants per family are correlated instances, not independent workload repetitions. Held-out
labels can be reviewed for correctness; held-out model outputs must not guide
prompt, policy or alias changes.

Do **not** execute a measured baseline as part of this offline protocol. Following
label review and a separate execution approval, use the explicit commands in the
[benchmark README](../../benchmarks/extraction/README.md). The SHA acknowledgment
records approved bytes; it cannot prove human review. A held-out run requires
another decision and `--allow-heldout`; keep those predictions unseen while
iterating. Each measured run needs a new output directory. Never overwrite a
published capstone bundle or pool synthetic fixture scores with real results.

After approved execution, analyze its completed bundle without inference:

```bash
python3 -m benchmarks.extraction.runner --analyze data/experiments/extraction-v2/baseline-dev-001
```

Expected first line for a completed real development run:

```text
ANALYSIS OK: source=measured cases=160
```

The remaining JSON is recomputed from saved raw attempts; actual quality, latency,
costs and omissions are unknown until measured. Failed/cancelled bundles are
refused. Missing counters remain null. Coordinator RSS is sampled and does not
measure worker/model RAM. Checksums provide consistency checks, not attestation.
Keep the versioned corpus and its manifest available for subsequent analysis.
For the document baseline, use `--track documents` with the commands and its
separate SHA acknowledgment in the [document README](../../benchmarks/extraction/documents/README.md).
A completed development run replays with
`ANALYSIS OK: source=measured cases=18`; its summary also reports `by_document`
and `meaning_review` as NOT SCORED. Its source registry and all five local
selections are copied and verified with the bundle. Keep both tracks separate.
The qualified-claim review extension adds a representation gate before a new
format is implemented. Stage 3 waits for acceptance of that reviewed Stage 2
implementation. Legacy SPO runs are separately authorized diagnostics and do
not validate the proposed format or its planned semantic-component metrics.

## 7. Commit message

```text
feat: add extraction preservation corpus and baseline benchmark

Add 240 controlled cases plus 30 separately scored public-document excerpts.
Preserve source editions, rights, hashes, spans and whole-document splits.
Include required facts, forbidden candidates and manual meaning-review prompts.
Evaluate the existing extractor behind execution and label-review gates; retain
raw attempts, failed outcomes, model/source identity and complete cost accounting.
Add 53 offline scoring, provenance and replay checks with review documentation.
Update current documentation and the architecture atlas; preserve capstone evidence.
```

Commit and push after verification. No commit, push, model installation or measured
baseline execution is performed as part of this implementation step.
