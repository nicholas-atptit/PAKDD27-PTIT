"""Frozen estimand definitions (unchanged): MRL, time to first bottom, first-passage recovery,
Kaplan-Meier, RMST100, relapse. Implemented independently of the project code."""
from __future__ import annotations

import numpy as np
import pandas as pd

H = (20, 40, 60, 100)
Z = 1.959963984540054


def path_outcome(closes: np.ndarray, ref: float, relapse_window: int = 20, relapse_threshold: float = 0.95) -> dict:
    rel = closes / ref - 1.0
    hit = np.flatnonzero(closes >= ref)
    rec = int(hit[0]) + 1 if len(hit) else None
    d = {"c_full": len(closes), "mrl_full": float(rel.min()), "t_bottom": int(np.argmin(rel)) + 1,
         "recovered": rec is not None, "rec_obs": rec, "duration": rec if rec else len(closes), "first_obs_rel": float(rel[0])}
    for h in H:
        d[f"mrl_{h}"] = float(rel[:h].min())
    if rec:
        f = closes[rec: rec + relapse_window]
        b = np.flatnonzero(f < relapse_threshold * ref)
        d["relapse_elig"], d["relapse"], d["post_rec_n"] = bool(len(b)) or len(f) >= relapse_window, bool(len(b)), len(f)
    else:
        d["relapse_elig"], d["relapse"], d["post_rec_n"] = False, False, 0
    return d


def km(dur, ev) -> pd.DataFrame:
    dur, ev = np.asarray(dur, float), np.asarray(ev, int)
    rows, s, gw = [], 1.0, 0.0
    for t in np.unique(dur):
        n = int((dur >= t).sum()); e = int(ev[dur == t].sum()); c = int((dur == t).sum()) - e
        if e:
            s *= 1 - e / n
            if n > e:
                gw += e / (n * (n - e))
        rows.append((t, n, e, c, s, gw))
    return pd.DataFrame(rows, columns=["time", "n_risk", "events", "censored", "S", "greenwood_sum"])


def s_at(curve: pd.DataFrame, h: float) -> float:
    """KM survival at h with carry-forward (pre-1.2.0 behaviour). Use only where identifiable(curve, h)."""
    c = curve[curve.time <= h]
    return float(c.S.iloc[-1]) if len(c) else 1.0


def identifiable(curve: pd.DataFrame, h: float) -> bool:
    """S(h) is identified iff h <= largest observed time, or the KM estimate has already reached zero.

    If the largest observed time is a censoring with S > 0, the risk set is exhausted by censoring and
    S(t) is not identified for t beyond it (VDQ-QC-1.2.0 estimand-identifiability fix)."""
    return bool(h <= curve.time.max() or float(curve.S.iloc[-1]) == 0.0)


def tail_diagnostics(curve: pd.DataFrame) -> dict:
    last = curve.iloc[-1]
    return {"t_max": float(last.time), "S_at_t_max": float(last.S), "n_risk_at_t_max": int(last.n_risk),
            "t_max_type": "EVENT" if last.events > 0 and last.censored == 0 else ("CENSORING" if last.events == 0 else "EVENT_AND_CENSORING"),
            "survival_reaches_zero": bool(float(last.S) == 0.0),
            "risk_set_exhausted_by": "SURVIVAL_ZERO" if float(last.S) == 0.0 else "CENSORING_WITH_POSITIVE_SURVIVAL"}


def loglog_ci(curve: pd.DataFrame, h: float) -> tuple[float, float]:
    c = curve[(curve.time <= h) & (curve.events > 0)]
    if not len(c):
        return (1.0, 1.0)
    s, g = float(c.S.iloc[-1]), float(c.greenwood_sum.iloc[-1])
    if s <= 0 or s >= 1:
        return (s, s)
    se = np.sqrt(g) / abs(np.log(s))
    return (s ** np.exp(Z * se), s ** np.exp(-Z * se))


def rmst(curve: pd.DataFrame, tau: float) -> float:
    t = np.r_[0.0, curve.time.to_numpy(float)]
    s = np.r_[1.0, curve.S.to_numpy(float)]
    keep = t <= tau
    t, s = np.r_[t[keep], tau], s[keep]
    return float(np.sum(s * np.diff(t)))


def summarize(o: pd.DataFrame) -> dict:
    if o.empty:
        return {"n": 0}
    c = km(o.duration, o.recovered)
    r = {"n": len(o), "securities": int(o.security_id.nunique()),
         "recurrent_securities": int((o.groupby("security_id").size() > 1).sum()),
         "recoveries": int(o.recovered.sum()), "censored": int((~o.recovered).sum()),
         "censored_next_shock": int((o.censor == "NEXT_PRIMARY_SHOCK").sum()),
         "censored_admin": int((o.censor == "ADMINISTRATIVE_END").sum()),
         "censored_discontinuity": int((o.censor == "PRICE_DISCONTINUITY").sum()),
         "recovered_at_obs1": int((o.rec_obs == 1).sum()), "never_below_ref": int((o.mrl_full >= 0).sum()),
         "mrl_full_median": float(o.mrl_full.median()), "mrl_full_q25": float(o.mrl_full.quantile(.25)),
         "mrl_full_q75": float(o.mrl_full.quantile(.75)), "t_bottom_median": float(o.t_bottom.median()),
         "t_bottom_q25": float(o.t_bottom.quantile(.25)), "t_bottom_q75": float(o.t_bottom.quantile(.75)),
         "relapse_n": int(o.relapse.sum()), "relapse_den": int(o.relapse_elig.sum()),
         "relapse_incomplete_followup": int((o.recovered & ~o.relapse_elig).sum()),
         "path_obs_total": int(o.c_full.sum()), "path_obs_median": float(o.c_full.median())}
    r["relapse_rate"] = r["relapse_n"] / r["relapse_den"] if r["relapse_den"] else np.nan
    tail = tail_diagnostics(c)
    r.update({f"km_{k}": v for k, v in tail.items()})
    for h in H:
        r[f"risk_{h}"] = int((o.duration >= h).sum())
        r[f"rec_by_{h}"] = int((o.recovered & (o.rec_obs <= h)).sum())
        r[f"cens_before_{h}"] = int((~o.recovered & (o.duration < h)).sum())
        ok = identifiable(c, h)
        r[f"km_rec_{h}_identifiable"] = ok
        r[f"km_rec_{h}_carry_forward_unvalidated"] = 1 - s_at(c, h)  # pre-1.2.0 value, retained for audit only
        r[f"km_rec_{h}"] = 1 - s_at(c, h) if ok else np.nan
        # if not identified, recovery by h is only bounded: [1 - S(t_max), 1]
        r[f"km_rec_{h}_bound_lo"] = 1 - s_at(c, h) if ok else 1 - tail["S_at_t_max"]
        r[f"km_rec_{h}_bound_hi"] = 1 - s_at(c, h) if ok else 1.0
        lo, hi = loglog_ci(c, h) if ok else (np.nan, np.nan)
        r[f"km_rec_{h}_ci_lo"], r[f"km_rec_{h}_ci_hi"] = 1 - hi, 1 - lo
        r[f"mrl_{h}_median"] = float(o[f"mrl_{h}"].median())
    r["rmst100_frozen_support_rule"] = bool((o.duration >= 100).any())
    r["rmst100_identifiable"] = identifiable(c, 100)
    r["rmst100"] = rmst(c, 100) if r["rmst100_identifiable"] else np.nan
    tm = tail["t_max"]
    r["rmst_to_t_max"] = rmst(c, min(tm, 100))
    r["rmst100_bound_lo"] = r["rmst100"] if r["rmst100_identifiable"] else rmst(c, tm)
    r["rmst100_bound_hi"] = r["rmst100"] if r["rmst100_identifiable"] else rmst(c, tm) + tail["S_at_t_max"] * (100 - tm)
    r["rmst100_support_risk_at_100"] = r["risk_100"]
    return r


def cluster_bootstrap(o: pd.DataFrame, reps: int, seed: int, horizon: float = 100) -> dict:
    """Exploratory security-cluster bootstrap (resample securities with replacement).
    Recovery is bootstrapped at `horizon`; draws in which S(horizon) is not identified are counted and skipped."""
    rng = np.random.default_rng(seed)
    secs = o.security_id.unique()
    groups = {s: g for s, g in o.groupby("security_id")}
    rec, mrl, skipped = [], [], 0
    for _ in range(reps):
        draw = pd.concat([groups[s] for s in rng.choice(secs, size=len(secs), replace=True)], ignore_index=True)
        c = km(draw.duration, draw.recovered)
        mrl.append(draw.mrl_full.median())
        if identifiable(c, horizon):
            rec.append(1 - s_at(c, horizon))
        else:
            skipped += 1
    q = lambda a: (float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))) if len(a) else (np.nan, np.nan)
    return {"reps": reps, "seed": seed, "horizon": horizon, "rec_ci": q(rec), "rec_draws_not_identified": skipped,
            "mrl_median_ci": q(mrl)}
