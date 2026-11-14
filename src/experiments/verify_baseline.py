"""Reproduce the published 34-event baseline with an independent estimator layer.

Gate for all downstream work: if any published statistic cannot be reproduced to
1e-12 from the shipped panel, every later contrast is uninterpretable.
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
sys.path.insert(0, str(RWORK / "scripts"))
import json
import numpy as np
import pandas as pd
import rb_core as rc

o = rc.final_outcomes()
co = rc.load_cohort()
m = rc.summarize(o)
pub_row = pd.read_csv(rc.ROOT / "FINAL_QC_ABLATIONS.csv").query("condition=='FINAL_WITHOUT_BOUNDARIES'")  # placeholder guard
base = pd.read_csv(rc.ROOT / "FINAL_QC_ABLATIONS.csv")
print("conditions in FINAL_QC_ABLATIONS:", base.condition.tolist())

# Published full-pipeline baseline lives in BASELINE_VS_FINAL.csv
bf = pd.read_csv(rc.ROOT / "BASELINE_VS_FINAL.csv")
pub = bf[bf.condition == rc.FINAL].iloc[0]
checks = []
keys = ["n", "securities", "recurrent_securities", "recoveries", "censored", "censored_next_shock",
        "censored_admin", "censored_discontinuity", "recovered_at_obs1", "never_below_ref",
        "mrl_full_median", "mrl_full_q25", "mrl_full_q75", "t_bottom_median", "t_bottom_q25",
        "t_bottom_q75", "relapse_n", "relapse_den", "relapse_incomplete_followup", "path_obs_total",
        "path_obs_median", "relapse_rate",
        "km_rec_20", "km_rec_40", "km_rec_60", "km_rec_100", "mrl_20_median", "mrl_40_median",
        "mrl_60_median", "mrl_100_median", "rmst100", "rmst_to_t_max", "risk_100"]
for k in keys:
    expected = pd.to_numeric(pub.get(k), errors="coerce")
    actual = m.get(k, np.nan)
    ok = bool(np.isclose(float(actual), float(expected), atol=1e-12, rtol=0, equal_nan=True))
    checks.append(dict(metric=k, published=expected, recomputed=actual, pass_check=ok))
chk = pd.DataFrame(checks)
rc.dump_csv(chk, rc.WORK / "logs" / "baseline_reproduction_check.csv")
print(chk.to_string())
print("\nALL MATCH:", chk.pass_check.all())

# Independent RMST integrator cross-check on the same durations
chk2 = []
for k, h in (("rmst20", 20), ("rmst40", 40), ("rmst60", 60), ("rmst100", 100)):
    a, b = m.get(k, np.nan), m.get(k + "_independent", np.nan)
    chk2.append(dict(metric=k, step_integrator=a, independent_grid=b, abs_diff=abs(a - b) if pd.notna(a) else np.nan))
c2 = pd.DataFrame(chk2)
rc.dump_csv(c2, rc.WORK / "logs" / "rmst_crosscheck.csv")
print(c2.to_string())

# Path-level re-derivation from the raw panel for every one of the 34 events
prices = rc.load_prices()
bysec = {s: g for s, g in prices.groupby("security_id")}
coi = co[co.condition == rc.FINAL].set_index("event_id")
rows = []
for r in o.itertuples():
    c = coi.loc[r.event_id]
    p = rc.observed_path(bysec[r.security_id], c.effective_session, c.boundary, True, True)
    got = rc.path_outcome(p.analysis_close.to_numpy(float), float(r.reference_price))
    rows.append(dict(event_id=r.event_id, ticker=r.ticker, path_n=len(p), saved_n=int(r.c_full),
                     mrl_saved=r.mrl_full, mrl_rebuilt=got["mrl_full"], tbottom_saved=int(r.t_bottom),
                     tbottom_rebuilt=got["t_bottom"], rec_saved=bool(r.recovered), rec_rebuilt=got["recovered"],
                     first_ok=bool(pd.Timestamp(r.first_date) == p.date.iloc[0]) if len(p) else False,
                     last_ok=bool(pd.Timestamp(r.last_date) == p.date.iloc[-1]) if len(p) else False))
pr = pd.DataFrame(rows)
pr["mrl_abs_diff"] = (pr.mrl_saved - pr.mrl_rebuilt).abs()
rc.dump_csv(pr, rc.WORK / "logs" / "path_rebuild_check.csv")
print("\npath rebuild: max |mrl diff| =", pr.mrl_abs_diff.max(),
      "| n mismatches:", int((pr.saved_n != pr.path_n).sum()),
      "| rec mismatches:", int((pr.rec_saved != pr.rec_rebuilt).sum()),
      "| first/last mismatches:", int((~pr.first_ok).sum()), int((~pr.last_ok).sum()))

summary = dict(
    events=len(o), securities=int(o.security_id.nunique()),
    all_published_metrics_match=bool(chk.pass_check.all()),
    metrics_checked=len(chk),
    path_rebuild_max_abs_mrl_diff=float(pr.mrl_abs_diff.max()),
    path_count_mismatches=int((pr.saved_n != pr.path_n).sum()),
    rmst_max_crosscheck_abs_diff=float(c2.abs_diff.max()),
    baseline_mrl_median=float(m["mrl_full_median"]),
)
rc.dump_json(summary, rc.WORK / "logs" / "baseline_reproduction_summary.json")
print(json.dumps(summary, indent=2))
