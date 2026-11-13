"""Reconcile: build FINAL_EVIDENCE_LEDGER.csv and FINAL_CORRECTED_RESULTS.md directly from artifacts, assert cross-artifact
consistency, and verify that every decimal/percentage in the closeout markdown reports exists in the ledger."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

CO = Path(__file__).resolve().parents[1]
OUT = CO / "outputs"
claims, checks = [], []


def pct(x):
    return "NOT_IDENTIFIABLE" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x * 100:.2f}%"


def num(x, d=2):
    return "NOT_IDENTIFIABLE" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.{d}f}"


def claim(cid, section, text, value, artifact, selector, status, basis):
    claims.append({"claim_id": cid, "section": section, "statement": text, "value": value, "artifact": f"outputs/{artifact}",
                   "selector": selector, "status": status, "evidence_basis": basis})


def check(name, ok, detail=""):
    checks.append({"check": name, "passed": bool(ok), "detail": detail})
    if not ok:
        print("CHECK FAILED:", name, detail)


def main():
    res = pd.read_csv(OUT / "BASELINE_VS_CORRECTED_RESULTS_WITH_B6.csv")
    V = res.pivot_table(index="condition", columns="metric", values="corrected", aggfunc="first")
    sid = pd.read_csv(OUT / "SURVIVAL_IDENTIFIABILITY_SUMMARY.csv").set_index("condition")
    fz_mk = pd.read_csv(OUT / "FROZEN_RELEASE_MARKET_ROW_IDENTIFIABILITY.csv").set_index("market")
    fe = pd.read_csv(OUT / "FALSE_EXCLUSION_WEIGHTED_ESTIMATES.csv")
    fn = pd.read_csv(OUT / "FALSE_NEGATIVE_LEDGER.csv", keep_default_na=False)
    det = pd.read_csv(OUT / "QC_DETECTION_EFFECTIVENESS_FINAL.csv")
    abl = pd.read_csv(OUT / "QC_ABLATION_RESULTS.csv").set_index("condition")
    rep = json.loads((OUT / "BASELINE_REPRODUCTION.json").read_text())
    boot = json.loads((OUT / "CLUSTER_BOOTSTRAP_EXPLORATORY.json").read_text())
    ev = pd.read_csv(OUT / "SOURCE_EVIDENCE_INDEX.csv", keep_default_na=False)
    queue = pd.read_csv(OUT / "UNRESOLVED_ADJUDICATION_QUEUE.csv", keep_default_na=False)
    b56 = pd.read_csv(OUT / "B5_TO_B6_EVENT_CHANGES.csv")
    km = pd.read_csv(OUT / "SURVIVAL_KM_TABLES_ALL_CONDITIONS.csv")
    dur = pd.read_csv(OUT / "SURVIVAL_EVENT_DURATIONS_ALL_CONDITIONS.csv")

    # ---------------- consistency checks ----------------
    check("B0 reproduces frozen release (0 mismatches)", rep["ids_equal"] and all(v == 0 for k, v in rep.items() if k.startswith("mismatch")))
    for c, f in (("B5_INTEGRATED_CORRECTED", "CORRECTED_EVENT_LEVEL_OUTCOMES.csv"), ("B6_B5_PLUS_SOURCE_SUPPORTED_FALSE_NEGATIVES", "B6_EVENT_LEVEL_OUTCOMES.csv"),
                 ("B5C_EVIDENCE_CONFIRMED_CORRECTIONS_ONLY", "B5C_EVENT_LEVEL_OUTCOMES.csv")):
        o = pd.read_csv(OUT / f)
        check(f"{c}: N in results equals rows in {f}", int(V.loc[c, "n"]) == len(o), f"{V.loc[c, 'n']} vs {len(o)}")
        check(f"{c}: median MRL recomputed from {f}", np.isclose(V.loc[c, "mrl_full_median"], o.mrl_full.median()))
        check(f"{c}: relapse recomputed from {f}", int(V.loc[c, "relapse_n"]) == int(o.relapse.sum()) and int(V.loc[c, "relapse_den"]) == int(o.relapse_elig.sum()))
    for c in sid.index:
        k = km[km.condition == c]; d = dur[dur.condition == c]
        check(f"{c}: KM risk sets equal independent count", all(int((d.duration >= t).sum()) == n for t, n in zip(k.time, k.n_risk)))
        check(f"{c}: t_max equals max duration", np.isclose(sid.loc[c, "t_max"], d.duration.max()))
        last = d[d.duration == d.duration.max()]
        typ = "CENSORING" if (last.status == "CENSORED").all() else "EVENT" if (last.status == "RECOVERED").all() else "EVENT_AND_CENSORING"
        check(f"{c}: t_max type from durations", sid.loc[c, "t_max_type"] == typ, f"{sid.loc[c, 't_max_type']} vs {typ}")
        ident = bool(sid.loc[c, "t_max"] >= 100 or sid.loc[c, "S_at_t_max"] == 0)
        check(f"{c}: RMST100 identifiability rule", bool(sid.loc[c, "rmst100_identifiable"]) == ident)
    check("FN ledger has the 14 held-out Y records", len(fn) == 14)
    check("B5->B6: 5 added + 1 shortened", (b56.change == "ADDED_NEW_EVENT").sum() == 5 and (b56.change == "SHORTENED_BY_NEW_BOUNDARY").sum() == 1)
    a = fe.set_index("estimand")
    check("Weighted estimate A reproduces the earlier ~590", np.isclose(a.iloc[0]["estimate_total_HT"], 589.65))

    # ---------------- claims ----------------
    conds = [("B0_ORIGINAL_FROZEN", "CONFIRMED_REPRODUCED", "Event-level reproduction of frozen release"),
             ("B3_PRICE_VALIDITY_CORRECTED", "CONFIRMED_INDEPENDENT_EVIDENCE", "Price corrections confirmed by official disclosures / market-wide pattern"),
             ("B5C_EVIDENCE_CONFIRMED_CORRECTIONS_ONLY", "CONFIRMED_SOURCE_VERIFIABLE_NOT_HUMAN", "Only T1 objective-source corrections + confirmed price corrections"),
             ("B5_INTEGRATED_CORRECTED", "PROVISIONAL_AI_JUDGMENT", "Includes T2/T3 AI judgments (family corrections, C2/C5/C6 links)"),
             ("B5_STRICT_EXCLUDING_REVIEW", "PROVISIONAL_AI_JUDGMENT", "B5 minus review-status events"),
             ("B6_B5_PLUS_SOURCE_SUPPORTED_FALSE_NEGATIVES", "PROVISIONAL_AI_JUDGMENT_INCOMPLETE_SAMPLE", "Adds only sampled FN events; unsampled omissions remain"),
             ("B6P_B6_PLUS_HUMAN_REVIEW_FALSE_NEGATIVE", "PROVISIONAL_SENSITIVITY", "Adds the human-review FN")]
    for c, st, basis in conds:
        s = V.loc[c]
        claim(f"{c}.n", "results", f"{c} outcome events", str(int(s.n)), "BASELINE_VS_CORRECTED_RESULTS_WITH_B6.csv", f"condition={c},metric=n", st, basis)
        claim(f"{c}.securities", "results", f"{c} securities", str(int(s.securities)), "BASELINE_VS_CORRECTED_RESULTS_WITH_B6.csv", "metric=securities", st, basis)
        for h in (20, 60, 100):
            claim(f"{c}.rec{h}", "results", f"{c} KM Recovery@{h}", pct(s[f"km_rec_{h}"]), "BASELINE_VS_CORRECTED_RESULTS_WITH_B6.csv", f"metric=km_rec_{h}", st, basis)
        if np.isnan(s.km_rec_100):
            claim(f"{c}.rec100_bounds", "survival", f"{c} Recovery@100 identified bounds", f"[{pct(s.km_rec_100_bound_lo)}, {pct(s.km_rec_100_bound_hi)}]",
                  "BASELINE_VS_CORRECTED_RESULTS_WITH_B6.csv", "metric=km_rec_100_bound_lo/hi", st, "S(t) unidentified after last censoring at t_max")
        else:
            claim(f"{c}.rec100_ci", "results", f"{c} Recovery@100 pointwise 95% CI", f"[{pct(s.km_rec_100_ci_lo)}, {pct(s.km_rec_100_ci_hi)}]",
                  "BASELINE_VS_CORRECTED_RESULTS_WITH_B6.csv", "metric=km_rec_100_ci_lo/hi", st, "Greenwood log-log, independence assumed")
        claim(f"{c}.rec60_ci", "results", f"{c} Recovery@60 pointwise 95% CI", f"[{pct(s.km_rec_60_ci_lo)}, {pct(s.km_rec_60_ci_hi)}]",
              "BASELINE_VS_CORRECTED_RESULTS_WITH_B6.csv", "metric=km_rec_60_ci_lo/hi", st, "Greenwood log-log, independence assumed")
        claim(f"{c}.mrl", "results", f"{c} median full MRL", pct(s.mrl_full_median), "BASELINE_VS_CORRECTED_RESULTS_WITH_B6.csv", "metric=mrl_full_median", st, basis)
        claim(f"{c}.rmst100", "survival", f"{c} RMST100", num(s.rmst100), "BASELINE_VS_CORRECTED_RESULTS_WITH_B6.csv", "metric=rmst100", st, basis)
        if np.isnan(s.rmst100):
            claim(f"{c}.rmst100_bounds", "survival", f"{c} RMST100 bounds", f"[{num(s.rmst100_bound_lo)}, {num(s.rmst100_bound_hi)}]",
                  "BASELINE_VS_CORRECTED_RESULTS_WITH_B6.csv", "metric=rmst100_bound_lo/hi", st, "lower: S=0 after t_max; upper: S constant at S(t_max) to 100")
        claim(f"{c}.relapse", "results", f"{c} relapse", f"{int(s.relapse_n)}/{int(s.relapse_den)} ({pct(s.relapse_n / s.relapse_den)})",
              "BASELINE_VS_CORRECTED_RESULTS_WITH_B6.csv", "metric=relapse_n/den", st, basis)
        claim(f"{c}.tmax", "survival", f"{c} last observed time and S there", f"t_max={int(s.km_t_max)}, S={pct(s.km_S_at_t_max)}",
              "SURVIVAL_IDENTIFIABILITY_SUMMARY.csv", f"condition={c}", "CONFIRMED_DETERMINISTIC", "KM table")
    for m in fz_mk.index:
        r = fz_mk.loc[m]
        claim(f"FROZEN.market.{m}.rec100", "survival", f"Frozen release {m} Recovery@100 identifiable?", f"{bool(r.rec100_identifiable)} (published {pct(r.published_rec100_carry_forward)})",
              "FROZEN_RELEASE_MARKET_ROW_IDENTIFIABILITY.csv", f"market={m}", "CONFIRMED_DETERMINISTIC", f"t_max={r.t_max:.0f}, S(t_max)={r.S_at_t_max:.4f}")
    for r in fe.itertuples():
        claim(f"FE.{r.estimand[:1]}", "false_exclusion", r.estimand, f"HT {r.estimate_total_HT:.1f}; SE {r.se_fpc_observed_variance:.1f}; normal95 {r.ci95_normal}; "
              f"CP-envelope {r.envelope_sum_of_per_stratum_clopper_pearson_95}; zero-hit strata {r.zero_hit_strata} (N={r.zero_hit_population})",
              "FALSE_EXCLUSION_WEIGHTED_ESTIMATES.csv", f"estimand={r.estimand}", "PROVISIONAL_AI_LABELS", "Stratified HT estimator with FPC; labels AI-assisted")
    for r in fn.itertuples():
        claim(f"FN.{r.eval_id}", "false_negatives", f"{r.ticker} {r.event_date}", f"{r.determination}; {r.disclosure_role}; B6 eligible={r.B6_outcome_eligible}",
              "FALSE_NEGATIVE_LEDGER.csv", f"eval_id={r.eval_id}", "PROVISIONAL_AI_SOURCE_TEXT_SUPPORTED", r.rationale)
    for r in det.itertuples():
        claim(f"QC.{r.Index}", "detection", f"{r.gate} [{r.evaluation_set}]", f"TP {r.TP} FP {r.FP} FN {r.FN} TN {r.TN}; precision {r.precision} {r.precision_ci95}; recall {r.recall} {r.recall_ci95}",
              "QC_DETECTION_EFFECTIVENESS_FINAL.csv", f"row={r.Index}", r.result_status, r.evidence_standard)
    for c in abl.index:
        r = abl.loc[c]
        claim(f"ABL.{c}", "ablation", c, f"N {r.outcome_n}; defects inv/dup/rights/stale {r.defect_invalid_semantic_in_cohort}/{r.defect_duplicate_or_update_in_cohort}/"
              f"{r.defect_rights_misfamily_in_cohort}/{r.defect_stale_reference_in_cohort}; R@20 {pct(r.km_rec_20)}; R@100 {pct(r.km_rec_100)}; MRL {pct(r.mrl_full_median)}",
              "QC_ABLATION_RESULTS.csv", f"condition={c}", "PROVISIONAL_AI_REFERENCE_FOR_DEFECT_COUNTS", "Defects counted against AI reference labels")
    for k, v in boot.items():
        claim(f"BOOT.{k}", "uncertainty", f"{k} security-cluster bootstrap (exploratory)", f"Rec@{int(v['horizon'])} {[round(x * 100, 2) for x in v['rec_ci']]}; "
              f"MRL median {[round(x * 100, 2) for x in v['mrl_median_ci']]}; draws not identified {v['rec_draws_not_identified']}",
              "CLUSTER_BOOTSTRAP_EXPLORATORY.json", k, "EXPLORATORY", "2000 resamples of securities, seed 20261101")
    tiers = ev.groupby(["set", "evidence_tier"]).size()
    for (s_, t_), n in tiers.items():
        claim(f"TIER.{s_}.{t_}", "evidence", f"{s_} judgments at {t_}", str(n), "SOURCE_EVIDENCE_INDEX.csv", f"set={s_},tier={t_}", "CONFIRMED_DETERMINISTIC", "Tier rules in build_evidence_index.py")
    claim("PLAN.cp_upper_0_of_60", "planning", "One-sided 97.5% Clopper-Pearson upper limit for 0 hits in n=60 (per-stratum planning value)",
          f"{1 - 0.025 ** (1 / 60):.3f}", "computed in reconcile.py", "1-0.025^(1/60)", "CONFIRMED_DETERMINISTIC", "Exact binomial bound")
    claim("QUEUE.total", "evidence", "Unresolved adjudication queue rows", str(len(queue)), "UNRESOLVED_ADJUDICATION_QUEUE.csv", "rows", "CONFIRMED_DETERMINISTIC", "")
    led = pd.DataFrame(claims)
    led.to_csv(CO / "FINAL_EVIDENCE_LEDGER.csv", index=False)
    pd.DataFrame(checks).to_csv(CO / "logs/RECONCILIATION_CHECKS.csv", index=False)

    # ---------------- generated results document ----------------
    L = ["# Final Corrected Numerical Results (generated by scripts/reconcile.py from outputs/*.csv; do not edit by hand)", "",
         "Status key: CONFIRMED_REPRODUCED / CONFIRMED_INDEPENDENT_EVIDENCE / CONFIRMED_SOURCE_VERIFIABLE_NOT_HUMAN are not human-validated "
         "semantic results; PROVISIONAL_* depend on AI judgments. KM intervals are pointwise Greenwood log-log assuming independent paths.", "",
         "| Condition | Status | N | Securities | Rec@20 | Rec@60 [95% CI] | Rec@100 | Median MRL | RMST100 | Relapse | t_max, S(t_max) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for c, st, _ in conds:
        s = V.loc[c]
        r100 = pct(s.km_rec_100) if not np.isnan(s.km_rec_100) else f"not identifiable; bounds [{pct(s.km_rec_100_bound_lo)}, {pct(s.km_rec_100_bound_hi)}]"
        rm = num(s.rmst100) if not np.isnan(s.rmst100) else f"not identifiable; bounds [{num(s.rmst100_bound_lo)}, {num(s.rmst100_bound_hi)}]"
        L.append(f"| {c} | {st} | {int(s.n)} | {int(s.securities)} | {pct(s.km_rec_20)} | {pct(s.km_rec_60)} [{pct(s.km_rec_60_ci_lo)}, {pct(s.km_rec_60_ci_hi)}] | "
                 f"{r100} | {pct(s.mrl_full_median)} | {rm} | {int(s.relapse_n)}/{int(s.relapse_den)} ({pct(s.relapse_n / s.relapse_den)}) | {int(s.km_t_max)}, {pct(s.km_S_at_t_max)} |")
    L += ["", "## Survival identifiability (all conditions)", "", "| Condition | N | t_max | type | S(t_max) | exhausted by | Rec@100 identified | RMST100 identified | frozen support rule |", "|---|---|---|---|---|---|---|---|---|"]
    for c, r in sid.iterrows():
        L.append(f"| {c} | {r.n} | {r.t_max:.0f} | {r.t_max_type} | {pct(r.S_at_t_max)} | {r.risk_set_exhausted_by} | {r.km_rec_100_identifiable} | {r.rmst100_identifiable} | {r.rmst100_frozen_support_rule} |")
    L += ["", "## Frozen release market rows (published Recovery@100)", "", "| Market | N | t_max | S(t_max) | identified | published value |", "|---|---|---|---|---|---|"]
    for m, r in fz_mk.iterrows():
        L.append(f"| {m} | {r.n} | {r.t_max:.0f} | {pct(r.S_at_t_max)} | {r.rec100_identifiable} | {pct(r.published_rec100_carry_forward)} |")
    L += ["", "## False-exclusion estimates (stratified Horvitz-Thompson with FPC)", "", "| Estimand | HT estimate | SE (observed-variance) | normal 95% | per-stratum Clopper-Pearson envelope | zero-hit strata (N) | sample hits |", "|---|---|---|---|---|---|---|"]
    for r in fe.itertuples():
        e_ = json.loads(r.envelope_sum_of_per_stratum_clopper_pearson_95)
        n_ = json.loads(r.ci95_normal)
        L.append(f"| {r.estimand} | {r.estimate_total_HT:.1f} | {r.se_fpc_observed_variance:.1f} | [{n_[0]:.1f}, {n_[1]:.1f}] | [{e_[0]:.1f}, {e_[1]:.1f}] | {r.zero_hit_strata} ({r.zero_hit_population}) | {r.sample_hits}/{r.sample_n} |")
    st_ = pd.read_csv(OUT / "FALSE_EXCLUSION_STRATA_DETAIL.csv")
    st_ = st_[st_.estimand == st_.estimand.unique()[1]]
    L += ["", f"Strata detail for estimand '{st_.estimand.iat[0]}':", "", "| Market | Stratum | N_h | n_h | weight N_h/n_h | y_h | p_h (Wilson 95%) | N_h p_h | CP 95% |", "|---|---|---|---|---|---|---|---|---|"]
    for r in st_.itertuples():
        L.append(f"| {r.market} | {r.stratum} | {r.N_h} | {r.n_h} | {r.weight_N_over_n:.2f} | {r.y_h} | {r.p_h:.3f} {r.p_h_wilson95} | {r.contribution_N_p:.1f} | [{r.cp95_lo:.3f}, {r.cp95_hi:.3f}] |")
    (CO / "FINAL_CORRECTED_RESULTS.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    # ---------------- verify numbers in closeout reports ----------------
    vals = " ".join(led.value.astype(str)) + " " + " ".join(L)
    allowed = set(re.findall(r"-?\d+\.\d+%?", vals))
    bad = []
    for md in CO.glob("FINAL_*.md"):
        if md.name == "FINAL_CORRECTED_RESULTS.md":
            continue
        for tok in re.findall(r"(?<![\w.])-?\d+\.\d+%?", md.read_text(encoding="utf-8")):
            t = tok.replace("−", "-")
            if t not in allowed and t.lstrip("-") not in allowed and ("-" + t) not in allowed and not re.fullmatch(r"\d\.\d(\.\d)?", t):
                bad.append((md.name, tok))
    pd.DataFrame(bad, columns=["file", "number_not_in_ledger"]).to_csv(CO / "logs/REPORT_NUMBER_VERIFICATION.csv", index=False)
    print(f"claims {len(led)}; checks {len(checks)} failed {sum(not c['passed'] for c in checks)}; report numbers not in ledger: {len(bad)}")
    for b in bad[:40]:
        print("  ", b)


if __name__ == "__main__":
    main()
