# Qualified-claim extraction v2 — reconciled annotations

Stage 2 now implements a separate candidate contract, source-grounding validator,
model-independent extractor callback, 30-passage draft annotation set and gated
benchmark/replay runner. It does not integrate claims into the application graph,
resolve referenced passages, admit facts, retrieve memory or prune claims.
No measured qualified baseline has run. Phase 2 and the reconciled annotations
were accepted on 2026-12-07; the [approval record](reviews/approval-2026-12-07.json)
closes that review. Stage 3 application ingestion is documented in its
[protocol](../../../docs/testing/qualified_claims_stage3.md), separate from this
extraction-only benchmark.

Start with the [reconciled annotation review](corpus-review.md) and
[reconciliation decisions](reconciliation.md), then the
[contract](../../../docs/development/qualified-claims.md) and
[verification protocol](../../../docs/testing/qualified_claims_stage2.md).
The 240 controlled SPO cases and 30 document SPO cases stay byte-for-byte unchanged.
This format has its own manifest, vocabulary, acknowledgment and output directories.

## Review and version boundary

The original human submission is preserved verbatim in
[reviews/2026-12-07-submitted.md.txt](reviews/2026-12-07-submitted.md.txt), with
21 Revise and nine Accept decisions and 36 proposed JSON blocks. The v1 inputs
are [archived](archive/v1/README.md). The receipt pins those bytes and original
decisions to the current v2 annotation hash. The nine accepted cases are carried
forward without semantic changes. The user subsequently confirmed all reconciled
cases. These counts and frozen machine review_status fields record the submitted
review/reconciliation, not the later approval; the separate approval pins that
accepted version.
The current runner intentionally requires v2; the archive is not compatible
execution/replay tooling or a measured experiment. Existing SPO sources and
publication evidence are unchanged.

## Implemented contract

[src/models/claims.py](../../../src/models/claims.py) defines strict candidates:

- Description/observation versus rule; explicit modality and descriptive polarity.
- Source-grounded subject and typed text/entity/quantity values. Quantities retain
  source text, amount, unit and measurement reference; amount/unit pairs are checked
  together, not merely found somewhere in the passage.
- ALL/ANY/NOT trees and EQ/NE/LE/GE atoms, with local role bindings, timing,
  prerequisites, exceptions, attribution and unknown applicability fields.
- References on their exact claim/expression owner. Model output cannot supply
  node IDs, document identities, trusted targets, resolution decisions or admission.
- Subject/value coreference uses source-written mentions plus subject_binding or
  text/entity value.binding. Referenced roles need exact antecedent quotes/spans
  inside claim evidence. subject_attribute identifies a literal property within
  the subject (for example, effectiveness of the bound controls). These links are
  explicit interpretations, not automatically verified linguistic equivalence.
- Explicit unresolved fragments. Unknown vocabulary stays visible and unresolved;
  the validator does not silently expand the registry or filter such candidates out
  of scoring. Structural validation is not semantic verification or admission.

Limits: 2,000 source characters, 65,536 response characters, 48 JSON nesting levels,
16 claims and 16 unresolved fragments, eight expression-child levels and 128
expression nodes per claim, 16 children per group and eight evidence spans per claim.
The parser accepts complete JSON only; no clipping, guessed fields, fuzzy repairs
or recovery of a supposedly usable prefix from truncated output.

[claim_parser.py](../../../src/extraction/claim_parser.py) assigns local node IDs
and attaches source context after validating candidate evidence. A reference's
text and its owner survive that step. Target identity is unknown by default;
this benchmark adapter supplies reviewed same-document namespace prefixes for
FDA, OSHA and FAA. A matching namespace binds the source edition but never
resolves a passage or proves its contents. External/unrecognized targets retain
null identity. All target passages remain null and resolution stays unresolved.

[claim_extractor.py](../../../src/extraction/claim_extractor.py) takes an injected
async `generate(prompt, system)` function. The public schema/vocabulary and source
text go to inference; gold answers, case IDs, document registry and expected counts
do not. At most one correction is allowed. Invalid, truncated and repetition-abort
responses retain their attempts/costs; fatal interruption retains prior attempts.
There is no general rule-applicability evaluator in this step: missing/conflicting
world facts are not converted into verified permission. Rules are represented,
not executed. The accepted unknown/conflict behavior remains a later applicability
policy requirement.

The illustrative enriched JSON in the design document is not the raw wire schema.
Executable candidate fields are defined by Pydantic and the full explicit JSON in
`annotations.jsonl`; the readable review omits empty defaults. Evidence spans are
validated mechanically; annotation completeness and semantic support need human
review. Atoms may bind `binding` to a name in the claim's source-grounded `bindings`.
Source-written temporal origins are literal strings; this version does not infer
calendar validity, time-zone conversion or a general event ontology.

## Draft coverage and scoring

The [manifest](manifest.json) pins annotations, vocabulary and the unchanged source
corpus/manifest. The source registry and its five snapshots are validated by the
existing document loader. There are **99 reconciled claims and three unresolved
fragments** across all 30 passages. Development remains 18 cases from OSHA/FDA/NIOSH;
held-out remains 12 from NASA/FAA. New gold labels remain draft until reviewed.
The holding passage retains an unresolved flag for unseen referenced provisions;
its local roast, egg and liquid exception relationships are now explicitly
reconciled. A qualified roast is an alternative within the temperature choice,
not a global exemption. Immediate egg placement is independent of compliant
receipt; both are required. Should-not is represented as recommended NOT. Paired source temperatures
are retained without model-performed unit conversion.

Complete-claim precision/recall/F1 uses canonical structural multiset agreement.
Case/whitespace, commutative ALL/ANY order and consistent renaming/reordering
of local binding keys and supporting-quote order are normalized. Referent text and antecedent ownership
remain part of identity; keys alone are not model-specific accuracy targets. Conditions,
negation, role bindings, time origins, units and reference ownership remain part
of identity. No arbitrary aliases, logical simplification or unit conversion is
performed. Evidence offsets are validated separately and are not semantic identity.

Component counts are diagnostic. Their anchors are subject/relation; component
agreement can occur across different claims without correct linkage. Complete-claim
fidelity is decisive. Explicit-unresolved matches use source text and reason;
free-form explanation wording is not an accuracy target. A failed extraction
cannot pass an empty/negative case. Per-document summaries keep correlated source
passages visible. These numbers are not full semantic correctness, downstream
answer quality, current legal applicability or independent workload replications.

## Offline plans and tests

From the repository root, using the existing environment:

```bash
python3 -m benchmarks.extraction.qualified_runner
python3 -m benchmarks.extraction.qualified_runner --split heldout
python3 -m pytest tests/test_qualified_claims.py -q
```

Expected: plan-only development **18 cases**, held-out **12 cases**, and **86 passed**.
No private settings, source downloads or real model calls occur during these checks.
Synthetic perfect-output fixtures test the scorer, not extraction quality.

## Current optional Ollama adapter

The extractor contract is independent of models and nodes. The optional benchmark
adapter currently selects the configured Node 2 Ollama worker; generalized
scheduling/hardware discovery is future work. A new bounded `generate_structured`
method uses 8,192 context tokens and at most 2,048 output tokens, temperature zero,
no fallback and the existing worker-thread setting. Legacy `generate_json` keeps
its 2,048-context/1,024-output maximum and prior behavior.

The new adapter checks complete prompt/system UTF-8 length plus reserved output
and 128 framing bytes before requesting inference. This conservative byte-BPE
assumption is for the current control family, not a tokenizer-independent proof.
All current sources including correction text pass that check. Other tokenizer
families require a validated adapter. It refuses an oversized request rather than
silently truncating a source. The larger context/output budget costs memory/time;
worker/model RAM is unmeasured and suitability/speed are not established. A qualified
run and the legacy SPO run differ in format, prompt and budget and must not be
presented as a controlled format-only efficiency comparison.

## Later explicitly authorized measurement

Finish offline verification, review all new annotations and separately approve
execution. These commands are **not** ordinary verification:

```bash
python3 -m benchmarks.extraction.qualified_runner --execute \
  --reviewed-annotations-sha256 1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44 \
  --output data/experiments/extraction-v2/qualified-dev-001
python3 -m benchmarks.extraction.qualified_runner \
  --analyze data/experiments/extraction-v2/qualified-dev-001
```

A held-out run additionally needs `--split heldout --allow-heldout`, its own fresh
output directory and a separate evaluation decision. Acknowledgment identifies
reviewed bytes; it does not prove human review. Do not edit frozen labels after
seeing held-out outputs. No real run has been performed by this implementation.

Bundles also retain the exact submitted review, v1 inputs and reconciliation
receipt, verified against current frozen records during replay. They retain raw
attempts, validated/enriched candidates, unresolved issues,
source snapshots, registry, labels, vocabulary, public system prompt, model digest,
server/configuration identity, source-code hashes and complete per-attempt costs.
Analysis replays raw responses, validates source/label fingerprints and compares
the entire score/summary. Checksums check consistency, not authorship. Failed or
cancelled runs remain partial and cannot be analyzed as successful experiments.
Missing token counters propagate null totals and expose coverage. Latency includes
validation/correction; first-request residency is unknown and no warmup is assumed.
RSS samples cover coordinator Python only, not peak or worker/model memory.

## Qualified memory integration

Stage 3 ingestion was accepted on 2026-12-07. Stage 4 now supplies complete-claim
context, declared dependencies and guarded pruning/recovery as opt-in library
APIs; see its [verification protocol](../../../docs/testing/qualified_claims_stage4.md).
This benchmark remains extraction-only. No labels, source snapshots or published
results were changed, and no model run is authorized by these implementation
approvals. Source-backed assertions are not automatically established truth.

## Multi-model comparison

Stage 4 was accepted on 2026-12-07. The new
[Stage 5 comparison](../../../docs/testing/qualified_claims_stage5.md) reuses this
runner's unchanged source-only prompts, structural scoring and raw-response
replay for small instruction models. Native template/digest auditing, repeated
blocks and held-out freeze sit in separate benchmark modules. Model preparation
and execution remain separately gated. No annotations or measured results changed.
