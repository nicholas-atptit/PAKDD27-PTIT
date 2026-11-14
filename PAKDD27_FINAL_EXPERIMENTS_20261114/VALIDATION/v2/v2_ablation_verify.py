"""Independent verification of the six-gate ablation cross-checks.

Written from scratch for VALIDATION/v2. Imports nothing from the project pipeline:
it reads only the frozen release artifacts, the raw price panel, and the ablation
run's own CSV outputs, and re-derives every number with plain pandas/numpy.

Sources (read-only):
  frozen  : K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z
  ablation: K:/PAKDD27_FINAL_EXPERIMENTS_20261114/ABLATIONS

Outputs (written here):
  ablation_checks.json   every quantity recomputed, with the claimed value alongside
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

FROZEN = Path(r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
ABL = Path(r"K:/PAKDD27_FINAL_EXPERIMENTS_20261114/ABLATIONS")
OUT = Path(__file__).resolve().parent

CONDS = {
    "BASELINE_FULL_PIPELINE": None,
    "WITHOUT_SEMANTIC": "semantic",
    "WITHOUT_CANONICAL": "canonical",
    "WITHOUT_PRICE_CLOCK": "price_clock",
    "WITHOUT_REFERENCE": "reference",
    "WITHOUT_CORP_ACTION": "corp_action",
    "WITHOUT_BOUNDARIES": "boundaries",
}
RELEASE_COND = {  # the release's own ablation runs of the same measure() call
    None: "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS",
    "semantic": "FINAL_WITHOUT_SEMANTIC",
    "canonical": "FINAL_WITHOUT_CANONICAL",
    "price_clock": "FINAL_WITHOUT_PRICE_CLOCK",
    "reference": "FINAL_WITHOUT_REFERENCE",
    "corp_action": "FINAL_WITHOUT_CORP_ACTION",
    "boundaries": "FINAL_WITHOUT_BOUNDARIES",
}

res: dict = {"sources": {}, "checks": {}}
P = lambda p: pd.read_csv(p, encoding="utf-8-sig", low_memory=False)

# ---------------------------------------------------------------- inputs
panel = pd.read_parquet(FROZEN / "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet")
panel["date"] = pd.to_datetime(panel["date"])
cohort = pd.read_parquet(FROZEN / "FINAL_ANALYTICAL_COHORT.parquet")
for c in ("effective_session", "boundary"):
    cohort[c] = pd.to_datetime(cohort[c])

# clock classes are inferred from the data, not taken from the project constant:
# whatever validity classes actually appear on the baseline paths is the allowed set.
paths = {k: P(ABL / "logs" / f"paths_{k}.csv") for k in CONDS}
for k in paths:
    paths[k]["date"] = pd.to_datetime(paths[k]["date"])
baseline_paths = paths["BASELINE_FULL_PIPELINE"]
CLOCK = set(baseline_paths.validity_class.unique())
res["sources"] = dict(panel_rows=int(len(panel)), cohort_rows=int(len(cohort)),
                      clock_classes_inferred=sorted(CLOCK),
                      valid_classes_in_panel=sorted(panel.validity_class.dropna().unique()))

summary = P(ABL / "gate_summary.csv")
evchg = P(ABL / "gate_event_changes.csv")
pathchg = P(ABL / "gate_path_changes.csv")
mrldiff = P(ABL / "gate_mrl_differences.csv")
cross = P(ABL / "independent_mrl_crosscheck.csv")
rebuild_reported = P(ABL / "independent_path_rebuild_baseline.csv")

C = res["checks"]


def put(name, claimed, recomputed, tol=1e-9, note=""):
    a, b = claimed, recomputed
    if b is None or (isinstance(b, float) and np.isnan(b)):
        diff = float("nan")
        verdict = "NOT_REPRODUCIBLE"
    else:
        diff = abs(float(a) - float(b))
        verdict = "CONFIRMED" if diff <= tol else "DIFFERS"
    C[name] = dict(claimed=a, recomputed=b, abs_diff=diff, verdict=verdict, note=note)
    return verdict


# ---------------------------------------------------------------- 1. estimator identity
# MRL as defined by the pipeline is min(close/reference - 1) over the retained path.
def mrl_of(df, ref_col="reference_price"):
    if not len(df):
        return np.nan
    ref = float(df[ref_col].iloc[0])
    return float(np.min(df.sort_values("date").analysis_close.to_numpy(float) / ref - 1.0))


recomp = []
for cond, g in [(k, v) for k, v in paths.items()]:
    for eid, sub in g.groupby("event_id"):
        recomp.append(dict(condition=cond, event_id=eid, recomputed_mrl=mrl_of(sub),
                           n_path=len(sub), n_date_unique=sub.date.nunique()))
recomp = pd.DataFrame(recomp)

# claimed values come from the run's own crosscheck table (reported = pipeline outcome)
x = cross.merge(recomp, on=["condition", "event_id"], how="outer", indicator=True)
C["mrl_crosscheck_rows"] = dict(claimed=int(len(cross)), recomputed=int(len(recomp)),
                               abs_diff=abs(len(cross) - len(recomp)),
                               verdict="CONFIRMED" if len(cross) == len(recomp) and
                               (x._merge == "both").all() else "DIFFERS",
                               note="rows = event-conditions with both a reported and a recomputed MRL")
d = (x.recomputed_mrl - x.reported).abs()
C["mrl_crosscheck_max_abs_diff"] = dict(claimed=float(cross.abs_diff.max()), recomputed=float(d.max()),
                                        abs_diff=abs(float(cross.abs_diff.max()) - float(d.max())),
                                        verdict="CONFIRMED" if np.allclose(cross.abs_diff.max(), d.max()) else "DIFFERS",
                                        note="my min(close/ref-1) vs the pipeline's reported mrl_full")
C["mrl_crosscheck_n_mismatch_gt_1e12"] = dict(claimed=0, recomputed=int((d > 1e-12).sum()),
                                             abs_diff=int((d > 1e-12).sum()),
                                             verdict="CONFIRMED" if (d > 1e-12).sum() == 0 else "DIFFERS")

# ---------------------------------------------------------------- 2. path-length accounting
for cond, g in paths.items():
    n_ev = g.event_id.nunique()
    obs = len(g)
    row = summary[summary.condition == cond]
    if len(row):
        put(f"path_obs_total[{cond}]", int(row.path_obs_total.iloc[0]), obs, tol=0,
            note=f"{n_ev} events in the path table")
        put(f"n_events[{cond}]", int(row.n.iloc[0]), n_ev, tol=0)

# ---------------------------------------------------------------- 3. added / removed events
b_ids = set(baseline_paths.event_id)
for cond, gate in CONDS.items():
    if gate is None:
        continue
    ids = set(paths[cond].event_id)
    added, removed = ids - b_ids, b_ids - ids
    row = evchg[evchg.gate == gate].iloc[0]
    put(f"{gate}.events_added", int(row.events_added), len(added), tol=0)
    put(f"{gate}.events_removed", int(row.events_removed), len(removed), tol=0)
    claimed_add = {s for s in str(row.added_event_ids).split(";") if s and s != "nan"}
    claimed_rem = {s for s in str(row.removed_event_ids).split(";") if s and s != "nan"}
    C[f"{gate}.added_id_set_identical"] = dict(
        claimed=len(claimed_add), recomputed=len(added),
        abs_diff=len(claimed_add ^ added),
        verdict="CONFIRMED" if claimed_add == added else "DIFFERS",
        note="set comparison of event ids, not just counts")
    C[f"{gate}.removed_id_set_identical"] = dict(
        claimed=len(claimed_rem), recomputed=len(removed),
        abs_diff=len(claimed_rem ^ removed),
        verdict="CONFIRMED" if claimed_rem == removed else "DIFFERS")

# ---------------------------------------------------------------- 4. path / reference structure per gate
for cond, gate in CONDS.items():
    if gate is None:
        continue
    sub = pathchg[pathchg.gate == gate]
    row = evchg[evchg.gate == gate].iloc[0]
    for col, key in (("path_len_changed", "path_len_changed"), ("boundary_changed", "boundary_changed"),
                     ("session_changed", "session_changed"), ("root_changed", "root_changed"),
                     ("reference_changed", "reference_changed"), ("censor_changed", "censor_changed")):
        put(f"{gate}.{col}", int(row[key]), int(sub[col].sum()), tol=0,
            note=f"summed from gate_path_changes.csv over {len(sub)} matched events")

# per-event path length from the path tables, baseline vs ablated
len_by = {k: v.groupby("event_id").size() for k, v in paths.items()}
for cond, gate in CONDS.items():
    if gate is None:
        continue
    common = sorted(b_ids & set(len_by[cond].index))
    changed = [e for e in common if len_by["BASELINE_FULL_PIPELINE"][e] != len_by[cond][e]]
    put(f"{gate}.path_len_changed_from_path_tables", int(pathchg[pathchg.gate == gate].path_len_changed.sum()),
        len(changed), tol=0, note="independently counted from row counts of the saved path tables")
    if changed:
        C[f"{gate}.events_with_path_len_change"] = dict(
            claimed=None, recomputed=changed, abs_diff=float("nan"), verdict="INFO",
            note="event ids whose retained path length differs")

# ---------------------------------------------------------------- 5. price_clock: what actually changed
pc_added = []
for eid in C.get("price_clock.events_with_path_len_change", {}).get("recomputed", []):
    a = paths["BASELINE_FULL_PIPELINE"]
    a = a[a.event_id == eid]
    b = paths["WITHOUT_PRICE_CLOCK"]
    b = b[b.event_id == eid]
    added = b.merge(a[["event_id", "date"]], on=["event_id", "date"], how="left", indicator=True)
    added = added[added._merge == "left_only"]
    pc_added.append(dict(event_id=eid, ticker=str(b.ticker.iloc[0]) if "ticker" in b else "",
                         n_baseline=len(a), n_price_clock=len(b), n_added=len(added),
                         added_dates=[str(t.date()) for t in added.date],
                         added_validity=sorted(added.validity_class.unique().tolist()),
                         mrl_baseline=mrl_of(a), mrl_price_clock=mrl_of(b),
                         added_min_close_ratio=float(np.min(added.analysis_close / float(b.reference_price.iloc[0]) - 1)) if len(added) else None))
res["checks"]["price_clock.added_observations"] = pc_added
put("price_clock.path_obs_delta", int(summary.set_index("condition").loc["WITHOUT_PRICE_CLOCK", "path_obs_total"]) -
    int(summary.set_index("condition").loc["BASELINE_FULL_PIPELINE", "path_obs_total"]),
    int(len(paths["WITHOUT_PRICE_CLOCK"]) - len(baseline_paths)), tol=0,
    note="total retained observations, ablated minus baseline")

# ---------------------------------------------------------------- 6. rebuild paths from the raw panel
# Anchors (security, effective_session, boundary, reference_price) necessarily come from the
# pipeline's cohort: reconstructing the *registry* is out of scope. Everything downstream of
# the anchors is re-derived here from the raw panel.
def rebuild(sec, eff, boundary, ref, clock=True, ca_cut=True, allow_ca=False):
    """Rebuild a retained path from the raw panel.

    clock    : restrict to the clock-eligible validity classes
    ca_cut   : truncate the path at the first unresolved corporate-action row
    allow_ca : admit unresolved corporate-action rows into the series (what omit='corp_action' does)
    """
    g = panel[panel.security_id == sec]
    g = g[g.date > eff]
    if pd.notna(boundary):
        g = g[g.date < boundary]
    post_all = g
    allowed = CLOCK | ({"CORPORATE_ACTION_UNRESOLVED"} if allow_ca else set())
    series = g[g.validity_class.isin(allowed)] if clock else g
    path = series[series.date < boundary] if pd.notna(boundary) else series
    cut = pd.NaT
    if ca_cut:
        cg = post_all[post_all.validity_class.eq("CORPORATE_ACTION_UNRESOLVED")]
        if len(cg):
            cut = cg.date.min()
            path = path[path.date < cut]
    m = float(np.min(path.analysis_close.to_numpy(float) / float(ref) - 1.0)) if len(path) else np.nan
    return len(path), m, cut, len(post_all)


base_cohort = cohort[cohort.condition == RELEASE_COND[None]].set_index("event_id")
rows = []
for eid in sorted(b_ids):
    c = base_cohort.loc[eid]
    n, m, cut, a_i = rebuild(c.security_id, c.effective_session, c.boundary, c.reference_price)
    rep = rebuild_reported[rebuild_reported.event_id == eid]
    rows.append(dict(event_id=eid, n_measure=int(rep.n_measure.iloc[0]) if len(rep) else None,
                     n_rebuilt=n, mrl_measure=float(rep.mrl_measure.iloc[0]) if len(rep) else None,
                     mrl_rebuilt=m,
                     mrl_pipeline_outcome=float(c.get("reference_price", np.nan)) and np.nan,
                     cohort_path_len=int(c.path_len), a_i_rebuilt=a_i, a_i_cohort=int(c.a_i),
                     ca_cut=str(cut.date()) if pd.notna(cut) else ""))
rb = pd.DataFrame(rows)
rb["abs_diff_n"] = (rb.n_measure - rb.n_rebuilt).abs()
rb["abs_diff_mrl"] = (rb.mrl_measure - rb.mrl_rebuilt).abs()
res["baseline_rebuild"] = rb.to_dict("records")
put("baseline_rebuild.rows", len(rebuild_reported), len(rb), tol=0)
put("baseline_rebuild.count_mismatches", int((rebuild_reported.n_measure != rebuild_reported.n_rebuilt).sum()),
    int((rb.n_measure != rb.n_rebuilt).sum()), tol=0,
    note="my rebuild vs the n recorded by the pipeline")
put("baseline_rebuild.max_mrl_abs_diff", float(rebuild_reported.abs_diff.max()), float(rb.abs_diff_mrl.max()),
    note="my MRL vs the pipeline's mrl_full; both on independently reconstructed paths")
put("baseline_rebuild.max_n_abs_diff", 0, int(rb.abs_diff_n.max()), tol=0)

# ---------------------------------------------------------------- 7. are the "null" gates inert or broken?
# 7a. reference gate: it only ever *relaxes* exclusion. Show which events its rules would admit.
ref_max_stale = json.loads((FROZEN / "config/historical_qc_params_v1_1.json").read_text())["reference_max_staleness_sessions"]
sessions = {m: pd.Series(np.sort(g.date.unique())) for m, g in panel.groupby("market")}


def staleness(market, ref_date, eff):
    s = sessions[market]
    return int(s.searchsorted(eff) - s.searchsorted(ref_date))


act = cohort[cohort.condition == RELEASE_COND[None]]
act = act[act.active.fillna(False)]
res["reference_gate"] = dict(
    reference_max_staleness_sessions=ref_max_stale,
    n_active=int(len(act)),
    n_active_excluded_for_reference=int(act.exclusion_reason.isin(
        ["REFERENCE_STALENESS_EXCEEDS_CEILING", "REFERENCE_NOT_VALID_TRADED_OBSERVATION"]).sum()),
    excluded_reference_events=act.loc[act.exclusion_reason.isin(
        ["REFERENCE_STALENESS_EXCEEDS_CEILING", "REFERENCE_NOT_VALID_TRADED_OBSERVATION"]),
        ["event_id", "ticker", "market", "reference_date", "effective_session",
         "reference_class", "reference_staleness_sessions", "path_len", "a_i"]].to_dict("records"),
)
# independently recompute staleness and the reference class for every active event,
# applying the clock filter exactly as the baseline does (pre-event rows restricted to CLOCK)
chk = []
for eid, r in act.set_index("event_id").iterrows():
    g = panel[panel.security_id == r.security_id]
    pre_all = g[g.date < r.effective_session]
    pre = pre_all[pre_all.validity_class.isin(CLOCK)]
    if not len(pre):
        continue
    ref = pre.sort_values("date").iloc[-1]
    chk.append(dict(event_id=eid, ref_date=str(ref.date.date()),
                    ref_close=float(ref.analysis_close), ref_class=ref.validity_class,
                    stale=staleness(r.market, ref.date, r.effective_session),
                    matches_reported_date=bool(pd.Timestamp(ref.date) == pd.Timestamp(r.reference_date)),
                    matches_reported_price=bool(np.isclose(float(ref.analysis_close), float(r.reference_price)))))
chk = pd.DataFrame(chk)
res["reference_gate"]["independent_reference_check"] = dict(
    n=len(chk), date_match=int(chk.matches_reported_date.sum()), price_match=int(chk.matches_reported_price.sum()),
    n_class_not_clock=int((~chk.ref_class.isin(CLOCK)).sum()),
    n_stale_over_ceiling=int((chk.stale > ref_max_stale).sum()),
    max_staleness=int(chk.stale.max()),
    staleness_over_ceiling_events=chk[chk.stale > ref_max_stale][["event_id", "ref_date", "stale"]].to_dict("records"),
)
# structural proof: the events the reference gate removes have an empty retained path anyway,
# so omitting the gate cannot add them to the cohort
struct = []
for e in res["reference_gate"]["excluded_reference_events"]:
    n, m, cut, a_i = rebuild(base_cohort.loc[e["event_id"], "security_id"],
                             pd.Timestamp(e["effective_session"]), base_cohort.loc[e["event_id"], "boundary"],
                             float(base_cohort.loc[e["event_id"], "reference_price"]))
    struct.append(dict(event_id=e["event_id"], ticker=e["ticker"], reported_path_len=e["path_len"],
                       rebuilt_path_len=n, rebuilt_rows_eff_to_boundary=a_i))
res["reference_gate"]["omitted_gate_cannot_add_them"] = struct
# does the reference omission change anything at the *cohort* level, per the release's own run?
rel_ref = cohort[cohort.condition == RELEASE_COND["reference"]]
res["reference_gate"]["release_run"] = dict(
    n_included=int(rel_ref.outcome_eligible.sum()),
    exclusion_reason_changes=bool(
        rel_ref.set_index("event_id").exclusion_reason.ne(
            base_cohort.exclusion_reason.reindex(rel_ref.event_id)).any()),
    changed_events=rel_ref.set_index("event_id").loc[
        rel_ref.set_index("event_id").exclusion_reason.ne(
            base_cohort.exclusion_reason.reindex(rel_ref.event_id)),
        ["exclusion_reason", "path_len", "a_i"]].reset_index().rename(
        columns={"index": "event_id"}).to_dict("records"),
)

# 7b. corp_action gate: how many unresolved-corporate-action rows exist, and where
ca = panel[panel.validity_class.eq("CORPORATE_ACTION_UNRESOLVED")]
res["corp_action_gate"] = dict(
    n_ca_rows_panel=int(len(ca)),
    ca_rows=ca[["security_id", "date", "analysis_close", "validity_class"]].assign(
        date=ca.date.dt.strftime("%Y-%m-%d")).to_dict("records"),
    n_securities=int(ca.security_id.nunique()),
)
rel_ca = cohort[cohort.condition == RELEASE_COND["corp_action"]].set_index("event_id")
diff = rel_ca[["exclusion_reason", "path_len", "a_i"]].join(
    base_cohort[["exclusion_reason", "path_len", "a_i"]], lsuffix="_omitted", rsuffix="_baseline")
ch = diff[(diff.exclusion_reason_omitted != diff.exclusion_reason_baseline) |
          (diff.path_len_omitted != diff.path_len_baseline) |
          (diff.a_i_omitted != diff.a_i_baseline)]
res["corp_action_gate"]["release_run"] = dict(
    n_included=int(cohort[cohort.condition == RELEASE_COND["corp_action"]].outcome_eligible.sum()),
    n_events_with_any_change=int(len(ch)),
    n_included_events_changed=int((ch.exclusion_reason_baseline == "").sum()),
    changed_events=ch.reset_index().to_dict("records"),
)
# structural proof on the included cohort: does any unresolved corporate-action row sit inside a
# window that the baseline actually retains? If not, the gate cannot move an included path or MRL.
ca_inside = []
for eid, c in base_cohort.loc[sorted(b_ids)].iterrows():
    g = ca[ca.security_id == c.security_id]
    g = g[g.date > c.effective_session]
    if pd.notna(c.boundary):
        g = g[g.date < c.boundary]
    if len(g):
        ca_inside.append(dict(event_id=eid, ca_dates=[str(d.date()) for d in g.date]))
res["corp_action_gate"]["ca_rows_inside_included_windows"] = ca_inside
# and a direct toggle on the 9 events the release run reports: switch the rule off myself and see
# whether my own reconstruction of their window changes
toggle = []
for e in res["corp_action_gate"]["release_run"]["changed_events"]:
    eid = e["event_id"]
    c = base_cohort.loc[eid]
    n_on, *_ = rebuild(c.security_id, c.effective_session, c.boundary, c.reference_price,
                       clock=True, ca_cut=True, allow_ca=False)
    n_off, *_ = rebuild(c.security_id, c.effective_session, c.boundary, c.reference_price,
                        clock=True, ca_cut=False, allow_ca=True)
    toggle.append(dict(event_id=eid, n_rule_on=n_on, n_rule_off=n_off, delta=n_off - n_on,
                       release_path_len_on=int(e["path_len_baseline"]),
                       release_path_len_off=int(e["path_len_omitted"])))
res["corp_action_gate"]["independent_toggle_on_changed_events"] = toggle

# 7c. price_clock gate: same treatment, at a_i level
rel_pc = cohort[cohort.condition == RELEASE_COND["price_clock"]].set_index("event_id")
diffp = rel_pc[["exclusion_reason", "path_len", "a_i", "reference_class"]].join(
    base_cohort[["exclusion_reason", "path_len", "a_i", "reference_class"]], lsuffix="_omitted", rsuffix="_baseline")
chp = diffp[(diffp.exclusion_reason_omitted != diffp.exclusion_reason_baseline) |
            (diffp.path_len_omitted != diffp.path_len_baseline) |
            (diffp.a_i_omitted != diffp.a_i_baseline)]
res["price_clock_gate"] = dict(
    n_included=int(cohort[cohort.condition == RELEASE_COND["price_clock"]].outcome_eligible.sum()),
    n_events_changed=int(len(chp)),
    n_included_events_changed=int((chp.exclusion_reason_baseline == "").sum()),
    changed_events=chp.reset_index().to_dict("records"),
)

# 7d. release-run corroboration of the whole ablation: per-event path lengths
corr = []
for cond, gate in CONDS.items():
    rc = cohort[cohort.condition == RELEASE_COND[gate]].set_index("event_id")
    pr = len_by[cond]
    common = [e for e in pr.index if e in rc.index]
    same = int(sum(int(pr[e]) == int(rc.loc[e, "path_len"]) for e in common))
    corr.append(dict(condition=cond, n_paths=len(common), n_path_len_identical=same,
                     n_outcome_eligible=int(cohort[cohort.condition == RELEASE_COND[gate]].outcome_eligible.sum())))
res["release_corroboration"] = corr

# ---------------------------------------------------------------- 8. estimator sanity on the release outcomes
ev = pd.read_csv(FROZEN / "FINAL_EVENT_LEVEL_OUTCOMES.csv")
evb = ev[ev.condition == RELEASE_COND[None]].set_index("event_id")
m_mine = baseline_paths.groupby("event_id").apply(mrl_of)
joined = evb.join(m_mine.rename("mine"), how="inner")
res["release_outcome_vs_path_table"] = dict(
    n=len(joined), max_abs_diff=float((joined.mrl_full - joined.mine).abs().max()),
    n_gt_1e12=int(((joined.mrl_full - joined.mine).abs() > 1e-12).sum()))

(OUT / "ablation_checks.json").write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")

print("=== verdicts ===")
for k, v in C.items():
    if isinstance(v, dict) and "verdict" in v:
        print(f"{v['verdict']:16s} {k:52s} claimed={v['claimed']} recomputed={v['recomputed']}")
print()
print("baseline rebuild: n=", len(rb), "max mrl diff=", rb.abs_diff_mrl.max(), "count mismatches=", int((rb.n_measure != rb.n_rebuilt).sum()))
print("release outcome vs path table:", res["release_outcome_vs_path_table"])
print("price_clock added:", json.dumps(res["checks"]["price_clock.added_observations"], indent=2, default=str))
print("corp_action changed events:", res["corp_action_gate"]["release_run"]["n_events_with_any_change"],
      "of which included in the analytic cohort:", res["corp_action_gate"]["release_run"]["n_included_events_changed"])
print(json.dumps(res["corp_action_gate"], indent=2, default=str))
print("reference changed reasons:", res["reference_gate"]["release_run"]["changed_events"])
print("price_clock changed events:", res["price_clock_gate"]["n_events_changed"],
      "included:", res["price_clock_gate"]["n_included_events_changed"])
print("corroboration:", res["release_corroboration"])
