"""Item 3 + 4: the overwritten receipt and the README seal-integrity incident.

Item 3: compare the current release/SEAL_VERIFICATION.json against the preserved original
        captured in Phase 1. Decide, field by field, what differs and whether the difference
        is consistent with a re-verification (not a data change).
Item 4: README_REPRODUCE.md declared-vs-actual SHA-256, size arithmetic, mtime evidence,
        and a scan for any other non-manifest-conforming file. Also searches for any
        surviving copy of the original README bytes.

Read-only. Writes outputs/repro/item3_4_receipt.json
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

REL = Path(r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
AUD = Path(r"K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112")
OUT = Path(r"K:/VSEF NEW PAPER/PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/outputs/repro")


def iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)

    # ---------- item 3: receipt comparison ----------
    cur = json.loads((REL / "SEAL_VERIFICATION.json").read_text(encoding="utf-8-sig"))
    orig_wrap = json.loads((AUD / "logs/SEAL_VERIFICATION_original_captured_phase1.json").read_text(encoding="utf-8-sig"))
    orig = {k: v for k, v in orig_wrap.items() if not k.startswith("_") and k != "captured_during"}

    fields = sorted(set(cur) | set(orig))
    diff_fields = {}
    for f in fields:
        a, b = orig.get(f, "<absent>"), cur.get(f, "<absent>")
        if a != b:
            diff_fields[f] = {"original": a, "current": b}

    readme = REL / "README_REPRODUCE.md"
    readme_sha = hashlib.sha256(readme.read_bytes()).hexdigest()
    readme_size = readme.stat().st_size
    readme_mtime = readme.stat().st_mtime
    seal_mtime = (REL / "SEAL_VERIFICATION.json").stat().st_mtime
    sums_mtime = (REL / "SHA256SUMS.txt").stat().st_mtime

    declared_line = None
    for ln in (REL / "SHA256SUMS.txt").read_text(encoding="utf-8-sig").splitlines():
        if ln.endswith("  README_REPRODUCE.md"):
            declared_line = ln.split("  ")[0]
    declared_size_implied = orig["covered_bytes"]
    cur_covered = cur.get("covered_bytes")

    # does the current receipt's covered_bytes equal the *current* tree minus manifest+receipt?
    tot = 0
    for r, _, fs in os.walk(REL):
        for f in fs:
            p = Path(r) / f
            relp = p.relative_to(REL).as_posix()
            if relp in ("SHA256SUMS.txt", "SEAL_VERIFICATION.json"):
                continue
            tot += p.stat().st_size

    # ---------- item 4: any surviving original README bytes? ----------
    candidates = []
    for root in (REL, REL / "legacy_validation", AUD, Path(r"K:/VSEF NEW PAPER/PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112")):
        if not root.exists():
            continue
        for r, _, fs in os.walk(root):
            for f in fs:
                if "README" not in f.upper():
                    continue
                p = Path(r) / f
                try:
                    h = hashlib.sha256(p.read_bytes()).hexdigest()
                except OSError:
                    continue
                candidates.append({
                    "path": str(p),
                    "sha256": h,
                    "size": p.stat().st_size,
                    "matches_declared_original": h == declared_line,
                })

    res = {
        "item3": {
            "current_verified_at_utc": cur.get("verified_at_utc"),
            "original_verified_at_utc": orig.get("verified_at_utc"),
            "current_status": cur.get("status"),
            "original_status": orig.get("status"),
            "differs": bool(diff_fields),
            "differing_fields": diff_fields,
            "field_count_original": len(orig),
            "field_count_current": len(cur),
            "identical_fields": [f for f in fields if f not in diff_fields],
            "current_mtime_utc": iso(seal_mtime),
            "current_size_bytes": (REL / "SEAL_VERIFICATION.json").stat().st_size,
            "manifest_sha256_unchanged": cur.get("manifest_sha256") == orig.get("manifest_sha256"),
            "manifest_sha256": cur.get("manifest_sha256"),
            "covered_files_unchanged": cur.get("covered_files") == orig.get("covered_files"),
            "covered_bytes_original": orig.get("covered_bytes"),
            "covered_bytes_current": cur_covered,
            "covered_bytes_delta": (cur_covered - orig["covered_bytes"]) if cur_covered else None,
            "tree_bytes_excluding_manifest_and_receipt": tot,
            "tree_bytes_minus_current_covered": tot - cur_covered if cur_covered else None,
        },
        "item4": {
            "readme_declared_sha256": declared_line,
            "readme_actual_sha256": readme_sha,
            "hash_matches": declared_line == readme_sha,
            "readme_size_now": readme_size,
            "readme_mtime_utc": iso(readme_mtime),
            "sha256sums_mtime_utc": iso(sums_mtime),
            "seal_verification_mtime_utc": iso(seal_mtime),
            "minutes_readme_after_manifest": round((readme_mtime - sums_mtime) / 60.0, 3),
            "implied_original_size": orig["covered_bytes"],
            "size_delta_vs_original_receipt": (cur_covered - orig["covered_bytes"]) if cur_covered else None,
            "original_size_if_6094": 6094,
            "observed_minus_6094": readme_size - 6094,
            "covered_bytes_delta_equals_readme_delta": (cur_covered - orig["covered_bytes"]) == (readme_size - 6094) if cur_covered else None,
            "surviving_readme_candidates": candidates,
            "original_bytes_recoverable": any(c["matches_declared_original"] for c in candidates),
        },
    }
    (OUT / "item3_4_receipt.json").write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
    print(json.dumps(res, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
