# Qualified claims — Stage 3 verification

**Accepted, 2026-12-07.** This is the Stage 3 verification record; its counts and
Stage 4 boundary describe that implementation. See the
[approval reference](../development/qualified-stage3-approval.json) and current
[Stage 4 protocol](qualified_claims_stage4.md). The ingestion-only API remains
available alongside the new explicit qualified-memory option.

Stage 3 adds source-first ingestion, evidence links, conservative admission,
qualified storage and opt-in controller integration. Phase 2 and all reconciled
v2 annotations were accepted on 2026-12-07; the [approval receipt](../../benchmarks/extraction/qualified/reviews/approval-2026-12-07.json)
pins those bytes. Machine manifest/annotation review_status fields preserve the
original reconciliation status, rather than rewriting the review history.
No real model run, model download or measured baseline is part of this step.

## Implemented behavior

| Component | Responsibility |
| --- | --- |
| [claim_ingestion.py](../../src/extraction/claim_ingestion.py) | Trusted source envelopes, immutable snapshots, exact evidence offsets, durable attempts/events and whole-claim admission. |
| [claim_store.py](../../src/storage/claim_store.py) and [claims.sql](../../src/storage/claims.sql) | Opt-in q_ tables, schema version 1, many-to-many evidence, full assertion records and possible conflicts. |
| [claim_workflow.py](../../src/orchestration/claim_workflow.py) | Archive role drafts; reuse saved roles and extractions after a failed checkpoint. |
| [state_machine.py](../../src/orchestration/state_machine.py) | Optional qualified_ingestor; admission and the ownership-checked turn checkpoint share one SQLite transaction. |
| [test_claim_ingestion.py](../../tests/test_claim_ingestion.py) | Dedicated offline admission, provenance, corpus, durability and controller regression suite. |
| [verify_claim_ingestion.py](verify_claim_ingestion.py) | Disposable synthetic smoke check, including replay, rollback and reopen. |

SourceSnapshot is caller-supplied, never model-generated. Its source_id is immutable:
changing text, publisher, edition, authority or applicability requires a new source
identity. Snapshots preserve up to one million Unicode characters; passages supplied
for extraction are at most 2,000 characters. Larger passages are archived and
rejected without silent splitting/truncation. All [start,end) offsets index the
preserved Unicode string, not PDF bytes or a different normalization.

Document sources default to unverified. Explicit authority='reviewed' authorizes
storing assertions from that snapshot; it does **not** prove a candidate faithfully
represents its meaning. Grounding checks prove occurrence, not relationships or
complete semantic fidelity. Model/configuration identities are supplied by the
backend adapter/caller; they are not independently attested by this service.
Retain manual annotation review and later measured extraction evaluation.

Admission accepts complete mechanically validated assertions from reviewed
sources. Unmapped terms, unsupported bindings and unverified authority remain
unresolved; malformed or exhausted extraction is rejected. Exact placeholder
values (unknown, unspecified, not known, TBD, N/A, null, none; case/whitespace
normalized) quarantine the entire candidate. Unknown Product is not rejected by
substring. A genuine entity named Unknown requires explicit caller-supplied
literal_names; text-valued unknowns are still unknown. A faulty qualification is
not simply removed to admit the remaining fragment.

Agent-origin evidence always remains agent-origin. A citation in an agent message
does not establish document support. Agent assertions additionally require both
reviewed source authority and allow_agent_assertions=True. The controller archives
its role messages as unverified and therefore quarantines their claims, even if
that flag is enabled. There is no automatic authority promotion or caller setting
that quietly treats a role reply as a reviewed document.

Claims with different scope, modality, attribution, timing or applicability coexist.
Identical qualified claims collect independent evidence supports and assertion
records. Normalization version 1 uses the Stage 2 canonical structure, adds trusted
source applicability and excludes processing-only reference resolution/passages.
Each reference retains its exact expression owner and document/edition/section;
unbound external citations remain separated by source context. Raw/enriched
candidates, node IDs, offsets and resolution records remain in assertion events.

References can resolve only to a unique caller-indexed section in the **same
snapshot and edition**, with reviewed document authority. Missing/ambiguous targets
stay unresolved; the service does not fetch external documents, infer referenced
contents or establish applicability. A subsequently indexed passage does not
change the logical claim identity or overwrite the earlier unresolved record.

There is no latest-arrival replacement. Optional single_valued_relations names
relations a caller considers single-valued. Different values in structurally
comparable claims create an auditable **possible** conflict; both source assertions
and supports survive. Different scope/applicability/attribution/timing is not
compared. Without that declaration, multivalued relations are not assumed to
conflict. No general semantic conflict reasoner or authority hierarchy is provided.

## Library integration and resource ownership

The default CLI and capstone workflow retain their legacy behavior. The qualified
path is an explicit library API. An application provides a public vocabulary and
an async generate(prompt, system) callback returning the existing generation DTO;
no benchmark labels or benchmark imports are runtime dependencies.

```python
from src.extraction.claim_extractor import ClaimExtractor
from src.extraction.claim_ingestion import ClaimIngestor, SourceSnapshot
from src.storage.claim_store import ClaimStore

# Run within an async application; generate and vocabulary are caller-supplied.
store = ClaimStore.open("data/qualified-workspace.db")  # fresh path required
try:
    extractor = ClaimExtractor(generate, vocabulary)
    ingestion = ClaimIngestor(store, extractor,
        model_identity={"model": "local-model", "digest": "record-actual-digest"},
        configuration={"backend": "local", "temperature": 0})
    snapshot = SourceSnapshot(source_id="manual-v1", document_id="manual", edition="1",
        content="Project Cedar uses SQLite.", publisher="Example publisher",
        authority="reviewed")
    decisions = await ingestion.ingest("manual-v1:passage-1:extraction-1", snapshot)
    # store.audit(event_id) and store.claim(claim_id) expose raw assertion/support records.
finally:
    await store.database.aclose()
```

For an existing caller-owned **fresh** Database, ClaimStore(database) borrows its
lifetime. Initialize it before creating workflow rows. For controller integration,
pass qualified_ingestor=ingestion to StateMachine using a GraphStore backed by the
**identical** Database object. Do not combine this with a legacy extractor or
accept_fact callback. Qualified draft recovery currently requires tool-free roles.
The run configuration hash records the ingestion policy/model/vocabulary/prompt
configuration; incompatible resumes fail.

Qualified admission joins the existing checkpoint transaction. Source snapshots,
role drafts and each returned extraction attempt are archived before it. A failed
checkpoint leaves an EXTRACTED event and reusable draft; resume does not generate
a different role response. Committed events replay without duplicate inference,
decisions or supports. Completed generations and failed/corrective attempts remain
available, including attempts before explicit interruption recovery. The API never
claims to recover an unreturned response or measure its missing token costs.
Cancellation drains accepted writes before returning.

For standalone ingestion, recover_interrupted=True explicitly permits recovery of
a RUNNING/FAILED/CANCELLED event **after its previous owner has stopped**. It is not
a timeout-based ownership-stealing mechanism. Changed input/policy under the same
event ID fails; use a new event ID for intentional re-extraction. The controller
already requires its own ownership/interrupted-run recovery before this operation.

Qualified recall, history-based recovery, token budgeting of qualified bundles and
claim pruning are **Stage 4**, requiring separate approval. This step deliberately
provides empty qualified context and labels it qualified_recall_unavailable.
Controller telemetry still counts the legacy SPO tables; its qualified_admission
payload explicitly labels that limitation and reports per-event decision counts.
Do not use legacy active_edges to measure qualified-memory size. Sources, raw
attempts and drafts accumulate; archive retention/disk limits remain future work.

## 1. Environment and scope

From the repository root:

```bash
source .venv/bin/activate
python3 -m pip check
git status --short
git diff --check
```

Expected: No broken requirements found.; no whitespace errors. No new dependency
is required. Review the new source/schema/test files and changed controller/docs.
Do not open a published evidence database with Database. ClaimStore.open rejects
existing unqualified files in a read-only preflight, before that initializer;
qualified tables use their own version without changing legacy user_version=3.

## 2. Dedicated automated suite

```bash
python3 -m pytest tests/test_claim_ingestion.py -q
```

Expected: **86 passed**. Tests use synthetic responses or mock HTTP, forbid real
HTTP transports, and write only pytest temporary databases. All 30 approved
passages/99 claims/three unresolved fragments are exercised as structural storage
fixtures, not predictions. Checks cover contextual placeholders, trust boundaries,
Unicode offsets, evidence checksums, multiple supports, distinct scopes, reference
ownership/edition/snapshot ambiguity, explicit conflict policy, failed/empty
extractions, replay, concurrency, cancellation, atomic rollback, restart and
controller draft/extraction reuse. Foreign-key and integrity checks pass.

## 3. Human-readable smoke check

```bash
python3 docs/testing/verify_claim_ingestion.py
```

Expected exactly:

```text
SOURCE ARCHIVE OK: immutable snapshot and exact Unicode evidence
ADMISSION OK: valid assertion retained; Unknown quarantined
REPLAY OK: committed event reused without duplicate extraction
TRANSACTION OK: failed checkpoint rolls back admission; raw attempt survives
RESTART OK: archived extraction admitted once without another generation
STAGE 3 OK: synthetic responses only; no network or historical evidence writes
```

The script creates and removes its own temporary database. No .env loading,
model requests, benchmark execution or permanent application writes occur.

## 4. Full regression and historical evidence

```bash
python3 -m pytest -q
python3 docs/testing/verify_refactor_baseline.py
node docs/testing/architecture-routing.mjs
```

Expected full suite: **1076 passed, 18 skipped**; the existing LAN-only tests remain
skipped without their opt-in flags. Evidence verifier:

```text
PUBLISHED EVIDENCE OK: 115 unchanged files; 6 publication manifests
ORIGINAL ANALYSIS OK: 80 turns; full summary unchanged
INTEGRATED ANALYSIS OK: 960 turns; full summary unchanged
REFACTOR BASELINE OK: no inference requests or evidence writes
```

The optional Node.js check needs no npm dependencies: all eight atlas geometry/data
checks pass. Open docs/architecture.html locally, enable Supporting files and search
claim_ingestion.py or claim_workflow.py. Inspect opt-in paths, theme/zoom and the
Stage 4 boundary. No new implementation-status filter is introduced.

## Commit message

```text
feat: persist qualified claims with provenance and conservative admission

Record Phase 2 annotation approval without rewriting frozen review history.
Add opt-in source archives, durable attempts and whole-claim admission.
Retain multiple supports, scoped assertions and explicit possible conflicts.
Commit qualified admission with controller checkpoints and reuse saved drafts.
Add offline corpus/durability regressions, smoke verification and updated atlas.
Preserve capstone evidence and defer qualified recall/pruning to Stage 4.
```

Phase 3 implementation is complete. Please run the verification protocol above. Once verified, reply with 'Approved' or provide error logs to proceed.
