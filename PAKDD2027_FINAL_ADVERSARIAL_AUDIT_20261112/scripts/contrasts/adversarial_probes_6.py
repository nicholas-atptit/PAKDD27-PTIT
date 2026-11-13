"""Probe set 6: clean single-channel counterfactuals.

The release's boundary counterfactual holds the FINAL policy and swaps only the boundary.
That mixes policy channels. Here I build the opposite counterfactual, which is the one that
isolates the boundary channel: hold B0's own policy (no clock filter, no corporate-action
filter, B0 reference, B0 effective session) and vary ONLY the boundary.

  CF-B  : B0 policy, boundary REMOVED (extends to the end of the admissible window)
  CF-B' : B0 policy, boundary = the corrected boundary

If CF-B reproduces the reported "boundary component", the mechanism is real. If it does not,
the reported number is an artefact of the policy swap that the release's counterfactual
smuggles in.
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


def f6(x):
    if x is None:
        return None
    x = float(x)
    return None if not np.isfinite(x) else round(x, 6)


px = pd.read_parquet(REL / "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet")
b0 = pd.read_parquet(REL / "outputs" / "B0_RECONSTRUCTED_PATHS.parquet")
fin = pd.read_parquet(REL / "outputs" / "E4_PRICE_PATH_OBSERVATIONS.parquet")
fin = fin[fin.condition == COND]
coF = pd.read_parquet(REL / "E4_CORRECTED_OUTCOME_COHORT.parquet")
coF = coF[coF.condition == COND].set_index("event_id")
oldB = pd.read_csv(REL / "inputs" / "HUMAN_INFORMED_EVENT_REGISTRY.csv",
                   dtype=str, keep_default_na=False)
oldB = oldB[oldB.condition == "B0_ORIGINAL_FROZEN"].set_index("event_id")

CASES = {
    "BTS":  ("V9EVT-c2aab3049732943a8cb84951", "V9EVT-c2aab3049732943a8cb84951"),
    "SAB":  ("P2A32VN-a61abfe124261467db09628b", "P2A32VN-a775f9347001b3244a121e76"),
    "MAPI": ("V9EVT-c0e50ce55ac1cfa5c3a64c8d", "V9EVT-7101069da25c378455757116"),
    "INTP": ("V9EVT-8de720d108a3cd80045ec4e0", "E4PUB-d2a30a19c17dfd9345b9"),
}


def slice_path(sec, eff, boundary, clock, corporate, ref):
    p = px[(px.security_id == sec) & (px.date > eff)]
    if pd.notna(boundary):
        p = p[p.date < boundary]
    if corporate:
        ca = p[p.validity_class.eq("CORPORATE_ACTION_UNRESOLVED")]
        if len(ca):
            p = p[p.date < ca.date.iloc[0]]
    if clock:
        p = p[p.validity_class.isin(CLOCK)]
    p = p.sort_values("date")
    return p, mrl(p.analysis_close, ref)


P = {}
for tic, (he, fe) in CASES.items():
    sec_b = str(oldB.loc[he, "security_id"])
    eff_b = pd.to_datetime(str(oldB.loc[he, "effective_session"])[:10])
    bnd_b = pd.to_datetime(str(oldB.loc[he, "boundary"])[:10]) if str(oldB.loc[he, "boundary"]) not in ("", "NaT") else pd.NaT
    ref_b = float(oldB.loc[he, "reference_price"])

    eff_f = pd.to_datetime(str(coF.loc[fe, "effective_session"])[:10])
    bnd_f = pd.to_datetime(str(coF.loc[fe, "boundary"])[:10]) if str(coF.loc[fe, "boundary"]) not in ("", "NaT") else pd.NaT
    ref_f = float(coF.loc[fe, "reference_price"])

    gb = b0[b0.event_id == he].sort_values("date")
    gf = fin[fin.event_id == fe].sort_values("date")
    m_b = mrl(gb.analysis_close, ref_b)
    m_f = mrl(gf.analysis_close, ref_f)
    tot = m_f - m_b

    # --- B0 policy, boundary removed / restored
    pB_none, mB_none = slice_path(sec_b, eff_b, pd.NaT, False, False, ref_b)
    pB_bnd, mB_bnd = slice_path(sec_b, eff_b, bnd_b, False, False, ref_b)
    pB_fbnd, mB_fbnd = slice_path(sec_b, eff_b, bnd_f, False, False, ref_b)
    # --- B0 policy + B0 session but final clock policy
    pB_all_none, mB_all_none = slice_path(sec_b, eff_b, pd.NaT, True, True, ref_b)
    # --- final policy, boundary removed (all sessions to end of panel)
    pF_none, mF_none = slice_path(sec_b, eff_f, pd.NaT, True, True, ref_f)

    P[tic] = dict(
        observed=dict(b0_mrl_pct=f6(100 * m_b), fin_mrl_pct=f6(100 * m_f), total_pp=f6(100 * tot),
                      b0_n=int(len(gb)), fin_n=int(len(gf)),
                      b0_boundary=None if pd.isna(bnd_b) else str(bnd_b.date()),
                      fin_boundary=None if pd.isna(bnd_f) else str(bnd_f.date())),
        counterfactuals=dict(
            CF_release_final_policy_old_boundary=None,  # filled below for comparability
            B0_policy_boundary_on=dict(n=int(len(pB_bnd)), mrl_pct=f6(100 * mB_bnd)),
            B0_policy_boundary_off_to_panel_end=dict(n=int(len(pB_none)), mrl_pct=f6(100 * mB_none)),
            B0_policy_with_corrected_boundary=dict(n=int(len(pB_fbnd)), mrl_pct=f6(100 * mB_fbnd)),
            B0_policy_boundary_off_panel_last=str(px[px.security_id == sec_b].date.max().date()),
            B0_policy_plus_final_clock_boundary_off=dict(n=int(len(pB_all_none)),
                                                         mrl_pct=f6(100 * mB_all_none)),
            final_policy_boundary_off=dict(n=int(len(pF_none)), mrl_pct=f6(100 * mF_none)),
        ),
        single_channel_effects=dict(
            boundary_only_B0_policy_pp=f6(100 * (mB_none - mB_bnd)),
            boundary_only_B0_policy_with_corrected_boundary_pp=f6(100 * (mB_fbnd - mB_bnd)),
            clock_only_at_B0_policy_pp=f6(100 * (mB_all_none - mB_none)),
            anchor_only_at_B0_support_pp=f6(100 * (mrl(gb.analysis_close, ref_f) - m_b)),
            support_extension_to_panel_end_final_policy_pp=f6(100 * (mF_none - m_f)),
        ),
        consistency_with_release=dict(
            B0_policy_boundary_on_reproduces_B0=bool(abs(mB_bnd - m_b) < 1e-12),
            B0_policy_boundary_off_reproduces_release_boundary_component=None,
            note="if B0_policy_boundary_off mrl equals the final mrl, the release's 'boundary' number "
                 "is really 'boundary + policy swap'; if it differs, the release's number conflates them",
        ),
    )

    # release counterfactual (final policy, old boundary) for direct comparison
    pR, mR = slice_path(sec_b, eff_f, bnd_b, True, True, ref_f)
    P[tic]["counterfactuals"]["CF_release_final_policy_old_boundary"] = dict(
        n=int(len(pR)), mrl_pct=f6(100 * mR))
    P[tic]["consistency_with_release"]["release_boundary_component_pp"] = f6(100 * (m_f - mR))
    P[tic]["consistency_with_release"]["B0_policy_boundary_only_pp"] = f6(100 * (mB_none - mB_bnd))
    P[tic]["consistency_with_release"]["do_the_two_agree"] = bool(
        abs((m_f - mR) - (mB_none - mB_bnd)) < 1e-9)
    P[tic]["consistency_with_release"]["discrepancy_pp"] = f6(
        100 * ((m_f - mR) - (mB_none - mB_bnd)))

# ------------------------------------------------------------------ cross-case summary
P["summary"] = {
    t: dict(boundary_component_release_pp=v["consistency_with_release"]["release_boundary_component_pp"],
            boundary_component_clean_pp=v["consistency_with_release"]["B0_policy_boundary_only_pp"],
            agree=v["consistency_with_release"]["do_the_two_agree"])
    for t, v in P.items() if t != "summary"
}

(OUT / "adversarial_probes_6.json").write_text(json.dumps(P, indent=2, default=str), encoding="utf-8")
print(json.dumps(P, indent=2, default=str))
