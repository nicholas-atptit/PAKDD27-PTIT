"""Unit, integration and regression tests for the vdq QC pipeline.

Unit tests use SYNTHETIC fixtures (clearly fabricated strings and price series written for testing);
they are never used as empirical evidence. Integration/regression tests read the frozen release.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

WS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WS))
from vdq import estimands as es  # noqa: E402
from vdq import io, lexicon as lx, pipeline as pl, price_qc, registry_qc as rq  # noqa: E402

P11 = json.load(open(WS / "config/qc_params_v1_1.json", encoding="utf-8"))


# ------------------------------- lexicon / QC2-QC3 (synthetic) -------------------------------
def test_diacritic_exact_matching_fixes_no_va_collision():
    # Synthetic reproduction of the frozen failure: accent-optional 'n[oổ]' + unbounded 'kho'
    frozen_rule = re.compile(r"(?:ch[aá]y|v[uụ]\s+n[oổ]|n[oổ]).{0,45}(?:nh[aà]\s+m[aá]y|kho|m[oỏ]|c[oơ]\s+s[oở])", re.I)
    text = "XYZ: No Va thông báo nghị quyết HĐQT về các khoản vay"
    assert frozen_rule.search(text), "synthetic fixture should reproduce the frozen false match"
    assert "PLANT_FIRE_OR_EXPLOSION" not in lx.concepts(text)
    assert "PLANT_FIRE_OR_EXPLOSION" in lx.concepts("XYZ: Thông báo về vụ nổ tại nhà máy số 2")


def test_insider_rights_trade_is_routine_but_issuer_rights_record_date_is_valid():
    ins = rq.semantic_decision("XYZ: Thông báo giao dịch quyền mua cổ phiếu của người nội bộ Nguyễn Văn A", "RIGHTS_OFFERING")
    assert ins.status == "CONFIRMED_INVALID" and ins.routine_type == "MINOR_SHAREHOLDING_NOTIFICATION"
    iss = rq.semantic_decision("XYZ: Thông báo ngày ĐKCC để thực hiện quyền mua cổ phiếu", "RIGHTS_OFFERING")
    assert iss.status == "CONFIRMED_VALID" and iss.rights_subtype == "RECORD_DATE_OR_IMPLEMENTATION_NOTICE"


def test_warrant_expiry_is_not_a_share_suspension():
    w = rq.semantic_decision("Trading Suspension and termination of listing status of ABCD-W3", "SUSPENSION_LISTING")
    assert w.status == "CONFIRMED_INVALID" and w.instrument == "WARRANT"
    s = rq.semantic_decision("ABCD - SUSPENSION OF TRADING", "SUSPENSION_LISTING")
    assert s.status == "CONFIRMED_VALID" and s.instrument == "SHARE"


def test_debt_documentation_and_rating_exception():
    assert rq.semantic_decision("XYZ: Nghị quyết HĐQT thông qua các khoản đi vay", "PLANT_FIRE_OR_EXPLOSION").routine_type == "ROUTINE_DEBT_DOCUMENTATION"
    r = rq.semantic_decision("Notification of Credit Rating Upgrade for Example Plc and Its Debentures", "CREDIT_EVENT")
    assert r.status == "CONFIRMED_VALID"


def test_rights_event_mislabelled_as_capital_action_is_reclassified():
    d = rq.semantic_decision("Deadline of Trading of Rights Issue of Example Tbk. (EXMP-R)", "CAPITAL_ACTION")
    assert d.status == "WRONG_EVENT_FAMILY" and d.corrected_family == "RIGHTS_OFFERING"


def test_family_without_supporting_concept_is_flagged():
    d = rq.semantic_decision("Appointment of a new company secretary", "PLANT_FIRE_OR_EXPLOSION")
    assert d.status == "INSUFFICIENT_EVIDENCE"


# ------------------------------- QC4 canonicalization (synthetic) -------------------------------
def _ev(rows):
    df = pd.DataFrame(rows, columns=["event_id", "security_id", "market", "effective_session", "event_timestamp", "headline", "family"])
    df["effective_session"] = pd.to_datetime(df.effective_session)
    return df


def _pos():
    cal = pd.bdate_range("2024-01-01", "2024-12-31")
    return {"Vietnam": {d: i for i, d in enumerate(cal)}}


def test_canonicalization_rules():
    ev = _ev([
        ("e1", "S1", "Vietnam", "2024-03-01", "2024-02-29T10:00", "XYZ: Thông báo chào mua công khai cổ phiếu ABC", "FORMAL_MERGER_OR_TAKEOVER"),
        ("e2", "S1", "Vietnam", "2024-03-01", "2024-02-29T11:00", "XYZ: Bản công bố thông tin về đợt chào bán", "FORMAL_MERGER_OR_TAKEOVER"),  # C2
        ("e3", "S1", "Vietnam", "2024-04-15", "2024-04-14T10:00", "XYZ: Báo cáo kết quả chào mua công khai cổ phiếu ABC", "FORMAL_MERGER_OR_TAKEOVER"),  # C3
        ("e4", "S1", "Vietnam", "2024-06-03", "2024-06-01T10:00", "XYZ: Báo cáo kết quả chào mua công khai cổ phiếu Công ty Khác", "FORMAL_MERGER_OR_TAKEOVER"),  # C5
        ("e5", "S1", "Vietnam", "2024-08-01", "2024-07-31T10:00", "XYZ: Thông báo chào mua công khai cổ phiếu DEF", "FORMAL_MERGER_OR_TAKEOVER"),
        ("e6", "S1", "Vietnam", "2024-08-02", "2024-08-01T10:00", "XYZ: Thông báo chào mua công khai cổ phiếu GHI", "FORMAL_MERGER_OR_TAKEOVER"),  # conflict
    ])
    c = rq.canonicalize(ev, _pos(), P11).set_index("event_id")
    assert c.loc["e2", "canonicalization_rule"].startswith("C2") and c.loc["e2", "canonical_event_id"] == "e1"
    assert c.loc["e3", "canonicalization_rule"].startswith("C3") and c.loc["e3", "canonical_event_id"] == "e1"
    assert c.loc["e4", "canonical_event_id"] == "e1"
    assert c.loc["e5", "group_role"] == "CANONICAL" and c.loc["e6", "group_role"] == "CANONICAL", "conflicting entity keys must not merge"
    v10 = dict(P11, canonical_rules=["C1", "C2", "C3", "C4"])
    assert rq.canonicalize(ev, _pos(), v10).set_index("event_id").loc["e4", "group_role"] == "CANONICAL"


def test_canonicalization_has_no_one_to_many_expansion():
    ev = _ev([(f"e{i}", "S1", "Vietnam", "2024-03-01", f"2024-02-29T1{i}:00", f"XYZ: thông báo {i}", "OTHER") for i in range(5)])
    c = rq.canonicalize(ev, _pos(), P11)
    assert len(c) == len(ev) and c.event_id.is_unique and c.canonical_event_id.nunique() == 1


# ------------------------------- QC7 price validity (synthetic) -------------------------------
def _series(closes, vols, start="2024-01-01"):
    d = pd.bdate_range(start, periods=len(closes))
    return pd.DataFrame({"security_id": "SYN", "market": "Thailand", "ticker": "SYN", "date": d, "analysis_close": closes,
                         "raw_volume": vols, "corporate_action_flag": False})


def test_zero_volume_alone_and_constant_price_alone_are_not_invalid():
    df = _series([10, 10, 10.5, 10.5, 11], [100, 0, 50, 200, 100])
    out = price_qc.classify(df, P11)
    assert out.clock_eligible.all()
    assert out.validity_class.iloc[1] == "VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE"
    assert out.validity_class.iloc[3] == "VALID_TRADED_OBSERVATION"  # unchanged but traded


def test_stale_run_suspension_and_discontinuity():
    closes = [10] + [10] * 7 + [25, 26]
    vols = [100] + [0] * 7 + [500, 400]
    df = _series(closes, vols)
    out = price_qc.classify(df, P11)
    assert (out.validity_class.iloc[1:8] == "STALE_OR_PROVIDER_CARRIED").all()
    assert out.validity_class.iloc[8] == "CORPORATE_ACTION_UNRESOLVED"
    ev = pd.DataFrame({"security_id": ["SYN"], "date": [df.date.iloc[3]], "kind": ["SUSPENSION"], "headline_or_description": ["synthetic"]})
    out2 = price_qc.classify(df, P11, ev)
    assert (out2.validity_class.iloc[1:8] == "SUSPENDED_NONTRADING").all()
    assert not out2.clock_eligible.iloc[1:9].any()


# ------------------------------- estimands (synthetic) -------------------------------
def test_km_rmst_and_relapse():
    c = es.km([1, 2, 2, 3], [1, 1, 0, 1])
    assert np.isclose(es.s_at(c, 1), 0.75) and np.isclose(es.s_at(c, 2), 0.5) and np.isclose(es.s_at(c, 3), 0.0)
    assert np.isclose(es.rmst(c, 3), 1 * 1 + 0.75 * 1 + 0.5 * 1)
    o = es.path_outcome(np.array([9.0, 10.0] + [9.6] * 3 + [9.4] + [10.0] * 20), 10.0)
    assert o["rec_obs"] == 2 and o["relapse"] and o["relapse_elig"]
    o2 = es.path_outcome(np.array([10.0, 9.6, 9.7]), 10.0)
    assert o2["rec_obs"] == 1 and not o2["relapse_elig"]  # incomplete follow-up, no breach


def test_km_identifiability_censoring_vs_zero_survival():
    # synthetic: last observed time is a censoring with S > 0 -> S(100) and RMST100 not identified
    c = es.km([1, 2, 5, 60], [1, 1, 1, 0])
    assert es.identifiable(c, 60) and not es.identifiable(c, 100)
    o = pd.DataFrame({"duration": [1, 2, 5, 60], "recovered": [True, True, True, False], "rec_obs": [1, 2, 5, np.nan],
                      "security_id": list("abcd"), "censor": ["", "", "", "ADMINISTRATIVE_END"], "mrl_full": [0.0] * 4,
                      "t_bottom": [1] * 4, "relapse": [False] * 4, "relapse_elig": [False] * 4, "c_full": [1, 2, 5, 60],
                      **{f"mrl_{h}": [0.0] * 4 for h in es.H}})
    s = es.summarize(o)
    assert np.isnan(s["km_rec_100"]) and not s["km_rec_100_identifiable"] and np.isnan(s["rmst100"])
    assert np.isclose(s["km_rec_100_bound_lo"], 0.75) and s["km_rec_100_bound_hi"] == 1.0
    assert np.isclose(s["rmst100_bound_hi"] - s["rmst100_bound_lo"], 0.25 * 40)
    # survival reaches zero before 100 -> identified even though no path reaches 100
    c2 = es.km([1, 2, 5, 60], [1, 1, 1, 1])
    assert es.identifiable(c2, 100) and np.isclose(es.rmst(c2, 100), es.rmst(c2, 60))


# ------------------------------- integration / regression on real data -------------------------------
@pytest.fixture(scope="module")
def ctx():
    prices = price_qc.classify(io.panel(), P11, price_qc.suspension_evidence(io.population()))
    return pl.build_context(P11, prices)


def test_qc5_effective_sessions_match_frozen(ctx):
    tm = ctx.events[ctx.events.frozen_technical_main]
    assert (tm.effective_session.dt.strftime("%Y-%m-%d") == tm.frozen_effective_session).all()


def test_b0_reproduces_frozen_release_event_by_event(ctx):
    b0 = pl.run(ctx, pl.CONDITIONS["B0_ORIGINAL_FROZEN"])
    o = b0["outcomes"].set_index("event_id")
    fz = io.frozen()["frozen_event_outcomes"].set_index("event_id")
    assert set(o.index) == set(fz.index)
    assert np.allclose(o.mrl_full, fz.loc[o.index, "maximum_reference_relative_loss_full"].astype(float))
    assert (o.duration == fz.loc[o.index, "observed_duration_full"].astype(int)).all()
    assert (o.relapse == fz.loc[o.index, "relapsed_within_20_below_95pct"].map(io.truthy)).all()
    assert b0["cohort"].exclusion_reason.value_counts().to_dict() == {"": 57, "RIGHTS_TERMS_UNAVAILABLE": 41, "ZERO_RETAINED_CLOCK": 6,
                                                                      "FROZEN_TECHNICAL_FAIL_NO_PERMITTED_SERIES": 3}


def test_b5_timeline_invariants(ctx):
    r = pl.run(ctx, pl.CONDITIONS["B5_INTEGRATED_CORRECTED"])
    coh, out = r["cohort"], r["outcomes"]
    elig = coh[coh.outcome_eligible]
    assert (pd.to_datetime(elig.reference_date) < elig.effective_session).all()
    assert (elig.reference_staleness_sessions <= P11["reference_max_staleness_sessions"]).all()
    act = coh[coh.active]
    assert act.canonical_event_id.is_unique, "one active row per canonical event"
    assert set(act.boundary_event_id.replace("", np.nan).dropna()) <= set(act.event_id), "boundaries only from active events"
    assert not (coh.active & coh.semantic_status.isin(["CONFIRMED_INVALID", "INSUFFICIENT_EVIDENCE"])).any()
    pr = ctx.prices.set_index(["security_id", "date"])
    for x in out.itertuples():
        e = coh.set_index("event_id").loc[x.event_id]
        assert pd.Timestamp(x.first_date) > e.effective_session
        if pd.notna(e.boundary):
            assert pd.Timestamp(x.last_date) < e.boundary
        assert pr.loc[(x.security_id, pd.Timestamp(x.reference_date)), "clock_eligible"]
    assert out.event_id.is_unique


def test_corrected_run_is_deterministic(ctx):
    a = pl.run(ctx, pl.CONDITIONS["B5_INTEGRATED_CORRECTED"])["summary"]
    b = pl.run(ctx, pl.CONDITIONS["B5_INTEGRATED_CORRECTED"])["summary"]
    assert json.dumps(a, sort_keys=True, default=str) == json.dumps(b, sort_keys=True, default=str)


def test_corrected_outputs_match_saved_release(ctx):
    saved = pd.read_csv(WS / "outputs/CORRECTED_EVENT_LEVEL_OUTCOMES.csv")
    now = pl.run(ctx, pl.CONDITIONS["B5_INTEGRATED_CORRECTED"])["outcomes"]
    assert set(saved.event_id) == set(now.event_id)
    assert np.allclose(saved.set_index("event_id").loc[now.event_id, "mrl_full"], now.mrl_full)


# ------------------------------- governance -------------------------------
def test_no_hardcoded_event_ids_or_tickers_in_qc_code():
    banned_id = re.compile(r"P2A32VN-[0-9a-f]{6}|V9EVT-[0-9a-f]{6}")
    banned_ticker = re.compile(r"[\"'](?:THAI|NVL|TOWR|SHB|HCM|GMD|LPB|VGI|KKP|JMART|SAWAD|TTB|JMT|BTS|SAB|REE|CII|MAPI|BJC|TPIPL)[\"']")
    for f in (WS / "vdq").glob("*.py"):
        if f.name == "reference_labels.py":
            continue  # evaluation reference standard, not imported by QC code
        txt = f.read_text(encoding="utf-8")
        assert not banned_id.search(txt), f"hard-coded event id in {f.name}"
        assert not banned_ticker.search(txt), f"hard-coded ticker in {f.name}"
        if f.name != "reference_labels.py":
            assert "reference_labels" not in txt, f"QC module {f.name} must not import the reference standard"


def test_frozen_release_untouched():
    lines = (io.REL / "SHA256SUMS.txt").read_text().split("\n")
    bad = []
    for ln in filter(None, lines):
        h, name = ln.split(maxsplit=1)
        if io.sha256(io.REL / name.lstrip("*")) != h:
            bad.append(name)
    assert not bad, bad
