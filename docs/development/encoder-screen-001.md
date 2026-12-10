# Initial encoder screen — 2026-12-10

The fixed GLiNER2 record configuration ran successfully on the constrained worker
but delivered **zero usable facts**. Its only exact passage was the punctuation-only
input with no required assertions. This is a failed complete-claim screen; the
measured response speed is not useful memory-delivery throughput.

## Design and execution

- Accepted revision-2 development corpus: 51 passages, including 48 fact-bearing
  passages, 100 required canonical claims and six required unresolved fragments.
- One candidate: `fastino/gliner2.5-small-v1`, revision
  `b5d42bf7dc7d01c40304ae4ed43c2f13c325a75b`.
- Intel N150 worker, four CPU threads, 8 GiB VM allocation (about 7.25 GiB guest
  usable), Python 3.14.4, CPU PyTorch 2.15.0+cpu, GLiNER2 2.2.0, float32.
- All published checkpoint files and the package wheel hash matched the approved
  pins. Isolated dependencies resolved and `pip check` passed.
- Fixed four-structure, fourteen-field schema; threshold 0.5; full-input cap
  1024 tokens; 60-second passage deadline; no retries, chunking or fallback.
- Native run: 08:33:29–08:35:57
  America/New_York. One model run, one seed, development sources only.
- No containers were running on the worker. Swap was unused at readiness and
  after execution; post-run samples showed no swapping. No deadline or sampled
  memory-stop event occurred. This is not continuous proof of zero system noise.

The worker received only intact source text, optional scope and public schema
identity. Gold labels, annotation boundaries and provenance remained on the
controller. No production graph was opened or written.

## Outcomes after the reader compatibility correction

| Outcome | Count |
| --- | ---: |
| Planned passages | 51 |
| Model responses returned | 47 |
| Rejected intact before inference by token cap | 4 |
| Whole-passage escalations after model response | 46 |
| Validated exact passages | 1 |
| Exact fact-bearing passages | 0 / 48 |
| Canonical claims delivered correctly | 0 / 100 |
| Complete native record proposals | 0 / 164 |

The exact passage was `gen-dev-formatting-noise`. Overall strict passage accuracy
was 1/51 (1.96%), entirely due to that no-assertion result. All 100 required claims
were missed and all six required unresolved fragments were undelivered. No claim
was admitted, so the zero admitted false-positive count is not evidence of strong
precision or trustworthy raw proposals. Escalation preserved the source request;
a coordinator fallback was not executed or timed.

The four token-cap cases were `ex2-document-osha-05` (1089),
`ex2-document-fda-05` (1149), `ex2-document-niosh-00` (1063) and
`ex2-document-niosh-01` (1089). They remain in every overall denominator. Sources
were not truncated. Full schema-plus-source sizes ranged from 886 to 1149 tokens;
even the shortest request occupied most of the 1024-token budget. An exact
schema/source token breakdown was not measured.

## Timing and memory

| Measurement | Observed |
| --- | ---: |
| Mean worker turnaround, 47 completed model calls | 2.981 s |
| Median worker turnaround, completed model calls | 2.966 s |
| Range, completed model calls | 2.343–3.840 s |
| Mean across all 51 requests, including four cheap input rejections | 2.747 s |
| Cold startup recorded by supervisor | 5.631 s |
| Maximum sampled worker-process RSS during requests | 1.155 GiB |

These are warmed local worker round trips. They exclude LAN transport, controller
reconstruction, installation and initial model download. Sampled RSS is not an
OS-enforced memory limit or a measurement of maximum startup memory. The model
was unloaded after the owned subprocess ended. No end-to-end graph-memory speedup
or energy result is established.

## What failed

The model emitted 164 grouped record proposals, including proposals for multiple
structure types around the same subject. They are not independent source facts.
The required fields appeared as follows:

| Required field | Nonempty proposals / 164 |
| --- | ---: |
| Subject | 164 |
| Literal value | 22 |
| Evidence | 64 |
| Modality | 43 |
| Polarity | 164 |
| Comparison category | 0 |
| All required fields together | 0 |

For the simplest material sentence, the model found the equipment name but left
value, evidence, modality and comparison empty. Other proposals attached sequence
labels to sentences without a source-written sequence. Exact spans and confidence
did not establish complete meaning. Changing only the categorical reader cannot
supply absent values or comparisons.

The corrected readout first rejected 26 passages for missing required record
fields; seven for unsupported coreference/references; three each for omitted
numbers and conditions; two each for no complete records, low/invalid confidence
and omitted timing; and one for an unrepresented negative cue. These are the first
rejection reasons, not exclusive root-cause diagnoses. The fixed reconstruction
policy also intentionally excludes some accepted corpus meanings.

## Reader defect and preserved evidence

Native GLiNER2 categorical labels may be returned as `text` plus `confidence`,
without `start`/`end`. Our reader incorrectly required offsets for every label.
The compatibility fix accepts either the two-key form or the complete four-key
form; a partial anchor remains invalid. Categorical offsets never become literal
source evidence. Required fields, confidence thresholds, schema, source text,
model files and inference options were unchanged.

The first readout reported 1/51 exact with 26 categorical-polarity errors obscuring
later failures. Corrected scoring of the same frozen outputs still reports 1/51
exact, now exposing the missing fields. The model was not rerun and no result was
silently replaced. The original code, original analysis and raw outputs remain
beside the corrected readout. The corrected script first verifies the complete
original run through the frozen analyzer, then permits only the pinned reader
change while rechecking source alignment, corpus identity and unchanged settings.

The loader also emitted checkpoint/config `model_type` warnings. They are retained
in stderr. Inspection confirmed boundary records are enabled and the installed
native loader calls strict `load_state_dict`; loading completed without a parameter
mismatch. That establishes structural loading, not semantic adequacy of this schema
or correctness of every package/model interaction.

## Controls and next decision

The unchanged deterministic control still routes and solves nine of the 51
passages and abstains on 42. Expanded-corpus Llama 1B inference remains unmeasured;
the historical three-anchor latency is not a paired speed comparison for this run.

The present encoder configuration does not meet the complete-fact requirement.
Before deciding the encoder itself is unsuitable, review a small model-native
schema smoke test and schema token overhead. A narrower literal-span contract may
be worth testing with explicit controller reconstruction and unchanged complete-
meaning scoring. That is a proposed follow-up, not a result or a schema change
performed here. No later backend phase, model selection or production integration
was started. One correlated development pass does not establish generalization.

## Local artifacts and verification

Artifacts stay in the ignored checkout directory
`.verification/encoder-screen-20261210-001/`; the main log is
`.verification/encoder-screen-20261210-001.log`. They contain private hardware
identities and are not copied into this public report.

- `controller/`: original source-only requests and frozen design manifest.
- `native/responses.jsonl`: every connected request and raw native response.
- `native/worker.stderr.log`, `warmup.json`, `manifest.json`, `completion.json`:
  startup evidence, fixed warmup and execution observations.
- `native-lock.json`, `environment.txt`: verified artifacts, hardware and package versions.
- `analysis.json`: original frozen-code scoring.
- `frozen-code/`, `worker-code.tar.gz`: original code and controller corpus snapshot.
- `replay_corrected.py`, `corrected-analysis.json`: explicitly pinned corrected readout.

Raw response journal SHA256:
`f7bfdb889bc907f4413689fce87208e96636ac355adac7201b87bf9ee3d797c5`.
Corrected reader SHA256:
`18bd00de706a394d264a9b6e970970ec77854162e1fb8009fc9b7c142c5088ff`.

From the checkout root, verify both original and corrected results without inference:

```bash
source .venv/bin/activate
python3 .verification/encoder-screen-20261210-001/replay_corrected.py
python3 -m pytest -q tests/test_encoder_screen.py tests/test_extraction_generalization.py
python3 docs/testing/verify_refactor_baseline.py
python3 -m pip check
git diff --check
```

Expected: original `ENCODER REPLAY: 1/51 exact; 1 validated; complete`, followed by
corrected JSON with `native_completed: 47`, `input_limit: 4`, `exact: 1`,
`strict_claim_tp: 0` and `complete_required_field_records: 0`. Dedicated tests:
**75 passed**. Historical verification: 115 unchanged evidence files, six manifests
and unchanged 80-turn/960-turn analyses. Pip reports no broken requirements; the
diff check is silent. These checks were run successfully after the reader fix.
The full suite was not repeated for this localized compatibility correction.

The original export deliberately rejects replay against changed source code.
Use the saved frozen analyzer through the readout script above for this run.
A future run must export and transfer fresh matching code and requests; do not
point the corrected current analyzer at an old design and bypass its identity check.

## Commit message

```text
fix: accept native categorical labels without span anchors

Support both native GLiNER2 categorical output forms with regression coverage.
Record the initial 51-passage encoder screen and preserve frozen raw evidence.
Separate reader compatibility failures from incomplete extraction records.
Document zero delivered facts, token-cap rejections and measured worker cost.
```
