# Revised investigation — Phase 1: broader corpus verification

This phase adds draft review data and an offline checker. It does not change
runtime behavior, existing inference protocols, accepted annotations, source
snapshots, models, private settings or published results.

## 1. Review the sources and labels

Read the [corpus overview](../../benchmarks/extraction/generalization/README.md)
and [51 review cards](../../benchmarks/extraction/generalization/corpus-review.md).
There are 30 new synthetic labels, three original anchors and 18 accepted
development document excerpts. They are development material, not new held-out
evidence. Repeated/template-related passages are not independent observations.

For each card check:

- Complete and supported facts, including bounds, modality, qualifiers and their owners.
- Whether literal identifiers, numeric text, pronoun links and evidence spans are faithful.
- Whether unresolved, unmapped and no-assertion decisions are justified.
- The provenance/source context, kept separate from assertions inside the excerpt.

Set `Inclusion / new-label decision` to `Accept` or `Revise` and add review notes.
Meaning checks are manual prompts, not separately scored answers. New label
corrections require reconciliation into machine records and updated hashes before
measurement. Mechanical checks cannot establish annotation completeness or accept
the new interpretation automatically.

## 2. Offline commands

From the repository root, using the existing environment:

```bash
source .venv/bin/activate
python3 -m benchmarks.extraction.generalization_corpus
python3 -m benchmarks.extraction.generalization_corpus --coverage
python3 -m pytest -q tests/test_extraction_generalization.py
python3 -m pytest -q
python3 docs/testing/verify_refactor_baseline.py
python3 -m pip check
git diff --check
```

Expected corpus output:

```text
CORPUS CHECK OK: 51 development cases; 30 new synthetic + 3 original anchors + 18 accepted document excerpts
REVIEW STATUS: draft-awaiting-human-review
No inference, downloads, graph writes or new held-out evaluation.
```

Coverage prints `OFFLINE COVERAGE:` with **51 cases, 9 routed, 42 abstained,
9 exact and zero prediction requests**, broken down by stratum. The exact count
is provisional agreement of the deterministic control with draft labels, not a
model-accuracy result. No unsupported passage is quietly omitted from the
denominator. The punctuation-only case still does not reward pipeline abstention.

Expected dedicated result: **35 passed**. It checks data fingerprints,
grounding, unchanged controls, document provenance and coordinate systems,
development-only selection, minimal pairs, source-only public requests, qualifier
loss, wrong ownership, negative cases, abstention accounting, manual review cards
and rejection of rehashed damaged records. Existing source/label files remain
byte-for-byte unchanged. Tests of synthetic expected outputs are software checks,
not model experiments.

Expected full result: **1578 passed, 18 skipped** (1596 collected). The historical
verifier must report **115 unchanged evidence files, six publication manifests**,
and unchanged **80-turn and 960-turn** summaries. Pip reports
`No broken requirements found.` The diff check is silent.

Optional: render the review text to stdout, without editing files:

```bash
python3 -m benchmarks.extraction.generalization_corpus --review
```

This does not import manual edits back into JSON or change review decisions.
No source downloads, LAN checks, model loading or execution flags are part of
ordinary verification. No new dependencies are needed.

Revision 2 also verifies raw UTF-8 source hashes, scope-sensitive task identities,
the archived draft/submission, unchanged source/gold annotations, the ID alias,
binding-key normalization and unchanged evidence-offset scoring. See the
[reconciliation](../../benchmarks/extraction/generalization/reconciliation.md).
The old gen-dev-unsupported-after-supported ID is archived; its current name is
gen-dev-router-unsupported-tail. Final acceptance is recorded in the separate [revision-2 receipt](../../benchmarks/extraction/generalization/reviews/approval-001.json).

The focused reconciliation suite is the check for this metadata/document change.
The most recent full suite before reconciliation passed 1572 tests with 18 skips;
the new expected total above includes six additional regressions. The full command
remains available for comprehensive verification; no live inference is involved.

## 3. Next decision

The next step follows [the revised order](../development/extraction-next.md).
First reconcile this review. Then separately design/approve candidate experiments
against the broader workload, keeping the frozen Llama 1B pipeline and deterministic
parser as controls. Do not invent label-derived task boundaries to make the old
router cover new passages. Encoder implementation, backend migration, new models,
held-out measurement and runtime admission changes wait for their own stages.

## Commit message

```text
test: add broader extraction development corpus and routing review

Add 30 draft synthetic cases and reference 18 accepted document excerpts.
Preserve the three original anchors and frozen Llama 1B control configuration.
Expose routing coverage, abstention and qualifier-ownership failures offline.
Add provenance checks and human-review cards without running models.
```
