"""Add manuscript, audit evidence, tests, figures and the READY_FOR_SUPERVISOR package
to the staged repository.

Separated from build_repo_tree.py so each stage is inspectable and re-runnable.
"""
import csv
import hashlib
import shutil
from pathlib import Path

ROOT = Path(r"K:\VSEF NEW PAPER")
REL = ROOT / "paper_outputs" / "PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
NEWAUD = ROOT / "PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112"
OLDAUD = ROOT / "PAKDD2027_AUDIT_20261112"
STAGE = NEWAUD / "stage_repo"
SUP = STAGE / "READY_FOR_SUPERVISOR"

added = []


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def put(src: Path, dst_rel: str, note=""):
    dst = STAGE / dst_rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    added.append({"repo_path": dst_rel, "src": str(src),
                  "bytes": dst.stat().st_size, "sha256": sha(dst), "note": note})


def put_bytes(data: bytes, dst_rel: str, note=""):
    dst = STAGE / dst_rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)
    added.append({"repo_path": dst_rel, "src": "(generated)",
                  "bytes": len(data), "sha256": sha(dst), "note": note})


def put_text(text: str, dst_rel: str, note=""):
    put_bytes(text.encode("utf-8"), dst_rel, note)


# ---------------------------------------------------------------- tests + figures
def build_tests_figures():
    for s in sorted((REL / "tests").glob("*.py")):
        put(s, f"tests/{s.name}", "shipped test suite")
    for s in sorted((REL / "figures").glob("*")):
        if s.is_file():
            put(s, f"results/figures/{s.name}", "figure + data manifest")


# ---------------------------------------------------------------- manuscript
def build_manuscript():
    ms = NEWAUD / "manuscript_revision"
    for name, dst in [
        ("main_R4_parent_corrected.tex", "manuscript/main.tex"),
        ("main_R4_parent_corrected.pdf", "manuscript/paper.pdf"),
        ("main_R3_adversarial.tex", "manuscript/revisions/main_R3_adversarial.tex"),
        ("references.bib", "manuscript/references.bib"),
    ]:
        p = ms / name
        if p.exists():
            put(p, dst, "R4 = final corrected manuscript")
    # original manuscript as shipped in the release package
    orig = OLDAUD / "source_inventory" / "manuscript_source"
    if orig.exists():
        for p in sorted(orig.rglob("*")):
            if p.is_file():
                put(p, f"manuscript/original_release_source/{p.relative_to(orig).as_posix()}",
                    "manuscript as shipped inside the sealed release")
                break  # only the tree marker; full copy below if small
    for nm in ("main.tex", "references.bib"):
        _p = OLDAUD / "manuscript_revision" / nm
        if _p.exists() and nm == "main.tex":
            put(_p, "manuscript/revisions/main_pre_audit.tex", "pre-audit revised manuscript")
    # figures used by the manuscript
    for d in ("figures",):
        fdir = ms / d
        if fdir.exists():
            for p in sorted(fdir.glob("*")):
                if p.is_file() and p.suffix in (".pdf", ".png"):
                    put(p, f"manuscript/figures/{p.name}", "manuscript figure")


# ---------------------------------------------------------------- audit
def build_audit():
    # Phase 1-4 audit (earlier Hermes workspace)
    p1 = {
        "evidence_summary.md": "audit/phase1/evidence_summary.md",
        "events_requiring_manual_review.md": "audit/phase1/events_requiring_manual_review.md",
        "final_34_events_audit.xlsx": "audit/phase1/final_34_events_audit.xlsx",
        "source_inventory.csv": "audit/phase1/source_inventory.csv",
        "source_provenance.md": "audit/phase1/source_provenance.md",
        "environment_manifest.md": "audit/phase1/environment_manifest.md",
        "independent_review_findings.md": "audit/independent_review/independent_review_findings.md",
        "reproducibility_check.md": "audit/phase2/reproducibility_check.md",
        "validation_environment_note.md": "audit/phase2/validation_environment_note.md",
        "case_study_analysis.md": "audit/phase3/case_study_analysis.md",
        "event_error_propagation.csv": "audit/phase3/event_error_propagation.csv",
        "episode_level_sensitivity.md": "audit/phase3/episode_level_sensitivity.md",
        "seal_provenance_incident.md": "audit/phase2/seal_provenance_incident.md",
        "limitations_and_claims.md": "audit/manuscript_review/limitations_and_claims.md",
        "results_summary.md": "audit/results_summary.md",
        "phase1_supervisor_decisions.md": "audit/phase1/phase1_supervisor_decisions.md",
        "phase2_issue_register.md": "audit/phase2/phase2_issue_register.md",
        "paper_claims_traceability.csv": "audit/manuscript_review/paper_claims_traceability.csv",
        "paper_results_verified.xlsx": "audit/manuscript_review/paper_results_verified.xlsx",
    }
    for src, dst in p1.items():
        s = OLDAUD / src
        if s.exists():
            put(s, dst)
    for s in sorted((OLDAUD / "logs").glob("*.csv")) + sorted((OLDAUD / "logs").glob("*.json")):
        if s.is_file():
            put(s, f"audit/logs/{s.name}")
    for s in sorted((OLDAUD / "audit_scripts").glob("*.py")):
        put(s, f"audit/scripts/{s.name}")

    # This audit (R6-equivalent, independent adversarial)
    for f in ("image_only_verification.md", "missing_source_verification_parent.md",
              "missing_source_investigation.md", "controlled_contrast_independent_review.md",
              "reproducibility_exceptions_resolved.md", "final_scientific_issue_register.md",
              "manuscript_claims_final_audit.md", "manuscript_R4_change_log.md"):
        s = NEWAUD / "docs" / f
        if s.exists():
            put(s, f"audit/independent_review/{f}")
    for s in sorted((NEWAUD / "outputs").glob("*.json")) + sorted((NEWAUD / "outputs").glob("*.csv")):
        if s.is_file():
            put(s, f"audit/independent_review/records/{s.name}")
    for s in sorted((NEWAUD / "scripts").rglob("*.py")):
        put(s, f"audit/independent_review/scripts/{s.relative_to(NEWAUD / 'scripts').as_posix()}")


# ---------------------------------------------------------------- supervisor package
def build_supervisor():
    SUP.mkdir(parents=True, exist_ok=True)
    for src, dst in [
        ("final_34_events_audit.xlsx", "final_34_events_audit.xlsx"),
        ("evidence_summary.md", "evidence_summary.md"),
        ("events_requiring_manual_review.md", "events_requiring_manual_review.md"),
        ("results_summary.md", "results_summary.md"),
        ("reproducibility_check.md", "reproducibility_check.md"),
        ("paper_results_verified.xlsx", "paper_results_verified.xlsx"),
        ("event_error_propagation.csv", "event_error_propagation.csv"),
        ("case_study_analysis.md", "case_study_analysis.md"),
        ("limitations_and_claims.md", "limitations_and_claims.md"),
        ("tables_and_figures/table_figure_reconciliation.md", "tables_and_figures/table_figure_reconciliation.md"),
        ("tables_and_figures/exposure_exception_register.csv", "tables_and_figures/exposure_exception_register.csv"),
        ("tables_and_figures/exposure_denominator_scope.csv", "tables_and_figures/exposure_denominator_scope.csv"),
    ]:
        s = OLDAUD / src
        if s.exists():
            put(s, f"READY_FOR_SUPERVISOR/{dst}")
    # final paper + issue register for the supervisor's independent review
    put(NEWAUD / "manuscript_revision" / "main_R4_parent_corrected.pdf",
        "READY_FOR_SUPERVISOR/PAPER_FINAL.pdf", "final corrected manuscript")
    put(NEWAUD / "docs" / "final_scientific_issue_register.md",
        "READY_FOR_SUPERVISOR/final_scientific_issue_register.md")
    put(NEWAUD / "docs" / "image_only_verification.md",
        "READY_FOR_SUPERVISOR/image_only_verification.md")
    put(NEWAUD / "docs" / "missing_source_verification_parent.md",
        "READY_FOR_SUPERVISOR/missing_source_investigation.md")
    put(NEWAUD / "docs" / "controlled_contrast_independent_review.md",
        "READY_FOR_SUPERVISOR/controlled_contrast_independent_review.md")
    put(NEWAUD / "docs" / "manuscript_R4_change_log.md",
        "READY_FOR_SUPERVISOR/manuscript_change_log.md")
    # reproduction inputs
    for s in sorted((REL / "config").glob("*.json")):
        put(s, f"READY_FOR_SUPERVISOR/scripts_and_configs/required_configs/{s.name}")
    put(REL / "ENVIRONMENT_MANIFEST.json",
        "READY_FOR_SUPERVISOR/scripts_and_configs/required_configs/ENVIRONMENT_MANIFEST.json")
    put(REL / "evidence" / "DOCUMENT_MANIFEST.csv",
        "READY_FOR_SUPERVISOR/evidence_manifest.csv")


def main():
    build_tests_figures()
    build_manuscript()
    build_audit()
    build_supervisor()
    out = NEWAUD / "outputs" / "repo_build_extra.csv"
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["repo_path", "src", "bytes", "sha256", "note"])
        w.writeheader(); w.writerows(added)
    print(f"added {len(added)} files, {sum(a['bytes'] for a in added)/1e6:.2f} MB")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
