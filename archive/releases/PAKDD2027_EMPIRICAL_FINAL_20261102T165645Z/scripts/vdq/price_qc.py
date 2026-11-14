"""Row-level price validity (QC7: trading activity, stale and suspended prices; QC6: discontinuities).

Policy (ruleset VDQ-QC-1.0.0, parameters in config/qc_params_v1.json):
  * A zero-volume day alone is not invalid, and an unchanged close alone is not invalid.
  * A row is STALE_OR_PROVIDER_CARRIED only when it is zero-volume AND unchanged from the previous
    close AND belongs to a run of at least `stale_run_min_sessions` such rows (combined evidence).
  * The stale class is escalated to SUSPENDED_NONTRADING when an official disclosure for the same
    security (suspension, resumption or court-supervised rehabilitation, share instrument only)
    falls inside the run window extended by `suspension_evidence_days`.
  * The first observation after a stale run or after a calendar gap of at least
    `stale_run_min_sessions` sessions whose absolute return exceeds `discontinuity_abs_return`, or
    a provider corporate-action-flag row with such a return, is CORPORATE_ACTION_UNRESOLVED: the
    price level on either side is not shown to be comparable.
  * Only VALID_TRADED_OBSERVATION and VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE enter the clock.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import lexicon as lx

CLOCK_CLASSES = {"VALID_TRADED_OBSERVATION", "VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE"}


def market_calendars(panel: pd.DataFrame) -> dict[str, pd.DatetimeIndex]:
    return {m: pd.DatetimeIndex(sorted(g.date.unique())) for m, g in panel.groupby("market")}


def suspension_evidence(population: pd.DataFrame) -> pd.DataFrame:
    """Official disclosures indicating suspended or non-trading shares (not warrants)."""
    text = population.headline_or_description.map(lx.nfc)
    susp = text.map(lambda t: bool(lx.CONCEPTS["FORMAL_TRADING_SUSPENSION"].search(t)))
    resum = text.map(lambda t: bool(lx.RESUMPTION.search(t)))
    rehab = text.map(lambda t: bool(lx.CONCEPTS["BANKRUPTCY_OR_INSOLVENCY"].search(t)))
    warrant = text.map(lambda t: bool(lx.WARRANT_INSTRUMENT.search(t)))
    keep = (susp | resum | rehab) & ~warrant
    ev = population.loc[keep, ["security_id", "event_date", "headline_or_description"]].copy()
    ev["date"] = pd.to_datetime(ev.event_date)
    ev["kind"] = np.where(resum[keep], "RESUMPTION", np.where(susp[keep], "SUSPENSION", "REHABILITATION"))
    return ev


def classify(panel: pd.DataFrame, params: dict, evidence: pd.DataFrame | None = None) -> pd.DataFrame:
    k = int(params["stale_run_min_sessions"])
    jump = float(params["discontinuity_abs_return"])
    ev_days = int(params["suspension_evidence_days"])
    cal = market_calendars(panel)
    out = []
    for sid, g in panel.groupby("security_id", sort=False):
        g = g.sort_values("date").copy()
        c = g.analysis_close.to_numpy(float)
        v = g.raw_volume.to_numpy(float)
        prev = np.r_[np.nan, c[:-1]]
        ret = c / prev - 1
        invalid = ~np.isfinite(c) | (c <= 0)
        zero_vol = np.isfinite(v) & (v == 0)
        unchanged = np.isfinite(prev) & np.isclose(c, prev, rtol=1e-9, atol=0)
        stale = zero_vol & unchanged & ~invalid
        # run lengths of consecutive stale rows
        run_id = np.cumsum(~stale)
        run_len = pd.Series(stale.astype(int)).groupby(run_id).transform("sum").to_numpy()
        run_len = np.where(stale, run_len, 0)
        # calendar gap (missing market sessions) before each row
        mcal = cal[g.market.iat[0]]
        pos = mcal.get_indexer(g.date)
        gap = np.r_[0, np.diff(pos) - 1]
        long_run_end = np.r_[False, (run_len[:-1] >= k) & ~stale[1:]] if len(g) > 1 else np.zeros(len(g), bool)
        after_break = long_run_end | (gap >= k)
        disc = (~invalid) & np.isfinite(ret) & (np.abs(ret) > jump) & (after_break | g.corporate_action_flag.to_numpy(bool))
        cls = np.full(len(g), "VALID_TRADED_OBSERVATION", dtype=object)
        reason = np.full(len(g), "TRADED_VOLUME_POSITIVE", dtype=object)
        lim = zero_vol | ~np.isfinite(v)
        cls[lim] = "VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE"
        reason[zero_vol & ~unchanged] = "ZERO_VOLUME_PRICE_CHANGED"
        reason[stale & (run_len < k)] = "ISOLATED_ZERO_VOLUME_UNCHANGED_RUN_BELOW_THRESHOLD"
        reason[~np.isfinite(v)] = "VOLUME_MISSING"
        long_stale = stale & (run_len >= k)
        cls[long_stale] = "STALE_OR_PROVIDER_CARRIED"
        reason[long_stale] = f"ZERO_VOLUME_UNCHANGED_RUN_GE_{k}"
        cls[disc] = "CORPORATE_ACTION_UNRESOLVED"
        reason[disc] = np.where(after_break[disc], "DISCONTINUITY_AFTER_NONTRADING_OR_GAP", "DISCONTINUITY_ON_CORPORATE_ACTION_FLAG")
        cls[invalid] = "INSUFFICIENT_EVIDENCE"
        reason[invalid] = "NONPOSITIVE_OR_MISSING_CLOSE"
        g["unchanged_close"], g["zero_volume"], g["stale_run_len"], g["session_gap_before"] = unchanged, zero_vol, run_len, gap
        g["validity_class"], g["validity_reason"] = cls, reason
        if evidence is not None and long_stale.any():
            e = evidence[evidence.security_id == sid]
            if len(e):
                d = g.date.to_numpy()
                rid = run_id[long_stale]
                for r in np.unique(rid):
                    m = long_stale & (run_id == r)
                    lo, hi = d[m].min() - np.timedelta64(ev_days, "D"), d[m].max() + np.timedelta64(ev_days, "D")
                    hit = e[(e.date.to_numpy() >= lo) & (e.date.to_numpy() <= hi)]
                    if len(hit):
                        idx = np.flatnonzero(m)
                        g.iloc[idx, g.columns.get_loc("validity_class")] = "SUSPENDED_NONTRADING"
                        g.iloc[idx, g.columns.get_loc("validity_reason")] = f"STALE_RUN_WITH_OFFICIAL_{'+'.join(sorted(set(hit.kind)))}_EVIDENCE"
        out.append(g)
    res = pd.concat(out, ignore_index=True)
    res["clock_eligible"] = res.validity_class.isin(CLOCK_CLASSES)
    res["ruleset_version"] = "VDQ-QC-1.0.0"
    return res
