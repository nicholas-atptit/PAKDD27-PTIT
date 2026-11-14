"""Estimator definitions: MRL, first-passage recovery, Kaplan-Meier, RMST, relapse.

Every expected value here is derived by hand from the published definition in
`vdq/estimands.py`, not from a stored output.
"""
from __future__ import annotations

import numpy as np
import pytest

from vdq import estimands as es


def test_path_outcome_mrl_bottom_and_recovery():
    closes = np.array([95.0, 90.0, 80.0, 100.0, 99.0])
    d = es.path_outcome(closes, ref=100.0)
    # relative losses: -5 %, -10 %, -20 %, 0 %, -1 %
    assert d["mrl_full"] == pytest.approx(-0.2, abs=1e-15)
    assert d["t_bottom"] == 3                 # 1-based index of the minimum
    assert d["recovered"] is True
    assert d["rec_obs"] == 4                  # first close >= reference
    assert d["duration"] == 4
    assert d["c_full"] == 5
    assert d["first_obs_rel"] == pytest.approx(-0.05, abs=1e-15)


def test_path_outcome_horizon_mrls_truncate_not_interpolate():
    closes = np.array([95.0, 90.0, 80.0, 70.0])
    d = es.path_outcome(closes, ref=100.0)
    assert d["mrl_20"] == pytest.approx(-0.30, abs=1e-15)
    assert d["mrl_40"] == pytest.approx(-0.30, abs=1e-15)
    assert d["recovered"] is False
    assert d["duration"] == 4


def test_relapse_requires_the_full_window_before_it_is_eligible():
    # recovery at observation 4, only one further observation -> not eligible
    d = es.path_outcome(np.array([95.0, 90.0, 80.0, 100.0, 99.0]), ref=100.0)
    assert d["relapse_elig"] is False
    assert d["relapse"] is False
    assert d["post_rec_n"] == 1


def test_relapse_detected_when_price_falls_below_threshold_after_recovery():
    closes = np.array([95.0, 80.0, 100.0] + [94.0] * 21)
    d = es.path_outcome(closes, ref=100.0, relapse_window=20, relapse_threshold=0.95)
    assert d["recovered"] is True and d["rec_obs"] == 3
    assert d["relapse_elig"] is True
    assert d["relapse"] is True


def test_km_curve_matches_hand_computation():
    c = es.km([1, 2, 3], [1, 1, 0])
    assert list(c.time) == [1, 2, 3]
    assert list(c.n_risk) == [3, 2, 1]
    assert list(c.events) == [1, 1, 0]
    assert c.S.tolist() == pytest.approx([2 / 3, 1 / 3, 1 / 3], abs=1e-15)
    assert c.greenwood_sum.tolist() == pytest.approx([1 / 6, 1 / 6 + 1 / 2, 1 / 6 + 1 / 2], abs=1e-15)


def test_rmst_is_the_area_under_the_step_function():
    c = es.km([1, 2, 3], [1, 1, 0])
    # S: 1 on [0,1), 2/3 on [1,2), 1/3 on [2,3)
    assert es.rmst(c, 2) == pytest.approx(1.0 + 2 / 3, abs=1e-15)
    assert es.rmst(c, 3) == pytest.approx(1.0 + 2 / 3 + 1 / 3, abs=1e-15)
    # past the last event the curve is flat, so the area keeps growing at S(t_max)
    assert es.rmst(c, 4) == pytest.approx(1.0 + 2 / 3 + 1 / 3 + 1 / 3, abs=1e-15)


def test_identifiability_fails_past_a_censored_tail():
    c = es.km([1, 2, 3], [1, 1, 0])
    assert es.identifiable(c, 3) is True          # equals the largest observed time
    assert es.identifiable(c, 4) is False         # risk set exhausted by censoring
    tail = es.tail_diagnostics(c)
    assert tail["risk_set_exhausted_by"] == "CENSORING_WITH_POSITIVE_SURVIVAL"
    assert tail["t_max_type"] == "CENSORING"


def test_identifiable_when_survival_reaches_zero():
    c = es.km([1, 2], [1, 1])
    assert float(c.S.iloc[-1]) == 0.0
    assert es.identifiable(c, 999) is True


def test_summarize_marks_recovery_not_identified_instead_of_zero():
    import pandas as pd

    o = pd.DataFrame({
        # one recovery at obs 1, one administrative censoring at obs 25
        "duration": [1, 25], "recovered": [True, False], "security_id": ["S1", "S2"],
        "censor": ["", "ADMINISTRATIVE_END"], "rec_obs": [1.0, np.nan],
        "mrl_full": [-0.1, -0.2], "t_bottom": [1, 2], "relapse": [False, False],
        "relapse_elig": [False, False], "c_full": [1, 25],
        "mrl_20": [-0.1, -0.2], "mrl_40": [-0.1, -0.2], "mrl_60": [-0.1, -0.2], "mrl_100": [-0.1, -0.2],
    })
    s = es.summarize(o)
    assert s["n"] == 2 and s["recoveries"] == 1 and s["censored"] == 1
    # one event out of two at risk at t=1 => S(20) = 0.5
    assert s["km_rec_20_identifiable"] is True
    assert s["km_rec_20"] == pytest.approx(0.5, abs=1e-15)
    # h=100 exceeds the largest observed time and S is still positive -> not identified
    assert s["km_rec_100_identifiable"] is False
    assert np.isnan(s["km_rec_100"]), "a non-identified estimand must stay NaN, never 0"
    # S=1 on [0,1) then 0.5 on [1,25): 1*1 + 0.5*24 = 13
    assert s["rmst_to_t_max"] == pytest.approx(13.0, abs=1e-12)
    assert np.isnan(s["rmst100"])
    assert s["rmst100_identifiable"] is False


def test_cluster_bootstrap_is_seeded_and_counts_nonidentified_draws():
    import pandas as pd

    o = pd.DataFrame({
        "duration": [1.0, 2.0, 5.0, 5.0], "recovered": [True, True, False, False],
        "security_id": ["S1", "S2", "S3", "S4"], "censor": ["", "", "ADMINISTRATIVE_END", "ADMINISTRATIVE_END"],
        "rec_obs": [1.0, 2.0, np.nan, np.nan], "mrl_full": [-0.1, -0.2, -0.3, -0.4],
        "t_bottom": [1, 1, 2, 2], "relapse": [False] * 4, "relapse_elig": [False] * 4, "c_full": [1, 2, 5, 5],
    })
    a = es.cluster_bootstrap(o, reps=200, seed=2026110301, horizon=100)
    b = es.cluster_bootstrap(o, reps=200, seed=2026110301, horizon=100)
    assert a["rec_ci"] == b["rec_ci"], "same seed must give the same interval"
    assert a["reps"] == 200 and a["seed"] == 2026110301
    assert 0 <= a["rec_draws_not_identified"] <= 200
