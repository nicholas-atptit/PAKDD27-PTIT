"""Item 3b / 4b: mutation timeline of the sealed release.

Purpose: independent of the manifest, list every file whose mtime is later than the
SHA256SUMS.txt write time (i.e. written after sealing), so we can state precisely what
was touched after the seal and what was not.

Also cross-checks the current SEAL_VERIFICATION.json's covered_bytes against an actual
byte sum of the tree, to test whether the receipt is a genuine re-verification.

Read-only. Writes outputs/repro/item3b_mutation_timeline.json
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

REL = Path(r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
OUT = Path(r"K:/VSEF NEW PAPER/PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/outputs/repro")


def iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    seal_ts = (REL / "SHA256SUMS.txt").stat().st_mtime
    receipt = json.loads((REL / "SEAL_VERIFICATION.json").read_text(encoding="utf-8-sig"))

    rows = []
    total_bytes = 0
    for r, _, fs in os.walk(REL):
        for f in fs:
            p = Path(r) / f
            rel = p.relative_to(REL).as_posix()
            st = p.stat()
            if rel not in ("SHA256SUMS.txt", "SEAL_VERIFICATION.json"):
                total_bytes += st.st_size
            rows.append({"path": rel, "size": st.st_size, "mtime_utc": iso(st.st_mtime),
                         "mtime_ep": st.st_mtime, "after_seal": st.st_mtime > seal_ts})

    after = sorted([r for r in rows if r["after_seal"]], key=lambda x: x["mtime_ep"])

    # classify the post-seal set by extension / role
    role = {}
    for r in after:
        ext = Path(r["path"]).suffix.lower() or "<none>"
        role[ext] = role.get(ext, 0) + 1

    res = {
        "seal_manifest_mtime_utc": iso(seal_ts),
        "total_files": len(rows),
        "total_bytes_excluding_manifest_and_receipt": total_bytes,
        "receipt_covered_bytes": receipt.get("covered_bytes"),
        "receipt_covers_current_tree_exactly": total_bytes == receipt.get("covered_bytes"),
        "files_after_seal_count": len(after),
        "files_after_seal": after,
        "post_seal_extension_histogram": role,
    }
    (OUT / "item3b_mutation_timeline.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "files_after_seal"}, indent=2))
    print("\n--- files written after seal ---")
    for r in after:
        print(f"  {r['mtime_utc']}  {r['size']:>10,}  {r['path']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
