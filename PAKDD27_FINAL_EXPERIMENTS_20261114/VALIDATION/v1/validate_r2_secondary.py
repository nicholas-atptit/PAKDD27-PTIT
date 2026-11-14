"""R2 secondary checks: (a) the stated mechanism behind A == B, (b) whether Policy B's
restriction is a function of post-session data (the 'not point-in-time deployable' claim),
(c) the arithmetic of the supplementary A-vs-C and A-vs-A0 contrasts reported in
boundary_policy_results.md, recomputed from R2's own per-event columns plus scipy."""
import json
import sys

import numpy as np
import pandas as pd
from scipy import stats

F = "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/"
R2 = "K:/PAKDD27_FINAL_EXPERIMENTS_20261114/R2/"
OUT = "K:/PAKDD27_FINAL_EXPERIMENTS_20261114/VALIDATION/v1/"

c = pd.read_parquet(F + "FINAL_ANALYTICAL_COHORT.parquet")
s = c[c["condition"] == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"].copy()
E = s[s["active"] & s["outcome_eligible"]].reset_index(drop=True)
act = s[s["active"]].copy()
res = {}

# ---------------------------------------------- (a) does Policy B ever restrict anything?
# For every active event, is the next active candidate of the same security also eligible?
act = act.sort_values(["security_id", "effective_session", "event_id"], kind="mergesort")
viol = []
for sec, g in act.groupby("security_id"):
    dates = g["effective_session"].to_numpy()
    for i in range(len(g)):
        later = np.flatnonzero(dates > dates[i])
        if not later.size:
            continue
        nxt = g.iloc[later[0]]
        if not bool(nxt["outcome_eligible"]):
            viol.append(dict(security_id=sec,
                             event_id=g.iloc[i]["event_id"],
                             event_eligible=bool(g.iloc[i]["outcome_eligible"]),
                             next_event=nxt["event_id"],
                             next_eligible=False))
print("[a] active events whose next active candidate is NOT outcome_eligible:",
      len(viol))
print(pd.DataFrame(viol).to_string(index=False) if viol else "  (none)")

# the seven events that actually have a boundary, and whether the boundary event is eligible
their = pd.read_csv(R2 + "boundary_policy_event_level.csv")
seven = their[their["boundary_A"].notna()]
elig_lookup = s.set_index("event_id")["outcome_eligible"]
res["seven_boundary_events"] = [
    dict(event_id=r["event_id"], ticker=r["ticker"], boundary=str(r["boundary_A"]),
         boundary_event=r["boundary_A_event"],
         boundary_event_eligible=bool(elig_lookup.get(r["boundary_A_event"], False)))
    for _, r in seven.iterrows()]
print("\n[a] the seven boundary candidates and their own outcome_eligible flag:")
print(pd.DataFrame(res["seven_boundary_events"]).to_string(index=False))

# the claim "every active candidate sits either before the first eligible event of its
# security or after the last one"
rows = []
for sec, g in act.groupby("security_id"):
    el = g[g["outcome_eligible"]]
    if not len(el):
        continue
    lo, hi = el["effective_session"].min(), el["effective_session"].max()
    inside = g[(~g["outcome_eligible"]) & (g["effective_session"] > lo)
               & (g["effective_session"] < hi)]
    for _, r in inside.iterrows():
        rows.append(dict(security_id=sec, event_id=r["event_id"],
                         session=str(r["effective_session"]),
                         first_eligible=str(lo), last_eligible=str(hi)))
print("\n[a] ineligible active candidates lying strictly INSIDE the eligible span "
      "of their own security:", len(rows))
print(pd.DataFrame(rows).to_string(index=False) if rows else "  (none)")

# ------------------------------------ (b) is outcome_eligible a function of the price path?
q = c[c["condition"] == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"]
q = q[q["active"]]
tab = pd.crosstab(q["path_len"] > 0, q["outcome_eligible"])
print("\n[b] active candidates: rows = path_len>0, cols = outcome_eligible")
print(tab.to_string())
res["eligible_vs_path"] = {"path_positive_and_eligible":
                           int(((q["path_len"] > 0) & q["outcome_eligible"]).sum()),
                           "path_positive_not_eligible":
                           int(((q["path_len"] > 0) & ~q["outcome_eligible"]).sum()),
                           "path_zero_but_eligible":
                           int(((q["path_len"] == 0) & q["outcome_eligible"]).sum()),
                           "path_zero_not_eligible":
                           int(((q["path_len"] == 0) & ~q["outcome_eligible"]).sum())}
# does the release's own exclusion_reason explain the ineligibility?
print("\n[b] exclusion_reason among active & not eligible:")
print(q[~q["outcome_eligible"]]["exclusion_reason"].value_counts(dropna=False).to_string())
print("\n[b] exclusion_reason among active & eligible:")
print(q[q["outcome_eligible"]]["exclusion_reason"].value_counts(dropna=False).to_string())

# -------------------------- (c) supplementary contrasts: arithmetic from R2's own columns
def paired(col_delta, col_flip, col_path, label, claimed):
    d_raw = pd.to_numeric(their[col_delta], errors="coerce")
    d = d_raw.fillna(0.0)
    nz = d[np.abs(d) > 1e-12]
    n_path = int(their[col_path].astype(bool).sum())
    n_flip = int(their[col_flip].astype(bool).sum())
    # R2's own convention: pairs with no computable MRL on one side are dropped, so the
    # mean is taken over the reduced pair set (NaN deltas excluded, TRUE zero deltas kept).
    d_drop = d_raw.dropna()
    if len(nz) >= 2:
        w = stats.wilcoxon(nz, method="approx", correction=False)
        p_approx = float(w.pvalue)
    else:
        p_approx = np.nan
    p_exact = float(stats.wilcoxon(nz, method="exact").pvalue) if len(nz) else np.nan
    out = dict(label=label, n_pairs=len(d), n_pairs_after_dropna=len(d_drop),
               n_nonzero_mrl=nz.size,
               n_path_changed=n_path, n_recovery_flip=n_flip,
               mean_delta_all_pairs=float(d.mean()),
               mean_delta_dropna=float(d_drop.mean()),
               mean_delta_nonzero=float(nz.mean()) if nz.size else np.nan,
               max_abs_delta=float(d.abs().max()),
               wilcoxon_p_asymptotic_no_cc=p_approx,
               wilcoxon_p_exact=p_exact,
               claimed=claimed)
    print(f"\n[c] {label}")
    for k, v in out.items():
        print(f"    {k:26s} {v}")
    return out


res["C"] = paired("mrl_delta_C", "recovery_flip_C", "path_changed_C",
                  "A vs C (next any disclosure)",
                  "14 paths change, 8 MRL values change, mean paired diff 0.0455, p=0.0117")
res["A0"] = paired("mrl_delta_A0", "recovery_flip_A0", "path_changed_A0",
                   "A vs A0 (frozen historical boundary)",
                   "5 paths change, 3 MRL values change, mean 0.0236, max 0.5407, p=0.1088")

# A vs B paired difference (must be identically zero)
dab = pd.to_numeric(their["mrl_delta_B"], errors="coerce").fillna(0.0)
print("\n[c] A vs B: max|paired delta| =", float(dab.abs().max()),
      " nonzero pairs =", int((dab.abs() > 1e-12).sum()))
res["B_paired"] = dict(max_abs=float(dab.abs().max()), n_nonzero=int((dab.abs() > 1e-12).sum()))

look = pd.read_csv(R2 + "boundary_policy_lookahead.csv")
print("\n[d] boundary_policy_lookahead.csv")
print(look.to_string(index=False))
res["lookahead"] = look.to_dict("records")

json.dump(res, open(OUT + "r2_secondary_checks.json", "w"), indent=2, default=str)
print("\nwrote r2_secondary_checks.json")
