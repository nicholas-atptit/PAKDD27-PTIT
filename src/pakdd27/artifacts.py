"""The declared deterministic artefacts of the final analysis.

Mirrors `repeat_final.ARTIFACTS` in the frozen release plus the figure manifest
entries, which `repeat_final` expands at runtime. Byte-identity of these files is
the release's own repeatability criterion.
"""
from __future__ import annotations

TABLES = [
    "FINAL_EVENT_REGISTRY.csv",
    "FINAL_EVENT_TIMELINE.csv",
    "FINAL_ANALYTICAL_COHORT.parquet",
    "FINAL_EVENT_LEVEL_OUTCOMES.csv",
    "SOURCE_TO_EVENT_LINEAGE.csv",
    "FINAL_CORRECTION_LEDGER.csv",
    "BASELINE_VS_FINAL.csv",
    "MATCHED_EVENT_COMPARISON.csv",
    "COMMON_SUPPORT_ANALYSIS.csv",
    "QC_FAILURE_MODE_EVIDENCE.csv",
    "FINAL_QC_ABLATIONS.csv",
    "SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv",
    "REGISTRY_COMPLETENESS_LIMITS.csv",
    "SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv",
    "RECOVERED_DOCUMENT_REVIEW.csv",
    "E4_FALSE_EXCLUSION_ESTIMATES.csv",
]

OUTPUTS = [
    "outputs/HISTORICAL_PATH_RECONSTRUCTION_CHECK.csv",
    "outputs/B0_RECONSTRUCTED_PATHS.parquet",
    "outputs/E4_PRICE_PATH_OBSERVATIONS.parquet",
    "outputs/COMMON_SUPPORT_SUMMARY.csv",
    "outputs/MATCHED_COMPARISON_SUMMARY.csv",
    "outputs/PAIRED_SECURITY_BOOTSTRAP.json",
    "outputs/SURVIVAL_CLUSTER_BOOTSTRAP.json",
    "outputs/FINAL_KM_CURVES.csv",
    "outputs/HEADLINE_ESTIMAND_DECISION.json",
    "outputs/ABLATION_MATCHED_PATH_DETAILS.csv",
    "outputs/FAILURE_CASE_LEDGER.csv",
    "outputs/CONDITIONAL_MISSING_SOURCE_BOUNDARY_EXPOSURE.csv",
    "outputs/FAMILY_DISPLAY_CROSSWALK.csv",
    "outputs/COHORT_COMPOSITION.csv",
    "outputs/E4_FRESH_INDEPENDENT_SAMPLE.csv",
    "outputs/E4_PROBABILITY_SAMPLE_REASSESSMENT_176.csv",
    "outputs/E4_NONPROBABILITY_TRACING_REVIEW.csv",
    "figures/FIGURE_MANIFEST.csv",
]

DETERMINISTIC = TABLES + OUTPUTS

# Restricted by-product of the licensed panel: regenerated, never committed.
RESTRICTED_DERIVED = [
    "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet",
    "outputs/E4_PRICE_PATH_OBSERVATIONS.parquet",
    "outputs/B0_RECONSTRUCTED_PATHS.parquet",
]

STEPS = [
    "assemble_evidence.py",
    "run_e4.py",
    "evaluate_e4.py",
    "build_chronology.py",
    "final_analysis.py",
    "build_failure_evidence.py",
    "make_final_figures.py",
]

ROBUSTNESS_STEPS = [
    ("build_context.py", "context"),
    ("verify_baseline.py", "R0_baseline_gate"),
    ("r1_loso.py", "R1_leave_one_security_out"),
    ("r2_boundary.py", "R2_boundary_policy"),
    ("r3_evidence.py", "R3_evidence_quality"),
    ("r4_labels.py", "R4_independent_labels"),
    ("independent_r2.py", "R2_independent_implementation"),
    ("independent_r3.py", "R3_independent_implementation"),
]

ABLATION_STEPS = [
    ("ablations.py", "six_gate_removal"),
    ("ablations_gate_table.py", "six_gate_paper_table"),
]
