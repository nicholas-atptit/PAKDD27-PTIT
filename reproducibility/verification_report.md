# Verification report

- generated: 2026-11-14T13:56:25+00:00
- overall status: **PASS**
- expected results sha256: `7299e0b54a382f0a677bdd84b64833cbb50db18113d6a320b9e09d66675ceff9`
- workspace: `/research/work/release`

## Status tally

| status | count |
|---|---:|
| DIFFERS_FROM_PUBLISHED_BYTES | 50 |
| NOT_ESTABLISHED | 3 |
| NOT_IDENTIFIED | 4 |
| PASS | 137 |

## Non-PASS experiments

| experiment | expected | reproduced | difference | tolerance |
|---|---|---|---|---|
| main.km_recovery_100 | None | None | None | 1e-12 |
| main.rmst_100 | None | None | None | 1e-12 |
| main.bootstrap_recovery_100_ci_lo | None | None | None | 1e-12 |
| main.bootstrap_recovery_100_ci_hi | None | None | None | 1e-12 |
| robustness.r4.independent_label_accuracy | None | None | None | exact |
| robustness.r4.independent_annotators | 1 | 1 | None | exact |
| robustness.r4.annotation_queue_items | 95 | 95 | None | exact |

## Artefacts whose bytes differ from the published run

- `BASELINE_VS_FINAL.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `COMMON_SUPPORT_ANALYSIS.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `E4_FALSE_EXCLUSION_ESTIMATES.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `FINAL_ANALYTICAL_COHORT.parquet` — DIFFERS_FROM_PUBLISHED_BYTES
- `FINAL_CORRECTION_LEDGER.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `FINAL_EVENT_LEVEL_OUTCOMES.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `FINAL_EVENT_REGISTRY.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `FINAL_EVENT_TIMELINE.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `FINAL_QC_ABLATIONS.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `MATCHED_EVENT_COMPARISON.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `QC_FAILURE_MODE_EVIDENCE.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `RECOVERED_DOCUMENT_REVIEW.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `REGISTRY_COMPLETENESS_LIMITS.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `SOURCE_TO_EVENT_LINEAGE.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `figures/FIGURE_MANIFEST.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `figures/figure1_pipeline_data.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `figures/figure2_failure_taxonomy_data.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `figures/figure3_cohort_composition_data.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `figures/figure4_matched_impact_data.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `figures/figure5_qc_ablations_data.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `figures/figure6_recovery_support_data.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `figures/figure1_pipeline.png` — DIFFERS_FROM_PUBLISHED_BYTES
- `figures/figure1_pipeline.svg` — DIFFERS_FROM_PUBLISHED_BYTES
- `figures/figure2_failure_taxonomy.png` — DIFFERS_FROM_PUBLISHED_BYTES
- `figures/figure2_failure_taxonomy.svg` — DIFFERS_FROM_PUBLISHED_BYTES
- `figures/figure3_cohort_composition.png` — DIFFERS_FROM_PUBLISHED_BYTES
- `figures/figure3_cohort_composition.svg` — DIFFERS_FROM_PUBLISHED_BYTES
- `figures/figure4_matched_impact.png` — DIFFERS_FROM_PUBLISHED_BYTES
- `figures/figure4_matched_impact.svg` — DIFFERS_FROM_PUBLISHED_BYTES
- `figures/figure5_qc_ablations.png` — DIFFERS_FROM_PUBLISHED_BYTES
- `figures/figure5_qc_ablations.svg` — DIFFERS_FROM_PUBLISHED_BYTES
- `figures/figure6_recovery_support.png` — DIFFERS_FROM_PUBLISHED_BYTES
- `figures/figure6_recovery_support.svg` — DIFFERS_FROM_PUBLISHED_BYTES
- `outputs/ABLATION_MATCHED_PATH_DETAILS.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `outputs/COHORT_COMPOSITION.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `outputs/COMMON_SUPPORT_SUMMARY.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `outputs/CONDITIONAL_MISSING_SOURCE_BOUNDARY_EXPOSURE.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `outputs/E4_FRESH_INDEPENDENT_SAMPLE.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `outputs/E4_NONPROBABILITY_TRACING_REVIEW.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `outputs/E4_PROBABILITY_SAMPLE_REASSESSMENT_176.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `outputs/FAILURE_CASE_LEDGER.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `outputs/FAMILY_DISPLAY_CROSSWALK.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `outputs/FINAL_KM_CURVES.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `outputs/HEADLINE_ESTIMAND_DECISION.json` — DIFFERS_FROM_PUBLISHED_BYTES
- `outputs/HISTORICAL_PATH_RECONSTRUCTION_CHECK.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `outputs/MATCHED_COMPARISON_SUMMARY.csv` — DIFFERS_FROM_PUBLISHED_BYTES
- `outputs/PAIRED_SECURITY_BOOTSTRAP.json` — DIFFERS_FROM_PUBLISHED_BYTES
- `outputs/SURVIVAL_CLUSTER_BOOTSTRAP.json` — DIFFERS_FROM_PUBLISHED_BYTES
