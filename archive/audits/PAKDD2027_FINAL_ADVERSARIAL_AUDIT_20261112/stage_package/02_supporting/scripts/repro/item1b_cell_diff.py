"""Item 1b: cell-level normalised diff for every differing scientific artifact.

For each artifact that is not byte-identical between the release and the reproduction
copy, load both sides, normalise each side's own workspace prefix (and its variants) to a
sentinel, and count differing cells / added or removed columns / added or removed rows.

Read-only. Writes outputs/repro/item1_cell_diff.json
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

REL = Path(r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
REP = Path(r"K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/reproduced_outputs/run1_workspace")
OUT = Path(r"K:/VSEF NEW PAPER/PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/outputs/repro")

TARGETS = [
    "RECOVERED_DOCUMENT_REVIEW.csv",
    "BASELINE_VS_E4_RESULTS.csv",
    "E4_EVENT_LEVEL_IMPACT_ATTRIBUTION.csv",
    "ENVIRONMENT_MANIFEST.json",
    "config/run_v1.json",
    "evidence/ACTIVE_DOCUMENT_MANIFEST.csv",
    "evidence/Q5_RECIPROCAL_LINK_CHECK.csv",
    "evidence/FINAL_PRESERVATION_VERIFICATION.json",
    "evidence/SEALED_E4_RECONCILIATION.json",
    "logs/TEST_EXECUTION_RECEIPT.json",
    "outputs/RUN_COMPLETION.json",
    "outputs/FINAL_ANALYSIS_EXECUTION.json",
    "outputs/FINAL_COMPLETION_AUDIT.json",
    "outputs/FINAL_REPEATABILITY.json",
    "outputs/FINAL_REPEATABILITY_ARTIFACTS.csv",
    "outputs/INDEPENDENT_REFERENCE_INSPECTION.json",
    "outputs/AUTHOR_HANDOFF_BUILD.json",
    "outputs/REPORT_BUILD_RECEIPT.json",
]

REL_PREFIX = str(REL).replace("\\", "/")
REP_PREFIX = str(REP).replace("\\", "/")


def norm_series(s: pd.Series) -> pd.Series:
    out = s.astype("string")
    for pref, tag in (
        (REL_PREFIX, "<WS>"),
        (REP_PREFIX, "<WS>"),
        (REL_PREFIX.replace("/", "\\\\"), "<WS>"),
        (REP_PREFIX.replace("/", "\\\\"), "<WS>"),
        (str(REL).replace("/", "\\"), "<WS>"),
        (str(REP).replace("/", "\\"), "<WS>"),
    ):
        out = out.str.replace(pref, tag, regex=False)
    return out


def csv_diff(name: str) -> dict:
    a = pd.read_csv(REL / name, dtype=str, keep_default_na=False)
    b = pd.read_csv(REP / name, dtype=str, keep_default_na=False)
    res = {
        "artifact": name,
        "rel_shape": list(a.shape),
        "rep_shape": list(b.shape),
        "cols_only_in_release": [c for c in a.columns if c not in b.columns],
        "cols_only_in_repro": [c for c in b.columns if c not in a.columns],
        "col_order_same": list(a.columns) == list(b.columns),
    }
    common_cols = [c for c in a.columns if c in b.columns]
    if a.shape[0] != b.shape[0]:
        res["row_count_differs"] = True
        res["differing_cells_raw"] = None
        res["differing_cells_normalised"] = None
        return res
    res["row_count_differs"] = False
    raw = 0
    nrm = 0
    per_col = {}
    for c in common_cols:
        ra, rb = a[c], b[c]
        d_raw = (ra != rb).sum()
        d_nrm = (norm_series(ra) != norm_series(rb)).sum()
        raw += int(d_raw)
        nrm += int(d_nrm)
        if d_nrm:
            per_col[c] = int(d_nrm)
    res["differing_cells_raw"] = raw
    res["differing_cells_normalised"] = nrm
    res["differing_cols_normalised"] = per_col
    res["total_cells_compared"] = int(a.shape[0] * len(common_cols))
    return res


def text_diff(name: str) -> dict:
    ta = (REL / name).read_text(encoding="utf-8-sig", errors="replace")
    tb = (REP / name).read_text(encoding="utf-8-sig", errors="replace")
    na = ta
    nb = tb
    for pref in (REL_PREFIX, REP_PREFIX, str(REL).replace("/", "\\"), str(REP).replace("/", "\\")):
        na = na.replace(pref, "<WS>")
        nb = nb.replace(pref, "<WS>")
    import difflib
    da = list(difflib.unified_diff(na.splitlines(), nb.splitlines(), lineterm="", n=0))
    return {
        "artifact": name,
        "rel_len": len(ta),
        "rep_len": len(tb),
        "identical_after_path_normalisation": na == nb,
        "diff_lines_after_normalisation": len([l for l in da if l.startswith(("+", "-")) and not l.startswith(("+++", "---"))]),
        "diff_sample": [l for l in da if l.startswith(("+", "-")) and not l.startswith(("+++", "---"))][:25],
    }


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    results = []
    for t in TARGETS:
        if t.endswith(".csv"):
            try:
                results.append({"kind": "csv", **csv_diff(t)})
            except Exception as e:  # noqa: BLE001
                results.append({"kind": "csv", "artifact": t, "error": repr(e)})
        else:
            try:
                results.append({"kind": "text", **text_diff(t)})
            except Exception as e:  # noqa: BLE001
                results.append({"kind": "text", "artifact": t, "error": repr(e)})

    (OUT / "item1_cell_diff.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    for r in results:
        if r.get("kind") == "csv":
            print(f"{r['artifact']}: rel{r['rel_shape']} rep{r['rep_shape']} "
                  f"raw={r.get('differing_cells_raw')} norm={r.get('differing_cells_normalised')} "
                  f"only_rel={r['cols_only_in_release']} only_rep={r['cols_only_in_repro']} "
                  f"order_same={r['col_order_same']} normcols={r.get('differing_cols_normalised')}")
        else:
            print(f"{r['artifact']}: identical_after_norm={r.get('identical_after_path_normalisation')} "
                  f"difflines={r.get('diff_lines_after_normalisation')} {r.get('diff_sample', [])[:4]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
