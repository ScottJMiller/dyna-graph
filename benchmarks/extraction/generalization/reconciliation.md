# Corpus review reconciliation — revision 2

Status: **Feedback reconciled; final user acceptance pending.** The submitted
[review notes](reviews/review-notes-001.md) recommend acceptance with corrections.
They are preserved as feedback, not converted into a final approval or authority
to execute models. All 51 current inclusion/new-label decisions remain Pending.

The [machine receipt](reviews/reconciliation-001.json) records the ID alias,
hash definitions and case notes. [Draft 001](reviews/draft-001/) preserves the
original case file, manifest and rendered cards verbatim. The current manifest
pins the archive, submission and receipt. No original source text, scope,
canonical claim/unresolved annotation, accepted document label or control changed.

## Source hash versus task identity

The old source_sha256 was computed with the existing structural-record digest:

```text
SHA256(json.dumps(source, ensure_ascii=False, sort_keys=True,
                  separators=(',', ':'), allow_nan=False).encode('utf-8'))
```

The quotes/escapes in JSON explain all 33 mismatches with a raw-text SHA256.
Those old values were consistent with their implementation; the ambiguous field
name was the problem. They remain reproducible in the archived cards.

In revision 2, every card uses:

```text
source_sha256 = SHA256(source.encode('utf-8'))
```

No newline is appended, and no whitespace, Unicode or line-ending normalization
is applied. The manifest declares `sha256-utf8-exact-v1`.

Separately, task_sha256 is the structural digest of the public request object:

```json
{"message":"<exact source>","task_scope":null}
```

Canonical JSON uses the same UTF-8/ensure_ascii=False/sorted-key/compact-separator
rules above. Thus identical text under different task scopes has the same source
hash and different task hashes. The manifest declares
`sha256-canonical-source-scope-v1`.

There is **no inference cache or new runner in this stage**. This task hash alone
is not a future inference-cache key: that identity must also bind model/artifact,
runtime, effective prompt/template, schema/vocabulary, sampler and source context.
Sources in different document editions must not share trusted provenance merely
because their text or task hashes match.

## Case clarifications

| Case | Reconciliation |
| --- | --- |
| `gen-dev-unsupported-after-supported` | Renamed to `gen-dev-router-unsupported-tail`. Both assertions remain required and vocabulary-supported. Only the frozen router cannot handle the full passage. The old ID is retained as an explicit archive alias. |
| `gen-dev-clear-pronoun` | Confirmed: retain literal They and the binding to Operator Mina. The unchanged scorer checks bindings/antecedent ownership and normalizes local role names; it does not replace the subject with the antecedent. |
| `gen-dev-ambiguous-pronoun` | Conservative ambiguous/unresolved annotation retained. Submitted recommendation: Accept; final decision remains Pending. |
| `gen-dev-formatting-noise` | No claims/unresolved fragments retained. A validated empty result differs from an abstaining pipeline. |
| `gen-dev-unknown-material` | Unspecified material stays unresolved. |
| `gen-dev-unknown-proper-name` | Unknown Sensor remains a literal entity name, exposing the frozen blocklist's false abstention. No production gate is changed. |

## Evidence-span granularity

The span suggestion is valuable and deferred explicitly. Current claim evidence
remains passage-wide; binding and unresolved offsets retain their original
granularity. Tightening evidence alone would not make ownership errors a new
scoring dimension: the canonical semantic scorer excludes evidence offsets.

A later span-anchored experiment needs reviewed assertion/qualifier spans,
explicit attachment labels, a declared span/ownership metric and an alignment
policy for token versus Unicode offsets. Keep those diagnostics alongside
complete qualified-claim fidelity. Do not silently edit accepted document spans
or change historical semantic scoring to introduce that experiment.

## Verification

Use the updated [Phase 1 protocol](../../../docs/testing/generalization_stage1.md).
The offline corpus remains **51 cases, 9 routed, 42 abstained**, with no model
requests. Verification establishes consistency, not semantic completeness or
final annotation approval. No further phase or experiment has been executed.
