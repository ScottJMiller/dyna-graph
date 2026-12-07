# Draft extraction annotation guide

Review [all cases](corpus-review.md) before model-driven execution. The frozen
JSONL is the machine-readable source of truth; the readable sheet shows each
source, desired triples, explicit exclusions, evidence quotes and rationales.
The companion manifest declares the exact SHA-256 and family-separated split.
Current status is **draft-awaiting-label-review**, not a validated research corpus.

## Review direction

These labels describe the current SPO diagnostic baseline. The
[qualified-claim proposal](../../docs/development/qualified-claims.md) and
[worked examples](documents/qualified-claims-review.md) define the next design
review. Approve that contract before relabeling the full document track for a
new representation. The [qualified track](qualified/README.md) now provides
separate executable candidate validation and structural component/whole-claim
metrics; its 30-case draft review is still pending. Existing SPO manual meaning
checks remain unscored and its corpus is unchanged.

## Label policy

A required fact is a supported affirmative assertion in the source. Preserve
entity identity, predicate direction, multiple facts and meaningful object
qualifiers. Questions, conditional possibilities, negations, withdrawn claims and
illustrative unobserved examples do not establish affirmative facts. For update
messages, label the expressly current value; this tests reading one message, not
recovery or reconciliation across a stored history.

An explicit forbidden fact represents a tempting but unsupported candidate.
All other extra predictions still count as false positives, even if they are not
listed in `forbidden`. Placeholders such as `uses Unknown` are marked undesirable
when their context says the real value is unspecified or when they contaminate
an otherwise supported agent answer. Products whose actual names contain
“Unknown” remain legitimate. This is a desired supported-fact policy, not a claim
that every quoted assertion should be copied. Review these distinctions carefully:
endpoint grounding alone cannot establish assertion validity or source authority.
Stage 2 measures the current extractor's output; it installs no rejection policy.

Each label has an exact source quote and zero-based `[start, end)` Unicode
character offsets. Subject and object must occur within that quote. An exclusion
quote supplies evidence for why the affirmative candidate is disallowed, not
evidence that it is true. Mechanical validation cannot establish semantic truth:
check every fact, exclusion and rationale against the full source manually.

Matching ignores case and repeated whitespace, with only explicit per-label
alternatives (currently `runs_on` / `runs on`). It does not use fuzzy similarity,
a judge model, inferred relations or confidence scores. A semantically reasonable
unlisted paraphrase can therefore be scored wrong. Review predicate labels and
alternatives before measurement; report this limit rather than adding aliases
in response to held-out failures.

## Review procedure and limits

1. Check every source and label in the review sheet, including negative cases,
   extra facts, roles, qualifiers, names and exact evidence offsets.
2. Resolve ambiguous desired assertions before evaluation. Document revisions,
   regenerate the JSONL hash and matching manifest/review sheet together, then
   rerun offline validation. Changes to a frozen corpus require a new version;
   do not overwrite the labels attached to completed measurements.
3. Review labels in both splits without using held-out model predictions to tune
   prompts, aliases or policies. The acknowledgment flag records which label
   bytes were approved; the review status remains draft in this initial artifact.
4. Use development outputs for iteration. Declare quality/speed gates and the
   chosen configuration before the separately opted-in held-out run.

There are 30 authored synthetic template families, each expanded into eight
lexical variants: 20 families/160 cases development and 10 families/80 cases
held out. Family membership never crosses the split. This reduces direct template
leakage but does not provide naturalistic external validation or independent
replications. Do not treat 240 related cases as 240 independent trials or infer
confidence intervals that assume independence. The source-origin field distinguishes
observations and agent output for analysis; it is not sent as an authority signal.

This first corpus supplies controlled coverage of direct and multiple facts,
identity, negation, uncertainty, updates, exclusions, placeholders, names and
longer inputs within the existing 2,000-character input limit. It does not measure
full-length documents, every domain or predicate, durable source retention,
admission safety, temporal recovery, downstream accuracy or distributed memory.
The separate [document track](documents/README.md) now provides 30 source-derived
passages from five public documents; its [review sheet](documents/corpus-review.md)
and source registry remain distinct from this controlled corpus. Review their
conditions, attribution and representation limits manually. These selected public
passages do not establish general extraction quality. No model comparisons have
been run yet.
