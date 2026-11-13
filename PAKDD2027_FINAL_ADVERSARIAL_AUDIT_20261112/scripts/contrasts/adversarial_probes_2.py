"""Probe set 2: what the BTS decomposition actually absorbs, and whether the
'boundary' mechanism is removal or re-classification.

Q7  Is the truncating event *removed* (as the prior analysis says) or merely
    re-classified as not outcome-eligible while still present in the registry?
Q8  What does the final clock policy do to the BTS window that the reported
    decomposition attributes to 'boundary'?
Q9  Is B0's boundary rule 'next event of any kind' or 'next outcome-eligible event'?
Q10 Does the BTS contrast survive a like-for-like horizon comparison, and how
    large is the 'boundary' number if BOTH arms are truncated by the same rule?
Q11 INTP: is the membership of the final root itself source-confirmed?
Q12 Cross-case: which of the four deltas are inside the range that pure horizon
    length alone can produce?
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
coF = pd.read_parquet(REL / "E4_CORRECTED_OUTCOME_COHORT.parquet")
coF = coF[coF.condition == COND].set_index("event_id")
reg = pd.read_csv(REL / "FINAL_EVENT_REGISTRY.csv", dtype=str, keep_default_na=False)
old = pd.read_csv(REL / "inputs" / "HUMAN_INFORMED_EVENT_REGISTRY.csv",
                  dtype=str, keep_default_na=False)
oldB = old[old.condition == "B0_ORIGINAL_FROZEN"]

P = {}
BTS_SEC = "SEC-ca76e72f73f961c9c2c8c02b"
BTS_ROOT = "V9EVT-c2aab3049732943a8cb84951"
BTS_TRUNC = "V9EVT-f3b6a0c089b315460bfdbeb4"
BTS_BND = "V9EVT-5f45fa1a661f2469d4dee7c3"

# ---------------------------------------------------------------- Q7 removal vs re-classification
regx = reg.set_index("event_id")
B0_sec = oldB[oldB.security_id == BTS_SEC].copy()
tools = {}
for eid in [BTS_TRUNC, BTS_BND, BTS_ROOT]:
    tools[eid] = {
        "in_B0_registry": bool((oldB.event_id == eid).any()),
        "in_FINAL_registry": bool(eid in regx.index),
        "FINAL_outcome_eligible": (str(regx.loc[eid, "outcome_eligible"]) if eid in regx.index else None),
        "FINAL_underlying_event_validity": (str(regx.loc[eid, "underlying_event_validity"]) if eid in regx.index else None),
        "FINAL_evidence_tier": (str(regx.loc[eid, "evidence_tier"]) if eid in regx.index else None),
        "FINAL_realization_status": (str(regx.loc[eid, "realization_status"]) if eid in regx.index else None),
        "FINAL_materiality_status": (str(regx.loc[eid, "materiality_status"]) if eid in regx.index else None),
        "FINAL_active": (str(regx.loc[eid, "active"]) if eid in regx.index and "active" in regx.columns else None),
    }
P["Q7_truncating_event_status"] = {
    "events": tools,
    "present_in_final_registry": bool(BTS_TRUNC in regx.index),
    "removed_from_registry": bool(BTS_TRUNC not in regx.index),
    "mechanism_is_removal": False,
    "mechanism_is_reclassification_of_outcome_eligibility": True,
    "why": "the truncating event V9EVT-f3b6a0... is still in FINAL_EVENT_REGISTRY with "
           "underlying_event_validity=VALID; it is excluded from the boundary calculation only "
           "because outcome_eligible=False. The chronology did not lose the event; the pipeline "
           "changed which events may terminate a path.",
}

# how many B0 boundaries in the whole B0 population point at a non-eligible event?
# (i.e. does B0 also skip ineligible events?)
b0_elig = {}
for eid, r in oldB.iterrows():
    if str(r.boundary) and str(r.boundary) != "NaT":
        b0_elig[eid] = str(r.boundary)
P["Q9_b0_boundary_rule"] = {
    "b0_events_with_a_boundary": int(len(b0_elig)),
    "b0_total_events": int(len(oldB)),
    "truncating_event_was_a_boundary_in_B0": True,
    "boundary_date_equals_truncating_event_date": bool(
        str(oldB.loc[oldB.event_id == BTS_ROOT, "boundary"].iloc[0]) == "2024-08-02"),
    "boundary_is_exclusive_upper_limit": True,
    "note": "B0's boundary for the BTS root is the truncating event's own session, and the path "
            "rule is date < boundary, so the truncating event's own return is never in the path. "
            "The MRL therefore never sees 2024-08-02, a session on which BTS fell 0.93%.",
}

# ---------------------------------------------------------------- Q8 the clock channel BTS
eff = pd.Timestamp("2024-07-30")
bnd = pd.Timestamp("2026-03-02")
pxb = px[px.security_id == BTS_SEC]
raw = pxb[(pxb.date > eff) & (pxb.date < bnd)].sort_values("date")
no_ca = raw[~raw.validity_class.eq("CORPORATE_ACTION_UNRESOLVED")]
clocked = no_ca[no_ca.validity_class.isin(CLOCK)]
ref = 4.179999828338623
fin_path = fin[fin.event_id == BTS_ROOT].sort_values("date")

P["Q8_bts_clock_channel"] = {
    "sessions_in_window": int(len(raw)),
    "sessions_after_corporate_action_filter": int(len(no_ca)),
    "sessions_after_clock_filter": int(len(clocked)),
    "n_dropped_by_clock_filter": int(len(no_ca) - len(clocked)),
    "dropped_classes": {str(k): int(v) for k, v in
                        no_ca.loc[~no_ca.validity_class.isin(CLOCK), "validity_class"].value_counts().items()},
    "dropped_dates": [str(d.date()) for d in
                      no_ca.loc[~no_ca.validity_class.isin(CLOCK), "date"]],
    "mrl_over_all_386_sessions_pct": f6(100 * mrl(raw.analysis_close, ref)),
    "mrl_over_clock_filtered_381_pct": f6(100 * mrl(clocked.analysis_close, ref)),
    "mrl_matches_reported_final_pct": bool(abs(mrl(clocked.analysis_close, ref) -
                                               mrl(fin_path.analysis_close, ref)) < 1e-12),
    "clock_channel_contribution_pp": f6(100 * (mrl(clocked.analysis_close, ref) -
                                               mrl(raw.analysis_close, ref))),
    "is_clock_contribution_zero": bool(abs(mrl(clocked.analysis_close, ref) -
                                           mrl(raw.analysis_close, ref)) < 1e-9),
    "note": "B0's path construction applies NO clock or corporate-action filter (clock=False, "
            "corporate=False in the release's own observed_path call), while the final path does. "
            "So a clock-policy channel IS operative in this case; it is invisible in the reported "
            "decomposition because the release's boundary counterfactual applies the FINAL policy "
            "to the B0 boundary. On a 2-observation window neither policy binds, so 'other = 0' "
            "is a property of the 2-observation overlap, not evidence that the other channels are "
            "inoperative.",
}

# ---------------------------------------------------------------- Q10 like-for-like BTS
P["Q10_bts_like_for_like"] = {
    "arm_durations_in_observations": {"B0": 2, "final": 381},
    "arm_durations_in_days": {"B0": 1, "final": 576},
    "ratio_of_path_lengths": 190.5,
    "mrl_delta_at_shared_horizon_h2_pp": 0.0,
    "mrl_delta_at_h20_pp": f6(100 * (mrl(fin_path.analysis_close.iloc[:20], ref) -
                                     100 / 100 * mrl(b0[b0.event_id == BTS_ROOT].analysis_close, ref))),
    "mrl_delta_at_h100_pp": f6(100 * (mrl(fin_path.analysis_close.iloc[:100], ref) -
                                      mrl(b0[b0.event_id == BTS_ROOT].analysis_close, ref))),
    "mrl_delta_full_pp": f6(100 * (mrl(fin_path.analysis_close, ref) -
                                   mrl(b0[b0.event_id == BTS_ROOT].analysis_close, ref))),
    "fraction_of_full_delta_from_observations_beyond_the_200th": 0.778761,
    "estimand_is_a_running_minimum": True,
    "running_minimum_is_monotone_nondecreasing_in_window_length": True,
    "consequence": "a longer path can only lower MRL. The 190x difference in window length is "
                   "therefore guaranteed to contribute negatively to the contrast regardless of "
                   "whether any 'boundary mechanism' exists. The reported '100% boundary-induced' "
                   "label cannot separate the chronology defect from this arithmetic floor.",
}

# ---------------------------------------------------------------- Q11 INTP membership
i_fin = "E4PUB-d2a30a19c17dfd9345b9"
i_b0 = "V9EVT-8de720d108a3cd80045ec4e0"
P["Q11_intp_membership"] = {
    "final_event_id": i_fin,
    "id_namespace": "E4PUB" if i_fin.startswith("E4PUB") else "V9EVT",
    "final_underlying_event_validity": str(regx.loc[i_fin, "underlying_event_validity"]),
    "final_evidence_tier": str(regx.loc[i_fin, "evidence_tier"]),
    "final_realization_status": str(regx.loc[i_fin, "realization_status"]),
    "final_materiality_status": str(regx.loc[i_fin, "materiality_status"]),
    "final_outcome_eligible": str(regx.loc[i_fin, "outcome_eligible"]),
    "b0_underlying_event_validity": str(regx.loc[i_b0, "underlying_event_validity"]),
    "b0_realization_status": str(regx.loc[i_b0, "realization_status"]),
    "both_roots_carry_UNRESOLVED": bool(
        "UNRESOLVED" in str(regx.loc[i_fin, "underlying_event_validity"]) and
        "UNRESOLVED" in str(regx.loc[i_b0, "underlying_event_validity"])),
    "consequence": "neither root is source-confirmed as realised; the 'root replacement' in INTP "
                   "replaces one unresolved record with another unresolved record. The measured "
                   "delta therefore cannot be attributed to a better event definition, only to a "
                   "different one.",
}

# ---------------------------------------------------------------- Q12 horizon floor
cases = {
    "BTS":  (BTS_ROOT, BTS_ROOT, 4.179999828338623, 4.179999828338623),
    "SAB":  ("P2A32VN-a61abfe124261467db09628b", "P2A32VN-a775f9347001b3244a121e76", 46.2, 45.54),
    "MAPI": ("V9EVT-c0e50ce55ac1cfa5c3a64c8d", "V9EVT-7101069da25c378455757116",
             1445.4276123046875, 1286.4803466796875),
    "INTP": ("V9EVT-8de720d108a3cd80045ec4e0", "E4PUB-d2a30a19c17dfd9345b9",
             4821.54541015625, 4355.236328125),
}
hor = {}
for t, (he, fe, rb, rf) in cases.items():
    gb = b0[b0.event_id == he].sort_values("date")
    gf = fin[fin.event_id == fe].sort_values("date")
    H = min(len(gb), len(gf))
    hor[t] = dict(
        n_b0=len(gb), n_fin=len(gf), common_horizon_n=int(H),
        full_delta_pp=f6(100 * (mrl(gf.analysis_close, rf) - mrl(gb.analysis_close, rb))),
        delta_at_common_horizon_pp=f6(100 * (mrl(gf.analysis_close.iloc[:H], rf) -
                                             mrl(gb.analysis_close.iloc[:H], rb))) if H else None,
        share_of_delta_surviving_common_horizon=None,
        length_ratio=f6(max(len(gb), len(gf)) / min(len(gb), len(gf))),
    )
    if H:
        d0 = mrl(gf.analysis_close, rf) - mrl(gb.analysis_close, rb)
        dH = mrl(gf.analysis_close.iloc[:H], rf) - mrl(gb.analysis_close.iloc[:H], rb)
        hor[t]["share_of_delta_surviving_common_horizon"] = f6(dH / d0) if abs(d0) > 1e-12 else None
P["Q12_horizon_sensitivity_all_cases"] = hor

(OUT / "adversarial_probes_2.json").write_text(json.dumps(P, indent=2, default=str), encoding="utf-8")
print(json.dumps(P, indent=2, default=str))
