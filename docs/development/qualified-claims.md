# Qualified claims: representation contract and implementation boundary

**Design accepted, 2026-12-06; Phase 2 and reconciled annotations accepted, 2026-12-07.**

The [qualified track](../../benchmarks/extraction/qualified/README.md) implements
bounded candidates, validation, extraction and structural evaluation. New full
annotations were accepted on 2026-12-07. Opt-in ingestion/admission/storage and
controller integration were accepted for Stage 3. Stage 4 now adds opt-in
complete-claim retrieval, dependency bundles, soft pruning and guarded recovery;
use its [verification protocol](../testing/qualified_claims_stage4.md). No measured
qualified run has occurred. Lexical matching and structural comparability do not
establish semantic correctness or general applicability.

The [worked examples](../../benchmarks/extraction/documents/qualified-claims-review.md)
are accepted after the condition-bound reference correction. The contract and
staged acceptance scenarios were subsequently approved. This design record is
not approval of newly authored machine annotations or model execution.

Start with the [six worked examples](../../benchmarks/extraction/documents/qualified-claims-review.md),
then review this contract and the [acceptance scenarios](../testing/qualified_claims_review.md).
The original source corpora and legacy extractor/database/retrieval remain
unchanged. The new extraction path is separate; review its versioned labels
before any separately authorized measured run.

## Problem and intended use

A bare subject–predicate–object statement is useful for a simple description such
as “mirror segments are made of beryllium.” A permission with prerequisites,
an obligation with exceptions or an attributed study finding needs additional
structure. Putting that structure into names such as
`during_cooling_may_be_uncovered_if` fragments relationships and hides logic in
strings. Predicate proliferation can prevent deduplication; a larger graph of
well-defined claims can be more useful than a smaller ambiguous one.

The target is evidence-backed memory that answers:

| Question | Information that must survive |
| --- | --- |
| What is this component made of? | Entity identity, relationship, value and evidence. |
| What must happen, and when? | Obligation, prerequisite, sequence and shared time references. |
| Is an action permitted under these circumstances? | Scope, permission, complete conditions, exceptions and explicit unknowns. |
| Who said this, in which document? | Claim-specific passage, publisher, attributed speaker/study and edition. |
| Does a newer statement replace this one? | Comparable scope, authority and applicability; an explicit replacement policy. |

The initial implementation should retrieve and explain qualified source
statements, not claim to be a general compliance or scientific reasoning engine.

## Current implementation boundary

The Stage 2 runner sends only each case's text to the existing extractor. Its
case ID links predictions to the source registry in a benchmark bundle; it opens
no application database. That is audit traceability, not graph ingestion.
The default application controller writes ordinary triples and retains turn logs
with fact IDs. Stage 3 adds an explicit qualified_ingestor option: raw role drafts
and extraction attempts survive restart, while admission and checkpoint writes
share one transaction. That opt-in path archives agent messages as unverified
assertions. Stage 4 adds a separate qualified_memory option for complete-claim
context and governance. The ingestion-only option retains its previous behavior.
Neither path flattens qualifications through the SPO assembler. The default CLI
remains on the capstone path; qualified integration is an opt-in library API.

## Proposed minimum claim contract

Keep trusted ingestion records separate from model-produced candidates.

| Field | Meaning and ownership |
| --- | --- |
| `claim_id` | Assigned by application code after validation; not a source fact. |
| `kind` | `description`, `observation` or `rule`; extraction proposes, validation checks. A prescription is not evidence that the action occurred. |
| `subject` | A source-grounded entity mention or explicitly bound role, later resolved to an entity ID. |
| `relation` | Short, registered relationship/property, such as `made_of`, `covering`, `temperature` or `arrangement`. |
| `object` | A typed entity, text, quantity or explicit constraint expression. Do not turn every number or long constraint into a shared entity. |
| `modality` | `asserted` for descriptions/observations; `required`, `permitted`, `prohibited` or `recommended` for rules. Preserve weaker language. |
| `polarity` | Positive/negative descriptive assertion. Rules use modality; do not encode prohibition again as negative polarity. |
| `scope` | Context in which the statement applies: activity, equipment, population or specified operating conditions. |
| `requires` | Prerequisites attached to this claim, never free-floating facts about the subject. |
| `exceptions` | Explicit exceptions with conditions and a defined effect on this rule. Exception does not automatically authorize an alternative action. |
| `timing` | Before/after dependencies or deadlines with explicit clock origin. |
| `attribution` | Speaker or cited study reported by the source; distinct from publisher and extracting model. |
| `applicability` | Known effective/valid interval and jurisdiction/context. Unknown stays unknown; publication or retrieval date is not an effective date. |
| `evidence_links` | Application-owned links from the claim to exact preserved passages. Candidate evidence spans must be verified before attachment. |
| `decision` | Admission result/reason assigned by code or policy. It is not model confidence or a declaration of truth. |

A simple claim leaves irrelevant qualification fields empty. Do not require
conditions for every descriptive fact. Do not force uncertain, unsupported or
unrepresentable statements into a misleading simple triple: retain the source
and candidate with an explicit unresolved decision.

“Not required” does not mean “prohibited.” An unspecified value is not a value
named Unknown. A recommendation does not become a mandatory requirement.
Ambiguous negation/modality remains unresolved until a supported mapping exists.

## Reconciled v2 subject and value bindings

The v2 extension preserves literal subject/value text while making coreference
explicit. `subject_binding` points to a declared local role; optional
`subject_attribute` names a source-written property in that subject. For example,
“Their effectiveness” remains literal while the binding identifies the quoted
administrative controls and the attribute remains “effectiveness.” Text/entity
values can likewise use `binding` for an anaphor such as “this knowledge.”

Such roles require `antecedents`, each containing a literal mention and its exact
source span inside claim evidence. “This system” can link to separate quoted
hexapod and actuator sentences without inventing a composite source name. Role
keys are snake_case local identifiers; consistent alpha-renaming/reordering of keys and supporting quotes does
not change structural identity. Different referents or attachments still do.
These checks prove source occurrence and explicit linkage, not linguistic truth.
Quantities cannot use entity/coreference bindings; their measurement references
remain separate. Unknown or ambiguous referents must stay unresolved.

The full annotation set is now version 2, with a
[preserved submission and disposition record](../../benchmarks/extraction/qualified/reconciliation.md).
The nine original Accept cases are unchanged semantically; the other 21 are
reconciled proposals awaiting confirmation. This does not implement graph entity
resolution, admission, reference-target resolution or applicability reasoning.

## Small vocabulary and explicit logic

Start with a reviewed relation and field registry sufficient for the worked
examples. The registry defines object types, display terms, aliases and whether
a relation is single-valued *within comparable scope*. The model may propose
an unmapped term, but it cannot silently extend the accepted vocabulary.
Store its original wording for review. Add domain vocabulary through an explicit
versioned extension; do not promise one tiny universal vocabulary for every domain.

Conditions use a bounded tree:

- An atom has a registered field, operator and typed value. The field identifies
  a measure, property or bound role; it must not contain an entire conditional sentence.
- `ALL` requires every child; `ANY` is inclusive OR; `NOT` explicitly negates a
  child. An empty group is invalid. Initial depth/count limits are to be set
  before implementation and verified on the reviewed corpus.
- Numeric atoms retain comparator, value, unit and reference (for example,
  feet above ground versus feet above a structure). Preserve original wording
  alongside deterministic normalization; no unverified unit conversion.
- Role references must have explicit local bindings. A condition about the
  applying employee must not drift to an arbitrary employee or a different lock.
- Evaluation, if requested, distinguishes true, false and unknown. Missing
  evidence never proves a condition true or its negation true. Contradictory
  evidence is flagged as conflict, not silently collapsed to a boolean.

A permitted action is not an observed action. A conditional possibility is not
an unconditional fact. A partial prerequisite does not establish permission.
External cross-references belong to the exact claim, branch, condition or value
they qualify. Use explicit owner-node identity and a typed relationship, such
as `specified_by`; never retain only an unowned list of section strings. A
claim-level attachment is valid only when the source reference qualifies the
whole claim. Evidence supporting a claim is a different link from a provision
specifying one of its conditions.

Preserve reference text, target document/version and section, and resolution
status. Ingestion code binds the target using trusted source context; the model
does not invent editions or verified targets. Unknown target identity stays
unknown. Record unresolved, ambiguous or resolved states explicitly. Resolution
requires verified target text in the identified edition, not merely finding a
similar section number or fetching a URL.

In the covering example, the reference attaches to overhead protection inside
the uncovered branch. Unresolved contents prevent claiming that condition has
been verified, but do not automatically invalidate the independent loosely
covered branch. Retrieval can describe the source rule with that limitation.
Stable local node IDs preserve attachment through serialization/reordering;
normalization must preserve or explicitly remap those IDs and links.

## Cooling example: shape, not executable API

The source requires containers to be loosely covered, or uncovered with the
stated protection. The complete covering rule therefore retains both branches.
An uncovered-only permission may be a derived view, but is not the complete
annotation for this source statement. A separate arrangement obligation is also
required by the passage.

This illustrative JSON shows the logical shape. Labels, field names and wire
format below remain illustrative. The executable raw candidate format is defined
in [claims.py](../../src/models/claims.py) and shown in the
[new annotation review](../../benchmarks/extraction/qualified/corpus-review.md).
The enriched example below is not a raw model response.
The `claim` shown below is an illustrative record enriched by application code
after candidate validation, not a raw model response. The model proposes the
reference text and its semantic attachment; code verifies that proposal, assigns
local node IDs and binds document/version and resolution metadata using trusted
source context. The evidence envelope is likewise attached by ingestion code,
not generated by asking the model to invent citation metadata.

```json
{
  "claim": {
    "kind": "rule",
    "subject": "FOOD containers",
    "relation": "covering",
    "modality": "required",
    "scope": {
      "op": "ALL",
      "args": [
        {"field": "activity", "op": "EQ", "value": "cooling"},
        {"field": "equipment_type", "op": "IN", "value": ["cooling equipment", "cold holding equipment"]}
      ]
    },
    "object": {
      "type": "constraint",
      "expression": {
        "op": "ANY",
        "args": [
          {"field": "covering", "op": "EQ", "value": "loosely covered"},
          {
            "op": "ALL",
            "args": [
              {"field": "covering", "op": "EQ", "value": "uncovered"},
              {
                "node_id": "condition-overhead-protection",
                "field": "overhead_protection",
                "op": "EQ",
                "value": "protected from overhead contamination",
                "references": [
                  {
                    "relation": "specified_by",
                    "reference_text": "3-305.11(A)(2)",
                    "target": {
                      "document_id": "fda",
                      "edition": "Food Code 2022",
                      "section": "3-305.11(A)(2)",
                      "passage_id": null
                    },
                    "resolution": "unresolved"
                  }
                ]
              }
            ]
          }
        ]
      }
    }
  },
  "trusted_evidence": {
    "case_id": "ex2-document-fda-04",
    "document_id": "fda",
    "section": "3-501-15-b",
    "snapshot_span": {"start": 1450, "end": 1862}
  }
}
```

The source's purpose (“to facilitate heat transfer”) must remain available as
supporting text or a separately annotated purpose; it is not an event that already
occurred. The reference is nested on the protection condition; its known target
document/edition comes from source context, but `passage_id` is null and its
contents remain unverified. It is neither an independent fact nor a citation
qualifying every branch. The local node ID is an illustrative application-owned
identifier, not an entity asserted by the document. Descriptive
aliases such as “cooling equipment” must be grounded in the source context and
mapped transparently, not invented entity equivalences.

## Provenance, storage and identity

Use small SQLite tables or equivalent explicit records; no new graph server,
cloud service or inference backend is needed for this design.

| Record | Responsibility |
| --- | --- |
| Source document/version | Immutable source identity, publisher, edition, URL, content/selection hash, retrieval time and known applicability. |
| Source passage | Preserved text, section, offsets and the exact snapshot those offsets index. Never mix PDF-byte and normalized-text offsets. |
| Claim | The statement and qualifications as one addressable unit. |
| Claim evidence | Many-to-many links to passages, allowing corroboration and multiple supports without overwriting earlier evidence. |
| Extraction/admission event | Model and configuration identity, raw candidate, validation outcome and accepted/rejected/unresolved reason. |

These are conceptual records and links, not a requirement to store every field
as an entity or graph edge:

```mermaid
flowchart LR
    D[Source document/version] --> P[Preserved passage]
    P --> L[Verified evidence link]
    L --> C[Qualified claim]
    X[Extraction/admission event] --> C
    C --> Q[Scope, bindings, conditions and timing]
    C --> R[Complete retrieval unit]
    L --> R
```

Source metadata comes from trusted ingestion. A model may identify a supporting
quote/span or textual attribution, but code verifies it against the preserved
source. Quoted endpoints alone do not prove a relationship or its qualifiers.
For agent-generated claims, retain the agent message and extraction event;
without a verified document evidence link, do not present it as document-backed.
Model output citing another document does not establish that document as evidence.

Claim identity includes modality, scope, prerequisites, exceptions, attribution,
applicability and temporal references, as relevant—not just SPO. Source links
are separate, so identical qualified claims can have multiple supports. Keep
source-specific assertions/events where merging would conceal disagreement.
Structural equality includes each reference target and its owner-node attachment;
identical citation text on different conditions is not equivalent. Resolution
status is evidence-processing metadata, not proof of real-world applicability.
A normalized fingerprint detects defined structural equality; it does not prove
semantic equivalence. Version the normalization rules and retain original candidates.

The existing SPO uniqueness constraint and latest-assertion-wins policy cannot
simply be reused for qualified claims. Later storage changes need an additive,
versioned migration and isolated tests. Historical evidence databases remain
untouched. Different source dates, domains or conditions do not by themselves
establish a supersession relationship.

## Retrieval, budgeting and pruning

Retrieve candidates by entity, property, source/context terms and later any
necessary indexed qualification fields. Existing entity-only FTS is insufficient
for all those questions. Fetch each candidate's qualifications and evidence before
constructing context. Neither SQL storage nor JSON properties automatically
implements semantic applicability filtering.

The context unit is a complete qualified claim with a compact citation and
supporting source text sufficient to audit it. Include attribution, unresolved
references with their exact owner conditions, and unknown applicability when
relevant. Preserve that attachment in graph joins and serialized context; do
not turn condition references into a detached citation footer. If budget is insufficient,
omit the unit or return an explicit incomplete-evidence result; do not remove a
condition and retain its permission. Additional source text can be fetched on
demand, but indispensable qualifications cannot be deferred behind an apparently
complete assertion. Keep a bounded serialization and explicit omission counts.

Related rules that jointly establish an answer have a declared bundle dependency
(for example, both cooling milestones with one clock). Retrieval of a single
milestone can answer a narrowly scoped question, but cannot be presented as the
complete cooling procedure. Pruning may inactivate a whole claim/bundle according
to policy; it cannot delete a required condition while keeping an actionable
remainder. Reference-to-condition links are indispensable parts of those units:
pruning or recovery must not orphan or reattach a reference to another branch.
Preserve source passages for audit/re-extraction. Source retention and
active-memory pruning need distinct policies and storage accounting.

## Costs and limits to measure

Qualified claims require more storage and more tokens per returned assertion
than bare SPO. Normalization, source joins and validation add work; fewer predicate
variants do not guarantee faster extraction or a smaller graph. Under the same
context budget, fewer complete claims may fit. Report that coverage loss and
abstention explicitly rather than dropping qualifications to improve token counts.

Keep source/evidence storage separate from active-memory size accounting. A
bounded active graph does not imply bounded source archives. Define retention
and disk limits before sustained use on the local hardware baseline. More
structured representation is useful only if its measured fidelity benefit
justifies these costs; it does not by itself prove the research thesis.

## Evaluation and staged implementation

Keep the existing SPO corpora and runner as a legacy diagnostic baseline. Their
long predicates are legacy labels, not the vocabulary for this proposal. The
existing SHA acknowledgment is not approval of qualified-claim annotations.

Implementation status and separately approved steps:

1. Stage 2 now implements the candidate contract, validator and separate
   qualification annotations/runner. Reconciled coverage includes all 30 selected
   passages; the user confirmed these reconciled labels on 2026-12-07. Canonical structural
   metrics keep raw formats and scores separate. No measured run has occurred.
   General applicability and semantic conflict adjudication remain future
   work; Stage 3 implements conservative admission and explicit possible conflicts. See the qualified protocol for exact implementation limits.
2. Stage 3 implements source-first ingestion, evidence links, conservative
   admission and qualified storage in opt-in q_ tables with schema version 1.
   Existing controller changes preserve drafts/attempts across retry/restart and
   commit admission with the turn checkpoint. Historical databases are rejected
   by the qualified workspace opener before the application initializer runs.
   See the Stage 3 protocol for the trust boundary and limits.
3. Stage 4 implements lexical subject/property/qualifier/source matching,
   whole-claim context with exact evidence and owner-attached references,
   declared bundles, explicit replacement/invalidation and guarded recovery.
   Budget pressure omits whole units; missing evidence is explicit. Pruning
   affects whole units and preserves archives. Controller retries reuse the exact
   archived context and refuse changed evidence/lifecycle/dependencies. The
   Stage 4 protocol documents comparability, authority and measured-token limits.
4. Stage 5 now implements gated comparisons using the frozen qualified contract,
   reviewed native model/template pins and separate development/held-out bundles.
   The pool is small instruction models; Triplex and legacy NuExtract are excluded
   from this round. No measured run or final model selection has occurred. Use the
   [Stage 5 protocol](../testing/qualified_claims_stage5.md). Backend/batching work
   remains later stages; old extractor measurements remain separate diagnostics.

The old benchmark's strict label accuracy does not measure full qualified meaning.
New automated checks must score relation/value, modality, scope, logical grouping,
units/references, time origins and verified evidence linkage. Missing qualifiers
fail whole-claim fidelity even when SPO matches. Report component scores and
complete-claim coverage separately. Small fixtures can use reviewed structural
matches; equivalent alternate structures need declared mappings or manual
adjudication, not invented automatic semantic accuracy. Human review remains
necessary for annotation completeness, ambiguity and generalization claims.

This design adopts the identifiable-relation approach discussed in the
[W3C n-ary relations note](https://www.w3.org/TR/swbp-n-aryRelations/) and the
separation of information, derivation and responsible agents described by
[PROV-O](https://www.w3.org/TR/prov-o/). Neither reference introduces a dependency
or mandates adopting RDF/OWL in DynaGraph.
