"""Final closeout: (1) re-run B0-B5 and all tables with the v1.2.0 estimand-identifiability fix, (2) false-negative
investigation of the 14 held-out disclosures labelled qualifying, (3) design-weighted false-exclusion estimates,
(4) B6 sensitivity cohort that adds the source-supported false negatives, (5) survival-estimator verification."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

CO = Path(__file__).resolve().parents[1]
WS = CO.parent
OUT = CO / "outputs"
sys.path.insert(0, str(WS))
from vdq import estimands as es, io, pipeline as pl, price_qc  # noqa: E402

UV = None
LOG = []


def log(m):
    print(m, flush=True)
    LOG.append(m)


# Per-record determinations for the 14 held-out disclosures labelled P=Y (AI-assisted, source-text-supported).
# `key` is a regex that identifies the underlying event inside the same security's disclosure history.
FN_DETERMINATIONS = {
    "H014": ("QUALIFYING", "BANKRUPTCY_OR_INSOLVENCY", "DEFAULT_DISTRESS", r"PKPU Case Number 390",
             "PKPU (court-supervised suspension of debt payment obligations) proceeding against the issuer; IDX files it as a material information report"),
    "H149": ("QUALIFYING", "BANKRUPTCY_OR_INSOLVENCY", "DEFAULT_DISTRESS", r"PKPU Case Number 391", "Separate PKPU case (391) against the issuer"),
    "H073": ("QUALIFYING", "BANKRUPTCY_OR_INSOLVENCY", "DEFAULT_DISTRESS", r"Case Number 117", "PKPU petition (case 117) filed against the issuer"),
    "H175": ("QUALIFYING", "BANKRUPTCY_OR_INSOLVENCY", "DEFAULT_DISTRESS", r"Case Number 116", "PKPU trial (case 116) against the issuer"),
    "H024": ("QUALIFYING", "MATERIAL_LITIGATION_JUDGMENT", "LEGAL_LITIGATION", r"roaming",
             "Supreme Administrative Court order in the issuer's revenue-share dispute (same concept class as accepted BTS court judgment)"),
    "H069": ("QUALIFYING_RIGHTS", "RIGHTS_OFFERING", "RIGHTS_OFFERING", r"Newly Issued Ordinary Shares with the Warrants|EA-W1",
             "Issuer rights offering (RO with attached warrants) subscription documents; outcome-ineligible under the frozen rights rule"),
    "H082": ("QUALIFYING_RIGHTS", "RIGHTS_OFFERING", "RIGHTS_OFFERING", r"chào bán ra công chúng",
             "Issuer record date for a public offering to existing shareholders (rights); outcome-ineligible under the frozen rights rule"),
    "H088": ("QUALIFYING", "FORMAL_MERGER_OR_TAKEOVER", "FORMAL_MERGER_OR_TAKEOVER", r"Lanna",
             "Result of the issuer's tender offer for Lanna Resources; underlying offer announced earlier"),
    "H112": ("UPDATE_OF_REGISTERED_EVENT", "FORMAL_MERGER_OR_TAKEOVER", "FORMAL_MERGER_OR_TAKEOVER", r"Rabbit|RABBIT",
             "Amendment to the tender offer for Rabbit Holdings, which is part of the registered BTS 2024-08-02 announcement"),
    "H144": ("QUALIFYING", "REGULATORY_SANCTION_OR_PENALTY", "REGULATORY_SANCTION_OR_PENALTY", r"UBCKNN về việc xử phạt",
             "Securities-regulator administrative penalty decision (same concept class as accepted tax-penalty primaries)"),
    "H148": ("QUALIFYING", "MATERIAL_LITIGATION_JUDGMENT", "LEGAL_LITIGATION", r"55/23",
             "Court decision refusing to annul the arbitral award in dispute 55/23"),
    "H169": ("QUALIFYING", "REGULATORY_SANCTION_OR_PENALTY", "REGULATORY_SANCTION_OR_PENALTY", r"Hải quan khu vực XIX",
             "Customs administrative penalty decision (same concept class as accepted tax-penalty primaries)"),
    "H075": ("NOT_SUFFICIENT_GENERIC_CATEGORY_LABEL", "", "", "",
             "Title is the generic IDX category 'Acquire of Important Contract'; frozen ontology: generic_category_label_is_sufficient=false; PDF not stored"),
    "H109": ("REQUIRES_HUMAN_REVIEW", "MAJOR_CONTRACT_GAIN_OR_TERMINATION", "MAJOR_CONTRACT", r"PETRONAS LNG",
             "Contract award; materiality not determinable from the title; no raw Bursa record (HTTP 403)"),
}


def stratified_estimate(ho: pd.DataFrame, strata: pd.DataFrame, flag: pd.Series, label: str, rng) -> tuple[dict, pd.DataFrame]:
    ho = ho.assign(f=flag.astype(int).to_numpy())
    rows, total, var = [], 0.0, 0.0
    sims = np.zeros(20000)
    for s in strata.itertuples():
        g = ho[(ho.market == s.market) & (ho.stratum == s.stratum)]
        n, N, y = len(g), s.population_n, int(g.f.sum())
        p = y / n
        s2 = n / (n - 1) * p * (1 - p) if n > 1 else 0.0
        v = N ** 2 * (1 - n / N) * s2 / n
        total += N * p
        var += v
        sims += N * rng.beta(y + 0.5, n - y + 0.5, size=sims.size)
        lo, hi = wilson(y, n)
        rows.append({"estimand": label, "market": s.market, "stratum": s.stratum, "N_h": N, "n_h": n, "weight_N_over_n": N / n, "y_h": y,
                     "p_h": p, "p_h_wilson95": f"[{lo:.3f}, {hi:.3f}]", "contribution_N_p": N * p, "variance_term_fpc": v})
    se = float(np.sqrt(var))
    from scipy.stats import beta as B  # exact Clopper-Pearson per stratum
    cp_lo = sum(r["N_h"] * (B.ppf(0.025, r["y_h"], r["n_h"] - r["y_h"] + 1) if r["y_h"] > 0 else 0.0) for r in rows)
    cp_hi = sum(r["N_h"] * (B.ppf(0.975, r["y_h"] + 1, r["n_h"] - r["y_h"]) if r["y_h"] < r["n_h"] else 1.0) for r in rows)
    zero_hit = [r for r in rows if r["y_h"] == 0]
    for r in rows:
        r["cp95_lo"] = B.ppf(0.025, r["y_h"], r["n_h"] - r["y_h"] + 1) if r["y_h"] > 0 else 0.0
        r["cp95_hi"] = B.ppf(0.975, r["y_h"] + 1, r["n_h"] - r["y_h"]) if r["y_h"] < r["n_h"] else 1.0
    summ = {"estimand": label, "estimate_total_HT": total, "rate_of_rejected_population": total / strata.population_n.sum(),
            "se_fpc_observed_variance": se,
            "ci95_normal": [float(max(0.0, total - 1.96 * se)), float(total + 1.96 * se)],
            "note_normal_ci": "zero-hit strata contribute zero estimated variance; the normal CI therefore understates uncertainty",
            "envelope_sum_of_per_stratum_clopper_pearson_95": [float(cp_lo), float(cp_hi)],
            "zero_hit_strata": len(zero_hit), "zero_hit_population": int(sum(r["N_h"] for r in zero_hit)),
            "zero_hit_strata_upper_envelope": float(sum(r["N_h"] * (B.ppf(0.975, 1, r["n_h"])) for r in zero_hit)),
            "jeffreys_stratified_simulation_95": [float(np.percentile(sims, 2.5)), float(np.percentile(sims, 97.5))],
            "note_jeffreys": "prior pseudo-count 0.5 per stratum dominates zero-hit strata of ~5,000-7,500 records; reported for transparency only",
            "sample_hits": int(ho.f.sum()), "sample_n": len(ho),
            "largest_single_stratum_share": max(r["contribution_N_p"] for r in rows) / total if total else np.nan}
    return summ, pd.DataFrame(rows)


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def main():
    # 1. regenerate all B0-B5 artifacts with the v1.2.0 estimands into the closeout directory
    cmd = [sys.executable, str(WS / "scripts/run_experiments.py"), str(OUT)]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=WS)
    (CO / "logs/run_experiments_closeout.log").write_text(r.stdout + r.stderr, encoding="utf-8")
    assert r.returncode == 0, r.stderr[-2000:]
    log("B0-B5 regenerated with VDQ-QC-1.2.0 estimands")

    p11 = json.load(open(WS / "config/qc_params_v1_1.json", encoding="utf-8"))
    pop = io.population()
    key = pd.read_csv(WS / "evidence/HELDOUT_SAMPLE_KEY.csv", dtype=str, keep_default_na=False)
    lab = pd.read_csv(WS / "evidence/HELDOUT_AI_ADJUDICATION_LABELS.csv", dtype=str, keep_default_na=False)
    ho = key.merge(lab, on="eval_id")
    strata = pd.read_csv(WS / "evidence/HELDOUT_STRATA.csv")
    evidx = pd.read_csv(OUT / "SOURCE_EVIDENCE_INDEX.csv", dtype=str, keep_default_na=False).set_index("record_id")

    # 2. false-negative ledger
    fn_rows = []
    for x in ho[ho.P_primary_under_ontology == "Y"].itertuples():
        det, concept, fam, rx, why = FN_DETERMINATIONS[x.eval_id]
        sid = pop.set_index("event_id_v9").loc[x.event_id_v9, "security_id"]
        hist = (pop[(pop.security_id == sid) & pop.headline_or_description.str.contains(rx, regex=True) & pop.headline_or_description.str.strip().ne("")]
                .sort_values(["event_timestamp", "event_id_v9"]) if rx else pop.iloc[0:0])
        first = hist.iloc[0] if len(hist) else None
        initial = first is not None and first.event_id_v9 == x.event_id_v9
        role = ("INITIAL_DISCLOSURE_OF_OMITTED_EVENT" if initial else "UPDATE_OF_OMITTED_EVENT") if det.startswith("QUALIFYING") else det
        in_registry = bool(len(hist) and hist.primary_shock_final.eq("True").any())
        fn_rows.append({"eval_id": x.eval_id, "market": x.market, "ticker": x.ticker, "event_date": x.event_date, "stratum": x.stratum,
                        "title": x.headline_or_description, "determination": det, "ontology_concept": concept, "corrected_family": fam,
                        "underlying_event_key": rx, "underlying_event_disclosures_in_population": len(hist),
                        "underlying_event_first_disclosure_id": first.event_id_v9 if first is not None else "",
                        "underlying_event_first_disclosure_date": first.event_date if first is not None else "",
                        "underlying_event_first_disclosure_title": first.headline_or_description[:160] if first is not None else "",
                        "underlying_event_already_in_frozen_registry": in_registry, "disclosure_role": role,
                        "evidence_tier": evidx.loc[x.eval_id, "evidence_tier"] if x.eval_id in evidx.index else "",
                        "raw_source_found": evidx.loc[x.eval_id, "raw_source_found"] if x.eval_id in evidx.index else "",
                        "raw_url": evidx.loc[x.eval_id, "raw_url"] if x.eval_id in evidx.index else "",
                        "rationale": why, "verification_level": "AI_ASSISTED_SOURCE_TEXT_SUPPORTED_NOT_HUMAN_VERIFIED"})
    fn = pd.DataFrame(fn_rows)
    log(f"FN determinations: {fn.determination.value_counts().to_dict()}; roles: {fn.disclosure_role.value_counts().to_dict()}")

    # 3. weighted estimates
    rng = np.random.default_rng(p11["random_seed"])
    det_map = fn.set_index("eval_id").determination.to_dict()
    role_map = fn.set_index("eval_id").disclosure_role.to_dict()
    defs = {
        "A_original_AI_label_P_eq_Y (as reported earlier)": ho.P_primary_under_ontology.eq("Y"),
        "B_qualifying_rejected_disclosures_after_source_review": ho.eval_id.map(lambda e: det_map.get(e, "")).str.startswith("QUALIFYING") | ho.eval_id.map(lambda e: det_map.get(e, "")).eq("UPDATE_OF_REGISTERED_EVENT"),
        "C_disclosures_of_events_omitted_from_registry": ho.eval_id.map(lambda e: det_map.get(e, "")).str.startswith("QUALIFYING"),
        "D_initial_disclosures_of_omitted_events (approx. omitted distinct events)": ho.eval_id.map(lambda e: role_map.get(e, "")).eq("INITIAL_DISCLOSURE_OF_OMITTED_EVENT"),
        "E_upper_bound_C_plus_human_review_plus_all_U": ho.eval_id.map(lambda e: det_map.get(e, "")).isin(["QUALIFYING", "QUALIFYING_RIGHTS", "REQUIRES_HUMAN_REVIEW"]) | ho.P_primary_under_ontology.eq("U"),
    }
    summ, detail = [], []
    for label, flag in defs.items():
        s, d = stratified_estimate(ho, strata, flag, label, rng)
        summ.append(s); detail.append(d)
    pd.DataFrame(summ).to_csv(OUT / "FALSE_EXCLUSION_WEIGHTED_ESTIMATES.csv", index=False)
    pd.concat(detail).to_csv(OUT / "FALSE_EXCLUSION_STRATA_DETAIL.csv", index=False)
    for s in summ:
        log(f"{s['estimand']}: HT {s['estimate_total_HT']:.1f} SE {s['se_fpc_observed_variance']:.1f} CP-envelope {np.round(s['envelope_sum_of_per_stratum_clopper_pearson_95'], 1)} zero-hit-upper {s['zero_hit_strata_upper_envelope']:.0f} hits {s['sample_hits']}")

    # 4. B6: add source-supported omitted events (their first disclosure is the canonical event)
    prices = price_qc.classify(io.panel(), p11, price_qc.suspension_evidence(io.population()))
    ctx = pl.build_context(p11, prices)
    panel_secs = set(prices.security_id)

    def augmented(ctx, include_review: bool):
        add = []
        keep = fn[fn.determination.str.startswith("QUALIFYING") | (include_review & fn.determination.eq("REQUIRES_HUMAN_REVIEW"))]
        popi = pop.set_index("event_id_v9")
        for x in keep.drop_duplicates("underlying_event_first_disclosure_id").itertuples():
            r0 = popi.loc[x.underlying_event_first_disclosure_id]
            eff = pl.effective_session(r0.market, r0.event_timestamp, r0.timestamp_precision, ctx.calendars[r0.market], p11["timing_cutoffs_local"])
            add.append({"event_id": x.underlying_event_first_disclosure_id, "security_id": r0.security_id, "ticker": r0.ticker, "market": r0.market,
                        "issuer_name": r0.issuer_name, "event_date": r0.event_date, "event_timestamp": r0.event_timestamp,
                        "timestamp_precision": r0.timestamp_precision, "headline": r0.headline_or_description, "source": r0.source,
                        "family": x.corrected_family, "event_sign": "", "effective_session": eff, "frozen_effective_session": "",
                        "frozen_technical_main": r0.security_id in panel_secs, "frozen_rights_event": x.corrected_family == "RIGHTS_OFFERING",
                        "frozen_next_session": "", "frozen_strict_technical": False, "frozen_strict_outcome": False, "qc1_reasons": "",
                        "semantic_status": "ADDED_FALSE_NEGATIVE_" + x.determination, "corrected_family": x.corrected_family,
                        "semantic_reasons": f"FN_ADDITION:{x.eval_id}", "routine_type": "", "instrument": "SHARE", "subject": "ISSUER",
                        "rights_subtype": "", "concepts": x.ontology_concept})
        c2 = pl.Context(pd.concat([ctx.events, pd.DataFrame(add)], ignore_index=True), ctx.prices, ctx.calendars, ctx.session_pos, ctx.params)
        return c2, pd.DataFrame(add)

    ctx6, add6 = augmented(ctx, False)
    ctx6p, add6p = augmented(ctx, True)

    # B5C: evidence-confirmed correction subset - only corrections a reader can verify from the quoted source alone
    # (tier T1 semantic invalidations; C1/C3 duplicate links) plus price corrections confirmed by official/market-wide evidence.
    tiers = evidx[evidx.set == "REGISTRY_107"].evidence_tier.to_dict()
    evC = ctx.events.copy()
    revert_family = evC.semantic_status.eq("WRONG_EVENT_FAMILY") | (evC.semantic_status.isin(["CONFIRMED_INVALID", "INSUFFICIENT_EVIDENCE"])
                                                                     & evC.event_id.map(lambda e: tiers.get(e) != "T1_OBJECTIVE_SOURCE_ATTRIBUTE"))
    evC.loc[revert_family, "corrected_family"] = evC.loc[revert_family, "family"]
    evC.loc[revert_family, "semantic_status"] = "CONFIRMED_VALID_UNCORRECTED_IN_B5C"
    pC = dict(p11, canonical_rules=["C1", "C3"])
    ctxC = pl.Context(evC, ctx.prices, ctx.calendars, ctx.session_pos, pC)
    log(f"B5C: semantic corrections reverted for {int(revert_family.sum())} non-T1 rows; canonical rules C1,C3 only")
    full = pl.CONDITIONS["B5_INTEGRATED_CORRECTED"]
    runs = {"B0_ORIGINAL_FROZEN": pl.run(ctx, pl.CONDITIONS["B0_ORIGINAL_FROZEN"]), "B5_INTEGRATED_CORRECTED": pl.run(ctx, full),
            "B5_STRICT_EXCLUDING_REVIEW": pl.run(ctx, full, include_review=False),
            "B6_B5_PLUS_SOURCE_SUPPORTED_FALSE_NEGATIVES": pl.run(ctx6, full),
            "B6P_B6_PLUS_HUMAN_REVIEW_FALSE_NEGATIVE": pl.run(ctx6p, full),
            "B5C_EVIDENCE_CONFIRMED_CORRECTIONS_ONLY": pl.run(ctxC, full)}
    fn["added_to_B6_as_event_id"] = fn.underlying_event_first_disclosure_id.where(fn.determination.str.startswith("QUALIFYING"), "")
    c6 = runs["B6_B5_PLUS_SOURCE_SUPPORTED_FALSE_NEGATIVES"]["cohort"].set_index("event_id")
    fn["B6_outcome_eligible"] = fn.added_to_B6_as_event_id.map(lambda e: bool(c6.loc[e, "outcome_eligible"]) if e in c6.index else False)
    fn["B6_exclusion_reason"] = fn.added_to_B6_as_event_id.map(lambda e: c6.loc[e, "exclusion_reason"] if e in c6.index else "")
    fn.to_csv(OUT / "FALSE_NEGATIVE_LEDGER.csv", index=False)
    add6p.to_csv(OUT / "B6_ADDED_EVENTS.csv", index=False)

    # B5 -> B6 event-level changes
    o5 = runs["B5_INTEGRATED_CORRECTED"]["outcomes"].set_index("event_id")
    o6 = runs["B6_B5_PLUS_SOURCE_SUPPORTED_FALSE_NEGATIVES"]["outcomes"].set_index("event_id")
    ch = []
    for e in sorted(set(o5.index) | set(o6.index)):
        a, b = (o5.loc[e] if e in o5.index else None), (o6.loc[e] if e in o6.index else None)
        kind = "ADDED_NEW_EVENT" if a is None else "REMOVED" if b is None else (
            "SHORTENED_BY_NEW_BOUNDARY" if b.c_full < a.c_full else "EXTENDED" if b.c_full > a.c_full else "UNCHANGED")
        ch.append({"event_id": e, "ticker": (b if b is not None else a).ticker, "change": kind,
                   "B5_c_full": a.c_full if a is not None else "", "B6_c_full": b.c_full if b is not None else "",
                   "B5_mrl_full": a.mrl_full if a is not None else "", "B6_mrl_full": b.mrl_full if b is not None else "",
                   "B5_duration": a.duration if a is not None else "", "B6_duration": b.duration if b is not None else "",
                   "B5_recovered": a.recovered if a is not None else "", "B6_recovered": b.recovered if b is not None else "",
                   "B5_censor": a.censor if a is not None else "", "B6_censor": b.censor if b is not None else ""})
    pd.DataFrame(ch).to_csv(OUT / "B5_TO_B6_EVENT_CHANGES.csv", index=False)
    log(f"B5->B6 changes: {pd.DataFrame(ch).change.value_counts().to_dict()}")

    # results table incl. B6 (same metric set as BASELINE_VS_CORRECTED_RESULTS)
    base = pd.read_csv(OUT / "BASELINE_VS_CORRECTED_RESULTS.csv")
    metrics = base.metric.unique().tolist()
    rows = []
    for name in ("B5C_EVIDENCE_CONFIRMED_CORRECTIONS_ONLY", "B6_B5_PLUS_SOURCE_SUPPORTED_FALSE_NEGATIVES", "B6P_B6_PLUS_HUMAN_REVIEW_FALSE_NEGATIVE"):
        s, s0 = runs[name]["summary"], runs["B0_ORIGINAL_FROZEN"]["summary"]
        for k in metrics:
            v0, v = float(s0.get(k, np.nan)), float(s.get(k, np.nan))
            pp = k.startswith("km_rec") or k == "relapse_rate" or k.startswith("mrl")
            d = v - v0 if np.isfinite(v) and np.isfinite(v0) else np.nan
            rows.append({"condition": name, "gates_on": "all", "include_review": True, "metric": k, "B0_original": v0, "corrected": v,
                         "absolute_difference": d, "difference_unit": "percentage_points" if pp else "count_or_observations",
                         "absolute_difference_display": d * 100 if pp and np.isfinite(d) else d, "relative_difference": np.nan})
    pd.concat([base, pd.DataFrame(rows)]).to_csv(OUT / "BASELINE_VS_CORRECTED_RESULTS_WITH_B6.csv", index=False)
    runs["B6_B5_PLUS_SOURCE_SUPPORTED_FALSE_NEGATIVES"]["outcomes"].to_csv(OUT / "B6_EVENT_LEVEL_OUTCOMES.csv", index=False)
    runs["B5C_EVIDENCE_CONFIRMED_CORRECTIONS_ONLY"]["outcomes"].to_csv(OUT / "B5C_EVENT_LEVEL_OUTCOMES.csv", index=False)
    runs["B5C_EVIDENCE_CONFIRMED_CORRECTIONS_ONLY"]["cohort"].to_csv(OUT / "B5C_EVENT_TIMELINE.csv", index=False)
    runs["B6_B5_PLUS_SOURCE_SUPPORTED_FALSE_NEGATIVES"]["cohort"].to_csv(OUT / "B6_EVENT_TIMELINE.csv", index=False)

    # 5. survival verification
    kmrows, idrows, durrows = [], [], []
    allruns = dict(runs)
    for name, g in {**pl.CONDITIONS, **pl.ABLATIONS}.items():
        allruns.setdefault(name, pl.run(ctx, g))
    for name, r_ in allruns.items():
        o = r_["outcomes"]
        c = es.km(o.duration, o.recovered)
        for t in c.itertuples():
            kmrows.append({"condition": name, "time": t.time, "n_risk": t.n_risk, "events": t.events, "censored": t.censored, "S": t.S})
        for x in o.itertuples():
            durrows.append({"condition": name, "event_id": x.event_id, "ticker": x.ticker, "duration": x.duration,
                            "status": "RECOVERED" if x.recovered else "CENSORED", "censor_reason": x.censor})
        s = r_["summary"]
        # independent recomputation of the risk set at each time
        chk = all(int((o.duration >= t).sum()) == n for t, n in zip(c.time, c.n_risk))
        idrows.append({"condition": name, "n": s["n"], "recoveries": s["recoveries"], "censored": s["censored"],
                       "t_max": s["km_t_max"], "t_max_type": s["km_t_max_type"], "S_at_t_max": s["km_S_at_t_max"],
                       "n_risk_at_t_max": s["km_n_risk_at_t_max"], "risk_set_exhausted_by": s["km_risk_set_exhausted_by"],
                       "survival_reaches_zero": s["km_survival_reaches_zero"], "risk_at_100": s["risk_100"],
                       "km_rec_60": s["km_rec_60"], "km_rec_60_identifiable": s["km_rec_60_identifiable"],
                       "km_rec_100": s["km_rec_100"], "km_rec_100_identifiable": s["km_rec_100_identifiable"],
                       "km_rec_100_bound_lo": s["km_rec_100_bound_lo"], "km_rec_100_bound_hi": s["km_rec_100_bound_hi"],
                       "km_rec_100_pre_fix_carry_forward": s["km_rec_100_carry_forward_unvalidated"],
                       "rmst100_frozen_support_rule": s["rmst100_frozen_support_rule"], "rmst100_identifiable": s["rmst100_identifiable"],
                       "rmst100": s["rmst100"], "rmst100_bound_lo": s["rmst100_bound_lo"], "rmst100_bound_hi": s["rmst100_bound_hi"],
                       "rmst_to_t_max": s["rmst_to_t_max"], "risk_set_recomputation_matches": chk})
    pd.DataFrame(kmrows).to_csv(OUT / "SURVIVAL_KM_TABLES_ALL_CONDITIONS.csv", index=False)
    pd.DataFrame(durrows).to_csv(OUT / "SURVIVAL_EVENT_DURATIONS_ALL_CONDITIONS.csv", index=False)
    sid = pd.DataFrame(idrows)
    sid.to_csv(OUT / "SURVIVAL_IDENTIFIABILITY_SUMMARY.csv", index=False)
    log(sid[["condition", "n", "t_max", "t_max_type", "S_at_t_max", "risk_set_exhausted_by", "km_rec_100_identifiable", "rmst100_identifiable",
             "rmst100_frozen_support_rule", "risk_set_recomputation_matches"]].to_string(index=False))

    # frozen-release market rows: identifiability check of the published Recovery@100 values
    fz = io.frozen()["frozen_event_outcomes"]
    mk = []
    for m, g in fz.groupby("market"):
        c = es.km(g.observed_duration_full.astype(int), g.recovered_full.map(io.truthy))
        tail = es.tail_diagnostics(c)
        mk.append({"market": m, "n": len(g), **tail, "rec100_identifiable": es.identifiable(c, 100),
                   "published_rec100_carry_forward": 1 - es.s_at(c, 100), "rec100_bound_lo": 1 - tail["S_at_t_max"] if not es.identifiable(c, 100) else 1 - es.s_at(c, 100)})
    pd.DataFrame(mk).to_csv(OUT / "FROZEN_RELEASE_MARKET_ROW_IDENTIFIABILITY.csv", index=False)
    log(pd.DataFrame(mk).to_string(index=False))
    (CO / "logs/closeout_experiments.log").write_text("\n".join(LOG), encoding="utf-8")


if __name__ == "__main__":
    main()
