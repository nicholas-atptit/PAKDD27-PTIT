"""Gate logic: QC4 canonicalisation, QC7 price clock, QC6 discontinuities, QC9 boundaries."""
from __future__ import annotations

import pandas as pd
import pytest

from vdq import price_qc, registry_qc as rq
from vdq.pipeline import effective_session


def test_qc4_groups_an_identical_headline_and_keeps_the_earliest():
    params = {"canonical_rules": ["C1", "C2", "C3", "C4", "C5", "C6"], "entity_window_sessions": 120,
              "similarity_window_sessions": 20, "similarity_threshold": 0.5, "short_window_sessions": 5}
    ev = pd.DataFrame([
        dict(event_id="E1", security_id="S", market="Indonesia", effective_session=pd.Timestamp("2024-01-02"),
             event_timestamp="2024-01-02", headline="Alleged default on bond coupon", family="DEFAULT_DISTRESS"),
        dict(event_id="E2", security_id="S", market="Indonesia", effective_session=pd.Timestamp("2024-01-04"),
             event_timestamp="2024-01-04", headline="Alleged default on bond coupon ", family="DEFAULT_DISTRESS"),
    ])
    cal = {"Indonesia": pd.DatetimeIndex(pd.bdate_range("2024-01-01", periods=10))}
    idx = {"Indonesia": {d: i for i, d in enumerate(cal["Indonesia"])}}
    out = rq.canonicalize(ev, idx, params).set_index("event_id")
    assert out.loc["E1", "canonical_event_id"] == "E1"
    assert out.loc["E2", "canonical_event_id"] == "E1"
    assert out.loc["E1", "group_role"] == "CANONICAL"
    assert out.loc["E2", "group_role"] == "DUPLICATE_OR_UPDATE"
    assert out.loc["E2", "canonicalization_rule"].startswith("C1")


def test_qc4_c5_links_a_result_notice_to_the_earlier_decision():
    params = {"canonical_rules": ["C1", "C2", "C3", "C4", "C5", "C6"], "entity_window_sessions": 120,
              "similarity_window_sessions": 20, "similarity_threshold": 0.95, "short_window_sessions": 0}
    ev = pd.DataFrame([
        dict(event_id="E1", security_id="S", market="Indonesia", effective_session=pd.Timestamp("2024-01-02"),
             event_timestamp="2024-01-02", headline="Court judgment orders issuer to pay penalty",
             family="LEGAL_LITIGATION"),
        dict(event_id="E2", security_id="S", market="Indonesia", effective_session=pd.Timestamp("2024-01-09"),
             event_timestamp="2024-01-09", headline="Clarification of the court judgment penalty",
             family="LEGAL_LITIGATION"),
    ])
    cal = {"Indonesia": pd.DatetimeIndex(pd.bdate_range("2024-01-01", periods=20))}
    idx = {"Indonesia": {d: i for i, d in enumerate(cal["Indonesia"])}}
    out = rq.canonicalize(ev, idx, params).set_index("event_id")
    assert out.loc["E2", "canonical_event_id"] == "E1"
    assert out.loc["E2", "canonicalization_rule"] in {"C4_TOKEN_SIMILARITY_UPDATE_CHAIN",
                                                      "C5_RESULT_OR_CLARIFICATION_OF_EARLIER_EVENT"}


def test_qc4_does_not_merge_across_securities():
    params = {"canonical_rules": ["C1"], "entity_window_sessions": 120,
              "similarity_window_sessions": 20, "similarity_threshold": 0.5, "short_window_sessions": 5}
    ev = pd.DataFrame([
        dict(event_id="E1", security_id="S1", market="Indonesia", effective_session=pd.Timestamp("2024-01-02"),
             event_timestamp="2024-01-02", headline="Same headline", family="DEFAULT_DISTRESS"),
        dict(event_id="E2", security_id="S2", market="Indonesia", effective_session=pd.Timestamp("2024-01-02"),
             event_timestamp="2024-01-02", headline="Same headline", family="DEFAULT_DISTRESS"),
    ])
    cal = {"Indonesia": pd.DatetimeIndex(pd.bdate_range("2024-01-01", periods=10))}
    idx = {"Indonesia": {d: i for i, d in enumerate(cal["Indonesia"])}}
    out = rq.canonicalize(ev, idx, params).set_index("event_id")
    assert out.loc["E1", "canonical_event_id"] == "E1"
    assert out.loc["E2", "canonical_event_id"] == "E2"


def test_qc7_stale_run_needs_both_zero_volume_and_unchanged_close(panel, params):
    out = price_qc.classify(panel, params)
    a = out[out.security_id == "SEC-A"].sort_values("date").reset_index(drop=True)
    stale = a[a.validity_class.eq("STALE_OR_PROVIDER_CARRIED")]
    assert len(stale) == 5, "exactly the five zero-volume unchanged sessions are stale"
    assert set(stale.validity_reason) == {"ZERO_VOLUME_UNCHANGED_RUN_GE_5"}
    # a single zero-volume session is not stale: it stays clock-eligible with limited evidence
    assert a.loc[19, "validity_class"] == "VALID_TRADED_OBSERVATION"
    assert a.loc[19, "clock_eligible"]


def test_qc6_flags_the_post_stale_run_discontinuity_and_excludes_it_from_the_clock(panel, params):
    out = price_qc.classify(panel, params)
    a = out[out.security_id == "SEC-A"].sort_values("date").reset_index(drop=True)
    disc = a[a.validity_class.eq("CORPORATE_ACTION_UNRESOLVED")]
    assert len(disc) == 1
    assert disc.iloc[0].validity_reason == "DISCONTINUITY_AFTER_NONTRADING_OR_GAP"
    assert not bool(disc.iloc[0].clock_eligible)


def test_qc7_clean_series_is_fully_clock_eligible(panel, params):
    out = price_qc.classify(panel, params)
    b = out[out.security_id == "SEC-B"]
    assert (b.validity_class == "VALID_TRADED_OBSERVATION").all()
    assert b.clock_eligible.all()


def test_effective_session_obeys_the_market_cutoff():
    cal = pd.DatetimeIndex(pd.bdate_range("2024-01-01", periods=10))
    cut = {"Indonesia": ["Asia/Jakarta", "16:00"]}
    # A date-only record has no intraday time, so the frozen rule places it on the next
    # session rather than assuming it was announced before the close.
    assert effective_session("Indonesia", "2024-01-03", "DATE", cal, cut) == pd.Timestamp("2024-01-04")
    # an explicit timestamp before the close stays on the same session
    ts2 = pd.Timestamp("2024-01-03 09:30")
    assert effective_session("Indonesia", ts2, "TIMESTAMP", cal, cut) == pd.Timestamp("2024-01-03")
    # an explicit timestamp after the close moves to the next trading session
    ts = pd.Timestamp("2024-01-03 18:30")
    assert effective_session("Indonesia", ts, "TIMESTAMP", cal, cut) == pd.Timestamp("2024-01-04")


def test_qc9_boundary_is_the_next_strictly_later_session(registry):
    from e4_measure import boundaries
    ev = registry
    keep = pd.Series(True, index=ev.index)
    b = boundaries(ev, keep, strictly_later=True)
    assert b["E-A1"][0] == pd.Timestamp("2024-01-15")
    assert b["E-A1"][1] == "E-A2"
    assert pd.isna(b["E-A2"][0])
