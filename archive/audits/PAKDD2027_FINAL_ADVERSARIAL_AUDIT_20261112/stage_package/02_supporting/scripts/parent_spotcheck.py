"""Parent-side spot-check of the five most consequential adversarial claims.

Each was raised by a subagent; none is accepted until independently reproduced here.
Read-only against the sealed release.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

REL = Path(r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
OUT = Path(r"K:\VSEF NEW PAPER\PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112\outputs\parent_spotcheck.json")

res = {}

# ---------- C1: BTS truncating event still VALID in the final registry ----------
reg = pd.read_csv(REL / "FINAL_EVENT_REGISTRY.csv", low_memory=False)
tgt = "V9EVT-f3b6a0c089b315460bfdbeb4"
r = reg[reg["event_id"] == tgt]
if len(r):
    row = r.iloc[0]
    res["C1_bts_truncating_event"] = {
        "found": True,
        "underlying_event_validity": str(row.get("underlying_event_validity")),
        "realization_status": str(row.get("realization_status")),
        "materiality_status": str(row.get("materiality_status")),
        "outcome_eligible": bool(row.get("outcome_eligible")),
    }
else:
    res["C1_bts_truncating_event"] = {"found": False}

# ---------- C2: reference_price == close of last session before effective session ----------
paths = pd.read_parquet(REL / "outputs" / "E4_PRICE_PATH_OBSERVATIONS.parquet")
outc = pd.read_csv(REL / "FINAL_EVENT_LEVEL_OUTCOMES.csv", low_memory=False)
cols = {c.lower(): c for c in paths.columns}
dcol = cols.get("date") or cols.get("session_date")
ccol = cols.get("analysis_close") or cols.get("close")
ecol = cols.get("event_id")

mism, checked = [], 0
for _, ev in outc.iterrows():
    eid = ev["event_id"]
    ref = float(ev["reference_price"])
    p = paths[paths[ecol] == eid].sort_values(dcol)
    pre = p[p[dcol] < pd.Timestamp(ev["effective_session"])]
    if p.empty or pre.empty:
        continue
    checked += 1
    last = float(pre.iloc[-1][ccol])
    if abs(last - ref) > 1e-9:
        mism.append({"event_id": eid, "ref": ref, "prior_close": last, "diff": last - ref})
res["C2_reference_is_prior_close"] = {
    "events_checked": checked,
    "mismatches": len(mism),
    "max_abs_diff": max((abs(m["diff"]) for m in mism), default=0.0),
    "examples": mism[:5],
}

# ---------- C3: BTS delta by horizon (is 77.9% past obs 200?) ----------
bts = outc[outc["event_id"] == "V9EVT-c2aab3049732943a8cb84951"].iloc[0]
bts_path = paths[paths[ecol] == bts["event_id"]].sort_values(dcol)
b0 = pd.read_parquet(REL / "outputs" / "B0_RECONSTRUCTED_PATHS.parquet")
bcols = {c.lower(): c for c in b0.columns}
b0_path = b0[b0[bcols.get("event_id")] == bts["event_id"]].sort_values(bcols.get("date"))

def mrl_at(df, dcol_, ccol_, ref, h):
    s = df.head(h)
    return float((s[ccol_] / ref - 1).min()) * 100 if len(s) else np.nan

ref_bts = float(bts["reference_price"])
b0m = mrl_at(b0_path, bcols.get("date"), bcols.get("analysis_close"), ref_bts, 10_000)
curve = {}
for h in (2, 20, 100, 200, 381):
    fm = mrl_at(bts_path, dcol, ccol, ref_bts, h)
    curve[h] = round(fm - b0m, 6)
res["C3_bts_horizon_curve"] = {
    "b0_mrl_pct": round(b0m, 6),
    "b0_n": int(len(b0_path)),
    "final_n": int(len(bts_path)),
    "delta_pp_by_horizon": curve,
    "share_of_full_delta_past_obs200": round(
        (curve[381] - curve[200]) / curve[381] * 100, 2) if curve[381] else None,
}

# ---------- C4: RMST - step integral vs trapezoid ----------
surv = pd.read_csv(REL / "SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv") if (REL / "SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv").exists() else None
km_files = list(REL.glob("SURVIVAL*.csv")) + list(REL.glob("outputs/SURVIVAL*.csv"))
res["C4_rmst_files_found"] = [p.name for p in km_files]
if surv is not None:
    res["C4_rmst_release_rows"] = surv.to_dict("records")[:8]

# ---------- C5: INTP calendar contrast deletes the B0 argmin ----------
intp = outc[outc["event_id"] == "E4PUB-d2a30a19c17dfd9345b9"]
if len(intp):
    intp = intp.iloc[0]
    fin = paths[paths[ecol] == intp["event_id"]].sort_values(dcol)
    b0i = b0[b0[bcols.get("event_id")] == "V9EVT-8de720d108a3cd80045ec4e0"].sort_values(bcols.get("date"))
    if len(b0i):
        shared = set(fin[dcol]) & set(b0i[bcols.get("date")])
        ref_i = float(intp["reference_price"])
        b0i_c = b0i.copy()
        b0i_c["rel"] = b0i_c[bcols.get("analysis_close")] / ref_i - 1
        argmin_date = b0i_c.loc[b0i_c["rel"].idxmin(), bcols.get("date")]
        res["C5_intp_calendar"] = {
            "b0_n": int(len(b0i)), "final_n": int(len(fin)),
            "shared_dates": len(shared),
            "b0_argmin_date": str(argmin_date)[:10],
            "b0_argmin_in_shared": bool(argmin_date in shared),
            "b0_mrl_full_pct": round(float(b0i_c["rel"].min()) * 100, 6),
            "b0_mrl_on_shared_pct": round(
                float(b0i_c[b0i_c[bcols.get("date")].isin(shared)]["rel"].min()) * 100, 6),
        }

OUT.write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
for k, v in res.items():
    print(f"\n=== {k}")
    print(json.dumps(v, indent=2, default=str)[:1200])
print("\nwrote", OUT)
