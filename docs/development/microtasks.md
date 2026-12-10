# Literal-copy microtasks — Phase 4 design

Status: implementation for review. No measured microtask inference has run.

The preceding response-format screen executed all five candidates/four arms.
It attempted 41 of 60 planned passage opportunities: 24 responses failed the wire
contract, four parsed but failed canonical reconstruction, and 13 timed out.
Nineteen opportunities remained unattempted under the stop rule. No canonical-valid
batch or exact delivery resulted. These are diagnostic counts, not a pooled model
accuracy estimate; the coordinator reference runs on different hardware.

This follow-up tests a smaller job: copy literal fields from an identified
sentence. The controller performs canonical construction. The old corpora,
annotations, model candidates and historical experiment code remain unchanged.

## Questions and controls

| Arm | Request grouping | Worked examples |
| --- | --- | --- |
| `bundled_plain` | All supported assertions in the passage | None |
| `bundled_examples` | All supported assertions in the passage | Three invented demonstrations |
| `split_plain` | One assertion per request, sequentially | None |
| `split_examples` | One assertion per request, sequentially | Same demonstrations |

All four use the same native JSON Schema and literal-copy contract. Comparing
plain/examples within one grouping tests demonstration cost and benefit;
comparing split/bundled within one example setting tests granularity. Schema
constraints and response serialization are fixed. A different grouping produces
a different instance of the same schema, sized to its tasks. This is a two-factor
development screen, not an isolated comparison against the historical format run.

The current pool is unchanged: the four worker candidates (Llama 3B/1B and Qwen
0.8B/2B configurations) plus the separately reported Qwen 7B coordinator reference.
The same three development passages contain five canonical assertions. Every
candidate sees every arm, with arm order rotated by candidate and passage position
rotated by arm. One seed and correlated template passages cannot establish broad
model superiority. No held-out inference or seven-case expansion is implemented.

There are 20 cells, 60 passage opportunities, at most **80 measured requests**
(three bundled or five split requests per cell), plus 20 fixed-JSON warmups.
Each passage has one shared **60-second** prediction/reconstruction deadline.
Split requests receive the remaining time; they do not get a new minute each.
The output cap is **128 tokens per requested assertion**, so a two-assertion
bundle gets 256 tokens and two split calls get 128 each. Network envelopes and
repeated JSON syntax still add cost. Startup/warmup/cleanup are audited separately.
Canonical reconstruction and validation remain in passage latency. Gold-label
scoring runs afterward and is excluded from that latency; this is not a hard
real-time execution guarantee.

The fixed controls remain CPU inference, context 8192, seed 11, explicit shared
sampler, 6 GiB reported allocation ceiling and existing per-role thread counts.
Thinking is disabled where supported. No retries, correction prompts, fallback,
parallel inference or unattended matrix sweep are included.

## Source-only task boundaries

The router recognizes complete sentences of three deliberately narrow forms:

1. `Part Echo is made of brass.` — material assertion.
2. `When the state is idle, Device Nova must remain at or below -2.5 C.` —
   conditional Celsius upper bound.
3. `Device Nova must not be removed.` — independent prohibition.

It must account for the entire input, with at most eight assertions. It does not
consult case IDs, labels, expected claim counts or expected values. Any leftover
text, unsupported qualifier, pronoun subject, unknown placeholder or unsupported
scope causes **whole-passage abstention**. This includes otherwise supported text
followed by an exception, deadline or unmodeled sentence. Abstention misses required
facts under the unchanged scorer; it is not a successful empty extraction.

Recognizing a task supplies its semantic template. That is substantial controller
assistance and intentionally reduces what the model must infer. The deterministic
control uses the same source grammar to extract without a model. It exactly covers
all three screen passages. A model that matches this control has not demonstrated
an advantage over parsing these forms directly. General extraction would need
separately reviewed paraphrases, unsupported-scope handling and less prescriptive
source routing. Do not describe this screen as general graph-memory capability.

## Request and response

Only task type and its intact owning sentence are sent; no parsed answers, gold
labels, source IDs, evidence offsets or graph IDs are included:

```json
{"tasks":[{"task":"material","passage":"Part Echo is made of brass."}]}
```

The model returns literal strings:

```json
{"facts":[{"task":"material","subject":"Part Echo","value":"brass","state":""}]}
```

`upper_bound` copies the complete quantity (for example `-2.5 C`) into value and
the conditional state into state. `prohibition` copies the positive action
(`be removed`) into value and leaves state empty. All fields are required; the
fact order follows the tasks. `{"facts":[]}` is permitted as wire syntax but is
an invalid incomplete delivery when tasks require assertions. No missing field
is filled from the parser's captures. No Markdown or invalid output is repaired.

The three demonstration sources above are invented examples, not annotated
benchmark answers. They intentionally demonstrate the same supported grammar.
Their benefit would be in-template instruction following, not held-out domain
generalization. They are identical across candidates. Prompt text is frozen in
the design hash and snapshots. Strings inside passages remain untrusted data.

## Node 1 reconstruction and ownership

The controller assigns description/made_of/asserted, rule/temperature/LE/required,
or rule/action/prohibited from the source-recognized task type. It creates typed
values, parses explicit numeric literals, maps the supported C unit to celsius,
builds the state scope only for the conditional upper-bound sentence, and assigns
original Unicode offsets to each owning sentence. A following independent
prohibition does **not** inherit that scope. Repeated sentences have distinct
controller-known offsets. Nothing is admitted into the application database.

Every proposed literal must occur in its own passage. Evidence and schema validity
do not prove entailment: a source-written value can still be assigned to the wrong
semantic role. The unchanged canonical parser and strict scorer evaluate the
reassembled claims. Qualifier loss, wrong roles, bounds or modality cannot earn
exact delivery. Canonical evidence spans are more local than the original broad
annotation spans; original labels are unchanged and the existing scorer's evidence
handling is unchanged.

Delivery is all-or-nothing per original passage. If a later split request fails,
earlier successful work remains in the raw audit but no partial candidate batch
is delivered. Syntactic/contract failure stops that passage without retry and
continues the next passage. Timeout, token limit, repetition abort or native HTTP
failure stops the cell, retains unknown accuracy and unattempted opportunities,
and triggers owned-model cleanup. Cancellation is also retained and cleaned up.

## Measurement, audit and review

Report complete passage exactness, TP/FP/FN, unknown accuracy, unattempted passage
opportunities, requests/tokens, end-to-end case time and exact delivery by deadline.
Timing includes routing, all sequential requests, parsing and canonical assembly.
Native prefill/decode/cache counters remain available for each actual generation;
missing values are unknown. Reported allocation is not OS peak RSS. Partial/failed
cells remain alongside any complete matched comparisons. Do not rank raw latency
averages across different observed case subsets or hardware.

The runner reuses the existing model-pool metadata/identity inspection and native
adapter. The artifact lock retains its metadata format identifier; this new
experiment has its **own** protocol, design hash, source snapshots, outcomes,
replay and approval. An old design hash cannot authorize the new experiment.
Default planning and the deterministic control are offline. Metadata inspection,
hardware review and one-cell inference are explicit. Fresh private bundles contain
native paired requests/replies, every attempted subtask, normalized candidates,
scores, the source design, role pins, hardware inventory and dependency snapshots.
Replay rejects changed requests, budgets, schemas, roles, outputs, claims, scores,
timings and cleanup records even if artifact checksums are recomputed.

The protocol uses an injected generator and has no OS/node-address assumptions.
The initial native adapter still maps two logical roles to existing Ollama
settings. Inventory collection remains Linux-specific; cross-platform discovery,
arbitrary node pools, other backends and production integration are later work.

See [Phase 4 verification](../testing/microtasks_stage4.md). Review all diagnostics
before choosing any next source family or model/worker assignment.
