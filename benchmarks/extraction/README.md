# Extraction benchmark workspace

This directory is the development entry point for the next extraction-focused
iteration. It is separate from the completed capstone harnesses in
`experiments/` and published evidence under `docs/results/`.

Stage 1 creates this documentation only. There is no new executable runner,
corpus, labeling schema or model evaluation here yet. Stage 2 will implement
those after the current stage is verified and approved.

## Planned evaluation

Trace required facts through source text, extracted candidates, admission and
accepted state. Later integration checks will measure retrieval availability and
agent answers separately. Preserve difficult and negative cases, including
uncertainty, negation, updates, retractions and the prior `uses Unknown` failure.

Use separate development and held-out cases, with reviewed expected facts and
supporting text. Keep labels and answer oracles out of production inference and
admission decisions. Pin the evaluated source, model, template, quantization and
settings, and retain all failed attempts rather than silently dropping them.

New local outputs will use fresh children of
`data/experiments/extraction-v2/`, which is already ignored by Git. Disposable
verification outputs use `.verification/`. No output directory is created in
Stage 1, and no published capstone artifact is overwritten.

See the [development sequence](../../docs/development/extraction-v2.md) and
[Stage 1 verification protocol](../../docs/testing/extraction_v2_stage1.md).
