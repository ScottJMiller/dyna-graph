# Worker utilization — Phase 2 assignment design

Status: implementation ready for review; no measured assignment comparison or
production assignment selection. Phase 1 was accepted before this work began.

The question is whether a worker assignment improves delivery of complete,
source-grounded qualified claims relative to the coordinator alone. A faster
worker request is insufficient if handoff, checking, queueing or additional
coordinator generation consumes the saving. Accuracy remains the first priority;
deadline-qualified completeness makes excessively slow correct work visible too.

## Controlled assignments

All arms use the same seven development passages and ten expected claims as the
Phase 1 screen. Canonical vocabulary, strict scoring and qualified validation
remain unchanged. Expected answers are used only by the scorer, never by the
assignment engine, routing policy, prompts or native client.

| Arm | Work performed | Important interpretation |
| --- | --- | --- |
| `coordinator` | Coordinator extracts; controller validates. | Practical comparison baseline under the frozen configuration. |
| `worker` | Worker extracts; controller validates. | Tests complete extraction on the secondary role. |
| `evidence` | Worker selects supporting passages; coordinator extracts from the original message plus normalized span hints. | Hints are advisory; unselected source text remains available. |
| `fields` | Worker copies grouped literal fields; coordinator assembles claims with the original message. | Every field belongs to an owning evidence passage; conditions cannot be silently detached during transport. Grouping correctness still needs final evaluation. |
| `check` | Coordinator proposes candidates; worker checks each; only supported candidates are delivered. | Unsupported/uncertain candidates remain in the audit. False rejections cost recall; agreement does not prove truth. |
| `specialist` | A narrow source-only parser recognizes simple material declarations and routes them to the worker; everything else goes to the coordinator. | This tests one conservative routing hypothesis, not a learned capability scheduler. |
| `background` | A seven-job burst is served FIFO by the worker. | Availability includes queue age. No foreground workload or concurrent throughput benefit is claimed. |
| `deterministic` | Narrow parser extracts supported material declarations and abstains elsewhere. | Unsupported passages count as missed deliveries, not fast successful empty results. |
| `deterministic_first` | Narrow parser handles recognized declarations; coordinator handles everything else. | Establishes whether model delegation is needed for those easy inputs at all. |

The deterministic control recognizes complete positive `subject is made of
material.` declarations with simple capitalized identifiers, including multiple
consecutive declarations. It rejects
unsupported surrounding text, negation, modal/conditional clauses, alternatives
and explicit unknown placeholders. It is intentionally narrow and is not the
production write-admission policy or a universal entailment checker. It does not
read case IDs, labels or expected answers. Its narrow grammar will miss legitimate
paraphrases; subsequent testing must broaden source families before generalizing.
An explicit focus that would require filtering/resolving other subjects causes
abstention or coordinator routing, rather than an out-of-scope shortcut.

## Handoff and correctness boundaries

Intermediate schemas require exact source quotes. Evidence selection resolves
unique quotes to Unicode offsets in the original source. Field extraction
resolves each field inside its owning passage, then translates to original-source
offsets. Repeated passages or ambiguous occurrences are rejected, never guessed.
The original message is preserved in every coordinator assembly/checking request.
Quotes, fields and model opinions do not establish entailment merely by matching
source words. Final claims always pass the original canonical parser and scorer.

The checking arm requires exactly one verdict per actual candidate; missing,
duplicate and out-of-range indexes are rejected. Supported-but-wrong claims remain
false positives under the unchanged scorer. Rejected proposals, reasons and source
evidence are retained separately, rather than being rewritten as source facts or
deleted from research evidence. No application graph is written by these tools.

Each inference subtask receives one first attempt and at most one correction.
Raw attempts and validation feedback are retained. Intermediate invalidity fails
the composed delivery; there is no implicit coordinator fallback that would hide
worker cost. The explicit `specialist` and `deterministic_first` routes are the
only routing alternatives in this phase. Operational failures stop a measured arm,
retain unknown accuracy for undelivered results and release owned models.

Source and intact handoffs must fit the same conservative byte budget as Phase 1.
The engine may shorten a previous-output preview, but never truncates source,
candidate lists or ownership fields to fit. An over-budget handoff is a visible
failed delivery. Larger context windows, batching, compression and model-specific
token budgeting belong to subsequent phases.

## Measurement and evidence

Record service latency, queue-inclusive readiness, model-request time and token
counts per role, controller process CPU time, response-validation time, corrections,
context payload bytes, exact fidelity and exact deliveries by deadline. Readiness
means a validated candidate batch, not durable graph admission or downstream
retrieval. Worker and coordinator model processes are separate from the Python
controller, so its CPU time is not total inference CPU utilization.

For background jobs, all seven sources are submitted as a finite burst after
startup. They are served serially, and each readiness clock starts at burst
submission. Queue wait remains visible even if work finishes after an interactive
deadline. This harness does not yet integrate a background queue into DynaGraph,
measure contention with foreground work, persist pending jobs, or promise crash
recovery for an operational queue.

Use one fresh bundle per arm. Archives include original sources/labels, role
model/runtime/default/template identities, hardware evidence, all wire attempts,
native audits, normalized/rejected candidates, timings and dependency snapshots.
Replay reconstructs routing, prompts, handoffs, retries and final validation from
recorded attempts, then binds them to native role requests. It rejects changed
source, role, schema, sampler, verdicts, scores and implausibly shortened queues.
Checksums detect accidental changes; these local records are not a signed attestation.

## Scope and portability

The protocol accepts an injected generator identified by logical role. It does
not read settings, discover hardware, invoke remote shells or depend on an OS.
The initial adapter maps coordinator/worker to the existing node1/node2 settings
and local Ollama services. Node addresses are not faked or aliased in audits.
Current native budgeting supports reviewed byte-level BPE artifacts; unsupported
tokenizers fail explicitly. Arbitrary node counts, other backend adapters and
cross-platform discovery remain final-system requirements, not completed features.

Both roles initially use CPU-only inference, fixed 8192-token context, explicit
Phase 1 sampler controls, seed 11 and a 6 GiB reported model allocation ceiling.
Configured models and thread counts remain pinned per role across arms. Different
roles may use different models and thread counts; comparisons measure those
deployed assignments, not isolated causal effects of model architecture or size.
Cold load and one fixed-JSON warmup per active role are audited outside case
latency. Warmup does not establish a warm extraction-prefix cache. Cache/decode
counters remain native telemetry, with unavailable values explicit.

The current hardware evidence collector is Linux-specific. Use it only on the
actual relevant machines and identify that limitation; no portability claim is
made for discovery. Later platform/backend adapters must preserve equivalent
records and distinguish unavailable measurements from zero capability.

Seven correlated passages cannot select a generally superior assignment. There
is no randomized/repeated balanced comparison in this initial diagnostic screen.
Compare exact deliveries and coordinator effort on matched cases before optimizing
promising assignments. Expanded families, different models, batching, accelerators,
foreground contention and full graph-memory tests remain later separately approved
work. See the [verification protocol](../testing/worker_assignments_stage2.md).
