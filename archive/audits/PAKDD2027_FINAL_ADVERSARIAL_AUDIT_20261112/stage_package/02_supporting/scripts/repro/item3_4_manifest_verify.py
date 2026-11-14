"""Item 3/4: independent, read-only full manifest verification.

Parses SHA256SUMS.txt from the sealed release and recomputes every declared SHA-256,
WITHOUT invoking scripts/seal_release.py (which writes SEAL_VERIFICATION.json into the
tree). No file inside the release is opened for writing.

Outputs JSON to PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/outputs/repro/item3_4_manifest.json
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

RELEASE = Path(r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
OUT = Path(r"K:/VSEF NEW PAPER/PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/outputs/repro")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    manifest_path = RELEASE / "SHA256SUMS.txt"
    raw = manifest_path.read_bytes()
    manifest_sha = hashlib.sha256(raw).hexdigest()
    lines = [ln for ln in raw.decode("utf-8-sig").splitlines() if ln.strip()]

    declared: dict[str, str] = {}
    dupes = []
    malformed = []
    for ln in lines:
        parts = ln.split("  ", 1)
        if len(parts) != 2:
            malformed.append(ln)
            continue
        digest, rel = parts
        rel = rel.strip().replace("\\", "/")
        if rel in declared:
            dupes.append(rel)
        declared[rel] = digest.strip().lower()

    ok, changed, missing = [], [], []
    covered_bytes = 0
    t0 = time.time()
    for rel, want in declared.items():
        p = RELEASE / rel
        if not p.is_file():
            missing.append(rel)
            continue
        covered_bytes += p.stat().st_size
        got = sha256_file(p)
        if got == want:
            ok.append(rel)
        else:
            changed.append({
                "path": rel,
                "declared": want,
                "actual": got,
                "size_now": p.stat().st_size,
                "mtime_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(p.stat().st_mtime)),
            })

    # enumerate every file actually in the tree, compare with the declared set
    actual_files = set()
    for root, dirs, files in os.walk(RELEASE):
        for f in files:
            fp = Path(root) / f
            actual_files.add(fp.relative_to(RELEASE).as_posix())
    declared_set = set(declared)
    unexpected = sorted(actual_files - declared_set)
    missing_from_tree = sorted(declared_set - actual_files)

    res = {
        "release": str(RELEASE),
        "manifest_sha256": manifest_sha,
        "manifest_bytes": len(raw),
        "declared_entries": len(declared),
        "manifest_line_count": len(lines),
        "duplicate_entries": dupes,
        "malformed_lines": malformed,
        "verified_ok": len(ok),
        "changed": changed,
        "missing": missing,
        "covered_bytes_now": covered_bytes,
        "files_in_tree": len(actual_files),
        "unexpected_files_in_tree": unexpected,
        "declared_but_absent": missing_from_tree,
        "elapsed_s": round(time.time() - t0, 2),
    }
    (OUT / "item3_4_manifest.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
