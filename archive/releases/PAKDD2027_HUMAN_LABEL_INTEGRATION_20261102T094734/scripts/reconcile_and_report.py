"""Independent artifact reconciliation and data-generated scientific audit reports, v1.0.0."""
from __future__ import annotations
import json
import re
import sys
import xml.etree.ElementTree as ET
from decimal import Decimal
from pathlib import Path

sys.dont_write_bytecode = True
from human_core import *
sys.path.insert(0, str(ROOT / ("vendor313" if sys.version_info[:2] == (3, 13) else "vendor")))
sys.path.insert(0, str(ROOT / "historical_source"))
from vdq import io, registry_qc as rq

checks = []


def check(name, passed, detail=""):
    checks.append({"check": name, "passed": bool(passed), "detail": str(detail)})


def pct(v):
    return "NOT_IDENTIFIABLE" if pd.isna(v) else f"{100 * v:.2f}%"


def fmt(v):
    return "NOT_IDENTIFIABLE" if pd.isna(v) else f"{v:.2f}"


def md(df):
    def val(x):
        if isinstance(x, float):
            return "NOT_ESTIMABLE" if np.isnan(x) else f"{x:.6g}"
        return str(x).replace("|", "/").replace("\n", " ")
    return "| " + " | ".join(df.columns) + " |\n|" + "|".join(["---"] * len(df.columns)) + "|\n" + "\n".join("| " + " | ".join(val(x) for x in row) + " |" for row in df.itertuples(index=False, name=None))


def write(name, content):
    (ROOT / name).write_text(content + "\n", encoding="utf-8")


def independent_checks():
    z = read(ROOT / "HUMAN_AI_LABEL_COMPARISON.csv")
    c = pd.read_csv(ROOT / "HUMAN_INFORMED_EVENT_REGISTRY.csv", keep_default_na=False)
    o = pd.read_csv(ROOT / "HUMAN_INFORMED_EVENT_LEVEL_OUTCOMES.csv")
    s = pd.read_csv(ROOT / "FINAL_HUMAN_REFERENCED_RESULTS.csv").set_index("condition")
    km = pd.read_csv(ROOT / "HUMAN_CORRECTED_KM_CURVES.csv")
    for f in ["HISTORICAL_CURRENT_STATE_LOCK.csv", "INPUT_SOURCE_HASHES.csv"]:
        for r in read(ROOT / "evidence" / f).itertuples():
            check("unchanged:" + r.path, sha(Path(r.path)) == r.sha256)
    check("packet rows unique", z.packet_id.is_unique)
    check("UNSURE never converted", z[z[q(1)].eq("UNSURE")].supported_label.eq("UNSURE").all())
    check("all final adjudication blank", z.adjudicator_final_label.eq("").all())
    check("registry no condition-event expansion", not c.duplicated(["condition", "event_id"]).any())
    frozen = io.frozen()["frozen_event_outcomes"].set_index("event_id")
    b0 = o[o.condition.eq("B0_ORIGINAL_FROZEN")].set_index("event_id")
    check("B0 exact frozen event identities", set(b0.index) == set(frozen.index))
    rounding = []
    for a, b in {"mrl_full": "maximum_reference_relative_loss_full", "duration": "observed_duration_full",
                 "c_full": "c_i_full", "t_bottom": "time_to_first_bottom_valid_observation", "reference_price": "reference_price"}.items():
        passed = []
        for eid, value in b0[a].items():
            original = frozen.at[eid, b]
            half_unit = .5 * 10. ** Decimal(original).as_tuple().exponent
            error = abs(value - float(original))
            # The frozen CSV serializes approximately ten significant digits.
            # Compare within its actual recorded resolution, not invented precision.
            ok = error <= half_unit + 4 * abs(np.spacing(float(original)))
            rounding.append({"event_id": eid, "metric": a, "frozen_serialized_string": original,
                             "recomputed_full_precision": value, "absolute_difference": error,
                             "half_last_recorded_decimal_unit": half_unit, "within_recorded_precision": ok})
            passed.append(ok)
        check("B0 frozen at recorded decimal precision:" + a, all(passed))
    save(pd.DataFrame(rounding), "evidence/BASELINE_SERIALIZATION_RECONCILIATION.csv")
    old = pd.read_csv(CLOSE / "outputs/BASELINE_VS_CORRECTED_RESULTS_WITH_B6.csv")
    for cond in ["B0_ORIGINAL_FROZEN", "B3_PRICE_VALIDITY_CORRECTED", "B5C_EVIDENCE_CONFIRMED_CORRECTIONS_ONLY", "B5_INTEGRATED_CORRECTED", "B6_B5_PLUS_SOURCE_SUPPORTED_FALSE_NEGATIVES"]:
        for r in old[old.condition.eq(cond)].itertuples():
            if r.metric in s.columns:
                try:
                    av, bv = float(r.corrected), float(s.loc[cond, r.metric])
                except (ValueError, TypeError):
                    continue
                check(cond + ":historical summary:" + r.metric, np.isclose(av, bv, equal_nan=True, atol=1e-11, rtol=1e-11))
    for cond, ss in s.iterrows():
        g = o[o.condition.eq(cond)]
        cc = c[c.condition.eq(cond)]
        curve = km[km.condition.eq(cond)].sort_values("time")
        check(cond + ":N", len(g) == ss.n == int(cc.outcome_eligible.sum()))
        check(cond + ":MRL median", np.isclose(ss.mrl_full_median, g.mrl_full.median()))
        check(cond + ":relapse denominator", ss.relapse_den == int(g.relapse_elig.sum()))
        check(cond + ":relapse numerator", ss.relapse_n == int(g.relapse.sum()))
        surv, area, previous = 1., 0., 0.
        for r in curve.itertuples():
            risk = int(g.duration.ge(r.time).sum())
            events = int((g.duration.eq(r.time) & g.recovered).sum())
            cens = int((g.duration.eq(r.time) & ~g.recovered).sum())
            check(cond + f":risk/events/censors@{r.time}", (risk, events, cens) == (r.n_risk, r.events, r.censored))
            if previous < 100:
                area += surv * (min(r.time, 100) - previous)
            surv *= 1 - events / risk
            check(cond + f":KM@{r.time}", np.isclose(surv, r.S, atol=1e-14))
            previous = r.time
        last = float(g.duration.max())
        ok = last >= 100 or surv == 0.
        if last < 100 and ok:
            area += (100 - last) * surv
        check(cond + ":Recovery100 identified", bool(ss.km_rec_100_identifiable) == ok)
        check(cond + ":RMST100 identified", bool(ss.rmst100_identifiable) == ok)
        check(cond + ":RMST independent integration", np.isclose(ss.rmst100, area, atol=1e-11) if ok else pd.isna(ss.rmst100))
        if not ok:
            check(cond + ":no unsupported carry-forward", pd.isna(ss.km_rec_100))
            check(cond + ":RMST upper-lower bound", np.isclose(ss.rmst100_bound_hi - ss.rmst100_bound_lo, surv * (100 - last)))
        for h in (20, 40, 60, 100):
            okh = last >= h or surv == 0.
            if okh:
                val = 1.
                for r in curve[curve.time.le(h)].itertuples():
                    val *= 1 - r.events / r.n_risk
                check(cond + f":Recovery@{h}", np.isclose(ss[f"km_rec_{h}"], 1 - val))
            else:
                check(cond + f":Recovery@{h} unavailable", pd.isna(ss[f"km_rec_{h}"]))
    # Reconstruct the original random sample from the unchanged population and design.
    pop = io.population()
    rej = pop[pop.primary_shock_final.ne("True")].copy()
    def strat(h):
        d = rq.semantic_decision(h, "")
        return "R+" if d.routine_type else "C+" if d.concepts else "C-"
    rej["stratum"] = rej.headline_or_description.map(strat)
    actual_counts = rej.groupby(["market", "stratum"]).size()
    strata = pd.read_csv(HIST / "evidence/HELDOUT_STRATA.csv")
    for r in strata.itertuples():
        check(f"stratum population:{r.market}:{r.stratum}", actual_counts.loc[(r.market, r.stratum)] == r.population_n)
    rng, parts = np.random.default_rng(20261101), []
    for (market, stratum), g in rej.groupby(["market", "stratum"]):
        n = {"R+": 12, "C+": 20, "C-": 12}[stratum]
        parts.append(g.iloc[np.sort(rng.choice(len(g), size=min(n, len(g)), replace=False))])
    reproduced = pd.concat(parts).sample(frac=1, random_state=20261101).reset_index(drop=True)
    key = read(HIST / "evidence/HELDOUT_SAMPLE_KEY.csv")
    check("exact probability sample identities/order reproduced", reproduced.event_id_v9.tolist() == key.event_id_v9.tolist())
    check("sample record ids unique", key.event_id_v9.is_unique)
    ht = pd.read_csv(ROOT / "HUMAN_WEIGHTED_FALSE_EXCLUSION_ESTIMATES.csv")
    det = pd.read_csv(ROOT / "evidence/HUMAN_FALSE_EXCLUSION_STRATA_DETAIL.csv")
    for r in ht.itertuples():
        dd = det[det.estimand.eq(r.estimand)]
        check(r.estimand + ":HT", np.isclose(r.HT_scenario_total, (dd.N_h * dd.scenario_hits / dd.n_h).sum()))
        variance = ((dd.N_h ** 2) * (1 - dd.n_h / dd.N_h) * (dd.scenario_hits / dd.n_h) * (1 - dd.scenario_hits / dd.n_h) / (dd.n_h - 1)).sum()
        check(r.estimand + ":FPC variance", np.isclose(r.variance_fpc_observed, variance))
        check(r.estimand + ":all 12 strata retained", len(dd) == len(strata))
        check(r.estimand + ":zero hit upper positive", dd.loc[dd.scenario_hits.eq(0), "simultaneous_hypergeom95_total_hi"].gt(0).all())
    matrices = pd.read_csv(ROOT / "QC_CONFUSION_MATRICES.csv")
    check("QC denominator sum", (matrices.TP + matrices.FP + matrices.FN + matrices.TN == matrices.decisive_n).all())
    check("QC abstention coverage sum", (matrices.decisive_n + matrices.abstention_n == matrices.total_records).all())
    flags = pd.read_parquet(ROOT / "outputs/RECOMPUTED_PRICE_PANEL_WITH_VALIDITY.parquet")
    oldflags = pd.read_parquet(CLOSE / "outputs/CORRECTED_PRICE_VALIDITY_FLAGS.parquet")
    fidx = ["security_id", "date"]
    a, b = flags.set_index(fidx).sort_index(), oldflags.set_index(fidx).sort_index()
    check("price validity classifications reproduced independently of human semantics", a.index.equals(b.index) and a.validity_class.equals(b.validity_class))
    # Reopen and reconstruct every base human path, without using path_outcome().
    for cond in s.index[s.index.str.startswith("H") & ~s.index.str.contains("WITHOUT")]:
        cc = c[c.condition.eq(cond)].set_index("event_id")
        for r in o[o.condition.eq(cond)].itertuples():
            e = cc.loc[r.event_id]
            series = flags[flags.security_id.eq(r.security_id) & flags.clock_eligible]
            reference = series[series.date.lt(pd.Timestamp(e.effective_session))].iloc[-1]
            path = series[series.date.gt(pd.Timestamp(e.effective_session)) & series.date.le(pd.Timestamp(r.last_date))]
            rel = path.analysis_close.to_numpy(float) / reference.analysis_close - 1
            hit = np.flatnonzero(rel >= 0)
            check(cond + ":path:" + r.event_id, len(rel) == r.c_full and np.isclose(rel.min(), r.mrl_full) and
                  int(rel.argmin()) + 1 == r.t_bottom and int(hit[0] + 1 if len(hit) else len(rel)) == r.duration and
                  pd.Timestamp(r.reference_date) == reference.date)
    tree = ET.parse(ROOT / "logs/pytest_junit.xml")
    suites = tree.findall(".//testsuite")
    test_n = sum(int(x.attrib["tests"]) for x in suites)
    failures = sum(int(x.attrib.get("failures", 0)) + int(x.attrib.get("errors", 0)) for x in suites)
    check("executed pytest suite has no failures/errors", test_n >= 19 and failures == 0, f"{test_n} tests, {failures} failed/error")
    out = pd.DataFrame(checks)
    save(out, "logs/INDEPENDENT_RECONCILIATION_CHECKS.csv")
    if not out.passed.all():
        print(out[~out.passed].to_string(index=False))
        raise AssertionError("Independent reconciliation failed")
    return z, c, o, s, ht, test_n, len(out)


def reports(z, c, o, s, ht, tests, nchecks):
    agreement = pd.read_csv(ROOT / "REVIEWER_AGREEMENT_RESULTS.csv")
    metric = pd.read_csv(ROOT / "HUMAN_REFERENCED_QC_METRICS.csv", keep_default_na=False)
    matrices = pd.read_csv(ROOT / "QC_CONFUSION_MATRICES.csv")
    edge = pd.read_csv(ROOT / "evidence/HUMAN_DUPLICATE_LINK_AUDIT.csv")
    discrepancies = read(ROOT / "evidence/PACKET_IDENTITY_DISCREPANCIES.csv")
    states = z.human_evidence_status.value_counts().rename_axis("classification").rename("packet_rows").reset_index()
    distributions = z.groupby(["set", "human_consensus", "supported_label"]).size().rename("packet_rows").reset_index()
    family = pd.read_csv(ROOT / "outputs/EVENT_FAMILY_DISTRIBUTIONS.csv")
    core = ["B0_ORIGINAL_FROZEN", "B3_PRICE_VALIDITY_CORRECTED", "B5C_EVIDENCE_CONFIRMED_CORRECTIONS_ONLY", "B5_INTEGRATED_CORRECTED",
            "B6_B5_PLUS_SOURCE_SUPPORTED_FALSE_NEGATIVES", "H1_HUMAN_DECISIVE_CORRECTIONS", "H2_HUMAN_CONSERVATIVE"]
    core += list(s.index[s.index.str.startswith("H3")])
    table = []
    for name in core:
        r = s.loc[name]
        table.append({"condition": name, "N": int(r.n), "securities": int(r.securities), "Recovery20": pct(r.km_rec_20),
                      "Recovery60": pct(r.km_rec_60), "Recovery100": pct(r.km_rec_100), "median_MRL": pct(r.mrl_full_median),
                      "RMST100": fmt(r.rmst100), "relapse": f"{int(r.relapse_n)}/{int(r.relapse_den)}", "next_censor": int(r.censored_next_shock),
                      "admin_censor": int(r.censored_admin)})
    validation = f"""# Completed human workbook validation

Input: `{CFG['original_workbook']}`; immutable copy: `inputs/label.xlsx`.
SHA-256: `{sha(ROOT / 'inputs/label.xlsx')}`.

The actual workbook contains {len(z)} packet rows. All {int(z.priority.eq('P1_REQUIRED').sum())} P1 rows have both reviewers' Q1-Q6 responses; `NONE` is a completed Q5 response. Every source/identity field matches the original blinded packet by packet_id ({len(discrepancies)} discrepancies). Identifiers are unique, no rows are missing, all categories are permitted, both families sheets match the frozen list, and all links resolve without self/cross-security links. Q6 strings were checked against actual workbook cells and preserved exactly. Per-cell data types, values, formats, every sheet and validation rule are in `evidence/WORKBOOK_*.csv`. The completed workbook has no Q2 dropdown validation object; actual Q2 values were nevertheless validated explicitly against the families sheet.

Q1: {int(z.human_consensus.eq('YES').sum())} YES / {int(z.human_consensus.eq('NO').sum())} NO / {int(z.human_consensus.eq('UNSURE').sum())} UNSURE. Both reviewers' Q1-Q6 strings are identical. Observed Q1-Q5 agreement is 100%; Q1-Q4 Cohen kappa is 1.00 (nondegenerate marginal distributions). Q1 category-specific YES/NO/UNSURE agreement is 1.00 for each class; see exact counts and matrices in `REVIEWER_AGREEMENT_RESULTS.csv` and `evidence/REVIEWER_CONFUSION_MATRICES.csv`. Q5 exact and structurally normalized agreement are 100%; no reviewer-disagreement identity exists. No kappa was computed on Q6.

Reviewer independence is USER_ATTESTED: the user confirms two different people worked independently. Workbook metadata and exact textual agreement do not independently establish the review procedure, language competence, blinding or access to evidence. Agreement is not source-validity accuracy. Class imbalance is severe and {int(z.human_consensus.eq('UNSURE').sum())}/{len(z)} labels abstain.

All {len(z)} final adjudicator labels and notes are empty. Consensus is stored separately from AI labels, source screening and final adjudication. No third reviewer was manufactured. The sealed key was joined only after validation and is absent from reviewer-only outputs.

{md(distributions)}

{md(states)}

Q5 has {len(edge)} directed links; {int(edge.source_supported_link.sum())} are supported as record identities or matching source titles/named keys, and {int((~edge.source_supported_link).sum())} require event-identity adjudication. Reciprocal/transitive links are allowed in an undirected same-event relation; they are not logically contradictory by themselves. Packet aliases of one population record are collapsed before event reconstruction and do not establish earlier/later disclosures. Structural graph validity is not canonical-event accuracy.
"""
    write("HUMAN_LABEL_VALIDATION_REPORT.md", validation)
    # Prioritization uses exposure to paths, not the magnitude or favorability of an outcome.
    queue = read(ROOT / "HUMAN_ADJUDICATION_REQUIRED.csv")
    h1 = c[c.condition.eq("H1_HUMAN_DECISIVE_CORRECTIONS")]
    h3 = c[c.condition.eq("H3_HUMAN_UNCERTAINTY_SENSITIVITY_ALL_POSSIBLE")]
    live = set(h1.loc[h1.outcome_eligible, "event_id"])
    boundary = set(h1.boundary_event_id) - {""}
    possible = set(h3.loc[h3.outcome_eligible, "event_id"])
    queue["affects_current_H1_outcome"] = queue.event_id.isin(live)
    queue["defines_current_H1_boundary"] = queue.event_id.isin(boundary)
    queue["possible_H3_outcome_event"] = queue.event_id.isin(possible)
    queue["priority_rank"] = np.select([queue.event_id.isin(live | boundary), queue.event_id.isin(possible)], [1, 2], default=3)
    save(queue.sort_values(["priority_rank", "market", "ticker", "date"]), "HUMAN_ADJUDICATION_REQUIRED.csv")
    conflict = ["# Human/source/ontology conflict audit", "",
                "Every row below retains the reviewers' actual label and note. Opening a local exchange metadata capture does not open the attached PDF. Document-reading assertions in reviewer notes are retained as supplied, not independently authenticated. The machine evidence screen flags a dependency; it is not final human adjudication.", "",
                "Frozen policy permits an unambiguous authoritative title/metadata, forbids generic categories as sufficient, and has no numerical materiality threshold for regulatory penalties, capital reductions, or an adverse-direction requirement. Material litigation, major acquisitions and major contracts explicitly require the corresponding concepts. Initial disclosures and updates remain separate roles; a NO meaning follow-up does not imply the underlying event never occurred.", ""]
    # Reporting scope only: these names are explicitly requested by the user.
    case_groups = [("WSKT PKPU", ["WSKT"]), ("ADVANC court", ["ADVANC"]), ("SCCC tender", ["SCCC"]),
                   ("HCM sanctions", ["HCM"]), ("NVL litigation", ["NVL"]), ("REE customs", ["REE"]),
                   ("EA and SHB rights", ["EA", "SHB"]), ("PGAS contract", ["PGAS"]), ("MISC materiality", ["3816"]),
                   ("Affirmative-label instrument and source issues", ["GULF", "BCP", "EXCL", "5235SS"])]
    prevfn = read(CLOSE / "outputs/FALSE_NEGATIVE_LEDGER.csv").set_index("eval_id")
    for title, tickers in case_groups:
        g = z[z.ticker.isin(tickers) & (z.set.ne("REGISTRY_107") | z.human_consensus.eq("YES"))]
        conflict += [f"## {title}", ""]
        for r in g.to_dict("records"):
            old = prevfn.loc[r["record_id"], "determination"] if r["record_id"] in prevfn.index else r["ai_label"]
            conflict += [f"- **{r['packet_id']} / {r['record_id']}**, {r['date']}: {r['official_title_verbatim']}",
                         f"  Prior classification: `{old}`. Reviewer 1 = reviewer 2: Q1 `{r['human_consensus']}`, Q2 `{r[q(2)]}`, Q3 `{r[q(3)]}`, Q4 `{r[q(4)]}`; Q5 `{r[q(5)]}`.",
                         f"  Local evidence: `{r['source_evidence_level']}`; file `{r['local_source_file'] or 'NONE'}`; URL/reference `{r['source_url'] or r['source_location']}`. Underlying document opened: FALSE.",
                         f"  Reviewer explanation (verbatim): {r[q(6)]}",
                         f"  Permitted action: `{r['human_evidence_status']}` / `{r['final_permitted_research_action']}`. Audit reason: `{r['adjudication_reason'] or r['support_type']}`.", ""]
    conflict += ["## Decisions requiring author/adjudicator resolution", "",
                 "HCM and REE penalty NO labels use materiality criteria absent from the frozen policy. Their quoted fine amounts cannot independently change that policy. WSKT petition/trial versus realized insolvency, ADVANC/NVL initial judgment versus reaffirming update, SCCC's tender stages, and EA/SHB implementation versus initial rights decisions require explicit event-role adjudication. PGAS remains UNSURE because a category title and unavailable contract cannot establish materiality. MISC has no local official Bursa record and remains unresolved. The EXCL YES relies on contextual public knowledge rather than the unavailable underlying document and a plan-category title; the KLCCP YES concerns a proposed transaction in a stapled security without a raw Bursa record. GULF's YES/Q4 NO combination conflicts with an issuer-and-debentures upgrade title; it is flagged without changing either reviewer answer. BCP's explicit rating upgrade is the sole locally supported affirmative ordinary-share event under all supplied answers.", "",
                 "No amount, third-reviewer decision, first-disclosure date or underlying document was invented. The prioritized queue includes the current path and next-boundary exposure flags."]
    write("HUMAN_SOURCE_CONFLICTS.md", "\n".join(conflict))
    qm = matrices[matrices.population.isin(["REGISTRY_107:ALL", "HELDOUT_176:ALL", "REGISTRY_SAME_SECURITY_PAIRS:ALL"])]
    # Enrich the gate ledger with numerical human-reference evidence where available.
    gatefile = pd.read_csv(ROOT / "QC_GATE_EFFECTIVENESS_HUMAN.csv", keep_default_na=False)
    gatefile = gatefile[["gate", "verdict", "basis", "independent_full_population_accuracy"]].copy()
    mappings = {"INSTRUMENT_IDENTIFICATION": "QC2_NONSHARE_INSTRUMENT_POSITIVE", "EVENT_SEMANTICS": "QC2_QC3_INVALIDITY_POSITIVE",
                "FOCAL_ISSUER": "QC2_FOCAL_ISSUER_ERROR_POSITIVE", "CANONICALIZATION": "QC4_DUPLICATE_GROUP"}
    for idx, row in gatefile.iterrows():
        gate = mappings.get(row.gate)
        ref = "REVIEWER_Q5_GRAPH_LITERAL" if row.gate == "CANONICALIZATION" else "REVIEWER_DECISIVE_LITERAL"
        hit = matrices[matrices.gate.eq(gate) & matrices.reference.eq(ref) & matrices.population.str.endswith(":ALL")]
        if len(hit):
            hit = hit.iloc[0]
            for col in ["TP", "FP", "FN", "TN", "total_records", "decisive_n", "abstention_n"]:
                gatefile.loc[idx, "human_reference_" + col] = hit[col]
            gatefile.loc[idx, "evaluation_scope"] = hit.population
        else:
            gatefile.loc[idx, "evaluation_scope"] = "NO_COMPLETE_INDEPENDENT_BINARY_REFERENCE; partial gate audit"
    price_metrics = pd.read_csv(CLOSE / "outputs/QC_DETECTION_EFFECTIVENESS_FINAL.csv", keep_default_na=False)
    priceonly = price_metrics[price_metrics.gate.str.startswith(("QC7", "QC8"))]
    pricecurrent = []
    for r in priceonly.itertuples():
        flags = int(r.records_evaluated) if r.gate.startswith("QC7") else int(r.detected)
        known = int(r.TP) + int(r.FP)
        uncertain = flags - known
        pricecurrent.append({"gate": r.gate, "flagged_total": flags, "independently_confirmed_flags": int(r.TP),
                             "contradicted_flags": int(r.FP), "unverified_flags": uncertain,
                             "verified_flag_precision_numerator": int(r.TP), "verified_flag_precision_denominator": known,
                             "verified_flag_precision": r.TP / known if known else "NOT_ESTIMABLE",
                             "full_flag_precision_bound_lo": r.TP / flags, "full_flag_precision_bound_hi": (r.TP + uncertain) / flags,
                             "population_recall": "NOT_ESTIMABLE_INDEPENDENT_NEGATIVE_REFERENCE_INCOMPLETE",
                             "population_specificity": "NOT_ESTIMABLE_INDEPENDENT_NEGATIVE_REFERENCE_INCOMPLETE",
                             "reference_status": "HISTORICAL_INDEPENDENT_SOURCE_LEDGER_PRESERVED_AND_PRICE_FLAGS_REPRODUCED",
                             "original_reference_note": r.note})
    save(pd.DataFrame(pricecurrent), "outputs/INDEPENDENT_PRICE_GATE_REFERENCE_RESULTS.csv")
    for idx, gate in gatefile.gate.items():
        if gate == "STALE_PRICES_SUSPENSIONS":
            pr = next(r for r in pricecurrent if r["gate"].startswith("QC7"))
            gatefile.loc[idx, "confirmed_flagged_runs"] = pr["independently_confirmed_flags"]
            gatefile.loc[idx, "flagged_runs_total"] = pr["flagged_total"]
            gatefile.loc[idx, "unverified_flagged_runs"] = pr["unverified_flags"]
            gatefile.loc[idx, "count_source"] = "outputs/INDEPENDENT_PRICE_GATE_REFERENCE_RESULTS.csv"
        elif gate == "REFERENCE_PRICE":
            pr = next(r for r in pricecurrent if r["gate"].startswith("QC8"))
            gatefile.loc[idx, "confirmed_invalid_references"] = pr["independently_confirmed_flags"]
            gatefile.loc[idx, "invalid_references_flagged"] = pr["flagged_total"]
            gatefile.loc[idx, "count_source"] = "outputs/INDEPENDENT_PRICE_GATE_REFERENCE_RESULTS.csv"
    save(gatefile, "QC_GATE_EFFECTIVENESS_HUMAN.csv")
    # Design-weighted complete-case projections remain separated from literal sample counts.
    ho = read(ROOT / "HUMAN_FALSE_NEGATIVE_LEDGER.csv")
    availability = ho.groupby(["market", "stratum", "source_evidence_level", "human_consensus", "supported_label"]).size().rename("sample_records").reset_index()
    save(availability, "evidence/SOURCE_AVAILABILITY_BY_STRATUM.csv")
    predtable = read(CLOSE / "outputs/DISCLOSURE_CLASSIFICATION_EVALUATION.csv").set_index("eval_id")
    weighted = []
    for ref, truthcol in [("REVIEWER_LITERAL", "human_consensus"), ("EVIDENCE_SCREENED", "supported_label")]:
        for market in ["ALL", *sorted(ho.market.unique())]:
            g = ho if market == "ALL" else ho[ho.market.eq(market)]
            for gate in ["QC3_MISSED_PRIMARY_CONCEPT_SCREEN", "ORIGINAL_ACCEPTANCE_VALIDITY_POSITIVE"]:
                pred = g.record_id.map(predtable.det_any_concept).eq("True") & g.record_id.map(predtable.det_routine_type).eq("")
                if gate == "ORIGINAL_ACCEPTANCE_VALIDITY_POSITIVE":
                    pred[:] = False
                truth, weight = g[truthcol], g.sampling_weight.astype(float)
                known, yes = truth.isin(["YES", "NO"]), truth.eq("YES")
                tp, fp, fn, tn = [float(weight[m].sum()) for m in [pred & yes & known, pred & ~yes & known, ~pred & yes & known, ~pred & ~yes & known]]
                for metricname, (num, den) in metric_counts(tp, fp, fn, tn).items():
                    weighted.append({"market": market, "gate": gate, "reference": ref, "metric": metricname,
                                     "HT_TP": tp, "HT_FP": fp, "HT_FN": fn, "HT_TN": tn, "numerator_HT": num,
                                     "denominator_HT": den, "value": num / den if den else "NOT_ESTIMABLE",
                                     "weighted_decisive_coverage": float(weight[known].sum() / weight.sum()),
                                     "weighted_unresolved_total": float(weight[~known].sum()),
                                     "status": "COMPLETE_CASE_DESIGN_WEIGHTED_RATIO_PROJECTION_NOT_FULL_POPULATION_TRUTH",
                                     "ci_status": "NOT_ESTIMATED_PARTIAL_SEMANTIC_REFERENCE"})
    save(pd.DataFrame(weighted), "outputs/HUMAN_WEIGHTED_QC_SENSITIVITY.csv")
    unsure = f"""# Human QC evaluation coverage and limits

{md(qm)}

Positive target differs by gate: invalidity, nonfocal issuer, nonshare instrument, qualifying missed disclosure, or same canonical group. Do not pool these confusion matrices or the 107-record development census and 176-record stratified held-out sample. Additional P1 first disclosures and the 66 nonprobability candidates are excluded from probability-sample metrics. The 11 first-disclosure packet rows contain aliases of sampled records, not 11 new probability observations.

Literal reviewer metrics use decisive YES/NO as an independent, user-attested human reference. They do not establish authoritative-source accuracy. Evidence-screened metrics exclude source/ontology conflicts and absent official metadata; this selected subset may favor easily verifiable routine records and is not an independent held-out performance estimate. The screen is machine-executed and never substitutes a new truth label. Q3/Q4 comparisons use their own questions. Q4 ambiguity for rating notices and rights events is visible rather than mapped into Q1.

`outputs/HUMAN_WEIGHTED_QC_SENSITIVITY.csv` also applies the original inclusion weights to held-out confusion totals and complete-case ratio projections by market. These are separated from unweighted sample metrics and are not labeled full-population truth estimates; unresolved membership prevents that interpretation. No binomial intervals are attached to weighted ratios.

Source availability and abstention counts by both market and sampling stratum are recorded in `evidence/SOURCE_AVAILABILITY_BY_STRATUM.csv`.

All numerators/denominators, per-market rows, NOT_ESTIMABLE values, and sharp marginal unknown-truth sensitivity bounds appear in `HUMAN_REFERENCED_QC_METRICS.csv`. Binomial Clopper-Pearson intervals are descriptive for these selected records, not design-based population intervals. No binomial intervals are assigned to dependent canonicalization pairs. UNSURE is excluded from decisive denominators and retained in coverage; source conflicts add unresolved evidence even for a decisive reviewer answer. Full-population precision, recall and macro accuracy are NOT_VERIFIABLE. Balanced accuracy is returned only if both truth classes exist. No cross-gate macro average is meaningful.

Price gates keep the historical independent source/marketwide validation separate from human event meaning. Reclassified price flags reproduce exactly. The retained evidence confirms 27/32 flagged stale/suspended runs, leaves five unverified and contradicts none; verified-flag precision is 27/27, with full-flag bounds 27/32 to 32/32. All five flagged invalid references are supported. Historical recall=1 and TN=99 fields are not promoted to current population performance because unflagged references were not independently validated. Current price recall and specificity remain NOT_ESTIMABLE; see `outputs/INDEPENDENT_PRICE_GATE_REFERENCE_RESULTS.csv` and the unchanged historical ledger in evidence/.

The exact unknown-truth bounds are not confidence intervals. A zero-positive reference makes recall undefined for a possible all-negative assignment; the CSV marks that limitation. Case selection is not prevalence in four national markets.

{md(pd.read_csv(ROOT / 'evidence/SOURCE_AND_LABEL_COVERAGE.csv'))}
"""
    write("QC_UNSURE_COVERAGE_REPORT.md", unsure)
    lower = ht[ht.estimand.eq("SUPPORTED_YES_LOWER_COMPLETION")].iloc[0]
    upper = ht[ht.estimand.eq("POSSIBLE_YES_UPPER_COMPLETION")].iloc[0]
    write("FALSE_EXCLUSION_UNCERTAINTY_REPORT.md", f"""# Stratified false-exclusion uncertainty

The original 176 sampled rejected disclosures were regenerated exactly from the original seed, population order and stratification code. All 12 market x R+/C+/C- stratum populations and sample sizes match. Total rejected disclosure population: {int(upper.population_N)}. Inclusion probability is n_h/N_h; weight is N_h/n_h. No nonprobability candidate or traced packet alias enters this estimator.

{md(ht)}

The literal-reviewer HT projection is not a final source-adjudicated estimate. The evidence-qualified qualifying-disclosure total is **NOT_IDENTIFIED**. The lower and upper completions assign only unresolved labels, never alter a decisive supported NO. Their HT totals ({lower.HT_scenario_total:.6f}, {upper.HT_scenario_total:.6f}) are sensitivity projections, not deterministic population bounds. The historical approximately 148 and 92 are not accepted human results.

For a completed binary stratum, estimated total is sum_h N_h*y_h/n_h and estimated variance is sum_h N_h^2*(1-n_h/N_h)*p_h*(1-p_h)/(n_h-1). FPC, each contribution, variance, SE and the normal interval are recorded. Normal intervals use plug-in observed variation; a zero-hit stratum contributes zero estimated variance and does not prove absence. They are expressly unsuitable as evidence of no omissions.

Finite-population uncertainty uses exact hypergeometric equal-tail inversion for stratum totals, with alpha_h=0.05/12 (Bonferroni across 12 strata). Lower endpoints for confirmed-positive completions and upper endpoints for possible-positive completions yield a conservative simultaneous envelope [{int(lower.simultaneous_hypergeom95_lo)}, {int(upper.simultaneous_hypergeom95_hi)}]. This is broad and not an informative completeness certificate. Ordinary per-stratum Clopper-Pearson limits are also retained as binomial comparators; their simple sum is not called a simultaneous 95% interval.

Qualifying disclosure records, records of omitted underlying events, initial disclosures, and distinct canonical events are different estimands. Human Q1 often means 'not a new shock' for an update, and Q5 does not supply inclusion probabilities of full event clusters. The distinct omitted-event population total, its variance, and an initial-disclosure proxy are **NOT_ESTIMABLE**; no document total is relabeled as an event count. Cluster membership and first disclosures outside the packet require source and human adjudication. Zero-hit strata remain in every table; 12 observations cannot certify a large unflagged population complete.
""")
    changes = pd.read_csv(ROOT / "EVENT_LEVEL_CHANGE_ATTRIBUTION.csv")
    impact = ["# Executed downstream measurement impact", "", md(pd.DataFrame(table)), "",
              "H1 retains unresolved frozen registry memberships under the source-attribute correction baseline. It is human-informed, not a validated universe. H2 retains only supported affirmative eligibility and excludes unresolved semantic memberships from both cohort and next-primary boundaries. H3 ALL_POSSIBLE conditionally includes unresolved registry records and ontology-bearing candidates/traced first disclosures; historical AI families are used only as conditional hypotheses where human Q2 is NONE. H3 REVIEWER_LITERAL conditionally applies all decisive human YES including source conflicts. H3 BOUNDARIES_ONLY retains possible original-registry next boundaries but restricts outcomes to the supported affirmative subset. These scenarios are evidence-defined alternatives, not extrema over every possible registry. H4 is NOT_AVAILABLE because no final adjudication was supplied.", "",
              "Every run uses the original v1.2.0 estimator and independently reclassified prices. It rebuilds active canonical identities, effective sessions, reference searches, discontinuity truncation, next-primary boundaries, administrative censoring, observation clocks and outcomes. No original outcome CSV was merely filtered. Duplicate identities of supported inactive updates are retained in the registry; aliases of one population record never add events.", "",
              "KM/RMST identification is checked separately in every condition. A horizon is supported when it is no later than the last observed time, or estimated survival has reached zero. B5/B6 unsupported Recovery100 and RMST100 remain NaN with explicit statuses and mathematical bounds. New scenarios reaching survival zero can be empirically identified without having a subject still at risk at 100. Empirical support does not establish an independent-censoring assumption; next-primary censoring may be informative. H2's one-event estimate is a path description and has no defensible population inference or security-cluster interval.", "",
              "Pointwise Greenwood log-log intervals from the existing engine are preserved but assume independent event paths. Recurrence counts and security cluster sizes are output; no independence of repeated events is asserted. A collapsed 0/1 pointwise interval in a tiny all-recovered cohort is not evidence of population certainty. No new significance, equivalence, improvement, or causal claim is made. No contrast confidence intervals are manufactured for the condition-dependent selection. The existing historical exploratory intervals remain historical; new joint comparative intervals are not supported by this incomplete semantic reference.", ""]
    for (a, b), g in changes.groupby(["from_condition", "to_condition"]):
        matched = g[g.matched_eligible_event]
        impact += [f"- `{a}` -> `{b}`: {int(g.change_type.eq('COHORT_ADDITION').sum())} additions, {int(g.change_type.eq('COHORT_REMOVAL').sum())} removals, {len(matched)} matched eligible events, {int(g.price_path_changed.sum())} changed matched paths, {int(g.timeline_boundary_changed.sum())} changed recorded boundaries. Median matched MRL change: {pct((matched.new_mrl_full-matched.previous_mrl_full).median()) if len(matched) else 'NOT_ESTIMABLE'}. Attribution is not additive across interacting gates."]
    impact += ["", "Full horizon20/40/60/100 estimates and bounds, MRL IQR, time-to-bottom distributions, reference-at-first-observation attainment, relapse denominators, family distributions, support and risk-set changes are in the CSVs. Percentage changes are descriptive; percentage-point changes apply to rates. `QC_ABLATION_HUMAN.csv` includes six original gates, joint clock/reference removal and a separate focal/instrument-control removal for H1/H2, all actually rerun. Lower cohort N is not a quality score. Interactions prevent individual impacts summing to the integrated effect."]
    write("DOWNSTREAM_IMPACT_HUMAN.md", "\n".join(impact))
    acceptance = pd.DataFrame([
        ["Actual human import and agreement", "PASS", "Workbook validated; all questions scored; user attestation recorded"],
        ["Semantic QC effectiveness", "PASS_WITH_LIMITATIONS", "Independent reviewer reference exists; literal and screened denominators separated; low held-out resolution"],
        ["Event-validity claims for a corrected universe", "FAIL", "Most potential valid events remain UNSURE or source/ontology conflicts; only one supported affirmative event"],
        ["Registry completeness", "FAIL", "Weighted disclosure sensitivity computed; event-cluster total not estimable; wide exact envelope"],
        ["Price integrity", "PASS_WITH_LIMITATIONS", "All flags reproduced; historical independent official/marketwide evidence retained; five runs unverified"],
        ["Timeline and outcome execution", "PASS", "All base conditions and ablations regenerated from prices and rebuilt event timelines"],
        ["Survival-estimand reporting", "PASS_WITH_LIMITATIONS", "Identifiability enforced; conditional censoring assumptions remain unverified"],
        ["Incremental QC value", "PASS_WITH_LIMITATIONS", "Independent defects and measurement changes exist; some gate effects overlap; no generalization claim"],
        ["Transferable failure-analysis lessons", "PASS_WITH_LIMITATIONS", "Subject/instrument ambiguity, event-role dependence, source availability and unsupported tail inference demonstrated locally"],
        ["Final human adjudication", "NOT_VERIFIABLE", "H4 not available; no final labels supplied"],
        ["Reproducibility and preservation", "PASS", f"{tests} executed tests; {nchecks} independent checks; historical current-state bytes unchanged"],
        ["Author-led manuscript finalization", "FAIL", "Critical semantic adjudication and completeness claims remain unresolved"],
    ], columns=["gate", "verdict", "basis"])
    save(acceptance, "outputs/SCIENTIFIC_ACCEPTANCE_GATES.csv")
    common = f"""# Scientific acceptance after human labels

**Overall: FAIL for a final validated-universe empirical claim; PASS_WITH_LIMITATIONS for a reproducible local failure-analysis evidence package. The study is not ready for author-led manuscript finalization on its current central validation claims.**

{md(acceptance)}

{md(states)}

The independent human reference changes the evidence status, but perfect inter-reviewer agreement does not certify event validity. Source-unavailable agreements and disagreements with the frozen ontology require explicit adjudication. {int(z.supported_label.isin(['YES','NO']).sum())} packet decisions meet the declared local evidence screen; {int((~z.supported_label.isin(['YES','NO'])).sum())} require further evidence/adjudication, including all 61 UNSURE labels. Those are packet counts, not distinct canonical events. Only one original-registry affirmative event meets the full declared screen; the conservative cohort is therefore scientifically too small for a market-level conclusion. H1/H3 remain provisional alternatives, not a final adjudicated dataset.

No manuscript was written or revised. No new machine-learning model, extra human decision, source PDF, price adjustment factor, significant effect or successful submission was invented. The code and calculations are complete within locally available evidence. Missing external documents and genuine adjudication are the remaining dependencies, not unexecuted computation.

Tests: {tests} passed; original 19 tests retained unchanged. Independent artifact reconciliation: {nchecks}/{nchecks} passed. The original parent manifest contains seven pre-existing mismatches; the final closeout receipt and frozen release match. Current-state historical snapshots and scientific input hashes were verified unchanged after execution. Failed dependency/startup and test-harness attempts remain in logs; they are not PASS results.
"""
    write("FINAL_SCIENTIFIC_ACCEPTANCE_AFTER_HUMAN_LABELS.md", common)
    write("PAKDD2027_APPLIED_DATA_SCIENCE_EVIDENCE_READINESS.md", common.replace("# Scientific acceptance after human labels", "# PAKDD 2027 Applied Data Science evidence readiness") +
          "\nThis evaluates scientific evidence, not current conference rules or submission compliance. No live venue-policy verification was undertaken. The transferable lesson is a bounded failure analysis: multilingual metadata, source-access failures, disclosed record roles and survival support materially affect downstream measurement. The evidence does not identify a complete four-market event universe, classifier accuracy on unseen markets, superiority of the QC system, or a validated final financial-outcome population.\n")
    write("FINAL_HUMAN_VALIDATION_REPORT.md", f"""# Final human-referenced empirical validation

Workspace: `{ROOT}`. Source workbook: `{CFG['original_workbook']}`. Version: HUMAN-INTEGRATION-1.0.0.

Imported {len(z)} rows, all 201 P1 complete. Reviewer Q1-Q6 strings match exactly; Q1-Q4 kappa=1.00. Independence is user-attested; accuracy against unavailable underlying documents remains unverified. Q1: 4 YES, 229 NO, 61 UNSURE; adjudicator fields blank. Source/ontology conflicts: {int(z.human_evidence_status.eq('HUMAN_SOURCE_CONFLICT').sum())}; other evidence-pending decisions: {int(z.human_evidence_status.eq('PENDING_ADJUDICATION').sum())}; all 61 UNSURE remain unresolved.

{md(qm)}

{md(pd.DataFrame(table))}

No final source-adjudicated HT omission point estimate or distinct omitted-event total is identified. Literal-reviewer disclosure HT projection and finite-population uncertainty are in `FALSE_EXCLUSION_UNCERTAINTY_REPORT.md`. The original AI estimates are historical only. H4 is NOT_AVAILABLE.

{md(acceptance)}

Detailed source conflicts and original explanations: `HUMAN_SOURCE_CONFLICTS.md`. Corrected outcomes are explicitly condition-tagged; H1 retains unresolved baseline memberships, H2 is a conservative evidence-selected description, H3 is hypothetical sensitivity. Numerical identifiability is not generalizability or validated cohort membership. See `DOWNSTREAM_IMPACT_HUMAN.md` for matched-path changes and nonadditive ablations.

Executed validation: {tests} tests passed (including the intact 19-test suite); {nchecks}/{nchecks} independent reconciliation checks passed. Reports are generated from executed CSVs. Historical bytes and scientific inputs remain unchanged. All deliverables, logs, source snapshots, exact commands, schemas and hashes are in this workspace.

Overall scientific verdict: **FAIL for current empirical finalization; PASS_WITH_LIMITATIONS for this auditable failure-analysis package.** Resolve the prioritized source/ontology adjudication, establish canonical event cluster inclusion and improve unflagged-stratum coverage before claiming a validated four-market study. Do not interpret the one-event conservative Recovery100 of 100% as favorable market evidence.
""")
    # Every numeric source cell has an explicit file/column/condition pointer.
    ledger = []
    for name in ["FINAL_HUMAN_REFERENCED_RESULTS.csv", "REVIEWER_AGREEMENT_RESULTS.csv", "HUMAN_REFERENCED_QC_METRICS.csv", "HUMAN_WEIGHTED_FALSE_EXCLUSION_ESTIMATES.csv"]:
        df = pd.read_csv(ROOT / name)
        for i, row in df.iterrows():
            for col, v in row.items():
                if isinstance(v, (int, float, np.number)) and not pd.isna(v):
                    ledger.append({"artifact": name, "csv_row": i + 2, "column": col, "value": v,
                                   "condition_or_scope": row.get("condition", row.get("population", row.get("estimand", row.get("question", ""))))})
    save(pd.DataFrame(ledger), "FINAL_EVIDENCE_LEDGER.csv")
    schemas = []
    for f in sorted(ROOT.glob("*.csv")):
        if f.name in {"DATASET_SCHEMA.csv", "SOURCE_VERSION_MANIFEST.csv"}:
            continue
        df = pd.read_csv(f)
        for col in df:
            schemas.append({"file": f.name, "rows": len(df), "column": col, "inferred_dtype": str(df[col].dtype),
                            "missing_n": int(df[col].isna().sum())})
    save(pd.DataFrame(schemas), "DATASET_SCHEMA.csv")
    write("DATASET_SCHEMAS.md", """# Dataset schema and interpretation

`DATASET_SCHEMA.csv` lists root scientific CSV columns, inferred types, row counts and missing counts. The source-version checksum manifest generated during sealing is bookkeeping and has its own path/hash/version schema. Event registries/timelines/outcomes carry `(condition,event_id)` as key. A packet row is identified by `packet_id`; the 294 rows contain aliases of population records and must not be counted as 294 independent events. Same-population aliases and source-supported group roots are explicit. Market/security identifiers and dates come from immutable inputs.

Reviewer Q1/Q3/Q4 use YES/NO/UNSURE; Q2 uses the frozen families sheet; Q5 uses semicolon-separated packet IDs or NONE; Q6 is unchanged text. `human_consensus` is an actual reviewer agreement. `supported_label` and `human_evidence_status` describe a separate machine evidence-sufficiency audit, not an adjudicator. `adjudicator_final_label` remains blank. AI fields remain separately named. `evidence/REVIEWER_LABELS_UNMODIFIED.csv` has no sealed key or AI labels. Comparison/queue outputs are research/adjudicator files and must not be sent back as blinded reviewer packets.

Prices: `outputs/RECOMPUTED_PRICE_PANEL_WITH_VALIDITY.parquet` retains analysis close, raw volume, source, validity class and clock eligibility. `HUMAN_INFORMED_OUTCOME_COHORT.parquet` is the full condition-tagged eligibility audit, including excluded rows; filter `outcome_eligible == True` for each cohort. The event-level outcome CSV contains only eligible events. MRL is a fractional reference-relative minimum, observation clocks count valid post-effective observations, recovery is first attainment of pre-event reference, relapse uses the frozen 20-observation/95% rule. Full-path MRL is follow-up-dependent.

Survival/status columns: numeric NaN plus NOT_IDENTIFIABLE denotes an unsupported requested estimand, not zero. Explicit bound columns retain identification limits. NOT_ESTIMABLE denotes a zero metric denominator; absence of a CI is not zero uncertainty. H4 has only a NOT_AVAILABLE configuration row and no invented outcome rows. Binomial intervals are descriptive; dependent canonical pairs receive none. Weighted HT scenarios have a separate probability design and cannot be pooled with census or nonprobability candidates. Distinct-event totals are not estimated from disclosure counts.

Conditions, gates and evidence tiers are versioned in config/ and described in DOWNSTREAM_IMPACT_HUMAN.md. Rights corrections and unresolved instrument terms do not generate synthetic total-return adjustments. H1 and H3 are conditional populations; H2's membership is evidence-selected. No file is a final adjudicated four-market universe.
""")
    write("evidence/BASELINE_PRECISION_NOTE.md", "The independent check initially demanded 1e-12 agreement with a frozen CSV serialized at approximately ten significant digits. The observed maximum MRL difference was 4.791001e-11 and maximum reference-price difference 3.046875e-7. Final checks compare each cell to half of its actual last recorded decimal unit (plus floating-point spacing), with every original string, unrounded rerun value and difference retained in BASELINE_SERIALIZATION_RECONCILIATION.csv. All cells satisfy their recorded precision. No frozen value, input or scientific estimator was changed; the earlier failed audit output is retained in logs/INDEPENDENT_RECONCILIATION_INITIAL_FAILED.csv. Historical closeout outputs also match the regenerated conditions.\n")
    commands = f"""# Exact local reproduction

From PowerShell in `{ROOT}` (Python 3.13):

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONPATH=(Join-Path (Get-Location) 'vendor313')
python -X utf8 scripts/integrate.py
python -X utf8 -m pytest historical_source/tests/test_vdq.py tests/test_human_integration.py -q -p no:cacheprovider --junitxml=logs/pytest_junit.xml
python -X utf8 scripts/reconcile_and_report.py
python -X utf8 scripts/seal_release.py
```

The workspace includes the required Python 3.13 pyarrow 23.0.1 distribution in vendor313; vendor contains a separate Python 3.12 build downloaded during runtime diagnosis. Only the matching distribution is used. Global packages are recorded in logs/pip_freeze.txt. Input paths remain local and rights-bounded; this is not a public release. The preserved historical source code and tests read the same original frozen inputs. Missing original local sources must be restored with matching hashes; no substitute dataset is permitted.

Runtime records: logs/execution_rerun_04.log (final integration), logs/pytest_summary.txt, logs/INDEPENDENT_RECONCILIATION_CHECKS.csv. Failed earlier startup/dependency attempts and the fixed test-harness index error remain visible. The scientific engine was not changed; the new scripts audit labels, build conditional contexts and preserve source-supported inactive-update identities. No Git history or repository cleanup was performed.
"""
    write("README_REPRODUCE.md", commands)
    print(json.dumps({"tests_passed": tests, "reconciliation_passed": nchecks, "verdict": "FAIL_FOR_FINALIZATION_PASS_WITH_LIMITATIONS_FOR_FAILURE_ANALYSIS"}))


if __name__ == "__main__":
    reports(*independent_checks())
