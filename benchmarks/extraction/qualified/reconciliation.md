# Annotation reconciliation decisions — 2026-12-07

The submitted review contains **21 Revise / nine Accept** decisions and **36 JSON
proposals**, including three proposed additions. All were considered; prose-only
OSHA timing changes were applied to all three affected claims. This report
records the disposition. Original comments remain available verbatim in
[the captured submission](reviews/2026-12-07-submitted.md.txt).

The result is qualified-claims-v2: **99 claims / three unresolved fragments**.
Nine accepted cases have no semantic annotation changes; new optional fields
have empty defaults. Several reconciled forms differ from submitted JSON to
preserve source grounding and scope. The user approved Phase 2 and all reconciled
cases on 2026-12-07; the [separate approval](reviews/approval-2026-12-07.json) pins
the bytes without rewriting the original decisions or frozen manifest status.
Acceptance came from the user, not the successful checks; model execution remains
separately gated.

## Shared decisions

- Keep literal source mentions. Use context for Webb hot/cold sides and equipment
  type; do not admit composite names just because their meaning seems plausible.
- Add subject_binding and optional source-written subject_attribute for a property
  of a resolved subject. Text/entity Value.binding supports anaphoric values.
  Bindings used this way require exact antecedent quotes and source spans inside
  claim evidence. Grounding proves occurrence, not linguistic correctness.
- Local role keys are identifiers, not model-specific gold words: consistent
  renaming/reordering of keys and supporting quotes preserves canonical identity, while different referents or
  attachments do not. Evidence and raw role names remain in saved records.
- Represent compliant receipt and immediate placement as independent obligations.
  The receipt reference qualifies receipt, not a guard disabling refrigeration.
- Retain the ordinary hot/cold alternatives and add the qualified roast alternative
  to that choice. Egg and qualifying-liquid exceptions remain global; roast is
  not a global exemption. Cross-references remain attached and unresolved.
- Preserve guide recommendation strength; recommended NOT represents should-not.
  The waste-handling passage does not itself identify a new binding legal rule.
- Accept LE for the first cooling milestone as an explicit threshold annotation
  decision, retain paired source units and keep both deadlines on one clock.
- Register function and receipt relations and the visibility/verification/context
  fields explicitly; do not silently expand the vocabulary at runtime.

## Per-case disposition

### ex2-document-osha-00

- Applied the prose request to all three clock origins; knowledge remains an obligation of the authorized employee.

### ex2-document-osha-01

- Kept the machine shutdown requirement and added a linked purpose claim. The submitted composite sentence was not a literal source quote.

### ex2-document-osha-02

- Accepted the all-devices quantifier and complete device scope. The isolation method uses the literal phrase physically located and operated.

### ex2-document-osha-03

- Registered function as a short relation; retained the requested complete safe/off positioning function.

### ex2-document-osha-04

- Accepted hazardous-energy quantification and the full before-work context.

### ex2-document-osha-05

- Separated employee absence from employer verification; preserved the source spelling Verfication and corrected employeeto. Contact purpose is explicit; this knowledge links to the quoted removal notice.

### ex2-document-fda-00

- Kept the two nested milestones, the shared cooling-start reference and LE comparisons. LE for the first endpoint is an explicit threshold interpretation adopted in this reconciliation, not just a formatting change.

### ex2-document-fda-01

- Carried forward the reviewer’s Accept decision without semantic edits.

### ex2-document-fda-02

- Attached the receipt reference to a separate mandatory receipt claim. Immediate placement remains mandatory after receipt; noncompliant receipt does not disable that obligation.

### ex2-document-fda-03

- Removed method-selection scope from the general criteria claim; retained it on the alternative methods claim.

### ex2-document-fda-04

- Retained literal cooling as the value of the equipment field because cooling EQUIPMENT is not contiguous source text. Kept the requested cooling-period timing and purpose scope; the protection reference remains on its exact condition.

### ex2-document-fda-05

- Egg and qualified-liquid exceptions apply to the general rule. The qualified roast temperature is an additional holding alternative, not an exemption from all hot/cold limits. The unresolved fragment now records unseen target provisions, not the reconciled local exception linkage.

### ex2-document-niosh-00

- Carried forward the reviewer’s Accept decision without semantic edits.

### ex2-document-niosh-01

- The enclosure, not the study author, receives the reduction property; attribution stays explicit. The added efficiency comparison is scoped to the described enclosure/local-exhaust strategies.

### ex2-document-niosh-02

- Preserved Their effectiveness literally and linked its effectiveness attribute to the quoted administrative-controls antecedent. Accepted the source-written limit-personnel-exposure action.

### ex2-document-niosh-03

- Filter handling now preserves the literal action. Compliance remains guide-recommended handling/disposal; this passage alone does not identify a specific binding legal obligation. The compliance relation is retained.

### ex2-document-niosh-04

- Accepted the complete waiting/ventilation/cool-down action with its before-cover-removal timing.

### ex2-document-niosh-05

- Accepted the proper-use prerequisite and until timing. Should not is an explicit recommended NOT expression, not a mandatory prohibition or negation hidden in object text.

### ex2-document-nasa-00

- Retained literal hot/cold side mentions with explicit Webb scope. Added both requested facts; the sunshield division is source-grounded context rather than an invented composite object phrase.

### ex2-document-nasa-01

- Accepted mount and actuator specificity. This system now explicitly points to a local subject binding supported by two exact antecedent quotes, not the synthesized mention or invalid role identifier in the submission.

### ex2-document-nasa-02

- Carried forward the reviewer’s Accept decision without semantic edits.

### ex2-document-nasa-03

- Accepted the complete light-routing and adjustment phrases, preserving the source wording dissects without silently correcting it.

### ex2-document-nasa-04

- Carried forward the reviewer’s Accept decision without semantic edits.

### ex2-document-nasa-05

- Carried forward the reviewer’s Accept decision without semantic edits.

### ex2-document-faa-00

- Carried forward the reviewer’s Accept decision without semantic edits.

### ex2-document-faa-01

- Carried forward the reviewer’s Accept decision without semantic edits.

### ex2-document-faa-02

- Carried forward the reviewer’s Accept decision without semantic edits.

### ex2-document-faa-03

- Registered visibility as an expression field and retained the minimum GE comparison.

### ex2-document-faa-04

- Accepted section scope, control-station context and the paired day/unlighted versus night/lighted clauses.

### ex2-document-faa-05

- Carried forward the reviewer’s Accept decision without semantic edits.

## Version and audit boundary

The v1 annotation/vocabulary/manifest bytes are preserved in archive/v1. The
human-edited Markdown is stored with a .md.txt suffix so it can be captured
verbatim without rewriting its original relative links. The reconciliation
receipt pins their hashes, original decisions and the current annotation hash.
Current plan/replay validates the receipt and original decisions. Current bundles
copy these records, and replay rejects changed audit evidence even when a run's
artifact checksums are recomputed. These checks establish consistency, not
cryptographic authorship or approval of every revised interpretation.

The current runner accepts protocol v2 only. The v1 archive is an input/review
record, not a claim of compatible executable v1 replay. No measured v1 run was
performed. Existing SPO corpora and published capstone evidence are untouched.
