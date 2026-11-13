"""Dissect the single differing artifact: RECOVERED_DOCUMENT_REVIEW.csv.

Handles the column-count difference (orig 40 vs repro 43) explicitly.
"""
import os

import numpy as np
import pandas as pd

REL = r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
REP = r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112\reproduced_outputs\run1_workspace"
A = "RECOVERED_DOCUMENT_REVIEW.csv"

o = pd.read_csv(os.path.join(REL, A), dtype=str, keep_default_na=False)
r = pd.read_csv(os.path.join(REP, A), dtype=str, keep_default_na=False)

print("shape orig:", o.shape, " repro:", r.shape)
oc, rc = list(o.columns), list(r.columns)
print("\ncolumns ONLY in original:", [c for c in oc if c not in rc])
print("columns ONLY in reproduced:", [c for c in rc if c not in oc])

common = [c for c in oc if c in rc]
print(f"\ncommon columns: {len(common)}")

oe = o[common].to_numpy(dtype=object)
rev = r[common].to_numpy(dtype=object)
diff = oe != rev
print("differing cells among common columns:", int(diff.sum()))

per_col = pd.Series(diff.sum(axis=0), index=common)
nz = per_col[per_col > 0]
if len(nz):
    print("\ncommon columns that differ:")
    print(nz.to_string())

    for col in nz.index:
        rows = np.flatnonzero(diff[:, common.index(col)])
        print(f"\n{'=' * 70}\n{col}: {len(rows)} of {len(o)} rows differ")
        print("  ORIG unique:", o[col].nunique(), "| REP unique:", r[col].nunique())
        i = int(rows[0])
        print(f"  row {i}:")
        print("    ORIG:", repr(o.loc[i, col])[:400])
        print("    REP :", repr(r.loc[i, col])[:400])

    col0 = nz.index[0]
    m = diff[:, common.index(col0)]
    sub = o.loc[m]
    for key in ("origin", "packet_ids", "format"):
        if key in sub.columns:
            print(f"\naffected rows by {key}:")
            print(sub[key].value_counts().head(8).to_string())
else:
    print("\nNo common-column differences: the artifact differs ONLY by added columns.")
    print("\nSample of the added columns:")
    for c in [x for x in rc if x not in oc]:
        print(f"  {c}: {r[c].head(3).tolist()}")
