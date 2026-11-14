"""Dissect the single differing artifact: RECOVERED_DOCUMENT_REVIEW.csv."""
import os

import numpy as np
import pandas as pd

REL = r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
REP = r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112\reproduced_outputs\run1_workspace"
A = "RECOVERED_DOCUMENT_REVIEW.csv"

o = pd.read_csv(os.path.join(REL, A), dtype=str, keep_default_na=False)
r = pd.read_csv(os.path.join(REP, A), dtype=str, keep_default_na=False)

print("shape:", o.shape, r.shape)
print("columns equal:", list(o.columns) == list(r.columns))

# compare with numpy to avoid pandas label alignment complaints
oe = o[list(o.columns)].to_numpy(dtype=object)
re_ = r[list(r.columns)].to_numpy(dtype=object)
diff = (oe != re_)
print("\ntotal differing cells:", int(diff.sum()))

per_col = pd.Series(diff.sum(axis=0), index=list(o.columns))
print("\ncolumns with differences:")
print(per_col[per_col > 0].to_string())

for col in per_col[per_col > 0].index:
    rows = np.flatnonzero(diff[:, list(o.columns).index(col)])
    print(f"\n{'='*70}\n{col}: {len(rows)} rows differ")
    print("  ORIG unique values:", o[col].nunique(), "| REP unique:", r[col].nunique())
    print("  ORIG value counts (top3):")
    print(o[col].value_counts().head(3).to_string())
    print("  REP value counts (top3):")
    print(r[col].value_counts().head(3).to_string())
    if len(rows):
        i = int(rows[0])
        print(f"\n  first differing row {i}:")
        for c in ("document_id", "format", "origin"):
            if c in o.columns:
                print(f"    {c}: {o.loc[i, c]!r}")
        print("    ORIG:", repr(o.loc[i, col])[:300])
        print("    REP :", repr(r.loc[i, col])[:300])

# Are the differing rows identifiable?
col = "classification_change_assessment"
if col in o.columns:
    m = o[col].to_numpy(dtype=object) != r[col].to_numpy(dtype=object)
    print(f"\n{'='*70}\nrows differing on {col}: {int(m.sum())} / {len(o)}")
    sub = o[m]
    print("\nthose rows by origin:")
    print(sub["origin"].value_counts().to_string() if "origin" in sub else "n/a")
    print("\nthose rows by packet_ids:")
    print(sub["packet_ids"].value_counts().to_string() if "packet_ids" in sub else "n/a")
