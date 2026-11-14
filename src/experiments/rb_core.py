"""Core loaders and estimators for the PAKDD 2027 robustness package.

Estimator definitions are byte-equivalent to the frozen `vdq.estimands` module
(MRL / first-passage recovery / KM / RMST / relapse) so that any difference in
results is attributable to the perturbation under study, never to a redefinition.
An independent RMST integrator is also supplied for cross-checking.
"""
from __future__ import annotations

# --------------------------------------------------------------------------- #
# Containerisation shim. Added by scripts/port_experiments.py.
# The experiment logic below is byte-identical to the executed original; only the
# absolute Windows path literals are resolved through the environment so the same
# script runs from an authorised read-only mount inside the container.
# --------------------------------------------------------------------------- #
import os as _os
from pathlib import Path as _Path

REPO = _Path(_os.environ.get("VDQ_REPOSITORY") or r"K:/VSEF NEW PAPER")
RELEASE = _Path(_os.environ.get("VDQ_RELEASE") or REPO / "paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
RWORK = _Path(_os.environ.get("VDQ_ROBUSTNESS_WORK") or r"K:/PAKDD27_ROBUSTNESS_20261113")
FINAL_WORK = _Path(_os.environ.get("VDQ_FINAL_WORK") or RWORK)
AUDIT_LEDGER = _Path(_os.environ.get("VDQ_AUDIT_LEDGER") or REPO / "PAKDD2027_AUDIT_20261112/logs/event_audit_full.csv")
RELEASE_SCRIPTS = RELEASE / "scripts"
# --------------------------------------------------------------------------- #

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(str(RELEASE))
WORK = Path(str(RWORK))
FINAL = "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"
B0 = "B0_ORIGINAL_FROZEN"
H = (20, 40, 60, 100)
Z = 1.959963984540054
CLOCK_CLASSES = {"VALID_TRADED_OBSERVATION", "VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE"}
REPS = 2000
SEED = 2026110301


def truth(v):
    return str(v).lower() in {"true", "yes", "1"}


def date(v):
    return pd.to_datetime(v, errors="coerce")


# ---------------------------------------------------------------- estimators
def path_outcome(closes, ref, relapse_window=20, relapse_threshold=0.95) -> dict:
    closes = np.asarray(closes, float)
    rel = closes / ref - 1.0
    hit = np.flatnonzero(closes >= ref)
    rec = int(hit[0]) + 1 if len(hit) else None
    d = {
        "c_full": len(closes), "mrl_full": float(rel.min()), "t_bottom": int(np.argmin(rel)) + 1,
        "recovered": rec is not None, "rec_obs": rec, "duration": rec if rec else len(closes),
        "first_obs_rel": float(rel[0]),
    }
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
    dur = np.asarray(dur, float)
    ev = np.asarray(ev, bool).astype(int)
    rows, s, gw = [], 1.0, 0.0
    for t in np.unique(dur):
        n = int((dur >= t).sum())
        e = int(ev[dur == t].sum())
        c = int((dur == t).sum()) - e
        if e:
            s *= 1 - e / n
            if n > e:
                gw += e / (n * (n - e))
        rows.append((t, n, e, c, s, gw))
    return pd.DataFrame(rows, columns=["time", "n_risk", "events", "censored", "S", "greenwood_sum"])


def s_at(curve, h):
    c = curve[curve.time <= h]
    return float(c.S.iloc[-1]) if len(c) else 1.0


def identifiable(curve, h) -> bool:
    return bool(h <= curve.time.max() or float(curve.S.iloc[-1]) == 0.0)


def rmst(curve, tau) -> float:
    t = np.r_[0.0, curve.time.to_numpy(float)]
    s = np.r_[1.0, curve.S.to_numpy(float)]
    keep = t <= tau
    t, s = np.r_[t[keep], tau], s[keep]
    return float(np.sum(s * np.diff(t)))


def loglog_ci(curve, h):
    c = curve[(curve.time <= h) & (curve.events > 0)]
    if not len(c):
        return 1.0, 1.0
    s, g = float(c.S.iloc[-1]), float(c.greenwood_sum.iloc[-1])
    if s <= 0 or s >= 1:
        return s, s
    se = np.sqrt(g) / abs(np.log(s))
    return float(s ** np.exp(Z * se)), float(s ** np.exp(-Z * se))


def rmst_independent(dur, ev, tau) -> float:
    """Independent RMST: product-limit survival rebuilt from scratch and integrated.

    Rebuilds S(t) from the raw durations without calling km(), and integrates the
    right-continuous step function by exact rectangles on its own breakpoints
    (no fixed integer grid, so a grid-aliasing error cannot be shared).
    """
    dur = np.asarray(dur, float)
    ev = np.asarray(ev, bool).astype(int)
    order = np.argsort(dur)
    dur, ev = dur[order], ev[order]
    times = np.unique(dur)
    n = len(dur)
    S, at_risk = 1.0, n
    surv = [(0.0, 1.0)]
    for t in times:
        d = int(ev[dur == t].sum())
        c = int((dur == t).sum()) - d
        if d:
            S *= 1.0 - d / at_risk
            surv.append((float(t), S))
        at_risk -= d + c
    area = 0.0
    for i in range(len(surv)):
        t0, s0 = surv[i]
        t1 = surv[i + 1][0] if i + 1 < len(surv) else np.inf
        t1 = min(t1, tau)
        if t1 > t0:
            area += s0 * (t1 - t0)
        if t0 >= tau:
            break
    return float(area)


def summarize(o: pd.DataFrame) -> dict:
    if o.empty:
        return {"n": 0, "securities": 0}
    c = km(o.duration, o.recovered)
    r = {"n": len(o), "securities": int(o.security_id.nunique()),
         "recurrent_securities": int((o.groupby("security_id").size() > 1).sum()),
         "recoveries": int(o.recovered.sum()), "censored": int((~o.recovered).sum()),
         "censored_next_shock": int((o.censor == "NEXT_PRIMARY_SHOCK").sum()),
         "censored_admin": int((o.censor == "ADMINISTRATIVE_END").sum()),
         "censored_discontinuity": int((o.censor == "PRICE_DISCONTINUITY").sum()),
         "recovered_at_obs1": int((o.rec_obs == 1).sum()), "never_below_ref": int((o.mrl_full >= 0).sum()),
         "mrl_full_mean": float(o.mrl_full.mean()),
         "mrl_full_median": float(o.mrl_full.median()), "mrl_full_q25": float(o.mrl_full.quantile(.25)),
         "mrl_full_q75": float(o.mrl_full.quantile(.75)), "mrl_full_sd": float(o.mrl_full.std(ddof=1)) if len(o) > 1 else np.nan,
         "mrl_full_min": float(o.mrl_full.min()), "mrl_full_max": float(o.mrl_full.max()),
         "t_bottom_median": float(o.t_bottom.median()),
         "t_bottom_q25": float(o.t_bottom.quantile(.25)), "t_bottom_q75": float(o.t_bottom.quantile(.75)),
         "relapse_n": int(o.relapse.sum()), "relapse_den": int(o.relapse_elig.sum()),
         "relapse_incomplete_followup": int((o.recovered & ~o.relapse_elig).sum()),
         "path_obs_total": int(o.c_full.sum()), "path_obs_median": float(o.c_full.median()),
         "median_duration": float(o.duration.median())}
    r["relapse_rate"] = r["relapse_n"] / r["relapse_den"] if r["relapse_den"] else np.nan
    last = c.iloc[-1]
    r["km_t_max"] = float(last.time)
    r["km_S_at_t_max"] = float(last.S)
    r["km_n_risk_at_t_max"] = int(last.n_risk)
    r["km_survival_reaches_zero"] = bool(float(last.S) == 0.0)
    for h in H:
        r[f"risk_{h}"] = int((o.duration >= h).sum())
        r[f"rec_by_{h}"] = int((o.recovered & (o.rec_obs <= h)).sum())
        r[f"cens_before_{h}"] = int((~o.recovered & (o.duration < h)).sum())
        ok = identifiable(c, h)
        r[f"km_rec_{h}_identifiable"] = ok
        r[f"km_rec_{h}"] = 1 - s_at(c, h) if ok else np.nan
        r[f"km_rec_{h}_bound_lo"] = 1 - s_at(c, h) if ok else 1 - float(last.S)
        r[f"km_rec_{h}_bound_hi"] = 1 - s_at(c, h) if ok else 1.0
        lo, hi = loglog_ci(c, h) if ok else (np.nan, np.nan)
        r[f"km_rec_{h}_ci_lo"], r[f"km_rec_{h}_ci_hi"] = 1 - hi, 1 - lo
        r[f"mrl_{h}_median"] = float(o[f"mrl_{h}"].median())
    r["rmst100_identifiable"] = identifiable(c, 100)
    r["rmst100"] = rmst(c, 100) if r["rmst100_identifiable"] else np.nan
    tm = float(last.time)
    r["rmst_to_t_max"] = rmst(c, min(tm, 100))
    r["rmst100_bound_lo"] = r["rmst100"] if r["rmst100_identifiable"] else rmst(c, tm)
    r["rmst100_bound_hi"] = (r["rmst100"] if r["rmst100_identifiable"]
                             else rmst(c, tm) + float(last.S) * (100 - tm))
    r["rmst20"] = rmst(c, 20) if identifiable(c, 20) else np.nan
    r["rmst40"] = rmst(c, 40) if identifiable(c, 40) else np.nan
    r["rmst60"] = rmst(c, 60) if identifiable(c, 60) else np.nan
    for k, hh in (("rmst20", 20), ("rmst40", 40), ("rmst60", 60), ("rmst100", 100)):
        r[k + "_independent"] = rmst_independent(o.duration, o.recovered, hh) if identifiable(c, hh) else np.nan
    return r


def cluster_bootstrap(o: pd.DataFrame, reps=REPS, seed=SEED, horizons=(20, 40, 60, 100), return_draws=False):
    rng = np.random.default_rng(seed)
    secs = sorted(o.security_id.unique())
    groups = {s: g for s, g in o.groupby("security_id")}
    rec = {h: [] for h in horizons}
    mrl, med = [], []
    skipped = {h: 0 for h in horizons}
    draws = []
    for _ in range(reps):
        draw = pd.concat([groups[s] for s in rng.choice(secs, size=len(secs), replace=True)], ignore_index=True)
        c = km(draw.duration, draw.recovered)
        mrl.append(float(draw.mrl_full.median()))
        med.append(float(draw.mrl_full.mean()))
        row = {"mrl_median": mrl[-1], "mrl_mean": med[-1]}
        for h in horizons:
            if identifiable(c, h):
                v = 1 - s_at(c, h)
                rec[h].append(v)
                row[f"rec_{h}"] = v
            else:
                skipped[h] += 1
                row[f"rec_{h}"] = np.nan
        draws.append(row)

    def q(a):
        return (float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))) if len(a) else (np.nan, np.nan)

    out = {"reps": reps, "seed": seed, "clusters": len(secs), "events": len(o),
           "mrl_median_ci": q(mrl), "mrl_mean_ci": q(med),
           "skipped": {f"rec_{h}": skipped[h] for h in horizons},
           "valid_draws": {f"rec_{h}": len(rec[h]) for h in horizons}}
    for h in horizons:
        out[f"rec_{h}_ci"] = q(rec[h])
        out[f"rec_{h}_median"] = float(np.median(rec[h])) if rec[h] else np.nan
    if return_draws:
        out["_draws"] = pd.DataFrame(draws)
    return out


# ---------------------------------------------------------------- loaders
def load_prices():
    p = pd.read_parquet(ROOT / "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet")
    p["date"] = pd.to_datetime(p["date"])
    return p


def load_cohort():
    c = pd.read_parquet(ROOT / "FINAL_ANALYTICAL_COHORT.parquet")
    for col in ("effective_session", "boundary", "reference_date", "discontinuity_date"):
        c[col] = pd.to_datetime(c[col])
    return c


def load_outcomes():
    o = pd.read_csv(ROOT / "FINAL_EVENT_LEVEL_OUTCOMES.csv")
    for col in ("recovered", "relapse_elig", "relapse"):
        o[col] = o[col].map(truth)
    for col in ("first_date", "last_date", "reference_date", "effective_session", "boundary"):
        o[col] = pd.to_datetime(o[col])
    num = [c for c in o.columns if o[c].dtype == object and c not in
           {"event_id", "security_id", "market", "ticker", "family", "censor", "boundary_event_id",
            "analysis_episode_id", "evidence_tier", "underlying_event_id", "condition", "engine_condition"}]
    for col in num:
        o[col] = pd.to_numeric(o[col], errors="coerce")
    return o


def final_outcomes(o=None):
    o = load_outcomes() if o is None else o
    return o[o.condition == FINAL].reset_index(drop=True)


def observed_path(g, eff, boundary, clock=True, corporate=True):
    p = g[g.date > date(eff)]
    if pd.notna(date(boundary)):
        p = p[p.date < date(boundary)]
    if corporate:
        ca = p[p.validity_class.eq("CORPORATE_ACTION_UNRESOLVED")]
        if len(ca):
            p = p[p.date < ca.date.iloc[0]]
    if clock:
        p = p[p.validity_class.isin(CLOCK_CLASSES)]
    return p.sort_values("date").reset_index(drop=True)


def mrl(path, reference):
    return float((path.analysis_close.to_numpy(float) / float(reference) - 1).min()) if len(path) else np.nan


def dump_json(obj, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False, default=str), encoding="utf-8")


def dump_csv(df, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8-sig")
