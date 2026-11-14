"""R2 - Event-boundary policy sensitivity (four policies, all executed).

A  : next EVENT boundary - next *active candidate* on a strictly later session
     (the pipeline's rule, `e4_measure.boundaries` over the 46 active candidates).
B  : next OUTCOME-ELIGIBLE boundary - only later active candidates that themselves
     produce an outcome truncate the window. RETROSPECTIVE: a later event's outcome
     eligibility is settled by prices observed after that later event.
C  : next DISCLOSURE boundary - any later registry record truncates, including
     non-canonical and non-active duplicates (the pre-canonicalisation reading).
A0 : historical FROZEN next-session boundary shipped with the original B0 registry.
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

o = rc.final_outcomes()
co = rc.load_cohort()
prices = rc.load_prices()
cof = co[co.condition == rc.FINAL].copy()
act = cof[cof.active].copy()

rows = []
for r in o.itertuples():
    c = cof[cof.event_id == r.event_id].iloc[0]
    same_act = act[act.security_id == c.security_id].sort_values(["effective_session", "event_id"])
    same_all = cof[cof.security_id == c.security_id].sort_values(["effective_session", "event_id"])
    later_act = same_act[same_act.effective_session > c.effective_session]
    later_all = same_all[same_all.effective_session > c.effective_session]

    rec = dict(event_id=r.event_id, ticker=r.ticker, security_id=c.security_id, market=c.market,
               effective_session=c.effective_session, reference_price=float(r.reference_price),
               boundary_A=c.boundary, boundary_event_A=c.boundary_event_id)

    b = later_act[later_act.outcome_eligible]
    rec["boundary_B"] = b.effective_session.iloc[0] if len(b) else pd.NaT
    rec["boundary_event_B"] = b.event_id.iloc[0] if len(b) else ""

    rec["boundary_C"] = later_all.effective_session.iloc[0] if len(later_all) else pd.NaT
    rec["boundary_event_C"] = later_all.event_id.iloc[0] if len(later_all) else ""

    frozen = pd.to_datetime(c.frozen_next_session, errors="coerce")
    if pd.isna(frozen):
        orig = cof[(cof.security_id == c.security_id) & cof.original_registry_member.astype(bool) &
                   (cof.effective_session > c.effective_session)].sort_values("effective_session")
        rec["boundary_A0"] = orig.effective_session.iloc[0] if len(orig) else pd.NaT
        rec["boundary_event_A0"] = orig.event_id.iloc[0] if len(orig) else ""
        rec["A0_source"] = "ORIGINAL_REGISTRY_TIMELINE" if len(orig) else "NO_LATER_ORIGINAL_RECORD"
    else:
        rec["boundary_A0"] = frozen
        rec["boundary_event_A0"] = "FROZEN_ORIGINAL_BOUNDARY"
        rec["A0_source"] = "FROZEN_ORIGINAL_BOUNDARY"

    rec["n_later_active"] = len(later_act)
    rec["n_later_records_all"] = len(later_all)
    rec["n_later_nonactive_records"] = int((~later_all.active.astype(bool)).sum())
    rows.append(rec)

bd = pd.DataFrame(rows)


def recompute(col):
    res = []
    for r in o.itertuples():
        c = cof[cof.event_id == r.event_id].iloc[0]
        b = bd.loc[bd.event_id == r.event_id, col].iloc[0]
        g = prices[prices.security_id == r.security_id]
        post = g[g.date > c.effective_session]
        p = post[post.date < b] if pd.notna(b) else post
        disc = False
        ca = p[p.validity_class.eq("CORPORATE_ACTION_UNRESOLVED")]
        if len(ca):
            cut = ca.date.iloc[0]
            disc = True
            p = p[p.date < cut]
        p = p[p.validity_class.isin(rc.CLOCK_CLASSES)].sort_values("date")
        if not len(p):
            res.append(dict(event_id=r.event_id, path_n=0, mrl_full=np.nan, recovered=False,
                            duration=np.nan, censor="ZERO_RETAINED_VALID_CLOCK", rec_obs=np.nan,
                            t_bottom=np.nan, last_date=pd.NaT, first_date=pd.NaT))
            continue
        out = rc.path_outcome(p.analysis_close.to_numpy(float), float(r.reference_price))
        if out["recovered"]:
            cen = ""
        elif disc:
            cen = "PRICE_DISCONTINUITY"
        elif pd.notna(b) and len(post) and b <= post.date.max():
            cen = "NEXT_PRIMARY_SHOCK"
        else:
            cen = "ADMINISTRATIVE_END"
        out.update(event_id=r.event_id, path_n=len(p), censor=cen,
                   first_date=p.date.iloc[0], last_date=p.date.iloc[-1])
        res.append(out)
    return pd.DataFrame(res).set_index("event_id")


pol = {"A": "NEXT_ACTIVE_EVENT", "B": "NEXT_OUTCOME_ELIGIBLE_RETROSPECTIVE",
       "C": "NEXT_DISCLOSURE_ANY_RECORD", "A0": "HISTORICAL_FROZEN_NEXT_SESSION"}
frames = {k: recompute(f"boundary_{k}") for k in pol}

ev = bd.copy()
for k, d in frames.items():
    for f in ("path_n", "mrl_full", "recovered", "duration", "censor", "rec_obs", "t_bottom"):
        ev[f"{f}_{k}"] = ev.event_id.map(d[f])
    ev[f"boundary_changed_{k}"] = (bd[f"boundary_{k}"].fillna(pd.Timestamp("2100-01-01")) !=
                                   bd["boundary_A"].fillna(pd.Timestamp("2100-01-01")))
    ev[f"identified_{k}"] = ev[f"path_n_{k}"].fillna(0) > 0
ev["boundary_changed_A"] = False
ev["identified_A"] = True
ev["path_changed_A"] = False
ev["mrl_delta_A"] = 0.0
ev["duration_delta_A"] = 0.0
ev["recovery_flip_A"] = False
ev["censor_changed_A"] = False
for k in ("B", "C", "A0"):
    ev[f"path_changed_{k}"] = ev.path_n_A.fillna(-1) != ev[f"path_n_{k}"].fillna(-1)
    ev[f"mrl_delta_{k}"] = ev[f"mrl_full_{k}"] - ev.mrl_full_A
    ev[f"duration_delta_{k}"] = ev[f"duration_{k}"] - ev.duration_A
    ev[f"recovery_flip_{k}"] = ev.recovered_A.astype(bool) != ev[f"recovered_{k}"].astype(bool)
    ev[f"censor_changed_{k}"] = ev.censor_A.fillna("") != ev[f"censor_{k}"].fillna("")
rc.dump_csv(ev, OUT / "boundary_policy_event_level.csv")

stats = []
base = None
for k, label in pol.items():
    d = frames[k].reset_index()
    d["security_id"] = d.event_id.map(o.set_index("event_id").security_id)
    dd = d[d.path_n > 0].copy()
    s = rc.summarize(dd) if len(dd) else {"n": 0}
    if k == "A":
        base = s
    s.update(policy=label, policy_code=k,
             events_with_no_support=int((d.path_n == 0).sum()), n_events=len(d))
    for h in rc.H:
        s[f"recovery_change_{h}_vs_A"] = (s.get(f"km_rec_{h}", np.nan) - base.get(f"km_rec_{h}", np.nan))
    s["mrl_median_change_vs_A"] = s.get("mrl_full_median", np.nan) - base.get("mrl_full_median", np.nan)
    stats.append(s)
S = pd.DataFrame(stats)
rc.dump_csv(S, OUT / "boundary_policy_cohort_stats.csv")

with pd.ExcelWriter(OUT / "boundary_policy_comparison.xlsx", engine="openpyxl") as xw:
    ev.to_excel(xw, sheet_name="event_level", index=False)
    S.to_excel(xw, sheet_name="cohort_stats", index=False)
    pd.DataFrame([{
        "policy": pol[k],
        "boundary_changed": int(ev[f"boundary_changed_{k}"].sum()),
        "path_changed": int(ev[f"path_changed_{k}"].sum()),
        "mrl_changed_gt_1e-6": int((ev[f"mrl_delta_{k}"].abs() > 1e-6).sum()),
        "recovery_flips": int(ev[f"recovery_flip_{k}"].sum()),
        "censor_class_changes": int(ev[f"censor_changed_{k}"].sum()),
        "events_losing_support": int((~ev[f"identified_{k}"]).sum()),
        "affected_securities": int(ev.loc[ev[f"path_changed_{k}"], "security_id"].nunique()),
        "median_mrl_delta": float(ev[f"mrl_delta_{k}"].median()),
        "mean_mrl_delta": float(ev[f"mrl_delta_{k}"].mean()),
        "point_in_time_deployable": k in ("A", "C", "A0"),
    } for k in pol]).to_excel(xw, sheet_name="change_summary", index=False)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

chs = ev[(ev.path_changed_B | ev.path_changed_C | ev.path_changed_A0)].copy()
fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.4))
if len(chs):
    chs = chs.sort_values("mrl_delta_A0")
    y = np.arange(len(chs))
    for i, (k, c) in enumerate((("B", "#1f77b4"), ("C", "#d62728"), ("A0", "#2ca02c"))):
        axes[0].barh(y + (i - 1) * 0.26, chs[f"mrl_delta_{k}"], height=0.25, label=pol[k], color=c)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(chs.ticker + " · " + chs.event_id.str[-6:], fontsize=7)
    axes[0].axvline(0, color="k", lw=0.8)
    axes[0].set_xlabel("MRL change vs Policy A")
    axes[0].legend(fontsize=7)
else:
    axes[0].text(0.5, 0.5, "no path changes", ha="center")
axes[0].set_title(f"Event-level MRL change ({len(chs)} changed paths of {len(ev)})")
for k, mk in (("A", "o"), ("B", "s"), ("C", "^"), ("A0", "D")):
    axes[1].scatter(ev.mrl_full_A, ev[f"mrl_full_{k}"], s=18, marker=mk, label=pol[k])
lo, hi = np.nanmin(ev.mrl_full_A), np.nanmax(ev.mrl_full_A)
axes[1].plot([lo, hi], [lo, hi], "k--", lw=0.8)
axes[1].set_xlabel("MRL under Policy A")
axes[1].set_ylabel("MRL under alternative policy")
axes[1].set_title("Policy agreement at event level")
axes[1].legend(fontsize=6)
fig.tight_layout()
fig.savefig(OUT / "figures" / "boundary_policy_sensitivity.pdf")
fig.savefig(OUT / "figures" / "boundary_policy_sensitivity.png", dpi=160)
plt.close(fig)


def fmt(v):
    if isinstance(v, float) and np.isnan(v):
        return "NOT IDENTIFIED"
    return f"{v:.6f}" if isinstance(v, float) else str(v)


lines = ["# R2 - Boundary-policy sensitivity", "",
         "Boundary rule recovered from `e4_measure.boundaries` (next active candidate on a strictly",
         "later session) and from `e4_measure.original_timeline_boundary` (historical frozen session).",
         "Four policies were executed on the shipped panel; nothing below is quoted from an archive.", "",
         "| statistic | A next active event | B next outcome-eligible | C next any disclosure | A0 historical frozen |",
         "|---|---|---|---|---|"]
Sind = S.set_index("policy_code")
for k in ["n", "securities", "events_with_no_support", "mrl_full_median", "mrl_full_mean",
          "recoveries", "censored", "censored_next_shock", "censored_admin",
          "km_rec_20", "km_rec_40", "km_rec_60", "rmst20", "rmst40", "rmst60", "rmst_to_t_max",
          "median_duration"]:
    vals = [fmt(Sind.loc[c].get(k, np.nan)) for c in ("A", "B", "C", "A0")]
    lines.append(f"| {k} | " + " | ".join(vals) + " |")
lines += ["",
          f"Boundaries changed vs A: B {int(ev.boundary_changed_B.sum())}/34, "
          f"C {int(ev.boundary_changed_C.sum())}/34, A0 {int(ev.boundary_changed_A0.sum())}/34.",
          f"Paths changed: B {int(ev.path_changed_B.sum())}, C {int(ev.path_changed_C.sum())}, "
          f"A0 {int(ev.path_changed_A0.sum())}.",
          f"Events losing all outcome support: B {int((~ev.identified_B).sum())}, "
          f"C {int((~ev.identified_C).sum())}, A0 {int((~ev.identified_A0).sum())}.", "",
          "## Why B is identical to A", "",
          "Every active candidate in the 46-candidate set sits either before the first eligible event of",
          "its security or after the last eligible one, and the only multi-event securities (BTS, CII,",
          "KBANK, TPIPL) have all of their active candidates outcome-eligible. The next active candidate",
          "is therefore always itself an outcome-producing event, so restricting truncation to",
          "outcome-eligible events cannot move a single boundary in this cohort. This is a property of",
          "the cohort, not a proof of general equivalence: in a security with a non-eligible active",
          "candidate between two eligible ones the policies must diverge.", "",
          "## Why A0 does move", "",
          "A0 restores the session boundary frozen in the original B0 registry. Where the final pipeline",
          "re-anchored the canonical root, the frozen boundary can precede the final observation window,",
          "which removes observations and, in the affected cases, removes the event's outcome support",
          "altogether. The empirical boundary risk in this study is therefore historical-vs-recomputed,",
          "not next-event-vs-next-eligible.", "",
          "## Point-in-time status", "",
          "A, C and A0 use only information available at the truncating record. B cannot be deployed: it",
          "requires knowing that a later event *will* produce an outcome, which is settled by prices observed",
          "after that later event. B is reported as a retrospective re-description only.", ""]
(OUT / "boundary_policy_analysis.md").write_text("\n".join(lines), encoding="utf-8")

print(ev.loc[ev.path_changed_B | ev.path_changed_C | ev.path_changed_A0,
             ["ticker", "boundary_A", "boundary_C", "boundary_A0", "path_n_A", "path_n_C", "path_n_A0",
              "mrl_full_A", "mrl_full_C", "mrl_full_A0"]].to_string())
print(S[["policy", "n", "events_with_no_support", "mrl_full_median", "km_rec_20", "censored"]].to_string())
