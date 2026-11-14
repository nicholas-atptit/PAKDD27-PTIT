"""Item 1/2: build a FRESH additive reproduction copy of the sealed release under my own
workspace, path-substitute the single `workspace` config key, drop only the manifest and
receipt (per README_REPRODUCE.md), and report the copy state.

Never writes into the sealed release.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

REL = Path(r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
WS = Path(r"K:/VSEF NEW PAPER/PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/outputs/repro/fresh_ws")


def main() -> int:
    if WS.exists():
        shutil.rmtree(WS)
    shutil.copytree(REL, WS)
    removed = []
    for name in ("SHA256SUMS.txt", "SEAL_VERIFICATION.json"):
        p = WS / name
        if p.exists():
            p.unlink()
            removed.append(name)

    cfg = WS / "config/run_v1.json"
    data = json.loads(cfg.read_text(encoding="utf-8-sig"))
    before = data["workspace"]
    data["workspace"] = str(WS).replace("/", "\\")
    cfg.write_text(json.dumps(data, indent=2), encoding="utf-8")

    n = sum(1 for _ in WS.rglob("*") if _.is_file())
    print(f"copied_files_after_removal={n}")
    print(f"removed={removed}")
    print(f"workspace_key_before={before}")
    print(f"workspace_key_after={data['workspace']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
