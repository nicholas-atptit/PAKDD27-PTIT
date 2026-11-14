# Reproducibility check

## Environment

| item | value |
|---|---|
| interpreter | 3.13.5 at `K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/env/pakdd2027-repro/Scripts/python.exe` |
| pandas / numpy / pyarrow | 3.0.1 / 2.2.6 / 23.0.1 (the release's declared pins) |
| auxiliary | matplotlib 3.10.5, scipy 1.16.1, openpyxl 3.1.5 (figures and workbooks only; no estimand depends on them) |
| working directory | `K:/PAKDD27_ROBUSTNESS_20261113` (additive; the release is read-only) |

## Re-execution map

| step | script | output |
|---|---|---|
| baseline reproduction | `scripts/01_verify_baseline.py` | `logs/baseline_reproduction_check.csv`, `logs/path_rebuild_check.csv` |
| R1 leave-one-security-out | `scripts/02_R1_loso.py` | `robustness/loso_*.csv`, `robustness/figures/*` |
| R2 boundary policy | `scripts/03_R2_boundary.py` | `robustness/boundary_policy_*` |
| R3 evidence quality | `scripts/04_R3_evidence.py` | `robustness/evidence_quality_*` |
| six gate ablations | `scripts/05_ablations.py` | `ablations/*` |
| R4 labels | `scripts/06_R4_labels.py` | `robustness/independent_label_*`, `robustness/human_annotation_queue.csv` |
| Section 6 reverification | `scripts/07_section6_verify.py` | `verification/section6_verification.csv` |
| case studies and propagation | `scripts/08_cases_and_propagation.py` | `READY_FOR_SUPERVISOR/case_study_analysis.md` |
| gate binding diagnostics | `scripts/09_gate_diagnostics.py` | `ablations/gate_binding_diagnostics.json` |
| documents | `scripts/10_generate_docs.py` | ablation and robustness markdown |
| supplementary PDF | `scripts/11_build_supplementary.py` | `manuscript/supplementary.pdf` |

Run from the release root so that the original modules resolve:

```
cd "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
$env:PYTHONDONTWRITEBYTECODE='1'
python -X utf8 K:/PAKDD27_ROBUSTNESS_20261113/scripts/05_ablations.py
```

The six ablation runs take about 12 s; the LOSO run with 31 bootstraps takes about 3 min;
everything else is under a minute.

## Determinism

- Bootstrap seed fixed at 2026110301, 2000 resamples, securities as the resampling unit.
- The paired bootstrap reproduces the archived interval to 1e-15 (mean) and 1e-14 (median),
  using the release's own seed and loop structure.
- Two independent RMST integrators agree to 0.0 on all four horizons.
- Every reported statistic is regenerated from the shipped panel; no value is transcribed.

## What was NOT rerun

- The document-acquisition step (network reacquisition of public sources). Captured bytes are used.
- The B0 historical pipeline itself. B0 is reproduced by re-summarising the preserved outcome table
  and by rebuilding its 34 paths from the panel, not by re-running the 2024-era code.
- Human annotation. No independent labels exist (see R4).
