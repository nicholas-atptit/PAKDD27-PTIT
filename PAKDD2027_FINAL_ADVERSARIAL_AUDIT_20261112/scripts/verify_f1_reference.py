"""Verify F1: is reference_price a deterministic function of the prior session's close?

This is the claim that underpins the finding that 're-anchoring' is not an independent
mechanism. Verified against the release's own price panel, not against path artifacts.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

REL = Path(r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
OUT = Path(r"K:\VSEF NEW PAPER\PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112\outputs\f1_reference_check.json")

outc = pd.read_csv(REL / "FINAL_EVENT_LEVEL_OUTCOMES.csv", low_memory=False)
cands = list(REL.glob("inputs/*PRICE*")) + list(REL.glob("inputs/*price*")) + \
        list(REL.glob("inputs/*.parquet")) + list(REL.glob("inputs/*.csv"))
print("candidate input files:")
for c in cands:
    print("  ", c.name, c.stat().st_size // 1024, "KB")

panel = None
for c in cands:
    try:
        if c.suffix == ".parquet":
            df = pd.read_parquet(c)
        elif c.suffix == ".csv":
            df = pd.read_csv(c, nrows=5, low_memory=False)
        else:
            continue
    except Exception:
        continue
    cols = {x.lower() for x in df.columns}
    if {"date", "close"} <= cols or {"date", "analysis_close"} <= cols:
        print(f"  -> looks like a panel: {c.name} cols={list(df.columns)[:10]}")
        panel = c
        break

res = {"panel_file": str(panel) if panel else None}

if panel:
    df = pd.read_parquet(panel) if panel.suffix == ".parquet" else pd.read_csv(panel, low_memory=False)
    lc = {x.lower(): x for x in df.columns}
    dcol = lc.get("date")
    ccol = lc.get("close") or lc.get("analysis_close")
    scol = lc.get("security_id") or lc.get("ticker") or lc.get("symbol")
    print(f"\npanel: {len(df)} rows, cols={list(df.columns)[:12]}")

    checked, matched, diffs, no_prior = 0, 0, [], []
    for _, ev in outc.iterrows():
        sid = ev.get("security_id")
        eff = pd.Timestamp(ev["effective_session"])
        ref = float(ev["reference_price"])
        if scol and sid in set(df[scol]):
            sub = df[df[scol] == sid]
        else:
            continue
        sub = sub.copy()
        sub[dcol] = pd.to_datetime(sub[dcol])
        prior = sub[sub[dcol] < eff].sort_values(dcol)
        if prior.empty:
            no_prior.append(ev["event_id"])
            continue
        checked += 1
        pc = float(prior.iloc[-1][ccol])
        d = pc - ref
        diffs.append(d)
        if abs(d) <= 1e-6 * max(1.0, abs(ref)):
            matched += 1

    res.update({
        "events_checked": checked,
        "reference_equals_prior_close": matched,
        "mismatches": checked - matched,
        "max_abs_diff": float(np.max(np.abs(diffs))) if diffs else None,
        "median_abs_diff": float(np.median(np.abs(diffs))) if diffs else None,
        "no_prior_session": no_prior[:5],
    })
    print(f"\nevents checked          : {checked}")
    print(f"reference == prior close: {matched}/{checked}")
    print(f"max |diff|              : {res['max_abs_diff']}")

OUT.write_text(json.dumps(res, indent=2), encoding="utf-8")
print("\nwrote", OUT)
