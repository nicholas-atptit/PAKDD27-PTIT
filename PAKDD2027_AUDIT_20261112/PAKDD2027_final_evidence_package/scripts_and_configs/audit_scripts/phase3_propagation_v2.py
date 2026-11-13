"""Phase 3 (corrected): B0 paths come from B0_RECONSTRUCTED_PATHS.parquet,
final paths from E4_PRICE_PATH_OBSERVATIONS.parquet. Common-support contrasts are
recomputed independently on genuinely shared calendar dates.
"""
import json
import os

import numpy as np
import pandas as pd

REL = r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
AUD = r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112"

mc = pd.read_csv(os.path.join(REL, "MATCHED_EVENT_COMPARISON.csv"))
sl = mc[mc.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT"].copy()
cs = pd.read_csv(os.path.join(REL, "COMMON_SUPPORT_ANALYSIS.csv"))
cs = cs[cs.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT"]
b0p = pd.read_parquet(os.path.join(REL, "outputs", "B0_RECONSTRUCTED_PATHS.parquet"))
fin = pd.read_parquet(os.path.join(REL, "outputs", "E4_PRICE_PATH_OBSERVATIONS.parquet"))
fin = fin[fin.condition == "E4_SOURCE_SUPPORTED_REMEDIATION"]
reg = pd.read_csv(os.path.join(REL, "FINAL_EVENT_REGISTRY.csv")).set_index("event_id")

CASES = ["BTS", "SAB", "MAPI", "INTP"]
rows = []


def path_of(store, eid):
    g = store[store.event_id == eid].sort_values("date")
    return g[["date", "analysis_close"]].reset_index(drop=True)


for tic in CASES:
    sub = sl[sl.ticker == tic]
    if len(sub) > 1:
        changed = sub[~sub.paths_unchanged.astype(bool)]
        sub = changed if len(changed) else sub
    for _, r in sub.iterrows():
        he, fe = r["historical_event_id"], r["final_event_id"]
        gb = path_of(b0p, he)
        gf = path_of(fin, fe)
        db = set(gb.date.astype(str))
        df_ = set(gf.date.astype(str))
        shared = sorted(db & df_)

        # recompute the identical-calendar contrast independently
        cal_delta = None
        cal_n = 0
        if shared:
            refb = float(r["historical_reference"])
            reff = float(r["final_reference"])
            sb = gb[gb.date.astype(str).isin(shared)].sort_values("date")
            sf = gf[gf.date.astype(str).isin(shared)].sort_values("date")
            if len(sb) == len(sf) and len(sb) > 0:
                mrl_b = float((sb.analysis_close.to_numpy(float) / refb - 1).min())
                mrl_f = float((sf.analysis_close.to_numpy(float) / reff - 1).min())
                cal_delta = 100 * (mrl_f - mrl_b)
                cal_n = len(sb)

        def gv(design, col):
            v = cs[(cs.ticker == tic) & (cs.underlying_event_id == r["underlying_event_id"])
                   & (cs.design == design)][col]
            if v.empty or pd.isna(v.iloc[0]):
                return None
            return v.iloc[0]

        rows.append(dict(
            ticker=tic, market=r["market"],
            underlying_event_id=r["underlying_event_id"],
            b0_event_id=he, final_event_id=fe,
            b0_root_date=reg.loc[he, "event_date"] if he in reg.index else None,
            final_root_date=reg.loc[fe, "event_date"] if fe in reg.index else None,
            b0_root_headline=(str(reg.loc[he, "headline"])[:150] if he in reg.index else None),
            final_root_headline=(str(reg.loc[fe, "headline"])[:150] if fe in reg.index else None),
            b0_realization=(reg.loc[he, "realization_status"] if he in reg.index else None),
            final_realization=(reg.loc[fe, "realization_status"] if fe in reg.index else None),
            final_evidence_tier=(reg.loc[fe, "evidence_tier"] if fe in reg.index else None),
            b0_effective_session=r["historical_effective_session"],
            final_effective_session=r["final_effective_session"],
            b0_reference_price=float(r["historical_reference"]),
            final_reference_price=float(r["final_reference"]),
            reference_change=float(r["final_reference"]) - float(r["historical_reference"]),
            b0_path_length=len(gb), final_path_length=len(gf),
            path_length_change=len(gf) - len(gb),
            b0_boundary=(None if pd.isna(r["historical_boundary"]) else str(r["historical_boundary"])),
            final_boundary=(None if pd.isna(r["final_boundary"]) else str(r["final_boundary"])),
            b0_mrl=float(r["historical_mrl"]), final_mrl=float(r["final_mrl"]),
            mrl_delta_pp=100 * (float(r["final_mrl"]) - float(r["historical_mrl"])),
            root_replaced=bool(r["root_replaced"]),
            reference_changed=bool(r["reference_changed"]),
            timing_changed=bool(r["timing_changed"]),
            boundary_changed=bool(r["boundary_changed"]),
            boundary_induced_pp=(None if pd.isna(r["boundary_induced_mrl_delta"])
                                 else 100 * float(r["boundary_induced_mrl_delta"])),
            other_measurement_pp=(None if pd.isna(r["other_measurement_mrl_delta"])
                                  else 100 * float(r["other_measurement_mrl_delta"])),
            reference_only_pp=(None if pd.isna(r["reference_only_delta_on_final_path"])
                               else 100 * float(r["reference_only_delta_on_final_path"])),
            shared_calendar_dates=len(shared),
            independent_calendar_delta_pp=cal_delta,
            independent_calendar_n=cal_n,
            release_calendar_supported=gv("IDENTICAL_CALENDAR_INTERSECTION", "supported"),
            release_calendar_delta_pp=(None if gv("IDENTICAL_CALENDAR_INTERSECTION",
                                                  "paired_common_mrl_delta") is None
                                       else 100 * float(gv("IDENTICAL_CALENDAR_INTERSECTION",
                                                           "paired_common_mrl_delta"))),
            equal_clock_supported=gv("EQUAL_VALID_CLOCK_PREFIX", "supported"),
            equal_clock_n=gv("EQUAL_VALID_CLOCK_PREFIX", "common_n"),
            equal_clock_delta_pp=(None if gv("EQUAL_VALID_CLOCK_PREFIX",
                                             "paired_common_mrl_delta") is None
                                  else 100 * float(gv("EQUAL_VALID_CLOCK_PREFIX",
                                                      "paired_common_mrl_delta"))),
            h20_supported=gv("COMPLETE_COMMON_HORIZON_20", "supported"),
            h40_supported=gv("COMPLETE_COMMON_HORIZON_40", "supported"),
            h60_supported=gv("COMPLETE_COMMON_HORIZON_60", "supported"),
            h100_supported=gv("COMPLETE_COMMON_HORIZON_100", "supported"),
            decomposition_scope=r["decomposition_scope"],
            reference_counterfactual_status=r["reference_counterfactual_status"],
        ))

D = pd.DataFrame(rows)
p = os.path.join(AUD, "event_error_propagation.csv")
D.to_csv(p, index=False, encoding="utf-8-sig")

print("=== FOUR-CASE ERROR PROPAGATION (corrected) ===")
for _, x in D.iterrows():
    print(f"\n{'=' * 78}\n{x.ticker} ({x.market})")
    print(f"  B0 root   {x.b0_root_date}  {str(x.b0_root_headline)[:88]}")
    print(f"  FIN root  {x.final_root_date}  {str(x.final_root_headline)[:88]}")
    print(f"  effective session  {x.b0_effective_session} -> {x.final_effective_session}")
    print(f"  reference          {x.b0_reference_price:.4f} -> {x.final_reference_price:.4f}"
          f"  ({x.reference_change:+.4f})")
    print(f"  path length        {x.b0_path_length} -> {x.final_path_length}"
          f"  ({x.path_length_change:+d})")
    print(f"  boundary           {x.b0_boundary} -> {x.final_boundary}")
    print(f"  MRL                {100 * x.b0_mrl:+.4f}% -> {100 * x.final_mrl:+.4f}%"
          f"   delta {x.mrl_delta_pp:+.4f} pp")
    print(f"  flags: root={x.root_replaced} ref={x.reference_changed} "
          f"timing={x.timing_changed} boundary={x.boundary_changed}")
    print(f"  shared calendar dates: {x.shared_calendar_dates}")
    print(f"  independent calendar delta: {x.independent_calendar_delta_pp} pp "
          f"(n={x.independent_calendar_n})")
    print(f"  release calendar delta    : {x.release_calendar_delta_pp} pp "
          f"(supported={x.release_calendar_supported})")
    print(f"  equal-clock delta         : {x.equal_clock_delta_pp} pp (n={x.equal_clock_n})")

print(f"\n\nwritten: {p} ({len(D)} rows)  columns={len(D.columns)}")
