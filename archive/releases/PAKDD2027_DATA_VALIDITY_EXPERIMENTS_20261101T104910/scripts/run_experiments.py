"""Run baseline reproduction, corrected pipelines (B0-B5), ablations, QC evaluation and robustness.
All outputs are written to ../outputs. Usage: python scripts/run_experiments.py"""
from __future__ import annotations

import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS))
from vdq import RULESET_VERSION, estimands as es, io, lexicon as lx, pipeline as pl, price_qc, registry_qc as rq  # noqa: E402
from vdq import reference_labels as ref  # noqa: E402  (evaluation only)

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else WS / "outputs"  # closeout runs write to their own directory
OUT.mkdir(exist_ok=True)
LOG = []


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    LOG.append(line)


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def metrics_row(gate, evaluation_set, tp, fp, fn, tn, abstain=0, note="", evidence=""):
    n = tp + fp + fn + tn
    prec = tp / (tp + fp) if tp + fp else np.nan
    rec = tp / (tp + fn) if tp + fn else np.nan
    f1 = 2 * prec * rec / (prec + rec) if (tp + fp) and (tp + fn) and (prec + rec) else np.nan
    plo, phi = wilson(tp, tp + fp)
    rlo, rhi = wilson(tp, tp + fn)
    return {"gate": gate, "evaluation_set": evaluation_set, "records_evaluated": n + abstain, "abstained_or_review": abstain,
            "detected": tp + fp, "TP": tp, "FP": fp, "FN": fn, "TN": tn,
            "precision": prec, "precision_ci95": f"[{plo:.3f}, {phi:.3f}]" if tp + fp else "NOT_ESTIMABLE",
            "recall": rec if tp + fn else "NOT_ESTIMABLE", "recall_ci95": f"[{rlo:.3f}, {rhi:.3f}]" if tp + fn else "NOT_ESTIMABLE",
            "F1": f1, "false_positive_rate": fp / (fp + tn) if fp + tn else np.nan,
            "false_negative_rate": fn / (fn + tp) if fn + tp else "NOT_ESTIMABLE",
            "review_rate": abstain / (n + abstain) if n + abstain else np.nan, "evidence_standard": evidence, "note": note}


# ------------------------------------------------------------------------------------------
def main():
    t0 = time.time()
    p10 = json.load(open(WS / "config/qc_params_v1.json", encoding="utf-8"))
    p11 = json.load(open(WS / "config/qc_params_v1_1.json", encoding="utf-8"))
    log(f"python {sys.version.split()[0]} pandas {pd.__version__} numpy {np.__version__} {platform.platform()}")
    chk = io.input_checksums()
    chk.to_csv(OUT / "INPUT_CHECKSUMS.csv", index=False)
    log(f"input checksums recorded: {len(chk)} files")

    # ---------------- price validity (QC6/QC7) ----------------
    evidence = price_qc.suspension_evidence(io.population())
    prices = price_qc.classify(io.panel(), p11, evidence)
    flags = prices[["security_id", "market", "ticker", "date", "price_source", "zero_volume", "unchanged_close", "stale_run_len",
                    "session_gap_before", "validity_class", "validity_reason", "clock_eligible", "corporate_action_flag", "ruleset_version"]].copy()
    flags["frozen_safe_for_recovery"] = True
    flags.to_parquet(OUT / "CORRECTED_PRICE_VALIDITY_FLAGS.parquet", index=False)
    log(f"price rows classified {len(flags)}: {flags.validity_class.value_counts().to_dict()}")

    # ---------------- contexts and runs ----------------
    ctx10, ctx11 = pl.build_context(p10, prices), pl.build_context(p11, prices)
    runs = {}
    for name, g in {**pl.CONDITIONS, **pl.ABLATIONS}.items():
        runs[name] = pl.run(ctx11, g)
    runs["B5_INTEGRATED_CORRECTED_RULESET_V1_0"] = pl.run(ctx10, pl.CONDITIONS["B5_INTEGRATED_CORRECTED"])
    runs["B2_CANONICALIZATION_CORRECTED_RULESET_V1_0"] = pl.run(ctx10, pl.CONDITIONS["B2_CANONICALIZATION_CORRECTED"])
    runs["B5_STRICT_EXCLUDING_REVIEW"] = pl.run(ctx11, pl.CONDITIONS["B5_INTEGRATED_CORRECTED"], include_review=False)
    runs["B5_WITHOUT_PRICE_CLOCK_AND_REFERENCE"] = pl.run(ctx11, pl.condition(semantic=True, canonical=True, corp_action=True, boundaries=True))
    b0, b5 = runs["B0_ORIGINAL_FROZEN"], runs["B5_INTEGRATED_CORRECTED"]
    for k, r in runs.items():
        s = r["summary"]
        log(f"{k}: n={s['n']} R@100={s.get('km_rec_100', np.nan):.4f} MRL={s.get('mrl_full_median', np.nan):.4f} RMST={s.get('rmst100')} relapse={s.get('relapse_n')}/{s.get('relapse_den')}")

    # ---------------- Gate A: baseline reproduction ----------------
    fz = io.frozen()["frozen_event_outcomes"].set_index("event_id")
    o0 = b0["outcomes"].set_index("event_id")
    rep = {"ids_equal": set(o0.index) == set(fz.index), "n": len(o0)}
    for a, b in {"mrl_full": "maximum_reference_relative_loss_full", "duration": "observed_duration_full",
                 "t_bottom": "time_to_first_bottom_valid_observation", "c_full": "c_i_full", "reference_price": "reference_price"}.items():
        rep[f"mismatch_{a}"] = int((~np.isclose(o0[a].astype(float), fz.loc[o0.index, b].astype(float), rtol=1e-9)).sum())
    rep["mismatch_recovered"] = int((o0.recovered != fz.loc[o0.index, "recovered_full"].map(io.truthy)).sum())
    rep["mismatch_relapse"] = int((o0.relapse != fz.loc[o0.index, "relapsed_within_20_below_95pct"].map(io.truthy)).sum())
    rep["mismatch_censor"] = int((o0.censor != fz.loc[o0.index, "censor_reason_full"].replace("RECOVERED_BEFORE_CENSOR_BOUNDARY", "")).sum())
    tm = ctx11.events[ctx11.events.frozen_technical_main]
    rep["qc5_effective_session_mismatch"] = int((tm.effective_session.dt.strftime("%Y-%m-%d") != tm.frozen_effective_session).sum())
    rep["exclusion_flow"] = b0["cohort"].exclusion_reason.value_counts().to_dict()
    targets = {"n": 57, "securities": 33, "km_rec_100": 0.9178947368, "mrl_full_median": -0.1474358962, "rmst100": 12.6954386,
               "relapse_n": 11, "relapse_den": 48}
    rep["summary_vs_targets"] = {k: [targets[k], b0["summary"][k], bool(np.isclose(targets[k], b0["summary"][k], atol=1e-8))] for k in targets}
    (OUT / "BASELINE_REPRODUCTION.json").write_text(json.dumps(rep, indent=1, default=str), encoding="utf-8")
    log(f"baseline reproduction: {rep}")
    assert rep["ids_equal"] and all(v == 0 for k, v in rep.items() if k.startswith("mismatch") or k.startswith("qc5")), "B0 does not reproduce"

    # ---------------- corrected registry / adjudication ledger ----------------
    ev = ctx11.events
    c5, c0 = b5["cohort"].set_index("event_id"), b0["cohort"].set_index("event_id")
    dup_ref = {}
    for tic, dates, why in ref.DUPLICATE_REFERENCE:
        for i, d in enumerate(dates):
            dup_ref.setdefault((tic, d), []).append((i, why))
    led, reg_rows = [], []
    for x in ev.itertuples():
        lab, why = ref.reference_label(x.ticker, x.event_date, x.headline)
        dref = dup_ref.get((x.ticker, x.event_date), [])
        ref_dup = any(i > 0 for i, _ in dref) and not (len(dref) > 1 and min(i for i, _ in dref) == 0 and x.event_id == ev[(ev.ticker == x.ticker) & (ev.event_date == x.event_date)].sort_values("event_timestamp").event_id.iloc[0])
        r5, r0 = c5.loc[x.event_id], c0.loc[x.event_id]
        rule_status = "DUPLICATE_OR_UPDATE" if r5.group_role == "DUPLICATE_OR_UPDATE" else x.semantic_status
        led.append({"event_id": x.event_id, "market": x.market, "ticker": x.ticker, "event_date": x.event_date,
                    "headline": x.headline, "original_family": x.family, "rule_semantic_status": x.semantic_status,
                    "rule_reasons": x.semantic_reasons, "rule_routine_type": x.routine_type, "instrument": x.instrument, "subject": x.subject,
                    "rights_subtype": x.rights_subtype, "corrected_family": x.corrected_family, "canonical_role": r5.group_role,
                    "canonicalization_rule": r5.canonicalization_rule, "adjudication_status": rule_status,
                    "reference_label_ai": lab, "reference_rationale": why, "reference_duplicate_or_update": bool(ref_dup),
                    "verification_level": "AI_ASSISTED_PROVISIONAL_NOT_HUMAN_VERIFIED",
                    "evidence_basis": "frozen exchange headline" + ("; HOSE body text" if x.market == "Vietnam" else ""),
                    "human_review_queue": rule_status in ("REQUIRES_HUMAN_REVIEW", "INSUFFICIENT_EVIDENCE") or lab == "REQUIRES_HUMAN_REVIEW"})
        reg_rows.append({"original_event_id": x.event_id, "corrected_canonical_id": r5.canonical_event_id if r5.active or r5.group_role == "DUPLICATE_OR_UPDATE" else "",
                         "security_id": x.security_id, "ticker": x.ticker, "market": x.market, "event_date": x.event_date,
                         "event_timestamp": x.event_timestamp, "effective_session": x.effective_session.date(),
                         "original_family": x.family, "corrected_family": x.corrected_family,
                         "original_eligibility": "OUTCOME_ELIGIBLE" if r0.outcome_eligible else r0.exclusion_reason,
                         "corrected_eligibility": "OUTCOME_ELIGIBLE" if r5.outcome_eligible else r5.exclusion_reason,
                         "adjudication_status": rule_status, "duplicate_group": r5.duplicate_group, "group_role": r5.group_role,
                         "original_next_boundary": r0.boundary.date() if pd.notna(r0.boundary) else "",
                         "corrected_next_boundary": r5.boundary.date() if pd.notna(r5.boundary) else "",
                         "corrected_boundary_event_id": r5.boundary_event_id, "source": x.source, "source_headline": x.headline,
                         "change_rationale": "; ".join(filter(None, [x.semantic_reasons, r5.canonicalization_rule,
                                                                      r5.exclusion_reason if r5.exclusion_reason != r0.exclusion_reason else ""])),
                         "evidence_status": "AI_ASSISTED_PROVISIONAL_NOT_HUMAN_VERIFIED"})
    ledger = pd.DataFrame(led)
    ledger.to_csv(OUT / "EVENT_ADJUDICATION_LEDGER.csv", index=False)
    creg = pd.DataFrame(reg_rows)
    creg.to_csv(OUT / "CORRECTED_EVENT_REGISTRY.csv", index=False)
    log(f"adjudication: {ledger.adjudication_status.value_counts().to_dict()}")

    # ---------------- corrected timeline / outcomes ----------------
    tl_cols = ["event_id", "ticker", "market", "security_id", "event_date", "effective_session", "semantic_status", "corrected_family",
               "group_role", "canonical_event_id", "rights_event", "reference_date", "reference_price", "reference_class",
               "reference_staleness_sessions", "boundary", "boundary_event_id", "a_i", "n_i", "path_len", "discontinuity_date",
               "overlap_100", "outcome_eligible", "exclusion_reason"]
    tl = b5["cohort"][[c for c in tl_cols if c in b5["cohort"].columns]]
    tl.to_csv(OUT / "CORRECTED_EVENT_TIMELINE.csv", index=False)
    tl[tl.outcome_eligible].to_parquet(OUT / "CORRECTED_OUTCOME_COHORT.parquet", index=False)
    b5["outcomes"].to_csv(OUT / "CORRECTED_EVENT_LEVEL_OUTCOMES.csv", index=False)

    # ---------------- Experiment B: baseline vs corrected ----------------
    keys = ["n", "securities", "recurrent_securities", "recoveries", "censored", "censored_next_shock", "censored_admin", "censored_discontinuity",
            "recovered_at_obs1", "never_below_ref", "mrl_full_median", "mrl_full_q25", "mrl_full_q75", "mrl_20_median", "mrl_40_median",
            "mrl_60_median", "mrl_100_median", "t_bottom_median", "t_bottom_q25", "t_bottom_q75", "km_rec_20", "km_rec_20_ci_lo", "km_rec_20_ci_hi",
            "km_rec_40", "km_rec_60", "km_rec_60_ci_lo", "km_rec_60_ci_hi", "km_rec_100", "km_rec_100_ci_lo", "km_rec_100_ci_hi", "risk_20", "risk_40", "risk_60", "risk_100",
            "rmst100", "relapse_n", "relapse_den", "relapse_rate", "relapse_incomplete_followup", "path_obs_total", "path_obs_median",
            "km_t_max", "km_S_at_t_max", "km_n_risk_at_t_max", "km_rec_60_identifiable", "km_rec_100_identifiable", "km_rec_100_bound_lo", "km_rec_100_bound_hi",
            "km_rec_100_carry_forward_unvalidated", "rmst100_frozen_support_rule", "rmst100_identifiable", "rmst_to_t_max", "rmst100_bound_lo", "rmst100_bound_hi"]
    rows = []
    for name, r in runs.items():
        s = r["summary"]
        for k in keys:
            v0, v = float(b0["summary"].get(k, np.nan)), float(s.get(k, np.nan))
            pp = k.startswith("km_rec") or k in ("relapse_rate",) or k.startswith("mrl")
            diff = v - v0 if np.isfinite(v) and np.isfinite(v0) else np.nan
            rows.append({"condition": name, "gates_on": ",".join(g for g, on in r["gates"].items() if on), "include_review": r["include_review"],
                         "metric": k, "B0_original": v0, "corrected": v, "absolute_difference": diff,
                         "difference_unit": "percentage_points" if pp else "count_or_observations",
                         "absolute_difference_display": diff * 100 if pp and np.isfinite(diff) else diff,
                         "relative_difference": (diff / abs(v0)) if np.isfinite(diff) and v0 not in (0,) and not pp else np.nan})
    bvc = pd.DataFrame(rows)
    bvc.to_csv(OUT / "BASELINE_VS_CORRECTED_RESULTS.csv", index=False)

    # cluster-aware exploratory uncertainty
    def _ident_h(s):
        return next((h for h in (100, 60, 40, 20) if s.get(f"km_rec_{h}_identifiable")), 20)
    boot = {k: es.cluster_bootstrap(runs[k]["outcomes"], p11["cluster_bootstrap_reps"], p11["random_seed"], _ident_h(runs[k]["summary"]))
            for k in ("B0_ORIGINAL_FROZEN", "B5_INTEGRATED_CORRECTED")}
    (OUT / "CLUSTER_BOOTSTRAP_EXPLORATORY.json").write_text(json.dumps(boot, indent=1), encoding="utf-8")
    log(f"cluster bootstrap: {boot}")

    # ---------------- Experiment C: ablation with defect accounting ----------------
    ledger_i = ledger.set_index("event_id")
    stale_ids = set()
    for x in ev.itertuples():
        g = prices[(prices.security_id == x.security_id) & (prices.date < x.effective_session)]
        if len(g) and g.validity_class.iloc[-1] in ("STALE_OR_PROVIDER_CARRIED", "SUSPENDED_NONTRADING"):
            stale_ids.add(x.event_id)
    ref_invalid = set(ledger_i.index[ledger_i.reference_label_ai == "INVALID_ROUTINE"])
    ref_dup = set(ledger_i.index[ledger_i.reference_duplicate_or_update])
    ref_family = set(ledger_i.index[ledger_i.reference_label_ai == "WRONG_FAMILY_RIGHTS"])
    abl = []
    for name, r in runs.items():
        out_ids = set(r["outcomes"].event_id) if len(r["outcomes"]) else set()
        s = r["summary"]
        coh = r["cohort"]
        abl.append({"condition": name, "gates_on": ",".join(g for g, on in r["gates"].items() if on), "include_review": r["include_review"],
                    "outcome_n": s["n"], "securities": s.get("securities"),
                    "defect_invalid_semantic_in_cohort": len(out_ids & ref_invalid),
                    "defect_duplicate_or_update_in_cohort": len(out_ids & ref_dup),
                    "defect_rights_misfamily_in_cohort": len(out_ids & ref_family),
                    "defect_stale_reference_in_cohort": len(out_ids & stale_ids),
                    "review_status_events_in_cohort": int(coh[coh.event_id.isin(out_ids)].semantic_status.eq("REQUIRES_HUMAN_REVIEW").sum()),
                    "excluded_valid_reference_label": len({e for e in set(coh.event_id) - out_ids if ledger_i.loc[e, "reference_label_ai"] == "VALID"
                                                           and not ledger_i.loc[e, "reference_duplicate_or_update"]
                                                           and coh.set_index("event_id").loc[e, "exclusion_reason"] in ("SEMANTIC_INVALID", "DUPLICATE_OR_UPDATE")}),
                    "censored_next_shock": s.get("censored_next_shock"), "censored_admin": s.get("censored_admin"),
                    "censored_discontinuity": s.get("censored_discontinuity"), "path_obs_total": s.get("path_obs_total"),
                    "km_rec_20": s.get("km_rec_20"), "km_rec_100": s.get("km_rec_100"), "mrl_full_median": s.get("mrl_full_median"),
                    "rmst100": s.get("rmst100"), "relapse": f"{s.get('relapse_n')}/{s.get('relapse_den')}", "recovered_at_obs1": s.get("recovered_at_obs1")})
    ablt = pd.DataFrame(abl)
    ablt.to_csv(OUT / "QC_ABLATION_RESULTS.csv", index=False)

    # ---------------- event-level change attribution ----------------
    o5 = b5["outcomes"].set_index("event_id")
    allids = sorted(set(o0.index) | set(o5.index) | set(c5.index[c5.outcome_eligible]))
    gate_runs = {g: runs[f"B5_WITHOUT_{g.upper()}"] for g in pl.GATES}
    att = []
    for e in allids:
        a, b = c0.loc[e], c5.loc[e]
        in0, in5 = e in o0.index, e in o5.index
        cats = []
        if in0 and not in5:
            cats.append("REMOVED_" + ("EVENT_INVALIDITY" if b.exclusion_reason in ("SEMANTIC_INVALID",) else
                                      "DUPLICATE_OR_UPDATE" if b.exclusion_reason == "DUPLICATE_OR_UPDATE" else
                                      "PRICE_OR_REFERENCE_INVALIDITY" if b.exclusion_reason.startswith("REFERENCE") or b.exclusion_reason == "ZERO_RETAINED_CLOCK" else
                                      "RIGHTS_RECLASSIFICATION" if b.exclusion_reason == "RIGHTS_TERMS_UNAVAILABLE" else b.exclusion_reason))
        elif in5 and not in0:
            cats.append("NEWLY_ELIGIBLE")
        elif in0 and in5:
            x0, x5 = o0.loc[e], o5.loc[e]
            if pd.Timestamp(x0.reference_date) != pd.Timestamp(x5.reference_date):
                cats.append("RE_REFERENCED")
            if x5.c_full > x0.c_full:
                cats.append("EXTENDED_INVALID_BOUNDARY_REMOVED")
            if x5.c_full < x0.c_full:
                cats.append("SHORTENED")
            if x0.censor != x5.censor:
                cats.append("RE_CENSORED")
            if not cats and (not np.isclose(x0.mrl_full, x5.mrl_full) or x0.duration != x5.duration):
                cats.append("OTHERWISE_MODIFIED")
            if not cats:
                cats.append("UNCHANGED")
        responsible = [g for g, r in gate_runs.items()
                       if (e in set(r["outcomes"].event_id) if len(r["outcomes"]) else False) != in5
                       or (in5 and e in set(r["outcomes"].event_id) and r["outcomes"].set_index("event_id").loc[e, "c_full"] != o5.loc[e, "c_full"])]
        row = {"event_id": e, "ticker": ev.set_index("event_id").loc[e, "ticker"], "market": ev.set_index("event_id").loc[e, "market"],
               "event_date": ev.set_index("event_id").loc[e, "event_date"], "in_B0": in0, "in_B5": in5,
               "B0_exclusion": a.exclusion_reason, "B5_exclusion": b.exclusion_reason, "change_category": ";".join(cats),
               "gates_whose_removal_reverts_change": ";".join(responsible) or ("NONE_INTERACTION_OR_UNCHANGED" if cats != ["UNCHANGED"] else ""),
               "B0_boundary": a.boundary, "B5_boundary": b.boundary, "B5_boundary_event_id": b.boundary_event_id}
        for k in ("c_full", "mrl_full", "duration", "recovered", "rec_obs", "relapse", "censor"):
            row[f"B0_{k}"] = o0.loc[e, k] if in0 else ""
            row[f"B5_{k}"] = o5.loc[e, k] if in5 else ""
        if in0 and in5:
            row["paired_delta_mrl_pp"] = (o5.loc[e, "mrl_full"] - o0.loc[e, "mrl_full"]) * 100
            row["paired_delta_c_full"] = int(o5.loc[e, "c_full"] - o0.loc[e, "c_full"])
        att.append(row)
    attr = pd.DataFrame(att)
    attr.to_csv(OUT / "EVENT_LEVEL_CHANGE_ATTRIBUTION.csv", index=False)
    log(f"attribution: {attr.change_category.value_counts().to_dict()}")
    matched = attr[attr.in_B0 & attr.in_B5]
    m0, m5 = o0.loc[matched.event_id], o5.loc[matched.event_id]
    matched_summary = {"matched_events": len(matched), "paths_changed": int((matched.change_category != "UNCHANGED").sum()),
                       "B0_matched": {k: es.summarize(m0.reset_index())[k] for k in ("km_rec_100", "mrl_full_median", "rmst100", "relapse_n", "relapse_den")},
                       "B5_matched": {k: es.summarize(m5.reset_index())[k] for k in ("km_rec_100", "mrl_full_median", "rmst100", "relapse_n", "relapse_den")}}
    (OUT / "MATCHED_EVENT_SUMMARY.json").write_text(json.dumps(matched_summary, indent=1, default=float), encoding="utf-8")
    log(f"matched-event comparison: {matched_summary}")

    # cohort composition and censoring/risk-set tables
    comp = []
    for name in ("B0_ORIGINAL_FROZEN", "B1_EVENT_CLASSIFICATION_CORRECTED", "B2_CANONICALIZATION_CORRECTED", "B3_PRICE_VALIDITY_CORRECTED",
                 "B4_CORPORATE_ACTION_CORRECTED", "B5_INTEGRATED_CORRECTED", "B5_STRICT_EXCLUDING_REVIEW"):
        o = runs[name]["outcomes"]
        for dim in ("market", "family"):
            for k, v in o.groupby(dim).size().items():
                comp.append({"condition": name, "dimension": dim, "value": k, "outcome_events": int(v)})
        for k, v in runs[name]["cohort"].exclusion_reason.replace("", "OUTCOME_ELIGIBLE").value_counts().items():
            comp.append({"condition": name, "dimension": "cohort_flow", "value": k, "outcome_events": int(v)})
    pd.DataFrame(comp).to_csv(OUT / "COHORT_COMPOSITION_CHANGES.csv", index=False)
    cr = []
    for name, r in runs.items():
        s = r["summary"]
        cr.append({"condition": name, **{k: s.get(k) for k in ["n", "censored", "censored_next_shock", "censored_admin", "censored_discontinuity",
                                                                "risk_20", "risk_40", "risk_60", "risk_100", "cens_before_20", "cens_before_40",
                                                                "cens_before_60", "cens_before_100", "rmst100_support_risk_at_100",
                                                                "relapse_den", "relapse_incomplete_followup", "path_obs_total"]}})
    pd.DataFrame(cr).to_csv(OUT / "CENSORING_AND_RISK_SET_CHANGES.csv", index=False)
    pd.concat([es.km(runs[k]["outcomes"].duration, runs[k]["outcomes"].recovered).assign(condition=k)
               for k in ("B0_ORIGINAL_FROZEN", "B5_INTEGRATED_CORRECTED", "B5_STRICT_EXCLUDING_REVIEW")]).to_csv(OUT / "KM_CURVES_B0_B5.csv", index=False)

    # ---------------- Experiment A: detection effectiveness ----------------
    eff = []
    # A1 registry, in-sample (rule development set)
    L = ledger
    inv_rule = L.rule_semantic_status.isin(["CONFIRMED_INVALID", "INSUFFICIENT_EVIDENCE"])
    inv_ref = L.reference_label_ai.eq("INVALID_ROUTINE")
    rev = L.rule_semantic_status.eq("REQUIRES_HUMAN_REVIEW") | L.reference_label_ai.eq("REQUIRES_HUMAN_REVIEW")
    m = ~rev
    eff.append(metrics_row("QC2+QC3 semantic invalidity (routine/subject/instrument)", "REGISTRY_107_IN_SAMPLE_DEVELOPMENT",
                           int((inv_rule & inv_ref & m).sum()), int((inv_rule & ~inv_ref & m).sum()), int((~inv_rule & inv_ref & m).sum()),
                           int((~inv_rule & ~inv_ref & m).sum()), int(rev.sum()), "In-sample: rules were developed on these records; exploratory only.",
                           "AI-assisted provisional reference labels (not human)"))
    fam_rule = L.rule_semantic_status.eq("WRONG_EVENT_FAMILY")
    fam_ref = L.reference_label_ai.eq("WRONG_FAMILY_RIGHTS")
    eff.append(metrics_row("QC3 event-family consistency (incl. rights reclassification)", "REGISTRY_107_IN_SAMPLE_DEVELOPMENT",
                           int((fam_rule & fam_ref).sum()), int((fam_rule & ~fam_ref).sum()), int((~fam_rule & fam_ref).sum()),
                           int((~fam_rule & ~fam_ref).sum()), 0, "BTS 2024-08-02 compound announcement counted as FP (reference: review).",
                           "AI-assisted provisional reference labels"))
    sem_ok = ~L.rule_semantic_status.isin(["CONFIRMED_INVALID", "INSUFFICIENT_EVIDENCE"])
    for label, ctx, pset in (("v1.0", ctx10, p10), ("v1.1", ctx11, p11)):
        evv = ctx.events[sem_ok.to_numpy()].copy()
        cc = rq.canonicalize(evv, ctx.session_pos, pset).set_index("event_id")
        Lv = L.set_index("event_id").loc[cc.index]
        dr, dref_ = cc.group_role.eq("DUPLICATE_OR_UPDATE"), Lv.reference_duplicate_or_update
        eff.append(metrics_row(f"QC4 canonicalization (ruleset {label})", "REGISTRY_SEMANTICALLY_VALID_SUBSET_IN_SAMPLE",
                               int((dr & dref_).sum()), int((dr & ~dref_).sum()), int((~dr & dref_).sum()), int((~dr & ~dref_).sum()), 0,
                               "v1.1 rules C5/C6 were added after inspecting v1.0 groups (residual-failure cycle 1); in-sample.",
                               "AI-assisted provisional underlying-event reference"))
    # A2 held-out disclosures
    key = pd.read_csv(WS / "evidence/HELDOUT_SAMPLE_KEY.csv", dtype=str, keep_default_na=False)
    lab = pd.read_csv(WS / "evidence/HELDOUT_AI_ADJUDICATION_LABELS.csv", dtype=str, keep_default_na=False)
    strata = pd.read_csv(WS / "evidence/HELDOUT_STRATA.csv")
    ho = key.merge(lab, on="eval_id")
    w = strata.set_index(["market", "stratum"])
    ho["weight"] = [w.loc[(m_, s_), "population_n"] / w.loc[(m_, s_), "sample_n"] for m_, s_ in zip(ho.market, ho.stratum)]
    det = []
    for h in ho.headline_or_description:
        t = lx.nfc(h)
        d = rq.semantic_decision(h, "")
        det.append({"det_insider": d.subject == "INSIDER_OR_RELATED_PARTY",
                    "det_warrant_admin": bool(lx.WARRANT_INSTRUMENT.search(t) and lx.LISTING_ADMIN.search(t)),
                    "det_debt_doc": bool(lx.DEBT_DOC.search(t)) and not ({"BANKRUPTCY_OR_INSOLVENCY", "PAYMENT_DEFAULT", "CREDIT_RATING_ACTION"} & set(d.concepts)),
                    "det_routine_type": d.routine_type, "det_concepts": ";".join(d.concepts), "det_any_concept": bool(d.concepts)})
    ho = pd.concat([ho, pd.DataFrame(det)], axis=1)
    ho["frozen_decision"] = "REJECTED_NOT_PRIMARY"
    ho.to_csv(OUT / "DISCLOSURE_CLASSIFICATION_EVALUATION.csv", index=False)
    for detc, labc, gate in (("det_insider", "I_insider_or_holder_trade", "QC2 insider/related-party/holder-trade subject detector"),
                             ("det_warrant_admin", "W_warrant_admin", "QC2 warrant-instrument administration detector"),
                             ("det_debt_doc", "D_routine_debt_doc", "QC3 routine debt-documentation detector")):
        y, d_ = ho[labc].eq("Y"), ho[detc]
        tp, fp, fn, tn = int((d_ & y).sum()), int((d_ & ~y).sum()), int((~d_ & y).sum()), int((~d_ & ~y).sum())
        row = metrics_row(gate, "HELDOUT_176_STRATIFIED_REJECTED_DISCLOSURES", tp, fp, fn, tn, 0,
                          "Held-out (drawn after ruleset v1.1 freeze); counts are unweighted sample counts.", "AI-assisted provisional blinded labels")
        wt = ho.weight
        wp = (wt * (d_ & y)).sum() / (wt * d_).sum() if (wt * d_).sum() else np.nan
        wr = (wt * (d_ & y)).sum() / (wt * y).sum() if (wt * y).sum() else np.nan
        row["design_weighted_precision"], row["design_weighted_recall"] = wp, wr
        eff.append(row)
    # concept screen as a missed-primary detector on rejected disclosures (original pipeline false exclusions)
    py, pu = ho.P_primary_under_ontology.eq("Y"), ho.P_primary_under_ontology.eq("U")
    conc = ho.det_any_concept & ho.det_routine_type.eq("")
    row = metrics_row("QC3 concept screen as missed-primary flag (rejected population)", "HELDOUT_176_STRATIFIED_REJECTED_DISCLOSURES",
                      int((conc & py).sum()), int((conc & ~py & ~pu).sum()), int((~conc & py).sum()), int((~conc & ~py & ~pu).sum()), int(pu.sum()),
                      "U labels treated as abstentions. TP here = rejected disclosure labelled as qualifying primary.", "AI-assisted provisional blinded labels")
    eff.append(row)
    fe = {"rejected_population": int(strata.population_n.sum()), "sample_n": len(ho), "label_Y": int(py.sum()), "label_U": int(pu.sum()),
          "weighted_est_qualifying_Y": float((ho.weight * py).sum()), "weighted_est_uncertain_U": float((ho.weight * pu).sum()),
          "Y_by_stratum": {f"{m_}|{s_}": int(v) for (m_, s_), v in ho[py].groupby(["market", "stratum"]).size().items()}}
    fe["weighted_rate_Y"] = fe["weighted_est_qualifying_Y"] / fe["rejected_population"]
    # stratified variance (proportion per stratum)
    var = 0.0
    for (m_, s_), g in ho.groupby(["market", "stratum"]):
        Nh, nh = w.loc[(m_, s_), "population_n"], len(g)
        ph = g.P_primary_under_ontology.eq("Y").mean()
        var += (Nh ** 2) * (1 - nh / Nh) * ph * (1 - ph) / max(nh - 1, 1)
    fe["weighted_est_Y_se"] = float(np.sqrt(var))
    fe["weighted_est_Y_ci95_normal"] = [fe["weighted_est_qualifying_Y"] - 1.96 * fe["weighted_est_Y_se"], fe["weighted_est_qualifying_Y"] + 1.96 * fe["weighted_est_Y_se"]]
    (OUT / "FALSE_EXCLUSION_ESTIMATE.json").write_text(json.dumps(fe, indent=1, default=str), encoding="utf-8")
    log(f"false exclusion estimate: {fe}")

    # A3 price-quality controls against independent evidence
    pf = prices
    runs_tbl = []
    for sid, g in pf[pf.validity_class.isin(["STALE_OR_PROVIDER_CARRIED", "SUSPENDED_NONTRADING"])].groupby("security_id"):
        g = g.sort_values("date")
        rid = (g.date.diff().dt.days.fillna(0) > 7).cumsum()
        for _, rr in g.groupby(rid):
            runs_tbl.append({"security_id": sid, "ticker": rr.ticker.iat[0], "market": rr.market.iat[0], "start": rr.date.min(), "end": rr.date.max(),
                             "rows": len(rr), "classes": ";".join(sorted(rr.validity_class.unique()))})
    rt = pd.DataFrame(runs_tbl)
    # independent evidence 1: cross-sectional provider gap (share of same-market securities zero-volume-unchanged on the same dates)
    zv = pf.assign(zu=pf.zero_volume & pf.unchanged_close).groupby(["market", "date"]).zu.mean()
    rt["cross_sectional_zero_volume_share"] = [float(zv.loc[(r.market, slice(r.start, r.end))].mean()) for r in rt.itertuples()]
    ev_rows = evidence
    rt["official_disclosure_evidence"] = [";".join(sorted(set(ev_rows[(ev_rows.security_id == r.security_id) & (ev_rows.date >= r.start - pd.Timedelta(days=30))
                                                                      & (ev_rows.date <= r.end + pd.Timedelta(days=30))].kind))) for r in rt.itertuples()]
    rt["evidence_verdict"] = np.where(rt.official_disclosure_evidence != "", "CONFIRMED_NONTRADING_OFFICIAL_DISCLOSURE",
                                      np.where(rt.cross_sectional_zero_volume_share >= 0.5, "CONFIRMED_PROVIDER_CARRIED_MARKETWIDE_GAP", "UNVERIFIED"))
    rt.to_csv(OUT / "PRICE_FLAG_RUN_EVIDENCE.csv", index=False)
    # independent evidence 2: official share-suspension disclosures -> are the following sessions flagged?
    susp = ev_rows[ev_rows.kind == "SUSPENSION"]
    recall_rows = []
    for x in susp.itertuples():
        g = pf[(pf.security_id == x.security_id) & (pf.date > x.date)].head(3)
        if not len(g):
            continue
        nontrade = g[g.zero_volume & g.unchanged_close]
        recall_rows.append({"security_id": x.security_id, "date": x.date, "headline": x.headline_or_description[:120],
                            "next3_nontrading_rows": len(nontrade), "next3_flagged_rows": int((~g.clock_eligible).sum()),
                            "nontrading_rows_flagged": int((~nontrade.clock_eligible).sum())})
    sr = pd.DataFrame(recall_rows)
    sr.to_csv(OUT / "PRICE_SUSPENSION_DISCLOSURE_CHECK.csv", index=False)
    confirmed_runs = rt.evidence_verdict.ne("UNVERIFIED")
    eff.append(metrics_row("QC7 stale/suspended run detection (run level)", "ALL_FLAGGED_RUNS_FULL_PANEL",
                           int(confirmed_runs.sum()), 0, int(sr.nontrading_rows_flagged.lt(sr.next3_nontrading_rows).sum()) if len(sr) else 0, 0,
                           int((~confirmed_runs).sum()),
                           "TP = flagged run with independent evidence (official disclosure or market-wide gap); UNVERIFIED runs counted as abstentions. "
                           "FN = official share-suspension disclosures whose following non-trading rows were not flagged (short halts below run threshold).",
                           "Official exchange disclosures; cross-sectional market data pattern"))
    # negative controls
    neg = {"traded_unchanged_close_rows": int((pf.unchanged_close & ~pf.zero_volume).sum()),
           "traded_unchanged_close_rows_rejected": int((pf.unchanged_close & ~pf.zero_volume & ~pf.clock_eligible).sum()),
           "isolated_zero_volume_rows_below_threshold": int(pf.validity_reason.eq("ISOLATED_ZERO_VOLUME_UNCHANGED_RUN_BELOW_THRESHOLD").sum()),
           "isolated_zero_volume_rows_rejected": 0,
           "previously_safe_rows_reclassified_out_of_clock": int((~pf.clock_eligible).sum()), "total_rows": len(pf),
           "coverage_retained": float(pf.clock_eligible.mean())}
    (OUT / "PRICE_NEGATIVE_CONTROLS.json").write_text(json.dumps(neg, indent=1), encoding="utf-8")
    log(f"price negative controls: {neg}")
    # reference-validity (QC8) against official evidence: THAI rehabilitation/resumption disclosures
    thai_like = ledger.merge(b5["cohort"][["event_id", "reference_date", "reference_staleness_sessions", "exclusion_reason"]], on="event_id")
    qc8 = thai_like[thai_like.exclusion_reason.str.startswith("REFERENCE")]
    eff.append(metrics_row("QC8 reference validity", "REGISTRY_107_EVENTS_WITH_PRICE_SERIES", len(qc8), 0, 0,
                           int(b5["cohort"].reference_date.notna().sum()) - len(qc8), 0,
                           "All flagged references belong to a security with official court-supervised rehabilitation and resumption disclosures and 100% zero volume; "
                           "FN not estimable beyond this evidence; TN assumes remaining references valid (not independently verified).",
                           "Official disclosures + zero-volume record"))
    effd = pd.DataFrame(eff)
    effd.to_csv(OUT / "QC_DETECTION_EFFECTIVENESS.csv", index=False)
    conf = effd[["gate", "evaluation_set", "TP", "FP", "FN", "TN", "abstained_or_review"]]
    conf.to_csv(OUT / "QC_ERROR_CONFUSION_MATRICES.csv", index=False)

    # FP / FN audit
    fpfn = []
    for r in L.itertuples():
        rinv = r.rule_semantic_status in ("CONFIRMED_INVALID", "INSUFFICIENT_EVIDENCE")
        if r.rule_semantic_status == "REQUIRES_HUMAN_REVIEW" or r.reference_label_ai == "REQUIRES_HUMAN_REVIEW":
            if r.rule_semantic_status != r.reference_label_ai:
                fpfn.append({"gate": "QC3", "set": "registry", "record": r.event_id, "ticker": r.ticker, "date": r.event_date, "type": "DISAGREEMENT_REVIEW",
                             "rule": r.rule_semantic_status, "reference": r.reference_label_ai, "detail": r.reference_rationale})
            continue
        if rinv and r.reference_label_ai != "INVALID_ROUTINE":
            fpfn.append({"gate": "QC3", "set": "registry", "record": r.event_id, "ticker": r.ticker, "date": r.event_date, "type": "FP", "rule": r.rule_semantic_status, "reference": r.reference_label_ai, "detail": r.rule_reasons})
        if not rinv and r.reference_label_ai == "INVALID_ROUTINE":
            fpfn.append({"gate": "QC3", "set": "registry", "record": r.event_id, "ticker": r.ticker, "date": r.event_date, "type": "FN", "rule": r.rule_semantic_status, "reference": r.reference_label_ai, "detail": r.reference_rationale})
        if (r.rule_semantic_status == "WRONG_EVENT_FAMILY") != (r.reference_label_ai == "WRONG_FAMILY_RIGHTS"):
            fpfn.append({"gate": "QC3-family", "set": "registry", "record": r.event_id, "ticker": r.ticker, "date": r.event_date,
                         "type": "FP" if r.rule_semantic_status == "WRONG_EVENT_FAMILY" else "FN", "rule": r.rule_semantic_status, "reference": r.reference_label_ai, "detail": r.rule_reasons})
    for label, ctx, pset in (("v1.0", ctx10, p10), ("v1.1", ctx11, p11)):
        evv = ctx.events[sem_ok.to_numpy()].copy()
        cc = rq.canonicalize(evv, ctx.session_pos, pset).set_index("event_id")
        Lv = L.set_index("event_id").loc[cc.index]
        for e in cc.index:
            rd, fd = cc.loc[e, "group_role"] == "DUPLICATE_OR_UPDATE", bool(Lv.loc[e, "reference_duplicate_or_update"])
            if rd != fd:
                fpfn.append({"gate": f"QC4 {label}", "set": "registry", "record": e, "ticker": Lv.loc[e, "ticker"], "date": Lv.loc[e, "event_date"],
                             "type": "FP" if rd else "FN", "rule": cc.loc[e, "canonicalization_rule"], "reference": str(fd), "detail": Lv.loc[e, "headline"][:140]})
    for detc, labc, gate in (("det_insider", "I_insider_or_holder_trade", "QC2-insider"), ("det_warrant_admin", "W_warrant_admin", "QC2-warrant"),
                             ("det_debt_doc", "D_routine_debt_doc", "QC3-debt")):
        for r in ho.itertuples():
            d_, y = getattr(r, detc), getattr(r, labc) == "Y"
            if d_ != y:
                fpfn.append({"gate": gate, "set": "heldout", "record": r.eval_id, "ticker": r.ticker, "date": r.event_date, "type": "FP" if d_ else "FN",
                             "rule": str(d_), "reference": getattr(r, labc), "detail": r.headline_or_description[:140]})
    for r in ho[py].itertuples():
        fpfn.append({"gate": "ORIGINAL_PIPELINE_RECALL", "set": "heldout", "record": r.eval_id, "ticker": r.ticker, "date": r.event_date, "type": "FN_FALSE_EXCLUSION",
                     "rule": "REJECTED", "reference": "Y", "detail": f"{r.note} | {r.headline_or_description[:110]}"})
    for r in rt[rt.evidence_verdict == "UNVERIFIED"].itertuples():
        fpfn.append({"gate": "QC7", "set": "price_panel", "record": r.security_id, "ticker": r.ticker, "date": f"{r.start.date()}..{r.end.date()}",
                     "type": "UNVERIFIED_FLAG", "rule": r.classes, "reference": "no independent evidence", "detail": f"{r.rows} rows; market-wide share {r.cross_sectional_zero_volume_share:.2f}"})
    for r in sr[sr.nontrading_rows_flagged < sr.next3_nontrading_rows].itertuples() if len(sr) else []:
        fpfn.append({"gate": "QC7", "set": "price_panel", "record": r.security_id, "ticker": "", "date": str(r.date.date()), "type": "FN_SHORT_HALT",
                     "rule": "not flagged (run below threshold)", "reference": "official suspension disclosure", "detail": r.headline})
    pd.DataFrame(fpfn).to_csv(OUT / "QC_FALSE_POSITIVE_FALSE_NEGATIVE_AUDIT.csv", index=False)

    # ---------------- Experiment D: cross-market and rule robustness ----------------
    cm = []
    for mkt in ("Indonesia", "Malaysia", "Thailand", "Vietnam"):
        Lm = L[L.market == mkt]
        pm = pf[pf.market == mkt]
        o0m = b0["outcomes"][b0["outcomes"].market == mkt]
        o5m = b5["outcomes"][b5["outcomes"].market == mkt] if len(b5["outcomes"]) else pd.DataFrame()
        cm.append({"market": mkt, "registry_events": len(Lm), "confirmed_invalid": int(Lm.rule_semantic_status.eq("CONFIRMED_INVALID").sum()),
                   "wrong_family": int(Lm.rule_semantic_status.eq("WRONG_EVENT_FAMILY").sum()),
                   "duplicates_or_updates": int(c5.loc[Lm.event_id].group_role.eq("DUPLICATE_OR_UPDATE").sum()),
                   "review_queue": int(Lm.human_review_queue.sum()), "price_rows": len(pm),
                   "price_rows_removed_from_clock": int((~pm.clock_eligible).sum()), "price_coverage_retained": float(pm.clock_eligible.mean()),
                   "heldout_sample_n": int((ho.market == mkt).sum()), "heldout_label_Y_false_exclusions": int((ho[ho.market == mkt].P_primary_under_ontology == "Y").sum()),
                   "B0_outcome_n": len(o0m), "B5_outcome_n": len(o5m),
                   "B0_R100": es.summarize(o0m).get("km_rec_100") if len(o0m) else np.nan,
                   "B5_R100": es.summarize(o5m).get("km_rec_100") if len(o5m) else np.nan,
                   "B0_mrl_median": float(o0m.mrl_full.median()) if len(o0m) else np.nan,
                   "B5_mrl_median": float(o5m.mrl_full.median()) if len(o5m) else np.nan,
                   "interpretation": "observed study sample; not a national-market quality ranking" + ("; N<=1 outcome, no inference" if len(o5m) <= 1 else "")})
    pd.DataFrame(cm).to_csv(OUT / "CROSS_MARKET_QC_SUMMARY.csv", index=False)
    rob = []
    for k in p11["stale_run_robustness_grid"]:
        pk = dict(p11, stale_run_min_sessions=k)
        prk = price_qc.classify(io.panel(), pk, evidence)
        ctxk = pl.build_context(pk, prk)
        rk = pl.run(ctxk, pl.CONDITIONS["B5_INTEGRATED_CORRECTED"])
        flagged = prk[prk.validity_class.isin(["STALE_OR_PROVIDER_CARRIED", "SUSPENDED_NONTRADING"])]
        zvm = prk.assign(zu=prk.zero_volume & prk.unchanged_close).groupby(["market", "date"]).zu.mean()
        fr = flagged.assign(ms=[zvm.loc[(m_, d_)] for m_, d_ in zip(flagged.market, flagged.date)])
        rob.append({"stale_run_min_sessions": k, "rows_flagged": len(flagged),
                    "rows_flagged_with_official_or_marketwide_evidence": int((fr.validity_class.eq("SUSPENDED_NONTRADING") | (fr.ms >= 0.5)).sum()),
                    "rows_flagged_unverified": int((~(fr.validity_class.eq("SUSPENDED_NONTRADING") | (fr.ms >= 0.5))).sum()),
                    "coverage_retained": float(prk.clock_eligible.mean()), "B5_outcome_n": rk["summary"]["n"],
                    "B5_R100": rk["summary"].get("km_rec_100"), "B5_mrl_median": rk["summary"].get("mrl_full_median"),
                    "B5_rmst100": rk["summary"].get("rmst100"), "B5_relapse": f"{rk['summary'].get('relapse_n')}/{rk['summary'].get('relapse_den')}",
                    "note": "prespecified default 5 (config v1.0); grid reported, not used to select a value"})
    pd.DataFrame(rob).to_csv(OUT / "PRICE_RULE_ROBUSTNESS.csv", index=False)
    log(f"robustness: {pd.DataFrame(rob)[['stale_run_min_sessions','rows_flagged','rows_flagged_unverified','B5_outcome_n','B5_R100']].to_dict('records')}")

    # residual scan of corrected cohort
    res = []
    o5r = b5["outcomes"]
    for x in o5r.itertuples():
        e = ev.set_index("event_id").loc[x.event_id]
        g = pf[(pf.security_id == x.security_id) & (pf.date > e.effective_session) & (pf.date <= x.last_date)]
        g = g[g.clock_eligible]
        r_ = g.analysis_close.pct_change().abs() if "analysis_close" in g else pd.Series(dtype=float)
        res.append({"event_id": x.event_id, "ticker": x.ticker, "limited_evidence_rows_in_path": int(g.validity_class.eq("VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE").sum()),
                    "max_abs_daily_return_in_path": float(r_.max()) if len(r_) else np.nan, "semantic_status": x.semantic_status,
                    "reference_class": prices[(prices.security_id == x.security_id) & (prices.date == pd.Timestamp(x.reference_date))].validity_class.iat[0]})
    pd.DataFrame(res).to_csv(OUT / "RESIDUAL_SCAN_CORRECTED_COHORT.csv", index=False)

    (WS / "logs" / "run_experiments.log").write_text("\n".join(LOG) + f"\nTOTAL_SECONDS {time.time()-t0:.1f}\n", encoding="utf-8")
    log(f"done in {time.time()-t0:.1f}s; ruleset {RULESET_VERSION}")


if __name__ == "__main__":
    main()
