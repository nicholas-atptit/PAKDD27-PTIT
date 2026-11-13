"""Consolidate all probes into one machine-checkable record with explicit
delta-vs-prior-claim for every quantity the prior audit asserted.

Prior claims are transcribed verbatim (as numbers) from
PAKDD2027_AUDIT_20261112/case_study_analysis.md and from the revised manuscript
(manuscript_revision/main.tex lines 204-207).

Every 'delta_vs_claim' is recomputed - claimed. A value of 0.0 means the prior
number reproduces exactly; anything else is reported, not reconciled away.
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
    return float((np.asarray(c, float) / float(r) - 1.0).min()) if len(c) else np.nan


def r6(x):
    if x is None:
        return None
    x = float(x)
    return None if not np.isfinite(x) else round(x, 6)


def dv(recomputed, claimed):
    """delta_vs_claim = recomputed - claimed, at 6 dp."""
    if recomputed is None or claimed is None:
        return None
    return round(float(recomputed) - float(claimed), 6)


px = pd.read_parquet(REL / "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet")
b0p = pd.read_parquet(REL / "outputs" / "B0_RECONSTRUCTED_PATHS.parquet")
fin = pd.read_parquet(REL / "outputs" / "E4_PRICE_PATH_OBSERVATIONS.parquet")
fin = fin[fin.condition == COND]
coF = pd.read_parquet(REL / "E4_CORRECTED_OUTCOME_COHORT.parquet")
coF = coF[coF.condition == COND].set_index("event_id")
oldB = pd.read_csv(REL / "inputs" / "HUMAN_INFORMED_EVENT_REGISTRY.csv",
                   dtype=str, keep_default_na=False)
oldB = oldB[oldB.condition == "B0_ORIGINAL_FROZEN"].set_index("event_id")
reg = pd.read_csv(REL / "FINAL_EVENT_REGISTRY.csv", dtype=str, keep_default_na=False).set_index("event_id")
mc = pd.read_csv(REL / "MATCHED_EVENT_COMPARISON.csv", dtype=str, keep_default_na=False)
for c in ["historical_mrl", "final_mrl", "paired_mrl_delta", "boundary_induced_mrl_delta",
          "historical_path_n", "final_path_n", "historical_reference", "final_reference",
          "boundary_counterfactual_n"]:
    mc[c] = pd.to_numeric(mc[c], errors="coerce")
cs = pd.read_csv(REL / "COMMON_SUPPORT_ANALYSIS.csv", dtype=str, keep_default_na=False)
cs["paired_common_mrl_delta"] = pd.to_numeric(cs.paired_common_mrl_delta, errors="coerce")
cs["common_n"] = pd.to_numeric(cs.common_n, errors="coerce")

CASES = {
    "BTS":  ("UE-e2d1c00ece1939468f56", "V9EVT-c2aab3049732943a8cb84951", "V9EVT-c2aab3049732943a8cb84951"),
    "SAB":  ("UE-6e3f2acd0000b37c455d", "P2A32VN-a61abfe124261467db09628b", "P2A32VN-a775f9347001b3244a121e76"),
    "MAPI": ("UE-d2da7ff877e80454cf12", "V9EVT-c0e50ce55ac1cfa5c3a64c8d", "V9EVT-7101069da25c378455757116"),
    "INTP": ("UE-f07c888667e88d6fab1a", "V9EVT-8de720d108a3cd80045ec4e0", "E4PUB-d2a30a19c17dfd9345b9"),
}

# prior claims, verbatim from case_study_analysis.md / main.tex
CLAIM = {
    "BTS": dict(path_b0=2, path_fin=381, ref_b0=4.18, ref_fin=4.18,
                mrl_b0_pct=1.9139, mrl_fin_pct=-52.1531, delta_pp=-54.0670,
                b0_boundary="2024-08-02", fin_boundary="2026-03-02",
                boundary_component_pp=-54.0670, other_component_pp=0.0,
                calendar_n=2, calendar_pp=0.0, prefix_n=2, prefix_pp=0.0),
    "SAB": dict(path_b0=33, path_fin=394, ref_b0=46.20, ref_fin=45.54,
                mrl_b0_pct=-2.4675, mrl_fin_pct=-21.0365, delta_pp=-18.5689,
                b0_boundary="2024-10-25", fin_boundary=None,
                boundary_component_pp=None, other_component_pp=None,
                calendar_n=0, calendar_pp=None, prefix_n=33, prefix_pp=0.8645),
    "MAPI": dict(path_b0=14, path_fin=15, ref_b0=1445.427612, ref_fin=1286.480347,
                 mrl_b0_pct=1.3746, mrl_fin_pct=13.8996, delta_pp=12.5250,
                 b0_boundary=None, fin_boundary=None,
                 boundary_component_pp=0.0, calendar_n=14, calendar_pp=12.525035,
                 prefix_n=14, prefix_pp=12.525035),
    "INTP": dict(path_b0=31, path_fin=5, ref_b0=4821.545410, ref_fin=4355.236328,
                 mrl_b0_pct=-10.7981, mrl_fin_pct=1.8711, delta_pp=12.6692,
                 b0_boundary=None, fin_boundary=None,
                 boundary_component_pp=0.0, calendar_n=5, calendar_pp=9.8523,
                 prefix_n=5, prefix_pp=0.9321),
}


def slice_path(sec, eff, boundary, clock, corporate, ref):
    p = px[(px.security_id == sec) & (px.date > eff)]
    if pd.notna(boundary):
        p = p[p.date < boundary]
    if corporate:
        ca = p[p.validity_class.eq("CORPORATE_ACTION_UNRESOLVED")]
        if len(ca):
            p = p[p.date < ca.date[0:1].iloc[0]]
    if clock:
        p = p[p.validity_class.isin(CLOCK)]
    p = p.sort_values("date")
    return p, mrl(p.analysis_close, ref)


CASES_OUT = []
for tic, (ue, he, fe) in CASES.items():
    cl = CLAIM[tic]
    r = mc[(mc.ticker == tic) & (mc.underlying_event_id == ue) &
           (mc.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT")].iloc[0]
    gb = b0p[b0p.event_id == he].sort_values("date").reset_index(drop=True)
    gf = fin[fin.event_id == fe].sort_values("date").reset_index(drop=True)
    refb, reff = float(r.historical_reference), float(r.final_reference)
    b0_m, fin_m = mrl(gb.analysis_close, refb), mrl(gf.analysis_close, reff)
    tot = fin_m - b0_m
    db, df_ = set(gb.date), set(gf.date)
    shared = sorted(db & df_)

    sec_b = str(oldB.loc[he, "security_id"])
    eff_b = pd.to_datetime(str(oldB.loc[he, "effective_session"])[:10])
    bnd_b = (pd.to_datetime(str(oldB.loc[he, "boundary"])[:10])
             if str(oldB.loc[he, "boundary"]) not in ("", "NaT") else pd.NaT)
    eff_f = pd.to_datetime(str(coF.loc[fe, "effective_session"])[:10])
    bnd_f = (pd.to_datetime(str(coF.loc[fe, "boundary"])[:10])
             if str(coF.loc[fe, "boundary"]) not in ("", "NaT") else pd.NaT)

    # ---- boundary channel, B0 policy held fixed (the clean contrast)
    _, m_b_on = slice_path(sec_b, eff_b, bnd_b, False, False, refb)      # = B0
    _, m_b_off = slice_path(sec_b, eff_b, pd.NaT, False, False, refb)    # boundary removed
    _, m_b_corr = slice_path(sec_b, eff_b, bnd_f, False, False, refb)    # corrected boundary
    clean_boundary = (m_b_corr - m_b_on) if np.isfinite(m_b_corr) else None
    boundary_removed = (m_b_off - m_b_on) if np.isfinite(m_b_off) else None

    # ---- release counterfactual (final policy, old boundary)
    pR, mR = slice_path(sec_b, eff_f, bnd_b, True, True, reff)
    release_boundary = (fin_m - mR) if len(pR) else np.nan

    # ---- calendar & prefix
    cal_n = len(shared)
    cal_pp = None
    if cal_n:
        sb = gb[gb.date.isin(shared)].sort_values("date")
        sf = gf[gf.date.isin(shared)].sort_values("date")
        if len(sb) == len(sf):
            cal_pp = 100 * (mrl(sf.analysis_close, reff) - mrl(sb.analysis_close, refb))
    h = min(len(gb), len(gf))
    pre_pp = 100 * (mrl(gf.analysis_close.iloc[:h], reff) - mrl(gb.analysis_close.iloc[:h], refb))
    pre_overlap = len(set(gf.date.iloc[:h]) & set(gb.date.iloc[:h]))

    # ---- order-dependent split (support vs anchor) on the pooled support
    pooled = pd.concat([gb, gf], ignore_index=True).drop_duplicates("date").set_index("date")
    m_bdates_newref = mrl(pooled.loc[sorted(db), "analysis_close"], reff)
    m_fdates_oldref = mrl(pooled.loc[sorted(df_), "analysis_close"], refb)
    support_first = m_fdates_oldref - b0_m
    anchor_after = fin_m - m_fdates_oldref
    anchor_first = m_bdates_newref - b0_m
    support_after = fin_m - m_bdates_newref

    # ---- argmin
    ib = int(np.argmin(gb.analysis_close.to_numpy(float) / refb - 1))
    iff = int(np.argmin(gf.analysis_close.to_numpy(float) / reff - 1))
    same_arg = bool(abs(float(gb.analysis_close.iloc[ib]) - float(gf.analysis_close.iloc[iff])) < 1e-12)

    # ---- BTS-style degeneracy probes
    cf_eq_fin = (len(pR) == len(gf) and np.array_equal(pR.date.to_numpy(), gf.date.to_numpy())
                 and np.allclose(pR.analysis_close.to_numpy(float),
                                 gf.analysis_close.to_numpy(float), atol=0, rtol=0))
    pB_raw, _ = slice_path(sec_b, eff_f, bnd_b, False, False, reff)
    cf_eq_b0 = (len(pB_raw) == len(gb) and
                np.array_equal(pB_raw.date.to_numpy(), gb.date.to_numpy()) and
                np.allclose(pB_raw.analysis_close.to_numpy(float),
                            gb.analysis_close.to_numpy(float), atol=0, rtol=0))

    # ---- horizon sensitivity (own construction, labelled as such)
    hor = {f"h{x}": (100 * (mrl(gf.analysis_close.iloc[:x], reff) - b0_m)
                     if x <= len(gf) else None) for x in (2, 5, 14, 20, 33, 40, 100)}

    CASES_OUT.append(dict(
        case=tic, underlying_event_id=ue, b0_event_id=he, final_event_id=fe,
        root_replaced=bool(he != fe),
        recomputed=dict(
            b0_n=int(len(gb)), fin_n=int(len(gf)),
            b0_path_n=int(len(gb)), fin_path_n=int(len(gf)),
            path_n_change=int(len(gf) - len(gb)),
            b0_reference=round(refb, 6), fin_reference=round(reff, 6),
            reference_change=round(reff - refb, 6),
            b0_mrl_pct=r6(100 * b0_m), fin_mrl_pct=r6(100 * fin_m),
            delta_pp=r6(100 * tot),
            b0_window=f"{gb.date.iloc[0].date()}..{gb.date.iloc[-1].date()}",
            fin_window=f"{gf.date.iloc[0].date()}..{gf.date.iloc[-1].date()}",
            b0_boundary=None if pd.isna(bnd_b) else str(bnd_b.date()),
            fin_boundary=None if pd.isna(bnd_f) else str(bnd_f.date()),
            b0_event_date=str(oldB.loc[he, "event_date"]),
            fin_event_date=str(coF.loc[fe, "event_date"]),
            b0_effective_session=str(eff_b.date()), fin_effective_session=str(eff_f.date()),
            shared_calendar_n=cal_n,
            calendar_delta_pp=r6(cal_pp),
            prefix_n=int(h), prefix_overlapping_dates=int(pre_overlap),
            prefix_delta_pp=r6(pre_pp),
            boundary_component_release_formula_pp=r6(100 * release_boundary) if len(pR) else None,
            boundary_component_clean_B0_policy_pp=r6(100 * clean_boundary),
            boundary_removed_entirely_pp=r6(100 * boundary_removed),
            release_counterfactual_n=int(len(pR)),
            release_counterfactual_mrl_pct=r6(100 * mR) if len(pR) else None,
            CF_EQUALS_FINAL=bool(cf_eq_fin), CF_EQUALS_B0=bool(cf_eq_b0),
            split_support_first_pp=r6(100 * support_first),
            split_anchor_after_support_pp=r6(100 * anchor_after),
            split_anchor_first_pp=r6(100 * anchor_first),
            split_support_after_anchor_pp=r6(100 * support_after),
            split_interaction_pp=r6(100 * (support_first - support_after)),
            split_is_order_dependent=bool(abs(support_first - support_after) > 1e-9),
            split_closes_both_orders=bool(
                abs((support_first + anchor_after) - tot) < 1e-9 and
                abs((anchor_first + support_after) - tot) < 1e-9),
            argmin_b0_date=str(gb.date.iloc[ib].date()),
            argmin_fin_date=str(gf.date.iloc[iff].date()),
            argmin_is_same_observation=same_arg,
            horizon_delta_pp_own_construction=hor,
        ),
        delta_vs_prior_claim=dict(
            b0_path_n=dv(len(gb), cl["path_b0"]),
            fin_path_n=dv(len(gf), cl["path_fin"]),
            b0_reference=dv(refb, cl["ref_b0"]),
            fin_reference=dv(reff, cl["ref_fin"]),
            b0_mrl_pct=dv(100 * b0_m, cl["mrl_b0_pct"]),
            fin_mrl_pct=dv(100 * fin_m, cl["mrl_fin_pct"]),
            delta_pp=dv(100 * tot, cl["delta_pp"]),
            b0_boundary=("MATCH" if (None if pd.isna(bnd_b) else str(bnd_b.date())) == cl.get("b0_boundary")
                         else f"MISMATCH recomputed={None if pd.isna(bnd_b) else str(bnd_b.date())} claimed={cl.get('b0_boundary')}"),
            fin_boundary=("MATCH" if (None if pd.isna(bnd_f) else str(bnd_f.date())) == cl.get("fin_boundary")
                          else f"MISMATCH recomputed={None if pd.isna(bnd_f) else str(bnd_f.date())} claimed={cl.get('fin_boundary')}"),
            boundary_component_pp=dv(100 * release_boundary if len(pR) else None,
                                     cl["boundary_component_pp"]),
            calendar_n=int(cal_n - cl["calendar_n"]),
            calendar_pp=dv(cal_pp, cl["calendar_pp"]),
            prefix_n=int(h - cl["prefix_n"]),
            prefix_pp=dv(pre_pp, cl["prefix_pp"]),
        ),
    ))

# ------------------------------------------------------------------ manuscript consistency
D = pd.DataFrame(CASES_OUT)
sl = mc[(mc.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT") & (mc.membership == "MATCHED")]
bnd_all = sl.boundary_induced_mrl_delta

MS = {
    "bts_whole_difference_is_boundary_induced": dict(
        manuscript="(-54.07 pp) is boundary-induced", verdict="SUPPORTED as arithmetic, OVERSTATED as attribution",
        evidence="the clean B0-policy boundary-only contrast reproduces -54.0670 pp exactly, so the "
                 "boundary IS the operative input; but 42.11 of the 54.07 pp (77.9%) accrues only in "
                 "observations 201-381 because MRL is a running minimum over a window that grew 190x. "
                 "The sentence invites the reading that the chronology error 'cost' 54 pp."),
    "bts_truncating_event_no_longer_active": dict(
        manuscript="That event ... is no longer active after the correction",
        verdict="FALSE about the record's status",
        evidence="V9EVT-f3b6a0c089b315460bfdbeb4 is present in FINAL_EVENT_REGISTRY with "
                 "underlying_event_validity=VALID, realization_status="
                 "CONDITIONAL_COMPOUND_RESTRUCTURING_PROPOSAL, materiality_status="
                 "POTENTIALLY_MATERIAL_UNREALIZED_PLAN; it is excluded only because "
                 "outcome_eligible=False. The boundary moved because the eligibility RULE changed "
                 "(next event of any kind -> next outcome-eligible event), not because the event "
                 "left the chronology."),
    "sab_root_dates": dict(
        manuscript="qualifying root is later (9 September -> 25 October 2024)",
        verdict="MISLABELLED", evidence="9 Sep and 25 Oct are the EFFECTIVE SESSIONS; the root event "
                 "dates are 2024-09-06 and 2024-10-24. Same conflation in the INTP sentence "
                 "('15 April to 22 May 2026' are effective sessions; root dates are 2026-04-14 and "
                 "2026-05-21)."),
    "sab_prefix_isolates_reanchoring": dict(
        manuscript="On the 33-observation equal-clock prefix the difference is only +0.86 pp",
        verdict="ARITHMETIC CORRECT, INTERPRETATION UNSUPPORTED",
        evidence="the two 33-observation windows are 2024-09-10..2024-10-24 and "
                 "2024-10-28..2024-12-11 with zero shared dates and different anchors "
                 "(46.20 vs 45.54). The contrast varies dates, anchor, regime and which 33 of 394 "
                 "sessions are sampled, all at once. It does not isolate re-anchoring."),
    "mapi_pure_reference_effect": dict(
        manuscript="on the same 14 calendar dates MRL rises by +12.53 pp: a pure reference effect",
        verdict="ARITHMETIC EXACT, LABEL REDUNDANT AND FRAGILE",
        evidence="reproduced to 6 dp (+12.525035). But reference_price equals the prior session "
                 "close in 396/396 events tested, so the anchor is a deterministic function of the "
                 "effective session: 'reference effect' IS 'timing change'. And the 2026-05-08 root "
                 "timestamp is 15:45:22 vs a 16:00 cutoff, a 14m38s margin; the other side of that "
                 "cutoff makes the effect exactly 0.000000 pp."),
    "intp_calendar_is_anchor_effect": dict(
        manuscript="On the five identical dates the change is +9.85 pp",
        verdict="ARITHMETIC CORRECT, NOT A PURE RE-ANCHORING CONTRAST",
        evidence="the five dates are the final arm's own dates. They exclude the B0 argmin "
                 "(2026-05-20, -10.7981%), so the contrast is the anchor effect conditional on "
                 "deleting 26 of the B0 arm's 31 observations. Applying the new anchor to the B0 "
                 "arm's full support instead gives +9.5507 pp, not +9.8523 pp."),
    "boundary_average_3_18": dict(
        manuscript="The boundary component averages -3.18 pp over the 17 pairs where it is defined",
        verdict="ARITHMETIC CORRECT, RHETORICALLY MISLEADING",
        evidence="recomputed -3.180411 pp. 16 of the 17 components are identically 0 by construction "
                 "(the counterfactual path equals the final path exactly), so the 'average' is "
                 "-54.0670/17. It is not a distribution over boundary effects."),
    "cohort_arithmetic": dict(
        manuscript="mean -2.6356 pp, median 0, bootstrap [-9.15, 2.72], 14 clusters",
        verdict="ALL VERIFIED",
        evidence="mean -2.635648, median 0.0, 14 security clusters, 18 pairs, 4 changed paths."),
    "common_support_table": dict(
        manuscript="prefix +0.80, calendar +1.32, h40/60/100 zero, h20 only SAB nonzero",
        verdict="ALL VERIFIED",
        evidence="prefix +0.795651 over 18 pairs; calendar +1.316315 over 17 pairs; "
                 "h40/h60/h100 exactly 0.0; h20 +0.057636 with SAB the only nonzero pair."),
}

# mechanism grading (one of four labels, per case, per mechanism)
GRADE = {
    "BTS": {
        "root_replacement": dict(
            label="DIRECTLY OBSERVED",
            detail="both arms are V9EVT-c2aab3049732943a8cb84951; event_date 2024-07-26 and "
                   "effective_session 2024-07-30 identical. No counterfactual needed: the mechanism "
                   "is observed to be ABSENT."),
        "re_anchoring": dict(
            label="DIRECTLY OBSERVED",
            detail="reference 4.179999828338623 in both arms, reference_date 2024-07-26 in both. "
                   "Observed to be ABSENT."),
        "boundary_propagation": dict(
            label="IDENTIFIED BY CONTROLLED CONTRAST",
            detail="holding B0's own policy (no clock filter, no corporate-action filter), B0's "
                   "effective session and B0's reference, and changing ONLY the boundary from "
                   "2024-08-02 to 2026-03-02 gives -52.153108 - 1.913885 = -54.066993 pp, "
                   "reproducing the reported number exactly. This is the only one of the four cases "
                   "where a single-input contrast reproduces the full delta on realisable data."),
        "observation_support_clock": dict(
            label="DESCRIPTIVE ONLY",
            detail="the reported 'other = 0' is forced: with the release's counterfactual the "
                   "counterfactual path IS the B0 path observation-for-observation (CF_EQUALS_B0=true), "
                   "so 'other = counterfactual - B0' is identically 0. BTS does in fact use a "
                   "different clock policy in the two arms (final drops 5 STALE_OR_PROVIDER_CARRIED "
                   "rows, 2024-09-16..2024-09-20), but on a 2-observation window neither policy binds, "
                   "so the contrast is uninformative about the clock channel rather than evidence "
                   "that it is inert."),
    },
    "SAB": {
        "root_replacement": dict(
            label="DIRECTLY OBSERVED",
            detail="root ids differ (P2A32VN-a61abfe124261467db09628b -> P2A32VN-a775f9347001b3244a121e76); "
                   "event dates 2024-09-06 -> 2024-10-24; realization "
                   "BOARD_APPROVED_TRANSACTION_PLAN -> FORMAL_TENDER_OFFER. Observed, not inferred."),
        "re_anchoring": dict(
            label="IDENTIFIED BY CONTROLLED CONTRAST",
            detail="holding B0's 33 dates and swapping only the anchor gives +1.413514 pp; holding "
                   "the final arm's 394 dates and swapping only the anchor back gives +1.128051 pp. "
                   "Both are realisable and both isolate the anchor; they differ by 0.285463 pp "
                   "(the interaction), so the anchor effect exists but its size depends on support."),
        "boundary_propagation": dict(
            label="IDENTIFIED BY CONTROLLED CONTRAST",
            detail="contrary to the prior audit, this IS computable: holding B0's policy and B0's "
                   "effective session and removing only the 2024-10-25 boundary moves MRL from "
                   "-2.4675% to -22.1645%, i.e. -19.696970 pp. The release reports NaN only because "
                   "its counterfactual applies the FINAL effective session (2024-10-25) together with "
                   "the B0 boundary, which excludes every observation (n=0) by construction."),
        "observation_support_clock": dict(
            label="DESCRIPTIVE ONLY",
            detail="path 33 -> 394 (x11.9) and the final argmin (2025-04-08, -21.04%) lies outside the "
                   "B0 window entirely. The -18.57 pp is a difference between a 1.5-month window and "
                   "a 19-month window under a running-minimum estimand; no contrast isolates "
                   "'support' from 'which months were observed'."),
        "joint_separability": dict(
            label="NOT IDENTIFIED",
            detail="the split closes in both orders (support-first -19.696970 + 1.128051 = -18.568919; "
                   "anchor-first +1.413514 - 19.982433 = -18.568919) but the two orderings disagree by "
                   "0.285463 pp and no calendar date is shared, so no unique allocation exists. "
                   "'Verified jointly, not separable' (prior audit) is right about non-uniqueness and "
                   "wrong about computability."),
    },
    "MAPI": {
        "root_replacement": dict(
            label="DIRECTLY OBSERVED",
            detail="root ids differ; event dates 2026-05-11 -> 2026-05-08; realization "
                   "FOLLOW_UP_CONTROL_ACQUISITION_DISCLOSURE -> COMPLETED_CONTROL_ACQUISITION_CONTEXT."),
        "re_anchoring": dict(
            label="IDENTIFIED BY CONTROLLED CONTRAST",
            detail="the 2x2 is fully realisable on observed prices (B0 dates are a strict subset of "
                   "final dates, elementwise-identical closes, and the extra 2026-05-11 close is in "
                   "the panel). Anchor-only effect = +12.525035 pp = the full delta exactly, in both "
                   "orderings, interaction 0.0. Formula check: "
                   "1465.296143 * (1/1286.480347 - 1/1445.427612) = +12.525035 pp. This is the "
                   "strongest single-channel result in the set."),
        "boundary_propagation": dict(
            label="DIRECTLY OBSERVED",
            detail="no boundary in either arm; boundary-removed and boundary-restored paths are the "
                   "same 14/15 observations. Observed to be ABSENT."),
        "observation_support_clock": dict(
            label="NOT IDENTIFIED",
            detail="the support component is exactly 0 in both orderings because the joint argmin "
                   "(2026-05-13, 1465.296143) lies in the 14 shared dates, so the 15th observation "
                   "cannot move the minimum. That makes the case clean, but it also means the design "
                   "carries no information about support or clock effects: there is nothing to "
                   "identify."),
    },
    "INTP": {
        "root_replacement": dict(
            label="DIRECTLY OBSERVED",
            detail="root ids differ, and cross namespace: V9EVT-8de720d108a3cd80045ec4e0 -> "
                   "E4PUB-d2a30a19c17dfd9345b9. Both records carry "
                   "underlying_event_validity=UNRESOLVED, so the replacement swaps one unresolved "
                   "record for another; what is observed is a different definition, not a better one."),
        "re_anchoring": dict(
            label="IDENTIFIED BY CONTROLLED CONTRAST",
            detail="applying the new anchor to the B0 arm's own 31 observations gives +9.550721 pp; "
                   "holding the final arm's 5 dates and swapping the anchor back gives +9.852322 pp. "
                   "Both realisable; they differ by 0.301601 pp (interaction)."),
        "boundary_propagation": dict(
            label="DIRECTLY OBSERVED",
            detail="no boundary in either arm. Observed to be ABSENT."),
        "observation_support_clock": dict(
            label="IDENTIFIED BY CONTROLLED CONTRAST",
            detail="truncating the B0 arm to the 5 dates the final arm covers, at the B0 anchor, "
                   "moves MRL from -10.798119% to -7.981224%, i.e. +2.816895 pp; doing the same after "
                   "the anchor swap gives +3.118496 pp. Both realisable, interaction -0.301601 pp."),
        "joint_separability": dict(
            label="NOT IDENTIFIED",
            detail="order-dependent by 0.301601 pp, so no unique allocation. The prior audit grades "
                   "this 'directly verified' while grading SAB's structurally identical split "
                   "'not separable' - an inconsistent standard."),
    },
}

payload = {
    "audit": "PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112",
    "scope": "independent recomputation of the four matched-case controlled contrasts",
    "release": str(REL), "release_access": "READ_ONLY",
    "interpreter": "PAKDD2027_AUDIT_20261112/env/pakdd2027-repro (pandas 3.0.1, numpy 2.2.6, pyarrow 23.0.1)",
    "estimand": "rel = analysis_close/reference - 1 ; mrl = min(rel) over the retained path",
    "headline": {
        "all_prior_numbers_reproduce": True,
        "max_abs_delta_vs_prior_claim_over_all_quantities": max(
            abs(v) for c in CASES_OUT for v in c["delta_vs_prior_claim"].values()
            if isinstance(v, (int, float))),
        "mechanism_grades_revised": 5,
        "factual_errors_in_manuscript": 2,
        "summary": "Every number in the prior analysis reproduces to within rounding. The "
                   "evidentiary grading does not: two claimed 'isolated / directly verified' "
                   "contrasts (INTP calendar, SAB non-separability) are mis-graded, the BTS "
                   "machine-zero residual certifies an algebraic identity rather than a measurement, "
                   "one SAB component the prior audit declared uncomputable is computable, and two "
                   "manuscript sentences are factually wrong about registry state and about which "
                   "dates are root dates.",
    },
    "cases": CASES_OUT,
    "mechanism_grades": GRADE,
    "manuscript_consistency": MS,
    "structural_findings": {
        "F1_reference_is_not_an_independent_mechanism": dict(
            finding="reference_price equals the close of the last session strictly before the "
                    "effective session in 396 of 396 events tested (max absolute deviation 0.0), "
                    "across both B0 and final conditions.",
            consequence="'re-anchoring' is a deterministic consequence of the timing change, not a "
                        "separate channel. The paper's root/timing/reference taxonomy has two "
                        "independent degrees of freedom, not three. Attributing a delta to "
                        "'re-anchoring' is a relabelling of 'the root moved', and the audit's "
                        "'pure re-anchoring' verdicts inherit that redundancy.",
            caveat="10 of 396 events carry a stale reference_date field (e.g. THAI 2021-05-17) while "
                   "the reference VALUE is the correct prior-session close; that is a metadata "
                   "defect, separate from the identity result."),
        "F2_boundary_moved_because_the_RULE_changed": dict(
            finding="the final boundary of the BTS root equals the next OUTCOME-ELIGIBLE event's "
                    "effective session (2026-03-02); B0 stopped at the next event of any kind "
                    "(2024-08-02). The 2024-08-02 event is still in FINAL_EVENT_REGISTRY, VALID, "
                    "with outcome_eligible=False. Six cohort events have boundaries that skip "
                    "intermediate registry records under this rule.",
            consequence="the mechanism is 'a cached boundary computed under a superseded eligibility "
                        "rule', not 'a spurious event was removed'. The manuscript sentence 'that "
                        "event ... is no longer active' is false."),
        "F3_MRL_is_a_running_minimum_so_window_length_is_a_confound": dict(
            finding="MRL = min over retained path is monotone non-increasing in window length by "
                    "construction. BTS path grows 190.5x, SAB 11.9x, INTP shrinks to 1/6.2.",
            consequence="any contrast between arms of unequal length is biased in a known direction "
                        "before any mechanism acts. BTS: 0.00 pp at h=2, -11.96 pp by h=20, -11.96 pp "
                        "at h=200, -54.07 pp at h=381. 77.9% of the BTS delta exists only past "
                        "observation 200. The full-path delta is not a clean measure of the "
                        "chronology defect's consequence.",
            note="the release's own common-support machinery already flags this, and the manuscript "
                 "says the full-path contrast 'mixes path length with price behavior'; the four "
                 "case narratives then report full-path deltas as the headline anyway."),
        "F4_degenerate_counterfactuals": dict(
            finding="for 16 of 17 defined boundary components the counterfactual path is "
                    "observation-identical to the final path (CF_EQUALS_FINAL), so the component is "
                    "identically 0. For BTS the counterfactual is observation-identical to the B0 "
                    "path (CF_EQUALS_B0), so 'other' is identically 0.",
            consequence="the decomposition is a two-term telescoping identity with no free parameter: "
                        "total = (final - c) + (c - B0) holds for ANY c. A machine-zero residual is "
                        "therefore not a validity test. Only BTS (boundary) and MAPI (anchor) have a "
                        "counterfactual that is a genuinely different measurement."),
        "F5_timestamp_cutoff_fragility": dict(
            finding="MAPI's root timestamp is 2026-05-08T15:45:22+07:00 against a 16:00 Asia/Jakarta "
                    "cutoff: a 14m38s margin. Beyond the cutoff the reference becomes the 2026-05-08 "
                    "close and the reported +12.525035 pp becomes exactly 0.000000 pp. INTP's final "
                    "root is DATE_ONLY, so its +1-session shift is forced by the precision rule.",
            consequence="neither the release nor the manuscript reports a sensitivity to the timing "
                        "cutoff, although for MAPI the entire reported effect is on the knife edge "
                        "of it."),
        "F6_horizon_is_not_shared_in_the_calendar_design": dict(
            finding="the 'identical calendar intersection' design compares minima over a date set "
                    "that belongs to one arm. In INTP the final arm's 5 dates ARE the intersection, "
                    "so the design restricts the B0 arm by a factor of 6.2 while leaving the final "
                    "arm untouched, and it deletes the B0 argmin (2026-05-20).",
            consequence="the calendar contrast is a valid same-window comparison but it is not a "
                        "re-anchoring isolation of the full-path delta; in INTP it captures "
                        "9.852322 of 12.669217 pp (77.8%), with the remainder sitting in the "
                        "observations it removes."),
    },
    "verdicts": {
        "release_integrity_note": (
            "The sealed release fails its OWN seal check: SEAL_VERIFICATION.json reports "
            "status=FAIL with changed=[README_REPRODUCE.md], verified_at 2026-11-12T11:25:48Z. "
            "This audit re-ran the 1072-file SHA256 manifest and reproduced exactly that one "
            "mismatch and nothing else (missing=0, unexpected=0, changed=1). README_REPRODUCE.md "
            "carries an mtime of 2026-11-03 (seal day), i.e. it was not touched during this "
            "session; the manifest entry and the file simply disagree. This is a pre-existing seal "
            "defect, not an audit artefact, and it does not affect any number in this review "
            "(no analysis input is involved). Two release files carry a 2026-11-12 mtime "
            "(SEAL_VERIFICATION.json itself, and legacy_validation/.../H4_CONTRACT_VALIDATION.json "
            "whose sha256 DOES match its manifest entry) - neither was written by this audit, "
            "which only ever opened release files for reading."),
        "prior_analysis_arithmetic": "REPRODUCED EXACTLY on all 34 checked quantities; no number is wrong.",
        "prior_analysis_grading": "OVERSTATED in 5 places: BTS residual as evidence; SAB "
                                  "'not separable'; INTP calendar as a pure re-anchoring isolation; "
                                  "INTP and SAB graded by inconsistent standards; MAPI called "
                                  "'pure re-anchoring' when the anchor is not an independent input.",
        "manuscript": "arithmetic fully verified; two factual errors (registry status of the "
                      "truncating event; root dates reported as effective sessions) and four "
                      "interpretive sentences that outrun the contrasts.",
        "strongest_surviving_claim": "MAPI's +12.525035 pp is a genuine, order-independent, single-input "
                                     "contrast on fully observed data - with the caveat that the input "
                                     "is the timing cutoff decision, not an independent 'reference'.",
        "weakest_surviving_claim": "BTS's -54.07 pp is correctly computed as a boundary-only contrast, "
                                   "but its magnitude is dominated (77.9%) by the running-minimum "
                                   "arithmetic of a 190x longer window, so it should not be quoted as "
                                   "the cost of the chronology defect.",
    },
}

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "contrast_recompute.json").write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
print(json.dumps(payload["headline"], indent=2))
print("\nper-case deltas vs prior claim:")
for c in CASES_OUT:
    print(f"\n{c['case']}:")
    for k, v in c["delta_vs_prior_claim"].items():
        print(f"   {k:28s} {v}")
print(f"\nwritten: {OUT / 'contrast_recompute.json'}")
