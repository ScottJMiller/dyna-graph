# Qualified claims — Stage 4 verification

**Accepted, 2026-12-07.** This is the Stage 4 verification record; its counts and
Stage 5 boundary describe that implementation. See its
[approval reference](../development/qualified-stage4-approval.json) and the current
[Stage 5 protocol](qualified_claims_stage5.md). Model execution remains separately
gated after implementation review.

Stage 3 was accepted on 2026-12-07; the [approval reference](../development/qualified-stage3-approval.json)
pins its source revision and files. Stage 4 implements complete qualified context,
declared dependency bundles, explicit invalidation/supersession, soft pruning and
provenance-aware recovery. No model experiment, download or backend comparison is
part of this step. Published evidence, source corpora and approved labels stay
unchanged. Stage 5 requires separate approval.

## What is implemented

| File | Responsibility |
| --- | --- |
| [claim_memory.py](../../src/governance/claim_memory.py) | Versioned lifecycle, durable usage/pruning cursor, explicit replacement history, dependency bundles and guarded recovery. |
| [claim_context.py](../../src/retrieval/claim_context.py) | Lexical candidate selection, verified evidence, whole-unit serialization, exact budget checks and archived-context validation. |
| [claim_memory.sql](../../src/storage/claim_memory.sql) | Opt-in memory schema v1, FTS5, usage/state, replacement edges, immutable bundles and ordered governance audit events. |
| [claim_store.py](../../src/storage/claim_store.py) / [claim_ingestion.py](../../src/extraction/claim_ingestion.py) | Add newly admitted claims to optional memory/indexes without reactivating retired identities. |
| [claim_workflow.py](../../src/orchestration/claim_workflow.py) / [state_machine.py](../../src/orchestration/state_machine.py) | Optional qualified memory; archive/reuse exact context and commit usage, admission, pruning and checkpoint together. |
| [test_claim_memory.py](../../tests/test_claim_memory.py) | 83 offline retrieval, preservation, lifecycle, budget and restart regressions. |
| [verify_claim_memory.py](verify_claim_memory.py) | Disposable, human-readable synthetic smoke check. |

The original q_meta remains version 1 and legacy user_version remains 3. Enabling
ClaimMemory explicitly adds a separate q_memory_meta version-1 namespace to a fresh
or already qualified workspace. It does not open or upgrade historical evidence.
Initialize via ClaimStore.open (read-only preflight of existing files), then
ClaimMemory(store). Keep saved experiment databases out of application openers.

## Retrieval and completeness

The index searches subject, relation, qualifiers and linked source/context terms,
including publisher, document identity, section and evidence. Queries become
escaped literal prefix terms; user input cannot introduce FTS operators or SQL.
Selection is lexical, with deterministic ranking and a bounded candidate count.
It does not infer synonyms, semantic relevance, source applicability or truth.

Each returned assertion includes its full nonempty qualified structure, local
bindings, modality/polarity, timing, exceptions, source attribution, owned
references and exact evidence. Only empty optional/default fields are omitted.
Unknown source applicability is explicit; applicability is not evaluated. One
intact admitted assertion supplies all its evidence spans per returned claim;
other supports and raw interpretations remain available through store.claim().
Retrieval checks snapshot/request hashes, full structural identity, source
authority and exact evidence links. Unsupported claims yield an explicit omission.

Referenced passages are included on their exact reference owner only when the
caller indexed a unique section in the same snapshot/edition. Missing/ambiguous
or wrong-edition targets stay unresolved, with reference_evidence_complete=False;
the conditional branch remains intact. No reference contents are invented or
fetched. General applicability/semantic completeness still requires domain review.

Dependencies are declared explicitly with declare_bundle; the extractor does not
automatically identify them. A bundle has 2–16 members, is immutable and cannot
overlap another bundle in this version. Single-member supersession is refused
for bundled claims; whole-bundle revision/version policy is not implemented.
Default retrieval expands the declared bundle completely.
An unavailable member omits the actionable unit with incomplete_evidence. Explicit
allow_partial_bundles=True supports narrow questions and marks bundle_complete=False
and partial_bundles; it cannot present the single milestone as a whole procedure.
Absence of a declared dependency is not evidence that a whole procedure is known.

Serialization counts the entire JSON envelope, citations, qualifiers, references,
coverage flags and omission-reason counts. A unit either fits whole or is omitted;
there is no qualifier/evidence trimming. Limits so small that even the envelope
cannot fit return empty text with explicit omissions in the result/checkpoint.
Candidates beyond the search cap are reported as limited; omitted counts describe
known candidates, not all potentially relevant knowledge.

The default budget method is the existing conservative UTF-8 byte ceiling for
byte-level BPE, not measured model tokens. A correct local token_counter may be
injected into ClaimContextAssembler. Counter results are validated; the final
serialized block is always checked. This is bounded packing, not a proof of
optimal packing or exhaustive recall. The controller retains its configured
1,000-token/byte-bound ceiling; large qualified units can therefore be omitted.
Do not claim token efficiency or accuracy improvement from offline fixtures.

## Lifecycle and recovery policy

- ACTIVE marks retention eligibility; evidence must still verify before context.
  It does not establish truth.
- PRUNED is reversible retention inactivity; source/evidence records survive.
- SUPERSEDED requires a caller's explicit replacement decision.
- INVALIDATED is a reviewed faulty assertion; recovery never reactivates it.

No arrival date, edition or placeholder automatically replaces an assertion.
Supersession requires a caller-declared single-valued relation, two distinct
active supported claims, matching complete qualification/applicability envelopes
and matching verified document/publisher/kind/authority profiles. Different scope,
attribution, applicability or source authority is insufficient. These conservative
structural checks do not adjudicate semantic conflicts or legal precedence.
Possible conflicts remain visible until a lifecycle decision excludes an assertion.

recover restores a complete eligible bundle, only if every required member has
intact admitted support and no non-invalidated later replacement. recover_previous
requires an explicitly invalidated current assertion and one unambiguous supported,
comparable immediate predecessor. It does not jump over a newer valid state.
Multiple eligible predecessors return ambiguous; missing support returns no
supported predecessor. Lineage inspection is bounded and refuses overlong chains.
Invalidation alone does not automatically reactivate history.

When a new candidate is uses Unknown, admission quarantines it; the previous
valid claim remains active and retrievable without needing historical recovery.
Re-extracting an identical retired claim may add evidence, but cannot silently
reactivate its existing memory identity. This prevents ingestion/restart from
undoing an invalidation, supersession or pruning decision.

Pruning scans bounded snapshots using a durable cursor, in logical usage order.
Pinned prefixes cannot permanently starve later candidates. Any pinned bundle
member protects the whole bundle. Current-turn claims/usage are protected; stale
whole units can be pruned. Optional max_active_claims is a capacity **target**:
pins, current-turn protection, incomplete units and bounded batches can leave
it exceeded, reported
by over_target. Source/attempt/draft archives keep growing; active retention is
not a disk-archive bound. No background daemon starts implicitly.

All governance calls use caller-owned event IDs and explicit reasons. Exact replay
returns the original outcome; changed inputs/policy under the same ID fail.
State, lineage and ordered/timestamped audit records share one transaction.
Manual raw SQL bypasses application invariants and is not a governance API.

## Library use and controller integration

The default CLI/capstone path and ingestion-only option retain their prior
behavior. Runtime imports do not depend on benchmark code. In an async application,
with the existing caller-supplied generate callback and public vocabulary:

```python
from src.extraction.claim_extractor import ClaimExtractor
from src.extraction.claim_ingestion import ClaimIngestor
from src.governance.claim_memory import ClaimMemory, MemoryPolicy
from src.retrieval.claim_context import ClaimContextAssembler
from src.storage.claim_store import ClaimStore

store = ClaimStore.open("data/qualified-workspace.db")
try:
    ingestion = ClaimIngestor(store, ClaimExtractor(generate, vocabulary),
        model_identity={"model": "local-model", "digest": "record-actual-digest"})
    memory = ClaimMemory(store, policy=MemoryPolicy(
        single_valued_relations=("uses",), prune_after_turns=50))
    # Admit reviewed document snapshots through ingestion.ingest(...).
    context = ClaimContextAssembler(memory, token_budget=1000).assemble("Project Cedar")
    # Readonly assembly does not mark claims used. The controller commits usage.
finally:
    await store.database.aclose()
```

To use the existing controller, pass qualified_ingestor=ingestion and
qualified_memory=memory to StateMachine, with a GraphStore using the identical
Database object. All roles remain tool-free for durable draft reuse. Controller
configuration hashes include the memory policy/protocol; incompatible resumes
fail. Agent-generated claims remain unverified/quarantined, even when a role used
reviewed context. Reading a document does not turn its generated response into
document evidence.

The archived draft contains the exact serialized context originally delivered to
the role. A checkpoint retry reuses that context, role result and extraction,
even if a new independent lexical match arrives. Before committing usage, the
controller rechecks the delivered assertions, references, dependencies, conflicts
and lifecycle. A changed/invalidated context fails with an explicit review error;
it never silently substitutes fresh memory under an old response. Review the
stopped run and start a fresh run after correcting evidence/policy. Do not erase
or relabel its saved draft to force an incompatible resume.

Usage, admission, whole-unit pruning, governance audit events and checkpoint
writes commit together. Failure rolls them all back while retaining precommit
sources, exact input, role draft and returned extraction attempts. Accepted queued
writes settle before cancellation propagates, using the existing writer protocol.
The qualified logical clock follows both workflow and standalone memory activity.

Legacy CSV telemetry still counts SPO entities/edges. Qualified turns additionally
store qualified_memory counts by status, included/omitted claims, partial bundle
IDs and the pruning outcome. Do not use legacy active_edges to measure qualified
memory. No benchmark performance/thesis claims follow from these synthetic checks.

## 1. Check environment and diff

From the repository root:

```bash
source .venv/bin/activate
python3 -m pip check
git status --short
git diff --check
```

Expected: No broken requirements found.; no whitespace errors. No dependency or
.env change is needed. Review only Stage 4 files, controller hooks, documentation
and atlas. No model/server start, downloads or experiment output are expected.

## 2. Dedicated regression suites

```bash
python3 -m pytest tests/test_claim_memory.py -q
python3 -m pytest tests/test_claim_ingestion.py -q
```

Expected: **83 passed**, then **86 passed**. Tests forbid real HTTP, use mock
providers and temporary databases, and exercise all 30 approved passages/99
claims as round-trip fixtures. Coverage includes qualifications/coreference,
reference ownership/editions, token boundaries, incomplete/partial bundles,
corrupt/missing evidence, scoped authority, stale/invalid/obsolete recovery,
ambiguous history, replay, pruning cursors, pins, transactional usage and exact
context preservation across checkpoint failure/reopen. They do not measure model
extraction quality or execute held-out predictions.

## 3. Human-readable smoke check

```bash
python3 docs/testing/verify_claim_memory.py
```

Expected exactly:

```text
QUALIFIED CONTEXT OK: scope and exact source evidence retained
DEPENDENCY BUDGET OK: whole bundle omitted; narrow lookup explicitly partial
PRUNING OK: whole bundle inactivated; source archive preserved
RECOVERY OK: complete supported bundle restored
HISTORY OK: obsolete recovery blocked; verified predecessor restored after invalidation
CHECKPOINT INPUT OK: exact serialized context survives JSON round trip
STAGE 4 OK: synthetic responses only; no models or historical evidence writes
```

The script creates/removes a private temporary workspace. It does not read .env,
contact a model, migrate an experiment database or create permanent run outputs.

## 4. Full regressions, historical evidence and atlas

```bash
python3 -m pytest -q
python3 docs/testing/verify_refactor_baseline.py
node docs/testing/architecture-routing.mjs
```

Expected: **1159 passed, 18 skipped**. Existing LAN-only checks remain skipped
without their opt-in flags. The evidence verifier prints:

```text
PUBLISHED EVIDENCE OK: 115 unchanged files; 6 publication manifests
ORIGINAL ANALYSIS OK: 80 turns; full summary unchanged
INTEGRATED ANALYSIS OK: 960 turns; full summary unchanged
REFACTOR BASELINE OK: no inference requests or evidence writes
```

The optional Node.js check uses built-in modules only: all eight data/connector
checks pass. Open docs/architecture.html, enable Supporting files and search for
claim_memory.py or claim_context.py. Inspect the opt-in controller connections,
reference/evidence notes and lifecycle limits; theme and zoom controls remain.

## Commit message

```text
feat: retrieve and recover complete qualified claims

Record Stage 3 approval and add opt-in qualified memory lifecycle and FTS.
Preserve complete claims, owned references and declared dependency bundles.
Apply whole-unit budgets and durable bounded pruning with retention pins.
Guard historical recovery by scope, authority, support and replacement lineage.
Reuse exact archived controller context and commit memory/checkpoints atomically.
Add offline corpus, budget, lifecycle and restart checks; preserve published evidence.
```

Phase 4 implementation is complete. Please run the verification protocol above. Once verified, reply with 'Approved' or provide error logs to proceed.
