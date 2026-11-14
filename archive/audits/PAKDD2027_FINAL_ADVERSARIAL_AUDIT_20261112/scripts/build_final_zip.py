"""Assemble and validate PAKDD2027_FINAL_INDEPENDENT_REVIEW_READY.zip.

Design constraints:
  * The original release and the original evidence package are READ-ONLY and are copied,
    never replaced.
  * Every file that enters the ZIP is hashed; a SHA256SUMS-style manifest is written and
    then re-verified by reading the ZIP back.
  * Nothing is claimed present that is not on disk; missing deliverables are reported.

Run: python build_final_zip.py [--dry-run]
"""
import argparse
import hashlib
import json
import shutil
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(r"K:\VSEF NEW PAPER")
AUDIT = ROOT / "PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112"
PRIOR_PKG = ROOT / "PAKDD2027_AUDIT_20261112" / "PAKDD2027_final_evidence_package"
REL = ROOT / "paper_outputs" / "PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
STAGE = AUDIT / "stage_package"
ZIP_OUT = AUDIT / "PAKDD2027_FINAL_INDEPENDENT_REVIEW_READY.zip"

# Top-level deliverables required by the task specification
REQUIRED = [
    ("source_artifacts_reaudit.xlsx", "outputs/source_artifacts_reaudit.xlsx"),
    ("image_only_verification.md", "docs/image_only_verification.md"),
    ("missing_source_investigation.md", "docs/missing_source_verification_parent.md"),
    ("controlled_contrast_independent_review.md", "docs/controlled_contrast_independent_review.md"),
    ("reproducibility_exceptions_resolved.md", "docs/reproducibility_exceptions_resolved.md"),
    ("final_scientific_issue_register.md", "docs/final_scientific_issue_register.md"),
    ("manuscript_claims_final_audit.md", "docs/manuscript_claims_final_audit.md"),
    ("manuscript_R4_change_log.md", "docs/manuscript_R4_change_log.md"),
]

# The corrected manuscript ships at top level so a reviewer can read it immediately
MANUSCRIPT = [
    ("manuscript_R4_parent_corrected.tex", "manuscript_revision/main_R4_parent_corrected.tex"),
    ("manuscript_R4_parent_corrected.pdf", "manuscript_revision/main_R4_parent_corrected.pdf"),
]

SUPPORT_DIRS = [
    ("scripts", "scripts"),
    ("logs", "logs"),
    ("outputs", "outputs"),
    ("renders", "renders_xs"),
    ("renders_full_res", "renders"),
]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    print("=== required deliverables ===")
    missing = []
    for name, src in REQUIRED + MANUSCRIPT:
        p = AUDIT / src
        ok = p.exists()
        print(f"  {'OK  ' if ok else 'MISS'} {name:48s} <- {src}")
        if not ok:
            missing.append(name)
    if missing:
        print(f"\nABORT: {len(missing)} required deliverable(s) missing: {missing}")
        print("Build them first; refusing to ship an incomplete package.")
        return 2

    print("\n=== prior evidence package ===")
    if not PRIOR_PKG.exists():
        print(f"ABORT: prior package not found at {PRIOR_PKG}")
        return 2
    prior_files = sorted(p for p in PRIOR_PKG.rglob("*") if p.is_file())
    print(f"  {PRIOR_PKG} -> {len(prior_files)} files")

    if a.dry_run:
        print("\n(dry run: no staging or zip)")
        return 0

    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)

    print("\n=== staging ===")
    n = 0
    # 1. the complete existing evidence package, verbatim, under its original folder name
    dest_prior = STAGE / "01_prior_evidence_package"
    shutil.copytree(PRIOR_PKG, dest_prior)
    n += len(list(dest_prior.rglob("*")))

    # 2. the new review-ready deliverables at top level for reviewer convenience
    for name, src in REQUIRED + MANUSCRIPT:
        shutil.copy2(AUDIT / src, STAGE / name)
        n += 1

    # 3. supporting material
    for sub, src in SUPPORT_DIRS:
        s = AUDIT / src
        if not s.exists():
            print(f"  (skip, absent) {src}")
            continue
        d = STAGE / "02_supporting" / sub
        d.mkdir(parents=True, exist_ok=True)
        for p in s.rglob("*"):
            if p.is_file():
                # exclude reproducible scratch: fresh workspaces and basetemp
                rel = p.relative_to(s).as_posix()
                if rel.startswith("repro/fresh_ws/") or rel.startswith("repro/basetemp/"):
                    continue
                t = d / rel
                t.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, t)
                n += 1

    # 4. a short index so a reviewer knows where to start
    (STAGE / "README_REVIEW_ORDER.md").write_text(INDEX_MD, encoding="utf-8")
    n += 1

    print(f"  staged {n} files -> {STAGE}")

    print("\n=== manifest ===")
    entries = []
    for p in sorted(STAGE.rglob("*")):
        if p.is_file() and p.name != "SHA256SUMS.txt":
            entries.append((p.relative_to(STAGE).as_posix(), sha256(p), p.stat().st_size))
    with (STAGE / "SHA256SUMS.txt").open("w", encoding="utf-8", newline="\n") as fh:
        for rel, h, _sz in entries:
            fh.write(f"{h}  {rel}\n")
    print(f"  {len(entries)} entries, {sum(e[2] for e in entries)/1e6:.1f} MB")

    print("\n=== zip ===")
    if ZIP_OUT.exists():
        ZIP_OUT.unlink()
    ARC_ROOT = "PAKDD2027_FINAL_INDEPENDENT_REVIEW_READY"
    with zipfile.ZipFile(ZIP_OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p in sorted(STAGE.rglob("*")):
            if p.is_file():
                arc = f"{ARC_ROOT}/{p.relative_to(STAGE).as_posix()}"
                z.write(p, arc)
    zsz = ZIP_OUT.stat().st_size
    print(f"  {ZIP_OUT.name}: {zsz/1e6:.2f} MB")
    print(f"  archive root: {ARC_ROOT}/")

    print("\n=== validate the zip by reading it back ===")
    bad = 0
    with zipfile.ZipFile(ZIP_OUT) as z:
        names = z.namelist()
        print(f"  entries: {len(names)}")
        for rel, h, _sz in entries:
            arc = f"{ARC_ROOT}/{rel}"
            if arc not in names:
                print(f"  MISSING IN ZIP: {rel}")
                bad += 1
                continue
            got = hashlib.sha256(z.read(arc)).hexdigest()
            if got != h:
                print(f"  HASH MISMATCH: {rel}")
                bad += 1
    # manifest itself must be in the zip too
    with zipfile.ZipFile(ZIP_OUT) as z:
        if f"{ARC_ROOT}/SHA256SUMS.txt" not in z.namelist():
            print("  MISSING IN ZIP: SHA256SUMS.txt")
            bad += 1

    outer = sha256(ZIP_OUT)
    (AUDIT / "PAKDD2027_FINAL_INDEPENDENT_REVIEW_READY.zip.sha256").write_text(
        f"{outer}  {ZIP_OUT.name}\n", encoding="utf-8")
    print(f"\n  zip sha256: {outer}")
    print(f"  validation: {'PASS' if bad == 0 else f'FAIL ({bad} problems)'}")
    return 0 if bad == 0 else 1


INDEX_MD = """# PAKDD 2027 — final independent-review-ready package

Audit date: 2026-11-12
Prepared by: independent adversarial audit of the PAKDD 2027 evidence release
Sealed release audited (copied, never modified):
  `paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`

## Read in this order

| # | File | Why |
|---:|---|---|
| 1 | `final_scientific_issue_register.md` | Every outstanding issue, with status and consequence |
| 2 | `image_only_verification.md` | The ten previously unread documents, now read page by page |
| 3 | `missing_source_investigation.md` | The seven missing sources, all recovered and hash-verified |
| 4 | `controlled_contrast_independent_review.md` | BTS / SAB / MAPI / INTP mechanism grading |
| 5 | `reproducibility_exceptions_resolved.md` | The reproducibility and seal exceptions |
| 6 | `manuscript_claims_final_audit.md` | Claim-by-claim manuscript verification |
| 7 | `source_artifacts_reaudit.xlsx` | 34-event evidence matrix + per-document detail |

## Layout

- `01_prior_evidence_package/` — the complete earlier evidence package, byte-for-byte
- `02_supporting/scripts/` — every audit script, by area
- `02_supporting/logs/` — execution logs and machine-readable results
- `02_supporting/outputs/` — JSON/CSV/XLSX findings, captured source PDFs
- `02_supporting/renders/` — the 36 rendered pages used to read the image-only documents
- `SHA256SUMS.txt` — hash of every file in this package

## Honest summary

The arithmetic reproduces and the archives are intact. What does NOT hold up is a set of
*interpretive* claims: the number of independent mechanisms, the separability of the four
case components, the horizon-invariance of the reported deltas, and the event-design labels
on several recovered sources. Read the issue register before quoting any mechanism result.

**The manuscript must not be described as fully verified.** Five issues remain UNRESOLVED,
including the absence of any human-labelled validation set.
"""


if __name__ == "__main__":
    sys.exit(main())
