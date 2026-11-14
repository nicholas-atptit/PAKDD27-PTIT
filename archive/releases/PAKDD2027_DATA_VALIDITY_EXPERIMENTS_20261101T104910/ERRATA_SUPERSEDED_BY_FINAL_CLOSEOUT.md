# Errata: statements superseded by `FINAL_CLOSEOUT_20261101T143506/`

The reports in this workspace root, and `outputs/` (ruleset v1.1.1), are kept unchanged as the historical record. The statements below are **withdrawn or corrected**. For current values use `FINAL_CLOSEOUT_20261101T143506/FINAL_CORRECTED_RESULTS.md`, which is generated from the closeout CSVs.

| # | Earlier statement (location) | Status | Correction |
|---|---|---|---|
| 1 | B5 "Recovery@100 93.94% [82.38, 98.92]" (`DATA_VALIDITY_AND_DOWNSTREAM_INTEGRITY_REPORT.md` §8; `DOWNSTREAM_ESTIMATE_IMPACT.md` §1; `PAKDD_APPLIED_EMPIRICAL_CONTRIBUTION.md` claim 5; `outputs/BASELINE_VS_CORRECTED_RESULTS.csv`) | **Withdrawn** | Not identifiable. The B5 KM risk set is exhausted by a censoring at t = 60 with S(60) = 6.06%. Recovery@100 ∈ [93.94%, 100%]. **Recovery@60** = 93.94% [82.38%, 98.92%] is identified. The same applies to B5-strict and to every B5 ablation with corrected boundaries. |
| 2 | "RMST100 not supported: no corrected path is still unrecovered at 100 observations" | **Corrected reasoning** | Survival does not reach 0 before 100. The risk set is exhausted by censoring at 60, so S(t) is unidentified on (60, 100]. RMST100 ∈ [7.73, 10.15]. |
| 3 | "≈590 (SE 431) qualifying rejected disclosures" (`QC_EVIDENCE_COVERAGE.md`; main report §7; `FALSE_EXCLUSION_ESTIMATE.json`) | **Superseded** | One record (MISC; stratum weight 429.25) now requires human review, and PGAS is a generic label that is not sufficient under the ontology. After source review: 148.2 qualifying disclosures (SE 38.7); about 92.0 omitted distinct events (SE 30.8). The 9 zero-hit strata (24,809 records) are not bounded: the per-stratum Clopper–Pearson upper limit is 0.265 each. |
| 4 | Ablation and robustness tables quoting B5-family Recovery@100 values | **Superseded** | Closeout `outputs/QC_ABLATION_RESULTS.csv` reports NaN where the value is not identified. |
| 5 | Frozen manuscript Table 6, Thailand Recovery@100 93.47% (not previously flagged) | **New finding** | Not identifiable: the Thai sample's last time is a censoring at 60 with S = 6.53%. |
| 6 | Semantic "detection effectiveness" figures | **Status clarified** | All are AI-label (provisional) results; there are no human labels. Only the price-gate results (QC7, QC8) rest on independent evidence. |

## Code changes since `outputs/` was generated (all logged in `logs/CHANGE_LOG.txt`)

- `vdq/estimands.py`: KM/RMST identifiability (VDQ-QC-1.2.0).
- `vdq/registry_qc.py`: rules C1–C3 can now be switched by parameter. With the existing parameter files the behaviour is identical.
- `scripts/run_experiments.py`: output directory argument; identifiability fields added; bootstrap at the identifiable horizon.
- `tests/test_vdq.py`: identifiability test added (19 tests).

Because of these changes, the root `SHA256SUMS.txt` no longer matches the files listed above. The closeout directory has its own manifest.
