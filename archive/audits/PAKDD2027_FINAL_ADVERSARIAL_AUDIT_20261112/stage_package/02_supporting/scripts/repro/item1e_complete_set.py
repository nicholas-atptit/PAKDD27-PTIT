"""Item 1e: the COMPLETE release-declared deterministic set = union of all three lists the
release itself declares as deterministic:

  * scripts/reproduce_check.py ARTIFACTS           (repeatability criterion A)
  * scripts/repeat_final.py  ARTIFACTS             (fresh-repeat criterion B)
  * figures/FIGURE_MANIFEST.csv path + data_path   (figure formats + figure data)

Tests every member for byte identity against the FRESH full-pipeline reproduction, and
compares coverage against the prior audit's 54-item list.

Writes outputs/repro/item1e_complete_set.json
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import pandas as pd

REL = Path(r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
FRESH = Path(r"K:/VSEF NEW PAPER/PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/outputs/repro/fresh_ws")
OUT = Path(r"K:/VSEF NEW PAPER/PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/outputs/repro")


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def parse_list(src: str, var: str) -> list[str]:
    m = re.search(rf"{var}\s*=\s*\[(.*?)\]", src, re.S)
    return re.findall(r"'([^']+)'", m.group(1)) if m else []


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rc = (REL / "scripts/reproduce_check.py").read_text(encoding="utf-8-sig")
    rf = (REL / "scripts/repeat_final.py").read_text(encoding="utf-8-sig")
    A = parse_list(rc, "ARTIFACTS")
    B = parse_list(rf, "ARTIFACTS")
    fig = pd.read_csv(REL / "figures/FIGURE_MANIFEST.csv")
    C = sorted({str(x).replace("\\", "/") for x in set(fig.path) | set(fig.data_path)})
    A = [a.replace("\\", "/") for a in A]
    B = [b.replace("\\", "/") for b in B]
    universe = sorted(set(A) | set(B) | set(C))

    prior = pd.read_csv(Path(r"K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/logs/run1_artifact_bytes.csv")).artifact.tolist()

    rows = []
    for a in universe:
        po, pf = REL / a, FRESH / a
        ho = sha(po) if po.is_file() else None
        hf = sha(pf) if pf.is_file() else None
        rows.append({"artifact": a,
                     "in_reproduce_check": a in A, "in_repeat_final": a in B, "in_figure_manifest": a in C,
                     "rel_exists": po.is_file(), "fresh_exists": pf.is_file(),
                     "identical": (ho is not None and ho == hf), "rel_sha": ho, "fresh_sha": hf})
    d = pd.DataFrame(rows).sort_values("artifact")
    d.to_csv(OUT / "item1e_complete_set.csv", index=False)

    res = {
        "list_sizes": {"reproduce_check": len(A), "repeat_final": len(B), "figure_manifest_paths": len(C)},
        "union_complete_deterministic_set_n": len(universe),
        "identical": int(d.identical.sum()),
        "differing": sorted(d[d.identical == False].artifact.tolist()),
        "absent_from_fresh": sorted(d[d.fresh_exists == False].artifact.tolist()),
        "prior_54_n": len(prior),
        "prior_54_in_complete_set": len(set(prior) & set(universe)),
        "prior_54_outside_complete_set": sorted(set(prior) - set(universe)),
        "complete_set_members_prior_audit_omitted": sorted(set(universe) - set(prior)),
        "complete_set_omitted_n": len(set(universe) - set(prior)),
        "union_is_58": len(universe) == 58,
    }
    (OUT / "item1e_complete_set.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
