# Three native extraction pipelines — 2026-12-10

All three candidates completed the frozen 51-source schedule and passed native
evidence replay. Their deployment-contract scores and deadline failures are shown
below. None is promoted to production by this experiment. The main question is
whether each configured pipeline delivers complete qualified claims on the
constrained worker, rather than whether it can produce valid JSON.

The [Phase 4 protocol](../testing/specialist_extraction.md) fixes the models,
native input formats, template, sampler settings, corpus, resource policy and
scoring. The dedicated Intel N150 worker had four CPU threads and an 8 GiB VM
allocation. Measured execution ran 2026-12-10 18:17:35–2026-12-10 20:26:58
America/New_York. All three used the same installed bundled llama-server and Q8_0
weights, serially. There were 153 case predictions, six native smoke predictions
and three warmups. No inference cloud, production graph write, fallback, repair,
prediction retry, source truncation or held-out evaluation was involved.

## Complete claims and delivery

| Candidate | Native smokes exact | Whole passages exact | Claim TP / FP / FN | Valid returned cases | Rejected returned cases | Deadline failures |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| NuExtract tiny | 1/2 | 0/51 | 0 / 30 / 100 | 25 | 16 | 10 |
| NuExtract smol | 2/2 | 0/51 | 0 / 0 / 100 | 0 | 0 | 51 |
| Qwen3 1.7B | 2/2 | 0/51 | 4 / 4 / 96 | 8 | 2 | 41 |

All 51 passages, 100 required claims and six required unresolved fragments remain
in each candidate's denominator. `Valid` means the structural/evidence checks
passed, not that the assembled claim is semantically correct. TP/FP/FN use the
unchanged strict canonical annotations, including indispensable qualifications.
A timeout is an undelivered result, not an observed incorrect completed answer.
Smol's all-timeout cell therefore cannot estimate its unconstrained semantic
accuracy or claim precision. Completed cells account for all opportunities and
verified cleanup; completion does not mean successful extraction.

- NuExtract tiny: 1/6 required unresolved fragments matched; 28 extra fragments.
- NuExtract smol: 0/6 required unresolved fragments matched; 0 extra fragments.
- Qwen3 1.7B: 1/6 required unresolved fragments matched; 7 extra fragments.

| Source stratum | Tiny exact; deadlines | Smol exact; deadlines | Qwen exact; deadlines |
| --- | --- | --- | --- |
| documents_fda | 0/6; 1 deadlines | 0/6; 6 deadlines | 0/6; 6 deadlines |
| documents_niosh | 0/6; 4 deadlines | 0/6; 6 deadlines | 0/6; 6 deadlines |
| documents_osha | 0/6; 4 deadlines | 0/6; 6 deadlines | 0/6; 6 deadlines |
| original_anchors | 0/3; 0 deadlines | 0/3; 3 deadlines | 0/3; 3 deadlines |
| paraphrases | 0/6; 0 deadlines | 0/6; 6 deadlines | 0/6; 2 deadlines |
| qualifications | 0/10; 0 deadlines | 0/10; 10 deadlines | 0/10; 9 deadlines |
| robustness | 0/8; 1 deadlines | 0/8; 8 deadlines | 0/8; 4 deadlines |
| supported_templates | 0/6; 0 deadlines | 0/6; 6 deadlines | 0/6; 5 deadlines |

Tiny's simple material output demonstrates a concrete interface failure: it
correctly names `Module Alder` and selects `made_of`, but puts the entire
`Module Alder is made of steel.` sentence in the object value, rather than
`steel`. It also proposes an unnecessary unresolved fragment for that clear
sentence. A prohibition becomes a descriptive `contains` relation in another
returned output. These include substantive predicate/value errors, not just
string-boundary disagreements. Sixteen tiny outputs failed existing evidence
validation, including quotations absent from the original source. No output was
repaired to recover facts from expected annotations.

Strict canonical differences are not automatically hallucinations: an alternative
source-written phrase may fail an exact annotation convention. Preserve the raw
outputs when reviewing those cases. Conversely, exact source quotation does not
establish that a relation, modality or qualification follows from those words.
The validation boundary still needs semantic safeguards before memory admission.

Qwen recovered **four correct canonical claims**: three material paraphrases and
one material claim whose legitimate subject is `Unknown Sensor`. All four had
the complete required claim set, but also an unnecessary unresolved record such
as “No additional information provided.” Those extra records make the strict
whole-passage score zero. Thus zero exact passages does not mean zero facts
were recovered. Across all required claims, Qwen's recall was 4%; four other
returned claims failed canonical matching, giving 50% strict claim precision.

Some of those errors are serious: Qwen turns explicitly negated `contains` and
`made_of` statements into positive claims, and proposes `Unknown` as a material
while also declaring the source unresolved. This experiment runs the structural
candidate validator, not the separate durable write-admission policy; no such
candidate was written into the graph here. Passing that validator must not be
reported as passing admission or semantic verification.

There is also a setup limitation worth addressing before another model sweep:
the blank template includes an unresolved-entry shape and many optional fields.
Qwen repeatedly fills an unresolved entry for information absent from the schema,
even when the actual source assertion is complete. That pattern is consistent
with template influence, but this run has no template ablation to establish its
cause. The correct facts remain counted, the primary exact score remains unchanged,
and this behavior should be tested rather than silently cleaned up after scoring.

## Native smoke checks

| Candidate | Single component/material record | Two correctly paired records |
| --- | --- | --- |
| NuExtract tiny | fail (2.173 s) | pass (3.742 s) |
| NuExtract smol | pass (11.118 s) | pass (16.700 s) |
| Qwen3 1.7B | pass (10.861 s) | pass (15.449 s) |

Tiny's single-record answer assigns `brass` to both name and material. Its two
records are paired correctly. Smol passes both native checks, showing that its
model and native extraction path function on those tasks despite failure to
deliver the full contract within the deadline. These are two small, frozen
integration checks, not a representative benchmark of native domain-specific
slot filling. No candidate was excluded for failing a semantic smoke check.

## Cost and hardware observations

| Candidate | Mean all-attempt wall (s) | Median all-attempt wall (s) | Mean returned-only wall (s) | Returned cases | Sampled request-time peak RSS (GiB) |
| --- | ---: | ---: | ---: | ---: | ---: |
| NuExtract tiny | 30.673 | 23.613 | 23.481 | 41 | 1.007 |
| NuExtract smol | 60.253 | 60.241 | — | 0 | 3.731 |
| Qwen3 1.7B | 59.536 | 60.246 | 56.388 | 10 | 3.303 |

All-attempt timing retains failed requests. The 60-second deadline includes
original/native token auditing and generation; cancellation and verified recovery
can add a small amount beyond it. Returned-only time has no value for smol because
none of its full-contract requests returned. Worker-local times exclude LAN,
queues, controller replay/scoring and durable graph admission. RSS is sampled,
not an enforced memory quota or total host usage.

The preserved smol server log reports roughly 3.3–3.5 generated tokens/s on its
completed smoke tasks, with prompt ingestion roughly 15–19 tokens/s. These are
specific native timing observations, not a measured rate for every canceled
qualified request. Deadline-censored responses provide no full generated text or
complete native timing counters; prefixes are not reconstructed from logs or
scored as delivered facts.

All cell readiness records used the same 8192-byte idle swap baseline. The monitor
stopped on any subsequent swap-in/out traffic, excessive growth, memory pressure
or failed idle recovery; none stopped these cells. Initial token-only preflight
had rejected those idle pages before any model load/prediction. Its evidence is
preserved, along with the revised pre-measurement policy. All 53 actual prompts
per model passed original/native token parity before measurement, and Qwen's
nonthinking frame matched the pinned publisher template. No new runtime or tensor
library was installed; exact artifacts and existing environment identity remain
in the private lock and snapshots.

## Interpretation limits

This is a test of **direct qualified-claim deployment under the frozen limits**.
Native input framing is verified, but the shared output schema still requires
canonical categories, typed quantities, logical structure and qualifier ownership.
NuExtract is trained for literal extraction; those extra classifications are not
established merely by using its native text/template prefix. Its ordinary empty
slot behavior and the canonical schema's nonempty/typed fields are also different
contracts. This experiment does not establish the best native slot-filling
performance of either NuExtract checkpoint, and should not be used to discard it
for every possible worker role.

Qwen receives the existing explicit instructions and its native nonthinking
sampling profile; NuExtract receives its native blank template and deterministic
sampling. The same output validator and semantic labels apply, but these are
configured-pipeline comparisons, not isolated weight or architecture effects.
They also differ from the earlier Llama baseline in prompts/template and sampling,
so cross-phase differences cannot be attributed solely to model identity.

Only Q8_0, one seed, one fixed order, 8192 context and the declared output/deadline
limits were measured. Q4 quantization, compact output grammars, different context
sizes and model-specific template improvements remain untested. Memory fit alone
does not establish useful response time. Nor do these results establish an
end-to-end memory throughput gain or the maximum capability of the hardware.
All sources are accepted development data already used for diagnostics; there
is no independent generalization or statistical superiority claim.

## Recommended next decision

Do not promote a model merely because it returns more JSON or wins a smoke test.
Before expanding the model list, review the boundary between native extraction
and canonical memory claims. A useful next experiment would test short,
semantically named native fields with explicit ownership and source quotations,
then measure the cost and accuracy of compiling those into complete qualified
claims on the coordinator. Preserve conditions/exceptions verbatim when they
cannot yet be compiled; never silently turn a partial literal record into an
unqualified executable fact.

That comparison should include the coordinator alone and account for its extra
reasoning/validation work, deadline-qualified complete delivery, queueing and fact
freshness. Compact output or a smaller quantization is worth testing only with
quality measured alongside latency. This report proposes that follow-up; it does
not implement another phase or assume that coordinator reconstruction is free.

## Evidence, replay and verification

Progress log: `.verification/specialists-stage4-20261210-001.log`.
Private bundle: `.verification/specialists-stage4-20261210-001/`.
The corrected frozen export is `controller-002`; source snapshots and archived
worker packages retain the measured implementation. Each cell's `cases.jsonl`
and `smokes.jsonl` connect the exact request with its raw result. `native.jsonl`
retains HTTP payloads/replies/errors. Final manifests bind them to source hashes,
weights, tokenizers, engine identity and the unchanged controller request bundle.
Worker identities and deployment paths stay private.

Case-journal SHA256 values:

```text
01-nuextract15-tiny: ab0171cb8e09a3477606cf7d136bcc8e0c655c7ba99744f501da8b65e78c18b5
02-nuextract15-smol: de5ec5a2e3e4d80bee9cba1f2320b1912970e287614945c9e049a8721fb5dcf9
03-qwen3-17b: a618ed2a6c6ddbcec573294f124cb530fa2e4cf8ef72056f98b26997d0995677
```

From the checkout root:

```bash
source .venv/bin/activate
python3 -m pytest -q tests/test_specialist_extraction.py tests/test_backend_comparison.py tests/test_extraction_generalization.py
python3 docs/testing/verify_refactor_baseline.py
python3 -m pip check
git diff --check
specialist_study=.verification/specialists-stage4-20261210-001
python3 -m benchmarks.extraction.specialist_runner --analyze "$specialist_study/01-nuextract15-tiny" --bundle "$specialist_study/controller-002"
python3 -m benchmarks.extraction.specialist_runner --analyze "$specialist_study/02-nuextract15-smol" --bundle "$specialist_study/controller-002"
python3 -m benchmarks.extraction.specialist_runner --analyze "$specialist_study/03-qwen3-17b" --bundle "$specialist_study/controller-002"
```

Expected native replay:

```text
SPECIALIST REPLAY: nuextract15-tiny 0/51 exact; 1/2 native smokes; complete
SPECIALIST REPLAY: nuextract15-smol 0/51 exact; 2/2 native smokes; complete
SPECIALIST REPLAY: qwen3-17b 0/51 exact; 2/2 native smokes; complete
```

The final focused suites passed **86 tests**, including **26 specialist tests**.
Historical verification preserves 115 evidence files, six publication manifests
and unchanged 80-/960-turn summaries. Pip reports no broken requirements and the
diff check is silent. Replay and verification allocate no models or make inference
requests. The [Phase 4 protocol](../testing/specialist_extraction.md) includes
fresh-run commands and the commit message.
