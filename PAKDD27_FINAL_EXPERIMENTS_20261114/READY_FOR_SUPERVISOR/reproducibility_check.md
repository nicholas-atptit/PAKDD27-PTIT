# Reproducibility check

## Environment

| item | value |
|---|---|
| interpreter | `K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/env/pakdd2027-repro/Scripts/python.exe` (CPython 3.13.5) |
| pandas / numpy / pyarrow | 3.0.1 / 2.2.6 / 23.0.1 |
| sealed release | `paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`, 1,072 manifest entries |

## What ran, and where the evidence is

| step | script | log | outputs |
|---|---|---|---|
| data recovery | `DATA_RECOVERY/recover_inputs.py` | - | `DATA_RECOVERY_MANIFEST.csv` |
| R2 boundary policy | `scripts_and_configs/R2_reproduction_script.py` | `execution_logs/R2.log` | `robustness/R2_BOUNDARY/` |
| R3 evidence quality | `scripts_and_configs/R3_independent_reproduction.py` | `execution_logs/R3.log` | `robustness/R3_EVIDENCE/` |
| R4 labels | `robustness/R4_LABELS/build_r4.py` | - | `robustness/R4_LABELS/` |
| six ablations | `scripts_and_configs/run_ablations.py` | `execution_logs/ABLATIONS.log` | `ablations/` |

## Integrity

- Release unchanged: 1,071 of 1,072 manifest files byte-identical; the one difference is the
  authors' pre-existing post-seal README edit.
- The ablation run builds the project registry, which writes four artifacts into the release
  directory; those writes were intercepted into `ablations/supporting_artifacts/configs/../logs/`
  and the release was re-verified afterwards.
- Independent recomputation: 262 MRL values at 0.0 difference, 34 rebuilt paths at 0.0.
- Two external validators re-derived the R2/R3 and ablation/label results with their own code; see
  `validation/`.

## Determinism

Bootstrap seed 2026110301, 2000 security-cluster replicates, in both R2 and R3. Two RMST
integrators agree exactly at all four horizons.
