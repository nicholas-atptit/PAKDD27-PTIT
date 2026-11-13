"""Version 1.0.0: auditable label parsing, partial-reference metrics and design inference.

Reviewer strings are immutable evidence. Evidence screening below is a machine
audit of sufficiency and ontology consistency, never a third human decision.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta, hypergeom

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "config/run_v1.json").read_text(encoding="utf-8"))
HIST = Path(CFG["historical_workspace"])
CLOSE = Path(CFG["latest_closeout"])
REPO = HIST.parent.parent
QUESTIONS = ["Q1_qualifies_primary_shock_YES_NO_UNSURE", "Q2_ontology_concept",
             "Q3_issuer_is_focal_entity_YES_NO_UNSURE", "Q4_instrument_is_listed_share_YES_NO_UNSURE",
             "Q5_same_underlying_event_as_packet_id", "Q6_notes"]
FAMILIES = ["BANKRUPTCY_OR_INSOLVENCY", "PAYMENT_DEFAULT", "FORMAL_TRADING_SUSPENSION",
            "PLANT_FIRE_OR_EXPLOSION", "FACTORY_OR_MINE_SHUTDOWN", "FORMAL_MERGER_OR_TAKEOVER",
            "REGULATORY_SANCTION_OR_PENALTY", "MATERIAL_LITIGATION_JUDGMENT", "MAJOR_ASSET_SALE_OR_ACQUISITION",
            "RIGHTS_OFFERING", "CAPITAL_REDUCTION", "CREDIT_RATING_ACTION", "MATERIAL_CYBER_BREACH",
            "MAJOR_CONTRACT_GAIN_OR_TERMINATION", "NONE_ROUTINE_OR_NOT_QUALIFYING"]
VALID = {"YES", "NO", "UNSURE"}


def q(n, reviewer=1):
    return f"reviewer{reviewer}_{QUESTIONS[n - 1]}"


def read(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def save(df, name):
    df.to_csv(ROOT / name, index=False, encoding="utf-8-sig")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def links(value):
    if str(value).strip().upper() in {"", "NONE", "NO", "N/A"}:
        return set()
    tokens = {x.strip() for x in re.split(r"[;,\s]+", str(value)) if x.strip()}
    if any(not re.fullmatch(r"HA-\d{4}", t) for t in tokens):
        raise ValueError(f"Malformed packet link: {value!r}")
    return tokens


def normalized_groups(df, reviewer=1):
    ids = set(df.packet_id)
    p = {i: i for i in ids}

    def find(i):
        while p[i] != i:
            p[i] = p[p[i]]
            i = p[i]
        return i

    idx = df.set_index("packet_id")
    for r in df.to_dict("records"):
        i = r["packet_id"]
        for j in links(r[q(5, reviewer)]):
            if j not in ids or j == i:
                raise ValueError(f"Invalid/self link {i} -> {j}")
            if (r["market"], r["ticker"]) != (idx.loc[j, "market"], idx.loc[j, "ticker"]):
                raise ValueError(f"Cross-security link {i} -> {j}")
            a, b = find(i), find(j)
            p[max(a, b)] = min(a, b)
    return {i: find(i) for i in ids}


def kappa(a, b):
    a, b = pd.Series(a), pd.Series(b)
    m = a.ne("") & b.ne("")
    a, b = a[m], b[m]
    if not len(a):
        return np.nan
    pe = sum(a.eq(c).mean() * b.eq(c).mean() for c in set(a) | set(b))
    return float((a.eq(b).mean() - pe) / (1 - pe)) if pe < 1 else np.nan


def validate_workbook(path):
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=False)
    inventory, cells, validations = [], [], []
    for ws in wb:
        inventory.append({"sheet": ws.title, "rows_including_header": ws.max_row, "columns": ws.max_column,
                          "hidden": ws.sheet_state, "merged_ranges": str(ws.merged_cells)})
        for row in ws:
            for c in row:
                cells.append({"sheet": ws.title, "cell": c.coordinate, "type": c.data_type,
                              "python_type": type(c.value).__name__, "value": c.value,
                              "number_format": c.number_format})
        for dv in ws.data_validations.dataValidation:
            validations.append({"sheet": ws.title, "range": str(dv.sqref), "type": dv.type,
                                "formula1": dv.formula1, "allow_blank": dv.allowBlank})
    save(pd.DataFrame(inventory), "evidence/WORKBOOK_SHEETS.csv")
    save(pd.DataFrame(cells), "evidence/WORKBOOK_CELL_INVENTORY.csv")
    save(pd.DataFrame(validations), "evidence/WORKBOOK_VALIDATIONS.csv")
    assert wb.sheetnames == ["packet", "families"], "Unexpected sheets: inspect before continuing"
    assert [r[0].value for r in wb["families"]] == FAMILIES
    d = pd.read_excel(path, sheet_name="packet", dtype=str, keep_default_na=False)
    blank = read(CLOSE / "human_adjudication_packet/HUMAN_ADJUDICATION_PACKET_BLINDED.csv")
    assert list(d) == list(blank), "Workbook schema changed"
    assert d.packet_id.is_unique and d.packet_id.ne("").all()
    diffs = []
    for i in sorted(set(d.packet_id) ^ set(blank.packet_id)):
        diffs.append({"packet_id": i, "column": "packet_id", "original": "present" if i in set(blank.packet_id) else "missing",
                      "completed": "present" if i in set(d.packet_id) else "missing"})
    a, b = d.set_index("packet_id"), blank.set_index("packet_id")
    for i in sorted(set(a.index) & set(b.index)):
        for c in list(blank)[:8][1:]:
            if a.at[i, c] != b.at[i, c]:
                diffs.append({"packet_id": i, "column": c, "original": b.at[i, c], "completed": a.at[i, c]})
    save(pd.DataFrame(diffs, columns=["packet_id", "column", "original", "completed"]), "evidence/PACKET_IDENTITY_DISCREPANCIES.csv")
    assert not diffs, "Packet identity discrepancies require investigation"
    for rv in (1, 2):
        for n in (1, 3, 4):
            assert d[q(n, rv)].isin(VALID).all(), f"Invalid or missing Q{n} reviewer {rv}"
        assert d[q(2, rv)].isin(FAMILIES).all()
        normalized_groups(d, rv)
    # Q6 values are not normalized, translated, stripped or retyped.
    for rv in (1, 2):
        col = list(d).index(q(6, rv)) + 1
        assert d[q(6, rv)].tolist() == [wb["packet"].cell(i, col).value or "" for i in range(2, len(d) + 2)]
    observed = {"rows": len(d), "p1": int(d.priority.eq("P1_REQUIRED").sum()),
                "q1": d[q(1)].value_counts().to_dict(),
                "all_q1_q6_identical": all(d[q(n)].equals(d[q(n, 2)]) for n in range(1, 7))}
    expected = {"rows": 294, "p1": 201, "q1": {"YES": 4, "NO": 229, "UNSURE": 61}, "all_q1_q6_identical": True}
    (ROOT / "evidence/WORKBOOK_SANITY_CHECK.json").write_text(json.dumps({"observed": observed, "expected": expected,
                                                                       "matches": observed == expected}, indent=2), encoding="utf-8")
    assert observed == expected, "Sanity expectations differ; investigate before key access"
    save(d, "evidence/REVIEWER_LABELS_UNMODIFIED.csv")
    return d


def agreement(d):
    rows, conf, disagreements = [], [], []
    for n in range(1, 6):
        a, b = d[q(n)], d[q(n, 2)]
        cats = sorted(set(a) | set(b))
        rows.append({"question": f"Q{n}", "metric": "observed_agreement", "category": "ALL", "numerator": int(a.eq(b).sum()),
                     "denominator": len(d), "value": a.eq(b).mean(), "status": "DEFINED"})
        if n <= 4:
            k = kappa(a, b)
            rows.append({"question": f"Q{n}", "metric": "cohen_kappa", "category": "ALL", "numerator": "",
                         "denominator": len(d), "value": k if np.isfinite(k) else "NOT_ESTIMABLE",
                         "status": "DEFINED" if np.isfinite(k) else "NOT_ESTIMABLE"})
            for c in cats:
                den = int(a.eq(c).sum() + b.eq(c).sum())
                rows.append({"question": f"Q{n}", "metric": "category_specific_agreement", "category": c,
                             "numerator": int(2 * (a.eq(c) & b.eq(c)).sum()), "denominator": den,
                             "value": 2 * (a.eq(c) & b.eq(c)).sum() / den if den else "NOT_ESTIMABLE", "status": "DEFINED"})
                for rv, s in [(1, a), (2, b)]:
                    rows.append({"question": f"Q{n}", "metric": f"reviewer{rv}_class_count", "category": c,
                                 "numerator": int(s.eq(c).sum()), "denominator": len(d), "value": int(s.eq(c).sum()), "status": "DEFINED"})
                for e in cats:
                    conf.append({"question": f"Q{n}", "reviewer1": c, "reviewer2": e, "count": int((a.eq(c) & b.eq(e)).sum())})
        else:
            ga, gb = normalized_groups(d, 1), normalized_groups(d, 2)
            eq = sum(ga[i] == gb[i] for i in d.packet_id)
            rows.append({"question": "Q5", "metric": "validated_group_agreement", "category": "ALL", "numerator": eq,
                         "denominator": len(d), "value": eq / len(d), "status": "STRUCTURAL_VALIDITY_ONLY"})
        for i in d.index[a.ne(b)]:
            disagreements.append({"packet_id": d.at[i, "packet_id"], "question": f"Q{n}", "reviewer1": a[i], "reviewer2": b[i]})
    save(pd.DataFrame(rows), "REVIEWER_AGREEMENT_RESULTS.csv")
    save(pd.DataFrame(conf), "evidence/REVIEWER_CONFUSION_MATRICES.csv")
    save(pd.DataFrame(disagreements, columns=["packet_id", "question", "reviewer1", "reviewer2"]), "REVIEWER_DISAGREEMENT_LEDGER.csv")
    return pd.DataFrame(rows)


def ratio(a, b):
    return a / b if b else np.nan


def exact_ci(k, n, alpha=.05):
    if not n:
        return np.nan, np.nan
    return (float(beta.ppf(alpha / 2, k, n - k + 1)) if k else 0.,
            float(beta.ppf(1 - alpha / 2, k + 1, n - k)) if k < n else 1.)


def metric_counts(tp, fp, fn, tn):
    n = tp + fp + fn + tn
    return {"precision": (tp, tp + fp), "recall": (tp, tp + fn),
            "specificity": (tn, tn + fp), "false_positive_rate": (fp, fp + tn),
            "false_negative_rate": (fn, fn + tp), "class_prevalence": (tp + fn, n),
            "accuracy": (tp + tn, n)}


def binary_metrics(pred, truth, scope, gate, reference, evidence_unavailable=None):
    pred, truth = np.asarray(pred, bool), np.asarray(truth, object)
    m = np.isin(truth, ["YES", "NO"])
    y = truth == "YES"
    tp, fp, fn, tn = [int(v.sum()) for v in [pred & y & m, pred & ~y & m, ~pred & y & m, ~pred & ~y & m]]
    base = {"population": scope, "gate": gate, "reference": reference, "TP": tp, "FP": fp, "FN": fn, "TN": tn,
            "total_records": len(truth), "decisive_n": int(m.sum()), "abstention_n": int((~m).sum()),
            "evidence_unavailable_n": int(np.asarray(evidence_unavailable, bool).sum()) if evidence_unavailable is not None else "",
            "inference": "SAMPLE_ONLY; IN_SAMPLE_DEVELOPMENT" if scope.startswith("REGISTRY") else "SAMPLE_ONLY; STRATIFIED_SELECTED_HELDOUT"}
    rows = []
    for name, (k, n) in metric_counts(tp, fp, fn, tn).items():
        lo, hi = exact_ci(k, n)
        rows.append({**base, "metric": name, "numerator": k, "denominator": n,
                     "value": ratio(k, n) if n else "NOT_ESTIMABLE", "ci95_lo": lo, "ci95_hi": hi,
                     "ci_method": "CLOPPER_PEARSON_BINOMIAL_DESCRIPTIVE_NOT_DESIGN_WEIGHTED", "status": "DEFINED" if n else "NOT_ESTIMABLE"})
    for name, value, num, den in [
        ("F1", ratio(2 * tp, 2 * tp + fp + fn), 2 * tp, 2 * tp + fp + fn),
        ("balanced_accuracy", (ratio(tp, tp + fn) + ratio(tn, tn + fp)) / 2, "", ""),
        ("decisive_coverage", ratio(int(m.sum()), len(m)), int(m.sum()), len(m)),
        ("abstention_rate", ratio(int((~m).sum()), len(m)), int((~m).sum()), len(m))]:
        rows.append({**base, "metric": name, "numerator": num, "denominator": den,
                     "value": value if np.isfinite(value) else "NOT_ESTIMABLE", "ci95_lo": np.nan, "ci95_hi": np.nan,
                     "ci_method": "NOT_ESTIMATED", "status": "DEFINED" if np.isfinite(value) else "NOT_ESTIMABLE"})
    # Sharp marginal metric bounds across arbitrary assignments to unknown truths.
    up, un = int((pred & ~m).sum()), int((~pred & ~m).sum())
    bounds = {"precision": (ratio(tp, tp + fp + up), ratio(tp + up, tp + fp + up)),
              "recall": (ratio(tp, tp + fn + un), ratio(tp + up, tp + up + fn)),
              "F1": (ratio(2 * tp, 2 * tp + fp + fn + up + un), ratio(2 * (tp + up), 2 * (tp + up) + fp + fn)),
              "specificity": (ratio(tn, tn + fp + up), ratio(tn + un, tn + un + fp))}
    for name, (lo, hi) in bounds.items():
        # A possible all-negative truth means recall is undefined for that assignment.
        rows.append({**base, "metric": name + "_unknown_truth_bounds", "numerator": "", "denominator": "",
                     "value": "PARTIALLY_IDENTIFIED", "ci95_lo": lo, "ci95_hi": hi,
                     "ci_method": "IDENTIFICATION_BOUNDS_NOT_CONFIDENCE_INTERVAL", "status": "MAY_INCLUDE_UNDEFINED_ASSIGNMENTS" if tp + fn == 0 and name == "recall" else "BOUNDED"})
    return pd.DataFrame(rows), base


def hypergeom_interval(N, n, x, alpha):
    """Equal-tail inversion for a fixed SRSWOR stratum total, including zero hits."""
    possible = np.arange(x, N - n + x + 1)
    lower_ok = hypergeom.sf(x - 1, N, possible, n) >= alpha / 2
    upper_ok = hypergeom.cdf(x, N, possible, n) >= alpha / 2
    return int(possible[lower_ok][0]), int(possible[upper_ok][-1])


def ht_estimates(ho, strata):
    records, summaries = [], []
    # A reviewer projection is useful, but is not a source-adjudicated truth estimate.
    defs = {"REVIEWER_LITERAL_YES": ho.human_consensus.eq("YES"),
            "SUPPORTED_YES_LOWER_COMPLETION": ho.supported_label.eq("YES"),
            "POSSIBLE_YES_UPPER_COMPLETION": ho.supported_label.ne("NO")}
    for label, hit in defs.items():
        total, variance, simultaneous_lo, simultaneous_hi = 0., 0., 0, 0
        for s in strata.itertuples():
            mask = ho.market.eq(s.market) & ho.stratum.eq(s.stratum)
            n, N, y = int(mask.sum()), int(s.population_n), int(hit[mask].sum())
            assert n == int(s.sample_n) and 1 < n <= N
            p = y / n
            var = N ** 2 * (1 - n / N) * p * (1 - p) / (n - 1)
            lo, hi = hypergeom_interval(N, n, y, .05 / len(strata))
            cplo, cphi = exact_ci(y, n)
            records.append({"estimand": label, "market": s.market, "stratum": s.stratum, "N_h": N, "n_h": n,
                            "inclusion_probability": n / N, "weight": N / n, "human_yes": int((mask & ho.human_consensus.eq("YES")).sum()),
                            "human_no": int((mask & ho.human_consensus.eq("NO")).sum()),
                            "human_unsure": int((mask & ho.human_consensus.eq("UNSURE")).sum()),
                            "screened_unresolved": int((mask & ~ho.supported_label.isin(["YES", "NO"])).sum()),
                            "scenario_hits": y, "HT_contribution": N * p, "variance_fpc": var, "fpc": 1 - n / N,
                            "binomial_cp95_lo": cplo, "binomial_cp95_hi": cphi,
                            "simultaneous_hypergeom95_total_lo": lo, "simultaneous_hypergeom95_total_hi": hi})
            total += N * p
            variance += var
            simultaneous_lo += lo
            simultaneous_hi += hi
        se = np.sqrt(variance)
        summaries.append({"estimand": label, "HT_scenario_total": total, "variance_fpc_observed": variance,
                          "SE_observed": se, "normal95_lo": max(0, total - 1.95996398454 * se),
                          "normal95_hi": min(int(strata.population_n.sum()), total + 1.95996398454 * se),
                          "simultaneous_hypergeom95_lo": simultaneous_lo, "simultaneous_hypergeom95_hi": simultaneous_hi,
                          "sample_n": len(ho), "population_N": int(strata.population_n.sum()), "sample_hits": int(hit.sum()),
                          "status": "SCENARIO_NOT_FINAL_TRUTH_POINT_ESTIMATE", "variance_warning": "Zero-hit plug-in variance is zero; use simultaneous finite-population interval for uncertainty"})
    a = pd.DataFrame(summaries)
    b = pd.DataFrame(records)
    return a, b
