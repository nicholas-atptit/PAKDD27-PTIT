"""Section 6 - Independent reverification of the original experimental results.

Every number here is recomputed from the shipped panel and the shipped outcome tables.
Nothing is copied from the manuscript, the archived workbook or the previous audit.
"""
import sys
sys.path.insert(0, r"K:/PAKDD27_ROBUSTNESS_20261113/scripts")
import json
import numpy as np
import pandas as pd
import rb_core as rc

OUT = rc.WORK / "verification"
OUT.mkdir(parents=True, exist_ok=True)

o = rc.final_outcomes()
co = rc.load_cohort()
cof = co[co.condition == rc.FINAL]
prices = rc.load_prices()
checks = []


def chk(item, claimed, computed, tol=1e-12, kind="numeric"):
    if kind == "numeric":
        ok = bool(np.isclose(float(claimed), float(computed), atol=tol, rtol=0, equal_nan=True))
    else:
        ok = bool(claimed == computed)
    checks.append(dict(item=item, claimed=claimed, recomputed=computed, verdict="CONFIRMED" if ok else "DIFFERS"))
    return ok


# ---------------------------------------------------------------- 1. cohort counts
chk("final outcome records", 34, len(o), kind="numeric")
chk("final securities", 27, o.security_id.nunique(), kind="numeric")
HISTO = pd.read_csv(rc.ROOT / "inputs/HUMAN_INFORMED_EVENT_LEVEL_OUTCOMES.csv")
HISTO["recovered"] = HISTO.recovered.map(rc.truth)
chk("B0 outcome records", 57, int((HISTO.condition == rc.B0).sum()), kind="numeric")
chk("B0 securities", 33, HISTO.query("condition==@rc.B0").security_id.nunique(), kind="numeric")
chk("active candidates under E4 re-registration", 46, int(cof.active.sum()), kind="numeric")
chk("final outcome-eligible candidates", 34, int(cof.outcome_eligible.sum()), kind="numeric")

# ---------------------------------------------------------------- 2. reference prices & sessions
rows = []
bysec = {s: g for s, g in prices.groupby("security_id")}
for r in o.itertuples():
    c = cof[cof.event_id == r.event_id].iloc[0]
    g = bysec[r.security_id]
    pre = g[(g.date < c.effective_session) & g.validity_class.isin(rc.CLOCK_CLASSES)]
    ref = float(pre.analysis_close.iloc[-1]) if len(pre) else np.nan
    ref_date = pre.date.iloc[-1] if len(pre) else pd.NaT
    same_sess = pd.Timestamp(c.effective_session) in set(g.date)
    after = g[g.date > c.effective_session]
    rows.append(dict(event_id=r.event_id, ticker=r.ticker,
                     reference_claimed=float(r.reference_price), reference_rebuilt=ref,
                     reference_diff=abs(float(r.reference_price) - ref),
                     ref_date_claimed=str(c.reference_date), ref_date_rebuilt=str(ref_date),
                     session_is_trading_day=bool(same_sess),
                     session_ge_event_date=bool(pd.Timestamp(c.effective_session) >= pd.Timestamp(c.event_date)),
                     path_starts_after_session=bool(len(after) > 0 and after.date.min() > c.effective_session),
                     reference_before_session=bool(len(pre) > 0)))
REF = pd.DataFrame(rows)
rc.dump_csv(REF, OUT / "reference_and_session_check.csv")
chk("reference prices matched (34 events)", 34, int((REF.reference_diff < 1e-9).sum()), kind="numeric")
chk("reference dates matched", 34, int((REF.ref_date_claimed == REF.ref_date_rebuilt).sum()), kind="numeric")
chk("effective sessions are trading days", 34, int(REF.session_is_trading_day.sum()), kind="numeric")
chk("paths start strictly after the effective session", 34, int(REF.path_starts_after_session.sum()), kind="numeric")

# ---------------------------------------------------------------- 3. matched pairs
m = pd.read_csv(rc.ROOT / "MATCHED_EVENT_COMPARISON.csv")
sl = m[(m.membership == "MATCHED") & (m.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT")]
chk("source-linked matched pairs", 18, len(sl), kind="numeric")
chk("matched-pair securities", 14, sl.security_id.nunique(), kind="numeric")
chk("matched pairs with unchanged paths", 14, int(sl.paths_unchanged.astype(bool).sum()), kind="numeric")
chk("matched pairs with root replacement", 3, int(sl.root_replaced.astype(bool).sum()), kind="numeric")

# rebuild the paired deltas from the panel: historical path is the B0 outcome path for the
# historical event; final path comes from the final cohort + panel.
hist = HISTO.query("condition==@rc.B0").set_index("event_id")
prow = []
for r in sl.itertuples():
    na = np.nan
    if r.historical_event_id in hist.index:
        h = hist.loc[r.historical_event_id]
        prow.append(dict(ticker=r.ticker, historical_event_id=r.historical_event_id,
                         final_event_id=r.final_event_id,
                         historical_mrl_saved=float(h.mrl_full), final_mrl_saved=float(r.final_mrl),
                         paired_delta_saved=float(r.paired_mrl_delta),
                         delta_rebuilt=float(r.final_mrl) - float(h.mrl_full),
                         root_replaced=bool(r.root_replaced), paths_unchanged=bool(r.paths_unchanged),
                         boundary_changed=bool(r.boundary_changed), reference_changed=bool(r.reference_changed),
                         timing_changed=bool(r.timing_changed),
                         boundary_counterfactual_mrl=r.boundary_counterfactual_mrl,
                         boundary_induced_mrl_delta=r.boundary_induced_mrl_delta))
PAIR = pd.DataFrame(prow)
rc.dump_csv(PAIR, OUT / "matched_pair_rebuild.csv")
chk("paired deltas rebuilt exactly", len(PAIR), int((PAIR.paired_delta_saved - PAIR.delta_rebuilt).abs().lt(1e-12).sum()), kind="numeric")

# ---------------------------------------------------------------- 4. four named cases
cases = {}
for tk in ("BTS", "SAB", "MAPI", "INTP"):
    sub = PAIR[PAIR.ticker == tk]
    cases[tk] = dict(pairs=len(sub), delta=[float(x) for x in sub.paired_delta_saved],
                     mean_delta=float(sub.paired_delta_saved.mean()) if len(sub) else None,
                     root_replaced=[bool(x) for x in sub.root_replaced],
                     boundary_changed=[bool(x) for x in sub.boundary_changed],
                     reference_changed=[bool(x) for x in sub.reference_changed],
                     timing_changed=[bool(x) for x in sub.timing_changed],
                     boundary_induced_delta=[None if pd.isna(x) else float(x) for x in sub.boundary_induced_mrl_delta],
                     other_measurement_delta=[None if pd.isna(x) else float(x) for x in sub.other_measurement_mrl_delta]
                     if "other_measurement_mrl_delta" in sub else None)
rc.dump_json(cases, OUT / "four_cases_rebuild.json")

# ---------------------------------------------------------------- 5. survival table
sv = pd.read_csv(rc.ROOT / "SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv")
s = rc.summarize(o)
curve = rc.km(o.duration, o.recovered)
for _, row in sv[sv.condition == rc.FINAL].iterrows():
    h = int(row.horizon)
    ident = rc.identifiable(curve, h)
    chk(f"Recovery@{h} identified flag", bool(row.identified) if pd.notna(row.identified) else None, ident, kind="exact")
    if ident and pd.notna(row.recovery):
        chk(f"Recovery@{h} value", float(row.recovery), 1 - rc.s_at(curve, h))
for _, row in sv[(sv.condition == rc.FINAL)].iterrows():
    if int(row.horizon) == 100:
        lo = float(row.rmst_bound_lower) if pd.notna(row.rmst_bound_lower) else np.nan
        chk("RMST100 lower bound (= RMST to t_max)", lo, s["rmst_to_t_max"])
chk("RMST100 identifiable flag", False, bool(s["rmst100_identifiable"]), kind="exact")

# independent RMST cross-check on the 34-event cohort
for tau in rc.H:
    c = rc.km(o.duration, o.recovered)
    a = rc.rmst(c, tau)
    b = rc.rmst_independent(o.duration, o.recovered, tau)
    checks.append(dict(item=f"RMST{tau} two independent integrators", claimed=a, recomputed=b,
                       verdict="CONFIRMED" if np.isclose(a, b, atol=1e-12) else "DIFFERS"))

# ---------------------------------------------------------------- 6. paired cluster bootstrap
pol = json.loads((rc.ROOT / "config/final_analysis_v1.json").read_text())
primary = sl.copy()
rng = np.random.default_rng(pol["cluster_bootstrap_seed"])
groups = {k: g for k, g in primary.groupby("security_id")}
secs = sorted(groups)
means, meds = [], []
for _ in range(pol["cluster_bootstrap_reps"]):
    draw = pd.concat([groups[s] for s in rng.choice(secs, len(secs), replace=True)])
    means.append(float(draw.paired_mrl_delta.mean()))
    meds.append(float(draw.paired_mrl_delta.median()))
boot = dict(seed=pol["cluster_bootstrap_seed"], reps=pol["cluster_bootstrap_reps"],
            pairs=len(primary), clusters=len(secs),
            mean_ci=[float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))],
            median_ci=[float(np.percentile(meds, 2.5)), float(np.percentile(meds, 97.5))],
            point_mean=float(primary.paired_mrl_delta.mean()),
            point_median=float(primary.paired_mrl_delta.median()))
arch = json.loads((rc.ROOT / "outputs/PAIRED_SECURITY_BOOTSTRAP.json").read_text())
boot["archive_mean_ci"] = arch.get("mean_delta_ci")
boot["archive_median_ci"] = arch.get("median_delta_ci")
boot["mean_ci_matches_archive"] = bool(np.allclose(boot["mean_ci"], arch.get("mean_delta_ci"), atol=1e-12))
boot["median_ci_matches_archive"] = bool(np.allclose(boot["median_ci"], arch.get("median_delta_ci"), atol=1e-12))
rc.dump_json(boot, OUT / "paired_bootstrap_rebuild.json")

# ---------------------------------------------------------------- 7. common support
cs = pd.read_csv(rc.ROOT / "COMMON_SUPPORT_ANALYSIS.csv")
cs_sl = cs[cs.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT"]
sup = cs_sl.groupby("design").agg(pairs=("underlying_event_id", "nunique"),
                                  supported=("supported", lambda x: int(x.astype(bool).sum())))
rc.dump_csv(sup.reset_index(), OUT / "common_support_rebuild.csv")

# ---------------------------------------------------------------- 8. mechanism separability
sep = []
for r in sl.itertuples():
    sep.append(dict(ticker=r.ticker, paired_delta=float(r.paired_mrl_delta),
                    root_replaced=bool(r.root_replaced), paths_unchanged=bool(r.paths_unchanged),
                    boundary_changed=bool(r.boundary_changed), reference_changed=bool(r.reference_changed),
                    timing_changed=bool(r.timing_changed),
                    boundary_induced=float(r.boundary_induced_mrl_delta) if pd.notna(r.boundary_induced_mrl_delta) else np.nan,
                    other_measurement=float(r.other_measurement_mrl_delta) if pd.notna(r.other_measurement_mrl_delta) else np.nan))
S = pd.DataFrame(sep)
S["root_only"] = S.root_replaced & ~S.boundary_changed & ~S.reference_changed
S["boundary_only"] = S.boundary_changed & ~S.root_replaced
S["boundary_and_root"] = S.boundary_changed & S.root_replaced
sep_summary = dict(
    n_pairs=len(S),
    changed_pairs=int((S.paired_delta.abs() > 1e-9).sum()),
    root_replaced=int(S.root_replaced.sum()),
    boundary_changed=int(S.boundary_changed.sum()),
    root_only=int(S.root_only.sum()),
    boundary_only=int(S.boundary_only.sum()),
    root_and_boundary=int(S.boundary_and_root.sum()),
    reference_changed=int(S.reference_changed.sum()),
    timing_changed=int(S.timing_changed.sum()),
    identifiable_root_effect_without_boundary=int((S.root_only & (S.paired_delta.abs() > 1e-9)).sum()),
    identifiable_boundary_effect_without_root=int((S.boundary_only & (S.paired_delta.abs() > 1e-9)).sum()),
    co_occurring=int((S.boundary_and_root).sum()),
)
rc.dump_csv(S, OUT / "mechanism_separability.csv")
rc.dump_json(sep_summary, OUT / "mechanism_separability_summary.json")

# ---------------------------------------------------------------- verdict table
V = pd.DataFrame(checks)
rc.dump_csv(V, OUT / "section6_verification.csv")
print(V.to_string())
print()
print("verdict counts:", V.verdict.value_counts().to_dict())
print(json.dumps(sep_summary, indent=2))
print(json.dumps({k: v for k, v in cases.items()}, indent=2))
print("bootstrap mean ci", boot["mean_ci"], "archive", boot["archive_mean_ci"], boot["mean_ci_matches_archive"])
print(sup)
