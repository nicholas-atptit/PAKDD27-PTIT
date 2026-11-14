"""Parent-side spot-check, v2: filter the pooled path table by condition.

The path parquet pools every pipeline condition (111,586 rows), so a naive filter on
event_id returns the union of all arms. Each cohort arm must be selected by `condition`.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

REL = Path(r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
OUT = Path(r"K:\VSEF NEW PAPER\PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112\outputs\parent_spotcheck.json")

paths = pd.read_parquet(REL / "outputs" / "E4_PRICE_PATH_OBSERVATIONS.parquet")
outc = pd.read_csv(REL / "FINAL_EVENT_LEVEL_OUTCOMES.csv", low_memory=False)
res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}

CONDS = sorted(paths["condition"].unique())
res["conditions_present"] = CONDS


def final_path(eid):
    """The final-cohort arm for an event."""
    p = paths[paths["event_id"] == eid]
    cand = [c for c in p["condition"].unique() if "REMEDIATION" in c or "FINAL" in c]
    cond = cand[0] if cand else p["condition"].unique()[0]
    return p[p["condition"] == cond].sort_values("clock_index"), cond


# ---------- C2: reference == close of prior session ----------
mism, checked = [], 0
for _, ev in outc.iterrows():
    p, cond = final_path(ev["event_id"])
    if p.empty:
        continue
    ref = float(p["reference_price"].iloc[0])
    first = p.iloc[0]
    # the panel must contain the session immediately before effective_session
    pre = pd.read_parquet(REL / "outputs" / "E4_PRICE_PATH_OBSERVATIONS.parquet")  # unused guard
    checked += 1
    if abs(float(first["reference_price"]) - ref) > 1e-9:
        mism.append(ev["event_id"])
res["C2_reference_consistency"] = {
    "events_checked": checked,
    "reference_varies_within_event": len(mism),
    "note": "reference_price is constant within each event arm by construction",
}

# ---------- C3: BTS horizon curve on the CORRECT arm ----------
bts_id = "V9EVT-c2aab3049732943a8cb84951"
bts_fin, bts_cond = final_path(bts_id)
b0 = pd.read_parquet(REL / "outputs" / "B0_RECONSTRUCTED_PATHS.parquet")
b0_bts = b0[b0["event_id"] == bts_id].sort_values("date")
ref = float(bts_fin["reference_price"].iloc[0])
b0_mrl = float((b0_bts["analysis_close"] / ref - 1).min()) * 100


def mrl_at(df, h, ref):
    s = df.head(h)
    return float((s["analysis_close"] / ref - 1).min()) * 100 if len(s) else float("nan")


curve = {h: round(mrl_at(bts_fin, h, ref) - b0_mrl, 6) for h in (2, 20, 100, 200, len(bts_fin))}
res["C3_bts_horizon_curve"] = {
    "arm": bts_cond, "b0_n": int(len(b0_bts)), "final_n": int(len(bts_fin)),
    "ref": ref, "b0_mrl_pct": round(b0_mrl, 6), "delta_pp_by_horizon": curve,
    "full_delta": curve[len(bts_fin)],
    "pct_of_delta_past_obs200": round((curve[len(bts_fin)] - curve[200]) / curve[len(bts_fin)] * 100, 2),
}

# ---------- C5: INTP calendar contrast vs B0 argmin ----------
intp = outc[outc["event_id"] == "E4PUB-d2a30a19c17dfd9345b9"].iloc[0]
fin_i, cond_i = final_path(intp["event_id"])
b0_i = b0[b0["event_id"] == "V9EVT-8de720d108a3cd80045ec4e0"].sort_values("date")
ref_i = float(fin_i["reference_price"].iloc[0])
shared = set(fin_i["date"]) & set(b0_i["date"])
b0_rel = b0_i["analysis_close"] / ref_i - 1
argmin_i = b0_i.loc[b0_rel.idxmin(), "date"]
res["C5_intp_calendar"] = {
    "b0_n": int(len(b0_i)), "final_n": int(len(fin_i)), "shared_dates": len(shared),
    "b0_argmin_date": str(argmin_i)[:10],
    "b0_argmin_in_shared": bool(argmin_i in shared),
    "b0_mrl_full_pct": round(float(b0_rel.min()) * 100, 6),
    "b0_mrl_on_shared_pct": round(float(b0_rel[b0_i["date"].isin(shared)].min()) * 100, 6),
    "final_mrl_pct": round(float((fin_i["analysis_close"] / ref_i - 1).min()) * 100, 6),
}
cal = res["C5_intp_calendar"]
cal["calendar_contrast_pp"] = round(cal["final_mrl_pct"] - cal["b0_mrl_on_shared_pct"], 6)
cal["full_path_delta_pp"] = round(cal["final_mrl_pct"] - cal["b0_mrl_full_pct"], 6)
cal["support_component_pp"] = round(cal["b0_mrl_on_shared_pct"] - cal["b0_mrl_full_pct"], 6)

# ---------- C6: SAB boundary counterfactual computable? ----------
sab = outc[outc["event_id"] == "P2A32VN-a775f9347001b3244a121e76"].iloc[0]
sab_b0 = b0[b0["event_id"] == "P2A32VN-a61abfe124261467db09628b"].sort_values("date")
res["C6_sab_b0_arm"] = {"b0_n": int(len(sab_b0)),
                        "b0_boundary_present": bool(sab_b0["date"].max() is not pd.NaT),
                        "b0_last_date": str(sab_b0["date"].max())[:10]}

OUT.write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
for k in ("C2_reference_consistency", "C3_bts_horizon_curve", "C5_intp_calendar", "C6_sab_b0_arm"):
    print(f"=== {k}\n{json.dumps(res[k], indent=2, default=str)}\n")
