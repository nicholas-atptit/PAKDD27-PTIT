# Reproduction Instructions

**Environment** (as executed, 1 Nov 2026):

- Windows 11 Pro 10.0.26200
- Python 3.12.10, run through `uv 0.10.10` ephemeral environments
- pandas 2.3.3, numpy 2.4.4, pyarrow, matplotlib, pytest, tzdata

No packages were installed globally. There is no lockfile; the versions above are recorded in `logs/run_experiments.log`.

**Inputs (read-only)** are listed with SHA-256 in `outputs/INPUT_CHECKSUMS.csv`:

- the frozen release `paper_outputs/paper2_final_submission`;
- the A32B disclosure population;
- the V6 price panel and SCB overlay;
- the A32D rights audit.

## Commands (from this directory)

```bash
uv run --no-project --with "pandas<3" --with numpy --with pyarrow --with tzdata python scripts/run_experiments.py
```

```bash
uv run --no-project --with "pandas<3" --with numpy --with pyarrow --with matplotlib python scripts/make_figures.py
```

```bash
uv run --no-project --with "pandas<3" --with numpy --with pyarrow --with tzdata --with pytest python -m pytest tests -q -p no:cacheprovider --junitxml=logs/pytest_junit.xml
```

```bash
uv run --no-project --with "pandas<3" --with numpy --with pyarrow python scripts/population_pattern_counts.py
```

`run_experiments.py` takes about 22 s. It asserts that B0 reproduces the frozen release before writing corrected outputs.

## Held-out evaluation artifacts

These are fixed, not regenerated. The sample draw (`scripts/draw_heldout_sample.py`, seed 20261101) and the labels (`scripts/write_heldout_labels.py`) were produced once, after the ruleset v1.1 freeze. Hashes are in `config/RULESET_FREEZE_V1_1.txt`.

## Rule history

`logs/CHANGE_LOG.txt` and `config/RULESET_FREEZE_*.txt`:

- **v1.0:** semantic and canonicalization rules frozen before any corrected outcome.
- **v1.1:** canonicalization C5/C6 added after inspecting groupings.
- **v1.1.1:** C4 conflict guard, a unit-test bug fix; outputs byte-identical.

## Development scripts

`scripts/dev_*.py` are retained for transparency only. They printed intermediate diagnostics while rules were being developed. They are not part of the result pipeline.
