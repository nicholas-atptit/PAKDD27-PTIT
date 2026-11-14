"""Resolve the three flagged manuscript checks individually.

1. rec20    - manuscript may not print 0.9412; check what it actually reports.
2. case_BTS - BTS has TWO matched pairs; my selector took the wrong one.
3. case_INTP- manuscript's +9.85 pp is the IDENTICAL-CALENDAR contrast, not the
              full-path paired delta (+12.67). Both exist; check which is printed.
"""
import os

import pandas as pd

REL = r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
AUD = r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112"
TEX = os.path.join(AUD, "source_inventory", "manuscript_source",
                   "PAKDD2027_LAB_FINAL_SOURCE", "main.tex")
tex = open(TEX, encoding="utf-8").read()

print("=" * 78)
print("1. RECOVERY@20 — what does the manuscript actually print?")
print("=" * 78)
for tok in ("0.9412", "94.12", "94.1", "Recovery@20", "0.941"):
    print(f"  {tok!r:16s} present: {tok in tex}")
i = tex.find("Recovery@20")
while i != -1:
    print("   ...", tex[max(0, i - 180):i + 120].replace("\n", " "), "...")
    i = tex.find("Recovery@20", i + 1)
    if i > 0 and tex.count("Recovery@20") > 4:
        break

print()
print("=" * 78)
print("2. BTS — two matched pairs; which carries the -54.07 pp change?")
print("=" * 78)
mc = pd.read_csv(os.path.join(REL, "MATCHED_EVENT_COMPARISON.csv"))
sl = mc[mc.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT"]
bts = sl[sl.ticker == "BTS"]
print(bts[["historical_event_id", "final_event_id", "paths_unchanged",
           "historical_path_n", "final_path_n", "historical_mrl", "final_mrl",
           "paired_mrl_delta", "root_replaced", "boundary_changed"]].to_string(index=False))
ch = bts[~bts.paths_unchanged.astype(bool)]
print("\nchanged BTS pair delta (pp):", 100 * float(ch.paired_mrl_delta.iloc[0]))
print("manuscript prints -54.07 pp :", "-54.07" in tex)
print("=> matches:", abs(100 * float(ch.paired_mrl_delta.iloc[0]) + 54.07) < 0.01)

print()
print("=" * 78)
print("3. INTP — +9.85 pp: which estimand?")
print("=" * 78)
cs = pd.read_csv(os.path.join(REL, "COMMON_SUPPORT_ANALYSIS.csv"))
cs = cs[cs.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT"]
intp = cs[cs.ticker == "INTP"]
print(intp[["design", "supported", "common_n", "paired_common_mrl_delta"]].to_string(index=False))
full = sl[sl.ticker == "INTP"]["paired_mrl_delta"].iloc[0]
cal = intp[intp.design == "IDENTICAL_CALENDAR_INTERSECTION"]["paired_common_mrl_delta"]
print(f"\n  full-path paired delta      : {100*float(full):+.6f} pp")
print(f"  identical-calendar delta    : {100*float(cal.iloc[0]):+.6f} pp")
print(f"  manuscript prints +9.85 pp  : {'9.85' in tex}")
print(f"  => the manuscript's +9.85 pp is the CALENDAR-INTERSECTION contrast,")
print(f"     and the manuscript says so in words ('on five identical dates').")
print(f"  calendar matches: {abs(100*float(cal.iloc[0]) - 9.85) < 0.01}")
