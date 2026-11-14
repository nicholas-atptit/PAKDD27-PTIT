"""Interpretation diagnostics that the R2/R3 headline numbers depend on.

(1) Is the reported 'recovery' a recovery from the event loss, or only the absence of an
    immediate drop? Compare the recovery index with the trough index (t_bottom) and with
    the final close of the same path.
(2) Is the median-MRL movement across R3 scenarios a property of the evidence standard, or
    selection on the outcome? Compare the MRL distribution of the included and excluded
    events for every scenario.
(3) Confirm the exact order statistics behind the R2/R3 medians (rank 17/18 of the 34).
"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
from lib_estimators import observed_path, path_stats

F = "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/"
R3 = "K:/PAKDD27_FINAL_EXPERIMENTS_20261114/R3/"
OUT = "K:/PAKDD27_FINAL_EXPERIMENTS_20261114/VALIDATION/v1/"

p = pd.read_parquet(F + "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet")
c = pd.read_parquet(F + "FINAL_ANALYTICAL_COHORT.parquet")
s = c[c["condition"] == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"]
E = s[s["active"] & s["outcome_eligible"]].reset_index(drop=True)
pb = {k: g.sort_values("date") for k, g in p.groupby("security_id")}

rows = []
for _, r in E.iterrows():
    path = observed_path(pb, r["security_id"], r["effective_session"], r["boundary"])
    st = path_stats(path, r["reference_price"])
    rel = st["rel"]
    rows.append(dict(
        event_id=r["event_id"], ticker=r["ticker"], security_id=r["security_id"],
        episode=r["analysis_episode_id"], path_n=st["path_n"], mrl=st["mrl"],
        rec_obs=st["rec_obs"], duration=st["duration"], recovered=st["recovered"],
        t_bottom=(int(np.argmin(rel)) + 1) if st["path_n"] else np.nan,
        rel_first=float(rel[0]) if st["path_n"] else np.nan,
        rel_last=float(rel[-1]) if st["path_n"] else np.nan,
        realization_status=r["realization_status"],
        evidence_tier=r["evidence_tier"],
    ))
b = pd.DataFrame(rows)
b["rec_before_trough"] = b["rec_obs"] < b["t_bottom"]
b["rec_at_or_before_trough"] = b["rec_obs"] <= b["t_bottom"]
b["ends_below_reference"] = b["rel_last"] < 0
b["first_close_above_ref"] = b["rel_first"] >= 0

print("=== (1) what does 'recovery' measure? n =", len(b), "===")
print("recovered at all                    :", int(b["recovered"].sum()))
print("recovery index 1 (no initial drop)  :", int((b["rec_obs"] == 1).sum()))
print("recovery strictly before the trough :", int(b["rec_before_trough"].sum()))
print("recovery at or before the trough    :", int(b["rec_at_or_before_trough"].sum()))
print("recovery early (<=5) but trough after:", int(((b["rec_obs"] <= 5) &
                                                  (b["t_bottom"] > b["rec_obs"])).sum()))
print("ends below the reference at last obs:", int(b["ends_below_reference"].sum()),
      "of", int(b["path_n"].gt(0).sum()))
print("first close already >= reference    :", int(b["first_close_above_ref"].sum()))
print("\nthe ten worst MRL events and their 'recovery' status:")
print(b.nsmallest(10, "mrl")[["ticker", "mrl", "rec_obs", "t_bottom", "duration",
                              "rel_last", "path_n"]].to_string(index=False))
print("\nrecovery/duration by whether the path ever ends below reference:")
print(pd.crosstab(b["ends_below_reference"], b["rec_obs"].notna()).to_string())
b.to_csv(OUT + "diag_recovery_validity.csv", index=False)

# ---------------------------------------------------------------- (2) selection on outcome
mem = pd.read_csv(R3 + "evidence_quality_membership.csv")
new_class = (mem[mem["scenario"] == "N_E0_FULL_34"]
             .set_index("event_id")["new_class"])
b["new_class"] = b["event_id"].map(new_class)
print("\n=== (2) is the median shift driven by which events the standard removes? ===")
out = []
for sc, g in mem.groupby("scenario"):
    inc = b[b["event_id"].isin(g.loc[g["included"], "event_id"])]
    exc = b[~b["event_id"].isin(inc["event_id"])]
    out.append(dict(scenario=sc, n_in=len(inc), med_in=float(np.median(inc["mrl"])) if len(inc) else np.nan,
                    mean_in=float(inc["mrl"].mean()) if len(inc) else np.nan,
                    n_out=len(exc), med_out=float(np.median(exc["mrl"])) if len(exc) else np.nan,
                    mean_out=float(exc["mrl"].mean()) if len(exc) else np.nan,
                    excluded_events=";".join(f"{r.ticker}:{r.mrl:.4f}"
                                             for r in exc.itertuples())))
sel = pd.DataFrame(out)
print(sel.to_string(index=False))
sel.to_csv(OUT + "diag_scenario_selection.csv", index=False)

# MRL of the censored event and of the events excluded by each N_ scenario
print("\nMRL by FULL_RE_READ class:")
print(b.groupby("new_class")["mrl"].agg(["count", "median", "mean"]).to_string())

# ---------------------------------------------------------------- (3) order statistics
mrl_sorted = np.sort(b["mrl"].to_numpy(float))
print("\n=== (3) order statistics of the 34-event MRL vector ===")
print("n =", len(mrl_sorted), " -> median averages ranks 17 and 18")
print("rank 17 :", mrl_sorted[16], " rank 18 :", mrl_sorted[17],
      " mean:", (mrl_sorted[16] + mrl_sorted[17]) / 2)
idx = np.argsort(b["mrl"].to_numpy(float), kind="mergesort")
print(b.iloc[idx[15:19]][["ticker", "event_id", "mrl", "episode", "path_n"]].to_string(index=False))
print("\nduplicated MRL values (episode duplicates):")
dup = b[b.duplicated("mrl", keep=False)].sort_values("mrl")
print(dup[["ticker", "event_id", "mrl", "episode", "path_n", "rec_obs", "duration"]]
      .to_string(index=False))
print("\nafter collapsing one duplicate (n=33) the middle element is rank 17 of 33 =",
      np.median(b.drop_duplicates("episode")["mrl"]))
