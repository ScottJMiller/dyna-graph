# Extraction v2 — Stage 1 verification

Stage 1 preserves the completed capstone and establishes the new development
workspace. It changes documentation and local Git refs only. Application code,
legacy experiment code, schemas, prompts, tests, dependency pins, configuration
and all published evidence retain their existing contents. No inference, model
download, new database or benchmark run is part of this stage.

## 1. Verify Git refs and scope

From the repository root:

```bash
git branch --show-current
git rev-parse --short 'capstone-complete^{commit}'
git rev-parse --short main
```

Expected, respectively:

```text
development/extraction-v2
db7a208
db7a208
```

The annotated tag is a preservation ref for the completed capstone snapshot,
not a new measured experiment or a replacement for the historical studies'
source references. `main` stays at that snapshot during Stage 1. Your later
Stage 1 documentation commit belongs on `development/extraction-v2`.

Confirm that runtime code, existing tests and configuration have not changed:

```bash
git diff --exit-code capstone-complete -- src experiments tests requirements.txt pytest.ini .env.example .gitignore
```

Expected: no output and exit code zero. Existing subsystem tests remain active;
legacy experiment regressions are retained rather than deleted. The new
`benchmarks/extraction/README.md` is a separate documentation-only workspace.

## 2. Verify the environment and historical evidence

```bash
source .venv/bin/activate
python3 -m pip check
python3 docs/testing/verify_refactor_baseline.py
```

Expected:

```text
No broken requirements found.
PUBLISHED EVIDENCE OK: 115 unchanged files; 6 publication manifests
ORIGINAL ANALYSIS OK: 80 turns; full summary unchanged
INTEGRATED ANALYSIS OK: 960 turns; full summary unchanged
REFACTOR BASELINE OK: no inference requests or evidence writes
```

Use the existing dedicated verifier without `--check-source`. That optional flag
compares the pre-refactor implementation, not the newer capstone snapshot.
Do not regenerate historical hashes or initialize/migrate evidence databases.
The existing verifier uses the saved bundles and performs no model requests.

## 3. Run the existing automated regression suite

```bash
python3 -m pytest --collect-only -q
python3 -m pytest -q
```

Expected: **869 tests collected**; **851 passed, 18 skipped**. Elapsed time varies.
The skipped cases are 16 explicitly opt-in LAN cases and two opt-in hardware
timing checks. Do not pass `--run-lan`, `--run-storage-benchmark` or
`--run-retrieval-benchmark` for this stage. The ordinary suite uses synthetic
model responses and temporary storage, not the measured study or live models.
The [test inventory](../../tests/README.md) identifies the dedicated subsystem
scripts and focused alternatives; a successful full run is sufficient.

Stage 1 adds no application logic requiring another test module. The existing
suite and evidence verifier establish the unchanged software baseline.

## 4. Check workspace boundaries and documentation

```bash
git check-ignore data/experiments/extraction-v2/stage1-check.json .verification/extraction-v2/stage1-check.json .env
git diff --exit-code capstone-complete -- docs/results docs/figures docs/testing/refactor_baseline.json
git diff --check
git status --short
```

The first command checks path rules without creating files. Expected:

```text
data/experiments/extraction-v2/stage1-check.json
.verification/extraction-v2/stage1-check.json
.env
```

The two diff commands should print nothing and exit successfully. Review only:

- `README.md`: navigation to the new development work.
- `docs/development/extraction-v2.md`: boundary, constraints and eight-stage plan.
- `benchmarks/extraction/README.md`: the documentation-only benchmark workspace.
- This Stage 1 protocol.

No runnable benchmark, labeled corpus, admission policy, recovery feature,
backend adapter or batching code is delivered in Stage 1. Model evaluation will
require a separate execution decision after the relevant implementation passes
its offline verification.

## Acceptance record

Verified December 5, 2026:

- Dependency consistency: no broken requirements.
- Collection: **869 tests**.
- Full offline suite: **851 passed, 18 skipped in 90.99 seconds**.
- All **115 published evidence files** and **six publication manifests** match.
- Both complete historical summaries reproduce: **80** and **960** scored turns.
- All **58 local documentation links** resolve. The full experiment chronology
  and README's two main sections are preserved.
- Isolated verification left live source, evidence, private settings and runtime
  data unchanged. Only the four reviewed documents and authorized Git refs are
  applied as Stage 1 work.

`git cat-file -t capstone-complete` should print `tag`, confirming the annotated
preservation ref. No model-driven work was performed.

## 5. Commit and publish manually

After verification, stage only the four reviewed documents:

```bash
git add README.md docs/development/extraction-v2.md benchmarks/extraction/README.md docs/testing/extraction_v2_stage1.md
```

Suggested commit message:

```text
docs: establish extraction v2 development baseline

Preserve the completed capstone with a tag and development branch.
Separate the new extraction benchmark workspace from legacy study tools.
Document the eight-stage sequence, research boundary and Stage 1 checks.
Keep runtime behavior, tests and published evidence unchanged.
```

Commit that documentation on the development branch. The tag and branch are
local until you explicitly publish them. After committing, these commands
publish the intended refs without merging development changes into `main`:

```bash
git push -u origin development/extraction-v2
git push origin capstone-complete
```

No commit, push, model run or later stage starts automatically. Stop after
Stage 1 verification and review before proceeding to Stage 2.
