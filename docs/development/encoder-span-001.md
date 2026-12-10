# Bounded GLiNER2 native/span diagnostic — 2026-12-10

The checkpoint passed both documented native examples and can extract useful
literal spans quickly. The broad single-word labels still produced substantial
semantic errors. The fixed hybrid reconstructed **4/15 passages**, versus **6/15
for the unchanged parser alone**. This supports further investigation of a narrow
candidate-proposal role, not production admission or a general extraction replacement.

## Fixed experiment

The [pre-run protocol](../testing/encoder_probe.md) and
[provisional span review cards](../../benchmarks/extraction/encoder/probe-review.md)
were frozen before predictions. Fifteen accepted development sources received
four separate generic labels: equipment, material, temperature and action. The
subset contains six supported templates, one paraphrase, three qualified sources,
two robustness sources and three existing OSHA/FDA/NIOSH excerpts. Complete-claim
gold was unchanged; auxiliary span boundaries are new, provisional annotations
that still need human review. This is not a held-out or independent evaluation.

Two published model-card examples separately tested named entities and paired
buyer/item records. They are API smoke checks, not new generalization evidence.
The 62 measured requests comprise those two checks and sixty development subtasks.
One unrelated warmup adds one unscored model call. Fifteen token-only audits ran
after measurement without a model forward pass. Every request retained its full
source; expected spans, IDs, gold counts and ownership boundaries stayed on the
controller. Source annotation data was not transferred to the worker.

Same model and environment as the first screen: `fastino/gliner2.5-small-v1`,
revision `b5d42bf7dc7d01c40304ae4ed43c2f13c325a75b`, GLiNER2 2.2.0,
CPU PyTorch 2.15.0+cpu, float32, four CPU threads, seed 11, threshold 0.5 and
nested overlap. Hardware was the dedicated Intel N150 worker with an 8 GiB VM
allocation; Python 3.14.4. The approved artifact hashes and native identity were
checked again. No new weights/dependencies were downloaded or installed.

Native execution ran 11:25:19–11:25:34
America/New_York. All 62 requests completed, with no token-limit, deadline,
operational or memory-stop event. Swap was unused before and after execution;
post-run samples showed no swap traffic. Containers remained stopped. The worker
process ended after token auditing. There was no schema/threshold sweep, retry,
model change, later backend phase or production graph write.

## Native smoke checks

Both checks passed exactly:

- The documented entity sentence yielded the expected company, person, product
  and location at exact offsets.
- The documented purchase sentence yielded two correctly paired buyer/item
  records. Pairing was checked; a bag of four unrelated field mentions would fail.

The model can therefore execute these supported native paths in the pinned
runtime. This does not establish that every schema or uncommon entity label works.
The original model-type warnings were retained in stderr as in the first screen.

## Development span recovery

Counts use strict original-source offsets within each task. Duplicates and
repeated mentions are counted, not silently merged. Empty-gold tasks are explicit
negatives. The source-level exact column includes those negative tasks, so it must
be read alongside TP/FP/FN and recall. Full task timeouts/malformed replies would
remain failures even if their gold were empty; none occurred here.

| Task | TP | FP | FN | Precision | Recall | F1 | Exact task outputs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Equipment | 18 | 5 | 6 | 78.3% | 75.0% | 76.6% | 10/15 |
| Material | 6 | 22 | 0 | 21.4% | 100.0% | 35.3% | 4/15 |
| Temperature | 3 | 6 | 8 | 33.3% | 27.3% | 30.0% | 9/15 |
| Action | 2 | 19 | 15 | 9.5% | 11.8% | 10.5% | 0/15 |

These are provisional diagnostic span scores, not complete-fact accuracy or a
calibrated estimate of performance on other documents. Action phrase and device
boundaries involve annotation conventions. Some errors are plainly semantic:
for a material sentence, the action request labeled the material word as an
action with confidence about 0.86. Material requests repeatedly labeled the
equipment name as a material, sometimes with confidence above 0.99. Confidence
alone cannot establish that a candidate has the requested role.

The temperature task recovered the three synthetic quantity mentions, including
the signed decimal, but missed all eight Celsius/Fahrenheit mentions in the FDA
excerpt and proposed six unwanted spans elsewhere. Material recovered all six
annotated composition mentions but added 22 false positives. Equipment was the
most promising of the four tasks under these annotation conventions. Actions
were weak; the standalone prohibition returned no action span at all, so failure
cannot be attributed solely to strict boundaries.

## Complete claims and parser control

| Pipeline | Exact complete passages | Correct canonical claims |
| --- | ---: | ---: |
| Frozen source-only parser | 6/15 | 8/22 |
| Four span tasks plus the same source-only grammar | 4/15 | 5/22 |

The hybrid missed 17 required claims and produced no incorrect admitted claims.
Its four successful passages were the simple material sentence, two-material
sentence, conditional upper bound and signed-decimal bound. It could not reconstruct
the prohibition or mixed prohibition/temperature passage because the required
action spans were absent. Unsupported sources escalated whole.

The controller supplies grammar-owned modality, bounds and state from source
text. It requires model-proposed subject/value spans at the corresponding owning
positions. Gold annotations never repair missing fields. This is a constrained
confirmation pipeline: the same parser already knows how to interpret those six
templates without an encoder. Extra model candidates filtered by that grammar
still count as span false positives. Perfect spans cannot overcome the nine
sources outside this reconstruction policy. These results demonstrate no added
complete-claim coverage over the parser and no general Node 1 reasoning ability.

## Measured cost and schema overhead

| Measurement | Observed |
| --- | ---: |
| Mean development subtask round trip | 152.3 ms |
| Median development subtask round trip | 132.0 ms |
| Maximum development subtask round trip | 447.5 ms |
| Mean sum of four calls per passage | 0.609 s |
| Four-call passage range | 0.435–1.436 s |
| Median offline controller parsing/reconstruction | 0.022 ms |
| Cold worker startup | 5.630 s |
| Maximum sampled request-time worker RSS | 0.932 GiB |

Controller timing excludes gold scoring and includes mechanical span validation,
source routing and reconstruction. It is an offline component measurement on the
coordinator, not live service latency. Worker times include local wire handling;
LAN, queueing, a general coordinator reasoner and graph admission are absent.
RSS is sampled, and its reported maximum excludes separate startup/warmup peaks.
The model produced responses quickly; useful-fact delivery remains a separate metric.

The token-only audit measured the prefix **before the first original source
word**, including schema/control tokens and any schema-generated categorical
prefix. The earlier record schema used **880 prefix tokens** for every selected
source; each single-label schema used **9**. The original source region was the
same size in both representations (its count includes trailing special tokens).
This directly quantifies the large overhead of the first schema.

For the longer NIOSH excerpt, full encoded input fell from **1063 to 192 tokens**.
It had been rejected by the original 1024-token cap, while all four small-schema
requests ran without truncation. The other lightweight inputs ranged from 15 to
88 tokens. The 192-token source was included in every span/reconstruction denominator.

This changed task structure, schema size and number of calls together. It does
not isolate prefix length as the sole cause of accuracy changes. The earlier
roughly three-second record call and this roughly 0.61-second four-task sum are
not equal-quality end-to-end workloads; no general speedup is claimed.

## Implications and next decision

The failed large-schema screen did not demonstrate that GLiNER2 is nonfunctional.
Both native smoke checks and some literal recovery now work. It also did not
establish that arbitrary generic labels provide reliable graph fields: high
confidence false positives, missed document quantities and weak actions remain.

Retain the checkpoint as a candidate for carefully validated span proposals.
Equipment spans merit the strongest follow-up under this sample; material spans
show recall useful for candidate generation but need strong rejection/typing.
Neither currently warrants automatic writes into memory. The present hybrid is
inferior to the parser for the grammar-covered sources.

A future reviewed experiment could test a small, semantically named paired-record
contract, since the native buyer/item contract preserved ownership successfully.
That would need new frozen labels, source-only framing and explicit qualifier/
negation safeguards; it was not tested here. Description-aware labels are another
hypothesis, not a demonstrated improvement. Do not infer a need for larger hardware
or choose a new model solely from this small development diagnostic. Any next
experiment or backend phase awaits review.

## Reproducibility and artifacts

Ignored local artifacts live under `.verification/encoder-span-20261210-001/`.
The main log is `.verification/encoder-span-20261210-001.log`.

- `controller/manifest.json` and `requests.json`: pre-run design and source-only inputs.
- `native/responses.jsonl`: every connected request and raw native output.
- `native/audit.jsonl`: source-connected token counts for both schema representations.
- `native/worker.stderr.log`, `warmup.json`, `manifest.json`, `completion.json`:
  native execution and resource observations.
- `native-lock.json`, `environment.txt`: reviewed model/runtime/hardware identity.
- `analysis.json`: hash-checked task, complete-claim and timing readout.
- `frozen-code/` and `worker-code.tar.gz`: preserved implementation and local corpus snapshot.

Response journal SHA256:
`dbfd6ece7c2e9c850c45115ccc88da5cfabb848546622821d20a920ca0dd597c`.
Token audit SHA256:
`dd3fcec249818ca20f5cb803a20ac8c4842d9d8ee46b93dcf3b359bbed55a96c`.
Private worker identities remain in ignored artifacts and are not reproduced here.

From the checkout root:

```bash
source .venv/bin/activate
python3 -m benchmarks.extraction.encoder_probe_runner --analyze .verification/encoder-span-20261210-001/controller --native .verification/encoder-span-20261210-001/native
python3 -m pytest -q tests/test_encoder_probe.py tests/test_encoder_screen.py tests/test_extraction_generalization.py
python3 docs/testing/verify_refactor_baseline.py
python3 -m pip check
git diff --check
```

Expected replay: `SPAN PROBE REPLAY: 2/2 smoke checks; 4/15 complete passages; complete`.
Combined focused tests: **92 passed** (17 new probe tests). Historical verifier:
115 unchanged evidence files, six publication manifests, unchanged 80-turn and
960-turn summaries. Pip reports no broken requirements; the diff check is silent.
The focused suites, native replay and historical checks passed. No full-suite
rerun was necessary for these isolated experimental additions.

## Commit message

```text
test: add and run bounded GLiNER2 span diagnostic

Freeze native smoke checks and fifteen provisional span review cards.
Measure four literal-span tasks, parser controls and complete-claim delivery.
Record token overhead, raw outputs and replay integrity with isolated execution.
Document native success, semantic errors and limits of the fixed reconstruction.
```
