"""Verify every mirrored file is byte-identical to the sealed release, and restore any that drifted.

Running the shipped test suite inside the staged repository mutated at least one artifact,
because `test_report_regeneration_handles_existing_numeric_enrichment_columns` regenerates
RECOVERED_DOCUMENT_REVIEW.csv in place (the enrichment path appends 14 columns).

This script makes the drift explicit and repairable, and reports it rather than hiding it.
"""
import hashlib
import shutil
import sys
from pathlib import Path

ROOT = Path(r"K:\VSEF NEW PAPER")
REL = ROOT / "paper_outputs" / "PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
STAGE = ROOT / "PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112" / "stage_repo"

# Files the audit/supervisor build owns; never compare these against the release.
OWNED = ("manuscript/", "audit/", "READY_FOR_SUPERVISOR/", "docs/", "archival/",
         "environments/", "config/", ".git", "logs/", "_t")

# Deliberate, documented modifications to a release file. Each must state why, so the
# divergence is auditable rather than silently repaired away.
INTENTIONAL = {
    "scripts/vdq/io.py":
        "ROOT is now overridable via PAKDD27_DATA_ROOT instead of being hardcoded to the "
        "author's K: drive, so an entitled reviewer can run the price layer at any path. "
        "Behaviour is unchanged when the variable is unset.",
}


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main(repair: bool) -> int:
    same = diff = 0
    drift = []
    for rel_path in sorted(REL.rglob("*")):
        if not rel_path.is_file():
            continue
        rel = rel_path.relative_to(REL).as_posix()
        if "__pycache__" in rel or rel.endswith(".pyc"):
            continue
        mine = STAGE / rel
        if not mine.exists():
            continue
        if rel in INTENTIONAL:
            continue
        if sha(mine) != sha(rel_path):
            diff += 1
            drift.append((rel, rel_path.stat().st_size, mine.stat().st_size))
        else:
            same += 1

    print(f"identical : {same}")
    print(f"drifted   : {diff}")
    for rel, a, b in drift:
        print(f"  {rel}\n     release {a} bytes -> repo {b} bytes")

    if drift and repair:
        for rel, _, _ in drift:
            shutil.copy2(REL / rel, STAGE / rel)
        print(f"\nrestored {len(drift)} file(s) from the sealed release")
        bad = sum(1 for rel, _, _ in drift if sha(STAGE / rel) != sha(REL / rel))
        print(f"post-restore mismatches: {bad}")
        return 1 if bad else 0
    return 1 if diff else 0


if __name__ == "__main__":
    raise SystemExit(main("--repair" in sys.argv))
