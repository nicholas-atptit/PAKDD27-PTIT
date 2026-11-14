"""R2 - Boundary-policy sensitivity, executed fresh from the event timeline and the panel.

Self-contained: no project module is imported. Prices, sessions, paths, MRL, recovery,
KM and RMST are implemented here, and the estimator layer is cross-checked against two
independent integrations before any comparison is made.

Policies
  A : next EVENT boundary. The window ends at the next active candidate event on a
      strictly later session of the same security.
  B : next OUTCOME-ELIGIBLE boundary. Only later active candidates that themselves
      produce an outcome record end the window.

Everything except the boundary date is held fixed between the two runs: same canonical
root, same effective session, same reference price, same clock rule, same
corporate-action cut. Any difference is therefore attributable to the boundary only.

Supplementary policies (executed for context, clearly separated):
  C  : next disclosure of any kind (includes non-canonical duplicates)
  A0 : historical frozen next-session boundary shipped with the B0 registry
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

import hashlib
import json
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REL = Path(str(RELEASE))
W = Path(str(FINAL_WORK))
OUT = W / "R2"
OUT.mkdir(parents=True, exist_ok=True)
H = (20, 40, 60, 100)
CLOCK = {"VALID_TRADED_OBSERVATION", "VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE"}
COND = "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"
REPS, SEED = 2000, 2026110301


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1048576), b""):
            h.update(b)
    return h.hexdigest()


INPUTS = {
    "panel": REL / "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet",
    "cohort": REL / "FINAL_ANALYTICAL_COHORT.parquet",
    "outcomes": REL / "FINAL_EVENT_LEVEL_OUTCOMES.csv",
    "params": REL / "config/historical_qc_params_v1_1.json",
}
HASHES = {k: sha(p) for k, p in INPUTS.items()}


# ------------------------------------------------------------------ estimators
def km_curve(durations, events):
    """Product-limit estimator. Written from the definition, not copied."""
    d = np.asarray(durations, float)
    e = np.asarray(events, bool).astype(int)
    times = np.unique(d)
    out = []
    s = 1.0
    for t in times:
        at_risk = int((d >= t).sum())
        deaths = int(e[d == t].sum())
        if deaths:
            s *= 1.0 - deaths / at_risk
        out.append((float(t), at_risk, deaths, s))
    return pd.DataFrame(out, columns=["time", "at_risk", "deaths", "S"])


def sv_at(curve, h):
    c = curve[curve.time <= h]
    return float(c.S.iloc[-1]) if len(c) else 1.0


def identified(curve, h):
    return bool(h <= float(curve.time.max()) or float(curve.S.iloc[-1]) == 0.0)


def rmst_rect(curve, tau):
    """Exact rectangles on the KM breakpoints: S is right-continuous, so the area on
    [t_k, t_{k+1}) is S(t_k) * width. No integer grid, no trapezoid."""
    t = [0.0] + list(curve.time.to_numpy(float))
    s = [1.0] + list(curve.S.to_numpy(float))
    area = 0.0
    for i in range(len(t) - 1):
        if t[i] >= tau:
            break
        area += s[i] * (min(t[i + 1], tau) - t[i])
    return float(area)


def rmst_alt(durations, events, tau):
    """Second implementation: rebuild S from the risk-set counts directly and sum the
    rectangles, without reusing km_curve(). Used only as a cross-check."""
    d = np.asarray(durations, float)
    e = np.asarray(events, bool).astype(int)
    order = np.argsort(d, kind="mergesort")
    d, e = d[order], e[order]
    n = len(d)
    surv, risk = 1.0, n
    points = [(0.0, 1.0)]
    for t in np.unique(d):
        deaths = int(e[d == t].sum())
        total = int((d == t).sum())
        if deaths:
            surv *= 1.0 - deaths / risk
            points.append((float(t), surv))
        risk -= total
    area = 0.0
    for i, (t0, s0) in enumerate(points):
        t1 = points[i + 1][0] if i + 1 < len(points) else np.inf
        if t0 >= tau:
            break
        area += s0 * (min(t1, tau) - t0)
    return float(area)


def cohort_metrics(df, label):
    c = km_curve(df.duration, df.recovered)
    row = dict(policy=label, n=len(df), securities=int(df.security_id.nunique()),
               recoveries=int(df.recovered.sum()), censored=int((~df.recovered).sum()),
               censored_next_shock=int((df.censor == "NEXT_PRIMARY_SHOCK").sum()),
               censored_admin=int((df.censor == "ADMINISTRATIVE_END").sum()),
               mrl_mean=float(df.mrl_full.mean()), mrl_median=float(df.mrl_full.median()),
               mrl_q25=float(df.mrl_full.quantile(.25)), mrl_q75=float(df.mrl_full.quantile(.75)),
               mrl_min=float(df.mrl_full.min()), mrl_max=float(df.mrl_full.max()),
               duration_median=float(df.duration.median()),
               path_obs_total=int(df.path_n.sum()),
               t_max=float(c.time.max()), S_at_t_max=float(c.S.iloc[-1]))
    for h in H:
        ok = identified(c, h)
        row[f"risk_{h}"] = int((df.duration >= h).sum())
        row[f"rec_days_{h}"] = int((df.recovered & (df.duration <= h)).sum())
        row[f"km_rec_{h}"] = (1 - sv_at(c, h)) if ok else np.nan
        row[f"km_rec_{h}_identified"] = bool(ok)
        row[f"km_rec_{h}_bound_lo"] = (1 - sv_at(c, h)) if ok else 1 - float(c.S.iloc[-1])
        row[f"rmst_{h}"] = rmst_rect(c, h) if ok else np.nan
        row[f"rmst_{h}_alt"] = rmst_alt(df.duration, df.recovered, h) if ok else np.nan
    row["episodes"] = int(df.episode_key.nunique())
    return row


# ------------------------------------------------------------------ data
panel = pd.read_parquet(INPUTS["panel"])
panel["date"] = pd.to_datetime(panel["date"])
cohort = pd.read_parquet(INPUTS["cohort"])
for col in ("effective_session", "boundary", "reference_date"):
    cohort[col] = pd.to_datetime(cohort[col])
cof = cohort[cohort.condition == COND].copy()
out = pd.read_csv(INPUTS["outcomes"])
out = out[out.condition == COND].copy()
out["recovered"] = out.recovered.astype(str).str.lower().eq("true")
out["reference_price"] = pd.to_numeric(out.reference_price, errors="coerce")

params = json.loads(INPUTS["params"].read_text(encoding="utf-8"))

active = cof[cof.active.astype(bool)].copy()
active["session"] = active.effective_session
cof["session"] = cof.effective_session
by_sec_active = {s: g.sort_values(["session", "event_id"]) for s, g in active.groupby("security_id")}
by_sec_all = {s: g.sort_values(["session", "event_id"]) for s, g in cof.groupby("security_id")}
panel_by_sec = {s: g.sort_values("date") for s, g in panel.groupby("security_id")}
out_idx = out.set_index("event_id")

# identical (security, path signature) groups -> episode key, so duplicates are visible
cof_index = cof.set_index("event_id")


def path_between(sec, session, boundary, cut_ca=True):
    g = panel_by_sec[sec]
    p = g[g.date > session]
    if pd.notna(boundary):
        p = p[p.date < boundary]
    if cut_ca:
        ca = p[p.validity_class.eq("CORPORATE_ACTION_UNRESOLVED")]
        if len(ca):
            p = p[p.date < ca.date.iloc[0]]
    return p


def build(row, boundary, clock=True):
    p = path_between(row.security_id, row.effective_session, boundary)
    if clock:
        p = p[p.validity_class.isin(CLOCK)]
    p = p.sort_values("date")
    if not len(p):
        return None
    ref = float(row.reference_price)
    rel = p.analysis_close.to_numpy(float) / ref - 1.0
    hit = np.flatnonzero(p.analysis_close.to_numpy(float) >= ref)
    rec = int(hit[0]) + 1 if len(hit) else None
    return dict(path=p, rel=rel, rec_obs=rec, mrl=float(rel.min()),
                t_bottom=int(np.argmin(rel)) + 1,
                duration=int(rec) if rec else len(p), path_n=len(p),
                first_date=p.date.iloc[0], last_date=p.date.iloc[-1],
                recovered=rec is not None)


# ------------------------------------------------------------------ per-event work
rows = []
LA_ROWS = []
for r in out.itertuples():
    c = cof_index.loc[r.event_id]
    sec = r.security_id
    rec = dict(event_id=r.event_id, ticker=r.ticker, market=r.market, security_id=sec,
               canonical_root=c.condition_canonical_event_id,
               root_is_self=bool(str(c.condition_canonical_event_id) == r.event_id),
               effective_session=c.effective_session,
               disclosure_date=c.event_date,
               reference_price=float(r.reference_price), reference_date=c.reference_date,
               reference_class=str(c.reference_class),
               reference_staleness=c.reference_staleness_sessions)

    later_act = by_sec_active[sec][by_sec_active[sec].session > c.effective_session]
    later_all = by_sec_all[sec][by_sec_all[sec].session > c.effective_session]

    # Policy A: next active candidate (this is exactly what e4_measure.boundaries does)
    bA = later_act.session.iloc[0] if len(later_act) else pd.NaT
    rec["boundary_A"] = bA
    rec["boundary_A_event"] = later_act.event_id.iloc[0] if len(later_act) else ""

    # Policy B: next active candidate that itself yields an outcome
    elig = later_act[later_act.outcome_eligible.astype(bool)]
    bB = elig.session.iloc[0] if len(elig) else pd.NaT
    rec["boundary_B"] = bB
    rec["boundary_B_event"] = elig.event_id.iloc[0] if len(elig) else ""

    rec["n_later_active"] = len(later_act)
    rec["n_later_skipped_by_B"] = int((later_act.session < bB).sum()) if pd.notna(bB) else int(len(later_act))
    rec["skipped_event_ids"] = ";".join(later_act.event_id[(later_act.session < bB)] if pd.notna(bB) else [])

    # Supplementary: C (any disclosure) and A0 (frozen historical boundary)
    rec["boundary_C"] = later_all.session.iloc[0] if len(later_all) else pd.NaT
    frozen = pd.to_datetime(c.frozen_next_session, errors="coerce")
    rec["boundary_A0"] = frozen if pd.notna(frozen) else (
        later_all[later_all.original_registry_member.astype(bool)].session.iloc[0]
        if len(later_all[later_all.original_registry_member.astype(bool)]) else pd.NaT)

    # ---- look-ahead test -------------------------------------------------------
    # Policy B truncates at candidate j only if j turns out to be outcome-eligible.
    # Eligibility of j is a function of j's own forward window, so the earliest date at
    # which anyone could know it is the last observation that decides j's eligibility:
    # the first close >= j's reference (recovered) or the date j's window ends.
    # The decision "truncate at j or continue past j" is taken AT j's session, so if the
    # knowledge date is later than j's session the rule is not point-in-time deployable.
    la_rows = []
    for cand in later_act.itertuples():
        cr = out_idx.loc[cand.event_id] if cand.event_id in out_idx.index else None
        cb = build(cand, cand.boundary) if cr is not None else None
        knowable = None
        if cb is not None:
            knowable = cb["first_date"] if cb["rec_obs"] else cb["last_date"]
        la_rows.append(dict(event_id=cand.event_id, security_id=sec,
                            session=cand.effective_session,
                            eligible=bool(cand.outcome_eligible),
                            knowable_by=knowable,
                            lag_days=(pd.Timestamp(knowable) - cand.effective_session).days
                            if knowable is not None else np.nan))
    la = pd.DataFrame(la_rows)
    if len(la):
        used = la[la.eligible]           # candidates Policy B would actually truncate on
        rec["lookahead_candidates"] = int(len(used))
        rec["lookahead_min_lag_days"] = float(used.lag_days.min()) if len(used) else np.nan
        rec["lookahead_all_after_own_session"] = bool(len(used) and (used.lag_days > 0).all())
    else:
        rec["lookahead_candidates"] = 0
        rec["lookahead_min_lag_days"] = np.nan
        rec["lookahead_all_after_own_session"] = False
    LA_ROWS.extend(la_rows)

    # ---- paths under each policy (everything else held fixed) -------------------
    for tag, b in (("A", bA), ("B", bB), ("C", rec["boundary_C"]), ("A0", rec["boundary_A0"])):
        res = build(r, b)
        if res is None:
            rec.update({f"path_n_{tag}": 0, f"mrl_{tag}": np.nan, f"rec_obs_{tag}": np.nan,
                        f"duration_{tag}": np.nan, f"recovered_{tag}": False,
                        f"censor_{tag}": "NO_VALID_OBSERVATION", f"t_bottom_{tag}": np.nan})
            continue
        # censoring class, mirroring the pipeline's rule
        post = panel_by_sec[sec][panel_by_sec[sec].date > c.effective_session]
        ca = post[(post.date < b) if pd.notna(b) else slice(None)]
        ca = ca[ca.validity_class.eq("CORPORATE_ACTION_UNRESOLVED")]
        if res["recovered"]:
            cens = ""
        elif len(ca):
            cens = "PRICE_DISCONTINUITY"
        elif pd.notna(b) and len(post) and b <= post.date.max():
            cens = "NEXT_PRIMARY_SHOCK"
        else:
            cens = "ADMINISTRATIVE_END"
        rec.update({f"path_n_{tag}": res["path_n"], f"mrl_{tag}": res["mrl"],
                    f"rec_obs_{tag}": res["rec_obs"], f"duration_{tag}": res["duration"],
                    f"recovered_{tag}": res["recovered"], f"censor_{tag}": cens,
                    f"t_bottom_{tag}": res["t_bottom"],
                    f"first_{tag}": res["first_date"], f"last_{tag}": res["last_date"]})
    rows.append(rec)

ev = pd.DataFrame(rows)

# episode key: identical (security, path length, first/last close, window) => same episode
sig = {}
for r in ev.itertuples():
    sig[r.event_id] = (r.security_id, r.path_n_A,
                       str(pd.Timestamp(r.first_A).date()) if pd.notna(r.first_A) else "",
                       str(pd.Timestamp(r.last_A).date()) if pd.notna(r.last_A) else "")
ev["episode_key"] = ev.event_id.map(sig)

# ---------------------------------------------------------------- cohort metrics
frames = {}
for tag, label in (("A", "A_NEXT_EVENT"), ("B", "B_NEXT_OUTCOME_ELIGIBLE"),
                   ("C", "C_NEXT_DISCLOSURE_SUPPLEMENTARY"), ("A0", "A0_FROZEN_HISTORICAL_SUPPLEMENTARY")):
    d = ev[ev[f"path_n_{tag}"].fillna(0) > 0].copy()
    d["duration"] = d[f"duration_{tag}"]
    d["recovered"] = d[f"recovered_{tag}"].astype(bool)
    d["mrl_full"] = d[f"mrl_{tag}"]
    d["censor"] = d[f"censor_{tag}"]
    d["path_n"] = d[f"path_n_{tag}"]
    frames[tag] = d

summary = pd.DataFrame([cohort_metrics(frames[t], lbl) for t, lbl in
                        (("A", "A_NEXT_EVENT"), ("B", "B_NEXT_OUTCOME_ELIGIBLE"),
                         ("C", "C_NEXT_DISCLOSURE"), ("A0", "A0_FROZEN_HISTORICAL"))])
summary["events_without_support"] = [int((ev[f"path_n_{t}"].fillna(0) == 0).sum()) for t in ("A", "B", "C", "A0")]

# episode-weighted versions (duplicate identical paths collapsed)
epi = {}
for t in ("A", "B"):
    d = frames[t].drop_duplicates("episode_key")
    s = cohort_metrics(d, f"{t}_EPISODE_WEIGHTED")
    epi[t] = s
summary = pd.concat([summary, pd.DataFrame([epi["A"], epi["B"]])], ignore_index=True)

# ---------------------------------------------------------------- comparisons
ev["boundary_changed_B"] = ev.boundary_A.fillna(pd.Timestamp("2100-01-01")) != \
                           ev.boundary_B.fillna(pd.Timestamp("2100-01-01"))
ev["boundary_changed_C"] = ev.boundary_A.fillna(pd.Timestamp("2100-01-01")) != \
                           ev.boundary_C.fillna(pd.Timestamp("2100-01-01"))
ev["boundary_changed_A0"] = ev.boundary_A.fillna(pd.Timestamp("2100-01-01")) != \
                            ev.boundary_A0.fillna(pd.Timestamp("2100-01-01"))
for t in ("B", "C", "A0"):
    ev[f"path_changed_{t}"] = ev.path_n_A.fillna(-1) != ev[f"path_n_{t}"].fillna(-1)
    ev[f"mrl_delta_{t}"] = ev[f"mrl_{t}"] - ev.mrl_A
    ev[f"recovery_flip_{t}"] = ev.recovered_A.astype(bool) != ev[f"recovered_{t}"].astype(bool)
    ev[f"censor_changed_{t}"] = ev.censor_A.fillna("") != ev[f"censor_{t}"].fillna("")
    ev[f"duration_delta_{t}"] = ev[f"duration_{t}"] - ev.duration_A

# ---------------------------------------------------------------- statistical tests
from scipy import stats

tests = []
for t, label in (("B", "A_vs_B_PRIMARY"), ("C", "A_vs_C_SUPPLEMENTARY"), ("A0", "A_vs_A0_SUPPLEMENTARY")):
    d = ev[f"mrl_delta_{t}"].dropna()
    nz = d[d.abs() > 1e-12]
    row = dict(comparison=label, pairs=int(len(d)), changed=int(len(nz)),
               median_delta=float(d.median()), mean_delta=float(d.mean()),
               min_delta=float(d.min()), max_delta=float(d.max()))
    if len(nz) >= 2:
        w = stats.wilcoxon(d, zero_method="wilcox")
        row.update(wilcoxon_stat=float(w.statistic), wilcoxon_p=float(w.pvalue),
                   sign_test_p=float(stats.binomtest(int((nz > 0).sum()), len(nz), 0.5).pvalue))
    else:
        row.update(wilcoxon_stat=np.nan, wilcoxon_p=np.nan, sign_test_p=np.nan)
    tests.append(row)

# cluster bootstrap of the median paired difference (securities resampled)
rng = np.random.default_rng(SEED)
for t, label in (("B", "A_vs_B_PRIMARY"), ("C", "A_vs_C_SUPPLEMENTARY"), ("A0", "A_vs_A0_SUPPLEMENTARY")):
    d = ev[["security_id", f"mrl_delta_{t}"]].dropna()
    groups = {s: g[f"mrl_delta_{t}"].to_numpy(float) for s, g in d.groupby("security_id")}
    keys = sorted(groups)
    meds = []
    for _ in range(REPS):
        pick = rng.choice(keys, len(keys), replace=True)
        meds.append(np.median(np.concatenate([groups[k] for k in pick])))
    lo, hi = np.percentile(meds, [2.5, 97.5])
    for row in tests:
        if row["comparison"] == label:
            row.update(boot_reps=REPS, boot_seed=SEED,
                       boot_median_ci_lo=float(lo), boot_median_ci_hi=float(hi),
                       clusters=int(len(keys)))
T = pd.DataFrame(tests)

# look-ahead ledger and its verdict
LA = pd.DataFrame(LA_ROWS).drop_duplicates("event_id")
if len(LA):
    LA.to_csv(OUT / "boundary_policy_lookahead.csv", index=False, encoding="utf-8-sig")
used = LA[LA.eligible] if len(LA) else LA
lookahead = dict(
    candidates_examined=int(len(LA)),
    candidates_policy_B_would_truncate_on=int(len(used)),
    of_which_knowable_only_after_their_own_session=int((used.lag_days > 0).sum()) if len(used) else 0,
    minimum_lag_days=float(used.lag_days.min()) if len(used) and used.lag_days.notna().any() else None,
    maximum_lag_days=float(used.lag_days.max()) if len(used) and used.lag_days.notna().any() else None,
    verdict="RETROSPECTIVE_NOT_POINT_IN_TIME_DEPLOYABLE" if len(used) and (used.lag_days > 0).all()
    else "DEPLOYABLE" if len(used) else "NO_B_BOUNDARY_IN_COHORT",
)

# ---------------------------------------------------------------- write outputs
ev.to_csv(OUT / "boundary_policy_event_level.csv", index=False, encoding="utf-8-sig")
summary.to_csv(OUT / "boundary_policy_summary.csv", index=False, encoding="utf-8-sig")
T.to_csv(OUT / "boundary_policy_statistical_tests.csv", index=False, encoding="utf-8-sig")

with pd.ExcelWriter(OUT / "boundary_policy_summary.xlsx", engine="openpyxl") as xw:
    summary.to_excel(xw, sheet_name="cohort_metrics", index=False)
    T.to_excel(xw, sheet_name="statistical_tests", index=False)
    ev[["event_id", "ticker", "boundary_A", "boundary_B", "boundary_C", "boundary_A0",
        "path_n_A", "path_n_B", "path_n_C", "path_n_A0", "mrl_A", "mrl_B", "mrl_C", "mrl_A0",
        "censor_A", "censor_B", "recovered_A", "recovered_B"]].to_excel(
        xw, sheet_name="event_level", index=False)
    pd.DataFrame([dict(metric="boundaries_changed_A_vs_B", value=int(ev.boundary_changed_B.sum())),
                  dict(metric="paths_changed_A_vs_B", value=int(ev.path_changed_B.sum())),
                  dict(metric="mrl_changed_A_vs_B", value=int((ev.mrl_delta_B.abs() > 1e-12).sum())),
                  dict(metric="censor_changed_A_vs_B", value=int(ev.censor_changed_B.sum())),
                  dict(metric="securities_affected_A_vs_B", value=int(ev.loc[ev.path_changed_B, "security_id"].nunique())),
                  dict(metric="boundaries_changed_A_vs_C", value=int(ev.boundary_changed_C.sum())),
                  dict(metric="paths_changed_A_vs_C", value=int(ev.path_changed_C.sum())),
                  dict(metric="boundaries_changed_A_vs_A0", value=int(ev.boundary_changed_A0.sum())),
                  dict(metric="paths_changed_A_vs_A0", value=int(ev.path_changed_A0.sum()))]
                 ).to_excel(xw, sheet_name="change_counts", index=False)

meta = dict(inputs={k: dict(path=str(p), sha256=HASHES[k]) for k, p in INPUTS.items()},
            python=sys.version.split()[0], platform=platform.platform(),
            numpy=np.__version__, pandas=pd.__version__,
            n_events=int(len(ev)), horizons=list(H), reps=REPS, seed=SEED,
            estimator="standalone product-limit + exact-rectangle RMST",
            lookahead=lookahead, parameters=params)
(OUT / "run_metadata.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8")

print(summary[["policy", "n", "securities", "episodes", "mrl_median", "km_rec_20", "km_rec_40"]].to_string())
print()
print(T.to_string())
print()
print("boundaries changed A->B:", int(ev.boundary_changed_B.sum()), "/", len(ev))
print("paths changed A->B:", int(ev.path_changed_B.sum()))
print("RMST cross-check max abs diff:",
      float(np.nanmax(np.abs(summary.get("rmst_20", pd.Series([0])) - summary.get("rmst_20_alt", pd.Series([0])))))
      if "rmst_20_alt" in summary else "n/a")
print("look-ahead test:", json.dumps(lookahead, indent=2))
print("recovery/censor equality A vs B:",
      int((ev.censor_A.fillna("") == ev.censor_B.fillna("")).sum()), "of", len(ev), "events identical")
