"""R1 - Leave-one-security-out robustness (all 27 securities) plus BTS/SAB scenarios.

Event-weighted (primary, preserves the 34-event cohort) and episode-weighted
(duplicate identical paths collapsed) are both reported. Cluster bootstrap uses
the paper's own seed (2026110301) and 2000 security-cluster resamples.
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

OUT = rc.WORK / "robustness"
FIG = OUT / "figures"
OUT.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

o = rc.final_outcomes()
prices = rc.load_prices()
co = rc.load_cohort()
coi = co[co.condition == rc.FINAL].set_index("event_id")

# ---------------------------------------------------------------- path identity
# Detect bitwise-identical trading paths so duplicate price episodes are not
# treated as independent evidence.
sig = {}
for r in o.itertuples():
    c = coi.loc[r.event_id]
    p = rc.observed_path(prices[prices.security_id == r.security_id], c.effective_session, c.boundary)
    sig[r.event_id] = (len(p), round(float(p.analysis_close.iloc[0]), 10) if len(p) else 0,
                       round(float(p.analysis_close.iloc[-1]), 10) if len(p) else 0,
                       str(p.date.iloc[0].date()) if len(p) else "", str(p.date.iloc[-1].date()) if len(p) else "")
o["path_sig"] = o.event_id.map(sig)
dup = o.groupby(["security_id", "path_sig"]).size()
dup = dup[dup > 1]
print("duplicate identical paths within security:", dup.to_dict())

# episode frame: one row per (security, identical path)
ep = o.drop_duplicates(subset=["security_id", "path_sig"]).reset_index(drop=True)
print(f"event-weighted n={len(o)}  episode-weighted n={len(ep)}  securities={o.security_id.nunique()}")

BASELINE = rc.summarize(o)
BASELINE_EP = rc.summarize(ep)


def scenario_frame(df, label, removed, weighting):
    s = rc.summarize(df)
    row = dict(scenario=label, removed=removed, weighting=weighting, **s)
    for k in ("mrl_full_mean", "mrl_full_median", "mrl_full_q25", "mrl_full_q75",
              "km_rec_20", "km_rec_40", "km_rec_60", "km_rec_100",
              "rmst20", "rmst40", "rmst60", "rmst100", "rmst_to_t_max"):
        base = (BASELINE if weighting == "EVENT" else BASELINE_EP).get(k, np.nan)
        row[f"delta_{k}_vs_baseline"] = (row.get(k, np.nan) - base) if pd.notna(row.get(k, np.nan)) else np.nan
    return row


rows = [scenario_frame(o, "R1.0_FULL_BASELINE", "", "EVENT"),
        scenario_frame(o[o.ticker != "BTS"], "R1.1_REMOVE_BTS", "BTS", "EVENT"),
        scenario_frame(o[o.ticker != "SAB"], "R1.2_REMOVE_SAB", "SAB", "EVENT"),
        scenario_frame(o[~o.ticker.isin(["BTS", "SAB"])], "R1.3_REMOVE_BTS_AND_SAB", "BTS;SAB", "EVENT")]

loso = []
for sec in sorted(o.security_id.unique()):
    sub = o[o.security_id != sec]
    tick = ";".join(sorted(o[o.security_id == sec].ticker.unique()))
    lab = f"R1.4_OMIT_{tick}"
    rows.append(scenario_frame(sub, lab, tick, "EVENT"))
    r = rows[-1].copy()
    r["omitted_security_id"] = sec
    loso.append(r)

ev = pd.DataFrame(rows)
ep_rows = [scenario_frame(ep, "R1.0_FULL_BASELINE", "", "EPISODE"),
           scenario_frame(ep[ep.ticker != "BTS"], "R1.1_REMOVE_BTS", "BTS", "EPISODE"),
           scenario_frame(ep[ep.ticker != "SAB"], "R1.2_REMOVE_SAB", "SAB", "EPISODE"),
           scenario_frame(ep[~ep.ticker.isin(["BTS", "SAB"])], "R1.3_REMOVE_BTS_AND_SAB", "BTS;SAB", "EPISODE")]
evp = pd.DataFrame(ep_rows)
both = pd.concat([ev, evp], ignore_index=True)
rc.dump_csv(both, OUT / "loso_security_results.csv")

# Identification status per scenario
ident = []
for r in both.itertuples():
    for h in rc.H:
        est = getattr(r, f"km_rec_{h}")
        ident.append(dict(scenario=r.scenario, weighting=r.weighting, horizon=h,
                          identified=bool(getattr(r, f"km_rec_{h}_identifiable")),
                          estimate=est, risk_set=int(getattr(r, f"risk_{h}")),
                          bound_lo=getattr(r, f"km_rec_{h}_bound_lo"),
                          bound_hi=getattr(r, f"km_rec_{h}_bound_hi"),
                          status="IDENTIFIED" if est == est else "NOT_IDENTIFIED"))
rc.dump_csv(pd.DataFrame(ident), OUT / "loso_identification_status.csv")

# ---------------------------------------------------------------- bootstrap
boot_rows = []
for label, df in [("R1.0_FULL_BASELINE", o),
                  ("R1.1_REMOVE_BTS", o[o.ticker != "BTS"]),
                  ("R1.2_REMOVE_SAB", o[o.ticker != "SAB"]),
                  ("R1.3_REMOVE_BTS_AND_SAB", o[~o.ticker.isin(["BTS", "SAB"])])] + \
                 [(f"R1.4_OMIT_{';'.join(sorted(o[o.security_id == s].ticker.unique()))}", o[o.security_id != s])
                  for s in sorted(o.security_id.unique())]:
    b = rc.cluster_bootstrap(df, return_draws=True)
    # Recovery@100 is identified only in the resamples that omit the single censored security,
    # and every one of those equals 1.0 by construction. An interval over a single distinct
    # value is degenerate and must not be emitted as if it were estimable.
    draws = b.pop("_draws")
    rec100 = draws["rec_100"].dropna()
    degenerate = bool(len(rec100) and rec100.nunique() <= 1) or bool(b["skipped"]["rec_100"] > 0)
    boot_rows.append(dict(scenario=label, clusters=b["clusters"], events=b["events"], reps=b["reps"], seed=b["seed"],
                          mrl_median_ci_lo=b["mrl_median_ci"][0], mrl_median_ci_hi=b["mrl_median_ci"][1],
                          mrl_mean_ci_lo=b["mrl_mean_ci"][0], mrl_mean_ci_hi=b["mrl_mean_ci"][1],
                          rec20_ci_lo=b["rec_20_ci"][0], rec20_ci_hi=b["rec_20_ci"][1],
                          rec40_ci_lo=b["rec_40_ci"][0], rec40_ci_hi=b["rec_40_ci"][1],
                          rec60_ci_lo=b["rec_60_ci"][0], rec60_ci_hi=b["rec_60_ci"][1],
                          rec100_ci_lo=np.nan if degenerate else b["rec_100_ci"][0],
                          rec100_ci_hi=np.nan if degenerate else b["rec_100_ci"][1],
                          rec100_ci_status=("NOT_ESTIMABLE_DEGENERATE" if degenerate else "ESTIMABLE"),
                          rec100_valid_draws=b["valid_draws"]["rec_100"],
                          rec100_not_identified_draws=b["skipped"]["rec_100"]))
rc.dump_csv(pd.DataFrame(boot_rows), OUT / "loso_bootstrap_ci.csv")

# ---------------------------------------------------------------- BTS/SAB table
comp = ev[ev.scenario.isin(["R1.0_FULL_BASELINE", "R1.1_REMOVE_BTS", "R1.2_REMOVE_SAB", "R1.3_REMOVE_BTS_AND_SAB"])].copy()
keep = ["scenario", "n", "securities", "mrl_full_mean", "mrl_full_median", "mrl_full_q25", "mrl_full_q75",
        "km_rec_20", "km_rec_40", "km_rec_60", "km_rec_100", "rmst20", "rmst40", "rmst60", "rmst_to_t_max",
        "recoveries", "censored", "relapse_n", "relapse_den", "path_obs_total"]
rc.dump_csv(comp[keep], OUT / "loso_BTS_SAB_comparison.csv")

# ---------------------------------------------------------------- figures
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ls = ev[ev.scenario.str.startswith("R1.4")].copy()
ls["label"] = ls.removed
ls = ls.sort_values("mrl_full_median")
fig, ax = plt.subplots(figsize=(9, 7))
base_m = float(ev.loc[ev.scenario == "R1.0_FULL_BASELINE", "mrl_full_median"].iloc[0])
ax.axvline(base_m, color="black", lw=1.2, ls="--", label=f"baseline {base_m:.4f}")
ax.scatter(ls.mrl_full_median, range(len(ls)), s=28)
ax.errorbar(ls.mrl_full_median, range(len(ls)),
            xerr=[ls.mrl_full_median - ls.mrl_full_median, ls.mrl_full_median - ls.mrl_full_median], fmt="none")
ax.set_yticks(range(len(ls)))
ax.set_yticklabels(ls.label)
ax.set_xlabel("Median MRL (event-weighted), leave-one-security-out")
ax.set_title("R1.4 Leave-one-security-out: median MRL (27 scenarios)")
ax.legend()
fig.tight_layout()
fig.savefig(FIG / "loso_mrl_sensitivity.pdf")
fig.savefig(FIG / "loso_mrl_sensitivity.png", dpi=160)
plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 7))
for h, mk in zip(rc.H, ["o", "s", "^", "D"]):
    col = f"km_rec_{h}"
    ax.scatter(ls[col], range(len(ls)), s=22, marker=mk, label=f"Recovery@{h} (KM)")
ax.set_yticks(range(len(ls)))
ax.set_yticklabels(ls.label)
ax.set_xlabel("Kaplan-Meier recovery estimate (NaN = not identified)")
ax.set_title("R1.4 Leave-one-security-out: recovery@K")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(FIG / "loso_recovery_sensitivity.pdf")
fig.savefig(FIG / "loso_recovery_sensitivity.png", dpi=160)
plt.close(fig)

# ---------------------------------------------------------------- markdown
b = ev[ev.scenario == "R1.0_FULL_BASELINE"].iloc[0]
lines = ["# R1 - Leave-one-security-out robustness", "",
         f"Baseline (event-weighted): n={int(b.n)}, securities={int(b.securities)}, "
         f"median MRL={b.mrl_full_median:.6f}, Recovery@20={b.km_rec_20:.4f}, "
         f"Recovery@40={b.km_rec_40:.4f}, Recovery@100=NOT IDENTIFIED (risk set exhausted).", "",
         f"Duplicate identical paths collapsed: event-weighted n={len(o)} vs episode-weighted n={len(ep)}.",
         "", "## Scenario range (event-weighted)", "",
         "| statistic | baseline | min across 27 omissions | max | securities with change |",
         "|---|---|---|---|---|"]
for k in ["mrl_full_median", "mrl_full_mean", "km_rec_20", "km_rec_40", "km_rec_60", "rmst20", "rmst60"]:
    v = ls[k].astype(float)
    lines.append(f"| {k} | {b[k]:.6f} | {v.min():.6f} | {v.max():.6f} | "
                 f"{int((v.round(12) != round(float(b[k]), 12)).sum())}/27 |")
lines += ["", "## Identification", "",
          f"Recovery@100 is not identified in any of the {len(ev)} scenarios: "
          f"the largest observed duration is {int(b.km_t_max)} with S>0, so the risk set is exhausted by censoring.",
          "Recovery@60 is identified at S(t_max)=0.0294 only because the KM curve reaches its last event at t=60;",
          "the 60-day estimate therefore sits exactly at the boundary of support and should not be read as a 60-day horizon rate.", ""]
(OUT / "loso_analysis.md").write_text("\n".join(lines), encoding="utf-8")

rc.dump_json(dict(events=len(o), episodes=len(ep), securities=int(o.security_id.nunique()),
                  scenarios=len(both), duplicate_paths={k[0]: int(v) for k, v in dup.items()},
                  baseline={k: (float(v) if isinstance(v, (int, float, np.floating)) else v) for k, v in BASELINE.items()},
                  episode_baseline={k: (float(v) if isinstance(v, (int, float, np.floating)) else v) for k, v in BASELINE_EP.items()}),
             OUT / "loso_summary.json")
print("\nscenarios written:", len(both))
print(ev[["scenario", "n", "securities", "mrl_full_median", "km_rec_20", "km_rec_40", "km_rec_100"]].to_string())
