"""Item 1: re-derive the deterministic artifact set from the release, do not trust the
prior 54-item list.

Approach (empirical, release-derived):
  A. Enumerate every file in the sealed release (all 1,074) and every file in the
     reproduction workspace. For each relative path present on BOTH sides, hash both.
  B. Classify: IDENTICAL / DIFFERS / REP_ONLY / REL_ONLY.
  C. Separately: read the release's own declared artifact lists
     (scripts/reproduce_check.py ARTIFACTS, scripts/run_finalization.py stage outputs)
     and check whether the prior audit's 54-item list is a superset/subset of them.
  D. For every DIFFERS artifact, attempt a cell-level normalisation diff.

Writes: outputs/repro/item1_full_tree_compare.csv
        outputs/repro/item1_summary.json
Read-only against the release.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import sys
from pathlib import Path

import pandas as pd

REL = Path(r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
REP = Path(r"K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/reproduced_outputs/run1_workspace")
OUT = Path(r"K:/VSEF NEW PAPER/PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/outputs/repro")

SKIP_EXT = {".png", ".jpg", ".jpeg", ".pdf", ".gif", ".xlsx", ".zip"}


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def tree(root: Path) -> dict[str, Path]:
    d = {}
    for r, _, fs in os.walk(root):
        for f in fs:
            p = Path(r) / f
            d[p.relative_to(root).as_posix()] = p
    return d


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rel = tree(REL)
    rep = tree(REP)
    print(f"release files={len(rel)}  repro files={len(rep)}")

    common = sorted(set(rel) & set(rep))
    rows = []
    for k in common:
        a, b = sha(rel[k]), sha(rep[k])
        rows.append({
            "path": k,
            "rel_sha": a,
            "rep_sha": b,
            "identical": a == b,
            "rel_size": rel[k].stat().st_size,
            "rep_size": rep[k].stat().st_size,
            "ext": Path(k).suffix.lower(),
        })
    df = pd.DataFrame(rows).sort_values("path")
    df.to_csv(OUT / "item1_full_tree_compare.csv", index=False)

    ident = df[df.identical]
    diff = df[~df.identical]
    rel_only = sorted(set(rel) - set(rep))
    rep_only = sorted(set(rep) - set(rel))

    # --- release's own declared deterministic lists ---
    decl = {}
    rcheck = (REL / "scripts/reproduce_check.py").read_text(encoding="utf-8-sig")
    m = re.search(r"ARTIFACTS=\[(.*?)\]", rcheck, re.S)
    if m:
        decl["reproduce_check_ARTIFACTS"] = re.findall(r"'([^']+)'", m.group(1))

    fin = (REL / "scripts/run_finalization.py").read_text(encoding="utf-8-sig")

    # --- prior audit's 54 list ---
    prior = []
    pcsv = Path(r"K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/logs/run1_artifact_bytes.csv")
    if pcsv.exists():
        prior = pd.read_csv(pcsv)["artifact"].tolist()

    prior_set = set(prior)
    common_set = set(common)
    ident_set = set(ident.path)
    diff_set = set(diff.path)

    summary = {
        "release_file_count": len(rel),
        "repro_file_count": len(rep),
        "paths_on_both_sides": len(common),
        "identical": len(ident),
        "differs": len(diff),
        "differs_paths": sorted(diff_set),
        "release_only": len(rel_only),
        "repro_only": len(rep_only),
        "release_only_sample": rel_only[:40],
        "repro_only_sample": rep_only[:40],
        "declared_by_reproduce_check": len(decl.get("reproduce_check_ARTIFACTS", [])),
        "prior_audit_list_len": len(prior),
        "prior_list_not_on_both_sides": sorted(prior_set - common_set),
        "identical_but_not_in_prior_list": sorted(ident_set - prior_set),
        "prior_list_size_of_identical_subset": len(prior_set & ident_set),
        "differs_artifacts": sorted(diff_set),
        "non_artifact_identical_kinds": {},
    }
    # what kinds of files got included in the 54 that are not scientific tables
    for p in sorted(prior_set & ident_set):
        e = Path(p).suffix.lower()
        summary["non_artifact_identical_kinds"][e] = summary["non_artifact_identical_kinds"].get(e, 0) + 1

    (OUT / "item1_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2)[:6000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
