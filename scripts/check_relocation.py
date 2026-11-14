#!/usr/bin/env python3
"""Prove that a tree reorganisation moved files without changing them.

Compares two commits and reports, for every path that changed:

  MOVED     same blob content, different path      (a rename)
  EDITED    content changed in place               (must be an intended edit)
  ADDED     new path
  REMOVED   path gone, no counterpart

The point of the check is the claim "the archive was relocated, not rewritten". A rename with an
unchanged blob is proof; an edited file inside a frozen package is a finding.

Usage
  python scripts/check_relocation.py --before c254ec0 --after HEAD
  python scripts/check_relocation.py --before c254ec0 --after INDEX      # staged, pre-commit
  python scripts/check_relocation.py --before c254ec0 --after HEAD --json
  python scripts/check_relocation.py --before c254ec0 --after HEAD --fail-on archive/
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def changed_paths(before: str, after: str) -> list[dict]:
    """Return [{status, old, new, old_blob, new_blob}] for every change between two commits."""
    if after == "INDEX":
        raw = git("diff", "-M", "--name-status", "--cached", before)
    else:
        raw = git("diff", "-M", "--name-status", before, after)
    out = []
    for line in raw.splitlines():
        fields = line.split("\t")
        status = fields[0]
        if status.startswith("R"):
            out.append({"status": "R", "old": fields[1], "new": fields[2]})
        elif status.startswith("A"):
            out.append({"status": "A", "old": None, "new": fields[1]})
        elif status.startswith("D"):
            out.append({"status": "D", "old": fields[1], "new": None})
        elif status.startswith("M"):
            out.append({"status": "M", "old": fields[1], "new": fields[1]})
    return out


def blob(rev: str, path: str) -> str:
    """Blob id of `path` at `rev`; `INDEX` means the staged version."""
    if rev == "INDEX":
        line = git("ls-files", "-s", "--", path).strip()
        if not line:
            return ""
        return line.split()[1]
    return git("rev-parse", f"{rev}:{path}").strip()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--before", required=True)
    ap.add_argument("--after", default="HEAD")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-on", default=None,
                    help="prefix whose packages must contain no edits (e.g. archive/)")
    a = ap.parse_args()

    rows = changed_paths(a.before, a.after)
    moved = edited = added = removed = 0
    findings: list[str] = []

    for r in rows:
        if r["status"] == "R":
            before_blob, after_blob = blob(a.before, r["old"]), blob(a.after, r["new"])
            if before_blob == after_blob:
                moved += 1
            else:
                findings.append(f"RENAME WITH CONTENT CHANGE {r['old']} -> {r['new']}")
                edited += 1
        elif r["status"] == "M":
            edited += 1
            if a.fail_on and r["old"].startswith(a.fail_on):
                findings.append(f"EDIT INSIDE FROZEN PACKAGE {r['old']}")
        elif r["status"] == "A":
            added += 1
        elif r["status"] == "D":
            removed += 1

    verdict = "OK" if not findings else "REVIEW"
    if a.json:
        print(json.dumps({"before": a.before, "after": a.after, "moved": moved, "edited": edited,
                          "added": added, "removed": removed, "findings": findings,
                          "verdict": verdict}, indent=2))
    else:
        print(f"before {a.before}  after {a.after}")
        print(f"  moved   {moved:5d}  (rename, identical blob)")
        print(f"  edited  {edited:5d}")
        print(f"  added   {added:5d}")
        print(f"  removed {removed:5d}")
        for f in findings[:40]:
            print("  FINDING:", f)
        print(f"verdict {verdict}")

    # A relocation must not lose or duplicate content: every removal should have a counterpart.
    if removed and moved < removed:
        print(f"  note: {removed} removals but only {moved} renames — inspect before merging")
    return 0 if verdict == "OK" else 1


if __name__ == "__main__":
    sys.exit(main())
