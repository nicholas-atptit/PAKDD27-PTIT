"""Item 5 + 6: independent recomputation of the TPIPL episode sensitivity and of the
recovery / RMST identification logic.

Everything here is implemented from first principles (no import of the release's
scripts/vdq/estimands.py) so that agreement is meaningful.

Item 5:
  * verify the two TPIPL events' 82-observation price paths are bitwise identical
    (dates, closes, reference, validity, boundary, effective_session)
  * recompute the FULL statistic set at 34-event and 33-episode level

Item 6:
  * recompute KM curve, tail diagnostics, identifiability at h in {20,40,60,100}
  * recompute Recovery@* and RMST@* plus bounds
  * same for B0
  * replicate the release's own bootstrap loop verbatim (seed 2026110301, 2000 reps)
    to check the 1,305 / 2,000 nonidentified claim

Writes outputs/repro/item5_6_stats.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REL = Path(r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
OUT = Path(r"K:/VSEF NEW PAPER/PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/outputs/repro")
MAIN = "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"
B0 = "B0_ORIGINAL_FROZEN"
HORIZONS = (20, 40, 60, 100)


# ---------------------------------------------------------------- estimators
def km(dur, ev) -> pd.DataFrame:
    dur = np.asarray(dur, float)
    ev = np.asarray(ev, int)
    rows, s, gw = [], 1.0, 0.0
    for t in np.unique(dur):
        n = int((dur >= t).sum())
        e = int(ev[dur == t].sum())
        c = int((dur == t).sum()) - e
        if e:
            s *= 1.0 - e / n
            if n > e:
                gw += e / (n * (n - e))
        rows.append((t, n, e, c, s, gw))
    return pd.DataFrame(rows, columns=["time", "n_risk", "events", "censored", "S", "gw"])


def s_at(curve: pd.DataFrame, h: float) -> float:
    c = curve[curve.time <= h]
    return float(c.S.iloc[-1]) if len(c) else 1.0


def identifiable(curve: pd.DataFrame, h: float) -> bool:
    return bool(h <= curve.time.max() or float(curve.S.iloc[-1]) == 0.0)


def rmst(curve: pd.DataFrame, tau: float) -> float:
    t = np.r_[0.0, curve.time.to_numpy(float)]
    s = np.r_[1.0, curve.S.to_numpy(float)]
    keep = t <= tau
    t, s = np.r_[t[keep], tau], s[keep]
    return float(np.sum(s * np.diff(t)))


def summarize(o: pd.DataFrame) -> dict:
    c = km(o.duration, o.recovered)
    last = c.iloc[-1]
    tm, Sm, nr = float(last.time), float(last.S), int(last.n_risk)
    r = {
        "n": len(o),
        "securities": int(o.security_id.nunique()),
        "recurrent_securities": int((o.groupby("security_id").size() > 1).sum()),
        "recoveries": int(o.recovered.sum()),
        "censored": int((~o.recovered).sum()),
        "mrl_full_median": float(o.mrl_full.median()),
        "mrl_full_mean": float(o.mrl_full.mean()),
        "mrl_full_q25": float(o.mrl_full.quantile(0.25)),
        "mrl_full_q75": float(o.mrl_full.quantile(0.75)),
        "mrl_full_min": float(o.mrl_full.min()),
        "mrl_full_max": float(o.mrl_full.max()),
        "t_bottom_median": float(o.t_bottom.median()),
        "relapse_n": int(o.relapse.sum()),
        "relapse_den": int(o.relapse_elig.sum()),
        "path_obs_total": int(o.c_full.sum()),
        "path_obs_median": float(o.c_full.median()),
        "km_t_max": tm,
        "km_S_at_t_max": Sm,
        "km_n_risk_at_t_max": nr,
        "survival_reaches_zero": bool(Sm == 0.0),
        "risk_set_exhausted_by": "SURVIVAL_ZERO" if Sm == 0.0 else "CENSORING_WITH_POSITIVE_SURVIVAL",
        "t_max_type": "EVENT" if last.events > 0 and last.censored == 0 else ("CENSORING" if last.events == 0 else "EVENT_AND_CENSORING"),
    }
    for h in HORIZONS:
        ok = identifiable(c, h)
        r[f"risk_{h}"] = int((o.duration >= h).sum())
        r[f"risk_sec_{h}"] = int(o[o.duration >= h].security_id.nunique())
        r[f"rec_by_{h}"] = int((o.recovered & (o.rec_obs <= h)).sum())
        r[f"km_rec_{h}_identified"] = ok
        r[f"km_rec_{h}"] = (1.0 - s_at(c, h)) if ok else None
        r[f"km_rec_{h}_bound_lo"] = (1.0 - s_at(c, h)) if ok else (1.0 - Sm)
        r[f"km_rec_{h}_bound_hi"] = (1.0 - s_at(c, h)) if ok else 1.0
        r[f"rmst_{h}_identified"] = ok
        r[f"rmst_{h}"] = rmst(c, h) if ok else None
        r[f"rmst_{h}_bound_lo"] = rmst(c, h) if ok else rmst(c, tm)
        r[f"rmst_{h}_bound_hi"] = rmst(c, h) if ok else rmst(c, tm) + Sm * (h - tm)
    return r


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    outs = pd.read_csv(REL / "FINAL_EVENT_LEVEL_OUTCOMES.csv")
    paths = pd.read_parquet(REL / "outputs/E4_PRICE_PATH_OBSERVATIONS.parquet")
    # B0 source-of-truth used by the release's own load_historical()
    b0raw = pd.read_csv(REL / "inputs/HUMAN_INFORMED_EVENT_LEVEL_OUTCOMES.csv")
    for c in ("c_full", "mrl_full", "t_bottom", "rec_obs", "duration", "first_obs_rel",
              "mrl_20", "mrl_40", "mrl_60", "mrl_100", "post_rec_n", "reference_price"):
        if c in b0raw:
            b0raw[c] = pd.to_numeric(b0raw[c], errors="coerce")
    for c in ("recovered", "relapse", "relapse_elig"):
        if c in b0raw:
            b0raw[c] = b0raw[c].astype(str).str.lower().isin(("true", "1"))
    b0frame = b0raw[b0raw.condition == B0].copy()
    b0frame["censor"] = b0frame["censor"].fillna("")
    print(f"B0 rows={len(b0frame)} securities={b0frame.security_id.nunique()}")

    fin = outs[outs.condition == MAIN].copy()
    for c in ("recovered", "relapse", "relapse_elig"):
        fin[c] = fin[c].astype(str).str.lower().isin(("true", "1"))

    # ---- identify the duplicated-path group(s) among all 34 --------
    mp = paths[paths.condition == "E4_SOURCE_SUPPORTED_REMEDIATION"]
    by_ev = {e: g.sort_values("date") for e, g in mp.groupby("event_id")}
    ids = sorted(by_ev)
    groups = []
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            a, b = by_ev[ids[i]], by_ev[ids[j]]
            if len(a) != len(b):
                continue
            if (a.date.to_numpy() == b.date.to_numpy()).all() and \
               np.allclose(a.analysis_close.to_numpy(), b.analysis_close.to_numpy(), atol=0, rtol=0):
                groups.append((ids[i], ids[j]))
    print(f"identical-path pairs found among 34 events: {len(groups)} -> {groups}")

    dup = {}
    if groups:
        e1, e2 = groups[0]
        a, b = by_ev[e1], by_ev[e2]
        meta1 = fin[fin.event_id == e1].iloc[0]
        meta2 = fin[fin.event_id == e2].iloc[0]
        dup = {
            "event_a": e1, "event_b": e2,
            "tickers": [meta1.ticker, meta2.ticker],
            "n_obs_a": int(len(a)), "n_obs_b": int(len(b)),
            "dates_all_equal": bool((a.date.to_numpy() == b.date.to_numpy()).all()),
            "max_abs_close_diff": float(np.abs(a.analysis_close.to_numpy() - b.analysis_close.to_numpy()).max()),
            "closes_bitwise_equal": bool(np.array_equal(a.analysis_close.to_numpy(), b.analysis_close.to_numpy())),
            "reference_equal": bool(np.array_equal(a.reference_price.to_numpy(), b.reference_price.to_numpy())),
            "reference_value": float(a.reference_price.iloc[0]),
            "validity_classes_equal": bool((a.validity_class.to_numpy() == b.validity_class.to_numpy()).all()),
            "effective_session_equal": bool((a.effective_session.astype(str).to_numpy() == b.effective_session.astype(str).to_numpy()).all()),
            "boundary_equal": bool((a.boundary.astype(str).to_numpy() == b.boundary.astype(str).to_numpy()).all()),
            "window_first_date": str(a.date.iloc[0]), "window_last_date": str(a.date.iloc[-1]),
            "analysis_episode_id_a": str(meta1.analysis_episode_id), "analysis_episode_id_b": str(meta2.analysis_episode_id),
            "effective_session": str(meta1.effective_session), "reference_date": str(meta1.reference_date),
            "boundary": str(meta1.boundary), "t_bottom": [int(meta1.t_bottom), int(meta2.t_bottom)],
            "rec_obs": [int(meta1.rec_obs) if pd.notna(meta1.rec_obs) else None,
                        int(meta2.rec_obs) if pd.notna(meta2.rec_obs) else None],
            "mrl_full": [float(meta1.mrl_full), float(meta2.mrl_full)],
            "c_full": [int(meta1.c_full), int(meta2.c_full)],
            "reference_price": [float(meta1.reference_price), float(meta2.reference_price)],
        }

    # ---- 34-event vs 33-episode statistic set ----
    epi_col = "analysis_episode_id"
    n_episodes = fin[epi_col].nunique()
    # dedupe: keep first event per episode_id
    ded = fin.sort_values("event_id").drop_duplicates(epi_col, keep="first").copy()

    s34 = summarize(fin)
    s33 = summarize(ded)

    deltas = {}
    for k in s34:
        va, vb = s34[k], s33.get(k)
        if isinstance(va, (int, float)) and not isinstance(va, bool) and isinstance(vb, (int, float)) and not isinstance(vb, bool):
            deltas[k] = vb - va

    # ---- released comparison columns for cross-check ----
    kv = pd.read_csv(REL / "outputs/FINAL_KM_CURVES.csv")
    surv = pd.read_csv(REL / "SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv")
    bvf = pd.read_csv(REL / "BASELINE_VS_FINAL.csv")

    released_final = surv[surv.condition == MAIN].set_index("horizon")
    released_b0 = surv[surv.condition == B0].set_index("horizon")

    # ---- B0 recompute ----
    has_b0 = len(b0frame) > 0
    b0_stats = summarize(b0frame) if has_b0 else None

    # ---- verbatim bootstrap replication (release's own loop, seed 2026110301) ----
    cfg = json.loads((REL / "config/final_analysis_v1.json").read_text(encoding="utf-8-sig"))
    seed = cfg["cluster_bootstrap_seed"]
    reps = cfg["cluster_bootstrap_reps"]
    boot_res = {}
    for cond, frame in (("FINAL", fin), ("B0", b0frame if has_b0 else None)):
        if frame is None:
            continue
        rng = np.random.default_rng(seed)
        groups_sec = dict(tuple(frame.groupby("security_id")))
        secs = list(groups_sec)
        draws = {h: [] for h in (20, 100)}
        for _ in range(reps):
            d = pd.concat([groups_sec[s] for s in rng.choice(secs, len(secs), replace=True)])
            k = km(d.duration, d.recovered)
            for h in draws:
                draws[h].append((1 - s_at(k, h), rmst(k, h)) if identifiable(k, h) else None)
        boot_res[cond] = {
            "seed": seed, "reps": reps, "security_clusters": len(secs),
            **{f"h{h}": {"identified": sum(x is not None for x in draws[h]),
                         "nonidentified": sum(x is None for x in draws[h]),
                         "recovery_ci": (np.percentile([x[0] for x in draws[h] if x], [2.5, 97.5]).tolist()
                                         if any(draws[h]) else []),
                         "rmst_ci": (np.percentile([x[1] for x in draws[h] if x], [2.5, 97.5]).tolist()
                                     if any(draws[h]) else [])}
               for h in draws},
        }

    out = {
        "item5_path_identity": dup,
        "item5_identical_path_groups": groups,
        "item5_34_event": s34,
        "item5_33_episode": s33,
        "item5_deltas_33_minus_34": deltas,
        "item5_n_episodes": int(n_episodes),
        "item5_deduped_event_dropped": sorted(set(fin.event_id) - set(ded.event_id)),
        "item6_final_recompute": s34,
        "item6_b0_recompute": b0_stats,
        "item6_released_final_survival": released_final.reset_index().to_dict("records"),
        "item6_released_b0_survival": released_b0.reset_index().to_dict("records"),
        "item6_bootstrap_verbatim_replication": boot_res,
        "item6_released_survival_cluster_bootstrap": json.loads(
            (REL / "outputs/SURVIVAL_CLUSTER_BOOTSTRAP.json").read_text(encoding="utf-8-sig")),
    }
    (OUT / "item5_6_stats.json").write_text(json.dumps(out, indent=2, default=str), encoding="utf-8")

    print("\n== item5 path identity ==")
    for k, v in dup.items():
        print(f"  {k}: {v}")
    print("\n== 34 events vs 33 episodes ==")
    keys = ["n", "securities", "recurrent_securities", "recoveries", "censored",
            "mrl_full_median", "mrl_full_mean", "mrl_full_q25", "mrl_full_q75",
            "mrl_full_min", "mrl_full_max", "path_obs_total", "path_obs_median",
            "relapse_n", "relapse_den", "km_t_max", "km_S_at_t_max", "km_n_risk_at_t_max",
            "risk_20", "risk_40", "risk_60", "risk_100",
            "km_rec_20", "km_rec_40", "km_rec_60", "km_rec_100",
            "rmst_20", "rmst_40", "rmst_60", "rmst_100"]
    for k in keys:
        print(f"  {k:28s} 34={s34.get(k)!s:>22s}  33={s33.get(k)!s:>22s}")
    print("\n== bootstrap verbatim ==")
    print(json.dumps(boot_res, indent=2, default=str)[:2000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
