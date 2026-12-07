# Qualified-claim design review and verification

**Historical Stage 2 protocol.** Phase 2 and the reconciled labels were approved
on 2026-12-07; see the [approval record](../../benchmarks/extraction/qualified/reviews/approval-2026-12-07.json).
The pending-review language and suite counts below describe that implementation
at reconciliation time. Current qualified memory/recovery verification and suite counts
are in the [Stage 4 protocol](qualified_claims_stage4.md). No real model execution
is authorized by this review approval.

The worked examples, contract and staged design review are accepted. The
[qualified Stage 2 implementation protocol](qualified_claims_stage2.md) now covers
the implemented candidate validator/extractor, separate draft annotations and
structural scorer. Application storage/retrieval and general rule applicability
remain later steps. The design review below is retained as acceptance criteria.
The original design review changed documentation only. The subsequent Stage 2
implementation has separate new source modules and annotations; published
evidence, old corpora and application database behavior remain unchanged.
Reviewing these documents requires no inference, downloads or database writes.

## Read and review

1. The [six worked examples](../../benchmarks/extraction/documents/qualified-claims-review.md)
   are **Accepted** as of 2026-12-06, including the condition-bound reference
   correction in Example 1. Use them as the agreed reference for the next review.
2. Review the [proposed contract](../development/qualified-claims.md), especially
   field ownership, logical grouping, unresolved cases and complete retrieval.
3. The contract and this acceptance-scenario document are now accepted.
   Review the new executable annotations separately. Preserve example decisions. If a contract issue requires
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

## Verify the current implementation

Use the [qualified Stage 2 protocol](qualified_claims_stage2.md) for exact commands,
expected results, scope, new annotation review and the separate execution gate.
The dedicated new suite is:

```bash
python3 -m pytest tests/test_qualified_claims.py -q
```

Expected: **86 passed** using synthetic providers/HTTP. The current full suite is
**990 passed, 18 skipped**; it does not run real models. The original SPO benchmark
suite still has 53 checks. Neither suite proves semantic truth or source authority.
The evidence verifier reproduces 115 unchanged files, six publication manifests
and the unchanged 80-turn and 960-turn analyses.

## Staged acceptance criteria

Stage 2 now has 86 executable qualified contract/scoring/runner checks; see the
implementation protocol for exact coverage. Stage 3/4 scenarios below, including
reference-passage resolution, admission, general applicability/conflict policy,
recovery and graph retrieval, remain pending. Do not interpret a structural
fixture as proof that a real-world condition or source authority is established.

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

The accepted design-review changes are distinct from the later implementation.
Use the implementation commit message in the
[qualified Stage 2 protocol](qualified_claims_stage2.md) for the current work.
Do not treat accepted examples or passing fixtures as approval of all newly
executable annotations or authorization to run a measured baseline.
