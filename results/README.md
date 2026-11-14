# `results/` — published reference outputs

These files are **copies of the published research artefacts**, not outputs of a
reproduction run. They are here so a reader can inspect the paper's numbers without cloning
or executing the licensed pipeline.

| Directory | Files | Origin |
|---|---|---|
| `baseline/` | `FINAL_EVENT_LEVEL_OUTCOMES.csv`, `BASELINE_VS_FINAL.csv`, `MATCHED_EVENT_COMPARISON.csv`, `COMMON_SUPPORT_ANALYSIS.csv`, `SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv`, `FINAL_QC_ABLATIONS.csv` | `archive/releases/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/` |
| `robustness/` | `loso_summary.json`, `boundary_policy_cohort_stats.csv`, `evidence_quality_scenarios.csv` | `archive/experiments/PAKDD27_ROBUSTNESS_20261113/robustness/` |
| `ablations/` | `gate_summary.csv`, `gate_event_changes.csv`, `gate_mrl_differences.csv` | `archive/experiments/PAKDD27_FINAL_EXPERIMENTS_20261114/ABLATIONS/` |

Regenerated artefacts are written to `reproducibility/runs/` (git-ignored) and are never
placed here. Mixing the two would make a reproduction run indistinguishable from the
published record, which is exactly the confusion this separation exists to prevent.
