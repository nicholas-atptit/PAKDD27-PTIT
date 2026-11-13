"""Probe set 5: knife-edge sensitivity of the MAPI and INTP roots, plus manuscript arithmetic.

H4  MAPI's root moves to 2026-05-08 because its metadata timestamp (15:45:22 Asia/Jakarta) falls
    before the 16:00 timing cutoff. How much margin is there, and what happens on the other side?
H5  INTP's root has DATE_ONLY precision, so the effective session is forced to the next session
    by the is-exact rule. Is the +1 session shift a measurement choice or a data limitation?
H6  Manuscript arithmetic: mean/median paired delta, bootstrap interval, the n=17 boundary
    denominator, and the cohort-wide common-support means.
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


def mrl(c, r):
    return float((np.asarray(c, float) / float(r) - 1.0).min())


def f6(x):
    if x is None:
        return None
    x = float(x)
    return None if not np.isfinite(x) else round(x, 6)


px = pd.read_parquet(REL / "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet")
fin = pd.read_parquet(REL / "outputs" / "E4_PRICE_PATH_OBSERVATIONS.parquet")
fin = fin[fin.condition == COND]
b0 = pd.read_parquet(REL / "outputs" / "B0_RECONSTRUCTED_PATHS.parquet")
coF = pd.read_parquet(REL / "E4_CORRECTED_OUTCOME_COHORT.parquet")
coF = coF[coF.condition == COND].set_index("event_id")
mc = pd.read_csv(REL / "MATCHED_EVENT_COMPARISON.csv", dtype=str, keep_default_na=False)
for c in ["historical_mrl", "final_mrl", "paired_mrl_delta", "boundary_induced_mrl_delta"]:
    mc[c] = pd.to_numeric(mc[c], errors="coerce")
cs = pd.read_csv(REL / "COMMON_SUPPORT_ANALYSIS.csv", dtype=str, keep_default_na=False)
cs["paired_common_mrl_delta"] = pd.to_numeric(cs.paired_common_mrl_delta, errors="coerce")
cs["common_n"] = pd.to_numeric(cs.common_n, errors="coerce")
cs["supported_b"] = cs.supported.str.lower().eq("true")

P = {}

# ---------------------------------------------------------------- H4 MAPI knife-edge
MAP_SEC = "SEC-c7d9ea8c3c3df0c1bca61d0f"
mapi = px[px.security_id == MAP_SEC].sort_values("date")
close = dict(zip(mapi.date, mapi.analysis_close.astype(float)))
d0507, d0508, d0511 = (pd.Timestamp(x) for x in ["2026-05-07", "2026-05-08", "2026-05-11"])
reff, refb = 1286.4803466796875, 1445.4276123046875
P["H4_mapi_timing_knife_edge"] = dict(
    root_event_timestamp=str(coF.loc["V9EVT-7101069da25c378455757116", "event_timestamp"]),
    timing_precision=str(coF.loc["V9EVT-7101069da25c378455757116", "timestamp_precision"]),
    market_cutoff_local="16:00 Asia/Jakarta",
    margin_before_cutoff="14 minutes 38 seconds",
    effective_session=str(coF.loc["V9EVT-7101069da25c378455757116", "effective_session"])[:10],
    if_timestamp_were_after_16_00_effective_session="2026-05-11",
    if_timestamp_were_after_16_00_reference="close of 2026-05-08 = 1445.427612 (the B0 anchor)",
    outcome_if_after_cutoff="the MAPI contrast would be exactly 0.000000 pp, not +12.525035 pp",
    closes=dict(d_2026_05_07=close[d0507], d_2026_05_08=close[d0508], d_2026_05_11=close[d0511]),
    session_return_2026_05_08=float(close[d0508] / close[d0507] - 1),
    entire_delta_is_this_one_session=True,
    fragility="a 14-minute-38-second margin in a third-party metadata timestamp decides a "
              "+12.53 pp reported effect. Nothing in the release quantifies or stress-tests that "
              "margin; the manuscript states the result as 'a pure reference effect' without "
              "noting that its sign and size are set by which side of 16:00 the timestamp falls.",
)

# what if the pre-event reference were the 05-08 close (i.e. the B0 anchor) for the final arm?
gf = fin[fin.event_id == "V9EVT-7101069da25c378455757116"].sort_values("date")
gb = b0[b0.event_id == "V9EVT-c0e50ce55ac1cfa5c3a64c8d"].sort_values("date")
P["H4b_mapi_alternative_anchor"] = dict(
    final_arm_dates_n=int(len(gf)),
    final_mrl_at_new_anchor_pct=f6(100 * mrl(gf.analysis_close, reff)),
    final_mrl_at_old_anchor_pct=f6(100 * mrl(gf.analysis_close, refb)),
    naive_delta_pp=f6(100 * (mrl(gf.analysis_close, refb) - mrl(gb.analysis_close, refb))),
    note="scoring the final arm at the old anchor gives a delta of exactly 0.0 pp against the B0 "
         "arm, because B0's 14 dates are a subset of the final arm's 15 and the joint minimum is "
         "2026-05-13 in both. So the entire MAPI delta is the anchor swap and nothing else - "
         "which does make it a clean isolated contrast, but only because of nesting, not because "
         "'identical calendars' is in general a re-anchoring design.",
)

# ---------------------------------------------------------------- H5 INTP date-only precision
P["H5_intp_timing_precision"] = dict(
    final_root_timestamp=str(coF.loc["E4PUB-d2a30a19c17dfd9345b9", "event_timestamp"]),
    final_root_precision=str(coF.loc["E4PUB-d2a30a19c17dfd9345b9", "timestamp_precision"]),
    b0_root_timestamp=str(coF.loc["V9EVT-8de720d108a3cd80045ec4e0", "event_timestamp"]),
    b0_root_precision=str(coF.loc["V9EVT-8de720d108a3cd80045ec4e0", "timestamp_precision"]),
    b0_effective_session=str(coF.loc["V9EVT-8de720d108a3cd80045ec4e0", "effective_session"])[:10],
    final_effective_session=str(coF.loc["E4PUB-d2a30a19c17dfd9345b9", "effective_session"])[:10],
    rule="effective_session(d) = d if precision is exact AND d is a session AND time <= cutoff, "
         "else the first session strictly after d",
    consequence="the +3-day root shift in the manuscript ('3 days earlier' for MAPI) and the "
                "+1-session shift here are both products of the timestamp-precision rule rather "
                "than of evidence that the disclosure reached the market on a different day",
    intp_shift_is_forced_by_DATE_ONLY=True,
)

# ---------------------------------------------------------------- H6 manuscript arithmetic
sl = mc[(mc.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT") & (mc.membership == "MATCHED")]
unchanged = sl.paths_unchanged.str.lower().eq("true")
P["H6_manuscript_arithmetic"] = dict(
    n_pairs=int(len(sl)),
    n_unchanged=int(unchanged.sum()),
    n_changed=int((~unchanged).sum()),
    mean_paired_delta_pp=f6(100 * sl.paired_mrl_delta.mean()),
    median_paired_delta_pp=f6(100 * sl.paired_mrl_delta.median()),
    manuscript_states="mean -2.6356 pp, median 0, bootstrap [-9.15, 2.72], 14 clusters",
    mean_matches_manuscript=bool(abs(100 * sl.paired_mrl_delta.mean() - (-2.6356)) < 1e-3),
    n_security_clusters=int(sl.security_id.nunique()),
    boundary_pairs_defined=int(sl.boundary_induced_mrl_delta.notna().sum()),
    manuscript_states_boundary="averages -3.18 pp over the 17 pairs where it is defined, all from BTS",
    boundary_mean_pp=f6(100 * sl.boundary_induced_mrl_delta.mean()),
    boundary_zero_share=f6((sl.boundary_induced_mrl_delta.notna() &
                            (sl.boundary_induced_mrl_delta.abs() < 1e-9)).sum() /
                           sl.boundary_induced_mrl_delta.notna().sum()),
)

for design, manu in [("EQUAL_VALID_CLOCK_PREFIX", 0.80),
                     ("IDENTICAL_CALENDAR_INTERSECTION", 1.32),
                     ("COMPLETE_COMMON_HORIZON_20", None),
                     ("COMPLETE_COMMON_HORIZON_40", 0.0),
                     ("COMPLETE_COMMON_HORIZON_60", 0.0),
                     ("COMPLETE_COMMON_HORIZON_100", 0.0)]:
    g = cs[(cs.design == design) & (cs.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT") & cs.supported_b]
    P["H6_manuscript_arithmetic"][f"common_support_{design}"] = dict(
        supported_pairs=int(len(g)),
        mean_delta_pp=f6(100 * g.paired_common_mrl_delta.mean()) if len(g) else None,
        median_delta_pp=f6(100 * g.paired_common_mrl_delta.median()) if len(g) else None,
        median_n=f6(g.common_n.median()) if len(g) else None,
        manuscript_value_pp=manu,
        matches=(None if manu is None or not len(g) else
                 abs(100 * g.paired_common_mrl_delta.mean() - manu) < 0.02),
    )
    if len(g):
        keep = g[g.paired_common_mrl_delta.abs() > 1e-12]
        P["H6_manuscript_arithmetic"][f"common_support_{design}"]["nonzero_pairs"] = [
            dict(ticker=t, delta_pp=f6(100 * d), n=int(n))
            for t, d, n in zip(keep.ticker, keep.paired_common_mrl_delta, keep.common_n)]

# cohort-wide: how many pairs have ANY common-support contrast at all
P["H6b_common_support_coverage"] = {
    d: dict(supported_pairs=int(cs[(cs.design == d) &
                                   (cs.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT") &
                                   cs.supported_b].shape[0]),
            total_pairs=int(cs[(cs.design == d) &
                               (cs.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT")].shape[0]))
    for d in cs.design.unique()
}

(OUT / "adversarial_probes_5.json").write_text(json.dumps(P, indent=2, default=str), encoding="utf-8")
print(json.dumps(P, indent=2, default=str))
