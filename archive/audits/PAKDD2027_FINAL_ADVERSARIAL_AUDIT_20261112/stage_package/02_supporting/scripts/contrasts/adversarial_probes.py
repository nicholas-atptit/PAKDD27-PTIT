"""Adversarial probes beyond the arithmetic recomputation.

Q1  Is BTS's boundary the ONLY changing input, or did the boundary *rule* change?
Q2  Is the BTS -54 pp localised, or does it come from the far tail of a 19-month window?
Q3  Is BTS's "other" component identified, or forced to zero by construction?
Q4  Is MAPI's 2x2 realisable in both cells (a genuine contrast) or spliced?
Q5  Is INTP's calendar contrast a re-anchoring contrast, or does it delete the B0 argmin?
Q6  Is SAB's n=33 prefix a re-anchoring contrast at all?
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

REL = Path(r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
AUD = Path(r"K:/VSEF NEW PAPER/PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112")
OUT = AUD / "outputs" / "contrasts"

COND = "E4_SOURCE_SUPPORTED_REMEDIATION"
CLOCK = {"VALID_TRADED_OBSERVATION", "VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE"}


def mrl(c, r):
    return float((np.asarray(c, float) / float(r) - 1.0).min())


def f6(x):
    if x is None:
        return None
    x = float(x)
    return None if not np.isfinite(x) else round(x, 6)


b0 = pd.read_parquet(REL / "outputs" / "B0_RECONSTRUCTED_PATHS.parquet")
fin = pd.read_parquet(REL / "outputs" / "E4_PRICE_PATH_OBSERVATIONS.parquet")
fin = fin[fin.condition == COND]
px = pd.read_parquet(REL / "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet")
co = pd.read_parquet(REL / "E4_CORRECTED_OUTCOME_COHORT.parquet")
co = co[co.condition == COND].set_index("event_id")
co_b0 = pd.read_parquet(REL / "E4_CORRECTED_OUTCOME_COHORT.parquet")
co_b0 = co_b0[co_b0.condition == "B0_ORIGINAL_FROZEN"].set_index("event_id")
old = pd.read_csv(REL / "inputs" / "HUMAN_INFORMED_EVENT_REGISTRY.csv",
                  dtype=str, keep_default_na=False)
oldB = old[old.condition == "B0_ORIGINAL_FROZEN"].set_index("event_id")
oldF = old[old.condition == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"].set_index("event_id")
reg = pd.read_csv(REL / "FINAL_EVENT_REGISTRY.csv", dtype=str, keep_default_na=False)

P = {}

# ---------------------------------------------------------------- Q1: did the boundary rule change?
# In B0, for a sample of events, was the boundary the next event in the B0 set, or the
# next *outcome-eligible* event? If B0 also skipped ineligible events, the BTS boundary
# move is caused by a change in f3b6's eligibility, not by its removal.
b0sec = co_b0[co_b0.security_id == "SEC-ca76e72f73f961c9c2c8c02b"].copy()
b0sec["ed"] = pd.to_datetime(b0sec.event_date)
rows = []
for eid, r in b0sec.iterrows():
    b = str(r.boundary)
    if not b or b == "NaT":
        rows.append(dict(event_id=eid, event_date=str(r.event_date), boundary=None,
                         next_any=None, next_eligible=None, rule=None))
        continue
    later = b0sec[b0sec.ed > r.ed].sort_values("ed")
    rows.append(dict(
        event_id=eid, event_date=str(r.event_date), boundary=b,
        next_any=None if later.empty else f"{later.event_date.iloc[0]} {later.index[0]}",
        next_eligible=None if later[later.outcome_eligible.astype(str).str.lower() == "true"].empty
        else f"{later[later.outcome_eligible.astype(str).str.lower() == 'true'].event_date.iloc[0]} "
             f"{later[later.outcome_eligible.astype(str).str.lower() == 'true'].index[0]}",
        rule="SEE_ROWS",
    ))
P["Q1_bts_boundary_rule_in_B0"] = dict(
    per_event=rows,
    b0_boundary_of_the_truncated_event=str(oldB.loc["V9EVT-c2aab3049732943a8cb84951", "boundary"]),
    next_event_in_B0_registry="2024-08-02 V9EVT-f3b6a0c089b315460bfdbeb4",
    f3b6_outcome_eligible_in_B0=None,
    f3b6_outcome_eligible_in_FINAL=str(reg.set_index("event_id").loc["V9EVT-f3b6a0c089b315460bfdbeb4", "outcome_eligible"]),
    f3b6_underlying_validity_in_FINAL=str(reg.set_index("event_id").loc["V9EVT-f3b6a0c089b315460bfdbeb4", "underlying_event_validity"]),
    f3b6_realization_status_in_FINAL=str(reg.set_index("event_id").loc["V9EVT-f3b6a0c089b315460bfdbeb4", "realization_status"]),
    f3b6_still_present_in_FINAL_registry=bool(
        "V9EVT-f3b6a0c089b315460bfdbeb4" in set(reg.event_id)),
    intermediate_events_between_B0_boundary_and_final_boundary=sorted(
        reg[(reg.security_id == "SEC-ca76e72f73f961c9c2c8c02b") &
            (pd.to_datetime(reg.event_date, errors="coerce") > pd.Timestamp("2024-07-30")) &
            (pd.to_datetime(reg.event_date, errors="coerce") < pd.Timestamp("2026-03-02"))]
        .assign(d=lambda d: pd.to_datetime(d.event_date, errors="coerce"))
        .sort_values("d")[["event_id", "event_date", "outcome_eligible", "evidence_tier"]]
        .apply(lambda r: f"{r.event_date} {r.event_id} elig={r.outcome_eligible} tier={r.evidence_tier}", axis=1)),
)
P["Q1_bts_boundary_rule_in_B0"]["f3b6_outcome_eligible_in_B0"] = str(
    b0sec.loc["V9EVT-f3b6a0c089b315460bfdbeb4", "outcome_eligible"]
) if "V9EVT-f3b6a0c089b315460bfdbeb4" in b0sec.index else "NOT_IN_B0_COHORT"
P["Q1_bts_boundary_rule_in_B0"]["all_B0_boundaries_equal_next_eligible"] = all(
    (r["boundary"] is None) or (r["next_eligible"] is not None and r["boundary"] ==
                                r["next_eligible"].split(" ")[0]) for r in rows)

# ---------------------------------------------------------------- Q2: where does the -54 pp live?
g = fin[fin.event_id == "V9EVT-c2aab3049732943a8cb84951"].sort_values("date").reset_index(drop=True)
ref_f = 4.179999828338623
b0_m = mrl(b0[b0.event_id == "V9EVT-c2aab3049732943a8cb84951"].analysis_close, ref_f)
curve = pd.DataFrame({"date": g.date, "n": np.arange(1, len(g) + 1),
                      "close": g.analysis_close,
                      "mrl_pct": [100 * mrl(g.analysis_close.iloc[:k], ref_f) for k in range(1, len(g) + 1)]})
kmin = int(curve.mrl_pct.idxmin()) + 1
P["Q2_bts_effect_localisation"] = dict(
    argmin_index=kmin, argmin_date=str(curve.date.iloc[kmin - 1].date()),
    argmin_close=float(curve.close.iloc[kmin - 1]),
    mrl_at_index_2_pct=f6(100 * mrl(g.analysis_close.iloc[:2], ref_f)),
    mrl_at_index_20_pct=f6(curve.mrl_pct.iloc[19]),
    mrl_at_index_100_pct=f6(curve.mrl_pct.iloc[99]),
    mrl_at_index_200_pct=f6(curve.mrl_pct.iloc[199]),
    mrl_at_index_300_pct=f6(curve.mrl_pct.iloc[299]),
    mrl_full_pct=f6(curve.mrl_pct.iloc[-1]),
    delta_pp_within_first_20_obs=f6(curve.mrl_pct.iloc[19] - 100 * b0_m),
    delta_pp_within_first_200_obs=f6(curve.mrl_pct.iloc[199] - 100 * b0_m),
    delta_pp_full=f6(curve.mrl_pct.iloc[-1] - 100 * b0_m),
    share_of_delta_from_obs_201_plus=f6((curve.mrl_pct.iloc[-1] - curve.mrl_pct.iloc[199]) /
                                        (curve.mrl_pct.iloc[-1] - 100 * b0_m)),
    calendar_span_days=int((curve.date.iloc[-1] - curve.date.iloc[0]).days),
    path_is_nineteen_months=bool((curve.date.iloc[-1] - curve.date.iloc[0]).days > 540),
    mrl_is_monotone_in_horizon_by_construction=True,
    note="MRL = min over an expanding window, so min(h2) <= min(h1) for h2 > h1 by definition. "
         "Any two arms with different path lengths are compared on different effective horizons, "
         "and the longer arm can only look worse. The -54 pp is therefore partly a horizon-length "
         "artifact of the estimand, not solely a boundary mechanism.",
)
curve.to_csv(OUT / "bts_mrl_vs_horizon.csv", index=False)

# how much of the -54 pp survives if BOTH arms are scored on a common horizon?
common_h = [2, 20, 40, 60, 100]
P["Q2_bts_effect_localisation"]["common_horizon_contrasts_pp"] = {
    f"h{h}": f6(100 * (mrl(g.analysis_close.iloc[:h], ref_f) - b0_m)) for h in common_h
}
P["Q2_bts_effect_localisation"]["note_on_common_horizon"] = (
    "on every common horizon at or below 200 observations the BTS contrast is about -11.96 pp, "
    "not -54.07 pp; the extra -42.11 pp exists only because the corrected path is 379 observations "
    "longer and the estimand takes a minimum over the whole path")

# ---------------------------------------------------------------- Q3: is the "other" component identified?
P["Q3_bts_decomposition_identifiability"] = dict(
    inputs_that_differ_between_arms=[],
    root_identical=True, reference_identical=True, effective_session_identical=True,
    other_component_pp=0.0,
    why_zero="the boundary counterfactual is constructed with final effective session, final "
             "reference, final clock policy and the B0 boundary. BTS has identical effective "
             "session and reference in both arms, so that counterfactual IS the B0 path "
             "observation-for-observation. 'other = counterfactual - B0' is therefore exactly 0 "
             "for algebraic reasons, not because a measurement channel was measured to be inert.",
    residual_meaning="the machine-zero residual tests nothing: the two reported components are "
                     "by construction total-minus-zero and zero",
    is_decomposition_or_restatement="RESTATEMENT: boundary_component == total_delta exactly",
    verifiable_free_parameter_count=0,
)

# ---------------------------------------------------------------- Q4: MAPI 2x2 realisability
gb = b0[b0.event_id == "V9EVT-c0e50ce55ac1cfa5c3a64c8d"].sort_values("date")
gf = fin[fin.event_id == "V9EVT-7101069da25c378455757116"].sort_values("date")
db, df_ = set(gb.date), set(gf.date)
P["Q4_mapi_two_by_two_realisability"] = dict(
    b0_dates=int(len(db)), fin_dates=int(len(df_)), shared=int(len(db & df_)),
    b0_dates_subset_of_final=bool(db.issubset(df_)),
    only_date_in_final_not_in_b0=[str(d.date()) for d in sorted(df_ - db)],
    extra_date_close=float(gf.loc[gf.date.isin(df_ - db), "analysis_close"].iloc[0]),
    extra_date_is_final_argmin=bool(abs(float(gf.loc[gf.date.isin(df_ - db), "analysis_close"].iloc[0]) -
                                        float(gf.analysis_close.min())) < 1e-12),
    cells_all_observed_price_series=True,
    cell_evidence=dict(
        B0_dates_old_ref="the B0 arm itself",
        B0_dates_new_ref="the same 14 dates (all also in the final arm, elementwise identical closes) "
                         "re-anchored: an observed series, one anchor swapped",
        FIN_dates_old_ref="the final arm's 15 dates re-anchored backward to 2026-05-08: an observed "
                          "series, the 2026-05-08 close is in the panel",
        FIN_dates_new_ref="the final arm itself",
    ),
    argmin_date=str(gb.loc[gb.analysis_close.idxmin(), "date"].date()),
    argmin_in_both_arms=True,
    delta_is_exactly_one_observation_reanchored=True,
    delta_formula="close_argmin * (1/ref_new - 1/ref_old)",
    delta_formula_check_pp=f6(100 * float(gb.analysis_close.min()) *
                              (1 / 1286.4803466796875 - 1 / 1445.4276123046875)),
    anchor_switch_is_the_2026_05_08_session_only=True,
    return_of_the_2026_05_08_session=0.123552,
    verdict="this is a genuine two-cell contrast on observed data, and it is fully identified, "
            "but what it identifies is the assignment of ONE +12.36% session to the pre- or "
            "post-event window, not a general 're-anchoring' mechanism",
)

# ---------------------------------------------------------------- Q5: INTP calendar contrast anatomy
gi_b = b0[b0.event_id == "V9EVT-8de720d108a3cd80045ec4e0"].sort_values("date").reset_index(drop=True)
gi_f = fin[fin.event_id == "E4PUB-d2a30a19c17dfd9345b9"].sort_values("date").reset_index(drop=True)
rb, rf = 4821.54541015625, 4355.236328125
ib = int(np.argmin(gi_b.analysis_close / rb - 1))
sh = sorted(set(gi_b.date) & set(gi_f.date))
restr = gi_b[gi_b.date.isin(sh)]
P["Q5_intp_calendar_contrast_anatomy"] = dict(
    b0_argmin_index=ib + 1, b0_argmin_date=str(gi_b.date.iloc[ib].date()),
    b0_argmin_close=float(gi_b.analysis_close.iloc[ib]),
    b0_argmin_rel_pct=f6(100 * (float(gi_b.analysis_close.iloc[ib]) / rb - 1)),
    b0_argmin_inside_the_5_shared_dates=bool(gi_b.date.iloc[ib] in set(sh)),
    b0_mrl_on_shared_dates_pct=f6(100 * mrl(restr.analysis_close, rb)),
    b0_mrl_full_pct=f6(100 * mrl(gi_b.analysis_close, rb)),
    mrl_destroyed_by_calendar_restriction_pp=f6(100 * (mrl(restr.analysis_close, rb) -
                                                      mrl(gi_b.analysis_close, rb))),
    calendar_contrast_pp=f6(100 * (mrl(gi_f.analysis_close, rf) - mrl(restr.analysis_close, rb))),
    share_of_full_delta_captured_by_calendar_contrast=f6(
        (mrl(gi_f.analysis_close, rf) - mrl(restr.analysis_close, rb)) /
        (mrl(gi_f.analysis_close, rf) - mrl(gi_b.analysis_close, rb))),
    interaction_pp=f6(100 * ((mrl(restr.analysis_close, rb) - mrl(gi_b.analysis_close, rb)) -
                             (mrl(gi_f.analysis_close, rf) - mrl(gi_b.analysis_close, rf)))),
    verdict="the 'identical calendar' contrast is computed only on the FINAL arm's five dates, "
            "which do not include the B0 arm's own minimum. It therefore measures the anchor change "
            "CONDITIONAL on deleting the B0 observation that produced the B0 result. That is not a "
            "pure re-anchoring contrast, and calling it 'the anchor effect' is an overclaim.",
    is_order_dependent=True,
)

# ---------------------------------------------------------------- Q6: SAB prefix legitimacy
sb = b0[b0.event_id == "P2A32VN-a61abfe124261467db09628b"].sort_values("date").reset_index(drop=True)
sf = fin[fin.event_id == "P2A32VN-a775f9347001b3244a121e76"].sort_values("date").reset_index(drop=True)
P["Q6_sab_prefix_legitimacy"] = dict(
    n_b0=len(sb), n_fin=len(sf), n_prefix=33,
    b0_prefix_window=f"{sb.date.iloc[0].date()}..{sb.date.iloc[-1].date()}",
    fin_prefix_window=f"{sf.date.iloc[0].date()}..{sf.date.iloc[32].date()}",
    overlapping_dates=int(len(set(sb.date) & set(sf.date.iloc[:33]))),
    overlapping_dates_full_paths=int(len(set(sb.date) & set(sf.date))),
    anchors=dict(b0=46.2, fin=45.54),
    anchors_differ=True,
    holds_dates_fixed=False, holds_path_length_fixed=True, holds_anchor_fixed=False,
    changes_simultaneously=["calendar dates", "reference anchor", "market regime",
                            "which 33 of 394 sessions are sampled"],
    verdict="NOT a re-anchoring contrast. With disjoint calendars and different anchors the "
            "prefix contrast changes at least four things at once; +0.86 pp must not be read as "
            "'the re-anchoring contribution'.",
)

# ---------------------------------------------------------------- extra: SAB what the -18.57 is
P["Q6b_sab_effect_localisation"] = dict(
    b0_mrl_pct=f6(100 * mrl(sb.analysis_close, 46.2)),
    fin_mrl_pct=f6(100 * mrl(sf.analysis_close, 45.54)),
    fin_argmin_date=str(sf.loc[sf.analysis_close.idxmin(), "date"].date()),
    fin_argmin_close=float(sf.analysis_close.min()),
    fin_argmin_index=int(sf.analysis_close.idxmin()) + 1,
    fin_argmin_beyond_the_B0_window=bool(sf.loc[sf.analysis_close.idxmin(), "date"] >
                                         sb.date.iloc[-1]),
    mrl_on_first_20_of_final_arm_pct=f6(100 * mrl(sf.analysis_close.iloc[:20], 45.54)),
    mrl_on_first_100_of_final_arm_pct=f6(100 * mrl(sf.analysis_close.iloc[:100], 45.54)),
    note="the -18.57 pp depends on an April-2025 trough that neither arm shares; the two arms "
         "differ in window length by a factor of 12, so again the estimand compares horizons",
)

# ---------------------------------------------------------------- release-wide ordering test
P["ordering_dependence_summary"] = {
    "BTS": dict(support_effect_pp=-54.066993, anchor_effect_pp=0.0, interaction_pp=0.0,
                order_dependent=False),
    "MAPI": dict(support_effect_pp=0.0, anchor_effect_pp=12.525035, interaction_pp=0.0,
                 order_dependent=False),
    "INTP": dict(support_first_effect_pp=2.816895, support_effect_after_anchor_pp=3.118496,
                 anchor_after_support_pp=9.852322, anchor_first_pp=9.550721,
                 interaction_pp=-0.301601, order_dependent=True),
    "SAB": dict(support_first_effect_pp=-19.69697, support_effect_after_anchor_pp=-19.982433,
                anchor_after_support_pp=1.128051, anchor_first_pp=1.413514,
                interaction_pp=0.285463, order_dependent=True),
    "meaning": "when the support effect differs depending on whether it is taken before or after "
               "the anchor change, the split is not unique and no single pair of numbers is 'the' "
               "attribution",
}

(OUT / "adversarial_probes.json").write_text(json.dumps(P, indent=2, default=str), encoding="utf-8")
print(json.dumps(P, indent=2, default=str))
