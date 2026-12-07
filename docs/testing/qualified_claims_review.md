# Qualified-claim design review and verification

This Stage 2 extension produces review documents only. It does not implement the
proposed candidate contract, storage migration, retrieval logic or semantic scorer.
No inference, downloads, database changes, corpus relabeling or dependency changes
are required to review it. Published evidence and all executable source remain
unchanged by this extension.

## Read and review

1. The [six worked examples](../../benchmarks/extraction/documents/qualified-claims-review.md)
   are **Accepted** as of 2026-12-06, including the condition-bound reference
   correction in Example 1. Use them as the agreed reference for the next review.
2. Review the [proposed contract](../development/qualified-claims.md), especially
   field ownership, logical grouping, unresolved cases and complete retrieval.
3. Review the contract and this acceptance-scenario document next; both remain
   pending. Preserve the accepted example decisions. If a contract issue requires
   reopening an example, record the reason and source wording explicitly. Source
   case IDs, local snapshots and exact offsets remain linked in the examples.
   A referenced target may remain unresolved even though its worked example has
   been accepted; these statuses mean different things.
4. Confirm the implementation sequence before changing runtime code. Stage 2
   defines/validates the candidate and versioned gold contract; Stage 3 wires
   ingestion/admission/storage; Stage 4 expands to recovery plus complete-claim
   retrieval/pruning. No later-stage code is part of this documentation change.

The worked examples are not an exhaustive gold corpus or claims that all their
semantics are already machine-representable. Approval of the design is not
approval of every source interpretation, and not permission to execute models.
Current SPO execution commands remain legacy diagnostic commands. Do not run
them simply to validate this design review.

## Verify the documentation change

From the repository root:

```bash
source .venv/bin/activate
git status --short
git diff --check
python3 docs/testing/verify_refactor_baseline.py
```

Expected: the documentation review files and navigation updates appear alongside
any previously uncommitted Stage 2 work; no new runtime/test/configuration changes
from this extension. `git diff --check` prints nothing. The existing dedicated
evidence verifier prints:

```text
PUBLISHED EVIDENCE OK: 115 unchanged files; 6 publication manifests
ORIGINAL ANALYSIS OK: 80 turns; full summary unchanged
INTEGRATED ANALYSIS OK: 960 turns; full summary unchanged
REFACTOR BASELINE OK: no inference requests or evidence writes
```

Existing executable regression coverage is unchanged. If separately checking
the already implemented Stage 2 runner, the dedicated automated command is:

```bash
python3 -m pytest tests/test_extraction_benchmark.py -q
```

Expected: **53 passed**, using synthetic HTTP. This verifies the existing SPO
runner, not the qualified-claim proposal. No additional runtime test suite is
necessary for this documentation-only extension. See the
[Stage 2 protocol](extraction_v2_stage2.md) for the existing 904-passed/18-skipped
full offline baseline and model-execution gates.

## Required tests for later implementation — not implemented tests

These are acceptance scenarios to turn into executable tests during the named
implementation step, not promises made by the current software. Use reviewed
fixtures and synthetic HTTP first; do not call models while testing contracts.

| Scenario | Expected outcome | Step |
| --- | --- | --- |
| Simple material fact | A source-grounded descriptive claim needs no artificial conditions. | Stage 2 contract |
| Prescription versus observation | A rule requiring shutdown does not become a claim that shutdown occurred. | Stage 2 contract |
| Cooling cover alternatives | Preserve loosely covered OR (uncovered AND protected), plus source scope. | Stage 2 contract |
| Lost prerequisite | Matching SPO with an omitted prerequisite fails complete-claim fidelity. | Stage 2 scoring |
| Two cooling deadlines | Both milestones share the cooling-start clock; six additional hours fails. | Stage 2 contract/scoring |
| Structure exception | Either ordinary altitude branch, or both structure conditions with consistent references. | Stage 2 contract/scoring |
| Missing or conflicting conditions | Missing means unknown; conflicting evidence is flagged, not silently accepted. | Stage 2 validation; later applicability policy |
| Attribution | CDC publisher, reported study and extracting model remain distinct; no unsupported original-study citation. | Stage 2 contract |
| Condition-bound cross-reference | The protection condition inside the uncovered branch owns `specified_by` → §3-305.11(A)(2), with the target edition and resolution status retained. | Stage 2 contract |
| Misattached reference | An unowned claim-level citation list or attachment to the loosely covered/arrangement branch fails structural fidelity even when the citation text is correct. | Stage 2 contract/scoring |
| Unresolved cross-reference | Describe the conditional rule with the missing target evidence explicit; do not invent its contents or treat an unrelated branch as invalid solely because this target is unresolved. | Stage 2 contract |
| Wrong reference edition | A matching section number from another edition cannot silently resolve the target. | Stage 3 ingestion |
| Reference round trip | Serialization/reordering, graph writes, retrieval, pruning and recovery retain the same owner-node/target link. | Stage 2 contract; Stages 3–4 integration |
| Unsafe or unmapped candidate | Preserve raw text/candidate, report unresolved/rejected reason, avoid a misleading simple fact. | Stage 2 contract; Stage 3 admission |
| Evidence span mismatch | Wrong snapshot, offsets or quote fail verification before admission. | Stage 3 ingestion |
| Multiple supports | Add evidence without replacing previous source supports. | Stage 3 storage |
| Agent-generated citation | A model-written citation alone does not establish verified document evidence. | Stage 3 admission |
| Retry/restart | Durable source/evidence links are not lost or duplicated by replay. | Stage 3 storage |
| Different scoped claims | Same SPO under different conditions can coexist; no accidental uniqueness collapse. | Stage 3 storage |
| Supersession | Date alone or different applicability does not silently override another claim. | Stage 3 policy; Stage 4 recovery |
| Context-budget pressure | Emit the whole necessary claim/citation unit or explicit omission/incompleteness, never an unconditional fragment. | Stage 4 retrieval |
| Dependent milestones | Partial retrieval is labeled partial; complete-procedure answers require all dependent milestones. | Stage 4 retrieval |
| Pruning/recovery | No required qualifier is detached; recovered claims retain evidence, conditions and valid status. | Stage 4 governance/recovery |
| Legacy isolation | Old SPO datasets/results retain their hashes; new formats, runs and metrics remain separate. | Each implementation step |

Before held-out model execution, freeze annotations, schema/vocabulary version,
scoring equivalence rules, split, configuration and quality gates. Report
component-level and complete-claim scores, unresolved cases and model costs.
Do not turn structural agreement into an unqualified semantic-accuracy claim.

## Commit message

For this review extension:

```text
docs: bind cross-references to qualified-claim conditions

Attach the FDA protection reference to its condition in the uncovered branch.
Clarify trusted resolution metadata and preserve branch-specific dependencies.
Accept the six worked examples; keep contract and acceptance review pending.
```

If the earlier Stage 2 implementation is still uncommitted, its broader commit
message remains in the [Stage 2 protocol](extraction_v2_stage2.md); this message
describes only the additional design-review documents. Do not commit or push
on another person's behalf. Stop for design review before implementation.
