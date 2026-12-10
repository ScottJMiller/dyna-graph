# Broader extraction development corpus

Status: **Accepted, revision 2.** This is Step 1 of the revised
investigation order: broaden sources before selecting an encoder, changing the
backend or adding specialized extractors. No model inference is implemented or
authorized by this corpus check.

Review feedback was reconciled in [revision 2](reconciliation.md) and explicitly accepted.
The [acceptance receipt](reviews/approval-001.json) binds the reconciled bytes.
Draft status flags and review cards remain historical records; the receipt records
the final decision without rewriting them. Approval covers the next screen
implementation; native execution requires its own review.
Start with [corpus-review.md](corpus-review.md). The new source/label records are
in [cases.jsonl](cases.jsonl); [manifest.json](manifest.json) pins their bytes and
the existing control/document dependencies. Source-grounding checks do not prove
that an annotation is complete or semantically correct.

## Contents

| Stratum | Cases | Purpose |
| --- | ---: | --- |
| New supported templates | 6 | Baseline coverage with different identifiers, ownership, signed decimals and mixed assertions. |
| New paraphrases | 6 | Same or related assertions outside the frozen router's literal sentence grammar. |
| New qualifications | 10 | Conditions, exceptions, ALL/ANY, descriptive negation, lower bounds, timing, pronoun binding and shared/distinct ownership. |
| New robustness cases | 8 | Missing values versus named entities, ambiguity, unmapped quantities, punctuation-only input, incomplete extraction and task scope. |
| Original microtask anchors | 3 | Unchanged bridge to the measured three-passage study; not new observations. |
| Existing document development excerpts | 18 | Six each from OSHA, FDA and NIOSH, retaining their accepted qualified labels and original provenance. |
| **Total development passages** | **51** | Correlated development material, not 51 independent workload replications. |

Document sources are referenced through the existing checked snapshots and
accepted annotation version; they are not downloaded or relabeled. The loader
checks document identity, edition, snapshot hash, section and original offsets.
Claim evidence offsets remain local to each displayed passage. Provenance belongs
to the controller; it does not become an assertion generated from the excerpt.
Historical regulatory/health text is an extraction fixture, not current guidance.

The existing NASA/FAA held-out sources and capability confirmation families are
excluded from the returned dataset and review cards. The inherited document
verifier checks its complete archive internally, but no held-out predictions or
new human review of held-out passages occurs here. A genuinely new held-out
evaluation must be designed and frozen separately after the approach stabilizes.
These reused development excerpts have already been available during development.

## Frozen controls and the coverage question

Keep the measured **Llama 3.2 1B Q4_K_M / bundled_examples** configuration:
same artifact digest, Ollama version, native framing, sampler, 8192 context,
four worker threads, 128 output tokens per requested fact and one shared
60-second passage deadline. Pins are recorded in the manifest. This metadata is
a recorded baseline, not a claim about what is currently installed on a machine.
The original microtask protocol/runner, prompts, router and deterministic parser
are unchanged. No new inference adapter is included in this step.

The offline parser/coverage check currently routes **9/51** passages and abstains
on **42/51**. All nine routed passages match the draft canonical labels. This is
not model performance or a validated accuracy estimate. The routed nine are the
six new supported-template cases plus the original three anchors. Showing only
their correctness would hide the much larger uncovered workload.

Most importantly, the frozen Llama pipeline never calls its model for sources
that this router rejects. Therefore this corpus alone cannot show whether Llama
1B could extract those sources under different instructions. A future broader
candidate must be evaluated as a different pipeline, with its changed routing,
representation and reconstruction responsibility declared. Do not manufacture
oracle task boundaries or test only passages admitted by the new method.

Examples of diagnostic distinctions:

- A material placeholder `Unknown` is unresolved; `Unknown Sensor` is a stipulated
  literal equipment identifier. The frozen global blocklist falsely abstains on
  the latter. This corpus exposes that behavior without changing production policy.
- An active-state condition can belong only to the temperature sentence, or to
  both coordinated rules. Those are different required meanings.
- A pronoun with a supported antecedent needs an explicit binding. A genuinely
  ambiguous antecedent remains unresolved; the draft ambiguity example needs
  particular human scrutiny.
- `kPa` and pressure are unmapped under the frozen controlled vocabulary. This
  is a representational limit, not a statement that pressure cannot be extracted.
- Punctuation-only input has no required claims. The unchanged scorer still
  refuses to award success to a pipeline that merely abstains without delivering
  a validated result.

Equivalent-meaning groups connect selected paraphrases to their template
counterparts. Canonical labels retain literal source fields and evidence; there
is no fuzzy scoring, qualifier relaxation or new synonym normalization.

## Review and next gate

For each review card, verify all required facts, their ownership and unresolved
fragments. Meaning checks are manual review prompts, **not separate scored
answers**. The complete claims and unresolved fragments are scored by the existing
canonical scorer. Change the decision to `Accept` or `Revise`, adding notes or
corrected JSON as needed. Existing document-label acceptance is preserved; the
new decision concerns inclusion and any proposed interpretation change.

Review notes may be edited without changing the data checksum. Label changes
must be reconciled into cases.jsonl and a new manifest hash before measurement.
Passing verification, editing a decision or recomputing a hash does not silently
mark the corpus accepted. There is no --execute or held-out execution switch.

Run the [verification protocol](../../../docs/testing/generalization_stage1.md).
After review, separately approve the next experiment implementation/execution.
Encoder tests, llama.cpp, new extraction models and graph-memory integration are
outside this corpus step. Accuracy first, speed second, size third still governs.

## Provenance identities after review

Revision 2 uses source_sha256 for SHA256 of the exact source UTF-8 bytes, with no
appended newline or normalization. The prior cards hashed a JSON-encoded source
string; those values are preserved and explained in the draft-001 archive.
task_sha256 separately hashes canonical JSON containing message and task_scope.
The same source under different scopes therefore keeps its source identity but
has distinct task identities. Neither hash alone is a complete inference-cache
key; model/runtime, prompt, schema/vocabulary, sampler and source context must
also be part of any future cache identity. No cache or inference runner was added.

The mixed easy/complex card is now gen-dev-router-unsupported-tail. Unsupported
refers to the frozen router, not the vocabulary: both canonical claims are still
required. Pronoun binding, ambiguous/unresolved, noise and proper-name annotations
are unchanged. Passage-wide claim evidence remains unchanged pending a separate
span/ownership metric; canonical semantic scoring does not compare offsets.

The next implementation is the [Phase 2 encoder screen](../encoder/README.md).
