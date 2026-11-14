"""Step 4: independent reproduction of the ablation gates and boundary policies,
plus audits of the horizon-support inconsistency, the time unit, and relapse."""
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, r"K:/PAKDD27_ROBUSTNESS_20261113/independent_review/scripts")
from indep_estimators import (load, build_paths, event_metrics, km_curve, km_S_at,
                              rmst_exact, horizon_mrl, VALID)

OUT = r"K:/PAKDD27_ROBUSTNESS_20261113/independent_review"
panel, cohort, published = load()
# load() returns only the baseline condition; scenario work needs the full cohort
cohort_all = pd.read_parquet(
    r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/FINAL_ANALYTICAL_COHORT.parquet")


def path_for(panel, sid, eff, bnd):
    sub = panel[panel.security_id == sid].sort_values("date")
    m = sub["date"] > eff
    if pd.notna(bnd):
        m &= sub["date"] < bnd
    sub = sub[m]
    ca = sub[sub.validity_class == "CORPORATE_ACTION_UNRESOLVED"]
    if len(ca):
        sub = sub[sub["date"] < ca["date"].min()]
    return sub[sub.validity_class.isin(VALID)].reset_index(drop=True)


def stats(rows):
    df = pd.DataFrame(rows)
    dur = df.duration.to_numpy(float)
    rc = df.recovered.to_numpy(bool)
    times, S, _ = km_curve(dur, rc)
    tmax = float(dur.max()) if len(dur) else np.nan
    Smax = km_S_at(times, S, tmax) if len(dur) else np.nan
    o = dict(n=len(df), securities=df.security_id.nunique(),
             mrl_median=float(df.mrl.median()), mrl_mean=float(df.mrl.mean()),
             recoveries=int(rc.sum()), censored=int((~rc).sum()),
             tmax=tmax, S_tmax=Smax, risk_tmax=int((dur >= tmax).sum()))
    for h in (20, 40, 60, 100):
        ident = (h <= tmax) or (Smax <= 0)
        o[f"rec{h}_ident"] = bool(ident)
        o[f"rec{h}"] = (1 - km_S_at(times, S, h)) if ident else np.nan
        o[f"rec{h}_risk"] = int((dur >= h).sum())
    for tau in (20, 40, 60):
        o[f"rmst{tau}"] = rmst_exact(times, S, tau)
    return o


print("=" * 100)
print("I. ABLATION GATES, REBUILT FROM THE COHORT FLAGS")
print("=" * 100)
pubs = pd.read_csv(r"K:/PAKDD27_ROBUSTNESS_20261113/ablations/gate_summary.csv")
condmap = dict(zip(pubs.condition, pubs.condition))
res = []
CMAP = {"FINAL_FULL_PIPELINE": "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"}
for cond in pubs.condition:
    src = CMAP.get(cond, cond)
    sub = cohort_all[(cohort_all.condition == src) & cohort_all.active
                     & cohort_all.outcome_eligible]
    rows = []
    for _, r in sub.iterrows():
        p = path_for(panel, r.security_id, r.effective_session, r.boundary)
        rows.append(dict(event_id=r.event_id, security_id=r.security_id, ticker=r.ticker,
                         **event_metrics(p, float(r.reference_price))))
    print(f"  [{cond}] sub={len(sub)} rows={len(rows)}")
    if not rows:
        continue
    o = stats(rows)
    o["condition"] = cond
    res.append(o)
G = pd.DataFrame(res)
m = G.merge(pubs, on="condition", suffixes=("_mine", "_pub"))
m["d_med"] = m.mrl_median - m.mrl_full_median
print(m[["condition", "n_mine", "n_pub", "mrl_median", "mrl_full_median", "d_med",
         "rec20", "km_rec_20", "rec100", "km_rec_100"]].to_string(index=False))
for a, b in [("mrl_median", "mrl_full_median"), ("rec20", "km_rec_20"),
             ("rec40", "km_rec_40"), ("rec60", "km_rec_60"), ("rmst20_mine", "rmst20_pub"),
             ("rmst40_mine", "rmst40_pub"), ("rmst60_mine", "rmst60_pub")]:
    d = (m[a] - m[b]).abs()
    print(f"  {a:12s} max|diff| = {np.nanmax(d):.3e}")

print("\nwhy the canonical gate moves the median: membership delta vs baseline")
base_ids = set(cohort_all[(cohort_all.condition == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS")
                          & cohort_all.active & cohort_all.outcome_eligible].event_id)
for cond in ["FINAL_WITHOUT_CANONICAL", "FINAL_WITHOUT_BOUNDARIES"]:
    ids = set(cohort_all[(cohort_all.condition == cond) & cohort_all.active
                         & cohort_all.outcome_eligible].event_id)
    print(f"  {cond}: +{len(ids-base_ids)} -{len(base_ids-ids)}")

print("\n" + "=" * 100)
print("J. BOUNDARY POLICIES A / B / C / A0")
print("=" * 100)
bp = pd.read_csv(r"K:/PAKDD27_ROBUSTNESS_20261113/robustness/boundary_policy_event_level.csv")
base = cohort[(cohort.condition == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS")
              & cohort.active & cohort.outcome_eligible].set_index("event_id")
pol = []
for code, col in [("A", "boundary_A"), ("B", "boundary_B"), ("C", "boundary_C"),
                  ("A0", "boundary_A0")]:
    rows, empty = [], []
    for _, r in bp.iterrows():
        b = base.loc[r.event_id]
        bnd = r[col] if pd.notna(r[col]) else None
        p = path_for(panel, b.security_id, b.effective_session, bnd)
        if len(p) == 0:
            empty.append(r.ticker)
            continue
        rows.append(dict(event_id=r.event_id, security_id=b.security_id,
                         ticker=r.ticker,
                         **event_metrics(p, float(b.reference_price))))
    o = stats(rows)
    o.update(policy=code, dropped_empty=len(empty), dropped=",".join(empty))
    pol.append(o)
P = pd.DataFrame(pol)
print(P[["policy", "n", "mrl_median", "recoveries", "censored", "rec20", "rec40",
         "rec100", "rmst20", "dropped_empty", "dropped"]].to_string(index=False))
pubP = pd.read_csv(r"K:/PAKDD27_ROBUSTNESS_20261113/robustness/boundary_policy_cohort_stats.csv")
print("\npublished:", pubP[["policy_code", "n", "mrl_full_median", "km_rec_20",
                            "km_rec_40"]].to_string(index=False))

print("\nA0 measurement-window audit (which events actually change):")
for _, r in bp.iterrows():
    if pd.notna(r.boundary_A0) and r.path_n_A0 != r.path_n_A:
        print(f"  {r.ticker:6s} {r.event_id[:18]} path {r.path_n_A:4d} -> {r.path_n_A0:4d}"
              f"   MRL {r.mrl_full_A:+.6f} -> {r.mrl_full_A0:+.6f}")
print("  median path length A  :", int(bp.path_n_A.median()),
      " A0:", int(bp.path_n_A0.median()))
print("  A0 keeps the *frozen original* boundary, which for 2 events equals the")
print("  effective session (zero-length path) and for 3 events truncates a")
print("  350-430 observation window to 2-45 observations.")

print("\n" + "=" * 100)
print("K. HORIZON-SUPPORT INCONSISTENCY (different n at every horizon)")
print("=" * 100)
ev = pd.read_csv(f"{OUT}/out_event_metrics.csv")
for h in (20, 40, 60, 100):
    print(f"  MRL@{h:<3d} computed on {int(ev[f'mrl_{h}_complete'].sum())}/34 events "
          f"with a full {h}-observation path;  truncated for "
          f"{34-int(ev[f'mrl_{h}_complete'].sum())} events "
          f"({', '.join(ev.loc[~ev[f'mrl_{h}_complete'],'ticker'])})")
print("  published mrl_full_horizon_n:", [24, 29, 29, 32])

print("\n" + "=" * 100)
print("L. TIME UNIT: 'observations' vs calendar days")
print("=" * 100)
for eid in ["V9EVT-5f45fa1a661f2469d4dee7c3", "P2A32VN-11251fc8a89b44f4c23b7950"]:
    r = cohort[cohort.event_id == eid].iloc[0]
    p = path_for(panel, r.security_id, r.effective_session, r.boundary)
    allrows = panel[(panel.security_id == r.security_id)
                    & (panel.date > r.effective_session)
                    & (panel.date < (r.boundary if pd.notna(r.boundary) else pd.Timestamp.max))]
    print(f"  {r.ticker:6s} valid obs={len(p):4d}  calendar days spanned="
          f"{(p.date.max()-p.date.min()).days:5d}  rows dropped by validity="
          f"{len(allrows)-len(p):4d}")
print("  => horizons 20/40/60/100 are counts of *valid observations*, not calendar")
print("     days; the mapping differs per security.")

print("\n" + "=" * 100)
print("M. RELAPSE RECONSTRUCTION")
print("=" * 100)
rel = []
for eid in ev.event_id:
    r = cohort[cohort.event_id == eid].iloc[0]
    p = path_for(panel, r.security_id, r.effective_session, r.boundary)
    m = event_metrics(p, float(r.reference_price))
    if not m["recovered"]:
        continue
    post = p.iloc[int(m["rec_obs"]):]
    hit = (post.analysis_close < float(r.reference_price)).any() if len(post) else False
    rel.append(dict(event_id=eid, ticker=r.ticker, post_rec_n=len(post),
                    relapsed=bool(hit)))
R = pd.DataFrame(rel)
print(f"  recovered events: {len(R)}")
print(f"  any post-recovery close < reference: {R.relapsed.sum()}")
for k in (5, 10, 20, 30):
    sub = R[R.post_rec_n >= k]
    print(f"    restricting to post-rec follow-up >= {k:2d} obs: n={len(sub):2d} "
          f"relapses={sub.relapsed.sum():2d} rate={sub.relapsed.mean():.4f}")
print("  published: relapse_n=7 relapse_den=31 rate=0.2258 "
      "(=> denominator = 33 recoveries - 2 'incomplete follow-up')")
print("  events with post-rec_n < 20:", R[R.post_rec_n < 20].ticker.tolist())

P.to_csv(f"{OUT}/out_boundary_policies.csv", index=False)
G.to_csv(f"{OUT}/out_gates.csv", index=False)
print("\nwritten.")
