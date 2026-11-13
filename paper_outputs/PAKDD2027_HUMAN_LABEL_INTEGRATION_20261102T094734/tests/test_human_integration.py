"""Additional real-data and SYNTHETIC mechanism tests, extending the intact 19 tests."""
from pathlib import Path
import json
import re
import sys

import numpy as np
import pandas as pd
import pytest
from scipy.stats import hypergeom

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from human_core import *
sys.path.insert(0, str(ROOT / "historical_source"))
from vdq import estimands as es


@pytest.fixture(scope="module")
def actual():
    return read(ROOT / "HUMAN_AI_LABEL_COMPARISON.csv")


def test_packet_identity_and_all_metadata_unchanged(actual):
    b = read(CLOSE / "human_adjudication_packet/HUMAN_ADJUDICATION_PACKET_BLINDED.csv").set_index("packet_id")
    assert actual.packet_id.is_unique and set(actual.packet_id) == set(b.index)
    for c in list(b)[:7]:
        assert actual[c].tolist() == b.loc[actual.packet_id, c].tolist()


def test_reviewer_parsing_and_q6_byte_preservation(actual):
    workbook = pd.read_excel(ROOT / "inputs/label.xlsx", dtype=str, keep_default_na=False)
    for rv in (1, 2):
        for n in range(1, 7):
            assert actual[q(n, rv)].tolist() == workbook[q(n, rv)].tolist()


def test_ontology_values_and_human_ai_separation(actual):
    for rv in (1, 2):
        assert actual[q(2, rv)].isin(FAMILIES).all()
        for n in (1, 3, 4):
            assert actual[q(n, rv)].isin(VALID).all()
    key = read(CLOSE / "human_adjudication_packet/HUMAN_ADJUDICATION_KEY_SEALED_DO_NOT_SHARE_WITH_REVIEWERS.csv").set_index("packet_id")
    assert actual.ai_label.tolist() == key.loc[actual.packet_id, "ai_label"].tolist()
    assert actual.adjudicator_final_label.eq("").all()


def test_unsure_is_never_replaced_with_negative(actual):
    u = actual[actual[q(1)].eq("UNSURE")]
    assert len(u) and u.human_consensus.eq("UNSURE").all()
    assert u.supported_label.eq("UNSURE").all()
    assert u.human_evidence_status.eq("HUMAN_UNSURE").all()


def test_unsupported_yes_cannot_enter_validated_cohort(actual):
    bad = actual[(actual.human_consensus == "YES") & (actual.supported_label != "YES")]
    assert len(bad) > 0
    c = read(ROOT / "HUMAN_INFORMED_EVENT_REGISTRY.csv")
    h = c[c.condition.eq("H2_HUMAN_CONSERVATIVE") & c.outcome_eligible.eq("True")]
    assert not set(bad.event_id) & set(h.event_id)


def test_kappa_identical_and_degenerate_synthetic():
    assert kappa(["YES", "NO", "UNSURE"], ["YES", "NO", "UNSURE"]) == 1
    assert np.isnan(kappa(["NO", "NO"], ["NO", "NO"]))
    assert kappa(["YES", "NO"], ["NO", "YES"]) == -1


def test_duplicate_multilinks_and_transitive_normalization_synthetic():
    x = pd.DataFrame({"packet_id": ["HA-0000", "HA-0001", "HA-0002"], "market": ["SYN"] * 3,
                      "ticker": ["SYN"] * 3, q(5): ["HA-0001", "HA-0000; HA-0002", "HA-0001"]})
    assert len(set(normalized_groups(x).values())) == 1


@pytest.mark.parametrize("link", ["HA-0000", "HA-9999", "garbage"])
def test_rejects_invalid_duplicate_links_synthetic(link):
    x = pd.DataFrame({"packet_id": ["HA-0000"], "market": ["SYN"], "ticker": ["SYN"], q(5): [link]})
    with pytest.raises(ValueError):
        normalized_groups(x)


def test_rejects_cross_security_group_synthetic():
    x = pd.DataFrame({"packet_id": ["HA-0000", "HA-0001"], "market": ["SYN"] * 2,
                      "ticker": ["A", "B"], q(5): ["HA-0001", "NONE"]})
    with pytest.raises(ValueError):
        normalized_groups(x)


def test_zero_denominators_not_zero_and_abstentions_not_negatives_synthetic():
    a, b = binary_metrics([False, False], ["NO", "UNSURE"], "SYN", "SYN", "SYN")
    assert b["TN"] == 1 and b["FN"] == 0 and b["decisive_n"] == 1 and b["abstention_n"] == 1
    assert a.set_index("metric").loc["recall", "value"] == "NOT_ESTIMABLE"
    assert a.set_index("metric").loc["precision", "value"] == "NOT_ESTIMABLE"


def test_f1_zero_when_errors_but_no_true_positive_synthetic():
    a, _ = binary_metrics([True, False], ["NO", "YES"], "SYN", "SYN", "SYN")
    assert a.set_index("metric").loc["F1", "value"] == 0


def test_strata_and_inclusion_weights_actual():
    d = read(ROOT / "HUMAN_FALSE_NEGATIVE_LEDGER.csv")
    s = pd.read_csv(HIST / "evidence/HELDOUT_STRATA.csv")
    assert len(d) == len(read(HIST / "evidence/HELDOUT_SAMPLE_KEY.csv"))
    assert d.event_id.is_unique
    for r in s.itertuples():
        g = d[(d.market == r.market) & (d.stratum == r.stratum)]
        assert len(g) == r.sample_n
        assert np.allclose(g.sampling_weight.astype(float), r.population_n / r.sample_n)
        assert np.isclose(g.sampling_weight.astype(float).sum(), r.population_n)


def test_ht_recomputed_independently_and_unsampled_excluded():
    d = read(ROOT / "HUMAN_FALSE_NEGATIVE_LEDGER.csv")
    t = pd.read_csv(ROOT / "HUMAN_WEIGHTED_FALSE_EXCLUSION_ESTIMATES.csv").set_index("estimand")
    assert np.isclose(t.loc["REVIEWER_LITERAL_YES", "HT_scenario_total"], d.loc[d.human_consensus.eq("YES"), "sampling_weight"].astype(float).sum())
    assert not d.set.ne("HELDOUT_176").any()


def test_zero_hit_stratum_has_positive_exact_upper_bound_synthetic():
    lo, hi = hypergeom_interval(1000, 12, 0, .05 / 12)
    assert lo == 0 and hi > 0
    assert hypergeom.cdf(0, 1000, hi, 12) >= .05 / 24
    assert hypergeom.cdf(0, 1000, hi + 1, 12) < .05 / 24


def test_metric_denominators_consistent_actual():
    d = pd.read_csv(ROOT / "QC_CONFUSION_MATRICES.csv")
    assert (d.TP + d.FP + d.TN + d.FN == d.decisive_n).all()
    assert (d.decisive_n + d.abstention_n == d.total_records).all()


def test_condition_event_id_uniqueness_and_alias_collapse():
    d = read(ROOT / "HUMAN_INFORMED_EVENT_REGISTRY.csv")
    assert not d.duplicated(["condition", "event_id"]).any()
    h = d[d.condition.eq("H2_HUMAN_CONSERVATIVE")]
    assert h.loc[h.outcome_eligible.eq("True"), "supported_label"].eq("YES").all()


def test_timelines_and_price_path_reconstruction_actual():
    c = pd.read_csv(ROOT / "HUMAN_INFORMED_EVENT_REGISTRY.csv", keep_default_na=False)
    o = pd.read_csv(ROOT / "HUMAN_INFORMED_EVENT_LEVEL_OUTCOMES.csv", keep_default_na=False)
    prices = pd.read_parquet(ROOT / "outputs/RECOMPUTED_PRICE_PANEL_WITH_VALIDITY.parquet")
    for condition in ["H1_HUMAN_DECISIVE_CORRECTIONS", "H2_HUMAN_CONSERVATIVE", "H3_HUMAN_UNCERTAINTY_SENSITIVITY_ALL_POSSIBLE"]:
        cc = c[c.condition.eq(condition)].set_index("event_id")
        active = cc[cc.active]
        assert active.canonical_event_id.is_unique
        for sid, g in active.groupby("security_id"):
            g = g.sort_values(["effective_session", "event_timestamp", "event_id"])
            expected = list(g.index)[1:] + [""]
            assert list(g.boundary_event_id) == expected
        for r in o[o.condition.eq(condition)].itertuples():
            e = cc.loc[r.event_id]
            assert pd.Timestamp(r.reference_date) < pd.Timestamp(e.effective_session) < pd.Timestamp(r.first_date)
            assert float(e.reference_staleness_sessions) <= 5
            if e.boundary:
                assert pd.Timestamp(r.last_date) < pd.Timestamp(e.boundary)
            g = prices[(prices.security_id == r.security_id) & prices.date.between(pd.Timestamp(r.first_date), pd.Timestamp(r.last_date)) & prices.clock_eligible]
            assert len(g) == r.c_full
            reference = prices[(prices.security_id == r.security_id) & prices.date.eq(pd.Timestamp(r.reference_date))]
            assert len(reference) == 1 and reference.clock_eligible.all()
            closes = g.analysis_close.to_numpy(float)
            assert np.isclose(r.mrl_full, np.min(closes / r.reference_price - 1))
            assert r.t_bottom == np.argmin(closes / r.reference_price - 1) + 1
            hit = np.flatnonzero(closes >= r.reference_price)
            assert r.duration == (int(hit[0]) + 1 if len(hit) else len(closes))


def test_km_risksets_and_identifiability_actual():
    o = pd.read_csv(ROOT / "HUMAN_INFORMED_EVENT_LEVEL_OUTCOMES.csv")
    k = pd.read_csv(ROOT / "HUMAN_CORRECTED_KM_CURVES.csv")
    s = pd.read_csv(ROOT / "FINAL_HUMAN_REFERENCED_RESULTS.csv").set_index("condition")
    for condition, g in o.groupby("condition"):
        curve = k[k.condition.eq(condition)]
        surv = 1.
        for r in curve.itertuples():
            n = int(g.duration.ge(r.time).sum())
            e = int((g.duration.eq(r.time) & g.recovered).sum())
            assert n == r.n_risk and e == r.events
            surv *= 1 - e / n
            assert np.isclose(surv, r.S)
        identified = g.duration.max() >= 100 or surv == 0
        assert bool(s.loc[condition, "km_rec_100_identifiable"]) == identified
        assert bool(s.loc[condition, "rmst100_identifiable"]) == identified
        if not identified:
            assert np.isnan(s.loc[condition, "km_rec_100"]) and np.isnan(s.loc[condition, "rmst100"])


def test_historical_regenerated_conditions_match_saved_release():
    o = pd.read_csv(ROOT / "HUMAN_INFORMED_EVENT_LEVEL_OUTCOMES.csv")
    files = {"B5_INTEGRATED_CORRECTED": "CORRECTED_EVENT_LEVEL_OUTCOMES.csv",
             "B5C_EVIDENCE_CONFIRMED_CORRECTIONS_ONLY": "B5C_EVENT_LEVEL_OUTCOMES.csv",
             "B6_B5_PLUS_SOURCE_SUPPORTED_FALSE_NEGATIVES": "B6_EVENT_LEVEL_OUTCOMES.csv"}
    for condition, filename in files.items():
        saved = pd.read_csv(CLOSE / "outputs" / filename).set_index("event_id")
        now = o[o.condition.eq(condition)].set_index("event_id")
        assert set(saved.index) == set(now.index)
        for c in ["mrl_full", "duration", "c_full", "t_bottom", "reference_price"]:
            assert np.allclose(saved.loc[now.index, c], now[c])


def test_no_event_specific_exclusions_in_new_code():
    pattern = re.compile(r"(?:P2A32VN|V9EVT)-[0-9a-f]{6}")
    for p in (ROOT / "scripts").glob("*.py"):
        assert not pattern.search(p.read_text(encoding="utf-8"))


def test_h4_unavailable_and_all_ablations_executed():
    d = read(ROOT / "config/CONDITION_DEFINITIONS.csv")
    assert d[d.condition.eq("H4_HUMAN_ADJUDICATED_FINAL")].status.eq("NOT_AVAILABLE").all()
    a = read(ROOT / "QC_ABLATION_HUMAN.csv")
    assert len(a) == 16 and a.condition.is_unique


def test_all_historical_bytes_unchanged():
    lock = read(ROOT / "evidence/HISTORICAL_CURRENT_STATE_LOCK.csv")
    assert all(sha(Path(r.path)) == r.sha256 for r in lock.itertuples())


def test_all_original_scientific_inputs_unchanged():
    lock = read(ROOT / "evidence/INPUT_SOURCE_HASHES.csv")
    assert all(sha(Path(r.path)) == r.sha256 for r in lock.itertuples())


def test_capital_action_is_not_automatically_a_frozen_primary_concept():
    from vdq import lexicon as lx
    found = set(lx.concepts("SYN: Implementation Result ESOP/MSOP Conversion Report"))
    assert "CAPITAL_ACTION" in found
    assert not (found & set(FAMILIES))


def test_source_screen_never_claims_underlying_documents_opened(actual):
    assert actual.underlying_document_opened_in_this_run.eq("False").all()
    assert actual[actual.local_official_record_found.eq("False")].supported_label.ne("YES").all()


def test_ablation_values_have_actual_event_outcomes():
    a = pd.read_csv(ROOT / "QC_ABLATION_HUMAN.csv")
    o = pd.read_csv(ROOT / "HUMAN_INFORMED_EVENT_LEVEL_OUTCOMES.csv")
    for r in a.itertuples():
        g = o[o.condition.eq(r.condition)]
        assert len(g) == r.n
        assert np.isclose(g.mrl_full.median(), r.mrl_full_median)


def test_consensus_is_not_final_adjudication(actual):
    assert actual.human_consensus.eq(actual[q(1)]).all()
    assert actual.adjudicator_final_label.eq("").all()
    assert actual[actual.human_evidence_status.isin(["HUMAN_SOURCE_CONFLICT", "PENDING_ADJUDICATION"])].supported_label.eq("UNRESOLVED").all()


def test_packet_alias_does_not_prove_an_earlier_event(actual):
    z = actual.set_index("packet_id")
    edges = read(ROOT / "evidence/HUMAN_DUPLICATE_LINK_AUDIT.csv")
    for r in actual[actual.human_evidence_status.eq("HUMAN_CONFIRMED_DUPLICATE_OR_UPDATE")].itertuples():
        targets = edges[(edges.packet_id == r.packet_id) & edges.source_supported_link.eq("True")].target_packet_id
        assert any(z.loc[t, "event_id"] != r.event_id and
                   pd.Timestamp(z.loc[t, "source_event_timestamp"]) <= pd.Timestamp(r.source_event_timestamp) for t in targets)


def test_inactive_supported_updates_retain_canonical_identity():
    c = read(ROOT / "HUMAN_INFORMED_EVENT_REGISTRY.csv")
    h = c[c.condition.eq("H1_HUMAN_DECISIVE_CORRECTIONS")]
    dup = h[h.canonicalization_rule.eq("HUMAN_Q5_SOURCE_SUPPORTED_INACTIVE_UPDATE")]
    assert len(dup) > 0
    assert dup.canonical_event_id.eq(dup.source_supported_human_canonical_id).all()
    assert dup.exclusion_reason.eq("DUPLICATE_OR_UPDATE").all()
    assert dup.outcome_eligible.eq("False").all()
