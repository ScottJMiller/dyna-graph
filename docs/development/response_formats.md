# Response-format experiment: compact claims

This investigation follows the initial coordinator/worker comparison. It tests
whether a shallower, flat record contract improves required-fact delivery across
the existing model configurations. The request presentation remains fixed.
No new model results or production format selection are implied by implementation.

## Controlled comparison

| Response arm | Model output | Native output constraint |
| --- | --- | --- |
| `json` | Compact record objects in a JSON records list | None; format is omitted from the native request |
| `yaml` | The same named records in a restricted YAML document | None |
| `lines` | The same records as escaped pipe-delimited lines | None |
| `json_schema` | The same JSON records and instructions as `json` | Nonrecursive record JSON Schema |

The first three arms compare response presentation under the same unconstrained
decoding conditions. The fourth measures a different intervention: native grammar
constraints. Do not attribute a JSON-schema advantage or disadvantage solely to
JSON punctuation. The native HTTP request/response envelope remains JSON in every
arm. The generated text inside that envelope carries the experimental format.

All arms use one common intermediate contract, source text, scope data, vocabulary,
sampler settings and deterministic canonical adapter. Compact records change the
representation and instructions relative to earlier canonical-JSON runs, so
historical results are context rather than a matched format control. This phase
does not compare alternative request serializations or change accepted labels.

## Record contract

Output is `records`, a list of flat mappings in JSON/YAML. In `lines`, each record
has its type followed by the fields below in the listed order. There are no extra
fields, headings or default/null attributes. Text fields remain literal strings.
QUANTITY.amount may be a finite JSON number or a numeric string; the adapter
performs explicit conversion only for that numeric field. YAML scalars otherwise
remain strings, including on, yes, dates and null-like text.

| Type | Fields after type |
| --- | --- |
| CLAIM | id, kind, subject, relation, object, modality, polarity |
| TEXT / ENTITY | id, text |
| QUANTITY | id, text, amount, unit |
| ATOM | id, op, field, value |
| GROUP | id, op, args |
| LINK | owner, slot, target |
| EXCEPTION | owner, when |
| TIMING | owner, relation, origin, limit |
| EVIDENCE | owner, quote |
| BINDING / ANTECEDENT | id, owner, mention |
| REFERENCE | owner, relation, text |
| ATTRIBUTION / SUBJECT_ATTRIBUTE / MEASUREMENT_REFERENCE | owner, text |
| APPLICABILITY | owner, field, text |
| UNRESOLVED | id, reason, detail |

IDs are local lowercase identifiers, at most 32 characters. They are never stored
as graph identities. A claim names its value/expression node through object.
Atoms name value nodes; groups use a comma-separated ordered list of expression
IDs. A scope/requires link attaches an expression to its owning claim. Exception
effects are deterministically disapply. Timing and references remain on their
exact claim/expression owner. Binding IDs become canonical local role names;
existing scoring already compares those roles independently of their spelling.

Each claim, binding, antecedent and unresolved fragment has source evidence.
Quotes must be exact and unique; a longer quote resolves repeated mentions.
The controller assigns Unicode offsets without requiring model arithmetic.
The mechanical label encoder may widen an existing evidence span around the same
occurrence until unique; it never guesses another occurrence or rewrites facts.

The decoder rejects duplicate/dangling IDs, cycles, wrong reference types,
duplicate singleton modifiers, unattached records and invalid owners. It does not
drop inconvenient records, guess missing qualifiers or repair entity names.
Wire responses are bounded to 256 records and 64 KiB. Reassembly also limits
expanded nodes to 4096, preventing a small acyclic reference graph from expanding
exponentially before canonical limits can be checked. No partial batch is returned.
It reconstructs complete canonical candidates and invokes the unchanged qualified
validator and scorer. Conditions, exceptions, negation, bounds, time origins,
references and bindings remain part of strict matching.

These records are simpler in depth, but local references and record tags create
their own burden. Compact JSON may be longer than canonical JSON for an atomic
fact; compact here describes sparse, nonrecursive generation. They are a
hypothesis, not an assumed improvement. A format
can produce fewer characters yet more tokens, or parse correctly while returning
incorrect facts. Measure complete correct deliveries rather than apparent brevity.

## Serialization boundaries

JSON rejects duplicate keys, nonfinite constants and excessive nesting/size using
the existing JSON reader. YAML uses pinned PyYAML BaseLoader and a bounded event
scan before composition: one document, mapping/list/scalar layout of depth at most
three, no directives, explicit tags, anchors or aliases, and no duplicate keys.
This is a YAML subset, not unrestricted YAML. Scalar loading avoids implicit
boolean/date conversion. Canonical numeric quantities are converted afterward.

Delimited records occupy one physical line, with no wrapper or headers. Escape
backslash as `\\`, pipe as `\|`, LF as `\n`, CR as `\r` and tab as `\t`.
LF and CRLF record endings are accepted; literal control characters inside fields
must use escapes. Unicode text remains unchanged. Unknown escapes, wrong field
counts and blank records are rejected. Empty outputs are `{"records":[]}`,
`records: []` or `EMPTY`, respectively; empty extraction still misses required facts.

Only the experimental YAML reader requires the separately pinned optional
dependency in `benchmarks/extraction/requirements-formats.txt`. The application
requirements file is unchanged, preserving its historical source hashes.
The codec and scheduling logic have no OS-specific discovery calls. The current
native adapter uses the existing local Ollama roles and Linux inventory records;
other backend/discovery adapters remain later work.

## Frozen screen and model pool

The screen reuses three existing development passages: one material fact, two
material facts, and the mixed conditional upper-bound/prohibition passage. No
source or annotation is rewritten to make a format pass. A separate seven-case
expansion includes the remaining normative, quantity, condition and pronoun cases.
The mechanical codec tests cover all 138 non-calibration capability cases and all
30 reconciled document passages; held-out labels are used only for roundtrip
verification, never model inference or prompt examples.

| Candidate | Role | Quantization | Threads |
| --- | --- | --- | --- |
| llama3.2:3b | Worker | Q4_K_M | 4 |
| llama3.2:1b-instruct-q4_K_M | Worker | Q4_K_M | 4 |
| qwen3.5:0.8b-q8_0 | Worker | Q8_0 | 4 |
| qwen3.5:2b-q8_0 | Worker | Q8_0 | 4 |
| qwen2.5:7b | Coordinator reference | Q4_K_M | 8 |

All use CPU inference, 8192-token context, seed 11, the explicit shared Phase 1
sampler and a 6 GiB reported model allocation ceiling. Thinking is disabled where
supported. Each extraction has one first pass, at most 512 output tokens and a
60-second request safety limit. There are no automatic corrective generations.
Deadlines are 5, 15, 30 and 60 seconds, with correctness required for success.

Five candidates × four arms gives 20 cells and 60 measured first-pass requests.
Each cell also has one fixed 32-token JSON warmup; load/warmup is audited outside
case latency. A warm model is not proof of a warm extraction-prefix cache. Format
order rotates by candidate and case position rotates by cell. This reduces fixed
position bias but is not randomized replication, a statistical superiority test
or an intrinsic capability frontier. The reference's different hardware is a
separate stratum, never pooled into a model ranking.

## Execution and decisions

Default planning, parsing tests and replay are offline. Metadata inspection is
explicit and does not load models. Execution requires reviewed pool/hardware/design
hashes and a fresh directory. No model is downloaded, replaced or evicted. A
timeout, output limit or repetition abort preserves unknown accuracy and stops
that cell; owned models are released before any subsequent cell is considered.
Other cells require their own explicit calls, using the printed matrix order.
Do not silently omit failed cells from a later overview.

The runner reports wire-layout parsing, canonical validity, TP/FP/FN, unknown
accuracy, exact deliveries by deadline, generated tokens and complete case
latency including parsing/reassembly/validation. Wire parsing is stricter than
generic YAML/JSON syntax. Sampled native allocation is not OS peak RSS. Native
cache/timing counters remain available; missing counters are not treated as zero.

Offline comparison pairs cases only among complete distinct arms of one matching
candidate/hardware/code configuration. It never selects a format automatically.
Expanding a cell to seven cases requires separate approval and a complete,
identically pinned screen with three exact deliveries. Existing source snapshots
remain available for replay after later changes.

First review the screen. Promising outputs can proceed to seven cases and
repeated/expanded source families. Request-presentation comparisons, new models,
batching, accelerators, production integration and relaxed admission/scoring are
outside this implementation. Use the [verification guide](../testing/response_formats_stage3.md).
