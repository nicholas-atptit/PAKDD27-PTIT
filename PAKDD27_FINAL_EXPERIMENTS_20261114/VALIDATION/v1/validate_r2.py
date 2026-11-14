"""R2 audit - boundary policy A (next active candidate, strictly later session) vs
policy B (next active candidate that is itself outcome_eligible), and the cohort survival
metrics that R2 reports in boundary_policy_summary.csv.

Everything is rebuilt from the frozen release:
  * candidate set for the boundary rule = the 359-row FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS
    condition block, restricted to active == True (Policy A) or active & outcome_eligible
    (Policy B), grouped by security_id and ordered by (effective_session, event_id);
  * the 34 analysed events = active & outcome_eligible in the same block;
  * paths, MRL, recovery, product-limit and RMST from lib_estimators.py.

Outputs (written next to this script):
  r2_event_level_recomputed.csv   one row per event, all three boundary variants
  r2_checks.json                  machine-readable comparison against R2's files
"""
import json
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
from lib_estimators import (boundaries, cohort_estimates, km_curve, observed_path,
                            path_stats)

F = "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/"
R2 = "K:/PAKDD27_FINAL_EXPERIMENTS_20261114/R2/"
OUT = "K:/PAKDD27_FINAL_EXPERIMENTS_20261114/VALIDATION/v1/"
TOL = 1e-12

p = pd.read_parquet(F + "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet")
c = pd.read_parquet(F + "FINAL_ANALYTICAL_COHORT.parquet")
s = c[c["condition"] == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"].copy()
E = s[s["active"] & s["outcome_eligible"]].reset_index(drop=True)
pb = {k: g.sort_values("date") for k, g in p.groupby("security_id")}

# ---------------------------------------------------------------- boundary policies
act = s[s["active"]][["event_id", "security_id", "effective_session", "outcome_eligible"]]
bA = boundaries(act, restrict=None)                       # any later active candidate
bB = boundaries(act, restrict=act["outcome_eligible"].to_numpy())  # later eligible only
print("active candidates:", len(act), " eligible:", int(act["outcome_eligible"].sum()))

rows = []
for _, r in E.iterrows():
    rec = dict(event_id=r["event_id"], ticker=r["ticker"], security_id=r["security_id"],
               effective_session=r["effective_session"],
               reference_price=r["reference_price"],
               frozen_boundary=r["boundary"],
               frozen_boundary_event=r["boundary_event_id"],
               analysis_episode_id=r["analysis_episode_id"])
    for tag, B in (("A", bA), ("B", bB)):
        bdate, beid = B.get(r["event_id"], (pd.NaT, None))
        path = observed_path(pb, r["security_id"], r["effective_session"], bdate)
        st = path_stats(path, r["reference_price"])
        rec[f"boundary_{tag}"] = bdate
        rec[f"boundary_{tag}_event"] = beid
        rec[f"path_n_{tag}"] = st["path_n"]
        rec[f"mrl_{tag}"] = st["mrl"]
        rec[f"rec_obs_{tag}"] = st["rec_obs"]
        rec[f"duration_{tag}"] = st["duration"]
        rec[f"recovered_{tag}"] = st["recovered"]
        rec[f"first_{tag}"] = st["first"]
        rec[f"last_{tag}"] = st["last"]
    # censoring class, R2's rule: NEXT_PRIMARY_SHOCK when a boundary exists and is on or
    # before the last post-event observation; PRICE_DISCONTINUITY when a corporate-action cut
    # applied; ADMINISTRATIVE_END otherwise.
    for tag in ("A", "B"):
        bdate = rec[f"boundary_{tag}"]
        full = pb[r["security_id"]]
        after = full[full["date"] > r["effective_session"]]["date"]
        last_obs = after.max() if len(after) else pd.NaT
        cut = bool((rec[f"path_n_{tag}"] > 0) and
                   (observed_path(pb, r["security_id"], r["effective_session"],
                                  None)["validity_class"].eq("CORPORATE_ACTION_UNRESOLVED")
                    .any()))
        if (not pd.isna(bdate)) and (not pd.isna(last_obs)) and bdate <= last_obs:
            klass = "NEXT_PRIMARY_SHOCK"
        elif cut:
            klass = "PRICE_DISCONTINUITY"
        else:
            klass = "ADMINISTRATIVE_END"
        rec[f"censor_{tag}"] = klass
    rows.append(rec)

ev = pd.DataFrame(rows)

# ------------------------------------------------------- claim 1: A == B event by event
chg = dict(
    n_events=int(len(ev)),
    boundaries_changed=int((ev["boundary_A"].fillna(pd.Timestamp("1900-01-01"))
                            != ev["boundary_B"].fillna(pd.Timestamp("1900-01-01"))).sum()),
    boundary_events_changed=int((ev["boundary_A_event"].fillna("~")
                                != ev["boundary_B_event"].fillna("~")).sum()),
    paths_changed=int((ev["path_n_A"] != ev["path_n_B"]).sum()),
    mrl_changed=int((ev["mrl_A"].sub(ev["mrl_B"]).abs() > TOL).sum()),
    duration_changed=int((ev["duration_A"] != ev["duration_B"]).sum()),
    censor_changed=int((ev["censor_A"] != ev["censor_B"]).sum()),
    max_abs_mrl_diff=float(ev["mrl_A"].sub(ev["mrl_B"]).abs().max()),
    events_with_a_boundary=int(ev["boundary_A"].notna().sum()),
)
print("\n[A vs B]", json.dumps(chg, indent=2))

# frozen boundary column vs policy A
fz = ev["frozen_boundary"].fillna(pd.Timestamp("1900-01-01"))
pa = ev["boundary_A"].fillna(pd.Timestamp("1900-01-01"))
chg["frozen_vs_A_boundary_mismatch"] = int((fz != pa).sum())
chg["frozen_boundary_present"] = int(ev["frozen_boundary"].notna().sum())
chg["A_boundary_present"] = int(ev["boundary_A"].notna().sum())

# ------------------------------------------------------- claim 2: cohort metrics, policy A
def metrics(frame, tag):
    rows_ = [dict(duration=int(r[f"duration_{tag}"]), recovered=bool(r[f"recovered_{tag}"]),
                  mrl=float(r[f"mrl_{tag}"])) for _, r in frame.iterrows()]
    est, times, surv = cohort_estimates(rows_)
    mrl = frame[f"mrl_{tag}"].to_numpy(float)
    est.update(
        securities=int(frame["security_id"].nunique()),
        episodes=int(frame["analysis_episode_id"].nunique()),
        mrl_median=float(np.median(mrl)),
        mrl_mean=float(np.mean(mrl)),
        mrl_q25=float(np.percentile(mrl, 25)),
        mrl_q75=float(np.percentile(mrl, 75)),
        recoveries=int(frame[f"recovered_{tag}"].sum()),
        censored=int((~frame[f"recovered_{tag}"]).sum()),
        duration_median=float(np.median(frame[f"duration_{tag}"])),
        path_obs_total=int(frame[f"path_n_{tag}"].sum()),
    )
    for h in (20, 40, 60):
        est[f"rec_within_{h}"] = int((frame[f"recovered_{tag}"] &
                                      (frame[f"duration_{tag}"] <= h)).sum())
        # their bound_lo convention: point estimate when identified, else 1-S(t_max)
        est[f"rec_{h}_bound_lo_their"] = (est[f"rec_{h}"] if est[f"rec_{h}_identified"]
                                          else 1.0 - est["S_at_t_max"])
    est["rec_100_bound_lo_their"] = 1.0 - est["S_at_t_max"]
    return est, times, surv


mA, timesA, survA = metrics(ev, "A")
mB, _, _ = metrics(ev, "B")
print("\n[policy A metrics]")
for k in ("n", "securities", "episodes", "mrl_median", "mrl_mean", "mrl_q25", "mrl_q75",
          "recoveries", "censored", "duration_median", "path_obs_total", "t_max",
          "S_at_t_max", "rec_20", "rec_40", "rec_60", "rec_100", "rmst_20", "rmst_40",
          "rmst_60", "rmst_100"):
    print(f"  {k:18s} {mA[k]}")
print("  RMST100 suppression check: my rmst_100 =", mA["rmst_100"],
      "= rmst_60 + 40*S(60) =", mA["rmst_60"] + 40 * mA["S_at_t_max"])

# KM curve listing (for the findings report)
km_tbl = pd.DataFrame({"t": timesA[1:], "S_t": survA[1:],
                       "n_at_risk": [int(np.sum(ev[f"duration_A"].to_numpy() >= t))
                                     for t in timesA[1:]]})
km_tbl.to_csv(OUT + "r2_km_curve_policyA.csv", index=False)

ev.to_csv(OUT + "r2_event_level_recomputed.csv", index=False)

# ------------------------------------------------------- compare against R2's own files
their = pd.read_csv(R2 + "boundary_policy_event_level.csv")
summ = pd.read_csv(R2 + "boundary_policy_summary.csv")
print("\nR2 event-level rows:", len(their), " columns:", len(their.columns))

cmp = ev.merge(their, on="event_id", how="outer", suffixes=("_mine", "_r2"),
               indicator=True)
cmp_out = dict(
    matched=int((cmp["_merge"] == "both").sum()),
    only_mine=int((cmp["_merge"] == "left_only").sum()),
    only_r2=int((cmp["_merge"] == "right_only").sum()),
)
for a, b, name in (("path_n_A_mine", "path_n_A_r2", "path_n_A"),
                   ("mrl_A_mine", "mrl_A_r2", "mrl_A"),
                   ("path_n_B_mine", "path_n_B_r2", "path_n_B"),
                   ("mrl_B_mine", "mrl_B_r2", "mrl_B"),
                   ("duration_A_mine", "duration_A_r2", "duration_A"),
                   ("rec_obs_A_mine", "rec_obs_A_r2", "rec_obs_A")):
    if a in cmp and b in cmp:
        num = cmp[[a, b]].apply(pd.to_numeric, errors="coerce")
        cmp_out[f"max_abs_diff_{name}"] = float(num.iloc[:, 0].sub(num.iloc[:, 1]).abs().max())
        cmp_out[f"mismatch_{name}"] = int((num.iloc[:, 0].sub(num.iloc[:, 1]).abs() > TOL).sum())
# boundary dates
for tag in ("A", "B"):
    x = cmp[f"boundary_{tag}_mine"].fillna(pd.Timestamp("1900-01-01"))
    y = pd.to_datetime(cmp[f"boundary_{tag}_r2"], errors="coerce").fillna(
        pd.Timestamp("1900-01-01"))
    cmp_out[f"boundary_{tag}_mismatch"] = int((x != y).sum())
# censor class
for tag in ("A", "B"):
    x = cmp[f"censor_{tag}_mine"].fillna("NA")
    y = cmp[f"censor_{tag}_r2"].fillna("NA")
    cmp_out[f"censor_{tag}_mismatch"] = int((x != y).sum())
# censor-class semantics: R2's column is populated only for right-censored observations,
# so it is a censoring-reason label, not the per-event rule stated in their methods doc.
cmp_out["censor_A_mine_counts"] = ev["censor_A"].value_counts().to_dict()
cmp_out["censor_A_r2_counts"] = their["censor_A"].fillna("NaN").value_counts().to_dict()
print("\n[censor class] mine:", cmp_out["censor_A_mine_counts"],
      " R2:", cmp_out["censor_A_r2_counts"], "(R2 leaves it blank for every recovered event)")
print("\n[event-level vs R2 CSV]", json.dumps(cmp_out, indent=2))

cmp.to_csv(OUT + "r2_event_level_merged_with_R2.csv", index=False)

# summary-level: policy rows A_NEXT_EVENT / B_NEXT_OUTCOME_ELIGIBLE
sum_out = {}
for pol, key, mine in (("A_NEXT_EVENT", "A", mA), ("B_NEXT_OUTCOME_ELIGIBLE", "B", mB)):
    row = summ[summ["policy"] == pol]
    if not len(row):
        continue
    row = row.iloc[0]
    d = {}
    # R2 column names -> my keys.  NB their rec_days_h is the COUNT of events recovered
    # within h sessions (not a KM rate) and their km_rec_h is the KM rate.  Their
    # km_rec_h_bound_lo holds the point estimate when identified and 1-S(t_max) otherwise;
    # mine stores NaN when identified, so the "their convention" key is used for the compare.
    pairs = [("n", "n"), ("securities", "securities"), ("recoveries", "recoveries"),
             ("censored", "censored"), ("mrl_median", "mrl_median"),
             ("mrl_mean", "mrl_mean"), ("mrl_q25", "mrl_q25"), ("mrl_q75", "mrl_q75"),
             ("duration_median", "duration_median"), ("path_obs_total", "path_obs_total"),
             ("t_max", "t_max"), ("S_at_t_max", "S_at_t_max"),
             ("rec_days_20", "rec_within_20"), ("rec_days_40", "rec_within_40"),
             ("rec_days_60", "rec_within_60"),
             ("km_rec_20", "rec_20"), ("km_rec_40", "rec_40"), ("km_rec_60", "rec_60"),
             ("km_rec_100", "rec_100"),
             ("km_rec_20_bound_lo", "rec_20_bound_lo_their"),
             ("km_rec_100_bound_lo", "rec_100_bound_lo_their"),
             ("rmst_20", "rmst_20"), ("rmst_40", "rmst_40"),
             ("rmst_60", "rmst_60"),
             ("km_rec_100_identified", "rec_100_identified"),
             ("episodes", "episodes")]
    for r2col, k in pairs:
        if r2col in row.index:
            theirs = row[r2col]
            minev = mine[k]
            if isinstance(theirs, (bool, np.bool_)):
                same = bool(theirs) == bool(minev)
                d[k] = dict(claimed=bool(theirs), recomputed=bool(minev), equal=same)
            else:
                try:
                    tv = float(theirs)
                    mv = float(minev)
                    same = (np.isnan(tv) and np.isnan(mv)) or abs(tv - mv) <= 1e-9
                    d[k] = dict(claimed=tv, recomputed=mv,
                                abs_diff=abs(tv - mv) if not np.isnan(tv) and not np.isnan(mv) else None,
                                equal=bool(same))
                except (TypeError, ValueError):
                    d[k] = dict(claimed=str(theirs), recomputed=str(minev),
                                equal=str(theirs) == str(minev))
    sum_out[pol] = d
    print(f"\n[summary row {pol}]")
    for k, v in d.items():
        flag = "" if v["equal"] else "   <-- DIFFERS"
        print(f"  {k:22s} claimed={v['claimed']!r:>24} recomputed={v['recomputed']!r}{flag}")

# ---------------------------------------------- order statistics of the 34 MRL values
mrl_sorted = np.sort(ev["mrl_A"].to_numpy(float))
order = np.argsort(ev["mrl_A"].to_numpy(float), kind="mergesort")
ord_tbl = pd.DataFrame({
    "rank": np.arange(1, len(mrl_sorted) + 1),
    "mrl": mrl_sorted,
    "event_id": ev["event_id"].to_numpy()[order],
    "ticker": ev["ticker"].to_numpy()[order],
    "security_id": ev["security_id"].to_numpy()[order],
})
ord_tbl.to_csv(OUT + "r2_mrl_order_statistics.csv", index=False)
print("\n[order statistics] median of n=34 averages ranks 17 and 18:")
print(ord_tbl.iloc[15:19].to_string(index=False))
print("their mean:", (ord_tbl.iloc[16]["mrl"] + ord_tbl.iloc[17]["mrl"]) / 2,
      " numpy median:", np.median(mrl_sorted))
# how many distinct episodes are represented by ranks 17/18
print("episode of rank17:", ev.loc[ev["event_id"] == ord_tbl.iloc[16]["event_id"],
                                   "analysis_episode_id"].tolist(),
      "episode of rank18:", ev.loc[ev["event_id"] == ord_tbl.iloc[17]["event_id"],
                                   "analysis_episode_id"].tolist())

json.dump(dict(ab=chg, event_level=cmp_out, summary=sum_out,
               metrics_A=mA, metrics_B=mB),
          open(OUT + "r2_checks.json", "w"), indent=2, default=str)
print("\nwrote r2_event_level_recomputed.csv, r2_checks.json, r2_km_curve_policyA.csv,"
      " r2_mrl_order_statistics.csv")
