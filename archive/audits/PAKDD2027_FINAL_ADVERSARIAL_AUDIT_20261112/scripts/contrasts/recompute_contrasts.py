"""Independent, adversarial recomputation of the four matched-case contrasts (v2).

Reads ONLY the sealed release (read-only) plus the underlying price panel that the
release's own frozen config points at. Writes ONLY under
PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/outputs/contrasts/.

No release code is imported. The estimand is re-implemented from the frozen
definition in scripts/vdq/estimands.py:
    rel = analysis_close / reference - 1
    mrl = min(rel) over the retained path

Design of the adversarial test
------------------------------
Every claimed "component" is checked twice:
  (a) arithmetic: can the number be reproduced at all?
  (b) identification: is the counterfactual path a legitimate alternative
      measurement, or is the decomposition degenerate by construction?
The second question is answered by two probes the prior audit never ran:
  * CF_EQUALS_FINAL  -- the "boundary counterfactual" is literally the final path,
                        so the boundary component is identically 0 (a label, not a result)
  * CF_EQUALS_B0     -- the counterfactual is literally the B0 path, so the
                        "other" component is identically 0 (ditto)
In both degenerate cases the reported split closes exactly because
    fin - b0 = (fin - c) + (c - b0)
is an algebraic identity for ANY c. A machine-zero residual is therefore not
evidence that the split is correct; it is evidence that the split has no free
parameters.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

REL = Path(r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
AUD = Path(r"K:/VSEF NEW PAPER/PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112")
OUT = AUD / "outputs" / "contrasts"
OUT.mkdir(parents=True, exist_ok=True)

COND = "E4_SOURCE_SUPPORTED_REMEDIATION"
CLOCK = {"VALID_TRADED_OBSERVATION", "VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE"}

H_REF_BTS = 4.179999828338623
H_REF_INTP = 4821.54541015625
F_REF_INTP = 4355.236328125


def mrl(closes, ref) -> float:
    return float((np.asarray(closes, float) / float(ref) - 1.0).min())


def relv(closes, ref):
    return np.asarray(closes, float) / float(ref) - 1.0


def f6(x):
    if x is None:
        return None
    x = float(x)
    return None if not np.isfinite(x) else round(x, 6)


# ------------------------------------------------------------------ load
mc = pd.read_csv(REL / "MATCHED_EVENT_COMPARISON.csv", dtype=str, keep_default_na=False)
for c in ["historical_path_n", "final_path_n", "historical_reference", "final_reference",
          "historical_mrl", "final_mrl", "paired_mrl_delta", "boundary_induced_mrl_delta",
          "other_measurement_mrl_delta", "reference_only_delta_on_final_path",
          "clock_only_delta_on_final_window", "boundary_counterfactual_n",
          "boundary_counterfactual_mrl"]:
    mc[c] = pd.to_numeric(mc[c], errors="coerce")

cs = pd.read_csv(REL / "COMMON_SUPPORT_ANALYSIS.csv", dtype=str, keep_default_na=False)
cs["common_n"] = pd.to_numeric(cs.common_n, errors="coerce")
for c in ["historical_common_mrl", "final_common_mrl", "paired_common_mrl_delta"]:
    cs[c] = pd.to_numeric(cs[c], errors="coerce")

b0p = pd.read_parquet(REL / "outputs" / "B0_RECONSTRUCTED_PATHS.parquet")
fin_all = pd.read_parquet(REL / "outputs" / "E4_PRICE_PATH_OBSERVATIONS.parquet")
fin = fin_all[fin_all.condition == COND]
co = pd.read_parquet(REL / "E4_CORRECTED_OUTCOME_COHORT.parquet")
co = co[co.condition == COND].set_index("event_id")
prices = pd.read_parquet(REL / "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet")
reg = pd.read_csv(REL / "FINAL_EVENT_REGISTRY.csv", dtype=str, keep_default_na=False).set_index("event_id")
old = pd.read_csv(REL / "inputs" / "HUMAN_INFORMED_EVENT_REGISTRY.csv",
                  dtype=str, keep_default_na=False)
old = old[old.condition == "B0_ORIGINAL_FROZEN"].set_index("event_id")

CASES = {
    "BTS":  ("UE-e2d1c00ece1939468f56", "V9EVT-c2aab3049732943a8cb84951", "V9EVT-c2aab3049732943a8cb84951"),
    "SAB":  ("UE-6e3f2acd0000b37c455d", "P2A32VN-a61abfe124261467db09628b", "P2A32VN-a775f9347001b3244a121e76"),
    "MAPI": ("UE-d2da7ff877e80454cf12", "V9EVT-c0e50ce55ac1cfa5c3a64c8d", "V9EVT-7101069da25c378455757116"),
    "INTP": ("UE-f07c888667e88d6fab1a", "V9EVT-8de720d108a3cd80045ec4e0", "E4PUB-d2a30a19c17dfd9345b9"),
}


def path_b0(eid):
    return b0p[b0p.event_id == eid].sort_values("date").reset_index(drop=True)


def path_fin(eid):
    return fin[fin.event_id == eid].sort_values("date").reset_index(drop=True)


def observed_path(px, eff, boundary, clock=True, corporate=True):
    p = px[px.date > eff]
    if pd.notna(boundary):
        p = p[p.date < boundary]
    if corporate:
        ca = p[p.validity_class.eq("CORPORATE_ACTION_UNRESOLVED")]
        if len(ca):
            p = p[p.date < ca.date.iloc[0]]
    if clock:
        p = p[p.validity_class.isin(CLOCK)]
    return p.sort_values("date").reset_index(drop=True)


rows, curves = [], {}

for tic, (ue, he, fe) in CASES.items():
    r = mc[(mc.ticker == tic) & (mc.underlying_event_id == ue) &
           (mc.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT")].iloc[0]
    gb, gf = path_b0(he), path_fin(fe)
    refb, reff = float(r.historical_reference), float(r.final_reference)
    b0_n, fin_n = len(gb), len(gf)
    b0_m, fin_m = mrl(gb.analysis_close, refb), mrl(gf.analysis_close, reff)
    tot = fin_m - b0_m
    db, df_ = set(gb.date), set(gf.date)
    shared = sorted(db & df_)

    # ---------------------------------------------- A. identical calendar, own anchors
    cal = None
    if shared:
        sb = gb[gb.date.isin(shared)].sort_values("date")
        sf = gf[gf.date.isin(shared)].sort_values("date")
        if len(sb) == len(sf) and len(sb):
            cal = dict(n=int(len(sb)), first=str(sb.date.iloc[0].date()),
                       last=str(sb.date.iloc[-1].date()),
                       b0_mrl_pct=f6(100 * mrl(sb.analysis_close, refb)),
                       fin_mrl_pct=f6(100 * mrl(sf.analysis_close, reff)),
                       delta_pp=f6(100 * (mrl(sf.analysis_close, reff) - mrl(sb.analysis_close, refb))),
                       closes_elementwise_identical=bool(np.array_equal(
                           sb.analysis_close.to_numpy(float), sf.analysis_close.to_numpy(float))),
                       delta_equals_full_path_delta=bool(
                           abs((mrl(sf.analysis_close, reff) - mrl(sb.analysis_close, refb)) - tot) < 1e-12),
                       b0_rows_dropped=int(len(gb) - len(sb)),
                       fin_rows_dropped=int(len(gf) - len(sf)))

    # ---------------------------------------------- B. equal valid-clock prefix
    h = min(b0_n, fin_n)
    pb, pf = gb.iloc[:h], gf.iloc[:h]
    pre = dict(n=int(h), b0_window=f"{pb.date.iloc[0].date()}..{pb.date.iloc[-1].date()}",
               fin_window=f"{pf.date.iloc[0].date()}..{pf.date.iloc[-1].date()}",
               overlapping_dates=int(len(set(pb.date) & set(pf.date))),
               b0_mrl_pct=f6(100 * mrl(pb.analysis_close, refb)),
               fin_mrl_pct=f6(100 * mrl(pf.analysis_close, reff)),
               delta_pp=f6(100 * (mrl(pf.analysis_close, reff) - mrl(pb.analysis_close, refb))),
               calendar_gap_days=int((pf.date.iloc[0] - pb.date.iloc[-1]).days))
    pre["holds_dates_fixed"] = pre["overlapping_dates"] > 0

    # ---------------------------------------------- C. release boundary counterfactual
    sec = co.loc[fe, "security_id"]
    eff_f = pd.to_datetime(co.loc[fe, "effective_session"])
    bnd_b = pd.to_datetime(old.loc[he, "boundary"]) if str(old.loc[he, "boundary"]) else pd.NaT
    bnd_f = pd.to_datetime(co.loc[fe, "boundary"]) if str(co.loc[fe, "boundary"]) else pd.NaT
    px = prices[prices.security_id == sec]

    c_clock = observed_path(px, eff_f, bnd_b, True, True)     # exactly what the release computes
    c_raw = observed_path(px, eff_f, bnd_b, False, False)     # B0's own construction, no filters
    cm = mrl(c_clock.analysis_close, reff) if len(c_clock) else np.nan
    bnd_comp = (fin_m - cm) if len(c_clock) else np.nan
    oth_comp = (cm - b0_m) if len(c_clock) else np.nan

    cf_eq_fin = (len(c_clock) == fin_n
                 and np.array_equal(c_clock.date.to_numpy(), gf.date.to_numpy())
                 and np.allclose(c_clock.analysis_close.to_numpy(float),
                                 gf.analysis_close.to_numpy(float), atol=0, rtol=0))
    cf_eq_b0 = (len(c_raw) == b0_n and np.array_equal(c_raw.date.to_numpy(), gb.date.to_numpy())
                and np.allclose(c_raw.analysis_close.to_numpy(float),
                                gb.analysis_close.to_numpy(float), atol=0, rtol=0))

    boundary = dict(
        b0_boundary=None if pd.isna(bnd_b) else str(bnd_b.date()),
        fin_boundary=None if pd.isna(bnd_f) else str(bnd_f.date()),
        counter_n=int(len(c_clock)), counter_mrl_pct=f6(100 * cm),
        boundary_component_pp=f6(100 * bnd_comp), other_component_pp=f6(100 * oth_comp),
        telescoping_residual_pp=f6(100 * ((fin_m - cm) + (cm - b0_m) - tot)),
        CF_EQUALS_FINAL=bool(cf_eq_fin), CF_EQUALS_B0=bool(cf_eq_b0),
        boundary_component_degenerate_zero=bool(cf_eq_fin),
        other_component_degenerate_zero=bool(cf_eq_b0),
        release_boundary_component_pp=f6(100 * r.boundary_induced_mrl_delta),
        release_other_component_pp=f6(100 * r.other_measurement_mrl_delta),
        release_boundary_counterfactual_n=(None if pd.isna(r.boundary_counterfactual_n)
                                           else int(r.boundary_counterfactual_n)),
    )

    # ---------------------------------------------- D. argmin forensics
    ib = int(np.argmin(relv(gb.analysis_close, refb)))
    iff = int(np.argmin(relv(gf.analysis_close, reff)))
    arg = dict(
        b0_argmin_date=str(gb.date.iloc[ib].date()), b0_argmin_close=float(gb.analysis_close.iloc[ib]),
        fin_argmin_date=str(gf.date.iloc[iff].date()), fin_argmin_close=float(gf.analysis_close.iloc[iff]),
        same_underlying_observation=bool(abs(float(gb.analysis_close.iloc[ib]) -
                                             float(gf.analysis_close.iloc[iff])) < 1e-12),
        b0_argmin_inside_shared_set=bool(gb.date.iloc[ib] in set(shared)),
        fin_argmin_inside_shared_set=bool(gf.date.iloc[iff] in set(shared)),
    )
    if arg["same_underlying_observation"]:
        p = float(gb.analysis_close.iloc[ib])
        pred = p * (1.0 / reff - 1.0 / refb)
        arg["anchor_only_prediction_pp"] = f6(100 * pred)
        arg["anchor_only_prediction_error_pp"] = f6(100 * (pred - tot))

    # ---------------------------------------------- E. 2x2: date set x anchor
    pooled = pd.concat([gb, gf], ignore_index=True).drop_duplicates("date").set_index("date")

    def m_on(dates, ref):
        return mrl(pooled.loc[sorted(dates), "analysis_close"], ref)

    two = dict(
        cells_pp={"B0_dates|old_ref": f6(100 * b0_m),
                  "B0_dates|new_ref": f6(100 * m_on(db, reff)),
                  "FIN_dates|old_ref": f6(100 * m_on(df_, refb)),
                  "FIN_dates|new_ref": f6(100 * fin_m)},
        total_pp=f6(100 * tot),
        support_first_pp=f6(100 * (m_on(df_, refb) - b0_m)),
        anchor_after_support_pp=f6(100 * (fin_m - m_on(df_, refb))),
        anchor_first_pp=f6(100 * (m_on(db, reff) - b0_m)),
        support_after_anchor_pp=f6(100 * (fin_m - m_on(db, reff))),
        interaction_pp=f6(100 * ((m_on(df_, refb) - b0_m) - (fin_m - m_on(db, reff)))),
        date_sets_nested=bool(db.issubset(df_) or df_.issubset(db)),
        anchor_changed=bool(abs(refb - reff) > 1e-12),
        anchor_ratio_new_over_old=(None if abs(refb) < 1e-12 else round(reff / refb, 10)),
    )
    two["ordering_matters"] = bool(abs(two["support_first_pp"] - two["anchor_first_pp"]) > 1e-9)
    two["both_orderings_close_exactly"] = bool(
        abs((two["support_first_pp"] + two["anchor_after_support_pp"]) - two["total_pp"]) < 1e-9
        and abs((two["anchor_first_pp"] + two["support_after_anchor_pp"]) - two["total_pp"]) < 1e-9)
    two["interpretation"] = (
        "both cells of the 2x2 are observed price series, so BOTH orderings are legitimate and "
        "they disagree; the difference is the interaction term, i.e. the decomposition is not "
        "unique and NOT IDENTIFIED as a causal split"
        if two["ordering_matters"] else
        "the 2x2 is additive here, so either ordering gives the same split")

    # ---------------------------------------------- F. truncation sensitivity
    trunc = None
    if pd.notna(bnd_f):
        grid = observed_path(px, eff_f, pd.NaT, True, True)
        curve = [dict(through_date=str(grid.date.iloc[k - 1].date()), n=k,
                      mrl_pct=100 * mrl(grid.analysis_close.iloc[:k], reff))
                 for k in range(1, len(grid) + 1)]
        curves[tic] = curve
        arg_date = gf.date.iloc[iff]
        at_b0_boundary = observed_path(px, eff_f, bnd_b, True, True)
        trunc = dict(
            n_sessions_in_corrected_window=int(len(grid)),
            mrl_at_b0_boundary_truncation_pct=f6(100 * mrl(at_b0_boundary.analysis_close, reff)),
            mrl_full_pct=f6(100 * fin_m),
            argmin_date=str(arg_date.date()),
            n_sessions_between_b0_boundary_and_argmin=int(((grid.date > bnd_b) &
                                                           (grid.date <= arg_date)).sum()),
            share_of_window_after_b0_boundary=f6(len(grid[grid.date > bnd_b]) / len(grid)),
            mrl_by_horizon_pct={f"mrl_{x}": f6(100 * mrl(gf.analysis_close.iloc[:x], reff))
                                for x in (2, 20, 40, 60, 100, 200, 381) if len(gf) >= x},
            delta_vs_b0_at_same_horizon_pp={f"delta_{x}": f6(100 * (mrl(gf.analysis_close.iloc[:x], reff) - b0_m))
                                            for x in (2, 20, 40, 60, 100, 200, 381) if len(gf) >= x},
        )

    # ---------------------------------------------- G. union-window spliced bound
    union = dict(n_union=int(len(db | df_)), n_shared=int(len(shared)),
                 calendars_disjoint=bool(len(shared) == 0),
                 union_at_old_ref_pct=None, union_at_new_ref_pct=None,
                 support_effect_at_old_ref_pp=None, anchor_effect_at_union_pp=None,
                 is_observed_series=False, note=None)
    if not shared:
        un = pd.concat([gb.assign(src="B0"), gf.assign(src="FIN")], ignore_index=True)
        un = un.sort_values("date").drop_duplicates("date")
        mo, mn = mrl(un.analysis_close, refb), mrl(un.analysis_close, reff)
        union.update(
            union_at_old_ref_pct=f6(100 * mo), union_at_new_ref_pct=f6(100 * mn),
            support_effect_at_old_ref_pp=f6(100 * (mo - b0_m)),
            anchor_effect_at_union_pp=f6(100 * (mn - mo)),
            note="no observation is common to both arms, so every cell of the 2x2 requires the "
                 "price series from a period that only ONE arm covers; the union is a spliced "
                 "series, not a realisable measurement. Arithmetic only; no causal reading.")

    # ---------------------------------------------- H. release cross-checks
    rcal = cs[(cs.ticker == tic) & (cs.underlying_event_id == ue) &
              (cs.design == "IDENTICAL_CALENDAR_INTERSECTION")].iloc[0]
    rpre = cs[(cs.ticker == tic) & (cs.underlying_event_id == ue) &
              (cs.design == "EQUAL_VALID_CLOCK_PREFIX")].iloc[0]

    rows.append(dict(
        case=tic, underlying_event_id=ue, b0_event_id=he, final_event_id=fe,
        root_replaced=bool(he != fe),
        b0_event_date=old.loc[he, "event_date"], fin_event_date=co.loc[fe, "event_date"],
        fin_timestamp=str(co.loc[fe, "event_timestamp"]),
        fin_timestamp_precision=str(co.loc[fe, "timestamp_precision"]),
        b0_effective_session=str(old.loc[he, "effective_session"]),
        fin_effective_session=str(co.loc[fe, "effective_session"]),
        b0_reference_date=str(old.loc[he, "reference_date"]),
        fin_reference_date=str(co.loc[fe, "reference_date"]),
        b0_reference=f6(refb), fin_reference=f6(reff), reference_change=f6(reff - refb),
        b0_n=b0_n, fin_n=fin_n, path_n_change=fin_n - b0_n,
        b0_mrl_pct=f6(100 * b0_m), fin_mrl_pct=f6(100 * fin_m), delta_pp=f6(100 * tot),
        b0_window=f"{gb.date.iloc[0].date()}..{gb.date.iloc[-1].date()}",
        fin_window=f"{gf.date.iloc[0].date()}..{gf.date.iloc[-1].date()}",
        shared_calendar_n=int(len(shared)),
        calendar=cal, prefix=pre, boundary=boundary, argmin=arg,
        two_by_two=two, truncation=trunc, union_window=union,
        release=dict(
            historical_mrl_pct=f6(100 * r.historical_mrl), final_mrl_pct=f6(100 * r.final_mrl),
            paired_delta_pp=f6(100 * r.paired_mrl_delta),
            calendar_n=int(rcal.common_n), calendar_supported=str(rcal.supported),
            calendar_delta_pp=f6(None if pd.isna(rcal.paired_common_mrl_delta) else 100 * rcal.paired_common_mrl_delta),
            prefix_n=int(rpre.common_n),
            prefix_delta_pp=f6(None if pd.isna(rpre.paired_common_mrl_delta) else 100 * rpre.paired_common_mrl_delta),
            decomposition_scope=r.decomposition_scope,
            reference_counterfactual_status=r.reference_counterfactual_status,
            reference_only_delta_pp=f6(None if pd.isna(r.reference_only_delta_on_final_path) else 100 * r.reference_only_delta_on_final_path),
            clock_only_delta_pp=f6(None if pd.isna(r.clock_only_delta_on_final_window) else 100 * r.clock_only_delta_on_final_window),
        ),
    ))

# ------------------------------------------------------------------ panel cross-checks
xl = {}

bts_px = prices[prices.security_id == "SEC-ca76e72f73f961c9c2c8c02b"]
raw_bts = bts_px[(bts_px.date > pd.Timestamp("2024-07-30")) & (bts_px.date < pd.Timestamp("2026-03-02"))]
g_bts = path_fin("V9EVT-c2aab3049732943a8cb84951")
xl["bts_path_derivation"] = dict(
    raw_sessions_in_window=int(len(raw_bts)),
    excluded_non_clock=int((~raw_bts.validity_class.isin(CLOCK)).sum()),
    excluded_classes={str(k): int(v) for k, v in
                      raw_bts.loc[~raw_bts.validity_class.isin(CLOCK), "validity_class"].value_counts().items()},
    corrected_path_n=int(len(g_bts)),
    arithmetic_consistent=bool(len(raw_bts) - int((~raw_bts.validity_class.isin(CLOCK)).sum()) == len(g_bts)),
    b0_path_n=int(len(path_b0("V9EVT-c2aab3049732943a8cb84951"))),
    b0_boundary="2024-08-02",
)


def reg_status(eid):
    if eid not in reg.index:
        return dict(event_id=eid, present_in_FINAL_EVENT_REGISTRY=False)
    x = reg.loc[eid]
    return dict(event_id=eid, present_in_FINAL_EVENT_REGISTRY=True,
                event_date=str(x.event_date), effective_session=str(x.effective_session),
                realization_status=str(x.realization_status), evidence_tier=str(x.evidence_tier),
                headline=str(x.headline)[:170])


xl["bts_boundary_events"] = dict(
    b0_truncating_event=reg_status("V9EVT-f3b6a0c089b315460bfdbeb4"),
    fin_boundary_event=reg_status("V9EVT-5f45fa1a661f2469d4dee7c3"),
)

sab_px = prices[prices.security_id == "SEC-a52e53bdfdd12692e0b09103"]
sab_g = path_fin("P2A32VN-a775f9347001b3244a121e76")
xl["sab_window_termination"] = dict(
    final_path_last_date=str(sab_g.date.iloc[-1].date()),
    security_panel_last_date=str(sab_px.date.max().date()),
    final_boundary=str(co.loc["P2A32VN-a775f9347001b3244a121e76", "boundary"] or "") or None,
    termination_is_administrative_horizon=bool(
        str(sab_g.date.iloc[-1].date()) == str(sab_px.date.max().date())),
)

sab_b = path_b0("P2A32VN-a61abfe124261467db09628b")
xl["sab_prefix_windows"] = dict(
    b0_full=f"{sab_b.date.iloc[0].date()}..{sab_b.date.iloc[-1].date()} (n={len(sab_b)})",
    fin_first33=f"{sab_g.date.iloc[0].date()}..{sab_g.date.iloc[32].date()} (n=33)",
    shared_dates_between_prefixes=int(len(set(sab_b.date) & set(sab_g.date.iloc[:33]))),
    gap_days_between_windows=int((sab_g.date.iloc[0] - sab_b.date.iloc[-1]).days),
    anchors=dict(b0=46.2, fin=45.54),
    prefix_is_pure_reanchoring_contrast=False,
    why="the two 33-observation windows occupy disjoint calendar intervals; the prefix contrast "
        "therefore changes dates, anchor, path length and market regime simultaneously",
)

mapi_px = prices[prices.security_id == "SEC-c7d9ea8c3c3df0c1bca61d0f"].sort_values("date").set_index("date")
j = {d: dict(close=float(mapi_px.loc[pd.Timestamp(d), "analysis_close"]),
             raw=float(mapi_px.loc[pd.Timestamp(d), "raw_close"]))
     for d in ["2026-05-07", "2026-05-08", "2026-05-11"]}
j["return_2026_05_08"] = j["2026-05-08"]["close"] / j["2026-05-07"]["close"] - 1
j["baseline_inflation_old_over_new"] = 1445.4276123046875 / 1286.4803466796875 - 1
xl["mapi_anchor_jump"] = {k: (f6(v) if isinstance(v, float) else v) for k, v in j.items()}

gf_m = path_fin("V9EVT-7101069da25c378455757116")
gb_m = path_b0("V9EVT-c0e50ce55ac1cfa5c3a64c8d")
xl["mapi_extra_observation"] = dict(
    extra_date="2026-05-11",
    extra_close=float(mapi_px.loc[pd.Timestamp("2026-05-11"), "analysis_close"]),
    final_arm_argmin=float(gf_m.analysis_close.min()),
    final_arm_argmin_date=str(gf_m.loc[gf_m.analysis_close.idxmin(), "date"].date()),
    extra_observation_is_argmin=bool(abs(float(mapi_px.loc[pd.Timestamp("2026-05-11"), "analysis_close"]) -
                                         float(gf_m.analysis_close.min())) < 1e-12),
    b0_arm_argmin=float(gb_m.analysis_close.min()),
    b0_arm_argmin_date=str(gb_m.loc[gb_m.analysis_close.idxmin(), "date"].date()),
    argmin_shift_from_dropping_extra=float(gf_m.analysis_close.min() - gb_m.analysis_close.min()),
)

gb_i = path_b0("V9EVT-8de720d108a3cd80045ec4e0")
gf_i = path_fin("E4PUB-d2a30a19c17dfd9345b9")
sh_i = sorted(set(gb_i.date) & set(gf_i.date))
xl["intp_support_geometry"] = dict(
    b0_dates_n=int(len(gb_i)), fin_dates_n=int(len(gf_i)),
    fin_dates=[str(d.date()) for d in gf_i.date],
    shared_dates=[str(pd.Timestamp(d).date()) for d in sh_i],
    final_support_equals_shared_set=bool(set(gf_i.date) == (set(gb_i.date) & set(gf_i.date))),
    b0_rows_dropped_by_calendar_restriction=int(len(gb_i) - len(sh_i)),
)

b0_on_shared_i = gb_i[gb_i.date.isin(sh_i)]
xl["intp_calendar_contrast_anatomy"] = dict(
    b0_full_mrl_pct=f6(100 * mrl(gb_i.analysis_close, H_REF_INTP)),
    b0_on_shared_dates_at_OLD_anchor_pct=f6(100 * mrl(b0_on_shared_i.analysis_close, H_REF_INTP)),
    fin_on_shared_dates_at_NEW_anchor_pct=f6(100 * mrl(gf_i.analysis_close, F_REF_INTP)),
    support_restriction_alone_pp=f6(100 * (mrl(b0_on_shared_i.analysis_close, H_REF_INTP) -
                                          mrl(gb_i.analysis_close, H_REF_INTP))),
    calendar_contrast_pp=f6(100 * (mrl(gf_i.analysis_close, F_REF_INTP) -
                                   mrl(b0_on_shared_i.analysis_close, H_REF_INTP))),
    anchor_plus_support_pp=f6(100 * (mrl(gf_i.analysis_close, F_REF_INTP) -
                                     mrl(gb_i.analysis_close, H_REF_INTP))),
    total_pp=f6(100 * (mrl(gf_i.analysis_close, F_REF_INTP) - mrl(gb_i.analysis_close, H_REF_INTP))),
    decomposition_note="both parts are computed on the FINAL arm's 5 dates, i.e. the calendar "
                       "contrast already conditions away 26 of the B0 arm's 31 observations, so "
                       "'support' is not a separable component of it",
)

bm = mc[(mc.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT") & (mc.membership == "MATCHED")].copy()
nz = bm.boundary_induced_mrl_delta.dropna()
nzmask = bm.boundary_induced_mrl_delta.abs() > 1e-9
xl["boundary_component_distribution"] = dict(
    matched_pairs=int(len(bm)), pairs_with_defined_component=int(len(nz)),
    pairs_with_exact_zero_component=int((~nzmask & bm.boundary_induced_mrl_delta.notna()).sum()),
    nonzero_pairs=int(nzmask.sum()),
    nonzero_tickers=sorted(set(bm.loc[nzmask, "ticker"])),
    mean_pp_over_defined=f6(100 * float(nz.mean())),
    sum_pp=f6(100 * float(nz.sum())),
    mean_pp_over_nonzero_only=f6(100 * float(bm.loc[nzmask, "boundary_induced_mrl_delta"].mean())) if nzmask.any() else None,
    note="all but one entry are exact zeros, so the reported 'average boundary component' is "
         "BTS divided by 17; it is not an average over a distribution of boundary effects",
)

payload = dict(
    environment=dict(pandas=pd.__version__, numpy=np.__version__,
                     pyarrow=__import__("pyarrow").__version__, scipy=__import__("scipy").__version__),
    release=str(REL), access="READ_ONLY",
    estimand="rel = analysis_close / reference - 1 ; mrl = min(rel) over the retained path",
    clock_classes=sorted(CLOCK),
    cases=rows, panel_cross_checks=xl,
)
(OUT / "contrast_recompute_raw.json").write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
pd.DataFrame(rows).to_csv(OUT / "contrast_recompute_table.csv", index=False, encoding="utf-8-sig")
pd.DataFrame(curves.get("BTS", [])).to_csv(OUT / "bts_truncation_curve.csv", index=False)

print(json.dumps(payload, indent=2, default=str))
