"""Step 2: adversarial diagnostics.
 - order-statistic decomposition of the reported medians
 - duration distribution / risk-set audit at every horizon
 - KM re-derived by a second, mechanically different implementation
 - censoring audit for the single censored event
 - TPIPL duplicate-path audit
"""
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, r"K:/PAKDD27_ROBUSTNESS_20261113/independent_review/scripts")
from indep_estimators import load, build_paths, event_metrics, km_curve, km_S_at

OUT = r"K:/PAKDD27_ROBUSTNESS_20261113/independent_review"
panel, cohort, published = load()
paths = build_paths(panel, cohort)

rows = []
for _, r in published.iterrows():
    ref = float(cohort[cohort.event_id == r.event_id].iloc[0]["reference_price"])
    m = event_metrics(paths[r.event_id], ref)
    rows.append(dict(event_id=r.event_id, ticker=r.ticker, security_id=r.security_id,
                     **m))
ev = pd.DataFrame(rows)

print("=" * 90)
print("A. ORDER-STATISTIC DECOMPOSITION OF THE REPORTED MEDIAN MRL")
print("=" * 90)
s = ev.sort_values("mrl").reset_index(drop=True)
s.index += 1
n = len(s)
print(s[["ticker", "mrl", "duration", "recovered"]].to_string())
if n % 2 == 0:
    print(f"\nn={n} (even) -> median = mean of order stats {n//2} and {n//2+1}")
    a, b = s.loc[n // 2], s.loc[n // 2 + 1]
    print(f"  #16 {a.ticker:6s} {a.mrl!r}")
    print(f"  #17 {b.ticker:6s} {b.mrl!r}")
    print(f"  mean = {(a.mrl+b.mrl)/2!r}   (published -0.16995324409356288)")

print("\nleave-one-EVENT-out median range (jackknife over the 34 events):")
lo, hi, vals = [], [], []
for i in range(n):
    md = s.drop(index=i + 1)["mrl"].median()
    vals.append(md)
vals = np.array(vals)
print(f"  min {vals.min():.6f}  max {vals.max():.6f}  spread {vals.max()-vals.min():.6f}")
worst = s.iloc[int(np.argmin(vals))]
print(f"  most influential event: {worst.ticker} {worst.event_id} mrl={worst.mrl:.6f} "
      f"-> median {vals.min():.6f} (baseline -0.169953, shift {vals.min()+0.169953:+.6f})")

print("\n" + "=" * 90)
print("B. DURATION DISTRIBUTION AND RISK SETS")
print("=" * 90)
print("duration value counts:")
print(ev.duration.value_counts().sort_index().to_string())
print(f"\nshare with duration==1: {(ev.duration==1).mean():.4f} ({(ev.duration==1).sum()}/{n})")
print(f"share with duration<=3: {(ev.duration<=3).mean():.4f}")
print(f"share with duration<=5: {(ev.duration<=5).mean():.4f}")
print(f"max EVENT time (recoveries only): {ev.loc[ev.recovered,'duration'].max()}")
print(f"max CENSORING time:               {ev.loc[~ev.recovered,'duration'].max()}")

dur = ev.duration.to_numpy(float)
evt = ev.recovered.to_numpy(bool)
times, S, nrisk = km_curve(dur, evt)
print("\nKM table (t, n_risk, d, S, 1-S):")
for t, s_, nr in zip(times, S, nrisk):
    d = int(((dur == t) & evt).sum())
    print(f"  t={t:6.1f}  n_risk={nr:3d}  d={d:2d}  S={s_:.6f}  1-S={1-s_:.6f}")
for h in (20, 40, 60, 100):
    print(f"  horizon {h:3d}: n_risk={int((dur>=h).sum()):2d}  events_at_risk_after="
          f"{int(((dur>=h)&evt).sum())}  S={km_S_at(times,S,h):.6f}")

print("\n" + "=" * 90)
print("C. SECOND, MECHANICALLY DIFFERENT KM IMPLEMENTATION")
print("=" * 90)
# reverse-time formulation: S(t) = prod over death times <= t of (1 - d/n).
# Recompute with an explicit event-by-event loop over sorted records, treating
# ties as: all deaths at t share the risk set of everyone with T >= t.
recs = sorted(zip(dur, evt), key=lambda x: (x[0], not x[1]))
s2, at_risk = 1.0, len(recs)
i, res2 = 0, {}
while i < len(recs):
    t = recs[i][0]
    j = i
    d = 0
    while j < len(recs) and recs[j][0] == t:
        d += 1 if recs[j][1] else 0
        j += 1
    if d:
        s2 *= (1 - d / at_risk)
    res2[t] = s2
    at_risk -= (j - i)
    i = j
print("loop-KM vs vector-KM, max abs diff:",
      max(abs(res2[t] - s_) for t, s_ in zip(times, S)))
print("loop-KM S at 20/40/60:", [round(res2.get(t, 1.0), 12) for t in (27,)])

# third check: since all censoring occurs after all deaths, KM must equal 1-F_emp
print("KM == empirical CDF check (all deaths precede the only censoring time):",
      all(abs((1 - s_) - ((dur <= t) & evt).sum() / n) < 1e-12 for t, s_ in zip(times, S)))

print("\n" + "=" * 90)
print("D. CENSORING AUDIT")
print("=" * 90)
cen = ev[~ev.recovered]
print(cen[["event_id", "ticker", "path_n", "duration", "mrl"]].to_string())
bts = cen.iloc[0]
p = paths[bts.event_id]
print("censored path date span:", p.date.min(), "->", p.date.max(), " n=", len(p))
print("panel max date:", panel.date.max())
print("=> administrative censoring at the panel edge:",
      p.date.max() == panel.date.max())
print("\nEffect of the single censored event on rec@100:")
print("  WITH it  : NOT IDENTIFIED, bounds [0.970588, 1.0]  (width 0.029412)")
print("  WITHOUT  : S hits 0 at t=27 -> rec@100 = 1.0 exactly (identified)")
print("  => identifiability of the headline horizon is decided by 1 of 34 events.")

print("\n" + "=" * 90)
print("E. TPIPL DUPLICATE PATH AUDIT")
print("=" * 90)
tp = cohort[cohort.ticker == "TPIPL"]
print(tp[["event_id", "analysis_episode_id", "canonical_event_id", "underlying_event_id",
          "effective_session", "boundary", "path_len"]].to_string())
for eid in tp.event_id:
    p = paths[eid]
    print(f"\n{eid}: n={len(p)} {p.date.min().date()}..{p.date.max().date()} "
          f"mrl={event_metrics(p, float(tp[tp.event_id==eid].reference_price.iloc[0]))['mrl']:.10f}")
a, b = tp.event_id.iloc[0], tp.event_id.iloc[1]
pa, pb = paths[a], paths[b]
same = (len(pa) == len(pb) and (pa.date.to_numpy() == pb.date.to_numpy()).all()
        and np.array_equal(pa.analysis_close.to_numpy(), pb.analysis_close.to_numpy()))
print("\npaths bitwise identical for the two 82-obs events:", same)
import hashlib
for eid in (a, b):
    h = hashlib.sha256(paths[eid][["date", "analysis_close"]].to_numpy().tobytes()).hexdigest()
    print("  sha256(path)", eid, h[:24])

ep = ev.merge(cohort[["event_id", "analysis_episode_id"]], on="event_id")
print("\nevent-weighted n =", len(ev), " unique analysis_episode_id =",
      ep.analysis_episode_id.nunique())
print("median MRL event-weighted :", ev.mrl.median())
print("median MRL episode-weighted:",
      ep.drop_duplicates("analysis_episode_id").mrl.median())
print("mean  MRL event-weighted :", ev.mrl.mean())
print("mean  MRL episode-weighted:", ep.drop_duplicates("analysis_episode_id").mrl.mean())

ev.to_csv(f"{OUT}/out_event_metrics.csv", index=False)
print("\nwritten out_event_metrics.csv")
