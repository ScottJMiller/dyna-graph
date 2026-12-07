# Document-derived extraction track

This Stage 2 track supplements the unchanged [240-case controlled corpus](../README.md).
It contains **30 excerpts from five public documents**, six per document. Labels
are draft and require human review. No real model evaluation has been executed.

| Source | Edition and selected scope | Split / cases | Challenge |
| --- | --- | --- | --- |
| [OSHA: control of hazardous energy](https://www.govinfo.gov/content/pkg/CFR-2025-title29-vol5/pdf/CFR-2025-title29-vol5-sec1910-147.pdf) | Fixed 2025 annual CFR, §1910.147(d)–(e), pp. 504–505. | Development / 6 | Shutdown prerequisites, responsibility, verification and conditional removal exceptions. |
| [FDA: Food Code](https://www.fda.gov/files/2024-12-20-fodecode2022-print-0743.pdf) | 2022 edition, print-ready file dated 2024-12-20; §§3-501.14–3-501.16, pp. 75–76. | Development / 6 | Cooling stages, total deadlines, alternative methods, equipment temperatures and holding exceptions. |
| [CDC/NIOSH: Approaches to Safe 3D Printing](https://www.cdc.gov/niosh/docs/2024-103/pdfs/2024-103.pdf) | Publication 2024-103 (November 2023), §§4.4–4.6, pp. 11, 18–19. | Development / 6 | Study attribution, qualified findings, cleaning prohibitions and safe sequencing. |
| [NASA: Webb spacecraft descriptions](https://science.nasa.gov/asset/webb/webb-telescope-spacecraft-diagram/) | Web page released May 31, 2018; text retrieved 2026-12-05. | Held out / 6 | Components, materials, numerical specifications and relationship attribution. |
| [FAA: aircraft operating limitations](https://www.govinfo.gov/content/pkg/CFR-2025-title14-vol2/pdf/CFR-2025-title14-vol2-sec107-51.pdf) | Fixed 2025 annual CFR, §107.51, p. 919. | Held out / 6 | Units, vertical versus horizontal limits and a two-condition altitude exception. |

## Start with the qualified-claim review

Read the [six worked examples](qualified-claims-review.md), then the
[proposed contract](../../../docs/development/qualified-claims.md). These address
source links, conditions, modality and complete retrieval. The design has been accepted. Its
[separate qualified track](../qualified/README.md) now provides executable
validation, 30-case draft annotations and an offline/gated runner. This document
still describes the unchanged legacy SPO track. The
[30-case SPO sheet](corpus-review.md) remains an unchanged-label diagnostic
reference; do not approve its long predicates as the future graph vocabulary.
See the [review protocol](../../../docs/testing/qualified_claims_review.md).

## Source records and reuse

[sources.json](sources.json) records official URLs, edition, retrieval date,
original-download SHA-256, normalized-selection SHA-256, split, selected sections,
normalization and reuse basis for every document. [sources/](sources/) contains
text-only selections, not complete documents or PDFs. Each case references the
exact local source span; its labels have evidence spans relative to the case.
Original downloads were inspected during preparation and are not shipped. Their
hashes identify the fetched artifacts, while ordinary verification checks the
local selections without downloading anything. Retrieval does not establish
that a source is current or independently correct.

OSHA's website blocked direct downloading, so the selected regulation uses the
official GovInfo annual edition. The FAA text is also a fixed annual edition.
FDA's Food Code is a model for adoption by jurisdictions. The adjacent holding
section is included to supply a sixth distinct passage with complete local
exceptions. NASA's wording “dissects” is retained and flagged for review rather
than silently corrected. Do not treat source wording as independently verified
scientific truth.

Normalization removes layout whitespace and selected page headers/footers,
joins words split across PDF lines and maps the PDF U+0084 bullet artifact to
`•`. Capitals, degree symbols, FDA P/Pf markers and source spelling remain.
Snapshots concatenate separately identified selected passages, separated by
blank lines. Offsets refer to these normalized selections; they are not original
PDF character positions. No paraphrased passages or model-written source text
are used. Cases are 96–1,105 characters, within the existing 2,000-character limit.

Federal regulatory text is covered by the [GovInfo reuse notice](https://www.govinfo.gov/about/policies).
[FDA's policy](https://www.fda.gov/about-fda/about-website/website-policies)
permits reuse unless otherwise noted. The NIOSH publication declares public domain
on printed p. ii; [CDC reuse guidance](https://www.cdc.gov/other/agencymaterials.html)
also applies. **Source: CDC/NIOSH. The original guide is available free from CDC.
Inclusion does not imply endorsement by CDC, NIOSH, HHS or the U.S. Government.**
[NASA guidance](https://www.nasa.gov/nasa-brand-center/images-and-media/)
allows attributed factual educational use without implying endorsement.
Only source text is included: no diagrams, third-party photographs or logos.

## Annotation and interpretation

Read the [complete document review sheet](corpus-review.md) and the
[shared annotation guide](../ANNOTATIONS.md). Confirm every proposed triple,
exclusion, evidence span and meaning prompt. Distinguish statements of obligation
or recommendation from claims that an action actually occurred. Preserve units,
conditions, alternatives, actors, attribution and temporal order. Do not invent
content behind external cross-references.

Scope-bearing predicates such as `default_altitude_limit` and
`altitude_exception_requires_both` are proposed exact-match labels, not a new
runtime ontology or a guarantee that graph consumers interpret them correctly.
Some objects retain a compound quoted constraint to fit the existing S/P/O
format. The benchmark does not change the production schema or prompt. Mechanical
grounding checks endpoints; it does not verify all semantic implications.

Automatic metrics are **strict annotated-label** precision/recall/F1 and case
coverage. Meaning checks are retained for manual examination and explicitly
reported as **NOT SCORED**. A valid but unlisted paraphrase or additional
supported interpretation can count as a strict-label false positive; inspect
these before making semantic accuracy claims. Review gold facts and permitted
alternatives before running models, without tuning to held-out outputs. A perfect
strict-label score does not prove complete procedural meaning preservation.

This is a small, deliberately selected convenience sample: passages within a
document are correlated, and only five independent source documents are present.
The three-document/two-document split is also a domain transfer check, not a
balanced per-domain estimate. Report per-document results and both tracks
separately. Do not pool all 270 cases into one headline accuracy or compute
confidence intervals assuming 270 independent trials. Public documents may have
appeared in pretraining; source-grounded extraction is not proof against memorization.
This track does not measure chunking, cross-document retrieval, admission,
recovery, downstream correctness or current legal applicability.

## Plan and verify offline

From the repository root:

```bash
python3 -m benchmarks.extraction.runner --track documents
python3 -m benchmarks.extraction.runner --track documents --split heldout
python3 -m pytest tests/test_extraction_benchmark.py -q
```

Expected plans: **18 cases / 3 families** and **12 cases / 2 families**. Each family
is a whole document. No settings or network are needed; source snapshots are
validated locally. Tests use synthetic HTTP and are not measured model results.
The controlled track remains the default; `--track` and `--corpus` are mutually
exclusive. Source snapshots, registry and corpus fingerprints are validated,
and each source section must correspond to exactly one case in its document's split.

## Later explicitly approved execution

Review labels and finish [Stage 2 verification](../../../docs/testing/extraction_v2_stage2.md)
before separately approving model execution. These are **not** offline verification commands:

```bash
python3 -m benchmarks.extraction.runner --track documents --execute \
  --reviewed-corpus-sha256 469dab1d673681e3b617096325d4e4698bed83cf0b56753c606c216bf98f7ef2 \
  --output data/experiments/extraction-v2/documents-dev-001
python3 -m benchmarks.extraction.runner --track documents \
  --analyze data/experiments/extraction-v2/documents-dev-001
```

Use a fresh directory. The document corpus needs its own SHA acknowledgment;
the controlled corpus acknowledgment does not authorize this track. Held-out
execution additionally needs `--split heldout --allow-heldout` and a separate
evaluation decision. Gold labels, source metadata and manual prompts are not
sent to inference. A completed bundle includes the source registry and all five
selection snapshots, cases, raw attempts, outcomes, per-category and per-document
summaries. Replay checks these against the frozen corpus. Failed/cancelled runs
remain partial evidence. Keep both tracks' raw outputs for human review before
advancing to admission or recovery work.
