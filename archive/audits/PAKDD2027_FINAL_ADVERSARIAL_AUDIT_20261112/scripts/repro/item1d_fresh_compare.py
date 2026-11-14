"""Item 1d: byte-identity of the FRESH full-pipeline reproduction against the sealed release.

Compares the fresh workspace (outputs/repro/fresh_ws, produced by an independent full
`run_finalization.py`) with the sealed release, restricted to the release's own declared
deterministic set (repeat_final.ARTIFACTS + figure manifest), and separately across the
whole tree.

Also emits a cell-level normalised diff for every non-identical scientific CSV.

Writes outputs/repro/item1d_fresh_compare.json
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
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


def norm(s: pd.Series) -> pd.Series:
    out = s.astype("string")
    for pref in (str(REL), str(FRESH), str(REL).replace("/", "\\"), str(FRESH).replace("/", "\\")):
        out = out.str.replace(pref, "<WS>", regex=False)
    return out


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rf = (REL / "scripts/repeat_final.py").read_text(encoding="utf-8-sig")
    artifacts = parse_list(rf, "ARTIFACTS")
    fig = pd.read_csv(REL / "figures/FIGURE_MANIFEST.csv")
    figs = sorted(set(fig.path) | set(fig.data_path))
    declared = sorted(set(artifacts) | set(figs))

    rows = []
    for a in declared:
        po, pf = REL / a, FRESH / a
        ho = sha(po) if po.is_file() else None
        hf = sha(pf) if pf.is_file() else None
        rows.append({"artifact": a, "rel_exists": po.is_file(), "fresh_exists": pf.is_file(),
                     "identical": (ho is not None and ho == hf), "rel_sha": ho, "fresh_sha": hf})
    d = pd.DataFrame(rows)

    diffs = []
    for a in d[d.identical == False].artifact:
        p1, p2 = REL / a, FRESH / a
        if not (p1.is_file() and p2.is_file()):
            diffs.append({"artifact": a, "error": "missing one side"})
            continue
        if a.endswith(".csv"):
            try:
                x = pd.read_csv(p1, dtype=str, keep_default_na=False)
                y = pd.read_csv(p2, dtype=str, keep_default_na=False)
            except Exception as e:  # noqa: BLE001
                diffs.append({"artifact": a, "error": repr(e)})
                continue
            only_x = [c for c in x.columns if c not in y.columns]
            only_y = [c for c in y.columns if c not in x.columns]
            common = [c for c in x.columns if c in y.columns]
            rec = {"artifact": a, "shape_rel": list(x.shape), "shape_fresh": list(y.shape),
                   "cols_only_release": only_x, "cols_only_fresh": only_y,
                   "col_order_same": list(x.columns) == list(y.columns)}
            if x.shape[0] != y.shape[0]:
                rec["row_mismatch"] = True
            else:
                raw = int(sum(int((x[c] != y[c]).sum()) for c in common))
                n = int(sum(int((norm(x[c]) != norm(y[c])).sum()) for c in common))
                rec["raw_cell_diffs"] = raw
                rec["normalised_cell_diffs"] = n
                rec["cells_compared"] = int(x.shape[0] * len(common))
                rec["differing_cols"] = {c: int((norm(x[c]) != norm(y[c])).sum())
                                         for c in common if int((norm(x[c]) != norm(y[c])).sum())}
            diffs.append(rec)
        else:
            t1 = p1.read_text(encoding="utf-8-sig", errors="replace")
            t2 = p2.read_text(encoding="utf-8-sig", errors="replace")
            n1 = t1
            n2 = t2
            for pref in (str(REL), str(FRESH), str(REL).replace("/", "\\"), str(FRESH).replace("/", "\\")):
                n1 = n1.replace(pref, "<WS>")
                n2 = n2.replace(pref, "<WS>")
            diffs.append({"artifact": a, "identical_after_path_normalisation": n1 == n2,
                          "len_rel": len(t1), "len_fresh": len(t2)})

    # whole-tree
    tree_rel = {p.relative_to(REL).as_posix(): p for p in REL.rglob("*") if p.is_file()}
    tree_f = {p.relative_to(FRESH).as_posix(): p for p in FRESH.rglob("*") if p.is_file()}
    common_paths = set(tree_rel) & set(tree_f)
    ident_all = [k for k in common_paths if tree_rel[k].stat().st_size == tree_f[k].stat().st_size
                 and sha(tree_rel[k]) == sha(tree_f[k])]

    res = {
        "declared_set_n": len(declared),
        "declared_identical": int(d.identical.sum()),
        "declared_differing": sorted(d[d.identical == False].artifact.tolist()),
        "declared_missing_in_fresh": sorted(d[d.fresh_exists == False].artifact.tolist()),
        "diff_details": diffs,
        "tree_common_paths": len(common_paths),
        "tree_identical": len(ident_all),
        "tree_rel_only": sorted(set(tree_rel) - set(tree_f)),
        "tree_fresh_only_count": len(set(tree_f) - set(tree_rel)),
    }
    (OUT / "item1d_fresh_compare.json").write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
    d.to_csv(OUT / "item1d_declared_set_compare.csv", index=False)
    print(json.dumps(res, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
