# Matched Llama backend comparison — 2026-12-10

Switching from Ollama to its directly invoked bundled llama-server produced
**identical returned extraction text and quality** on both paired workloads.
Direct calls were slightly faster on the small microtasks, but made no practical
difference on the broader qualified-extraction task. This pass does not justify
a production backend migration. GLiNER remains paused as a primary extractor;
the next reviewed phase is one specialized extraction candidate.

## What was tested

The [frozen Phase 3 protocol](../testing/backend_comparison.md) contains the
implementation, controls, execution commands and verification procedure. All five
serial cells completed on the dedicated Intel N150 worker, with four CPU threads
and an 8 GiB VM allocation. Measured cells ran 15:34:46–16:46:05
America/New_York. There were **129 case predictions**, plus five unrelated
warmups. No new model or dependency was installed. Production inference and the
original study evidence remain unchanged.

The model was `llama3.2:1b-instruct-q4_K_M`; both backends used the exact same
GGUF and bundled engine. Installed Ollama 0.40.21 starts llama-server for this
artifact. The observed server version was `1.1.0-dev`, build 1, commit
`59b716523`. Direct execution cloned its observed arguments, changing only the
private loopback port. Matching included CPU affinity, four threads, zero GPU
layers, 8192 context and 512 batch/microbatch. This tests API/lifecycle overhead
with a matched engine, rather than two fundamentally different inference engines.
It does not test a separately compiled upstream build, Vulkan or other hardware.

The shared raw paths used the same Llama role framing, greedy sampler, JSON
schema, source order and actual encoded input tokens. Token parity passed for
**9/9 attempted microtasks** and **51/51 qualified sources**, including those
whose generation timed out. Native Ollama framing was a separate reference.
A doubled-BOS tokenizer preflight was corrected before any case prediction;
the failed preflight and corrected controller export are both preserved.

All **51 accepted development passages** remain in each accuracy denominator,
with 100 required canonical claims and six required unresolved fragments.
The frozen microtask router accepts nine passages and abstains on 42. Qualified
extraction attempts all 51 through the existing broader evidence-based contract,
using the declared controlled ontology. No expected facts or case identifiers
enter model requests. The microtask and qualified arms have different prompts,
schemas and output budgets; their difference does not isolate one causal change.
No held-out evaluation, retry, repair, fallback or graph write was performed.

## Quality and completion

| Workload | Backend | Case predictions | Exact passages | Claim TP / FP / FN | Deadline failures |
| --- | --- | ---: | ---: | ---: | ---: |
| Native microtask reference | Ollama | 9 | 8/51 | 12 / 0 / 88 | 0 |
| Shared raw microtasks | Ollama | 9 | 8/51 | 12 / 0 / 88 | 0 |
| Shared raw microtasks | Direct llama-server | 9 | 8/51 | 12 / 0 / 88 | 0 |
| Shared raw qualified extraction | Direct llama-server | 51 | 2/51 | 3 / 20 / 97 | 26 |
| Shared raw qualified extraction | Ollama | 51 | 2/51 | 3 / 20 / 97 | 26 |

Every paired returned microtask response (9) and qualified response (25) was
byte-identical. Each source also had the same validation/completion status across
the paired backends. All 26 failures in each qualified cell were `TimeoutError`
at the shared 60-second deadline, on exactly the same sources. Cancellation was
followed by verified idle engine slots before continuing. There was no memory
stop, unverified recovery or unattempted remainder.

Each microtask cell had eight valid reconstructions, one invalid output and
42 router abstentions. The standalone prohibition generated a rephrased literal
that the copy check rejected. Its eight exact passages were five supported
templates and all three original anchors. These results do not extend the
router's coverage; the previously measured parser control already solves nine
of these 51 passages without model calls.

Each qualified cell had **25 returned outputs: 21 valid under the structural and
evidence checks, four rejected**, and 26 deadline failures. Only two entire
passages were exact, both existing anchors. Of the 100 required claims, three
matched; claim precision was 13.0% and recall 3.0%. None of the six required
unresolved fragments matched, and one unnecessary unresolved fragment appeared.
These counts describe this frozen prompt/schema/model combination, not the
maximum capability of the model under every possible prompt.

| Development stratum | Passages | Qualified exact, either backend | Deadline failures, either backend |
| --- | ---: | ---: | ---: |
| Supported templates | 6 | 0 | 0 |
| Paraphrases | 6 | 0 | 1 |
| Qualifications | 10 | 0 | 4 |
| Robustness | 8 | 0 | 3 |
| Original anchors | 3 | 2 | 1 |
| OSHA excerpts | 6 | 0 | 5 |
| FDA excerpts | 6 | 0 | 6 |
| NIOSH excerpts | 6 | 0 | 6 |

Errors are not limited to exact string conventions. Some outputs shorten
`Module Alder` to `Alder`, but others turn a temperature rule into `made_of`,
assign permission to a prohibition, or copy an entire rule into a text-valued
object while losing its condition and bound. Exact quotation proves that words
occur in the source; it does not prove that the assembled claim expresses their
meaning. Schema validity is therefore not a sufficient memory-admission gate.

## Measured cost

Times below are worker-local parent wall times, including token-audit and
request handling. Load, warmup, controller replay, network between machines and
queueing are excluded. Failed qualified attempts remain in the first qualified
latency column; the separate returned-only column exposes that selection effect.

| Workload / backend | Mean attempted wall (s) | Median attempted wall (s) | Mean returned-only wall (s) | Sampled request-time peak RSS (GiB) |
| --- | ---: | ---: | ---: | ---: |
| Native microtasks / Ollama | 6.132 | 5.988 | 6.132 | 1.156 |
| Raw microtasks / Ollama | 6.300 | 6.018 | 6.300 | 1.156 |
| Raw microtasks / direct | 6.146 | 5.853 | 6.146 | 1.155 |
| Qualified / direct | 39.892 | 60.120 | 18.794 | 1.287 |
| Qualified / Ollama | 39.913 | 60.114 | 18.828 | 1.262 |

The paired microtask mean differed by **0.153 s (about 2.4%)**. The qualified
mean differed by **0.021 s (about 0.05%)** when all 51 attempts were included.
One fixed-order pass cannot establish a reproducible speed advantage or a
confidence interval. Deadline-censored requests do not reveal how long complete
generation would have taken. RSS is sampled, not an enforced quota or a measure
of total machine memory. No model remained loaded at completion; swap was unused
and post-run samples showed no swap traffic.

Fresh engine readiness/load ranged from **2.10 to 2.55 s**; unrelated warmups
ranged from **1.27 to 1.69 s**. Fresh allocation does not imply a flushed OS file
cache. For returned raw requests, mean token-audit time was 10.2 ms versus 8.3 ms
for microtasks (Ollama/direct), and 10.3 ms versus 8.9 ms for qualified extraction.

Native timing fields also support the near-equality of these paths. For the
25 returned qualified requests only, mean native prompt time was **1.039 s /
1.033 s**, and decode time **17.732 s / 17.713 s** (Ollama/direct). Both returned
3121 generated tokens across those requests. Raw microtasks returned 297 tokens
per backend. These observations exclude timed-out generation, so they do not
explain the whole failure population. Cache counters remain in their native
names and units; direct `tokens_cached` is not treated as equivalent to Ollama's
`prompt_eval_cached_count`, and absent counters are not imputed as zero.

## Implications and next phase

1. **Retain the current production backend.** This matched pass provides no
   useful quality gain or substantial latency gain from bypassing Ollama.
   Different builds or acceleration remain separate, untested hypotheses.
2. **Keep deterministic parsing as a control for known forms.** A fast narrow
   route should not be mistaken for general extraction coverage. Adding a model
   to already solvable forms must demonstrate an actual additional contribution.
3. **Test one specialized extraction candidate next.** Review its artifact,
   license, native contract and runtime compatibility first. Preserve the same
   accepted passages and complete-claim scoring, and report all failures and
   validation costs. Do not lower quality requirements to obtain a speed win.
4. **Measure safe memory contribution before product claims.** Complete subject,
   relation, qualifiers and ownership must survive admission and later retrieval.
   The present evidence checks catch some malformed/ungrounded output but cannot
   independently establish semantic entailment. That limitation remains open.

The specialized-model phase is not implemented here. No backend, model or
pipeline has been automatically selected. These are development diagnostics,
not held-out generalization or end-to-end memory results.

## Evidence and verification

Ignored artifacts: `.verification/backends-stage3-20261210-001/`.
Progress log: `.verification/backend-comparison-20261210-001.log`.
The corrected pre-run export is `controller-002`; `frozen-code/` and every cell's
`source/` retain the measured implementation. Each cell contains connected inputs
and raw results in `responses.jsonl`, native HTTP evidence in `native.jsonl`,
engine/properties/lock files, warmup and finalized artifact hashes. The private
lock retains deployment identities; these are not reproduced here.

Response-journal SHA256 values, in execution order:

```text
e037905e64beac87889dfd1dbdaee9b498d2c121e49ef8e08ebf1f39a26cbbcd
9edfebaee0fbb8d9764e92389b2f23f0f375c3c1b1062e35d7c0b3fb1a846871
5e31d360209003bf0a7dc8d968a67dbf4e8ab85f2a48b1a22fb78b567001c1ce
fa819da4f6c7f6256da1d7be51186aba95c2a9519baa2c5470e3c999ebefe4b7
c8b2c80bab0b0d53fa8b754fe5b04bb2b1a4a8253cba7db53cb176345d974ff0
```

All five native cells passed hash-bound replay; both paired comparisons passed
observed engine-argument and available input-token parity checks. The dedicated
backend suite passed **25 tests**, and combined backend/microtask/generalization
suites passed **127 tests** after the preflight correction. Historical verification
preserved 115 evidence files, six publication manifests and the 80-/960-turn study
summaries. Pip reports no broken requirements and the diff check is silent.

Use the [Phase 3 verification commands](../testing/backend_comparison.md#offline-verification)
and [native replay commands](../testing/backend_comparison.md#replay-the-current-study)
to reproduce the checks without allocating a model or repeating inference.
