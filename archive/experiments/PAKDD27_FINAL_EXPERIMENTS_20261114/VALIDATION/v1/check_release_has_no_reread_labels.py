"""Check whether the FULL_RE_READ evidence classes used by R3's N_E* scenarios exist anywhere
in the sealed release, either as a column value in the text tables or inside the parquet files.

If they do not, the N_E* memberships cannot be reconstructed from the release and those
scenarios are only testable for internal arithmetic.
"""
import os

import pandas as pd

F = "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/"
TARGETS = {"PARTIALLY_VERIFIED", "CONTRADICTED", "FULL_RE_READ"}

hits = []
scanned = 0
for f in sorted(os.listdir(F)):
    p = os.path.join(F, f)
    if not os.path.isfile(p):
        continue
    try:
        if f.endswith(".parquet"):
            df = pd.read_parquet(p)
        elif f.endswith(".csv"):
            df = pd.read_csv(p, low_memory=False)
        else:
            continue
    except Exception as e:  # unreadable table: record, do not guess
        hits.append((f, "READ_ERROR", str(e)[:100]))
        continue
    scanned += 1
    for col in df.columns:
        s = df[col]
        if s.dtype != object and str(s.dtype) != "str":
            continue
        vals = set(s.dropna().astype(str).unique())
        found = TARGETS.intersection(vals)
        if found:
            hits.append((f, col, sorted(found)))

print("tables scanned:", scanned)
for h in hits:
    print("  HIT:", h)
print("tables containing any of", sorted(TARGETS), ":", len(hits))
