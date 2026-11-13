"""Build PAKDD2027_final_evidence_package.zip with a manifest and SHA-256 checksums.

Includes only files that actually exist. Large immutable originals are NOT copied: the
release path and its hash are recorded instead, per the author instruction to avoid
duplicating datasets unnecessarily.
"""
import hashlib
import json
import os
import shutil
import zipfile
from datetime import datetime, timezone

AUD = r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112"
REL = r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
STAGE = os.path.join(AUD, "PAKDD2027_final_evidence_package")
ZIP = os.path.join(AUD, "PAKDD2027_final_evidence_package.zip")

# ---- what goes in, by destination-relative path -----------------------------
FILES = {
    "results_summary.md": "results_summary.md",
    "evidence_summary.md": "evidence_summary.md",
    "final_34_events_audit.xlsx": "final_34_events_audit.xlsx",
    "events_requiring_manual_review.md": "events_requiring_manual_review.md",
    "reproducibility_check.md": "reproducibility_check.md",
    "paper_results_verified.xlsx": "paper_results_verified.xlsx",
    "event_error_propagation.csv": "event_error_propagation.csv",
    "case_study_analysis.md": "case_study_analysis.md",
    "four_cases_paper_table.csv": "four_cases_paper_table.csv",
    "episode_level_sensitivity.md": "episode_level_sensitivity.md",
    "seal_provenance_incident.md": "seal_provenance_incident.md",
    "limitations_and_claims.md": "limitations_and_claims.md",
    "paper_claims_traceability.csv": "paper_claims_traceability.csv",
    "independent_review_findings.md": "independent_review_findings.md",
    "phase1_supervisor_decisions.md": "phase1_supervisor_decisions.md",
    "phase2_issue_register.md": "phase2_issue_register.md",
    "validation_environment_note.md": "validation_environment_note.md",
    "source_inventory.csv": "source_inventory.csv",
    "source_provenance.md": "source_provenance.md",
    # manuscript
    "manuscript_revision/main.tex": "manuscript_revision/main.tex",
    "manuscript_revision/references.bib": "manuscript_revision/references.bib",
    "manuscript_revision/manuscript_change_log.md": "manuscript_revision/manuscript_change_log.md",
    "manuscript_revision/build/main.pdf": "manuscript_revision/revised_manuscript.pdf",
    # tables and figures
    "tables_and_figures/exposure_exception_register.csv": "tables_and_figures/exposure_exception_register.csv",
    "tables_and_figures/exposure_denominator_scope.csv": "tables_and_figures/exposure_denominator_scope.csv",
    "tables_and_figures/table_figure_reconciliation.md": "tables_and_figures/table_figure_reconciliation.md",
    # scripts and configs
    "environment_manifest.md": "scripts_and_configs/environment_manifest.md",
    "tables_and_figures/exposure_denominator_scope.csv": "reproduced_outputs/exposure_denominator_scope.csv",
    "reproduced_outputs/episode_vs_event_stats.csv": "reproduced_outputs/episode_vs_event_stats.csv",
    # key logs
    "logs/phase4_reconciliation.csv": "logs/phase4_reconciliation.csv",
    "logs/phase4_reconciliation_revised.json": "logs/phase4_reconciliation_revised.json",
    "logs/phase2_reconciliation.csv": "logs/phase2_reconciliation.csv",
    "logs/revision_number_provenance.json": "logs/revision_number_provenance.json",
    "logs/adversarial_phase234.json": "logs/adversarial_phase234.json",
    "logs/f04_manifest_verify.json": "logs/f04_manifest_verify.json",
    "logs/release_immutability_check.json": "logs/release_immutability_check.json",
    "logs/p2_input_integrity.json": "logs/p2_input_integrity.json",
    "logs/event_audit_full.csv": "logs/event_audit_full.csv",
    "logs/f02_episode_sensitivity_full.json": "logs/f02_episode_sensitivity_full.json",
    "logs/SEAL_VERIFICATION_original_captured_phase1.json": "logs/SEAL_VERIFICATION_original_captured_phase1.json",
    "reproduced_outputs/run1_workspace/logs/TEST_EXECUTION_RECEIPT.json": "logs/TEST_EXECUTION_RECEIPT.json",
    "logs/run1_finalization.log": "logs/run1_finalization.log",
    # evidence that the pipeline's own validation stage passed 135/135
    "logs/pipeline_run_validation_ALLPASS_1206.log": "logs/pipeline_run_validation_ALLPASS_1206.log",
    "reproduced_outputs/run1_workspace/logs/pipeline_audit_final_completion.log": "logs/pipeline_audit_final_completion.log",
    "reproduced_outputs/run1_workspace/logs/pipeline_verify_preservation.log": "logs/pipeline_verify_preservation.log",
    "reproduced_outputs/run1_workspace/logs/pipeline_repeat_final.log": "logs/pipeline_repeat_final.log",
    "reproduced_outputs/run1_workspace/logs/pipeline_verify_e4_baseline.log": "logs/pipeline_verify_e4_baseline.log",
}

# audit scripts (all of them)
SCRIPT_DIR = os.path.join(AUD, "audit_scripts")
for f in sorted(os.listdir(SCRIPT_DIR)):
    if f.endswith(".py"):
        FILES[f"audit_scripts/{f}"] = f"scripts_and_configs/audit_scripts/{f}"

# reference configs, if present
CONFIG_DIR = os.path.join(REL, "config")
if os.path.isdir(CONFIG_DIR):
    for f in sorted(os.listdir(CONFIG_DIR)):
        if f.endswith(".json"):
            FILES[f"{CONFIG_DIR}/{f}"] = f"scripts_and_configs/reproduction_configs/{f}"


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


if os.path.isdir(STAGE):
    shutil.rmtree(STAGE)
os.makedirs(STAGE)

included, absent = [], []
for src_rel, dst_rel in sorted(set(FILES.items())):
    src = src_rel if os.path.isabs(src_rel) else os.path.join(AUD, src_rel)
    if not os.path.isfile(src):
        absent.append(dst_rel)
        continue
    dst = os.path.join(STAGE, dst_rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    included.append(dict(path=dst_rel, bytes=os.path.getsize(src), sha256=sha256(dst),
                         source=os.path.relpath(src, AUD)))

print(f"included {len(included)} files; absent {len(absent)}")
if absent:
    print("ABSENT (not fabricated):")
    for a in absent:
        print("   ", a)

# ---- manifest ---------------------------------------------------------------
write_ts = datetime.now(timezone.utc).isoformat()
manifest = [
    "# Package manifest",
    "",
    f"Generated {write_ts}",
    "",
    "Source of truth: `paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`",
    "(not duplicated here; its 1,072-file `SHA256SUMS.txt` is verified in",
    "`logs/f04_manifest_verify.json` with 1,071 match / 1 changed / 0 missing / 0 unexpected).",
    "",
    f"## Included files ({len(included)})",
    "",
    "| path | bytes | sha256 |",
    "|---|---:|---|",
]
for r in included:
    manifest.append(f"| `{r['path']}` | {r['bytes']:,} | `{r['sha256'][:16]}…` |")

if absent:
    manifest += ["", f"## Declared but not present ({len(absent)})", "",
                 "These were requested by the package specification and do not exist in this",
                 "audit. They are listed rather than fabricated:", ""]
    for a in absent:
        manifest.append(f"- `{a}` — absent")

manifest += [
    "",
    "## Deliberately not duplicated",
    "",
    "| artifact | location | reason |",
    "|---|---|---|",
    "| Sealed release (1,073 files, 316 MB) | `paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z` | immutable; hash-verified in place |",
    "| Reproduction workspace (1,064 files) | `reproduced_outputs/run1_workspace` | regenerable by `scripts/run_finalization.py` |",
    "| Pinned environment (CPython 3.13.5 + 12 pins) | `env/pakdd2027-repro` | reproducible from `environment_manifest.md` |",
    "",
    "## Integrity summary",
    "",
    "| check | result |",
    "|---|---|",
    "| Pipeline reproduction | PASS — 1,064 files, 0 missing/unexpected/changed |",
    "| Deterministic artifacts | 53/54 byte-identical |",
    "| Tests | 135/135 (writable basetemp); shipped runner 134/135 |",
    "| Event-level MRL | 34/34, worst 9.45e-17 |",
    "| B0 metrics | 627/627, worst 9.71e-17 |",
    "| Manuscript values | 59/59 present and recomputed |",
    "| Revision numbers with provenance | 6/6 |",
    "| Adversarial attacks survived | 20/20 |",
    "| Sealed release changed by audit | 0 |",
    "",
    "## Status vocabulary",
    "",
    "VERIFIED · CONDITIONAL · UNRESOLVED · CONTRADICTED · NOT IDENTIFIED · NOT VERIFIABLE",
    "",
    "See `limitations_and_claims.md` for the classification of every claim.",
    "",
]

with open(os.path.join(STAGE, "package_manifest.md"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(manifest))

# ---- checksums --------------------------------------------------------------
lines = []
for root, _, files in os.walk(STAGE):
    for f in sorted(files):
        p = os.path.join(root, f)
        rel = os.path.relpath(p, STAGE).replace("\\", "/")
        if rel == "SHA256SUMS.txt":
            continue
        lines.append(f"{sha256(p)}  {rel}")
with open(os.path.join(STAGE, "SHA256SUMS.txt"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(sorted(lines)) + "\n")
print(f"checksums: {len(lines)} entries")

# ---- zip --------------------------------------------------------------------
if os.path.exists(ZIP):
    os.remove(ZIP)
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for root, _, files in os.walk(STAGE):
        for f in sorted(files):
            p = os.path.join(root, f)
            z.write(p, os.path.join("PAKDD2027_final_evidence_package",
                                    os.path.relpath(p, STAGE)))
print("wrote", ZIP, f"({os.path.getsize(ZIP):,} bytes)")

json.dump(dict(generated=write_ts, included=included, absent=absent),
          open(os.path.join(AUD, "logs", "package_manifest.json"), "w", encoding="utf-8"),
          indent=2)
