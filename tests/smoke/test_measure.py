"""End-to-end measurement on synthetic data: censoring, MRL from paths, determinism."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from vdq import price_qc, pipeline


@pytest.fixture(scope="module")
def measured(panel, registry, params):
    from e4_measure import measure

    prices = price_qc.classify(panel, params)
    cal = price_qc.market_calendars(prices)
    pos = {m: {d: i for i, d in enumerate(c)} for m, c in cal.items()}
    ctx = pipeline.Context(events=registry, prices=prices, calendars=cal, session_pos=pos, params=params)
    return measure(ctx, registry, "MAIN", None)


def _row(res, eid):
    return res["outcomes"].set_index("event_id").loc[eid]


def test_only_qualifying_records_enter_the_outcome_cohort(measured):
    ids = set(measured["outcomes"].event_id)
    assert ids == {"E-A1", "E-A2", "E-B1", "E-C1"}
    assert "E-X1" not in ids
    coh = measured["cohort"].set_index("event_id")
    assert coh.loc["E-X1", "outcome_eligible"] == False  # noqa: E712
    assert coh.loc["E-X1", "exclusion_reason"] != ""


def test_next_primary_shock_censors_the_first_sec_a_window(measured):
    r = _row(measured, "E-A1")
    assert r.censor == "NEXT_PRIMARY_SHOCK"
    assert r.recovered == False  # noqa: E712
    assert pd.Timestamp(r.boundary) == pd.Timestamp("2024-01-15")


def test_price_discontinuity_censors_the_second_sec_a_window(measured):
    r = _row(measured, "E-A2")
    assert r.censor == "PRICE_DISCONTINUITY"
    assert pd.notna(r.reference_price) and r.reference_price > 0


def test_administrative_end_censors_an_unbounded_non_recovering_path(measured):
    r = _row(measured, "E-C1")
    assert r.censor == "ADMINISTRATIVE_END"
    assert pd.isna(r.boundary)


def test_recovery_on_the_first_post_event_observation(measured):
    r = _row(measured, "E-B1")
    assert r.recovered == True  # noqa: E712
    assert r.censor == ""
    assert int(r.rec_obs) == 1


def test_mrl_is_recomputable_from_the_retained_path(measured):
    paths = measured["paths"]
    outs = measured["outcomes"].set_index("event_id")
    assert len(paths) > 0
    for eid, g in paths.groupby("event_id"):
        ref = float(outs.loc[eid, "reference_price"])
        recomputed = float((g.sort_values("clock_index").analysis_close.to_numpy(float) / ref - 1).min())
        assert recomputed == pytest.approx(float(outs.loc[eid, "mrl_full"]), abs=1e-12)


def test_stale_and_discontinuous_rows_never_enter_a_path(measured):
    paths = measured["paths"]
    assert not paths.validity_class.eq("STALE_OR_PROVIDER_CARRIED").any()
    assert not paths.validity_class.eq("CORPORATE_ACTION_UNRESOLVED").any()


def test_window_rule_holds(measured):
    coh = measured["cohort"].set_index("event_id")
    paths = measured["paths"]
    for eid, g in paths.groupby("event_id"):
        c = coh.loc[eid]
        assert (g.date > pd.Timestamp(c.effective_session)).all()
        if pd.notna(c.boundary):
            assert (g.date < pd.Timestamp(c.boundary)).all()


def test_measure_is_deterministic(panel, registry, params):
    from e4_measure import measure

    prices = price_qc.classify(panel, params)
    cal = price_qc.market_calendars(prices)
    pos = {m: {d: i for i, d in enumerate(c)} for m, c in cal.items()}
    ctx = pipeline.Context(events=registry, prices=prices, calendars=cal, session_pos=pos, params=params)
    a = measure(ctx, registry, "MAIN", None)
    b = measure(ctx, registry, "MAIN", None)
    assert a["outcomes"].equals(b["outcomes"]), "measure() must be bit-reproducible in-process"
    assert a["paths"].equals(b["paths"])
    assert a["cohort"].equals(b["cohort"])


def test_gate_removal_changes_the_measured_result(panel, registry, params):
    """An ablation must actually do something: removing QC6 cannot leave paths identical."""
    from e4_measure import measure

    prices = price_qc.classify(panel, params)
    cal = price_qc.market_calendars(prices)
    pos = {m: {d: i for i, d in enumerate(c)} for m, c in cal.items()}
    ctx = pipeline.Context(events=registry, prices=prices, calendars=cal, session_pos=pos, params=params)
    base = measure(ctx, registry, "MAIN", None)
    abl = measure(ctx, registry, "MAIN", "corp_action")
    assert abl["summary"]["path_obs_total"] != base["summary"]["path_obs_total"]


def test_summary_reports_identification_instead_of_a_zero(measured):
    s = measured["summary"]
    assert s["n"] == 4
    assert s["securities"] == 3
    assert s["recovered_at_obs1"] == 1
    for h in (20, 40, 60, 100):
        if not s[f"km_rec_{h}_identifiable"]:
            assert np.isnan(s[f"km_rec_{h}"]), f"km_rec_{h} must be NaN when not identified"
