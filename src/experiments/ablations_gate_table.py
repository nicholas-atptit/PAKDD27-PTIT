"""Reproduce all six gate-removal ablations from the original implementation.

Each gate is disabled by the project's own `omit` switch, one at a time, from the identical
baseline context (registry, panel, parameters, estimator). Nothing is carried over between
ablated runs.

The frozen release is protected: `build_registry()` calls `common.save()` for four artifacts,
so `common.save` is redirected into this workspace before any project module binds it.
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
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

REL_SCRIPTS = str(RELEASE / "scripts")
sys.path.insert(0, REL_SCRIPTS)

import common  # noqa: E402

W = Path(str(FINAL_WORK))
OUT = W / "ABLATIONS"
(OUT / "configs").mkdir(parents=True, exist_ok=True)
(OUT / "logs").mkdir(parents=True, exist_ok=True)
(OUT / "scripts").mkdir(parents=True, exist_ok=True)
SANDBOX = OUT / "logs" / "intercepted_writes"

_original_save = common.save


def guarded_save(df, name, *a, **k):
    SANDBOX.mkdir(parents=True, exist_ok=True)
    p = SANDBOX / Path(str(name)).name
    df.to_csv(p, index=False, encoding="utf-8-sig")
    print(f"[guard] intercepted write of {name} -> {p}", flush=True)


common.save = guarded_save

from common import ROOT, log, write  # noqa: E402
from vdq import io, price_qc, pipeline, estimands as es  # noqa: E402
from e4_registry import build_registry  # noqa: E402
from e4_measure import measure  # noqa: E402


def save(df, name):
    p = Path(name)
    if not p.is_absolute():
        p = OUT / p
    p.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(p, index=False, encoding="utf-8-sig")


t0 = time.time()
params = json.loads((ROOT / "config/historical_qc_params_v1_1.json").read_text(encoding="utf-8"))
policy = json.loads((ROOT / "config/final_analysis_v1.json").read_text(encoding="utf-8"))
prices = price_qc.classify(io.panel(), params, price_qc.suspension_evidence(io.population()))
ctx = pipeline.build_context(params, prices)
registry = build_registry(ctx)
log(f"baseline context ready in {time.time()-t0:.1f}s; registry {len(registry)} records")

GATES = list(pipeline.GATES)
BASE_CFG = dict(scenario="MAIN", omit=None, params=params, policy=policy,
                gates_enabled=GATES, registry_records=int(len(registry)),
                panel_rows=int(len(prices)))
(OUT / "configs" / "baseline.json").write_text(json.dumps(BASE_CFG, indent=2, default=str), encoding="utf-8")

runs = {"BASELINE_FULL_PIPELINE": measure(ctx, registry, "MAIN", None)}
for g in GATES:
    log(f"ablating {g}")
    cfg = dict(BASE_CFG)
    cfg.update(omit=g, gates_enabled=[x for x in GATES if x != g])
    (OUT / "configs" / f"without_{g}.json").write_text(json.dumps(cfg, indent=2, default=str), encoding="utf-8")
    runs[f"WITHOUT_{g.upper()}"] = measure(ctx, registry, "MAIN", g)
log(f"all runs complete in {time.time()-t0:.1f}s")


def extra(o):
    if not len(o):
        return {}
    c = es.km(o.duration, o.recovered)
    return dict(mrl_full_mean=float(o.mrl_full.mean()), mrl_full_min=float(o.mrl_full.min()),
                mrl_full_max=float(o.mrl_full.max()),
                mrl_full_sd=float(o.mrl_full.std(ddof=1)) if len(o) > 1 else np.nan,
                median_duration=float(o.duration.median()),
                rmst20=es.rmst(c, 20) if es.identifiable(c, 20) else np.nan,
                rmst40=es.rmst(c, 40) if es.identifiable(c, 40) else np.nan,
                rmst60=es.rmst(c, 60) if es.identifiable(c, 60) else np.nan)


for k in runs:
    runs[k]["summary"].update(extra(runs[k]["outcomes"]))

base = runs["BASELINE_FULL_PIPELINE"]
bo = base["outcomes"].set_index("event_id")
bc = base["cohort"].set_index("event_id")

# save every path table so the measurement layer can be re-checked independently
for k, v in runs.items():
    p = v.get("paths")
    if p is not None and len(p):
        save(p.assign(condition=k), OUT / "logs" / f"paths_{k}.csv")

summ = pd.DataFrame([dict(condition=k, removed_gate=("" if k.startswith("BASELINE") else k.replace("WITHOUT_", "").lower()),
                          **v["summary"]) for k, v in runs.items()])
save(summ, OUT / "gate_summary.csv")

rows, paths_rows, mrl_rows = [], [], []
for k, v in runs.items():
    if k.startswith("BASELINE"):
        continue
    gate = k.replace("WITHOUT_", "").lower()
    o = v["outcomes"].set_index("event_id")
    c = v["cohort"].set_index("event_id")
    added = sorted(set(o.index) - set(bo.index))
    removed = sorted(set(bo.index) - set(o.index))
    common_ids = sorted(set(o.index) & set(bo.index))
    counts = dict(root=0, boundary=0, session=0, path=0, censor=0, ref=0)
    for eid in common_ids:
        r0, r1 = bc.loc[eid], c.loc[eid]
        if str(r0.condition_canonical_event_id) != str(r1.condition_canonical_event_id):
            counts["root"] += 1
        if (pd.notna(r0.boundary) or pd.notna(r1.boundary)) and pd.Timestamp(r0.boundary) != pd.Timestamp(r1.boundary):
            counts["boundary"] += 1
        if pd.Timestamp(r0.effective_session) != pd.Timestamp(r1.effective_session):
            counts["session"] += 1
        if int(r0.path_len) != int(r1.path_len):
            counts["path"] += 1
        if str(bo.loc[eid, "censor"]) != str(o.loc[eid, "censor"]):
            counts["censor"] += 1
        if not np.isclose(float(bo.loc[eid, "reference_price"]), float(o.loc[eid, "reference_price"]),
                          atol=1e-12, rtol=0, equal_nan=True):
            counts["ref"] += 1
        mrl_rows.append(dict(gate=gate, event_id=eid, ticker=r1.ticker,
                             mrl_baseline=float(bo.loc[eid, "mrl_full"]),
                             mrl_ablated=float(o.loc[eid, "mrl_full"]),
                             mrl_delta=float(o.loc[eid, "mrl_full"]) - float(bo.loc[eid, "mrl_full"]),
                             duration_baseline=int(bo.loc[eid, "duration"]),
                             duration_ablated=int(o.loc[eid, "duration"]),
                             path_len_baseline=int(r0.path_len), path_len_ablated=int(r1.path_len),
                             recovered_baseline=bool(bo.loc[eid, "recovered"]),
                             recovered_ablated=bool(o.loc[eid, "recovered"]),
                             censor_baseline=str(bo.loc[eid, "censor"]), censor_ablated=str(o.loc[eid, "censor"])))
        paths_rows.append(dict(gate=gate, event_id=eid, ticker=r1.ticker,
                               root_changed=bool(str(r0.condition_canonical_event_id) != str(r1.condition_canonical_event_id)),
                               boundary_changed=bool((pd.notna(r0.boundary) or pd.notna(r1.boundary)) and
                                                     pd.Timestamp(r0.boundary) != pd.Timestamp(r1.boundary)),
                               session_changed=bool(pd.Timestamp(r0.effective_session) != pd.Timestamp(r1.effective_session)),
                               path_len_changed=bool(int(r0.path_len) != int(r1.path_len)),
                               reference_changed=bool(not np.isclose(float(bo.loc[eid, "reference_price"]),
                                                                     float(o.loc[eid, "reference_price"]),
                                                                     atol=1e-12, rtol=0, equal_nan=True)),
                               censor_changed=bool(str(bo.loc[eid, "censor"]) != str(o.loc[eid, "censor"]))))
    rows.append(dict(gate=gate, n=int(v["summary"].get("n", 0)),
                     securities=int(v["summary"].get("securities", 0)),
                     active_candidates=int(v["summary"].get("active_underlying_n", 0)),
                     events_added=len(added), events_removed=len(removed),
                     added_event_ids=";".join(added), removed_event_ids=";".join(removed),
                     matched=len(common_ids),
                     root_changed=counts["root"], boundary_changed=counts["boundary"],
                     session_changed=counts["session"], path_len_changed=counts["path"],
                     censor_changed=counts["censor"], reference_changed=counts["ref"],
                     mrl_median_baseline=float(base["summary"]["mrl_full_median"]),
                     mrl_median_ablated=float(v["summary"].get("mrl_full_median", np.nan)),
                     mrl_median_delta=float(v["summary"].get("mrl_full_median", np.nan)) - float(base["summary"]["mrl_full_median"]),
                     mrl_mean_ablated=float(v["summary"].get("mrl_full_mean", np.nan)),
                     recovery20_baseline=float(base["summary"]["km_rec_20"]),
                     recovery20_ablated=float(v["summary"].get("km_rec_20", np.nan)),
                     recovery60_ablated=float(v["summary"].get("km_rec_60", np.nan)),
                     recovery100_ablated=float(v["summary"].get("km_rec_100", np.nan)),
                     recovery100_identified=bool(v["summary"].get("km_rec_100_identifiable", False)),
                     rmst20_baseline=float(base["summary"]["rmst20"]),
                     rmst20_ablated=float(v["summary"].get("rmst20", np.nan)),
                     path_obs_baseline=int(base["summary"]["path_obs_total"]),
                     path_obs_ablated=int(v["summary"].get("path_obs_total", 0))))

CH = pd.DataFrame(rows)
P = pd.DataFrame(paths_rows)
M = pd.DataFrame(mrl_rows)
save(CH, OUT / "gate_event_changes.csv")
save(P, OUT / "gate_path_changes.csv")
save(M, OUT / "gate_mrl_differences.csv")

with pd.ExcelWriter(OUT / "all_six_gate_results.xlsx", engine="openpyxl") as xw:
    summ.to_excel(xw, sheet_name="gate_summary", index=False)
    CH.to_excel(xw, sheet_name="event_changes", index=False)
    P.to_excel(xw, sheet_name="path_changes", index=False)
    M.to_excel(xw, sheet_name="mrl_differences", index=False)
    per = []
    for g in GATES:
        sub = M[M.gate == g]
        per.append(dict(gate=g, matched=len(sub),
                        mrl_changed=int((sub.mrl_delta.abs() > 1e-12).sum()),
                        path_len_changed=int((sub.path_len_baseline != sub.path_len_ablated).sum()),
                        max_abs_mrl_delta=float(sub.mrl_delta.abs().max()) if len(sub) else np.nan,
                        mean_signed_mrl_delta=float(sub.mrl_delta.mean()) if len(sub) else np.nan))
    pd.DataFrame(per).to_excel(xw, sheet_name="per_gate_deltas", index=False)

# ---------------------------------------------------------------- independent cross-check
# Recompute MRL from the saved path tables with plain numpy, and rebuild the baseline paths
# from the raw panel independently of measure(), then compare.
panel = pd.read_parquet(ROOT / "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet")
panel["date"] = pd.to_datetime(panel["date"])
CLOCK = {"VALID_TRADED_OBSERVATION", "VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE"}
checks = []
for k, v in runs.items():
    pth = v.get("paths")
    if pth is None or not len(pth):
        continue
    o = v["outcomes"].set_index("event_id")
    for eid, g in pth.groupby("event_id"):
        if eid not in o.index:
            continue
        ref = float(o.loc[eid, "reference_price"])
        mrl = float((g.sort_values("date").analysis_close.to_numpy(float) / ref - 1).min())
        checks.append(dict(condition=k, event_id=eid, reported=float(o.loc[eid, "mrl_full"]),
                           recomputed=mrl, abs_diff=abs(mrl - float(o.loc[eid, "mrl_full"]))))
XC = pd.DataFrame(checks)
save(XC, OUT / "independent_mrl_crosscheck.csv")

# baseline path reconstruction from the panel
cof = base["cohort"].set_index("event_id")
rebuild = []
bysec = {s: g for s, g in panel.groupby("security_id")}
for eid, r in bo.iterrows():
    c = cof.loc[eid]
    g = bysec[c.security_id]
    p = g[g.date > pd.Timestamp(c.effective_session)]
    if pd.notna(c.boundary):
        p = p[p.date < pd.Timestamp(c.boundary)]
    ca = p[p.validity_class.eq("CORPORATE_ACTION_UNRESOLVED")]
    if len(ca):
        p = p[p.date < ca.date.iloc[0]]
    p = p[p.validity_class.isin(CLOCK)].sort_values("date")
    mrl = float((p.analysis_close.to_numpy(float) / float(r.reference_price) - 1).min()) if len(p) else np.nan
    rebuild.append(dict(event_id=eid, ticker=r.ticker, n_measure=int(r.c_full), n_rebuilt=len(p),
                        mrl_measure=float(r.mrl_full), mrl_rebuilt=mrl,
                        abs_diff=abs(mrl - float(r.mrl_full)) if len(p) else np.nan))
RB = pd.DataFrame(rebuild)
save(RB, OUT / "independent_path_rebuild_baseline.csv")

meta = dict(at_utc=datetime.now(timezone.utc).isoformat(), gates=GATES, conditions=list(runs),
            registry_records=int(len(registry)), panel_rows=int(len(prices)),
            runtime_s=round(time.time() - t0, 1),
            inputs=dict(panel=str(ROOT / "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet")),
            crosscheck=dict(mrl_rows=int(len(XC)), max_abs_diff=float(XC.abs_diff.max()) if len(XC) else None,
                            baseline_path_rows=int(len(RB)),
                            baseline_max_abs_diff=float(RB.abs_diff.max()) if len(RB) else None,
                            baseline_path_count_mismatches=int((RB.n_measure != RB.n_rebuilt).sum())))
(OUT / "run_metadata.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8")

print(summ[["condition", "n", "securities", "mrl_full_median", "km_rec_20", "path_obs_total"]].to_string())
print()
print(CH[["gate", "n", "events_added", "events_removed", "path_len_changed", "boundary_changed",
          "mrl_median_delta", "recovery20_ablated"]].to_string())
print()
print("independent MRL cross-check rows:", len(XC), "max abs diff:", XC.abs_diff.max() if len(XC) else None)
print("baseline path rebuild: max abs diff:", RB.abs_diff.max(), "count mismatches:",
      int((RB.n_measure != RB.n_rebuilt).sum()))
