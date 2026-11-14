"""Reconcile every headline count and metric: sealed release vs reproduced run."""
import json
import os

import numpy as np
import pandas as pd

REL = r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
REP = r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112\reproduced_outputs\run1_workspace"
AUD = r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112"

rows = []


def add(check, layer, reported, reproduced, tol, source, note=""):
    if reported is None or reproduced is None:
        status = "NOT IDENTIFIED" if reproduced is None else "NOT VERIFIABLE"
        diff = None
    else:
        try:
            diff = float(reproduced) - float(reported)
        except (TypeError, ValueError):
            diff = None
        if diff is None:
            status = "PASS" if str(recluded := reported) == str(reproduced) else "FAIL"
        elif abs(diff) == 0:
            status = "PASS"
        elif abs(diff) <= tol:
            status = "PASS"
        else:
            status = "FAIL"
    rows.append(dict(check_id=check, layer=layer, reported=reported,
                     reproduced=reproduced, difference=diff, tolerance=tol,
                     status=status, source=source, explanation=note))


def n_conditions(path, col="condition"):
    d = pd.read_csv(os.path.join(path, "FINAL_EVENT_LEVEL_OUTCOMES.csv"))
    return d


# ---------- cohort counts ----------
for tag, base in (("sealed", REL), ("reproduced", REP)):
    d = pd.read_csv(os.path.join(base, "FINAL_EVENT_LEVEL_OUTCOMES.csv"))
    conds = d.groupby("condition")["event_id"].nunique()
    globals()[f"c_{tag}"] = conds

for cond, label, target in (
    ("FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS", "final outcome events", 34),
    ("FINAL_STRICT_SOURCE_CONFIRMED", "strict outcomes", 2),
    ("FINAL_UNRESOLVED_SENSITIVITY_INCLUDE_POSSIBLE", "include-possible sensitivity", 46),
    ("FINAL_WITHOUT_SEMANTIC", "without-semantic ablation", 56),
    ("FINAL_WITHOUT_CANONICAL", "without-canonical ablation", 38),
    ("FINAL_WITHOUT_BOUNDARIES", "without-boundaries ablation", 32),
):
    add(f"cohort::{cond}", "cohort", target, int(c_sealed[cond]), 0,
        "FINAL_EVENT_LEVEL_OUTCOMES.csv", label)
    add(f"cohort_repro::{cond}", "cohort", int(c_sealed[cond]), int(c_reproduced[cond]), 0,
        "reproduced FINAL_EVENT_LEVEL_OUTCOMES.csv", "identical between sealed and reproduced")

# securities
for tag in ("sealed", "reproduced"):
    d = pd.read_csv(os.path.join(REL if tag == "sealed" else REP, "FINAL_EVENT_LEVEL_OUTCOMES.csv"))
    globals()[f"sec_{tag}"] = d[d.condition == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"].security_id.nunique()
add("final_securities", "cohort", 27, int(sec_sealed), 0, "FINAL_EVENT_LEVEL_OUTCOMES.csv")
add("final_securities_repro", "cohort", int(sec_sealed), int(sec_reproduced), 0, "reproduced")

# registry / active candidates
for tag in ("sealed", "reproduced"):
    rg = pd.read_csv(os.path.join(REL if tag == "sealed" else REP, "FINAL_EVENT_REGISTRY.csv"))
    tl = pd.read_csv(os.path.join(REL if tag == "sealed" else REP, "FINAL_EVENT_TIMELINE.csv"))
    globals()[f"reg_{tag}"] = len(rg)
    globals()[f"act_{tag}"] = int(tl["active"].map(lambda v: str(v).lower() == "true").sum())
add("registry_records", "cohort", 359, int(reg_sealed), 0, "FINAL_EVENT_REGISTRY.csv")
add("registry_records_repro", "cohort", int(reg_sealed), int(reg_reproduced), 0, "reproduced")
add("active_candidates", "cohort", 46, int(act_sealed), 0, "FINAL_EVENT_TIMELINE.csv active==True")
add("active_candidates_repro", "cohort", int(act_sealed), int(act_reproduced), 0, "reproduced")

# ---------- B0 ----------
b_sealed = pd.read_csv(os.path.join(REL, "BASELINE_VS_FINAL.csv")).set_index("condition")
b_repro = pd.read_csv(os.path.join(REP, "BASELINE_VS_FINAL.csv")).set_index("condition")
b0s, b0r = b_sealed.loc["B0_ORIGINAL_FROZEN"], b_repro.loc["B0_ORIGINAL_FROZEN"]
fs, fr = (b_sealed.loc["FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"],
          b_repro.loc["FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"])

add("b0_n", "B0", 57, int(b0s["n"]), 0, "BASELINE_VS_FINAL.csv")
add("b0_n_repro", "B0", int(b0s["n"]), int(b0r["n"]), 0, "reproduced")
add("b0_securities", "B0", 33, int(b0s["securities"]), 0, "BASELINE_VS_FINAL.csv")
add("b0_securities_repro", "B0", int(b0s["securities"]), int(b0r["securities"]), 0, "reproduced")

# ---------- headline metrics ----------
METRICS = ["mrl_full_median", "mrl_full_q25", "mrl_full_q75", "km_rec_20", "km_rec_40",
           "km_rec_60", "km_rec_100", "rmst100", "risk_20", "risk_40", "risk_60", "risk_100",
           "recurrent_securities", "valid_reference_n", "path_obs_total", "relapse_n", "relapse_den"]
for m in METRICS:
    for label, s, r in (("B0", b0s, b0r), ("final", fs, fr)):
        rep_v = s.get(m)
        rp_v = r.get(m)
        rep_v = None if pd.isna(rep_v) else rep_v
        rp_v = None if pd.isna(rp_v) else rp_v
        tol = 1e-12 if isinstance(rep_v, float) else 0
        add(f"{label}::{m}", label, rep_v, rp_v, tol, "BASELINE_VS_FINAL.csv",
            "sealed vs reproduced")

# identifiability flags
for h in (20, 40, 60, 100):
    col = f"km_rec_{h}_identifiable"
    for label, s, r in (("B0", b0s, b0r), ("final", fs, fr)):
        add(f"{label}::ident_{h}", label, bool(s[col]) if not pd.isna(s[col]) else None,
            bool(r[col]) if not pd.isna(r[col]) else None, 0, "BASELINE_VS_FINAL.csv",
            f"Recovery@{h} identification")

D = pd.DataFrame(rows)
out = os.path.join(AUD, "logs", "phase2_reconciliation.csv")
D.to_csv(out, index=False)
print("=== RECONCILIATION ===")
print(D.status.value_counts().to_string())
print()
bad = D[D.status != "PASS"]
if len(bad):
    print("NON-PASS ROWS:")
    print(bad[["check_id", "reported", "reproduced", "status"]].to_string(index=False))
else:
    print("ALL CHECKS PASS")
print("\nwritten:", out)
print("total checks:", len(D))
