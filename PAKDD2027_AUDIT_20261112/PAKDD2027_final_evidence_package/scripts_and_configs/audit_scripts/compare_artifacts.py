"""Compare reproduced artifacts against the sealed originals, byte for byte."""
import hashlib
import os

import pandas as pd

REL = r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
REP = r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112\reproduced_outputs\run1_workspace"
AUD = r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112"


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# The release's own deterministic-artifact list (scripts/reproduce_check.py).
ENGINE = [
    "E4_CORRECTED_EVENT_REGISTRY.csv", "E4_CORRECTED_CANONICAL_GROUPS.csv",
    "E4_CORRECTED_EVENT_TIMELINE.csv", "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet",
    "E4_CORRECTED_OUTCOME_COHORT.parquet", "E4_EVENT_LEVEL_OUTCOMES.csv",
    "RECOVERED_DOCUMENT_REVIEW.csv", "SOURCE_SUPPORTED_CORRECTIONS.csv",
    "SOURCE_MISSING_RESIDUAL.csv", "EVENT_CLASSIFICATION_RECONCILIATION.csv",
    "BASELINE_VS_E4_RESULTS.csv", "E4_QC_DETECTION_RESULTS.csv",
    "E4_QC_ABLATION_RESULTS.csv", "E4_FALSE_EXCLUSION_ESTIMATES.csv",
    "E4_SURVIVAL_IDENTIFIABILITY.csv", "E4_EVENT_LEVEL_IMPACT_ATTRIBUTION.csv",
    "outputs/E4_PRICE_PATH_OBSERVATIONS.parquet", "outputs/E4_KM_CURVES.csv",
    "outputs/E4_MARKET_RESULTS.csv", "outputs/E4_SECURITY_CLUSTER_BOOTSTRAP.json",
    "outputs/E4_PROBABILITY_SAMPLE_REASSESSMENT_176.csv",
    "outputs/E4_NONPROBABILITY_TRACING_REVIEW.csv", "outputs/E4_FRESH_INDEPENDENT_SAMPLE.csv",
    "outputs/E4_OBSERVED_DISTINCT_OMITTED_EVENTS.csv",
    "outputs/E4_UNDERLYING_EVENT_MATCHED_EFFECTS.csv",
    "outputs/E4_MATCHED_AND_COMPOSITION_SUMMARY.csv",
    "outputs/E4_LEGAL_PROCESS_CHRONOLOGY_TRACE.csv",
    "outputs/E4_SOURCE_BACKED_EVENT_STAGE_CHRONOLOGY.csv",
    "outputs/E4_SOURCE_IDENTITY_PAIR_EVALUATION.csv",
    "outputs/E4_HISTORICAL_BLANK_ID_REPAIR.csv", "outputs/HISTORICAL_BASELINE_CONSISTENCY.csv",
]

# Finalisation-layer artifacts the manuscript actually cites.
FINAL = [
    "FINAL_EVENT_REGISTRY.csv", "FINAL_EVENT_TIMELINE.csv", "FINAL_EVENT_LEVEL_OUTCOMES.csv",
    "BASELINE_VS_FINAL.csv", "MATCHED_EVENT_COMPARISON.csv", "COMMON_SUPPORT_ANALYSIS.csv",
    "FINAL_QC_ABLATIONS.csv", "QC_FAILURE_MODE_EVIDENCE.csv",
    "SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv", "SOURCE_TO_EVENT_LINEAGE.csv",
    "SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv", "FINAL_CORRECTION_LEDGER.csv",
    "outputs/FINAL_KM_CURVES.csv", "outputs/COHORT_COMPOSITION.csv",
    "outputs/COMMON_SUPPORT_SUMMARY.csv", "outputs/MATCHED_COMPARISON_SUMMARY.csv",
    "outputs/SURVIVAL_CLUSTER_BOOTSTRAP.json", "outputs/PAIRED_SECURITY_BOOTSTRAP.json",
    "outputs/FINAL_COMPLETION_AUDIT.csv", "outputs/HISTORICAL_PATH_RECONSTRUCTION_CHECK.csv",
    "FINAL_ANALYTICAL_COHORT.parquet", "FINAL_SCOPE_CLOSEOUT.csv",
    "REGISTRY_COMPLETENESS_LIMITS.csv", "FINAL_EVENT_REGISTRY.csv",
]


def main():
    rows, seen = [], set()
    for lst, tag in ((ENGINE, "engine"), (FINAL, "final")):
        for a in lst:
            if a in seen:
                continue
            seen.add(a)
            po = os.path.join(REL, a.replace("/", os.sep))
            pr = os.path.join(REP, a.replace("/", os.sep))
            eo, er = os.path.isfile(po), os.path.isfile(pr)
            ho = sha(po) if eo else ""
            hr = sha(pr) if er else ""
            ident = bool(ho) and ho == hr
            status = "IDENTICAL" if ident else (
                "MISSING_ORIG" if not eo else ("MISSING_REPRO" if not er else "DIFFERS"))
            rows.append(dict(artifact=a, layer=tag, orig_exists=eo, rep_exists=er,
                             orig_sha=ho, rep_sha=hr, identical=ident, status=status))

    D = pd.DataFrame(rows)
    out = os.path.join(AUD, "logs", "run1_artifact_bytes.csv")
    D.to_csv(out, index=False)

    print(f"=== BYTE-IDENTITY: {len(D)} declared deterministic artifacts ===")
    print(D.status.value_counts().to_string())
    print()
    for st in ("IDENTICAL", "DIFFERS", "MISSING_REPRO", "MISSING_ORIG"):
        sub = D[D.status == st]
        if len(sub):
            print(f"--- {st} ({len(sub)}) ---")
            print(sub[["artifact", "layer"]].to_string(index=False))
            print()
    print("written:", out)


if __name__ == "__main__":
    main()
