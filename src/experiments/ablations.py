"""Section 5 - Reproduce all six gate-removal ablations with the ORIGINAL pipeline.

Each gate is removed by re-executing `e4_measure.measure(..., omit=<gate>)`, i.e. the
historical implementation's own ablation switch. Only one gate is disabled per run;
all other definitions (registry, panel, estimator, relapse window) are held fixed.
Nothing is read from the archived ablation CSV except for the reconciliation check.
"""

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
import sys
sys.path.insert(0, str(RELEASE / "scripts"))
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

# --- FROZEN-RELEASE GUARD -------------------------------------------------------
# e4_registry.build_registry() calls common.save() for four artifacts, which would
# rewrite files inside the sealed release. Redirect every such write into a sandbox
# BEFORE the project modules bind `save` via `from common import *`.
import common

SANDBOX = Path(str(RWORK / "logs/sandbox_writes"))


def _sandboxed_save(df, name, *a, **k):
    SANDBOX.mkdir(parents=True, exist_ok=True)
    out = SANDBOX / Path(str(name)).name
    df.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"[guard] intercepted write of {name} -> {out}", flush=True)


common.save = _sandboxed_save
from common import ROOT, log, write  # noqa: E402  (re-export after patching)
from vdq import io, price_qc, pipeline, estimands as es  # noqa: E402
from e4_registry import build_registry  # noqa: E402
from e4_measure import measure  # noqa: E402

OUT = __import__("pathlib").Path(str(RWORK / "ablations"))
OUT.mkdir(parents=True, exist_ok=True)


def save(df, name):
    """Local save: always an absolute path inside this working directory."""
    p = Path(name)
    if not p.is_absolute():
        p = OUT / p
    p.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(p, index=False, encoding="utf-8-sig")

t0 = time.time()
params = json.loads((ROOT / "config/historical_qc_params_v1_1.json").read_text(encoding="utf-8"))
prices = price_qc.classify(io.panel(), params, price_qc.suspension_evidence(io.population()))
ctx = pipeline.build_context(params, prices)
ev = build_registry(ctx)
log(f"context ready in {time.time()-t0:.1f}s; registry {len(ev)} records")

GATES = list(pipeline.GATES)
runs = {"FINAL_FULL_PIPELINE": measure(ctx, ev, "MAIN", None)}
for g in GATES:
    log(f"ablating {g}")
    runs[f"FINAL_WITHOUT_{g.upper()}"] = measure(ctx, ev, "MAIN", g)
log(f"all runs complete {time.time()-t0:.1f}s")


def extra(o):
    """Statistics the frozen summarize() does not emit, computed with the same estimators."""
    if not len(o):
        return {}
    c = es.km(o.duration, o.recovered)
    d = dict(mrl_full_mean=float(o.mrl_full.mean()), mrl_full_min=float(o.mrl_full.min()),
             mrl_full_max=float(o.mrl_full.max()),
             mrl_full_sd=float(o.mrl_full.std(ddof=1)) if len(o) > 1 else np.nan,
             median_duration=float(o.duration.median()),
             rmst20=es.rmst(c, 20) if es.identifiable(c, 20) else np.nan,
             rmst40=es.rmst(c, 40) if es.identifiable(c, 40) else np.nan,
             rmst60=es.rmst(c, 60) if es.identifiable(c, 60) else np.nan)
    return d


for k in runs:
    runs[k]["summary"].update(extra(runs[k]["outcomes"]))

base = runs["FINAL_FULL_PIPELINE"]
bo = base["outcomes"].set_index("event_id")
bc = base["cohort"].set_index("event_id")
bp = base["paths"]

summ = pd.DataFrame([dict(condition=k, removed_gate=("" if k == "FINAL_FULL_PIPELINE" else k.replace("FINAL_WITHOUT_", "").lower()),
                          **v["summary"]) for k, v in runs.items()])
save(summ, str(OUT / "gate_summary.csv"))

rows, paths_rows, mrl_rows = [], [], []
for k, v in runs.items():
    if k == "FINAL_FULL_PIPELINE":
        continue
    gate = k.replace("FINAL_WITHOUT_", "").lower()
    o = v["outcomes"].set_index("event_id")
    c = v["cohort"].set_index("event_id")
    added, removed = sorted(set(o.index) - set(bo.index)), sorted(set(bo.index) - set(o.index))
    common = sorted(set(o.index) & set(bo.index))
    matched = 0
    changed_root = changed_boundary = changed_session = changed_path = changed_censor = changed_ref = 0
    for eid in common:
        matched += 1
        r0, r1 = bc.loc[eid], c.loc[eid]
        if r0.condition_canonical_event_id != r1.condition_canonical_event_id and \
                str(r1.condition_canonical_event_id) != eid:
            changed_root += 1
        if pd.notna(r0.boundary) or pd.notna(r1.boundary):
            if pd.Timestamp(r0.boundary) != pd.Timestamp(r1.boundary):
                changed_boundary += 1
        if pd.Timestamp(r0.effective_session) != pd.Timestamp(r1.effective_session):
            changed_session += 1
        if int(r0.path_len) != int(r1.path_len):
            changed_path += 1
        if str(bo.loc[eid, "censor"]) != str(o.loc[eid, "censor"]):
            changed_censor += 1
        if not np.isclose(float(bo.loc[eid, "reference_price"]), float(o.loc[eid, "reference_price"]),
                          atol=1e-12, rtol=0, equal_nan=True):
            changed_ref += 1
        mrl_rows.append(dict(gate=gate, event_id=eid, ticker=r1.ticker,
                             mrl_baseline=float(bo.loc[eid, "mrl_full"]), mrl_ablated=float(o.loc[eid, "mrl_full"]),
                             mrl_delta=float(o.loc[eid, "mrl_full"]) - float(bo.loc[eid, "mrl_full"]),
                             duration_baseline=int(bo.loc[eid, "duration"]), duration_ablated=int(o.loc[eid, "duration"]),
                             duration_delta=int(o.loc[eid, "duration"]) - int(bo.loc[eid, "duration"]),
                             path_len_baseline=int(r0.path_len), path_len_ablated=int(r1.path_len),
                             recovered_baseline=bool(bo.loc[eid, "recovered"]), recovered_ablated=bool(o.loc[eid, "recovered"]),
                             censor_baseline=str(bo.loc[eid, "censor"]), censor_ablated=str(o.loc[eid, "censor"])))
        paths_rows.append(dict(gate=gate, event_id=eid, ticker=r1.ticker,
                               root_changed=bool(r0.condition_canonical_event_id != r1.condition_canonical_event_id),
                               boundary_changed=bool(pd.Timestamp(r0.boundary) != pd.Timestamp(r1.boundary)
                                                     if (pd.notna(r0.boundary) or pd.notna(r1.boundary)) else False),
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
                     matched_denominator=matched,
                     matched_root_changed=changed_root, matched_boundary_changed=changed_boundary,
                     matched_session_changed=changed_session, matched_path_len_changed=changed_path,
                     matched_censor_changed=changed_censor, matched_reference_changed=changed_ref,
                     mrl_median_baseline=float(base["summary"]["mrl_full_median"]),
                     mrl_median_ablated=float(v["summary"].get("mrl_full_median", np.nan)),
                     mrl_median_delta=float(v["summary"].get("mrl_full_median", np.nan)) - float(base["summary"]["mrl_full_median"]),
                     mrl_mean_baseline=float(base["summary"]["mrl_full_mean"]),
                     mrl_mean_ablated=float(v["summary"].get("mrl_full_mean", np.nan)),
                     recovery20_baseline=float(base["summary"]["km_rec_20"]),
                     recovery20_ablated=float(v["summary"].get("km_rec_20", np.nan)),
                     recovery60_ablated=float(v["summary"].get("km_rec_60", np.nan)),
                     recovery100_ablated=float(v["summary"].get("km_rec_100", np.nan)),
                     recovery100_identifiable=bool(v["summary"].get("km_rec_100_identifiable", False)),
                     rmst20_baseline=base["summary"]["rmst20"], rmst20_ablated=v["summary"].get("rmst20", np.nan),
                     path_obs_total=int(v["summary"].get("path_obs_total", 0)),
                     path_obs_baseline=int(base["summary"]["path_obs_total"]),
                     censored=int(v["summary"].get("censored", 0))))

CH = pd.DataFrame(rows)
save(CH, str(OUT / "gate_event_changes.csv"))
P = pd.DataFrame(paths_rows)
save(P, str(OUT / "gate_path_changes.csv"))
M = pd.DataFrame(mrl_rows)
save(M, str(OUT / "gate_mrl_differences.csv"))

with pd.ExcelWriter(OUT / "all_six_gate_results.xlsx", engine="openpyxl") as xw:
    summ.to_excel(xw, sheet_name="gate_summary", index=False)
    CH.to_excel(xw, sheet_name="event_changes", index=False)
    P.to_excel(xw, sheet_name="path_changes", index=False)
    M.to_excel(xw, sheet_name="mrl_differences", index=False)
    per = []
    for g in GATES:
        sub = M[M.gate == g]
        per.append(dict(gate=g, matched=len(sub),
                        events_gt_1e_6=int((sub.mrl_delta.abs() > 1e-6).sum()),
                        events_gt_1e_4=int((sub.mrl_delta.abs() > 1e-4).sum()),
                        max_abs_mrl_delta=float(sub.mrl_delta.abs().max()) if len(sub) else np.nan,
                        median_abs_mrl_delta=float(sub.mrl_delta.abs().median()) if len(sub) else np.nan,
                        mean_signed_mrl_delta=float(sub.mrl_delta.mean()) if len(sub) else np.nan))
    pd.DataFrame(per).to_excel(xw, sheet_name="per_gate_deltas", index=False)

# ---------------------------------------------------------------- reconciliation with the archive
archive = pd.read_csv(ROOT / "FINAL_QC_ABLATIONS.csv")
recon = []
for _, a in archive.iterrows():
    gate = a.removed_gate
    mine = summ[summ.removed_gate == gate]
    if not len(mine):
        recon.append(dict(gate=gate, status="MISSING_IN_RERUN"))
        continue
    m = mine.iloc[0]
    fields = [f for f in ["n", "securities", "mrl_full_median", "recoveries", "censored",
                          "path_obs_total", "km_rec_20", "km_rec_40", "km_rec_60", "rmst20"]
              if f in archive.columns]
    rec = dict(gate=gate)
    compared = 0
    for f in fields:
        av = pd.to_numeric(a.get(f), errors="coerce")
        if pd.isna(av):
            rec[f"{f}_archive"] = np.nan
            rec[f"{f}_rerun"] = pd.to_numeric(m.get(f), errors="coerce")
            rec[f"{f}_match"] = None   # not archived; not a comparable field
            continue
        compared += 1
        mv = pd.to_numeric(m.get(f), errors="coerce")
        rec[f"{f}_archive"] = av
        rec[f"{f}_rerun"] = mv
        rec[f"{f}_match"] = bool(np.isclose(float(av), float(mv), atol=1e-12, rtol=0, equal_nan=True))
    rec["fields_compared"] = compared
    rec["all_match"] = all(rec[f"{f}_match"] for f in fields
                           if rec.get(f"{f}_match") is not None)
    recon.append(rec)
R = pd.DataFrame(recon)
save(R, str(OUT / "gate_archive_reconciliation.csv"))

# ---------------------------------------------------------------- classification
analysis = json.loads((ROOT / "config/final_analysis_v1.json").read_text())
cls = []
for _, r in CH.iterrows():
    has_effect = (r.events_added or r.events_removed or r.matched_path_len_changed or
                  r.matched_boundary_changed or r.matched_censor_changed or
                  abs(r.mrl_median_delta) > 1e-12)
    cls.append(dict(gate=r.gate,
                    executed=True,
                    reproduced_from_source=True,
                    archive_match=bool(R.set_index("gate").loc[r.gate, "all_match"]),
                    effect_class=("MATERIAL" if abs(r.mrl_median_delta) > 1e-3 or r.events_added or r.events_removed
                                  else "COMPOSITION_ONLY" if r.matched_path_len_changed or r.matched_boundary_changed
                                  else "NULL"),
                    status=("PASS" if has_effect else "PASS_NULL_RESULT"),
                    note=("executed on the shipped panel with the original omit switch" if has_effect
                          else "no event, path, boundary or MRL change: gate is non-binding on this cohort")))
CL = pd.DataFrame(cls)
save(CL, str(OUT / "gate_verification_status.csv"))

write(str(OUT / "ablation_run_meta.json"),
      dict(at_utc=__import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
           gates=GATES, conditions=list(runs), registry_records=int(len(ev)),
           panel_rows=int(len(prices)), runtime_s=round(time.time() - t0, 1),
           estimator="vdq.estimands (frozen)", horizon_policy=analysis["horizons"]))

print(summ[["condition", "n", "securities", "mrl_full_median", "km_rec_20", "km_rec_60", "rmst20"]].to_string())
print()
print(CH[["gate", "n", "events_added", "events_removed", "matched_path_len_changed",
          "matched_boundary_changed", "mrl_median_delta", "recovery20_ablated"]].to_string())
print()
print(R[["gate", "all_match"]].to_string())
