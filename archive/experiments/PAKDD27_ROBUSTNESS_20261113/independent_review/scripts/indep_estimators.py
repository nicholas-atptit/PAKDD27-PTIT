"""
Independent re-implementation of the frozen estimators for the PAKDD 2027
financial-event study.  NOTHING here is imported from the project codebase;
everything is rebuilt from the raw price panel + cohort metadata.

Definitions used (as specified in the frozen protocol):
  path        : prices strictly AFTER effective_session, strictly BEFORE boundary
                (boundary NaN -> no upper cut), truncated at the first
                CORPORATE_ACTION_UNRESOLVED observation for that security,
                restricted to validity_class in
                {VALID_TRADED_OBSERVATION, VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE}
  r_t         : analysis_close_t / reference_price - 1
  MRL         : min_t r_t over the observed path
  recovery    : first t (1-indexed) with close_t >= reference_price
  duration    : rec_obs if recovered else len(path)          (censored)
  KM          : standard product-limit on (duration, recovered)
  RMST(tau)   : exact integral of the right-continuous KM step function, 0..tau
"""
import numpy as np
import pandas as pd

FROZEN = r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
VALID = {"VALID_TRADED_OBSERVATION", "VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE"}
COND = "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"


def load():
    panel = pd.read_parquet(f"{FROZEN}/E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet")
    cohort = pd.read_parquet(f"{FROZEN}/FINAL_ANALYTICAL_COHORT.parquet")
    cohort = cohort[cohort.condition == COND].copy()
    ev = pd.read_csv(f"{FROZEN}/FINAL_EVENT_LEVEL_OUTCOMES.csv")
    ev = ev[ev.condition == COND].copy()
    return panel, cohort, ev


def build_paths(panel, cohort, boundary_col="boundary", drop_after_discontinuity=True):
    """Return dict event_id -> DataFrame(sorted by date) of the analysis path."""
    out = {}
    for _, row in cohort.iterrows():
        sid = row["security_id"]
        sub = panel[panel.security_id == sid].sort_values("date")
        eff = row["effective_session"]
        bnd = row[boundary_col] if boundary_col in row.index else row["boundary"]
        m = sub["date"] > eff
        if pd.notna(bnd):
            m &= sub["date"] < bnd
        sub = sub[m]
        if drop_after_discontinuity:
            ca = sub[sub.validity_class == "CORPORATE_ACTION_UNRESOLVED"]
            if len(ca):
                sub = sub[sub["date"] < ca["date"].min()]
        sub = sub[sub.validity_class.isin(VALID)]
        out[row["event_id"]] = sub.reset_index(drop=True)
    return out


def event_metrics(path, ref):
    """MRL, t_bottom, recovered, rec_obs, duration for one path."""
    c = path["analysis_close"].to_numpy(float)
    n = len(c)
    if n == 0:
        return dict(path_n=0, mrl=np.nan, t_bottom=np.nan, recovered=False,
                    rec_obs=np.nan, duration=0)
    r = c / ref - 1.0
    mrl = float(r.min())
    t_bottom = int(np.argmin(r)) + 1          # 1-indexed, first occurrence
    hit = np.nonzero(c >= ref)[0]
    if len(hit):
        rec_obs = int(hit[0]) + 1
        return dict(path_n=n, mrl=mrl, t_bottom=t_bottom, recovered=True,
                    rec_obs=rec_obs, duration=rec_obs)
    return dict(path_n=n, mrl=mrl, t_bottom=t_bottom, recovered=False,
                rec_obs=np.nan, duration=n)


def horizon_mrl(c, ref, h):
    """MRL on the first h observations; complete=False if the path is shorter."""
    arr = c[:h]
    if len(arr) == 0:
        return np.nan, False
    return float((arr / ref - 1.0).min()), bool(len(c) >= h)


def km_curve(durations, events):
    """Product-limit estimator. Returns (times, S) at observed death times.

    S is right-continuous; S(t) = prod over t_j <= t of (1 - d_j/n_j).
    Censoring at time c removes the subject from the risk set *after* c.
    """
    dur = np.asarray(durations, float)
    ev = np.asarray(events, bool)
    times = np.unique(dur)
    S, s = [], 1.0
    n_risk_at = []
    for t in times:
        n_j = int((dur >= t).sum())            # at risk just before t
        d_j = int(((dur == t) & ev).sum())
        if d_j:
            s *= (1.0 - d_j / n_j)
        S.append(s)
        n_risk_at.append(n_j)
    return np.asarray(times), np.asarray(S), np.asarray(n_risk_at)


def km_S_at(times, S, t):
    """Right-continuous evaluation of the step function."""
    if len(times) == 0:
        return 1.0
    idx = np.searchsorted(times, t, side="right") - 1
    return 1.0 if idx < 0 else float(S[idx])


def km_risk_at(durations, t):
    return int((np.asarray(durations, float) >= t).sum())


def rmst_exact(times, S, tau, S0=1.0):
    """Exact integral of the right-continuous step function over [0, tau].

    S(u) = S0 on [0, t_1), S(t_j) on [t_j, t_{j+1}).
    Only breakpoints inside (0, tau] matter; the tail [t_last, tau] uses S(t_last).
    """
    tt = np.asarray(times, float)
    ss = np.asarray(S, float)
    keep = tt <= tau
    tt, ss = tt[keep], ss[keep]
    if len(tt) == 0:
        return float(S0 * tau)
    edges = np.concatenate([[0.0], tt, [tau]])
    vals = np.concatenate([[S0], ss])          # value on [edge_i, edge_{i+1})
    widths = np.diff(edges)
    return float(np.sum(vals * widths))


def rmst_grid(times, S, tau, step=1.0):
    """Crude independent check: left-endpoint Riemann sum on an integer grid."""
    grid = np.arange(0.0, tau, step)
    return float(sum(km_S_at(times, S, g) for g in grid) * step)


def cohort_stats(rows, label=""):
    """Aggregate the published statistic set from per-event metric rows."""
    df = pd.DataFrame(rows)
    dur = df["duration"].to_numpy(float)
    ev = df["recovered"].to_numpy(bool)
    times, S, nrisk = km_curve(dur, ev)
    t_max = float(dur.max()) if len(dur) else np.nan
    S_max = km_S_at(times, S, t_max)
    out = dict(
        scenario=label, n=len(df), securities=df["security_id"].nunique(),
        recoveries=int(ev.sum()), censored=int((~ev).sum()),
        mrl_mean=float(df["mrl"].mean()), mrl_median=float(df["mrl"].median()),
        mrl_q25=float(df["mrl"].quantile(.25)), mrl_q75=float(df["mrl"].quantile(.75)),
        mrl_sd=float(df["mrl"].std(ddof=1)), mrl_min=float(df["mrl"].min()),
        mrl_max=float(df["mrl"].max()),
        median_duration=float(np.median(dur)), km_t_max=t_max,
        km_S_at_t_max=S_max, km_risk_at_t_max=km_risk_at(dur, t_max),
        path_obs_total=int(df["path_n"].sum()),
    )
    for h in (20, 40, 60, 100):
        identified = (h <= t_max) or (S_max <= 0.0)
        out[f"risk_{h}"] = km_risk_at(dur, h)
        out[f"rec_by_{h}"] = int(((dur <= h) & ev).sum())
        out[f"km_rec_{h}_identifiable"] = bool(identified)
        out[f"km_rec_{h}"] = (1.0 - km_S_at(times, S, h)) if identified else np.nan
        out[f"km_rec_{h}_bound_lo"] = 1.0 - S_max
        out[f"km_rec_{h}_bound_hi"] = 1.0
    for tau in (20, 40, 60):
        out[f"rmst{tau}"] = rmst_exact(times, S, tau)
        out[f"rmst{tau}_grid"] = rmst_grid(times, S, tau)
    out["rmst100_identifiable"] = bool((100 <= t_max) or (S_max <= 0))
    out["rmst100"] = rmst_exact(times, S, 100) if out["rmst100_identifiable"] else np.nan
    out["rmst_to_t_max"] = rmst_exact(times, S, t_max)
    out["rmst100_bound_lo"] = rmst_exact(times, S, t_max)
    out["rmst100_bound_hi"] = rmst_exact(times, S, t_max) + S_max * (100 - t_max)
    return out
