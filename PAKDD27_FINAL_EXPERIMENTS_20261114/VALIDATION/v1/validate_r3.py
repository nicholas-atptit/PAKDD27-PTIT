"""R3 audit - the 13 evidence-quality scenarios.

Two layers are separated deliberately, because only one of them is reproducible from the
sealed release:

  (1) ESTIMATOR LAYER. Given a membership vector, the reported n / median MRL / KM
      Recovery@h / RMST / identification flags must follow from the release's own
      event-level durations and recoveries. I rebuild durations and recoveries from the
      price panel (lib_estimators.py) and recompute every metric.

  (2) MEMBERSHIP LAYER. The R_E* (PHASE1_AUDIT) scenarios are defined on cohort columns that
      exist in the release, so their membership can be rebuilt independently. The N_E*
      (FULL_RE_READ) scenarios are defined on a document re-read instrument whose class
      labels (SOURCE_CONFIRMED / PARTIALLY_VERIFIED / UNRESOLVED / CONTRADICTED) appear
      nowhere in the sealed release, so their membership is NOT reproducible here: I test
      only internal arithmetic against R3's own membership file and record that limitation.

Outputs: r3_recomputed_vs_claimed.csv, r3_membership_check.csv, r3_checks.json
"""
import json
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
from lib_estimators import cohort_estimates, observed_path, path_stats

F = "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/"
R3 = "K:/PAKDD27_FINAL_EXPERIMENTS_20261114/R3/"
OUT = "K:/PAKDD27_FINAL_EXPERIMENTS_20261114/VALIDATION/v1/"
TOL = 1e-12

p = pd.read_parquet(F + "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet")
c = pd.read_parquet(F + "FINAL_ANALYTICAL_COHORT.parquet")
s = c[c["condition"] == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"]
E = s[s["active"] & s["outcome_eligible"]].reset_index(drop=True)
pb = {k: g.sort_values("date") for k, g in p.groupby("security_id")}

# ---------------------------------------------------------------- event-level base table
base = []
for _, r in E.iterrows():
    path = observed_path(pb, r["security_id"], r["effective_session"], r["boundary"])
    st = path_stats(path, r["reference_price"])
    st.pop("rel", None)
    base.append(dict(
        event_id=r["event_id"], ticker=r["ticker"], security_id=r["security_id"],
        episode=r["analysis_episode_id"], duration=st["duration"],
        recovered=st["recovered"], mrl=st["mrl"], path_n=st["path_n"],
        underlying_event_validity=r["underlying_event_validity"],
        strict_source_confirmed=bool(r["strict_source_confirmed"]),
        evidence_tier=r["evidence_tier"],
        corrected_class=r["corrected_evidence_supported_classification"],
        realization_status=r["realization_status"],
        reference_class=r["reference_class"],
        evidence_doc_available=bool(r["source_original_document_available"]),
    ))
base = pd.DataFrame(base)

# ------------------------------------------------- (2) independent R_E* membership rules
# R_E1 / R_E3 : cohort underlying_event_validity == VALID
# R_E2        : cohort strict_source_confirmed == True
# R_E4        : exclude the single SCC event the release records as contradicted
# R_E5        : exclude events whose source artifact is missing (realization_status)
# R_E6        : collapse bitwise-identical price episodes (dedupe on analysis_episode_id)
scc = base.loc[base["ticker"] == "SCC", "event_id"].tolist()
rule = {
    "R_E0_FULL_34": np.ones(len(base), bool),
    "R_E1_HISTORICAL_VALID": (base["underlying_event_validity"] == "VALID").to_numpy(),
    "R_E2_STRICT_CONFIRMED": base["strict_source_confirmed"].to_numpy(),
    "R_E3_CONFIRMED_PLUS_SUPPORTED": (base["underlying_event_validity"] == "VALID").to_numpy(),
    "R_E4_EXCLUDE_CONTRADICTED": (~base["event_id"].isin(scc)).to_numpy(),
    "R_E5_EXCLUDE_UNRESOLVED":
        (base["realization_status"] != "SOURCE_DOCUMENT_UNAVAILABLE").to_numpy(),
    "R_E6_EVENT_WEIGHTED": np.ones(len(base), bool),
}
# episode collapse: keep the first event_id of each analysis_episode_id
keep_first = ~base.sort_values("event_id").duplicated("episode").reindex(base.index)
rule["R_E6_EPISODE_WEIGHTED"] = keep_first.to_numpy()

mem = pd.read_csv(R3 + "evidence_quality_membership.csv")
their_inc = {sc: set(g.loc[g["included"], "event_id"]) for sc, g in mem.groupby("scenario")}
their_new_class = (mem[mem["scenario"] == "N_E0_FULL_34"]
                   .set_index("event_id")["new_class"])

# N_E* membership taken from R3's membership file (external instrument; see docstring)
for sc, keep in (("N_E0_FULL_34", None),
                 ("N_E2_SOURCE_CONFIRMED", {"SOURCE_CONFIRMED"}),
                 ("N_E3_CONFIRMED_PLUS_PARTIAL", {"SOURCE_CONFIRMED", "PARTIALLY_VERIFIED"}),
                 ("N_E4_EXCLUDE_CONTRADICTED", {"SOURCE_CONFIRMED", "PARTIALLY_VERIFIED",
                                                "UNRESOLVED"}),
                 ("N_E5_EXCLUDE_UNRESOLVED", {"SOURCE_CONFIRMED", "PARTIALLY_VERIFIED",
                                              "CONTRADICTED"})):
    if keep is None:
        rule[sc] = np.ones(len(base), bool)
    else:
        rule[sc] = base["event_id"].map(their_new_class).isin(keep).to_numpy()

# ---------------------------------------------------------------- membership agreement
rows = []
for sc, mask in rule.items():
    mine = set(base.loc[mask, "event_id"])
    theirs = their_inc.get(sc, set())
    rows.append(dict(scenario=sc, n_mine=len(mine), n_r3=len(theirs),
                     symmetric_difference=len(mine ^ theirs),
                     only_mine=";".join(sorted(mine - theirs)),
                     only_r3=";".join(sorted(theirs - mine))))
memchk = pd.DataFrame(rows)
memchk.to_csv(OUT + "r3_membership_check.csv", index=False)
print("[membership] independent reconstruction of the scenario sets")
print(memchk.to_string(index=False))

# ---------------------------------------------------------------- recompute every metric
claimed = pd.read_csv(R3 + "evidence_quality_independent_results.csv")
res = []
for sc, mask in rule.items():
    sub = base.loc[mask].reset_index(drop=True)
    rws = [dict(duration=int(r["duration"]), recovered=bool(r["recovered"]),
                mrl=float(r["mrl"])) for _, r in sub.iterrows()]
    est, times, surv = cohort_estimates(rws)
    mrl = sub["mrl"].to_numpy(float)
    rec = dict(scenario=sc, n=len(sub), securities=int(sub["security_id"].nunique()),
               episodes=int(sub["episode"].nunique()),
               mrl_median=float(np.median(mrl)), mrl_mean=float(np.mean(mrl)),
               mrl_q25=float(np.percentile(mrl, 25)),
               mrl_q75=float(np.percentile(mrl, 75)),
               mrl_min=float(mrl.min()), mrl_max=float(mrl.max()),
               mrl_sd=float(np.std(mrl, ddof=1)) if len(mrl) > 1 else np.nan,
               recoveries=int(sub["recovered"].sum()),
               censored=int((~sub["recovered"]).sum()),
               duration_median=float(np.median(sub["duration"])),
               path_obs_total=int(sub["path_n"].sum()))
    rec.update(est)
    # R3's column convention: bound_lo carries the point estimate when identified and
    # 1 - S(t_max) when not; RMST is left blank at unidentified horizons.
    for h in (20, 40, 60):
        rec[f"rec_{h}_bound_lo_their"] = (est[f"rec_{h}"] if est[f"rec_{h}_identified"]
                                         else 1.0 - est["S_at_t_max"])
    rec["rec_100_bound_lo_their"] = 1.0 - est["S_at_t_max"]
    rec["rmst_100_their"] = est["rmst_100"] if est["rec_100_identified"] else np.nan
    res.append(rec)
mine = pd.DataFrame(res)

pairs = [("n", "n"), ("securities", "securities"), ("episodes", "episodes"),
         ("mrl_median", "mrl_median"), ("mrl_mean", "mrl_mean"),
         ("mrl_q25", "mrl_q25"), ("mrl_q75", "mrl_q75"),
         ("mrl_min", "mrl_min"), ("mrl_max", "mrl_max"), ("mrl_sd", "mrl_sd"),
         ("recoveries", "recoveries"), ("censored", "censored"),
         ("duration_median", "duration_median"), ("path_obs_total", "path_obs_total"),
         ("t_max", "t_max"), ("S_at_t_max", "S_at_t_max"),
         ("rec_20", "rec_20"), ("rec_20_identified", "rec_20_identified"),
         ("rec_20_bound_lo", "rec_20_bound_lo_their"), ("rmst_20", "rmst_20"),
         ("risk_20", "risk_20"),
         ("rec_40", "rec_40"), ("rec_40_identified", "rec_40_identified"),
         ("rec_40_bound_lo", "rec_40_bound_lo_their"), ("rmst_40", "rmst_40"),
         ("risk_40", "risk_40"),
         ("rec_60", "rec_60"), ("rec_60_identified", "rec_60_identified"),
         ("rec_60_bound_lo", "rec_60_bound_lo_their"), ("rmst_60", "rmst_60"),
         ("risk_60", "risk_60"),
         ("rec_100", "rec_100"), ("rec_100_identified", "rec_100_identified"),
         ("rec_100_bound_lo", "rec_100_bound_lo_their"), ("rmst_100", "rmst_100_their"),
         ("risk_100", "risk_100")]

out_rows = []
for _, cl in claimed.iterrows():
    sc = cl["scenario"]
    mv = mine[mine["scenario"] == sc]
    if not len(mv):
        continue
    mv = mv.iloc[0]
    for mcol, k in pairs:
        if mcol not in claimed.columns:
            continue
        a, b = cl[mcol], mv[k]
        if isinstance(a, (bool, np.bool_)) or isinstance(b, (bool, np.bool_)):
            ok = bool(a) == bool(b)
            diff = 0.0 if ok else np.nan
        else:
            try:
                av, bv = float(a), float(b)
            except (TypeError, ValueError):
                continue
            if np.isnan(av) and np.isnan(bv):
                ok, diff = True, 0.0
            elif np.isnan(av) or np.isnan(bv):
                ok, diff = False, np.nan
            else:
                diff = abs(av - bv)
                ok = diff <= 1e-9
        out_rows.append(dict(scenario=sc, field=k, claimed=a, recomputed=b,
                             abs_diff=diff, match=bool(ok),
                             membership_independent=sc.startswith("R_")))
cmp = pd.DataFrame(out_rows)
cmp.to_csv(OUT + "r3_recomputed_vs_claimed.csv", index=False)
mine.to_csv(OUT + "r3_recomputed_metrics.csv", index=False)

bad = cmp[~cmp["match"]]
print("\n[estimator layer] comparisons:", len(cmp), " mismatches:", len(bad))
if len(bad):
    print(bad.to_string(index=False))

print("\n[headline table recomputed]")
print(mine[["scenario", "n", "securities", "episodes", "mrl_median", "mrl_mean",
            "recoveries", "censored", "t_max", "S_at_t_max", "rec_20", "rec_40",
            "rec_60", "rec_100", "rec_100_identified", "rmst_20", "rmst_100"]]
      .to_string(index=False))

# ---------------------------------------------------- reconciliation file structural check
recon = pd.read_csv(R3 + "independent_reconciliation.csv")
st = recon["status"].value_counts(dropna=False).to_dict()
blank_both = int(((recon["prior_value"].isna()) & (recon["reproduced_value"].isna())).sum())
blank_one = int((recon["prior_value"].isna() ^ recon["reproduced_value"].isna()).sum())
pairs_seen = recon.groupby(["prior_scenario", "reproduced_scenario"]).size()
print("\n[reconciliation.csv] rows:", len(recon), " status counts:", st,
      " blank-both:", blank_both, " blank-one-side:", blank_one)
print(" scenario pairs:", pairs_seen.to_dict())
print(" max |difference| among numeric:", float(recon["difference"].abs().max()))
print(" tolerance values:", recon["tolerance"].unique())

# ------------------------------- does 'identified at 1.0' coincide with deleting the censored?
cens = base[~base["recovered"]][["event_id", "ticker", "duration"]]
print("\n[the censored observation(s)]")
print(cens.to_string(index=False))
art = []
for sc, mask in rule.items():
    sub = base.loc[mask]
    ncen = int((~sub["recovered"]).sum())
    mv = mine[mine["scenario"] == sc].iloc[0]
    art.append(dict(scenario=sc, n=len(sub), censored=ncen, t_max=mv["t_max"],
                    rec_100=mv["rec_100"], rec_100_identified=bool(mv["rec_100_identified"]),
                    deletes_censored_event=bool(not sub["recovered"].any())))
art = pd.DataFrame(art)
art.to_csv(OUT + "r3_censoring_artefact.csv", index=False)
print("\n[identification vs deletion of the censored event]")
print(art.to_string(index=False))

json.dump(dict(membership=memchk.to_dict("records"),
               n_comparisons=int(len(cmp)), n_mismatch=int(len(bad)),
               mismatches=bad.to_dict("records"),
               reconciliation=dict(rows=int(len(recon)), status=st,
                                   blank_both=blank_both, blank_one_side=blank_one),
               artefact=art.to_dict("records")),
          open(OUT + "r3_checks.json", "w"), indent=2, default=str)
print("\nwrote r3_recomputed_vs_claimed.csv, r3_recomputed_metrics.csv,"
      " r3_membership_check.csv, r3_censoring_artefact.csv, r3_checks.json")
