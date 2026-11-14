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


_TREE_CACHE: dict[str, dict[str, str]] = {}


def tree_map(rev: str) -> dict[str, str]:
    """path -> blob id for an entire revision, in one subprocess.

    Resolving blobs one `git rev-parse` at a time costs two processes per moved file,
    which is minutes on a 5,600-file relocation; one `ls-tree -r` is seconds.
    """
    if rev in _TREE_CACHE:
        return _TREE_CACHE[rev]
    if rev == "INDEX":
        raw = git("ls-files", "-s")
        out = {ln.split("\t", 1)[1]: ln.split()[1] for ln in raw.splitlines() if "\t" in ln}
    else:
        raw = git("ls-tree", "-r", rev)
        out = {}
        for ln in raw.splitlines():
            meta, _, path = ln.partition("\t")
            out[path] = meta.split()[2]
    _TREE_CACHE[rev] = out
    return out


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
            before_blob = tree_map(a.before).get(r["old"])
            after_blob = tree_map(a.after).get(r["new"])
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
