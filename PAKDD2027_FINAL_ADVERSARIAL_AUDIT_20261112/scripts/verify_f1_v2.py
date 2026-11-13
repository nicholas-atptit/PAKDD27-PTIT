"""F1: is reference_price a deterministic function of the prior session's analysis_close?

Uses the release's own declared price panel (hash verified against
evidence/ANALYSIS_INPUT_CHECKSUMS.csv). Tests both the final cohort and B0 so the
claim 'reference has no independent variation' is tested on 34 + 57 events.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(r"K:\VSEF NEW PAPER")
REL = ROOT / "paper_outputs" / "PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
PANEL = ROOT / "paper_outputs" / "asean_event_recovery_v6_full_coverage" / \
        "FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet"
EXPECT = "f357219c8483e2564f52c75c70d2dd6333b0a8550d217857e420227293c93848"
OUT = ROOT / "PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112" / "outputs" / "f1_reference_check.json"

got = hashlib.sha256(PANEL.read_bytes()).hexdigest()
assert got == EXPECT, f"panel hash mismatch: {got}"

panel = pd.read_parquet(PANEL)
panel["date"] = pd.to_datetime(panel["date"])
by_sec = {sid: g.sort_values("date") for sid, g in panel.groupby("security_id")}

res = {"panel_sha256_verified": True, "panel_rows": len(panel)}


def check(df, label):
    checked = matched = 0
    diffs = []
    no_prior = []
    for _, ev in df.iterrows():
        sid = ev.get("security_id")
        g = by_sec.get(sid)
        if g is None:
            continue
        eff = pd.Timestamp(ev["effective_session"])
        ref = float(ev["reference_price"])
        prior = g[g["date"] < eff]
        if prior.empty:
            no_prior.append(str(ev.get("event_id")))
            continue
        checked += 1
        d = float(prior.iloc[-1]["analysis_close"]) - ref
        diffs.append(d)
        if abs(d) <= 1e-6 * max(1.0, abs(ref)):
            matched += 1
    return {
        "cohort": label,
        "events_checked": checked,
        "reference_equals_prior_analysis_close": matched,
        "mismatches": checked - matched,
        "pct_match": round(matched / checked * 100, 3) if checked else None,
        "max_abs_diff": float(np.max(np.abs(diffs))) if diffs else None,
        "median_abs_diff": float(np.median(np.abs(diffs))) if diffs else None,
        "no_prior_session": no_prior[:5],
    }


fin = pd.read_csv(REL / "FINAL_EVENT_LEVEL_OUTCOMES.csv", low_memory=False)
res["final"] = check(fin, "FINAL_34")
b0 = pd.read_csv(REL / "inputs" / "HUMAN_INFORMED_EVENT_LEVEL_OUTCOMES.csv", low_memory=False)
if "reference_price" in b0.columns and "effective_session" in b0.columns:
    res["b0"] = check(b0, "B0_57")

OUT.write_text(json.dumps(res, indent=2), encoding="utf-8")
for k in ("final", "b0"):
    if k in res:
        print(json.dumps(res[k], indent=2))
print("\nwrote", OUT)
