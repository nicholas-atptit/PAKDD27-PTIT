"""Build four_cases_paper_table.csv from event_error_propagation.csv.

Publication-ready subset: one row per case, only the fields a reader needs, with units
stated. Generated from the audited propagation table so the paper table and the audit
evidence cannot drift apart.
"""
import os

import pandas as pd

AUD = r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112"
src = pd.read_csv(os.path.join(AUD, "event_error_propagation.csv"), encoding="utf-8-sig")

# column names are stable; assert rather than silently mis-select
need = ["ticker", "market", "b0_root_date", "final_root_date",
        "b0_effective_session", "final_effective_session",
        "b0_reference_price", "final_reference_price",
        "b0_path_length", "final_path_length",
        "b0_mrl", "final_mrl", "mrl_delta_pp",
        "root_replaced", "boundary_changed",
        "independent_calendar_delta_pp", "equal_clock_delta_pp",
        "boundary_induced_pp"]
missing = [c for c in need if c not in src.columns]
assert not missing, f"missing columns: {missing}"
assert len(src) == 4, len(src)


def pp(x):
    return "" if pd.isna(x) else round(float(x), 2)


def pct(x):
    return "" if pd.isna(x) else round(100 * float(x), 4)


CODE = {"Thailand": "TH", "Vietnam": "VN", "Indonesia": "ID", "Malaysia": "MY"}

out = pd.DataFrame({
    "case": src.ticker,
    "market": src.market.map(CODE),
    "root_B0": src.b0_root_date,
    "root_final": src.final_root_date,
    "root_replaced": src.root_replaced.map({True: "yes", False: "no"}),
    "effective_session_B0": src.b0_effective_session,
    "effective_session_final": src.final_effective_session,
    "reference_B0": src.b0_reference_price.round(4),
    "reference_final": src.final_reference_price.round(4),
    "path_obs_B0": src.b0_path_length,
    "path_obs_final": src.final_path_length,
    "MRL_B0_pct": src.b0_mrl.map(pct),
    "MRL_final_pct": src.final_mrl.map(pct),
    "delta_MRL_pp": src.mrl_delta_pp.map(pp),
    "boundary_changed": src.boundary_changed.map(
        {True: "yes", False: "no", "True": "yes", "False": "no"}),
    "boundary_component_pp": src.boundary_induced_pp.map(pp),
    "identical_calendar_delta_pp": src.independent_calendar_delta_pp.map(pp),
    "equal_clock_prefix_delta_pp": src.equal_clock_delta_pp.map(pp),
})

path = os.path.join(AUD, "four_cases_paper_table.csv")
out.to_csv(path, index=False, encoding="utf-8")
print(out.to_string(index=False))
print(f"\nwrote {path}  ({len(out)} rows x {len(out.columns)} cols)")

# ---- cross-check against the manuscript sentence values ----------------------
checks = {
    "BTS delta -54.07": abs(float(src.loc[src.ticker == "BTS", "mrl_delta_pp"].iloc[0]) + 54.07) < 0.01,
    "SAB delta -18.57": abs(float(src.loc[src.ticker == "SAB", "mrl_delta_pp"].iloc[0]) + 18.57) < 0.01,
    "MAPI delta +12.53": abs(float(src.loc[src.ticker == "MAPI", "mrl_delta_pp"].iloc[0]) - 12.53) < 0.01,
    "MAPI identical-calendar +12.53": abs(float(src.loc[src.ticker == "MAPI", "independent_calendar_delta_pp"].iloc[0]) - 12.53) < 0.01,
    "INTP equal-clock +0.93": abs(float(src.loc[src.ticker == "INTP", "equal_clock_delta_pp"].iloc[0]) - 0.93) < 0.01,
    "BTS 2 -> 381 obs": (int(src.loc[src.ticker == "BTS", "b0_path_length"].iloc[0]) == 2
                         and int(src.loc[src.ticker == "BTS", "final_path_length"].iloc[0]) == 381),
    "SAB 33 -> 394 obs": (int(src.loc[src.ticker == "SAB", "b0_path_length"].iloc[0]) == 33
                          and int(src.loc[src.ticker == "SAB", "final_path_length"].iloc[0]) == 394),
    "INTP 31 -> 5 obs": (int(src.loc[src.ticker == "INTP", "b0_path_length"].iloc[0]) == 31
                         and int(src.loc[src.ticker == "INTP", "final_path_length"].iloc[0]) == 5),
    "MAPI ref 1445.43 -> 1286.48":
        (abs(float(src.loc[src.ticker == "MAPI", "b0_reference_price"].iloc[0]) - 1445.43) < 0.01
         and abs(float(src.loc[src.ticker == "MAPI", "final_reference_price"].iloc[0]) - 1286.48) < 0.01),
}
print("\nmanuscript-value cross-checks:")
bad = 0
for k, v in checks.items():
    print(f"  {'OK  ' if v else 'FAIL'} {k}")
    bad += (not v)
print(f"\n{len(checks)-bad}/{len(checks)} cross-checks pass")
raise SystemExit(0 if bad == 0 else 1)
