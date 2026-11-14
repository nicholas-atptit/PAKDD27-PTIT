"""Step 5: estimand-level attacks.
 - is 'recovery' a recovery at all? (trough vs recovery ordering)
 - recovery redefined from the trough (the economically meaningful clock)
 - release's own support floors vs the reported horizons
 - relapse with the release's exact definition
 - reference provenance / staleness
 - duplicate-path scan over all 34 events
"""
import sys, hashlib
import numpy as np
import pandas as pd

sys.path.insert(0, r"K:/PAKDD27_ROBUSTNESS_20261113/independent_review/scripts")
from indep_estimators import (load, event_metrics, km_curve, km_S_at, rmst_exact)

FROZEN = r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
OUT = r"K:/PAKDD27_ROBUSTNESS_20261113/independent_review"
panel, cohort, published = load()
VALID = {"VALID_TRADED_OBSERVATION", "VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE"}


def path_for(sid, eff, bnd):
    sub = panel[panel.security_id == sid].sort_values("date")
    m = sub["date"] > eff
    if pd.notna(bnd):
        m &= sub["date"] < bnd
    sub = sub[m]
    ca = sub[sub.validity_class == "CORPORATE_ACTION_UNRESOLVED"]
    if len(ca):
        sub = sub[sub["date"] < ca["date"].min()]
    return sub[sub.validity_class.isin(VALID)].reset_index(drop=True)


CB = cohort.set_index("event_id").reset_index()
LOOP = CB.set_index("event_id")
recs = []
for _, pr in published.iterrows():
    r = LOOP.loc[pr.event_id]
    p = path_for(r.security_id, r.effective_session, r.boundary)
    c = p.analysis_close.to_numpy(float)
    ref = float(r.reference_price)
    rel = c / ref - 1.0
    hit = np.flatnonzero(c >= ref)
    rec_obs = int(hit[0]) + 1 if len(hit) else None
    tb = int(np.argmin(rel)) + 1
    # recovery counted from the trough onward (economically meaningful clock)
    if rec_obs is None:
        rec2, dur2 = None, len(c)
    else:
        post = np.flatnonzero(c[tb - 1:] >= ref)
        rec2 = tb + int(post[0]) if len(post) else None
        dur2 = rec2 if rec2 is not None else len(c)
    recs.append(dict(event_id=pr.event_id, ticker=r.ticker, security_id=r.security_id,
                     n=len(c), mrl=float(rel.min()), t_bottom=tb, rec_obs=rec_obs,
                     recovered=rec_obs is not None,
                     duration=rec_obs if rec_obs else len(c),
                     rec_from_trough=rec2, dur_from_trough=dur2,
                     inverted=(rec_obs is not None and tb > rec_obs)))
E = pd.DataFrame(recs)

print("=" * 100)
print("N. IS 'RECOVERY' A RECOVERY?  (trough vs first-crossing ordering)")
print("=" * 100)
print(f"events with recovered=True and t_bottom > rec_obs (drawdown AFTER 'recovery'): "
      f"{E.inverted.sum()}/{len(E)}")
print(E[E.inverted][["ticker", "rec_obs", "t_bottom", "mrl"]].to_string(index=False))
print(f"\nshare 'recovered' at observation 1: {(E.rec_obs==1).mean():.4f}")
print("of those, how many go on to lose >5% at some later point:")
x = E[(E.rec_obs == 1) & (E.mrl < -0.05)]
print(f"  {len(x)}/{int((E.rec_obs==1).sum())} events "
      f"({', '.join(x.ticker)})")
print("\nworst cases: 'recovered at obs 1' yet maximum drawdown:")
print(E[E.rec_obs == 1].nsmallest(6, "mrl")[["ticker", "rec_obs", "t_bottom", "mrl"]]
      .to_string(index=False))

print("\n" + "=" * 100)
print("O. RECOVERY RECOMPUTED FROM THE TROUGH")
print("=" * 100)


def stats_from(dur, ev, label):
    dur = np.asarray(dur, float)
    ev = np.asarray(ev, bool)
    times, S, _ = km_curve(dur, ev)
    tmax = float(dur.max())
    Smax = km_S_at(times, S, tmax)
    o = dict(label=label, n=len(dur), recoveries=int(ev.sum()),
             tmax=tmax, S_tmax=Smax)
    for h in (20, 40, 60, 100):
        ident = (h <= tmax) or (Smax <= 0)
        o[f"rec{h}"] = 1 - km_S_at(times, S, h) if ident else np.nan
        o[f"rec{h}_ident"] = bool(ident)
        o[f"rec{h}_risk"] = int((dur >= h).sum())
    for tau in (20, 40, 60):
        o[f"rmst{tau}"] = rmst_exact(times, S, tau)
    return o


A = stats_from(E.duration, E.recovered, "AS_PUBLISHED (first crossing from ref)")
B = stats_from(E.dur_from_trough, E.recovered, "FROM_TROUGH (first crossing at/after trough)")
cmp = pd.DataFrame([A, B]).set_index("label").T
print(cmp.to_string())
print("\n  consequence: the published Recovery@20 (0.9412) measures 'the first")
print("  post-event close was not below the pre-event reference', not recovery")
print("  from a decline. Re-anchoring on the trough gives",
      f"{B['rec20']:.4f} at 20 obs and {B['rec40']:.4f} at 40 obs.")

print("\n" + "=" * 100)
print("P. THE RELEASE'S OWN SUPPORT FLOORS vs THE REPORTED HORIZONS")
print("=" * 100)
sup = pd.read_csv(f"{FROZEN}/SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv")
f = sup[sup.condition == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"]
print(f[["horizon", "at_risk_start", "at_risk_security_clusters", "identified",
         "recovery", "minimum_risk_floor", "minimum_security_floor",
         "presentation_support", "precision_status"]].to_string(index=False))
print("\n  => horizons 20/40/60/100 are flagged presentation_support=False")
print("     (SPARSE_RISK_SET_SECONDARY_DIAGNOSTIC_ONLY) by the frozen release")
print("     itself.  Only horizons 1 and 2 pass the release's own floor.")

print("\n" + "=" * 100)
print("Q. RELAPSE WITH THE RELEASE'S EXACT DEFINITION")
print("=" * 100)
print("definition (vdq/estimands.py): within 20 obs after recovery, any close < 0.95*ref;")
print("eligible if a relapse is found OR >=20 post-recovery observations exist.")
rel = []
for _, pr in published.iterrows():
    r = LOOP.loc[pr.event_id]
    p = path_for(r.security_id, r.effective_session, r.boundary)
    c = p.analysis_close.to_numpy(float)
    ref = float(r.reference_price)
    hit = np.flatnonzero(c >= ref)
    if not len(hit):
        continue
    rec = int(hit[0]) + 1
    fwd = c[rec: rec + 20]
    b = np.flatnonzero(fwd < 0.95 * ref)
    rel.append(dict(ticker=r.ticker, event_id=pr.event_id, relapse=len(b) > 0,
                    post_rec_n=len(fwd),
                    elig=(len(b) > 0) or len(fwd) >= 20))
R = pd.DataFrame(rel)
print(f"  my relapse_n={int(R.relapse.sum())} relapse_den={int(R.elig.sum())} "
      f"rate={R.relapse.sum()/R.elig.sum():.4f}")
print(f"  published   relapse_n=7 relapse_den=31 rate=0.2258")
print(f"  missing (recovered & ~elig): {R[~R.elig].ticker.tolist()}")

print("\n" + "=" * 100)
print("R. REFERENCE PRICE PROVENANCE")
print("=" * 100)
print(LOOP.loc[published.event_id, ["reference_class",
       "reference_staleness_sessions"]].value_counts().to_string())
print("\n  reference lag (trading rows between reference_date and effective_session):")
lag = []
for _, pr in published.iterrows():
    r = LOOP.loc[pr.event_id]
    s = panel[(panel.security_id == r.security_id) & (panel.date > r.reference_date)
              & (panel.date <= r.effective_session)]
    lag.append(len(s))
print(pd.Series(lag).value_counts().sort_index().to_string())

print("\n" + "=" * 100)
print("S. DUPLICATE PATH SCAN (all 34)")
print("=" * 100)
sigs = {}
for _, pr in published.iterrows():
    r = LOOP.loc[pr.event_id]
    p = path_for(r.security_id, r.effective_session, r.boundary)
    h = hashlib.sha256(np.r_[p.date.to_numpy().astype("datetime64[D]").astype(np.int64),
                             p.analysis_close.to_numpy(float)].tobytes()).hexdigest()
    sigs.setdefault(h, []).append((r.ticker, pr.event_id, len(p)))
dups = {k: v for k, v in sigs.items() if len(v) > 1}
print(f"  distinct path hashes: {len(sigs)} for {len(published)} events")
for k, v in dups.items():
    print("  DUPLICATE:", v)
print("  (identical date+close sequences => identical observation of the same market object)")

E.to_csv(f"{OUT}/out_recovery_clock.csv", index=False)
pd.DataFrame([A, B]).to_csv(f"{OUT}/out_recovery_clock_stats.csv", index=False)
print("\nwritten.")
