"""Emit outputs/repro_from_repo.json: the per-check classification register.

Classes
  A  FRESHLY REPRODUCED from repository contents by this audit
  B  REPRODUCIBLE ONLY WITH LICENSED / MISSING INPUTS (named)
  C  INHERITED FROM PRIOR EXECUTION LOGS (not re-executed here)
  D  NOT INDEPENDENTLY REPRODUCIBLE (reason given)

Counts are computed from the register, never hand-tallied.
"""
import json
from pathlib import Path

OUT = Path(r"K:\VSEF NEW PAPER\PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112\outputs\repro_from_repo.json")

CHECKS = [
    # ---------------- A: freshly reproduced ----------------
    dict(id="A01", cls="A", what="src/ compiles cleanly",
         detail="python -m compileall src -> 0 syntax errors across 32 modules. Note: compiles != imports; only 6 of 32 import cleanly with sys.path=src/ (see D02).",
         verdict="PASS"),
    dict(id="A02", cls="A", what="Final cohort cardinality 34 / 27 / 4",
         detail="34 outcome records, 27 securities, 4 markets (Indonesia, Malaysia, Thailand, Vietnam) from data/processed/final_cohort/FINAL_EVENT_LEVEL_OUTCOMES.csv condition=FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS.",
         verdict="MATCHES CLAIM"),
    dict(id="A03", cls="A", what="Median MRL -16.9953%",
         detail="recomputed -0.16995324409356288 fraction = -16.9953%.", verdict="MATCHES CLAIM"),
    dict(id="A04", cls="A", what="Mean MRL -16.5791%",
         detail="recomputed -0.16579051492937452 fraction = -16.5791%.", verdict="MATCHES CLAIM"),
    dict(id="A05", cls="A", what="Q25 -25.1504% and Q75 -2.7148%",
         detail="recomputed -25.1504% and -2.7148% (linear interpolation, n=34).", verdict="MATCHES CLAIM"),
    dict(id="A06", cls="A", what="18 source-linked matched pairs on 14 securities",
         detail="MATCHED_EVENT_COMPARISON.csv match_scope=SOURCE_LINKED_UNDERLYING_EVENT -> 18 rows, all membership=MATCHED, 18 distinct underlying_event_id, 14 distinct security_id.",
         verdict="MATCHES CLAIM"),
    dict(id="A07", cls="A", what="Ablation cohort sizes 56/38/34/34/34/32",
         detail="FINAL_WITHOUT_SEMANTIC 56, FINAL_WITHOUT_CANONICAL 38, FINAL_WITHOUT_PRICE_CLOCK 34, FINAL_WITHOUT_REFERENCE 34, FINAL_WITHOUT_CORP_ACTION 34, FINAL_WITHOUT_BOUNDARIES 32. Cross-agrees with the n column of FINAL_QC_ABLATIONS.csv.",
         verdict="MATCHES CLAIM"),
    dict(id="A08", cls="A", what="33 analysis episodes vs 34 event ids",
         detail="34 distinct event_id, 33 distinct analysis_episode_id; the single shared episode is SEC-4b2f559ab8f407c2d5d0eba5|2025-08-22 (TPIPL, V9EVT-5928ab7bdb9fd4c1aa8cfada + V9EVT-770f8f78b970ccbd1b6f6fb6).",
         verdict="MATCHES CLAIM"),
    dict(id="A09", cls="A", what="2 of 34 strictly source-confirmed; registry outcome_eligible=34",
         detail="condition FINAL_STRICT_SOURCE_CONFIRMED has 2 rows, both inside the main cohort; FINAL_EVENT_REGISTRY.csv outcome_eligible=true on exactly 34 of 359 rows.",
         verdict="MATCHES CLAIM"),
    dict(id="A10", cls="A", what="Paired MRL delta arithmetic identity",
         detail="final_mrl - historical_mrl == paired_mrl_delta for all 18 pairs, max abs residual 8.33e-17.",
         verdict="PASS"),
    dict(id="A11", cls="A", what="Ablation matched denominators reproduce from path details",
         detail="All 6 conditions: len(ABLATION_MATCHED_PATH_DETAILS[condition]) == matched_records and mean(paired_mrl_delta) matches mean_paired_mrl_delta to 1e-9.",
         verdict="PASS"),
    dict(id="A12", cls="A", what="Survival risk-set partition identity",
         detail="recovered_before + censored_before + at_risk_start == n for all 16 rows across horizons 1/2/5/10/20/40/60/100 in SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv.",
         verdict="PASS"),
    dict(id="A13", cls="A", what="17 of 52 shipped tests pass on a repaired layout",
         detail="In an isolated copy with config/ materialised from configs/ and a flat ROOT harness built from repo files only, 17 tests pass before any price/document data is needed (e.g. test_missing_pair_not_matching, test_reciprocal_q5_and_transitivity, test_proposed_petitions, test_km_ties_risk_sets, test_boundaries_strictly_later_and_rebuilt).",
         verdict="PASS"),

    # ---------------- B: licensed / missing inputs ----------------
    dict(id="B01", cls="B", what="Per-observation event window prices (2 tests)",
         detail="test_valid_reference_and_observation_clock and test_independent_event_outcome_reproduction ERROR at fixture setup on outputs/E4_PRICE_PATH_OBSERVATIONS.parquet (313,059 bytes, sha256 89c72aeae5f767735ebc8c69b7c58edcde2121dbde4cd01fa4cfc62aeb837c15). Withheld as licensed market data.",
         blocker="outputs/E4_PRICE_PATH_OBSERVATIONS.parquet", verdict="BLOCKED"),
    dict(id="B02", cls="B", what="B0 reconstructed paths (1 test)",
         detail="test_common_window_values_recomputed_from_observed_prices fails on outputs/B0_RECONSTRUCTED_PATHS.parquet (62,943 bytes, sha256 6ce4f17aa12375cccf4d7a2f740e9ef2f7ddec3efbe8a5924ceacacbae8edc3d). Withheld as licensed market data.",
         blocker="outputs/B0_RECONSTRUCTED_PATHS.parquet", verdict="BLOCKED"),
    dict(id="B03", cls="B", what="Row-level price panel / end-to-end pipeline rerun",
         detail="run_e4.py writes E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet (14,398,748 bytes) from FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet (14,249,923 bytes, sha256 f357219c8483e2564f52c75c70d2dd6333b0a8550d217857e420227293c93848) plus a Yahoo SCB overlay CSV. Neither is in the repo; src/canonicalization/io.py line 10 also hardcodes an absolute K:/VSEF NEW PAPER root. A third party must supply their own HOSE/IDX/SET/Bursa entitlement.",
         blocker="E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet / FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet", verdict="BLOCKED"),
    dict(id="B04", cls="B", what="Third-party document bytes (3 tests)",
         detail="test_source_document_bytes_and_mapping, test_all_original_recovered_documents_reviewed and test_report_regeneration_handles_existing_numeric_enrichment_columns fail on RECOVERED_DOCUMENT_REVIEW.csv, which is absent from the repo and not in the exclusion register despite being present in the sealed release (173,441 bytes). Its rows embed document sha256s and evidence/pages/*.jpg paths, so it needs the 314 withheld PDFs/text/images.",
         blocker="RECOVERED_DOCUMENT_REVIEW.csv (+ evidence/documents/, evidence/text/, evidence/pages/)", verdict="BLOCKED"),
    dict(id="B05", cls="B", what="Source-to-event lineage (1 test)",
         detail="test_later_context_does_not_masquerade_as_exact_initial_source fails on SOURCE_TO_EVENT_LINEAGE.csv (99,466 bytes in sealed release), which maps document_sha256 to event_id and cannot be rebuilt without the document bytes.",
         blocker="SOURCE_TO_EVENT_LINEAGE.csv", verdict="BLOCKED"),
    dict(id="B06", cls="B", what="run_validation.py full 4-suite run",
         detail="After repairing sys.path, config/ and logs/, the E4 suite runs (52 tests) but the other three suites resolve to K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_DATA_VALIDITY_EXPERIMENTS_20261101T104910/tests, .../PAKDD2027_HUMAN_LABEL_INTEGRATION_20261102T094734/tests and .../PAKDD2027_SOURCE_ONTOLOGY_RECONCILIATION_20261102T120436/tests via configs/run_v1.json. Those trees are not distributed. Here HISTORICAL 19, HUMAN_INTEGRATION 31, SOURCE_RECONCILIATION_COPY 33 pass only because the sealed release exists on this host; they cannot pass on a fresh clone.",
         blocker="configs/run_v1.json -> three external release trees (historical / human_release / source_reconciliation)", verdict="BLOCKED"),

    # ---------------- C: inherited ----------------
    dict(id="C01", cls="C", what="'114-test' sealed E4 suite",
         detail="Quoted in docs/README_REPRODUCE_ORIGINAL.md from evidence/SEALED_E4_RECONCILIATION.json. Not re-executed here: the shipped tests/ tree holds 52 tests, and the 114 figure covers the sealed release's tests/ plus its legacy suites. No test count of 114 is observable from repo contents.",
         verdict="INHERITED NOT RE-EXECUTED"),
    dict(id="C02", cls="C", what="2567 protected files / 2991 sealed files",
         detail="Claimed by evidence/FINAL_PRESERVATION_VERIFICATION.json and docs/. The guarded artefacts are not in the repo, so only the receipt is readable; the count is inherited, not recomputed.",
         verdict="INHERITED NOT RE-EXECUTED"),
    dict(id="C03", cls="C", what="Byte-identical repeatability of regenerated tables",
         detail="results/final/FINAL_REPEATABILITY.json and outputs/FINAL_REPEATABILITY_ARTIFACTS.csv assert byte equality from a prior run in the sealed workspace. Re-executing needs the licensed panel and does not happen here.",
         verdict="INHERITED NOT RE-EXECUTED"),
    dict(id="C04", cls="C", what="audit/ phase verdicts and independent-review findings",
         detail="audit/phase1..phase3, audit/independent_review and READY_FOR_SUPERVISOR records are assertions of earlier execution, read but not re-derived.",
         verdict="INHERITED NOT RE-EXECUTED"),

    # ---------------- D: not independently reproducible ----------------
    dict(id="D01", cls="D", what="11 derived tables absent from repo AND from the exclusion register",
         detail="E4_PROBABILITY_SAMPLE_REASSESSMENT_176.csv, E4_NONPROBABILITY_TRACING_REVIEW.csv, E4_FRESH_INDEPENDENT_SAMPLE.csv, HISTORICAL_BASELINE_CONSISTENCY.csv, HISTORICAL_PATH_RECONSTRUCTION_CHECK.csv, MATCHED_COMPARISON_SUMMARY.csv, CLAIM_EVIDENCE_MATRIX.csv, E4_UNDERLYING_EVENT_MATCHED_EFFECTS.csv, E4_HISTORICAL_BLANK_ID_REPAIR.csv, RECOVERED_DOCUMENT_REVIEW.csv, SOURCE_TO_EVENT_LINEAGE.csv are all present in the sealed release and all absent here, yet none appears in EXCLUSION_REGISTER.csv (849 rows: 458 duplicate + 314 third-party + 74 build + 3 licensed). They are silently omitted rather than disclosed. 7 shipped tests fail on 7 of them.",
         verdict="NOT REPRODUCIBLE - SILENT OMISSION"),
    dict(id="D02", cls="D", what="src/ import graph is not resolvable as shipped",
         detail="tests/conftest.py inserts ROOT/'scripts' but the repo ships src/. src/ has no __init__.py, and 26 of 32 modules do flat imports (23x 'from common', 7x 'from vdq', 5x 'from final_analysis', 4x 'from vdq.price_qc', 3x each e4_registry/e4_measure'). src/common.py reads ROOT/'config/run_v1.json' but the repo only has configs/ (no config/). Importing with sys.path=src/ succeeds for 6/32 modules only. The shipped tests cannot even be collected (2 collection errors). Reaching 38 passed required materialising config/ from configs/, rebuilding scripts/ from src/ with a vdq/ package, and flattening the whole release tree into the flat layout the tests index.",
         verdict="NOT REPRODUCIBLE WITHOUT LAYOUT REPAIR"),
    dict(id="D03", cls="D", what="Absolute K:/VSEF NEW PAPER paths",
         detail="src/canonicalization/io.py pins ROOT=Path(r'K:/VSEF NEW PAPER') and derives PANEL/REL/A32B/A32D/V6 from it; configs/run_v1.json pins repository/workspace/source_reconciliation/human_release/historical to absolute K: paths (preserved deliberately as provenance). No clone at another path can run the price-data layer.",
         verdict="NOT REPRODUCIBLE OFF-AUTHOR"),
    dict(id="D04", cls="D", what="README quick-start install",
         detail="README.md instructs 'pip install -r environments/requirements-repo.txt' and links REPRODUCIBILITY.md, DATA_AVAILABILITY.md, CITATION.cff, LICENSE and dirs scripts/, manifest/. All are absent. environments/ contains only ENVIRONMENT_MANIFEST.json, so a fresh user must hand-build the environment from the 12 pins in that JSON.",
         verdict="DOCUMENTED PATH DOES NOT EXIST"),
    dict(id="D05", cls="D", what="Documented file accounting does not reconcile",
         detail="DATA_AVAILABILITY.md section 5 totals 302+314+3+458+74 = 1151 files, but states a release total of 1074; the exclusion register has 849 rows and the sealed tree has 1073 files. Three mutually inconsistent totals. Manifest/provenance accounting cannot be independently checked.",
         verdict="NOT REPRODUCIBLE - ACCOUNTING INCONSISTENT"),
]

by = {}
for c in CHECKS:
    by.setdefault(c["cls"], []).append(c["id"])

doc = {
    "generated_utc": "2026-11-13",
    "repository": "PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/stage_repo",
    "interpreter": "CPython 3.13.5 at K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/env/pakdd2027-repro/Scripts/python.exe",
    "classes": {
        "A": "FRESHLY REPRODUCED from repo contents by this audit",
        "B": "REPRODUCIBLE ONLY WITH LICENSED/MISSING INPUTS (named per check)",
        "C": "INHERITED FROM PRIOR EXECUTION LOGS, not re-executed",
        "D": "NOT INDEPENDENTLY REPRODUCIBLE (reason given)",
    },
    "counts": {k: len(v) for k, v in sorted(by.items())},
    "total_checks": len(CHECKS),
    "checks": CHECKS,
    "test_runs": {
        "as_shipped": dict(collected=0, passed=0, failed=0, errors=2, skipped=0,
                           detail="Interrupted: 2 errors during collection. Both tests/test_e4.py and tests/test_finalization.py fail with ModuleNotFoundError: No module named 'common' at 'from common import *', because conftest.py inserts ROOT/'scripts' and the repo ships src/."),
        "syspath_src_only": dict(collected=0, passed=0, failed=0, errors=2, skipped=0,
                                 detail="FileNotFoundError: .../config/run_v1.json — src/common.py line 7 reads ROOT/'config/run_v1.json' but only configs/ exists."),
        "syspath_src_plus_config": dict(collected=0, passed=0, failed=0, errors=2, skipped=0,
                                        detail="ModuleNotFoundError: No module named 'e4_registry' / 'final_analysis' — tests use flat module names, src/ nests them in subpackages with no __init__.py."),
        "repaired_layout_flat_harness": dict(collected=52, passed=38, failed=12, errors=2, skipped=0,
                                             detail="Repairs: config/ materialised from configs/; scripts/ rebuilt from src/ with vdq/ package (vdq_pkg_init.py -> vdq/__init__.py); conftest left pointing at scripts/; flat ROOT harness populated by basename from repo files only. Remaining 14 non-passing: 3 LICENSED (E4_PRICE_PATH_OBSERVATIONS.parquet x2, B0_RECONSTRUCTED_PATHS.parquet x1), 4 THIRD_PARTY_MISSING (RECOVERED_DOCUMENT_REVIEW.csv x3, SOURCE_TO_EVENT_LINEAGE.csv x1), 7 MISSING_UNREGISTERED (E4_PROBABILITY_SAMPLE_REASSESSMENT_176.csv, HISTORICAL_BASELINE_CONSISTENCY.csv, HISTORICAL_PATH_RECONSTRUCTION_CHECK.csv, MATCHED_COMPARISON_SUMMARY.csv, E4_HISTORICAL_BLANK_ID_REPAIR.csv, E4_FRESH_INDEPENDENT_SAMPLE.csv, CLAIM_EVIDENCE_MATRIX.csv). Zero failures traced to a logic error."),
    },
    "blockers": {
        "licensed_withheld": [
            "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet",
            "outputs/E4_PRICE_PATH_OBSERVATIONS.parquet",
            "outputs/B0_RECONSTRUCTED_PATHS.parquet",
            "FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet (upstream input, never shipped)",
        ],
        "third_party_bytes": [
            "evidence/documents/ (115 files, 149 MB)",
            "evidence/text/ (115 files)",
            "evidence/pages/ (19 files)",
            "evidence/acquisition/ (65 files)",
        ],
        "absent_unregistered_derived_tables": [
            "RECOVERED_DOCUMENT_REVIEW.csv",
            "SOURCE_TO_EVENT_LINEAGE.csv",
            "outputs/E4_PROBABILITY_SAMPLE_REASSESSMENT_176.csv",
            "outputs/E4_NONPROBABILITY_TRACING_REVIEW.csv",
            "outputs/E4_FRESH_INDEPENDENT_SAMPLE.csv",
            "outputs/HISTORICAL_BASELINE_CONSISTENCY.csv",
            "outputs/HISTORICAL_PATH_RECONSTRUCTION_CHECK.csv",
            "outputs/MATCHED_COMPARISON_SUMMARY.csv",
            "outputs/CLAIM_EVIDENCE_MATRIX.csv",
            "outputs/E4_UNDERLYING_EVENT_MATCHED_EFFECTS.csv",
            "outputs/E4_HISTORICAL_BLANK_ID_REPAIR.csv",
        ],
        "missing_structural": [
            "config/ (common.py requires it; only configs/ ships)",
            "scripts/ (conftest.py and 3 modules require it; only src/ ships)",
            "src/**/__init__.py (0 present; flat imports across 26 modules)",
            "src/vdq/ (vdq_pkg_init.py is a docstring stub, not a package)",
            "logs/ (reproduce_check.py and run_validation.py open logs/*.log for write)",
            "environments/requirements-repo.txt",
            "REPRODUCIBILITY.md, DATA_AVAILABILITY.md, CITATION.cff, LICENSE, manifest/",
        ],
        "external_release_trees": [
            "PAKDD2027_DATA_VALIDITY_EXPERIMENTS_20261101T104910/tests (HISTORICAL, 19 tests)",
            "PAKDD2027_HUMAN_LABEL_INTEGRATION_20261102T094734/tests (HUMAN_INTEGRATION, 31 tests)",
            "PAKDD2027_SOURCE_ONTOLOGY_RECONCILIATION_20261102T120436/tests (SOURCE_RECONCILIATION_COPY, 33 tests)",
        ],
    },
    "five_headline_numbers": {
        "(a) 34 events / 27 securities / 4 markets":
            dict(recomputed="34 / 27 / 4 (ID, MY, TH, VN)", verdict="MATCHES"),
        "(b) MRL median / mean / Q25 / Q75":
            dict(recomputed="-16.9953% / -16.5791% / -25.1504% / -2.7148%", verdict="MATCHES"),
        "(c) 18 matched pairs on 14 securities":
            dict(recomputed="18 pairs / 14 securities", verdict="MATCHES"),
        "(d) ablation sizes 56/38/34/34/34/32":
            dict(recomputed="56/38/34/34/34/32", verdict="MATCHES"),
        "(e) 33 episodes vs 34 event ids":
            dict(recomputed="33 episodes / 34 event ids (TPIPL shares one)", verdict="MATCHES"),
    },
    "environment_pins": {
        "python": "3.13.5",
        "pandas": "3.0.1", "numpy": "2.2.6", "scipy": "1.16.1", "pytest": "9.0.2",
        "pyarrow": "23.0.1", "matplotlib": "3.10.5", "pypdf": "6.14.2",
        "Pillow": "11.3.0", "requests": "2.32.4", "beautifulsoup4": "4.13.5",
        "openpyxl": "3.1.5", "pypdfium2": "5.14.0",
        "note": "All 12 pins verified installed at exactly these versions in the audit interpreter. configs/*.json contain no package pins; ENVIRONMENT_MANIFEST.json is the sole pin source. The manifest's vendor_paths point at K: absolute sealed-release paths and cannot be used by a third party.",
    },
}

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(doc, indent=2), encoding="utf-8")
print(json.dumps(doc["counts"], indent=2))
print("total", doc["total_checks"])
print("written", OUT)
