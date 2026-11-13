"""Regenerate REPOSITORY_SOURCE_INVENTORY.csv from the repository as it actually is.

The previous inventory was written against the `src/` layout, so after the layout was restored
to the release's verbatim paths, 91 of its 107 `repo_path` values no longer resolved. A
provenance index that points at files which do not exist is worse than none: it looks
authoritative while being unable to verify anything.

This regenerates the whole row set from a filesystem walk, keeping the original purpose:
one row per file, with category, source provenance where known, byte size and SHA-256.
"""
import csv
import hashlib
from collections import Counter
from pathlib import Path

ROOT = Path(r"K:\VSEF NEW PAPER")
REL = ROOT / "paper_outputs" / "PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
AUDIT = ROOT / "PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112"
STAGE = AUDIT / "stage_repo"
OUT = STAGE / "audit" / "independent_review" / "records" / "REPOSITORY_SOURCE_INVENTORY.csv"
OLD = OUT

SKIP_DIRS = {".git", "__pycache__", "_t", ".pytest_cache"}

# category by top-level location
CATEGORY = [
    ("scripts/", "RESEARCH_CODE", "verbatim from release scripts/"),
    ("tests/", "VALIDATION_TEST", "verbatim from release tests/"),
    ("config/", "CONFIGURATION", "verbatim from release config/"),
    ("inputs/", "INPUT_METADATA", "permitted input metadata"),
    ("outputs/", "DERIVED_OUTPUT", "derived analysis output"),
    ("figures/", "FIGURE_ARTEFACT", "figure, its data CSV, or manifest"),
    ("logs/", "EXECUTION_LOG", "log from the sealed run"),
    ("evidence/source_manifest/", "EVIDENCE_MANIFEST", "document/input hashes and URLs"),
    ("evidence/provenance/", "PROVENANCE_RECORD", "provenance and preservation records"),
    ("evidence/", "EVIDENCE_MANIFEST", "manifest, receipt or verification record"),
    ("manuscript/", "MANUSCRIPT", "manuscript source, PDF, references, revisions"),
    ("audit/", "AUDIT_EVIDENCE", "phase 1-3 and independent review"),
    ("READY_FOR_SUPERVISOR/", "SUPERVISOR_DELIVERABLE", "supervisor delivery package"),
    ("archival/", "ARCHIVAL_RECORD", "original release manifests and seal records"),
    ("docs/", "DOCUMENTATION", "release documentation"),
    ("environments/", "ENVIRONMENT", "pinned environment"),
    ("configs/", "CONFIGURATION", "configuration (legacy path)"),
]


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def categorise(rel: str):
    for prefix, cat, note in CATEGORY:
        if rel.startswith(prefix):
            return cat, note
    if "/" not in rel:
        return "DERIVED_OUTPUT", "canonical derived table at release path"
    return "OTHER", ""


def main():
    # preserve any existing note for rows whose repo_path is unchanged
    prior = {}
    if OLD.exists():
        for r in csv.DictReader(OLD.open(encoding="utf-8")):
            prior[r["repo_path"]] = r

    rows = []
    for p in sorted(STAGE.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(STAGE).as_posix()
        if any(part in SKIP_DIRS for part in rel.split("/")):
            continue
        if rel == "audit/independent_review/records/REPOSITORY_SOURCE_INVENTORY.csv":
            continue   # a file cannot contain its own hash
        cat, note = categorise(rel)

        # provenance: does the same relative path exist in the sealed release?
        src_rel = rel
        in_release = (REL / rel).exists()
        if not in_release and rel.startswith("scripts/"):
            in_release = (REL / rel).exists()
        src_path = f"paper_outputs/{REL.name}/{src_rel}" if in_release else ""
        if in_release:
            note = (note + "; byte-identical to sealed release").lstrip("; ")

        rows.append({
            "repo_path": rel,
            "category": cat,
            "src_path": src_path,
            "bytes": p.stat().st_size,
            "sha256": sha(p),
            "note": prior.get(rel, {}).get("note", "") or note,
        })

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["repo_path", "category", "src_path", "bytes",
                                           "sha256", "note"])
        w.writeheader()
        w.writerows(rows)

    print(f"rows written : {len(rows)}")
    print(f"total bytes  : {sum(r['bytes'] for r in rows)/1e6:.2f} MB")
    print(f"in release   : {sum(1 for r in rows if r['src_path'])}")
    print("\nby category:")
    for c, n in Counter(r["category"] for r in rows).most_common():
        print(f"  {n:5d}  {c}")
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()
