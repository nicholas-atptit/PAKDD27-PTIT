"""Build the PAKDD27-PTIT repository tree at stage_repo/.

Classifies every candidate file into INCLUDE / EXCLUDE_LICENSED / EXCLUDE_THIRD_PARTY /
EXCLUDE_DUPLICATE / EXCLUDE_BUILD and records the decision with size + sha256 so the
exclusion register is auditable and nothing vanishes silently.

Run root layout is preserved deliberately: `src/` sits exactly where `scripts/` sat in the
release, so `common.py`'s `ROOT = Path(__file__).resolve().parents[1]` still resolves to the
repository root and no import or path semantics change.
"""
import csv
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(r"K:\VSEF NEW PAPER")
REL = ROOT / "paper_outputs" / "PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
NEWAUD = ROOT / "PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112"
OLDAUD = ROOT / "PAKDD2027_AUDIT_20261112"
STAGE = NEWAUD / "stage_repo"

INVENTORY = NEWAUD / "outputs" / "REPOSITORY_SOURCE_INVENTORY.csv"
EXCLUSIONS = NEWAUD / "outputs" / "EXCLUSION_REGISTER.csv"

rows = []   # inventory rows
excl = []   # exclusion rows


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def put(src: Path, dst_rel: str, category: str, note: str = ""):
    """Copy src into the stage at dst_rel, recording inventory."""
    dst = STAGE / dst_rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    rows.append({
        "repo_path": dst_rel, "category": category, "src_path": str(src),
        "bytes": dst.stat().st_size, "sha256": sha256(dst), "note": note,
    })


def skip(src: Path, category: str, reason: str):
    try:
        sz = src.stat().st_size
        h = sha256(src) if sz < 5_000_000 else ""
    except Exception:
        sz, h = 0, ""
    excl.append({"src_path": str(src), "category": category, "bytes": sz,
                 "sha256": h, "reason": reason})


# ---------------------------------------------------------------- source code
# The release's scripts/ tree becomes src/ verbatim so imports and relative paths hold.
SRC_MAP = [
    # (release subpath, destination, category)
    ("scripts/common.py", "src/common.py", "code:shared-utility"),
    ("scripts/acquire_public_sources.py", "src/ingestion/acquire_public_sources.py", "code:ingestion"),
    ("scripts/prepare_document_views.py", "src/ingestion/prepare_document_views.py", "code:ingestion"),
    ("scripts/assemble_evidence.py", "src/ingestion/assemble_evidence.py", "code:ingestion"),
    ("scripts/e4_registry.py", "src/event_registry/e4_registry.py", "code:event-registry"),
    ("scripts/build_chronology.py", "src/event_registry/build_chronology.py", "code:event-registry"),
    ("scripts/e4_measure.py", "src/outcome_construction/e4_measure.py", "code:outcome-construction"),
    ("scripts/evaluate_e4.py", "src/outcome_construction/evaluate_e4.py", "code:outcome-construction"),
    ("scripts/final_analysis.py", "src/statistical_analysis/final_analysis.py", "code:statistical-analysis"),
    ("scripts/report_e4.py", "src/statistical_analysis/report_e4.py", "code:statistical-analysis"),
    ("scripts/run_e4.py", "src/run_e4.py", "code:orchestration"),
    ("scripts/run_finalization.py", "src/run_finalization.py", "code:orchestration"),
    ("scripts/repeat_final.py", "src/validation/repeat_final.py", "code:validation"),
    ("scripts/reproduce_check.py", "src/validation/reproduce_check.py", "code:validation"),
    ("scripts/run_validation.py", "src/validation/run_validation.py", "code:validation"),
    ("scripts/verify_e4_baseline.py", "src/validation/verify_e4_baseline.py", "code:validation"),
    ("scripts/verify_preservation.py", "src/validation/verify_preservation.py", "code:validation"),
    ("scripts/audit_final_completion.py", "src/validation/audit_final_completion.py", "code:validation"),
    ("scripts/audit_requirements.py", "src/validation/audit_requirements.py", "code:validation"),
    ("scripts/build_failure_evidence.py", "src/validation/build_failure_evidence.py", "code:validation"),
    ("scripts/build_author_handoff.py", "src/validation/build_author_handoff.py", "code:reporting"),
    ("scripts/make_final_figures.py", "src/statistical_analysis/make_final_figures.py", "code:figures"),
    ("scripts/preserve_and_prepare.py", "src/ingestion/preserve_and_prepare.py", "code:ingestion"),
    ("scripts/seal_release.py", "src/validation/seal_release.py", "code:validation"),
]

VDQ = [
    ("pipeline.py", "src/canonicalization/pipeline.py", "code:canonicalization"),
    ("io.py", "src/canonicalization/io.py", "code:canonicalization"),
    ("estimands.py", "src/statistical_analysis/estimands.py", "code:estimands"),
    ("price_qc.py", "src/canonicalization/price_qc.py", "code:price-qc"),
    ("registry_qc.py", "src/eligibility/registry_qc.py", "code:eligibility"),
    ("reference_labels.py", "src/eligibility/reference_labels.py", "code:eligibility"),
    ("lexicon.py", "src/eligibility/lexicon.py", "code:eligibility"),
    ("__init__.py", "src/vdq_pkg_init.py", "code:package-init"),
]


def build_code():
    for rel, dst, cat in SRC_MAP:
        s = REL / rel
        if s.exists():
            put(s, dst, cat)
        else:
            skip(s, "MISSING", "declared source file absent from release")
    for name, dst, cat in VDQ:
        s = REL / "scripts" / "vdq" / name
        if s.exists():
            put(s, dst, cat)


# ---------------------------------------------------------------- configs
def build_configs():
    for s in sorted((REL / "config").glob("*")):
        if s.is_file():
            put(s, f"configs/{s.name}", "config:historical",
                "verbatim historical config; absolute paths preserved as provenance")


# ---------------------------------------------------------------- data
# Event-level / registry / derived analysis tables (our analytical products)
DATA_INCLUDE = {
    "FINAL_EVENT_LEVEL_OUTCOMES.csv": "final_cohort",
    "FINAL_EVENT_REGISTRY.csv": "final_cohort",
    "E4_CORRECTED_EVENT_REGISTRY.csv": "final_cohort",
    "E4_CORRECTED_EVENT_TIMELINE.csv": "final_cohort",
    "E4_EVENT_LEVEL_OUTCOMES.csv": "final_cohort",
    "E4_QC_DETECTION_RESULTS.csv": "sensitivity",
    "SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv": "final",
    "FINAL_EVENT_TIMELINE.csv": "final_cohort",
    "FINAL_QC_ABLATIONS.csv": "sensitivity",
    "E4_QC_ABLATION_RESULTS.csv": "sensitivity",
    "QC_FAILURE_MODE_EVIDENCE.csv": "sensitivity",
    "MATCHED_EVENT_COMPARISON.csv": "matched_events",
    "COMMON_SUPPORT_ANALYSIS.csv": "matched_events",
    "BASELINE_VS_FINAL.csv": "matched_events",
    "BASELINE_VS_E4_RESULTS.csv": "matched_events",
    "E4_SURVIVAL_IDENTIFIABILITY.csv": "final",
    "E4_FALSE_EXCLUSION_ESTIMATES.csv": "sensitivity",
    "E4_EVENT_LEVEL_IMPACT_ATTRIBUTION.csv": "final",
    "EVENT_CLASSIFICATION_RECONCILIATION.csv": "final",
    "FINAL_CORRECTION_LEDGER.csv": "final",
    "FINAL_SCOPE_CLOSEOUT.csv": "final",
    "E4_CORRECTED_CANONICAL_GROUPS.csv": "final_cohort",
    "SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv": "metadata",
    "SOURCE_MISSING_RESIDUAL.csv": "metadata",
}
DATA_PARQUET = {
    "FINAL_ANALYTICAL_COHORT.parquet": "final_cohort",
    "E4_CORRECTED_OUTCOME_COHORT.parquet": "final_cohort",
}
DATA_OUTPUTS = {
    "outputs/B0_RECONSTRUCTED_PATHS.parquet": "B0",
    "outputs/E4_PRICE_PATH_OBSERVATIONS.parquet": "final",
    "outputs/FINAL_REPEATABILITY.json": "final",
    "outputs/FINAL_COMPLETION_AUDIT.csv": "final",
    "outputs/SURVIVAL_CLUSTER_BOOTSTRAP.json": "final",
    "outputs/HEADLINE_ESTIMAND_DECISION.json": "final",
    "outputs/FAILURE_CASE_LEDGER.csv": "final",
    "outputs/ABLATION_MATCHED_PATH_DETAILS.csv": "sensitivity",
    "outputs/CONDITIONAL_MISSING_SOURCE_BOUNDARY_EXPOSURE.csv": "sensitivity",
    "outputs/FAMILY_DISPLAY_CROSSWALK.csv": "metadata",
}

# Licensed price series: excluded, documented.
LICENSED = [
    ("E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet",
     "Row-level exchange prices for 297,736 security-days (analysis_close/high/low/open, "
     "corporate-action factors) across HOSE, IDX, SET and Bursa. Redistribution is governed by "
     "the exchanges' market-data terms and is not permitted from this repository."),
    ("outputs/E4_PRICE_PATH_OBSERVATIONS.parquet",
     "Per-observation adjusted closes for all 1,123 event x condition windows. Derived from the "
     "licensed price panel; distributing it would redistribute the underlying series."),
    ("outputs/B0_RECONSTRUCTED_PATHS.parquet",
     "Per-observation adjusted closes for the 57 B0 outcome windows. Same licensing constraint."),
]


def build_data():
    for name, folder in DATA_INCLUDE.items():
        s = REL / name
        if s.exists():
            put(s, f"data/processed/{folder}/{name}", "data:derived-table")
        else:
            skip(s, "MISSING", "declared derived table absent")
    for name, folder in DATA_PARQUET.items():
        s = REL / name
        if s.exists():
            put(s, f"data/final_cohort/{name}", "data:event-metadata")
        else:
            skip(s, "MISSING", "declared cohort file absent")
    for name, folder in DATA_OUTPUTS.items():
        s = REL / name
        if s.exists():
            if "PRICE" in name or "B0_RECONSTRUCTED" in name or "PRICE_PATH" in name:
                skip(s, "EXCLUDE_LICENSED", dict(LICENSED_L).get(name, "licensed price series"))
            else:
                put(s, f"results/{folder}/{Path(name).name}", "results:derived")
        else:
            skip(s, "MISSING", "declared output absent")
    # inputs: policy + human labelling (no PII)
    for s in sorted((REL / "inputs").glob("*")):
        if s.name == "PRIMARY_SHOCK_SEMANTIC_POLICY_V7.md":
            put(s, f"configs/policy/{s.name}", "config:policy")
        elif s.suffix in (".csv", ".json", ".yaml", ".xlsx"):
            if s.name in ("HUMAN_INFORMED_EVENT_REGISTRY.csv",):
                put(s, f"data/metadata/{s.name}", "data:human-informed-registry")
            elif s.name == "label.xlsx":
                put(s, f"data/metadata/{s.name}", "data:human-review-workbook",
                    "reviewer1/reviewer2/adjudicator columns; no personal identifiers; "
                    "adjudicator_final_label is empty = H4 NOT_ESTABLISHED")
            else:
                put(s, f"data/metadata/{s.name}", "data:metadata")
        else:
            skip(s, "EXCLUDE_BUILD", "not a data or config artifact")


LICENSED_L = {n: r for n, r in LICENSED}


def build_evidence():
    """Ship provenance manifests, not third-party document bytes."""
    for name, dst in [
        ("evidence/DOCUMENT_MANIFEST.csv", "evidence/source_manifest/DOCUMENT_MANIFEST.csv"),
        ("evidence/ANALYSIS_INPUT_CHECKSUMS.csv", "evidence/source_manifest/ANALYSIS_INPUT_CHECKSUMS.csv"),
        ("evidence/DOCUMENT_PROCESSING_INDEX.csv", "evidence/source_manifest/DOCUMENT_PROCESSING_INDEX.csv"),
        ("evidence/ACTIVE_DOCUMENT_MANIFEST.csv", "evidence/source_manifest/ACTIVE_DOCUMENT_MANIFEST.csv"),
        ("evidence/ADDITIONAL_PUBLIC_DISCLOSURE_INTAKE.csv", "evidence/provenance/ADDITIONAL_PUBLIC_DISCLOSURE_INTAKE.csv"),
        ("evidence/ISSUER_ROUTE_INSPECTION.csv", "evidence/provenance/ISSUER_ROUTE_INSPECTION.csv"),
        ("evidence/FROZEN_ORIGINAL_RELEASE_MANIFEST_CHECK.json", "evidence/provenance/FROZEN_ORIGINAL_RELEASE_MANIFEST_CHECK.json"),
        ("evidence/FINAL_PRESERVATION_VERIFICATION.json", "evidence/provenance/FINAL_PRESERVATION_VERIFICATION.json"),
        ("ENVIRONMENT_MANIFEST.json", "environments/ENVIRONMENT_MANIFEST.json"),
        ("SHA256SUMS.txt", "archival/release_manifests/SHA256SUMS.txt"),
        ("SEAL_VERIFICATION.json", "archival/release_manifests/SEAL_VERIFICATION.json"),
        ("FINAL_SCIENTIFIC_CLOSEOUT.md", "docs/FINAL_SCIENTIFIC_CLOSEOUT.md"),
        ("PAKDD_AUTHOR_RESULTS_HANDOFF.md", "docs/PAKDD_AUTHOR_RESULTS_HANDOFF.md"),
        ("PAKDD_EMPIRICAL_CLAIM_EVIDENCE_MATRIX.md", "docs/PAKDD_EMPIRICAL_CLAIM_EVIDENCE_MATRIX.md"),
        ("ONTOLOGY_IMPLEMENTATION_CHANGELOG.md", "docs/ONTOLOGY_IMPLEMENTATION_CHANGELOG.md"),
        ("README_REPRODUCE.md", "docs/README_REPRODUCE_ORIGINAL.md"),
    ]:
        s = REL / name
        if s.exists():
            put(s, dst, "evidence:manifest" if "evidence/" in name else "docs")
        else:
            skip(s, "MISSING", "declared evidence file absent")

    # Licensed price series that are not reached by the loop above (release root)
    for name, reason in LICENSED:
        s_path = REL / name
        if s_path.exists():
            skip(s_path, "EXCLUDE_LICENSED", reason)

    # Exclude third-party document bytes explicitly, with counts
    for sub, cat, reason in [
        ("evidence/documents", "EXCLUDE_THIRD_PARTY",
         "Third-party exchange disclosure documents. Publicly accessible but not licensed for "
         "republication; redistribution rights belong to the issuers/exchanges."),
        ("evidence/acquisition", "EXCLUDE_THIRD_PARTY",
         "Captured exchange/issuer pages and attachments. Same republication constraint."),
        ("evidence/text", "EXCLUDE_THIRD_PARTY",
         "Extracted text of the third-party documents; reproducing it reproduces their content."),
        ("evidence/pages", "EXCLUDE_THIRD_PARTY",
         "Rendered page images of third-party documents."),
        ("legacy_validation", "EXCLUDE_DUPLICATE",
         "Byte-identical duplicate of evidence/, inputs/ and outputs/ retained by the release for "
         "its own self-check. Adds 131 MB with no new information."),
        ("vendor", "EXCLUDE_BUILD",
         "Vendored binary wheel (pdfium.dll). Reinstalled from the pinned environment instead."),
    ]:
        d = REL / sub
        if d.exists():
            for p in d.rglob("*"):
                if p.is_file():
                    skip(p, cat, reason)


def main():
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)
    build_code()
    build_configs()
    build_data()
    build_evidence()

    INVENTORY.parent.mkdir(parents=True, exist_ok=True)
    with INVENTORY.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["repo_path", "category", "src_path", "bytes", "sha256", "note"])
        w.writeheader(); w.writerows(rows)
    seen = set()
    deduped = []
    for e in excl:
        if e["src_path"] in seen:
            continue
        seen.add(e["src_path"])
        deduped.append(e)

    with EXCLUSIONS.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["src_path", "category", "bytes", "sha256", "reason"])
        w.writeheader(); w.writerows(deduped)

    inc_b = sum(r["bytes"] for r in rows)
    print(f"INCLUDE  {len(rows):5d} files  {inc_b/1e6:8.2f} MB")
    print(f"EXCLUDE  {len(deduped):5d} files  {sum(e['bytes'] for e in deduped)/1e6:8.2f} MB")
    from collections import Counter
    print("\nexcluded by category:")
    for k, v in Counter(e["category"] for e in deduped).most_common():
        print(f"  {k:24s} {v:5d}  {sum(e['bytes'] for e in deduped if e['category']==k)/1e6:8.2f} MB")
    print(f"\nwrote {INVENTORY}")
    print(f"wrote {EXCLUSIONS}")


if __name__ == "__main__":
    main()
