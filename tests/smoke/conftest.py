"""Shared synthetic fixtures for the MODE A smoke test.

No restricted input is read here. The fixtures deliberately exercise the *edge*
semantics the paper depends on: zero-volume carry-forward, post-stale-run
discontinuities, duplicate disclosures, next-shock censoring, price-discontinuity
censoring and administrative-end censoring.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

import pandas as pd
import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "src" / "release"))

# `common` resolves every path from VDQ_WORKSPACE and needs config/run_v1.json to
# exist before import. The smoke workspace is synthetic and contains no data.
WS = Path(tempfile.mkdtemp(prefix="pakdd27_smoke_"))
(WS / "config").mkdir(parents=True, exist_ok=True)
(WS / "config" / "run_v1.json").write_text(json.dumps({
    "version": "SMOKE-FIXTURE",
    "repository": str(WS),
    "workspace": str(WS),
    "source_reconciliation": str(WS),
    "human_release": str(WS),
    "historical": str(WS),
    "human_workbook": str(WS / "label.xlsx"),
}), encoding="utf-8")
os.environ["VDQ_WORKSPACE"] = str(WS)
os.environ.setdefault("VDQ_REPOSITORY", str(WS))
os.environ.setdefault("VDQ_SOURCE_ONTOLOGY", str(WS))
os.environ.setdefault("VDQ_HUMAN_RELEASE", str(WS))
os.environ.setdefault("VDQ_HISTORICAL", str(WS))


@pytest.fixture(scope="session")
def workspace() -> Path:
    return WS


@pytest.fixture(scope="session")
def params() -> dict:
    """The frozen VDQ-QC-1.1.0 parameter set, reduced to what the gates read."""
    return {
        "ruleset_version": "VDQ-QC-1.1.0",
        "stale_run_min_sessions": 5,
        "stale_run_robustness_grid": [2, 3, 5, 10, 20],
        "discontinuity_abs_return": 0.5,
        "suspension_evidence_days": 30,
        "reference_max_staleness_sessions": 5,
        "entity_window_sessions": 120,
        "similarity_window_sessions": 20,
        "similarity_threshold": 0.5,
        "horizons": [20, 40, 60, 100],
        "relapse_window": 20,
        "relapse_threshold": 0.95,
        "canonical_rules": ["C1", "C2", "C3", "C4", "C5", "C6"],
        "short_window_sessions": 5,
        "cluster_bootstrap_reps": 2000,
        "random_seed": 20261101,
        "timing_cutoffs_local": {
            "Indonesia": ["Asia/Jakarta", "16:00"],
            "Malaysia": ["Asia/Kuala_Lumpur", "17:00"],
            "Thailand": ["Asia/Bangkok", "16:30"],
            "Vietnam": ["Asia/Ho_Chi_Minh", "15:00"],
        },
    }


def business_days(start: str, n: int) -> pd.DatetimeIndex:
    return pd.bdate_range(start=start, periods=n)


@pytest.fixture(scope="session")
def panel() -> pd.DataFrame:
    """Three synthetic securities on one 40-session calendar.

    SEC-A  declining prices with a five-session zero-volume carry-forward run, then a
           3x post-run jump that QC6 must flag as an unresolved corporate action.
    SEC-B  clean rising series: always recovers.
    SEC-C  clean falling series: never recovers and has no later event.
    """
    dates = business_days("2024-01-01", 40)
    rows = []

    closed = None
    for i, d in enumerate(dates):
        if i < 20:
            closed = 100.0 - 0.5 * i
            vol = 1000.0
        elif i < 25:
            vol = 0.0                     # zero volume, unchanged close -> stale run
        else:
            closed = 3.0 * (100.0 - 0.5 * 19) + (i % 5)   # 3x level after the run
            vol = 900.0
        rows.append(dict(security_id="SEC-A", market="Indonesia", ticker="AAA", date=d,
                         analysis_close=closed, raw_close=closed, raw_volume=vol,
                         corporate_action_flag=False, safe_for_recovery=True))

    for i, d in enumerate(dates):
        level = 50.0 + 0.5 * i
        rows.append(dict(security_id="SEC-B", market="Indonesia", ticker="BBB", date=d,
                         analysis_close=level, raw_close=level, raw_volume=500.0,
                         corporate_action_flag=False, safe_for_recovery=True))

    for i, d in enumerate(dates):
        level = 80.0 - 0.2 * i
        rows.append(dict(security_id="SEC-C", market="Indonesia", ticker="CCC", date=d,
                         analysis_close=level, raw_close=level, raw_volume=700.0,
                         corporate_action_flag=False, safe_for_recovery=True))

    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"])
    return df.sort_values(["security_id", "date"]).reset_index(drop=True)


@pytest.fixture(scope="session")
def registry() -> pd.DataFrame:
    """A synthetic event table with every column `select_members` and `measure` read."""

    def ev(eid, sid, ticker, ts, session, uid, **kw):
        base = dict(
            event_id=eid, security_id=sid, ticker=ticker, market="Indonesia",
            event_date=str(pd.Timestamp(ts).date()), event_timestamp=pd.Timestamp(ts),
            timestamp_precision="DATE", effective_session=pd.Timestamp(session),
            underlying_event_id=uid, source_qualifying_record=True, group_role="CANONICAL",
            reason_code="", event_instrument="LISTED_SHARE", corrected_family="LEGAL_LITIGATION",
            family="LEGAL_LITIGATION", analysis_episode_id=f"EP-{eid}", evidence_tier="SOURCE_DOCUMENT",
            frozen_rights_event=False, rights_event=False, original_registry_member=True,
            frozen_next_session="", underlying_event_validity="VALID", strict_source_confirmed=True,
            source_hash=f"DOC-{eid}", group_has_baseline=True,
            materiality_status="EXPLICIT_FINANCING_RISK_CHANGE",
            realization_status="REALIZED_ISSUER_EVENT", canonical_event_id=eid,
        )
        base.update(kw)
        return base

    return pd.DataFrame([
        # SEC-A: two events -> the first window is censored by the next primary shock
        ev("E-A1", "SEC-A", "AAA", "2024-01-05", "2024-01-08", "U-A1"),
        ev("E-A2", "SEC-A", "AAA", "2024-01-12", "2024-01-15", "U-A2"),
        # SEC-B: recovers at the first post-event observation
        ev("E-B1", "SEC-B", "BBB", "2024-01-10", "2024-01-11", "U-B1"),
        # SEC-C: never recovers, no later event -> administrative-end censoring
        ev("E-C1", "SEC-C", "CCC", "2024-01-15", "2024-01-16", "U-C1"),
        # a non-qualifying record that must never enter the outcome cohort
        ev("E-X1", "SEC-B", "BBB", "2024-01-20", "2024-01-22", "U-X1",
           source_qualifying_record=False, underlying_event_validity="NOT_ELIGIBLE",
           reason_code="NOT_ELIGIBLE_UNDERLYING_EVENT"),
    ])
