"""Assemble READY_FOR_SUPERVISOR and build the final ZIP with a SHA-256 manifest.

Refuses to run if any required deliverable is missing, so the package cannot silently
ship a placeholder.
"""
import sys
sys.path.insert(0, r"K:/PAKDD27_ROBUSTNESS_20261113/scripts")
import hashlib
import json
import shutil
import zipfile
from pathlib import Path

import rb_core as rc

W = rc.WORK
SUP = W / "READY_FOR_SUPERVISOR"
SUP.mkdir(parents=True, exist_ok=True)


def cp(src, dst):
    src, dst = Path(src), Path(dst)
    if not src.exists():
        raise SystemExit(f"MISSING required deliverable: {src}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.is_dir():
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
    else:
        shutil.copy2(src, dst)


# manu/scripts
cp(W / "manuscript/main_R6_verified.pdf", SUP / "PAPER_FINAL.pdf")
cp(W / "manuscript/supplementary.pdf", SUP / "SUPPLEMENTARY_INFORMATION.pdf")
cp(W / "manuscript/main_R6_verified.tex", SUP / "tables_and_figures/manuscript_source/main_R6_verified.tex")
cp(W / "manuscript/main_R5_robustness.tex", SUP / "tables_and_figures/manuscript_source/main_R5_robustness.tex")
cp(W / "manuscript/supplementary.tex", SUP / "tables_and_figures/manuscript_source/supplementary.tex")
cp(W / "manuscript/tabs", SUP / "tables_and_figures/manuscript_source/tabs")
cp(W / "manuscript/figures", SUP / "tables_and_figures/figures")
cp(W / "manuscript/references.bib", SUP / "tables_and_figures/manuscript_source/references.bib")

# data lineage (section 2 deliverables)
cp(W / "lineage/data_inventory.csv", SUP / "data_inventory.csv")
cp(W / "lineage/data_lineage.md", SUP / "data_lineage.md")
cp(W / "lineage/raw_input_completeness.md", SUP / "raw_input_completeness.md")

# independent adversarial review
cp(W / "independent_review/adversarial_review.md", SUP / "independent_review/adversarial_review.md")
cp(W / "independent_review/reproduced_numbers.csv", SUP / "independent_review/reproduced_numbers.csv")
cp(W / "independent_review/steering_note.md", SUP / "independent_review/steering_note.md")

# source audit ledger
cp(W / "source_audit/evidence_audit.md", SUP / "source_audit_evidence_audit.md")
cp(W / "source_audit/event_evidence_ledger.csv", SUP / "source_audit_event_evidence_ledger.csv")

# robustness and ablations
cp(W / "robustness", SUP / "robustness")
cp(W / "ablations", SUP / "ablations")

# scripts, configs, logs
for p in sorted((W / "scripts").glob("*.py")):
    cp(p, SUP / "scripts_and_configs" / p.name)
cp(W / "scripts/rb_core.py", SUP / "scripts_and_configs/rb_core.py")
cp(rc.ROOT / "config/final_analysis_v1.json", SUP / "scripts_and_configs/config_final_analysis_v1.json")
cp(rc.ROOT / "config/historical_qc_params_v1_1.json", SUP / "scripts_and_configs/config_historical_qc_params_v1_1.json")
cp(rc.ROOT / "config/e4_policy_v1.json", SUP / "scripts_and_configs/config_e4_policy_v1.json")
for f in ("baseline_reproduction_check.csv", "path_rebuild_check.csv", "rmst_crosscheck.csv",
          "baseline_reproduction_summary.json"):
    cp(W / "logs" / f, SUP / "logs" / f)
for f in (W / "logs").glob("*.log"):
    cp(f, SUP / "logs" / f.name)
for f in (W / "verification").glob("*.csv"):
    cp(f, SUP / "logs" / f.name)
cp(W / "verification/section6_verification.csv", SUP / "logs/section6_verification.csv")

# manifest (excludes the manifest itself and the archive, which are generated here)
manifest = SUP / "SHA256SUMS.txt"
zpath = SUP / "PAKDD2027_final_evidence_package.zip"
for stale in (manifest, zpath):
    if stale.exists():
        stale.unlink()
entries = []
for p in sorted(SUP.rglob("*")):
    if p.is_file() and p not in (manifest, zpath):
        h = hashlib.sha256()
        with open(p, "rb") as fh:
            for b in iter(lambda: fh.read(1048576), b""):
                h.update(b)
        entries.append((h.hexdigest(), p.relative_to(SUP).as_posix()))
manifest.write_text("\n".join(f"{d}  {n}" for d, n in entries) + "\n", encoding="utf-8")

# zip (manifest included, archive excluded)
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in sorted(SUP.rglob("*")):
        if p.is_file() and p != zpath:
            z.write(p, p.relative_to(SUP).as_posix())
print(f"manifest entries: {len(entries)}  zip: {zpath.stat().st_size/1e6:.2f} MB")
print("zip entries:", len(zipfile.ZipFile(zpath).namelist()))
print("zip self-included:", any("final_evidence_package.zip" in n for n in zipfile.ZipFile(zpath).namelist()))
