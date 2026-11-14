"""Independent re-implementation of the PAKDD 2027 event-path / survival estimators.

Written from scratch for the VALIDATION v1 audit. No project module is imported and no
script from R2/ or R3/ is read or reused. Definitions follow the audit brief:

  observed path   = panel rows with date strictly > effective_session and strictly
                    < boundary (no bound when boundary is missing),
                    truncated at the first validity_class == 'CORPORATE_ACTION_UNRESOLVED'
                    (that row and everything after it are dropped),
                    then restricted to the clock-valid classes
                    {VALID_TRADED_OBSERVATION, VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE}.
  MRL             = min(analysis_close / reference_price - 1) over the path.
  recovery        = first 1-based position with analysis_close >= reference_price;
                    duration = that position, else the path length (right-censored).
  KM              = product-limit with right-continuous steps.
  identified      = h <= max(duration) or S(max) == 0.
  RMST            = integral of the right-continuous KM step function, exact rectangles on
                    the breakpoints {0} U {observed duration <= H} U {H}.
"""
import numpy as np
import pandas as pd

CLOCK = ("VALID_TRADED_OBSERVATION", "VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE")
BREAK = "CORPORATE_ACTION_UNRESOLVED"


def observed_path(panel_by_sec, sec, eff, boundary=None):
    """Return the observed-path frame (2-D, sorted by date) for one event."""
    df = panel_by_sec.get(sec)
    if df is None or len(df) == 0:
        return pd.DataFrame(columns=["date", "analysis_close", "validity_class"])
    m = df["date"] > eff
    if boundary is not None and not pd.isna(boundary):
        m &= df["date"] < boundary
    w = df.loc[m, ["date", "analysis_close", "validity_class"]]
    if len(w):
        brk = np.flatnonzero(w["validity_class"].to_numpy() == BREAK)
        if brk.size:
            w = w.iloc[: brk[0]]
    w = w[w["validity_class"].isin(CLOCK)]
    return w.reset_index(drop=True)


def path_stats(path, reference_price):
    """MRL / recovery / duration for one observed path."""
    n = len(path)
    if n == 0:
        return dict(path_n=0, mrl=np.nan, rec_obs=np.nan, duration=0,
                    recovered=False, first=None, last=None, rel=np.array([]))
    close = path["analysis_close"].to_numpy(float)
    rel = close / float(reference_price) - 1.0
    rec_idx = np.flatnonzero(close >= float(reference_price))
    if rec_idx.size:
        rec_obs = float(rec_idx[0] + 1)
        duration = int(rec_idx[0] + 1)
        recovered = True
    else:
        rec_obs = np.nan
        duration = int(n)
        recovered = False
    return dict(path_n=int(n), mrl=float(np.min(rel)), rec_obs=rec_obs,
                duration=duration, recovered=bool(recovered),
                first=path["date"].iloc[0], last=path["date"].iloc[-1], rel=rel)


def km_curve(durations, events):
    """Product-limit estimate. Returns (times, surv, nrisk) with S(0)=1 at t=0.

    durations: observed times (>=1). events: True for a recovery, False for censoring.
    Right-continuous: S(t) drops at t and holds until the next event time.
    Risk set n_k = #{duration >= t_k}.
    """
    d = np.asarray(durations, float)
    e = np.asarray(events, bool)
    event_times = np.unique(d[e])
    times = [0.0]
    surv = [1.0]
    nrisk = [float(len(d))]
    s = 1.0
    for t in event_times:
        at_risk = float(np.sum(d >= t))
        deaths = float(np.sum((d == t) & e))
        s *= (1.0 - deaths / at_risk)
        times.append(float(t))
        surv.append(s)
        nrisk.append(at_risk)
    return np.asarray(times), np.asarray(surv), np.asarray(nrisk)


def _step_value(times, surv, h):
    """S(h) of the right-continuous step function."""
    idx = np.searchsorted(times, h, side="right") - 1
    if idx < 0:
        return 1.0
    return float(surv[idx])


def rec_at(times, surv, h):
    return 1.0 - _step_value(times, surv, h)


def rmst(times, surv, h):
    """Exact rectangles of the right-continuous step function on [0, h]."""
    bp = sorted(set([0.0, float(h)]) | {float(t) for t in times if 0.0 < float(t) < float(h)})
    total = 0.0
    for a, b in zip(bp[:-1], bp[1:]):
        total += _step_value(times, surv, a) * (b - a)
    return float(total)


def cohort_estimates(rows, horizons=(20, 40, 60, 100)):
    """rows: list of dicts with keys duration, recovered (and mrl ...)."""
    dur = [r["duration"] for r in rows]
    ev = [r["recovered"] for r in rows]
    t = np.asarray(dur, float)
    times, surv, nrisk = km_curve(t, ev)
    tmax = float(np.max(t)) if len(t) else np.nan
    smax = _step_value(times, surv, tmax) if len(t) else np.nan
    out = dict(n=len(rows), t_max=tmax, S_at_t_max=smax)
    for h in horizons:
        identified = bool((h <= tmax) or (abs(smax) < 1e-15))
        out[f"rec_{h}"] = rec_at(times, surv, h) if identified else np.nan
        out[f"rec_{h}_identified"] = identified
        out[f"rec_{h}_bound_lo"] = float(1.0 - smax) if not identified else np.nan
        out[f"rmst_{h}"] = rmst(times, surv, h)
        out[f"risk_{h}"] = float(np.sum(t >= h))
    return out, times, surv


def boundaries(cand, key="security_id", restrict=None):
    """Map event_id -> (boundary_date, boundary_event_id) using the next candidate of the
    same security with a strictly later effective_session.

    cand: frame with event_id, security_id, effective_session, sorted or not.
    restrict: optional boolean mask selecting the eligible candidate set (Policy B).
    """
    c = cand if restrict is None else cand[restrict]
    out = {}
    for sec, g in c.groupby(key):
        g = g.sort_values(["effective_session", "event_id"], kind="mergesort")
        dates = g["effective_session"].to_numpy()
        ids = g["event_id"].to_numpy()
        for i in range(len(g)):
            later = np.flatnonzero(dates > dates[i])
            if later.size:
                j = later[0]
                out[ids[i]] = (pd.Timestamp(dates[j]), ids[j])
            else:
                out[ids[i]] = (pd.NaT, None)
    return out
