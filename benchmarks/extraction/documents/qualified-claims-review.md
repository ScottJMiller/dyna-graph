# Qualified-claim review: six worked examples

**Worked-example review: Accepted, revision 2, 2026-12-06.**

All six examples are accepted, including the condition-bound reference correction
in Example 1. This accepts the worked-example document only. The
[contract](../../../docs/development/qualified-claims.md) and
[acceptance scenarios](../../../docs/testing/qualified_claims_review.md) still await
review. No runtime implementation, executable annotation or model run is approved
by this status.

Read this first, then the [proposed contract](../../../docs/development/qualified-claims.md).
Each example links to an unchanged case in the [legacy SPO review](corpus-review.md)
and to a frozen selection in [sources/](sources/). Source editions, URLs, rights
and hashes remain in [sources.json](sources.json). No model outputs have been
consulted. Looking at source labels for design review does not authorize viewing
held-out model predictions or tuning to them.

Review questions: Is every important assertion represented? Are qualifiers bound
to the correct claim? Would the expected context answer the question without
silently overstating what the source establishes? These six examples teach the
contract and are not exhaustive gold annotations of all 30 passages. Unlisted
facts must not automatically become false positives in a later benchmark until
annotation completeness has been reviewed.

The five previously recorded **Accept** decisions remain unchanged. Example 1
is now **Accepted** following the requested reference-binding correction.
An accepted review decision does not mean a referenced passage has been resolved
or verified; that separate evidence status remains explicit.

## 1. FDA: conditional covering and required arrangement

Source case: [ex2-document-fda-04](corpus-review.md#ex2-document-fda-04).
Snapshot: [fda.txt](sources/fda.txt), characters [1450, 1862), §3-501.15(B).

Question: “What covering options does this provision allow during cooling?”

| Proposed unit | Required meaning |
| --- | --- |
| Context shared by the rules | Food containers with food being cooled, placed in cooling or cold holding equipment. |
| Arrangement rule | Arrangement must provide maximum heat transfer through the container walls. Preserve its purpose without claiming it has occurred. |
| Covering rule | The required choice is **ANY** of loosely covered, or **ALL** of uncovered and protected from overhead contamination. |
| Reference on the protection condition | Attach §3-305.11(A)(2) specifically to the overhead-contamination protection condition inside the uncovered branch, with relation `specified_by`. Preserve the target document/version and section, owner-node identity and resolution status. Target contents are not present in this excerpt. |
| Evidence | Link each rule to this passage and the FDA document/version; neither rule gets its own invented source title. |

Expected retrieval: a source-attributed explanation of both covering branches,
the shared cooling/equipment scope, protection requirement and external reference.
The reference must travel with the protection condition, not just with the
covering rule or the passage. Keep it unresolved until its target text has been
ingested and verified in the appropriate source edition. An unresolved reference
on the uncovered branch does not by itself invalidate the loosely covered
branch. We may describe the conditional option while explicitly reporting that
the referenced requirements have not been verified.
For a complete-procedure question, include arrangement too. For “may I uncover
it now?”, missing evidence of protection means applicability is unknown; do not
turn the source statement into a verified permission for the user's situation.

Reject: “containers may be uncovered” as an unconditional actionable answer;
requiring both loosely covered and uncovered simultaneously; treating the two
covering options as unrelated facts; leaving the reference unbound at claim
level; attaching it to the loosely covered branch or arrangement rule. Merely
shortening the predicate is not enough.

Resolved review comment: “I believe the `Covering rule` and the `External
reference` need to be tied together, or the `External reference` is unmoored.”
The binding is now narrower: it belongs to the protection condition in the
uncovered branch. Source evidence for that attachment is “uncovered if protected
from overhead contamination as specified under Subparagraph 3-305.11(A)(2).”

Review decision: **Accepted**, with this correction. Storage, retrieval and
pruning must retain the reference-to-condition attachment. Moving or dropping
that attachment fails structural fidelity even if the citation text survives.

## 2. FDA: two milestones, one cooling clock

Source case: [ex2-document-fda-00](corpus-review.md#ex2-document-fda-00).
Snapshot: [fda.txt](sources/fda.txt), characters [0, 216), §3-501.14(A).

Question: “What are the cooling milestones and their deadlines?”

| Proposed unit | Required meaning |
| --- | --- |
| Subject and kind | The source's cooked time/temperature-control-for-safety food; an obligation, not an observed cooling result. |
| Initial reference | Cooling from 57ºC (135ºF), with a single clock identified as cooling start. |
| Milestone 1 | Reach 21ºC (70ºF) within 2 hours of that start. Preserve the source's endpoint wording; do not add unrelated temperature limits. |
| Milestone 2 | Reach 5ºC (41ºF) or less within 6 hours **total** from the same start. |
| Grouping | Both milestones are required; the complete schedule is an **ALL** bundle. |
| Numeric evidence | Retain source-paired Celsius/Fahrenheit values, units and reference. These are source values, not model-performed conversions. |

Expected retrieval: both deadlines tied to the same origin when asked for the
complete cooling schedule. A narrow first-stage question may retrieve that
milestone with its clock, but it must not be described as the complete schedule.

Reject: six additional hours after milestone 1; a stored “6 hours” value with no
clock origin; pruning the first milestone and calling the second the entire rule.
The typed numeric representation must be reviewed carefully rather than guessing
how every source endpoint should become an inequality.

Decide the milestone serialization and grouping before
creating machine-readable qualified gold labels.

Review decision: **Accept**

## 3. OSHA: default removal responsibility and a guarded exception

Source case: [ex2-document-osha-05](corpus-review.md#ex2-document-osha-05).
Snapshot: [osha.txt](sources/osha.txt), characters [1848, 2953), §1910.147(e)(3).

Question: “What does this passage require when the applying employee cannot remove the device?”

| Proposed unit | Required meaning |
| --- | --- |
| Default | Removal is by the employee who applied the particular device. Bind employee, device and removal action consistently. |
| Exception context | The applying employee is unavailable to remove it. |
| Exception oversight | Removal is under employer direction, with the specified documented procedures/training in the energy control program and demonstrated equivalent safety. |
| Required safeguards | Verify the applying employee is not at the facility; make all reasonable contact efforts; ensure the employee has removal knowledge before resuming work. |
| Logical attachment | These safeguards qualify the exception; none is an independent replacement for the complete exception. |
| Temporal dependency | The knowledge requirement is **before resumption of work**. Do not invent a requirement to successfully contact the employee before removal when that is not what this passage says. |

Expected retrieval: the default plus the complete exception and safeguards, with
this source/version. This is a description of the cited provision, not a claim
that conditions have been satisfied for a particular removal.

Reject: “the employer may remove any lock”; inferring unavailable from absence
alone; treating an unsuccessful contact attempt as satisfying every safeguard;
changing the source spelling to conceal its provenance. The printed spelling
“Verfication” is preserved in the selection.

The initial contract may mark parts unresolved rather
than claim to encode or evaluate this entire procedure safely. Raw text and
explicit incompleteness must survive that outcome.

Review decision: **Accept**

## 4. NIOSH: reported recommendation, publisher and study attribution

Source case: [ex2-document-niosh-00](corpus-review.md#ex2-document-niosh-00).
Snapshot: [niosh.txt](sources/niosh.txt), characters [0, 1025), §4.4.

Question: “Which ventilation recommendation does this guide report, and whose is it?”

| Proposed unit | Required meaning |
| --- | --- |
| Publisher/evidence | CDC/NIOSH guide; keep its edition and exact passage. |
| Attributed study | Secondo et al. [2020], reported in the guide, based on three university makerspaces. Do not pretend the original study was independently ingested. |
| Modality | A reported **recommendation**, not a universally binding requirement. |
| Options | A minimum of six air changes per hour within the makerspace **and/or** a portable HEPA filter. Preserve inclusive **ANY**, not exclusive OR or mandatory ALL. |
| Separate finding | Viitanen et al. [2021] found three ACH insufficient for regular/long-time desktop printing; preserve attribution, negative finding and scope separately. |
| Other statements | Engineering-control descriptions and possible local-code requirements need separate coverage when fully annotating this passage. |

Expected retrieval: “The guide reports that Secondo et al. recommended …,” with
the alternatives and study context. The guide's publisher, cited study, extracting
model and real-world scope are different pieces of information.

Reject: “NIOSH mandates six ACH for all printers”; a claim that the original
Secondo paper has been verified; turning “some localities may” into an identified
binding local requirement. Do not assert that the recommendation's applicability
is limited exactly to three sites when the excerpt only describes the study basis.

Confirm how reported recommendations and uncertain
scope are represented before automatic scoring.

Review decision: **Accept**

## 5. NASA: a simple descriptive relationship still works

Source case: [ex2-document-nasa-01](corpus-review.md#ex2-document-nasa-01).
Snapshot: [nasa.txt](sources/nasa.txt), characters [445, 1005), Primary Mirror.

Question: “What are the mirror segments made of?”

| Proposed unit | Required meaning |
| --- | --- |
| Simple claim | Mirror segments → `made_of` → beryllium; kind description, modality asserted. |
| Provenance | NASA component-description passage, not an uncited free-floating fact. |
| Additional passage content | Eighteen segments acting as one 6.5-meter mirror, mounts, actuators, degrees of freedom and curvature control require separate reviewed coverage for a full extraction test. |
| Context binding | Do not attach the assembled mirror diameter to each segment, or silently merge mirrors from different instruments. |

Expected retrieval: the simple material relationship plus its citation. No
artificial condition tree is needed for this material claim. Descriptive evidence
is still a source assertion, not an independent verification of the entire page.

Reject: assigning the complete-mirror diameter to each segment; deleting source
identity because the extracted fact looks obvious or could be memorized.

Confirm this remains lightweight for uncomplicated facts.

Review decision: **Accept**

## 6. FAA: alternative altitude limits with different references

Source case: [ex2-document-faa-02](corpus-review.md#ex2-document-faa-02).
Snapshot: [faa.txt](sources/faa.txt), characters [320, 599), §107.51(b).

Question: “How does this edition describe the ground-level limit and structure exception?”

The complete altitude constraint is an inclusive **ANY** of:

| Branch | Required conditions |
| --- | --- |
| Ordinary branch | Altitude no higher than 400 feet above ground level. |
| Structure branch | **ALL** of within a 400-foot radius of a structure, and no higher than 400 feet above that structure's immediate uppermost limit. Bind both references to the same structure. |

Use a rule with a short property such as `altitude` and a typed constraint tree.
Do not flatten it into a single unqualified altitude value. Preserve feet, radius,
reference surfaces and the inclusive boundaries. The source describes an operating
constraint; it does not establish that a particular flight meets other requirements.

Expected retrieval: both branches with this 2025 source edition, not a statement
about today's full legal authorization. Unknown distance/reference elevation
prevents a definite applicability judgment for the structure branch; an unknown
branch is not automatically true. A positively established ordinary branch is
not defeated merely because the other branch is unknown.

Reject: applying 400 feet above ground unconditionally; accepting only one
structure condition; exchanging ground and structure references; concluding
that any proximity to a structure permits any altitude.

Review ANY/ALL evaluation and reference binding before
accepting automatic whole-claim fidelity tests.

Review decision: **Accept**

## Decisions requested before implementation

| Decision | Proposed answer |
| --- | --- |
| Preserve the old SPO track? | Yes, unchanged and explicitly labeled as a diagnostic baseline. |
| Make source links first-class? | Yes, on claims, with multiple evidence supports and trusted ingestion metadata. |
| Encode modality and conditions outside predicate names? | Yes; short reviewed vocabulary plus typed qualifications. |
| Evaluate every complex rule immediately? | No; begin with faithful retrieval and explicit unresolved cases. |
| Protect qualifications during retrieval/pruning? | Yes; complete claim units and declared dependencies. |
| Relabel all 30 cases now? | No; approve this contract, then create a separately versioned full annotation set and validator. |
| Treat current manual meaning prompts as scored? | No. Implement and verify the new component/whole-claim metrics first; retain human adjudication for ambiguous cases. |

The six worked examples are accepted. Continue with the contract and acceptance
scenario documents before freezing executable annotations. Reference-resolution
status remains distinct from review acceptance. Implementation and any measured
baseline run remain separate authorized steps.
