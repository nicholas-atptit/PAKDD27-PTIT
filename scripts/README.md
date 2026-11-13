# scripts/

Operational entry points and audit tooling.

The research pipeline itself lives in [`../src/`](../src/), not here — `src/` occupies the
position the sealed release's `scripts/` directory occupied, so that `common.py`'s
`ROOT = Path(__file__).resolve().parents[1]` still resolves to the repository root and no
import or relative-path semantics change. Renaming or re-nesting the pipeline code would
break reproducibility.

## What is where

| Task | Command |
|---|---|
| Run the shipped test suite | `python -m pytest tests/ -q --basetemp=./_t` |
| Run the four validation suites (52+19+31+33 = 135) | `python src/validation/run_validation.py` |
| Compare a re-run against the sealed artifacts | `python src/validation/reproduce_check.py` |
| Confirm determinism across runs | `python src/validation/repeat_final.py` |
| Verify the release manifest (1,072 entries) | `python src/validation/verify_preservation.py` |
| Recompute every event-level MRL | `python src/outcome_construction/e4_measure.py` *(blocked — licensed price panel)* |
| Full pipeline | `python src/run_finalization.py` *(blocked — licensed price panel + source documents)* |

Audit scripts (secret scan, manifest verification, repository build, supervisor packaging) are
kept with the audit records under
[`../audit/independent_review/scripts/`](../audit/independent_review/scripts/) rather than here,
so that the provenance of each audit artefact stays next to the artefact.

## Before you run anything

Read [`../REPRODUCIBILITY.md`](../REPRODUCIBILITY.md) — it states precisely which steps work
from this repository alone and which require the licence-restricted price panel.

**Never execute the pipeline inside a sealed release directory.** Both
`src/validation/reproduce_check.py` and `src/validation/seal_release.py` write into the tree they
are given. Work on a path-substituted copy.
