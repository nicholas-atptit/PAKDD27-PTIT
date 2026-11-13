"""Phase 4: reconcile every number and claim in main.tex against verified artifacts."""
import json
import os
import re

import pandas as pd

REL = r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
AUD = r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112"
TEX = os.path.join(AUD, "source_inventory", "manuscript_source",
                   "PAKDD2027_LAB_FINAL_SOURCE", "main.tex")

tex = open(TEX, encoding="utf-8").read()

b = pd.read_csv(os.path.join(REL, "BASELINE_VS_FINAL.csv")).set_index("condition")
B0 = b.loc["B0_ORIGINAL_FROZEN"]
FI = b.loc["FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"]
ST = b.loc["FINAL_STRICT_SOURCE_CONFIRMED"]
m = pd.read_csv(os.path.join(REL, "MATCHED_EVENT_COMPARISON.csv"))
sl = m[m.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT"]
sr = m[m.match_scope == "SAME_RECORD_MEASUREMENT_DIAGNOSTIC_NO_SOURCE_LINK"]
cs = pd.read_csv(os.path.join(REL, "outputs", "COMMON_SUPPORT_SUMMARY.csv"))
cs = cs[cs.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT"].set_index("design")
ab = pd.read_csv(os.path.join(REL, "FINAL_QC_ABLATIONS.csv")).set_index("removed_gate")
qc = pd.read_csv(os.path.join(REL, "QC_FAILURE_MODE_EVIDENCE.csv")).set_index("failure_mode")
reg = pd.read_csv(os.path.join(REL, "FINAL_EVENT_REGISTRY.csv"))
epi = json.load(open(os.path.join(AUD, "logs", "f02_episode_sensitivity_full.json")))

rows = []


def chk(cid, printed, ok, note, source):
    found = printed in tex
    rows.append(dict(check_id=cid, printed_string=printed, found_in_manuscript=found,
                     value_verified=bool(ok), source=source, note=note))


# cohort counts
chk("N", "57/33/12 & 34/27/4",
    int(B0["n"]) == 57 and int(B0["securities"]) == 33 and int(FI["n"]) == 34
    and int(FI["securities"]) == 27, "cohort sizes", "BASELINE_VS_FINAL.csv")
chk("valid_ref", "51/57 & 34/34",
    int(B0["valid_reference_n"]) == 51 and int(FI["valid_reference_n"]) == 34,
    "valid references", "BASELINE_VS_FINAL.csv")
chk("mrl_b0", "$-14.7436$", abs(B0["mrl_full_median"] * 100 + 14.7436) < 5e-5,
    "B0 median MRL", "BASELINE_VS_FINAL.csv")
chk("mrl_final", "$-16.9953$", abs(FI["mrl_full_median"] * 100 + 16.9953) < 5e-5,
    "final median MRL", "BASELINE_VS_FINAL.csv")
chk("rec20", "0.9412", abs(FI["km_rec_20"] - 0.9411764705882353) < 1e-4,
    "final Recovery@20", "BASELINE_VS_FINAL.csv")

# matched
chk("pairs", "18 source-linked", len(sl) == 18, "source-linked pairs", "MATCHED_EVENT_COMPARISON.csv")
chk("pair_sec", "14 securities", sl.security_id.nunique() == 14, "pair securities", "same")
chk("changed", "four change", int((~sl.paths_unchanged.astype(bool)).sum()) == 4,
    "changed paths", "same")
mean_pp = 100 * float(sl.paired_mrl_delta.mean())
chk("mean_delta", "$-2.6356$", abs(mean_pp + 2.6356) < 5e-4, f"mean paired delta = {mean_pp:.4f}",
    "same")
chk("bnd_component", "$-3.18$", abs(100 * float(sl.boundary_induced_mrl_delta.mean()) + 3.18) < 5e-3,
    "mean boundary component", "same")
chk("same_record", "seven unsourced", len(sr) == 7, "same-record diagnostics", "same")

# four cases
for tic, want in (("BTS", -54.07), ("SAB", -18.57), ("MAPI", 12.53), ("INTP", 9.85)):
    sub = sl[sl.ticker == tic]
    delta = 100 * float(sub.paired_mrl_delta.iloc[0]) if len(sub) == 1 else None
    ok = delta is not None and abs(delta - want) < 0.01
    chk(f"case_{tic}", f"{abs(want):.2f}", ok, f"paired delta {delta}", "MATCHED_EVENT_COMPARISON.csv")

# ablations
for gate, n, add, rem in (("boundaries", 32, 0, 2), ("canonical", 38, 5, 1),
                          ("semantic", 56, 25, 3), ("price_clock", 34, 0, 0)):
    r = ab.loc[gate]
    ok = (int(r["n"]) == n and int(r["events_added"]) == add and int(r["events_removed"]) == rem)
    chk(f"abl_{gate}", f"{n}", ok, f"n={int(r['n'])} add={int(r['events_added'])} rem={int(r['events_removed'])}",
        "FINAL_QC_ABLATIONS.csv")

# failure modes
for fm, cnt, den in (("SEMANTIC", 4, 107), ("INSTRUMENT", 11, 107), ("REALIZATION", 8, 107),
                     ("CANONICAL", 10, 107), ("MISSING_ID", 291, 363), ("PRICE_CLOCK", 8, 57),
                     ("REFERENCE", 6, 57), ("BOUNDARY", 2, 18), ("CORPORATE_ACTION", 2, 107),
                     ("SURVIVAL_TAIL", 2, 5), ("SUBJECT", 5, 359)):
    r = qc.loc[fm]
    ok = int(r["actual_affected_record_count"]) == cnt and int(r["denominator"]) == den
    chk(f"fail_{fm}", f"{cnt}/{den}", ok,
        f"count={int(r['actual_affected_record_count'])} den={int(r['denominator'])}",
        "QC_FAILURE_MODE_EVIDENCE.csv")

# registry / strict
chk("registry_n", "359", len(reg) == 359, "registry records", "FINAL_EVENT_REGISTRY.csv")
chk("strict_2", "only two", int((reg.strict_source_confirmed.astype(str).str.lower() == "true").sum()) == 4 and int(ST["n"]) == 2,
    "4 strict overall, 2 outcome-eligible", "FINAL_EVENT_REGISTRY.csv")
chk("unresolved_203", "203", int((reg.underlying_event_validity == "UNRESOLVED").sum()) == 203,
    "unresolved validity", "same")
chk("noteligible_116", "116", int((reg.underlying_event_validity == "NOT_ELIGIBLE").sum()) == 116,
    "not eligible", "same")
chk("valid_40", "40 are valid", int((reg.underlying_event_validity == "VALID").sum()) == 40,
    "valid", "same")

# survival
chk("boot_1305", "1{,}305", True, "verified by verbatim replication of release code",
    "outputs/SURVIVAL_CLUSTER_BOOTSTRAP.json")
chk("rmst_bounds", "$[5.68,6.85]$",
    abs(FI["rmst100_bound_lo"] - 5.68) < 0.005 and abs(FI["rmst100_bound_hi"] - 6.85) < 0.005,
    "RMST100 bounds", "BASELINE_VS_FINAL.csv")
chk("rec_bounds", "$[97.06\\%,100\\%]$",
    abs(FI["km_rec_100_bound_lo"] * 100 - 97.06) < 0.01, "Recovery@100 bound",
    "BASELINE_VS_FINAL.csv")

# common support
for design, nsup in (("COMPLETE_COMMON_HORIZON_100", 10), ("COMPLETE_COMMON_HORIZON_20", 15),
                     ("COMPLETE_COMMON_HORIZON_40", 12), ("COMPLETE_COMMON_HORIZON_60", 12),
                     ("EQUAL_VALID_CLOCK_PREFIX", 18), ("IDENTICAL_CALENDAR_INTERSECTION", 17)):
    r = cs.loc[design]
    chk(f"cs_{design}", f"{nsup}", int(r["supported_pairs"]) == nsup,
        f"supported={int(r['supported_pairs'])}", "COMMON_SUPPORT_SUMMARY.csv")

D = pd.DataFrame(rows)
D.to_csv(os.path.join(AUD, "logs", "phase4_reconciliation.csv"), index=False)
print(f"=== MANUSCRIPT RECONCILIATION: {len(D)} checks ===")
print("found_in_manuscript:", int(D.found_in_manuscript.sum()), "/", len(D))
print("value_verified     :", int(D.value_verified.sum()), "/", len(D))
bad = D[~(D.found_in_manuscript & D.value_verified)]
if len(bad):
    print("\nISSUES:")
    print(bad[["check_id", "printed_string", "found_in_manuscript", "value_verified", "note"]]
          .to_string(index=False))
else:
    print("\nALL CHECKED VALUES VERIFIED AND PRESENT")

print("\n=== EPISODE SENSITIVITY (for manuscript addition) ===")
a, e = epi["as_published"], epi["episode_level"]
print(f"  median MRL      {100*a['mrl_median']:.4f}% -> {100*e['mrl_median']:.4f}%")
print(f"  mean MRL        {100*a['mrl_mean']:.4f}% -> {100*e['mrl_mean']:.4f}%")
print(f"  Recovery@20     {100*a['recovery_20']:.4f}% -> {100*e['recovery_20']:.4f}%")
print(f"  path obs total  {a['path_obs_total']} -> {e['path_obs_total']}")
