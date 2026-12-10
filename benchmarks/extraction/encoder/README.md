# Encoder extraction screen — revised investigation, Phase 2

Status: **initial native screen complete**; [results and reader correction](../../../docs/development/encoder-screen-001.md). This is an
isolated development experiment, not a production extraction replacement.
The [revision-2 corpus acceptance](../generalization/reviews/approval-001.json)
authorized implementation. Native execution was subsequently approved and completed;
new experiments still require a separately reviewed export and execution gate.

## Candidate and supported API

One candidate: [`fastino/gliner2.5-small-v1`](https://huggingface.co/fastino/gliner2.5-small-v1),
revision `b5d42bf7dc7d01c40304ae4ed43c2f13c325a75b`. Its model card describes a
74M-parameter boundary encoder and Apache-2.0 license. The approximately 296 MB
weight artifact is not a process-memory estimate. File identities are in
[checkpoint.json](checkpoint.json).

The inspected [`gliner2` 2.2.0 package](https://pypi.org/project/gliner2/2.2.0/)
supports `AutoExtractor.from_pretrained` with a local checkpoint and grouped
`Schema.structure(..., mode="natural", anchor="subject")` records. The older
span-only loader is not used. The inspected wheel SHA256 is
`649ec00350a2c337640ac980d5dd1b5a44402aaa59cdca9a4619b11f13d9d803`.
Published source inspection and a torch-free schema-builder check are complete;
the approved native profile has now resolved and executed on Python 3.14.4.
The fixed schema delivered zero usable facts; see the result report before model selection.
The optional direct dependency pins are not a complete transitive environment lock.
The execution identity records their installed versions; retain `pip freeze` too.

Use a separate CPU environment on the actual constrained worker. The application
requirements remain unchanged. Local inference forces offline Hugging Face /
Transformers modes, CPU float32, four intra-op threads, one inter-op thread,
seed 11, standard attention, no compilation/quantization and nested overlap.
There is no paid API, Ollama conversion, ONNX export, iGPU claim or Proxmox-host
requirement. The loader checks the exact local files before importing tensor code.

## Public record contract and limits

Each intact source and optional task scope is sent with the fixed public schema
identity. No gold claims, case ID, expected count, answer-specific boundaries,
vocabulary aliases, document provenance or annotation metadata enter the worker
request. Source metadata stays on the controller and reattaches during validation.
The entire 51-case accepted development corpus is included, with no held-out
inference. The export manifest stays on the controller; transfer only requests
and the code/runtime to the worker.

Four record types cover material descriptions, contents descriptions, temperature
rules and action rules. Required fields are literal subject, value, supporting
assertion evidence, modality, polarity and comparison. Optional fields represent
state/status conditions, ALL/ANY, one unless exception and simple event timing.
This explicit schema is a deliberately restricted hypothesis, not a universal
ontology. Coreference/reference resolution, compound exceptions and unsupported
numeric forms escalate. The screen does not generate unresolved records itself.
A missing-value `Unknown` escalates; a literal `Unknown Sensor` name is allowed.

Every accepted field has an exact original-source span and confidence >= 0.5.
Record confidence has the same threshold. Categorical labels may omit offsets. When present, offsets are native anchor
locations, **not evidence that the label appears in the text**. Both supported
forms are accepted; a partial anchor is rejected. Each span must
fit within its record's evidence. Numeric coverage and source cue checks reject
some omitted qualifiers; they cannot prove that all assertions survived or that
a qualifier belongs to the right assertion. The existing complete semantic scorer
still detects omissions, role reversals and wrong qualifier ownership. Passage-wide
accepted gold evidence is unchanged; no new gold span metric is claimed.

A single rejected record escalates the entire passage. No partial success is
awarded and no coordinator fallback is executed in this screen. The original
request remains in the journal. Validated but incorrect claims remain errors.
All 51 cases remain in exact-accuracy/recall denominators, including input limits,
escalations, timeouts and unattempted cases. Empty gold requires a valid empty
result, not abstention. Source-only scope filtering happens after reconstruction.

The full schema-plus-source tokenization is checked before extraction: more than
1024 tokens escalates intact rather than truncating. This includes schema overhead;
if the schema itself makes that cap impractical, report the failure and revise
under a new protocol before another run. At most 16 records are reconstructed.
Each measured passage has a 60-second worker deadline, no retries; startup has
300 seconds. A fixed non-corpus warmup is stored but excluded from scoring.
The supervisor samples owned-process RSS every 50 ms, stops above 4.5 GiB or below
512 MiB system available RAM, and kills its owned process tree on failure/cancel.
This is a sampled stop policy, not an OS-enforced memory quota. A readiness check
requires 5.5 GiB available before loading. Stop competing work and inspect swap
activity before a later approved run; the software does not stop services for you.

## Controls, artifacts and interpretation

The deterministic control is replayed unchanged: 9 routed/exact, 42 abstained out
of 51, zero inference requests. The frozen Llama 1B configuration is carried
alongside results, but its quality on the new eligible sources is **unmeasured**.
The old three-anchor 7.90-second result is not a new full-corpus comparison. A
native Llama expanded-corpus baseline run needs separate execution preparation.

Export writes `requests.json` and controller-only `manifest.json`. A separate
native inspection writes a hardware/runtime/model lock without loading tensors.
Execution requires both reviewed file hashes, refuses existing output directories,
and stores `worker.stderr.log`, `warmup.json`, incremental `responses.jsonl`,
`manifest.json` and `completion.json`. Each response contains its exact request,
raw grouped output, token count, wall time and sampled RSS. A failed run retains
completed rows; all remaining sources are counted as unattempted. Raw-response
hashes and frozen code/corpus identities are checked on replay. These checks
provide traceability, not cryptographic proof that an operator ran the model.

Analysis reports strict complete-passage agreement, TP/FP/FN, component errors per
case, validated coverage, per-stratum results, worker mean/median/p95 latency and
exact results within 1/5/15/60 seconds. Worker times exclude installation, startup,
LAN handoff and controller reconstruction/validation. These are worker screening
measurements, not end-to-end memory delivery times. There is one fixed development
pass, not statistical confirmation or model selection. Next decisions depend on
complete useful facts first, measured speed second, size third. No graph writes,
retrieval policy, later backend phase or held-out evaluation is implemented here.

See [verification and later execution preparation](../../../docs/testing/encoder_stage2.md).

## Bounded follow-up

The [native/span diagnostic](../../../docs/development/encoder-span-001.md) passed
both published smoke checks and reduced schema prefix overhead from 880 to nine
tokens per request. Four-task reconstruction delivered 4/15 complete passages,
below the parser control at 6/15. Auxiliary spans remain proposals requiring
validation; no production role or new model was selected.
