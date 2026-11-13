"""Phase 2 / F-02: full 34-event vs 33-episode sensitivity analysis.

Estimator is validated against the sealed release's own published values before
being applied to the deduplicated unit.
"""
import json
import os

import numpy as np
import pandas as pd

REL = r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
AUD = r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112"
H = (20, 40, 60, 100)
SEED = 2026110301
REPS = 2000

out = pd.read_csv(os.path.join(REL, "FINAL_EVENT_LEVEL_OUTCOMES.csv"))
F = out[out.condition == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"].copy()
F = F.sort_values("event_id").reset_index(drop=True)


def km_curve(dur, ev):
    dur = np.asarray(dur, float)
    ev = np.asarray(ev, int)
    rows, s = [], 1.0
    for t in np.unique(dur):
        n = int((dur >= t).sum())
        e = int(ev[dur == t].sum())
        c = int((dur == t).sum()) - e
        if e:
            s *= 1 - e / n
        rows.append((t, n, e, c, s))
    return pd.DataFrame(rows, columns=["time", "n_risk", "events", "censored", "S"])


def recovery_at(d, h):
    """Recovery@h = 1 - S_KM(h); None when not identified (release rule)."""
    ev = d.recovered.fillna(False).astype(int).to_numpy()
    dur = d.duration.astype(float).to_numpy()
    c = km_curve(dur, ev)
    sub = c[c.time <= h]
    S = float(sub.S.iloc[-1]) if len(sub) else 1.0
    tmax, tS = float(c.time.max()), float(c.S.iloc[-1])
    ident = bool(h <= tmax or tS == 0.0)
    return ((1 - S) if ident else None), int((dur >= h).sum()), ident, c


def rmst_at(d, h):
    ev = d.recovered.fillna(False).astype(int).to_numpy()
    dur = d.duration.astype(float).to_numpy()
    c = km_curve(dur, ev)
    tmax, tS = float(c.time.max()), float(c.S.iloc[-1])
    ident = bool(h <= tmax or tS == 0.0)
    if not ident:
        return None, ident, c
    grid = np.arange(0, h + 1, dtype=float)
    S = 1.0
    vals = []
    for t in grid:
        sub = c[c.time <= t]
        vals.append(float(sub.S.iloc[-1]) if len(sub) else 1.0)
    return float(np.trapezoid(vals, grid)), ident, c


def stats_table(d, label):
    ev = d.recovered.fillna(False).astype(int).to_numpy()
    dur = d.duration.astype(float).to_numpy()
    c = km_curve(dur, ev)
    r = {
        "cohort": label,
        "n_events": len(d),
        "n_securities": d.security_id.nunique(),
        "n_episodes": d.analysis_episode_id.nunique(),
        "recurrent_securities": int((d.groupby("security_id").size() > 1).sum()),
        "mrl_median": float(d.mrl_full.median()),
        "mrl_mean": float(d.mrl_full.mean()),
        "mrl_q25": float(d.mrl_full.quantile(0.25)),
        "mrl_q75": float(d.mrl_full.quantile(0.75)),
        "mrl_min": float(d.mrl_full.min()),
        "mrl_max": float(d.mrl_full.max()),
        "path_obs_total": int(d.c_full.sum()),
        "path_obs_median": float(d.c_full.median()),
        "censored_admin": int((d.censor == "ADMINISTRATIVE_END").sum()),
        "recovered_n": int(d.recovered.fillna(False).sum()),
        "relapse_n": int(d.relapse.fillna(False).sum()),
        "relapse_den": int(d.relapse_elig.fillna(False).sum()),
        "km_t_max": float(c.time.max()),
        "km_S_at_t_max": float(c.S.iloc[-1]),
        "km_n_risk_at_t_max": int(c.n_risk.iloc[-1]),
        "km_survival_zero": bool(float(c.S.iloc[-1]) == 0.0),
    }
    for h in H:
        v, risk, ident, _ = recovery_at(d, h)
        r[f"recovery_{h}"] = v
        r[f"risk_{h}"] = risk
        r[f"identified_{h}"] = ident
        rm, rident, _ = rmst_at(d, h)
        r[f"rmst_{h}"] = rm
        r[f"rmst_identified_{h}"] = rident
    return r, c


def cluster_bootstrap(d, reps=REPS, seed=SEED, h=100):
    """Security-cluster resample. Returns nonidentified-draw count and MRL CIs."""
    rng = np.random.default_rng(seed)
    secs = d.security_id.unique()
    groups = {s: d[d.security_id == s] for s in secs}
    nonid = 0
    meds, means = [], []
    for _ in range(reps):
        pick = rng.choice(secs, size=len(secs), replace=True)
        boot = pd.concat([groups[s] for s in pick], ignore_index=True)
        v, _, ident, _ = recovery_at(boot, h)
        if not ident:
            nonid += 1
        meds.append(float(boot.mrl_full.median()))
        means.append(float(boot.mrl_full.mean()))
    return {
        "reps": reps, "seed": seed, "horizon": h,
        "clusters": len(secs),
        "nonidentified_draws": nonid,
        "mrl_median_ci": [float(np.percentile(meds, 2.5)), float(np.percentile(meds, 97.5))],
        "mrl_mean_ci": [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))],
    }


# ---- validate estimator against published values -------------------------
b = pd.read_csv(os.path.join(REL, "BASELINE_VS_FINAL.csv")).set_index("condition")
pub = b.loc["FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"]
row34, c34 = stats_table(F, "AS_PUBLISHED_34_EVENTS")
print("=== ESTIMATOR VALIDATION (34 events vs published) ===")
val_ok = True
for h in H:
    pv = pub[f"km_rec_{h}"]
    mine = row34[f"recovery_{h}"]
    ok = (pd.isna(pv) and mine is None) or (not pd.isna(pv) and mine is not None
                                            and abs(mine - pv) < 1e-12)
    prisk = int(pub[f"risk_{h}"])
    pid = bool(pub[f"km_rec_{h}_identifiable"])
    ok = ok and prisk == row34[f"risk_{h}"] and pid == row34[f"identified_{h}"]
    val_ok &= ok
    print(f"  Recovery@{h:<3d} published={pv!s:<22s} mine={str(mine)[:20]:<22s} "
          f"risk {prisk}=={row34[f'risk_{h}']} ident {pid}=={row34[f'identified_{h}']}  {ok}")
print("ESTIMATOR VALIDATED:", val_ok)

# ---- episode-level -------------------------------------------------------
Fd = F.drop_duplicates("analysis_episode_id", keep="first")
row33, c33 = stats_table(Fd, "EPISODE_LEVEL_33")

print("\n=== 34 EVENTS vs 33 EPISODES ===")
cmp = pd.DataFrame([row34, row33]).set_index("cohort").T
print(cmp.to_string())

# ---- deltas --------------------------------------------------------------
deltas = []
for k in cmp.index:
    a, bb = cmp.loc[k, "AS_PUBLISHED_34_EVENTS"], cmp.loc[k, "EPISODE_LEVEL_33"]
    if isinstance(a, (int, float, np.floating, np.integer)) and isinstance(bb, (int, float, np.floating, np.integer)):
        if not (pd.isna(a) or pd.isna(bb)):
            deltas.append(dict(statistic=k, events_34=a, episodes_33=bb, delta=bb - a))
DEL = pd.DataFrame(deltas)

# ---- bootstrap -----------------------------------------------------------
print("\n=== SECURITY-CLUSTER BOOTSTRAP (does it keep TPIPL together?) ===")
boot34 = cluster_bootstrap(F, h=100)
boot33 = cluster_bootstrap(Fd, h=100)
sect = F[F.ticker == "TPIPL"].security_id.unique().tolist()
print("TPIPL security_id:", sect, "-> one cluster, so both rows always co-sampled")
print("34-event  nonidentified draws:", boot34["nonidentified_draws"],
      "| median CI:", [round(x, 6) for x in boot34["mrl_median_ci"]])
print("33-episode nonidentified draws:", boot33["nonidentified_draws"],
      "| median CI:", [round(x, 6) for x in boot33["mrl_median_ci"]])

# published bootstrap for comparison
pb = json.load(open(os.path.join(REL, "outputs", "SURVIVAL_CLUSTER_BOOTSTRAP.json")))
pbf = [x for x in pb if x["condition"] == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"
       and x["horizon"] == 100][0]
print("published final-cohort h=100 nonidentified draws:", pbf["nonidentified_draws"])

# ---- write ---------------------------------------------------------------
os.makedirs(os.path.join(AUD, "reproduced_outputs"), exist_ok=True)
cmp.to_csv(os.path.join(AUD, "reproduced_outputs", "episode_vs_event_stats.csv"))
DEL.to_csv(os.path.join(AUD, "reproduced_outputs", "episode_vs_event_deltas.csv"), index=False)
json.dump({"as_published": row34, "episode_level": row33,
           "bootstrap_34": boot34, "bootstrap_33": boot33,
           "published_bootstrap_h100_nonidentified": pbf["nonidentified_draws"],
           "estimator_validated": bool(val_ok),
           "dropped_episode_event": sorted(set(F.event_id) - set(Fd.event_id))},
          open(os.path.join(AUD, "logs", "f02_episode_sensitivity_full.json"), "w"),
          indent=2, default=str)
print("\nwritten: reproduced_outputs/episode_vs_event_stats.csv, _deltas.csv,",
      "logs/f02_episode_sensitivity_full.json")
