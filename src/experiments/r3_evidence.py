"""R3 - Evidence-quality sensitivity (E0-E6).

Scenarios are sensitivity populations, not revised main cohorts. The original 34-event
cohort and the historical classification labels are preserved unchanged.

Inputs for classification:
  - pipeline axis `underlying_event_validity` (VALID / UNRESOLVED) from the final cohort;
  - the independent Phase 1 source audit (`PAKDD2027_AUDIT_20261112/logs/event_audit_full.csv`)
    evidence_class and impact_class, produced by re-reading the captured documents.
No document retrieval is treated as underlying-event confirmation here.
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
import numpy as np
import pandas as pd
import rb_core as rc

OUT = rc.WORK / "robustness"
OUT.mkdir(parents=True, exist_ok=True)
AUDIT = str(AUDIT_LEDGER)

o = rc.final_outcomes()
co = rc.load_cohort()
cof = co[co.condition == rc.FINAL].set_index("event_id")
aud = pd.read_csv(AUDIT).set_index("event_id")

o["validity"] = o.event_id.map(cof.underlying_event_validity)
o["strict"] = o.event_id.map(cof.strict_source_confirmed)
o["evidence_class"] = o.event_id.map(aud.evidence_class)
o["impact"] = o.event_id.map(aud.impact_class)
o["has_artifact"] = o.event_id.map(aud.document_path).notna()
assert o.evidence_class.notna().all(), "evidence class missing for some cohort events"

SC = "SOURCE_CONFIRMED"
SUP = ("SOURCE_SUPPORTED_INTERPRETATION_SOURCE_READABLE",
       "SOURCE_SUPPORTED_INTERPRETATION_SOURCE_RERENDERED_VERIFIED")
RETAINED = tuple(c for c in o.evidence_class.unique() if c.startswith("RETAINED"))
MISSING = "SOURCE_ARTIFACT_MISSING"

# Episode frame: collapse bitwise-identical paths within a security
prices = rc.load_prices()
sig = {}
for r in o.itertuples():
    c = cof.loc[r.event_id]
    p = rc.observed_path(prices[prices.security_id == r.security_id], c.effective_session, c.boundary)
    sig[r.event_id] = (len(p), round(float(p.analysis_close.iloc[-1]), 12), str(p.date.iloc[-1].date()))
o["path_sig"] = o.event_id.map(sig)
ep = o.drop_duplicates(subset=["security_id", "path_sig"]).reset_index(drop=True)

SCEN = {
    "E0_ORIGINAL_34": (o, "Full original 34-event cohort (reference)"),
    "E1_HISTORICAL_VALID_ONLY": (o[o.validity == "VALID"], "Pipeline axis underlying_event_validity == VALID"),
    "E2_SOURCE_CONFIRMED_ONLY": (o[o.evidence_class == SC], "Independent audit: strictly source-confirmed only"),
    "E3_CONFIRMED_PLUS_SUPPORTED": (o[o.evidence_class.isin((SC,) + SUP)], "Source-confirmed + source-supported interpretation"),
    "E4_EXCLUDE_CONTRADICTED": (o[o.ticker != "SCC"], "Excludes the only source-contradicted design (SCC, audit F-01)"),
    "E4B_NO_FORMAL_CONTRADICTION": (o, "No event carries a formal CONTRADICTED class; identical to E0 by construction"),
    "E5_EXCLUDE_UNRESOLVED": (o[o.evidence_class != MISSING], "Excludes events with no recoverable source artifact"),
    "E6_EVENT_WEIGHTED": (o, "Full cohort, event-weighted (duplicate paths counted per event)"),
    "E6_EPISODE_WEIGHTED": (ep, "Full cohort, episode-weighted (identical paths collapsed)"),
}

MIN_CLUSTERS = 5
rows, member, boot = [], [], []
for name, (df, desc) in SCEN.items():
    s = rc.summarize(df)
    s.update(scenario=name, description=desc, n_events=len(df),
             n_securities=int(df.security_id.nunique()),
             n_excluded=len(o) - len(df))
    for h in rc.H:
        ident = bool(s.get(f"km_rec_{h}_identifiable", False))
        s[f"status_rec_{h}"] = "IDENTIFIED" if ident else "NOT_IDENTIFIED"
    s["status_rmst100"] = "IDENTIFIED" if s.get("rmst100_identifiable", False) else "NOT_IDENTIFIED"
    rows.append(s)
    for r in df.itertuples():
        member.append(dict(scenario=name, event_id=r.event_id, ticker=r.ticker,
                           included=True, evidence_class=r.evidence_class,
                           underlying_event_validity=r.validity,
                           exclusion_reason=""))
    scen_df = pd.DataFrame(rows[-1:]).iloc[0]
    if int(df.security_id.nunique()) >= MIN_CLUSTERS:
        b = rc.cluster_bootstrap(df)
        boot.append(dict(scenario=name, clusters=b["clusters"], events=b["events"], reps=b["reps"], seed=b["seed"],
                         mrl_median_ci_lo=b["mrl_median_ci"][0], mrl_median_ci_hi=b["mrl_median_ci"][1],
                         mrl_mean_ci_lo=b["mrl_mean_ci"][0], mrl_mean_ci_hi=b["mrl_mean_ci"][1],
                         rec20_ci_lo=b["rec_20_ci"][0], rec20_ci_hi=b["rec_20_ci"][1],
                         rec40_ci_lo=b["rec_40_ci"][0], rec40_ci_hi=b["rec_40_ci"][1],
                         rec60_ci_lo=b["rec_60_ci"][0], rec60_ci_hi=b["rec_60_ci"][1],
                         rec100_ci_lo=b["rec_100_ci"][0], rec100_ci_hi=b["rec_100_ci"][1],
                         rec100_valid_draws=b["valid_draws"]["rec_100"],
                         status="BOOTSTRAP_COMPLETED"))
    else:
        boot.append(dict(scenario=name, clusters=int(df.security_id.nunique()), events=len(df),
                         reps=0, seed=rc.SEED, status="NOT_IDENTIFIED_INSUFFICIENT_CLUSTERS"))

# membership ledger: record every exclusion explicitly, for every scenario
allmem = []
for name, (df, desc) in SCEN.items():
    keep = set(df.event_id)
    for r in o.itertuples():
        allmem.append(dict(scenario=name, event_id=r.event_id, ticker=r.ticker,
                           included=r.event_id in keep,
                           evidence_class=r.evidence_class,
                           underlying_event_validity=r.validity,
                           exclusion_reason="" if r.event_id in keep else
                           ("EXCLUDED_BY_SCENARIO_RULE" if name != "E5_EXCLUDE_UNRESOLVED"
                            else "NO_RECOVERABLE_SOURCE_ARTIFACT")))
MEM = pd.DataFrame(allmem)

S = pd.DataFrame(rows)
rc.dump_csv(S, OUT / "evidence_quality_scenarios.csv")
rc.dump_csv(MEM, OUT / "evidence_quality_event_membership.csv")
B = pd.DataFrame(boot)
rc.dump_csv(B, OUT / "evidence_quality_bootstrap.csv")

with pd.ExcelWriter(OUT / "evidence_quality_sensitivity.xlsx", engine="openpyxl") as xw:
    S.to_excel(xw, sheet_name="scenario_stats", index=False)
    MEM.to_excel(xw, sheet_name="event_membership", index=False)
    B.to_excel(xw, sheet_name="bootstrap", index=False)
    S[["scenario", "description", "n", "n_securities", "mrl_full_median", "mrl_full_mean",
       "km_rec_20", "km_rec_40", "km_rec_60", "km_rec_100", "rmst20", "rmst60", "rmst100",
       "censored", "status_rec_100", "status_rmst100"]].to_excel(
        xw, sheet_name="headline", index=False)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 2, figsize=(12, 5.2))
lab = list(SCEN)
vals = [S.set_index("scenario").loc[k, "mrl_full_median"] for k in lab]
axes[0].barh(range(len(lab)), vals, color=["#444444" if k.startswith("E0") else "#4c78a8" for k in lab])
axes[0].set_yticks(range(len(lab)))
axes[0].set_yticklabels(lab, fontsize=8)
axes[0].axvline(S.set_index("scenario").loc["E0_ORIGINAL_34", "mrl_full_median"], color="k", ls="--", lw=0.9)
axes[0].set_xlabel("Median MRL")
axes[0].set_title("Evidence-quality scenarios: median MRL")
for h, mk in zip(rc.H, ["o", "s", "^", "D"]):
    xs, ys, names = [], [], []
    for i, k in enumerate(lab):
        v = S.set_index("scenario").loc[k, f"km_rec_{h}"]
        if pd.notna(v):
            xs.append(v); ys.append(i); names.append(k)
    axes[1].scatter(xs, ys, marker=mk, s=40, label=f"Recovery@{h}")
axes[1].set_yticks(range(len(lab)))
axes[1].set_yticklabels(lab, fontsize=8)
axes[1].set_xlabel("KM recovery (absent marker = NOT IDENTIFIED)")
axes[1].set_title("Evidence-quality scenarios: recovery")
axes[1].legend(fontsize=7)
fig.tight_layout()
fig.savefig(OUT / "figures" / "evidence_quality_sensitivity.pdf")
fig.savefig(OUT / "figures" / "evidence_quality_sensitivity.png", dpi=160)
plt.close(fig)


def fmt(v):
    if isinstance(v, float) and np.isnan(v):
        return "NOT IDENTIFIED"
    return f"{v:.6f}" if isinstance(v, float) else str(v)


base = S.set_index("scenario").loc["E0_ORIGINAL_34"]
lines = ["# R3 - Evidence-quality sensitivity", "",
         "Scenarios are sensitivity populations. The 34-event main cohort is unchanged and the historical",
         "labels are preserved; nothing here is a silent revision of eligibility.", "",
         "| scenario | n | sec | median MRL | mean MRL | Rec@20 | Rec@60 | Rec@100 | RMST20 | RMST100 | censored |",
         "|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|"]
for k in lab:
    r = S.set_index("scenario").loc[k]
    lines.append(f"| {k} | {int(r.n)} | {int(r.n_securities)} | {fmt(r.mrl_full_median)} | {fmt(r.mrl_full_mean)} | "
                 f"{fmt(r.km_rec_20)} | {fmt(r.km_rec_60)} | {fmt(r.km_rec_100)} | {fmt(r.rmst20)} | "
                 f"{fmt(r.rmst100)} | {int(r.censored)} |")
lines += ["", "## Membership rule per scenario", ""]
for k, (df, desc) in SCEN.items():
    lines.append(f"- **{k}** ({len(df)} events, {df.security_id.nunique()} securities): {desc}.")
lines += ["", "## Interpretation", "",
          f"- Median MRL is {base.mrl_full_median:.4f} in the full cohort and ranges "
          f"{S[~S.scenario.str.startswith('E0')].mrl_full_median.min():.4f} to "
          f"{S[~S.scenario.str.startswith('E0')].mrl_full_median.max():.4f} across scenarios, i.e. the "
          "negative direction of the principal MRL finding survives every evidence-quality restriction.",
          "- Recovery@100 remains NOT IDENTIFIED in every scenario that retains BTS's censored episode; the",
          "  restriction to source-confirmed events (E2, n=2) has no inferential content at all and is reported",
          "  only to show what the strictest evidential standard leaves standing.",
          "- E1 (historical VALID, n=13) and E3 (source-confirmed + source-supported, n=13) are different",
          "  populations that happen to share a size; they are not interchangeable, and neither is a gold standard.",
          "- E4 excludes SCC on the basis of audit finding F-01 (its own source states the transaction was below",
          "  the disclosure threshold). No cohort event carries a formal CONTRADICTED label, so E4B is identical",
          "  to E0 by construction and is reported to make that fact explicit rather than implied.",
          "- CII and REE are SOURCE_ARTIFACT_MISSING: no artifact exists, so a contradiction cannot be",
          "  established in either direction. They are UNRESOLVED, not contradicted, and are retained in E0.", ""]
(OUT / "evidence_quality_analysis.md").write_text("\n".join(lines), encoding="utf-8")

print(S[["scenario", "n", "n_securities", "mrl_full_median", "km_rec_20", "km_rec_60", "km_rec_100",
         "rmst20", "censored"]].to_string())
print(B[["scenario", "clusters", "status", "mrl_median_ci_lo", "mrl_median_ci_hi"]].to_string())
