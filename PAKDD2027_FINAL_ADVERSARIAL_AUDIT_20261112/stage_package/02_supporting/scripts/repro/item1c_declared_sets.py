"""Item 1c: derive the deterministic artifact set from the RELEASE's own definitions
(repeat_final.ARTIFACTS + figures/FIGURE_MANIFEST.csv path/data_path, and
reproduce_check.ARTIFACTS) and test byte-identity of every member against the
reproduction copy.

Also reconstruct the state machine: which files the release itself declares deterministic
vs. which the prior audit's 54-item list contains, and where the lists disagree.

Writes outputs/repro/item1c_declared_sets.json
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

import pandas as pd

REL = Path(r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
REP = Path(r"K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/reproduced_outputs/run1_workspace")
OUT = Path(r"K:/VSEF NEW PAPER/PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/outputs/repro")


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def parse_list(src: str, varname: str) -> list[str]:
    m = re.search(rf"{varname}\s*=\s*\[(.*?)\]", src, re.S)
    if not m:
        return []
    return re.findall(r"'([^']+)'", m.group(1))


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rf = (REL / "scripts/repeat_final.py").read_text(encoding="utf-8-sig")
    rc = (REL / "scripts/reproduce_check.py").read_text(encoding="utf-8-sig")

    repeat_artifacts = parse_list(rf, "ARTIFACTS")
    rcheck_artifacts = parse_list(rc, "ARTIFACTS")
    steps = parse_list(rf, "STEPS")

    fig = pd.read_csv(REL / "figures/FIGURE_MANIFEST.csv")
    fig_paths = sorted(set(fig.path) | set(fig.data_path))

    release_set = sorted(set(repeat_artifacts) | set(fig_paths))

    prior = pd.read_csv(Path(r"K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/logs/run1_artifact_bytes.csv"))
    prior_list = prior.artifact.tolist()

    def status(name: str) -> dict:
        po, pr = REL / name, REP / name
        if not po.is_file():
            return {"artifact": name, "rel": False, "rep": pr.is_file(), "identical": None}
        ho = sha(po)
        hr = sha(pr) if pr.is_file() else None
        return {"artifact": name, "rel": True, "rep": pr.is_file(),
                "identical": ho == hr, "rel_sha": ho, "rep_sha": hr}

    rel_status = [status(a) for a in release_set]
    df = pd.DataFrame(rel_status)
    df.to_csv(OUT / "item1c_release_defined_set.csv", index=False)

    dups_prior = [a for a in set(prior_list) if prior_list.count(a) > 1]
    res = {
        "repeat_final_ARTIFACTS_n": len(repeat_artifacts),
        "reproduce_check_ARTIFACTS_n": len(rcheck_artifacts),
        "repeat_final_STEPS": steps,
        "figure_manifest_rows": len(fig),
        "figure_paths_n": len(set(fig.path)),
        "figure_data_paths_n": len(set(fig.data_path)),
        "release_defined_deterministic_set_n": len(release_set),
        "release_defined_identical_n": int(df.identical.fillna(False).sum()),
        "release_defined_differing": sorted(df[df.identical == False].artifact.tolist()),
        "release_defined_absent_from_repro": sorted(df[df.rep == False].artifact.tolist()),
        "prior_54_n": len(prior_list),
        "prior_54_unique_n": len(set(prior_list)),
        "prior_54_duplicates": dups_prior,
        "prior_54_in_release_set": len(set(prior_list) & set(release_set)),
        "prior_54_not_in_release_set": sorted(set(prior_list) - set(release_set)),
        "release_set_missing_from_prior_54": sorted(set(release_set) - set(prior_list)),
        "reproduce_check_not_in_release_set": sorted(set(rcheck_artifacts) - set(release_set)),
    }
    (OUT / "item1c_declared_sets.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
