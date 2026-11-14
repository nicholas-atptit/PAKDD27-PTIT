"""Phase 3: event-level error propagation for BTS, SAB, MAPI, INTP."""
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
po = pd.read_parquet(os.path.join(REL, "outputs", "E4_PRICE_PATH_OBSERVATIONS.parquet"))
po = po[po.condition == "E4_SOURCE_SUPPORTED_REMEDIATION"]
out = pd.read_csv(os.path.join(REL, "FINAL_EVENT_LEVEL_OUTCOMES.csv"))
F = out[out.condition == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"]

CASES = ["BTS", "SAB", "MAPI", "INTP"]
rows = []

for tic in CASES:
    sub = sl[sl.ticker == tic]
    # BTS has two matched pairs; the changed one is the c2aab... pair.
    if len(sub) > 1:
        sub = sub[sub.paths_unchanged == False] if (~sub.paths_unchanged).any() else sub
    for _, r in sub.iterrows():
        he, fe = r["historical_event_id"], r["final_event_id"]
        g = cs[(cs.ticker == tic) & (cs.underlying_event_id == r["underlying_event_id"])]

        def cval(design, col):
            v = g[g.design == design][col]
            return None if v.empty or pd.isna(v.iloc[0]) else float(v.iloc[0])

        def cflag(design, col="supported"):
            v = g[g.design == design][col]
            return None if v.empty else bool(v.iloc[0])

        rec = dict(
            ticker=tic, market=r["market"], underlying_event_id=r["underlying_event_id"],
            b0_event_id=he, final_event_id=fe,
            b0_effective_session=r["historical_effective_session"],
            final_effective_session=r["final_effective_session"],
            b0_reference_price=float(r["historical_reference"]),
            final_reference_price=float(r["final_reference"]),
            reference_change=float(r["final_reference"]) - float(r["historical_reference"]),
            b0_path_length=int(r["historical_path_n"]),
            final_path_length=int(r["final_path_n"]),
            path_length_change=int(r["final_path_n"]) - int(r["historical_path_n"]),
            b0_boundary=(None if pd.isna(r["historical_boundary"]) else str(r["historical_boundary"])),
            final_boundary=(None if pd.isna(r["final_boundary"]) else str(r["final_boundary"])),
            b0_mrl=float(r["historical_mrl"]),
            final_mrl=float(r["final_mrl"]),
            mrl_delta_pp=100 * (float(r["final_mrl"]) - float(r["historical_mrl"])),
            root_replaced=bool(r["root_replaced"]),
            reference_changed=bool(r["reference_changed"]),
            timing_changed=bool(r["timing_changed"]),
            boundary_changed=bool(r["boundary_changed"]),
            boundary_induced_mrl_delta_pp=(
                None if pd.isna(r["boundary_induced_mrl_delta"])
                else 100 * float(r["boundary_induced_mrl_delta"])),
            other_measurement_mrl_delta_pp=(
                None if pd.isna(r["other_measurement_mrl_delta"])
                else 100 * float(r["other_measurement_mrl_delta"])),
            reference_only_delta_pp=(
                None if pd.isna(r["reference_only_delta_on_final_path"])
                else 100 * float(r["reference_only_delta_on_final_path"])),
            # common support
            cs_equal_clock_supported=cflag("EQUAL_VALID_CLOCK_PREFIX"),
            cs_equal_clock_n=cval("EQUAL_VALID_CLOCK_PREFIX", "common_n"),
            cs_equal_clock_delta_pp=(
                None if cval("EQUAL_VALID_CLOCK_PREFIX", "paired_common_mrl_delta") is None
                else 100 * cval("EQUAL_VALID_CLOCK_PREFIX", "paired_common_mrl_delta")),
            cs_calendar_supported=cflag("IDENTICAL_CALENDAR_INTERSECTION"),
            cs_calendar_n=cval("IDENTICAL_CALENDAR_INTERSECTION", "common_n"),
            cs_calendar_delta_pp=(
                None if cval("IDENTICAL_CALENDAR_INTERSECTION", "paired_common_mrl_delta") is None
                else 100 * cval("IDENTICAL_CALENDAR_INTERSECTION", "paired_common_mrl_delta")),
            cs_h20_supported=cflag("COMPLETE_COMMON_HORIZON_20"),
            cs_h40_supported=cflag("COMPLETE_COMMON_HORIZON_40"),
            cs_h60_supported=cflag("COMPLETE_COMMON_HORIZON_60"),
            cs_h100_supported=cflag("COMPLETE_COMMON_HORIZON_100"),
            cs_h20_delta_pp=(
                None if cval("COMPLETE_COMMON_HORIZON_20", "paired_common_mrl_delta") is None
                else 100 * cval("COMPLETE_COMMON_HORIZON_20", "paired_common_mrl_delta")),
            decomposition_scope=r["decomposition_scope"],
            reference_counterfactual_status=r["reference_counterfactual_status"],
        )
        rows.append(rec)

    # capture identity detail for the changed pair even if not in `sl` slice above
D = pd.DataFrame(rows)

# attach root-disclosure identity from registry
reg = pd.read_csv(os.path.join(REL, "FINAL_EVENT_REGISTRY.csv")).set_index("event_id")
for i, r in D.iterrows():
    for k, ev in (("b0_root", r.b0_event_id), ("final_root", r.final_event_id)):
        if ev in reg.index:
            D.loc[i, f"{k}_date"] = reg.loc[ev, "event_date"]
            D.loc[i, f"{k}_headline"] = str(reg.loc[ev, "headline"])[:120]
            D.loc[i, f"{k}_family"] = reg.loc[ev, "corrected_family"]
            D.loc[i, f"{k}_realization"] = reg.loc[ev, "realization_status"]

# ---- path identity check for the two BTS -------------------------------------------------
print("=== PATH IDENTITY / MECHANISM EVIDENCE ===")
for tic in CASES:
    r = D[D.ticker == tic]
    if r.empty:
        print(f"  {tic}: NOT IN SOURCE_LINKED SET")
        continue
    for _, x in r.iterrows():
        g1 = po[(po.event_id == x.b0_event_id)].sort_values("date")
        g2 = po[(po.event_id == x.final_event_id)].sort_values("date")
        common = set(g1.date.astype(str)) & set(g2.date.astype(str))
        print(f"\n{tic}  B0={x.b0_event_id[:22]}..  final={x.final_event_id[:22]}..")
        print(f"  paths: {len(g1)} vs {len(g2)} observations | common calendar dates: {len(common)}")
        print(f"  MRL: {x.b0_mrl:.6f} -> {x.final_mrl:.6f}  delta {x.mrl_delta_pp:+.4f} pp")
        print(f"  root replaced={x.root_replaced} reference changed={x.reference_changed} "
              f"timing changed={x.timing_changed} boundary changed={x.boundary_changed}")
        print(f"  boundary-induced: {x.boundary_induced_mrl_delta_pp} pp | "
              f"residual/other: {x.other_measurement_mrl_delta_pp} pp")
        print(f"  equal-clock: n={x.cs_equal_clock_n} delta={x.cs_equal_clock_delta_pp}")
        print(f"  calendar intersection: n={x.cs_calendar_n} delta={x.cs_calendar_delta_pp}")

cols = ["ticker", "market", "underlying_event_id", "b0_event_id", "final_event_id",
        "b0_root_date", "final_root_date", "b0_root_headline", "final_root_headline",
        "b0_root_realization", "final_root_realization",
        "b0_effective_session", "final_effective_session",
        "b0_reference_price", "final_reference_price", "reference_change",
        "b0_path_length", "final_path_length", "path_length_change",
        "b0_boundary", "final_boundary", "b0_mrl", "final_mrl", "mrl_delta_pp",
        "root_replaced", "reference_changed", "timing_changed", "boundary_changed",
        "boundary_induced_mrl_delta_pp", "other_measurement_mrl_delta_pp",
        "reference_only_delta_pp",
        "cs_equal_clock_supported", "cs_equal_clock_n", "cs_equal_clock_delta_pp",
        "cs_calendar_supported", "cs_calendar_n", "cs_calendar_delta_pp",
        "cs_h20_supported", "cs_h20_delta_pp", "cs_h40_supported", "cs_h60_supported",
        "cs_h100_supported", "decomposition_scope", "reference_counterfactual_status"]
D = D[[c for c in cols if c in D.columns]]
p = os.path.join(AUD, "event_error_propagation.csv")
D.to_csv(p, index=False, encoding="utf-8-sig")
print(f"\nwritten: {p}  ({len(D)} rows)")

# additivity check
print("\n=== NON-ADDITIVITY CHECK ===")
for _, x in D.iterrows():
    tot = x.mrl_delta_pp
    bnd = x.boundary_induced_mrl_delta_pp
    oth = x.other_measurement_mrl_delta_pp
    if bnd is not None and oth is not None:
        print(f"  {x.ticker}: total={tot:+.4f} | boundary={bnd:+.4f} + other={oth:+.4f} "
              f"= {bnd + oth:+.4f} | residual={tot - (bnd + oth):+.2e}")
    else:
        print(f"  {x.ticker}: total={tot:+.4f} | decomposition not defined "
              f"(boundary={bnd}, other={oth})")
