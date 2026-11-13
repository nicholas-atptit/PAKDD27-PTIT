"""Materialise a sealed-release-shaped flat layout from repository files only.

The shipped tests index the sealed release's FLAT root layout
(e.g. ROOT/'MATCHED_EVENT_COMPARISON.csv', ROOT/'outputs/...', ROOT/'inputs/...'),
whereas the repository redistributes the same tables under semantic
subdirectories (results/, data/processed/, data/final_cohort/, data/metadata/,
evidence/provenance/, evidence/source_manifest/).  This script copies repo files
to the flat locations the tests expect, using pure basename matching, so that the
test suite can be evaluated on its merits rather than on layout mismatch.

Nothing is invented: a flat target is created only if a repo file of that basename
exists.  Every unresolvable target is reported as UNRESOLVED.
"""
import json
import shutil
import sys
from pathlib import Path

SRC = Path(sys.argv[1])          # repo copy
DST = Path(sys.argv[2])          # flat harness root
REPORT = Path(sys.argv[3])

# Basenames the shipped tests read straight off ROOT (flat root).
ROOT_FLAT = [
    "E4_CORRECTED_EVENT_REGISTRY.csv", "E4_CORRECTED_OUTCOME_COHORT.parquet",
    "E4_EVENT_LEVEL_OUTCOMES.csv", "E4_SURVIVAL_IDENTIFIABILITY.csv",
    "FINAL_EVENT_REGISTRY.csv", "FINAL_EVENT_TIMELINE.csv",
    "FINAL_EVENT_LEVEL_OUTCOMES.csv", "FINAL_ANALYTICAL_COHORT.parquet",
    "MATCHED_EVENT_COMPARISON.csv", "COMMON_SUPPORT_ANALYSIS.csv",
    "BASELINE_VS_E4_RESULTS.csv", "BASELINE_VS_FINAL.csv",
    "SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv",
    "SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv",
    "QC_FAILURE_MODE_EVIDENCE.csv", "FINAL_QC_ABLATIONS.csv",
    "PAKDD_AUTHOR_RESULTS_HANDOFF.md", "RECOVERED_DOCUMENT_REVIEW.csv",
    "SOURCE_TO_EVENT_LINEAGE.csv",
    # withheld licensed / document-byte artefacts (expected unresolvable)
    "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet",
]
# Files the tests read under ROOT/'outputs/'
OUTPUTS = [
    "E4_PRICE_PATH_OBSERVATIONS.parquet", "B0_RECONSTRUCTED_PATHS.parquet",
    "E4_PROBABILITY_SAMPLE_REASSESSMENT_176.csv",
    "E4_NONPROBABILITY_TRACING_REVIEW.csv", "E4_FRESH_INDEPENDENT_SAMPLE.csv",
    "HISTORICAL_BASELINE_CONSISTENCY.csv",
    "HISTORICAL_PATH_RECONSTRUCTION_CHECK.csv",
    "MATCHED_COMPARISON_SUMMARY.csv", "CLAIM_EVIDENCE_MATRIX.csv",
    "E4_UNDERLYING_EVENT_MATCHED_EFFECTS.csv",
    "HEADLINE_ESTIMAND_DECISION.json", "ABLATION_MATCHED_PATH_DETAILS.csv",
    "E4_HISTORICAL_BLANK_ID_REPAIR.csv",
]
INPUTS = ["label.xlsx", "HUMAN_AI_LABEL_COMPARISON.csv",
          "HUMAN_INFORMED_EVENT_LEVEL_OUTCOMES.csv"]
_FIGS = [(1, "pipeline"), (2, "failure_taxonomy"), (3, "cohort_composition"),
         (4, "matched_impact"), (5, "qc_ablations"), (6, "recovery_support")]
FIGURES = (["FIGURE_MANIFEST.csv", "VISUAL_QA.json"]
           + [f"figure{i}_{n}_data.csv" for i, n in _FIGS]
           + [f"figure{i}_{n}.{e}" for i, n in _FIGS for e in ("pdf", "png", "svg")])
EVIDENCE = ["DOCUMENT_MANIFEST.csv", "ADDITIONAL_PUBLIC_DISCLOSURE_INTAKE.csv",
            "FINAL_PRESERVATION_VERIFICATION.json",
            "ANALYSIS_INPUT_CHECKSUMS.csv"]

TARGETS = (
    [(b, Path(b)) for b in ROOT_FLAT]
    + [(b, Path("outputs") / b) for b in OUTPUTS]
    + [(b, Path("inputs") / b) for b in INPUTS]
    + [(b, Path("figures") / b) for b in FIGURES]
    + [(b, Path("evidence") / b) for b in EVIDENCE]
)

# index every repo file by basename
index = {}
for p in SRC.rglob("*"):
    if p.is_file() and "__pycache__" not in p.parts:
        index.setdefault(p.name, []).append(p)

placed, unresolved, ambiguous = [], [], []
for name, rel in TARGETS:
    hits = index.get(name, [])
    if not hits:
        unresolved.append(str(rel))
        continue
    if len(hits) > 1:
        ambiguous.append({"target": str(rel), "candidates": [str(h.relative_to(SRC)) for h in hits]})
    dst = DST / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(hits[0], dst)
    placed.append({"target": str(rel), "from": str(hits[0].relative_to(SRC))})

REPORT.write_text(json.dumps({
    "placed": placed, "unresolved": unresolved, "ambiguous": ambiguous,
    "placed_n": len(placed), "unresolved_n": len(unresolved),
}, indent=2), encoding="utf-8")
print(f"placed={len(placed)} unresolved={len(unresolved)}")
for u in unresolved:
    print("  UNRESOLVED", u)
