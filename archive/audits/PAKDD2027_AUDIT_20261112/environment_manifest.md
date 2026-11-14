# Environment manifest — Phase 1 audit

## 1. Declared environment of the audited release

From `paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/ENVIRONMENT_MANIFEST.json`
(recorded by the authors at `2026-11-02T18:26:10Z`):

| Component | Declared value |
|---|---|
| Python | 3.13.5 (tags/v3.13.5:6cb20a2, Jun 11 2025) MSC v.1943 64-bit |
| Executable | `C:\Python\python.exe` |
| Platform | Windows-11-10.0.26200-SP0 |
| pandas | 3.0.1 |
| numpy | 2.2.6 |
| scipy | 1.16.1 |
| pytest | 9.0.2 |
| pyarrow | 23.0.1 (task-local vendor) |
| matplotlib | 3.10.5 |
| openpyxl | 3.1.5 |
| Pillow | 11.3.0 |
| pypdf | 6.14.2 |
| pypdfium2 | 5.14.0 |
| requests | 2.32.4 |
| beautifulsoup4 | 4.13.5 |
| Arrow module | `…\PAKDD2027_HUMAN_LABEL_INTEGRATION_20261102T094734\vendor313\pyarrow\__init__.py` |

Import-order note carried from the manifest: task-local vendor paths must precede the
pandas import so pandas sees the supported pyarrow; no library safety patch was disabled.

## 2. Observed environment used for this audit

| Component | Observed value |
|---|---|
| Python | 3.13.5, `K:\VSEF NEW PAPER\.venv\Scripts\python.exe` |
| pandas | **3.1.0** (declared 3.0.1) — drift |
| numpy | **2.5.4** (declared 2.2.6) — drift |
| pyarrow | **26.0.0** (declared 23.0.1) — drift |
| openpyxl | **absent** in the venv; supplied transiently via `uv run --with openpyxl` (3.1.5) |
| pypdf | absent; supplied transiently via `uv run --with pypdf` for text-layer probing |
| pypdfium2 + pillow | absent; supplied transiently for PDF page rendering |
| `C:\Python\python.exe` | present but **cannot import pyarrow** — unusable for parquet |

`uv` 0.10.10 is available and was used for transient package injection. No package was
upgraded, installed into, or removed from the release or the repository venv.

## 3. Does the drift matter for Phase 1?

**No.** Phase 1 is a read-only recomputation from stored Parquet and CSV:

- Parquet decoding differs across pyarrow 23 → 26 only in metadata handling; the numeric
  arrays are unchanged, and every recomputed value matched the stored artifact to
  ≤ 9.45e-17 (MRL), 2.84e-14 (reference), and 0 exact mismatches on integer counts.
- pandas 3.0 → 3.1 includes a `groupby(...).agg("|".join)` coercion change that broke one
  probe script here (it raised on float cells); it did not affect any audited value.
- No floating-point tolerance near a boundary was involved: the worst deviation is
  9.71e-17 against a 1e-12 threshold, i.e. four orders of margin.

Therefore the Phase 1 conclusions are **not** environment-sensitive.

## 4. Does the drift matter for Phase 2?

**Yes, materially, if Phase 2 is authorised.** This repository has direct prior evidence
that it does. From the recorded V8.1 work on the sibling PIT benchmark:

> Under pandas 3.0.1, all tests and gate B passed but gate A
> `lagged_rolling_volatility_5_max_abs_error = 2.481176225229529e-09` exceeded the
> `1e-12` tolerance. Only a rerun under an isolated pandas **2.3.3** environment passed
> exactly.

That is the same class of failure — a rolling/grouped numeric kernel changing in a minor
release past a 1e-12 gate. The PAKDD release pins pandas 3.0.1 and was not executed by
this audit. Before any Phase 2 reproduction claim:

1. Build an isolated environment pinned to exactly the declared versions
   (pandas 3.0.1, numpy 2.2.6, pyarrow 23.0.1 from the task-local vendor).
2. Run the release's own 135 tests and `scripts/reproduce_check.py` there.
3. Compare against the sealed outputs at the declared tolerances.
4. Treat any tolerance breach as a finding, not as something to relax — the V8.1 history
   shows the breach was a real environment effect and was resolved by pinning, never by
   editing the threshold.

**A reproduction attempted in the current venv would not be attributable** to the release
and should not be reported as a PASS or a FAIL of it.

## 5. Available environment for a proper Phase 2 pin

The repository already contains a preserved, historically-validated environment used for
the related V8.1 reproduction:

```
C:\Users\luong\venv-pit-v81\Scripts\python.exe     Python 3.13.5, pandas 2.3.3, numpy 2.2.6
```

It is **not** the declared PAKDD environment (pandas 2.3.3 vs. 3.0.1) and must not be
substituted silently. It is listed here only as evidence that an isolated-environment
workflow is established practice in this repository and is available.

Constructing the correct `pandas==3.0.1 / numpy==2.2.6 / pyarrow==23.0.1` environment is
the first Phase 2 task if Phase 2 is approved.

## 6. Commands used

```bash
# audit build (transient openpyxl)
cd "K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112"
PYTHONDONTWRITEBYTECODE=1 uv run --project "K:/VSEF NEW PAPER" --with openpyxl \
  python -X utf8 audit_scripts/build_phase1.py

# manuscript reconciliation rerun
PYTHONDONTWRITEBYTECODE=1 "K:/VSEF NEW PAPER/.venv/Scripts/python.exe" -X utf8 \
  source_inventory/manuscript_source/PAKDD2027_LAB_FINAL_SOURCE/verification/reconcile.py \
  "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z" \
  source_inventory/manuscript_source/PAKDD2027_LAB_FINAL_SOURCE/main.tex \
  logs/independent_reconcile/RECONCILIATION_RERUN.csv

# PDF page rendering for image-only documents (transient)
uv run --with pypdfium2 --with pillow python -c "…"

# release seal re-verification (expected FAIL on README_REPRODUCE.md)
cd "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
PYTHONDONTWRITEBYTECODE=1 "K:/VSEF NEW PAPER/.venv/Scripts/python.exe" -X utf8 \
  scripts/seal_release.py --verify

# text-layer availability probe (transient)
uv run --with pypdf python -c "…"
```

`PYTHONDONTWRITEBYTECODE=1` is set throughout so that no `__pycache__` is written into the
sealed release — writing there would itself be a seal violation.
