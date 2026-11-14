"""Event timeline, censoring and cohort construction under switchable QC gates.

Gates (each independently switchable for the B-conditions and ablations):
  semantic      QC2+QC3: drop confirmed-invalid / unsupported primaries; apply corrected families
  canonical     QC4: merge disclosures of one underlying event (earliest disclosure is canonical)
  price_clock   QC7: only clock-eligible observations enter reference search and paths
  reference     QC8: reference must be a valid observation within the staleness ceiling
  corp_action   QC6: price discontinuities censor paths; rights reclassification follows `semantic`
  boundaries    QC9: next-primary boundaries rebuilt from the corrected registry (else frozen boundaries)
QC5 (timing) is always recomputed and asserted equal to the frozen sessions; QC10 checks consistency.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import time
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from . import estimands as es
from . import io
from . import registry_qc as rq
from .price_qc import CLOCK_CLASSES, market_calendars

GATES = ("semantic", "canonical", "price_clock", "reference", "corp_action", "boundaries")


def effective_session(market: str, ts: str, precision: str, cal: pd.DatetimeIndex, cutoffs: dict) -> pd.Timestamp:
    tz, hhmm = cutoffs[market]
    close = time(*map(int, hhmm.split(":")))
    t = pd.Timestamp(ts)
    if t.tzinfo is not None:
        t = t.tz_convert(ZoneInfo(tz))
    d = t.normalize().tz_localize(None) if t.tzinfo is not None else t.normalize()
    exact = str(precision).upper() not in {"DATE", "DAY", "DATE_ONLY"}
    if exact and d in cal and t.time() <= close:
        return d
    return cal[cal > d][0]


@dataclass
class Context:
    events: pd.DataFrame          # 107 frozen registry rows + semantic decisions + sessions
    prices: pd.DataFrame          # classified panel
    calendars: dict
    session_pos: dict
    params: dict


def build_context(params: dict, classified_prices: pd.DataFrame) -> Context:
    f = io.frozen()
    reg = f["frozen_primary_registry"].copy()
    pi = f["frozen_price_integrity"].set_index("event_id")
    tm = set(f["frozen_technical_main"].event_id)
    strict = set(f["frozen_outcome_eligible_strict"].event_id)
    tech_strict = set(pi.index[pi.strict_evidence_member.map(io.truthy)]) if "strict_evidence_member" in pi else set()
    cal = market_calendars(classified_prices)
    pos = {m: {d: i for i, d in enumerate(c)} for m, c in cal.items()}
    bodies = io.vn_bodies()
    rows = []
    for x in reg.itertuples():
        fam = pi.v7_event_family.get(x.event_id, "") or x.event_family or x.event_category
        d = rq.semantic_decision(x.headline_or_description, fam, bodies.get(x.event_id, ""), issuer=x.issuer_name, ticker=x.ticker)
        eff = effective_session(x.market, x.event_timestamp, x.timestamp_precision, cal[x.market], params["timing_cutoffs_local"])
        rows.append({
            "event_id": x.event_id, "security_id": x.security_id, "ticker": x.ticker, "market": x.market,
            "issuer_name": x.issuer_name, "event_date": x.event_date, "event_timestamp": x.event_timestamp,
            "timestamp_precision": x.timestamp_precision, "headline": x.headline_or_description, "source": x.source,
            "family": fam, "event_sign": x.event_sign, "effective_session": eff,
            "frozen_effective_session": pi.effective_session.get(x.event_id, ""),
            "frozen_technical_main": x.event_id in tm, "frozen_rights_event": io.truthy(pi.rights_event.get(x.event_id, "")),
            "frozen_next_session": pi.next_primary_shock_session.get(x.event_id, ""),
            "frozen_strict_technical": x.event_id in tech_strict, "frozen_strict_outcome": x.event_id in strict,
            "qc1_reasons": ";".join(rq.qc1_provenance(pd.Series({"headline": x.headline_or_description, "source": x.source,
                                                                 "event_timestamp": x.event_timestamp}))),
            "semantic_status": d.status, "corrected_family": d.corrected_family, "semantic_reasons": ";".join(d.reasons),
            "routine_type": d.routine_type, "instrument": d.instrument, "subject": d.subject, "rights_subtype": d.rights_subtype,
            "concepts": ";".join(d.concepts),
        })
    ev = pd.DataFrame(rows)
    ev.loc[ev.qc1_reasons != "", "semantic_status"] = "INSUFFICIENT_EVIDENCE"
    return Context(ev, classified_prices, cal, pos, params)


def run(ctx: Context, gates: dict, include_review: bool = True, stale_override: pd.DataFrame | None = None) -> dict:
    p = ctx.params
    prices = stale_override if stale_override is not None else ctx.prices
    ev = ctx.events.copy()
    ev["active"] = True
    ev["exclusion_reason"] = ""
    if gates["semantic"]:
        bad = ev.semantic_status.isin(["CONFIRMED_INVALID", "INSUFFICIENT_EVIDENCE"])
        ev.loc[bad, ["active", "exclusion_reason"]] = [False, "SEMANTIC_INVALID"]
        ev["rights_event"] = ev.frozen_rights_event | ev.corrected_family.eq("RIGHTS_OFFERING")
        ev.loc[ev.semantic_status.eq("CONFIRMED_INVALID") & ev.frozen_rights_event, "rights_event"] = False
    else:
        ev["rights_event"] = ev.frozen_rights_event
    ev["canonical_event_id"], ev["group_role"], ev["duplicate_group"], ev["canonicalization_rule"] = ev.event_id, "CANONICAL", "G-" + ev.event_id, ""
    if gates["canonical"]:
        act = ev[ev.active].copy()
        c = rq.canonicalize(act, ctx.session_pos, p)
        cols = ["canonical_event_id", "group_role", "duplicate_group", "canonicalization_rule"]
        ev = ev.set_index("event_id")
        ev.loc[c.event_id, cols] = c.set_index("event_id")[cols].to_numpy()
        ev = ev.reset_index()
        dup = ev.active & ev.group_role.eq("DUPLICATE_OR_UPDATE")
        ev.loc[dup, ["active", "exclusion_reason"]] = [False, "DUPLICATE_OR_UPDATE"]
        # a canonical event inherits the rights status of any member of its group
        grp_rights = ev[ev.rights_event].groupby("canonical_event_id").size()
        ev.loc[ev.event_id.isin(grp_rights.index) & ev.active, "rights_event"] = True

    # QC9 next-primary boundaries
    act = ev[ev.active].sort_values(["security_id", "effective_session", "event_timestamp", "event_id"], kind="mergesort")
    nxt = act.groupby("security_id").effective_session.shift(-1)
    nxt_id = act.groupby("security_id").event_id.shift(-1)
    ev["boundary"] = pd.NaT
    ev["boundary_event_id"] = ""
    if gates["boundaries"]:
        ev = ev.set_index("event_id")
        ev.loc[act.event_id, "boundary"] = nxt.to_numpy()
        ev.loc[act.event_id, "boundary_event_id"] = nxt_id.fillna("").to_numpy()
        ev = ev.reset_index()
    else:
        ev["boundary"] = pd.to_datetime(ev.frozen_next_session.replace("", None))

    clock_classes = set(CLOCK_CLASSES) | ({"CORPORATE_ACTION_UNRESOLVED"} if not gates["corp_action"] else set())
    groups = {k: g for k, g in prices.groupby("security_id")}
    recs, outs = [], []
    for x in ev.itertuples():
        r = {"event_id": x.event_id, "active": x.active, "exclusion_reason": x.exclusion_reason, "rights_event": x.rights_event,
             "canonical_event_id": x.canonical_event_id, "group_role": x.group_role, "duplicate_group": x.duplicate_group,
             "canonicalization_rule": x.canonicalization_rule, "boundary": x.boundary, "boundary_event_id": x.boundary_event_id}
        g = groups.get(x.security_id)
        reason = x.exclusion_reason
        if not reason and not x.frozen_technical_main:
            reason = "FROZEN_TECHNICAL_FAIL_NO_PERMITTED_SERIES" if g is None else "FROZEN_TECHNICAL_FAIL"
        if not reason and x.rights_event:
            reason = "RIGHTS_TERMS_UNAVAILABLE"
        if not reason and not include_review and x.semantic_status == "REQUIRES_HUMAN_REVIEW":
            reason = "REQUIRES_HUMAN_REVIEW_EXCLUDED_STRICT"
        if g is not None:
            series = g[g.validity_class.isin(clock_classes)] if gates["price_clock"] else g
            eff = x.effective_session
            pre = series[series.date < eff]
            post_all = series[series.date > eff]
            if len(pre):
                ref = pre.iloc[-1]
                r.update({"reference_date": ref.date, "reference_price": float(ref.analysis_close), "reference_class": ref.validity_class})
                mcal = ctx.session_pos[x.market]
                r["reference_staleness_sessions"] = mcal.get(eff, np.nan) - mcal.get(ref.date, np.nan)
                if gates["reference"] and not reason:
                    if ref.validity_class not in CLOCK_CLASSES:
                        reason = "REFERENCE_NOT_VALID_TRADED_OBSERVATION"
                    elif r["reference_staleness_sessions"] > p["reference_max_staleness_sessions"]:
                        reason = "REFERENCE_STALENESS_EXCEEDS_CEILING"
            elif not reason:
                reason = "NO_REFERENCE"
            bnd = x.boundary
            path = post_all[post_all.date < bnd] if pd.notna(bnd) else post_all
            r["a_i"] = len(post_all)
            r["n_i"] = len(path) if pd.notna(bnd) else np.nan
            truncated = False
            if gates["corp_action"]:
                ca = g[(g.date > eff) & (g.validity_class == "CORPORATE_ACTION_UNRESOLVED")]
                if pd.notna(bnd):
                    ca = ca[ca.date < bnd]
                if len(ca):
                    cut = ca.date.iloc[0]
                    truncated = bool((path.date >= cut).any())
                    path = path[path.date < cut]
                    r["discontinuity_date"] = cut
            r["path_len"] = len(path)
            r["overlap_100"] = bool(pd.notna(bnd) and len(post_all[post_all.date < bnd]) < 100)
            if not reason and len(path) == 0:
                reason = "ZERO_RETAINED_CLOCK"
            if not reason:
                o = es.path_outcome(path.analysis_close.to_numpy(float), r["reference_price"], p["relapse_window"], p["relapse_threshold"])
                if o["recovered"]:
                    cens = ""
                elif truncated:
                    cens = "PRICE_DISCONTINUITY"
                elif pd.notna(bnd) and len(post_all) and bnd <= post_all.date.max():
                    cens = "NEXT_PRIMARY_SHOCK"
                else:
                    cens = "ADMINISTRATIVE_END"
                o.update({"event_id": x.event_id, "security_id": x.security_id, "market": x.market, "ticker": x.ticker,
                          "family": x.corrected_family if gates["semantic"] else x.family, "censor": cens,
                          "first_date": path.date.iloc[0], "last_date": path.date.iloc[-1],
                          "reference_price": r["reference_price"], "reference_date": r["reference_date"],
                          "overlap_100": r["overlap_100"], "frozen_strict_technical": x.frozen_strict_technical,
                          "semantic_status": x.semantic_status})
                outs.append(o)
        elif not reason:
            reason = "NO_PRICE_SERIES"
        r["outcome_eligible"] = not reason
        r["exclusion_reason"] = reason
        recs.append(r)
    cohort = ev.merge(pd.DataFrame(recs).drop(columns=["active", "rights_event", "canonical_event_id", "group_role",
                                                       "duplicate_group", "canonicalization_rule", "boundary", "boundary_event_id"]),
                      on="event_id", suffixes=("", "_run"))
    cohort["exclusion_reason"] = cohort["exclusion_reason_run"]
    cohort = cohort.drop(columns=["exclusion_reason_run"])
    outcomes = pd.DataFrame(outs)
    return {"cohort": cohort, "outcomes": outcomes, "summary": es.summarize(outcomes) if len(outcomes) else {"n": 0},
            "gates": dict(gates), "include_review": include_review}


def condition(**on) -> dict:
    return {g: bool(on.get(g, False)) for g in GATES}


CONDITIONS = {
    "B0_ORIGINAL_FROZEN": condition(),
    "B1_EVENT_CLASSIFICATION_CORRECTED": condition(semantic=True, boundaries=True),
    "B2_CANONICALIZATION_CORRECTED": condition(canonical=True, boundaries=True),
    "B3_PRICE_VALIDITY_CORRECTED": condition(price_clock=True, reference=True),
    "B4_CORPORATE_ACTION_CORRECTED": condition(corp_action=True),
    "B5_INTEGRATED_CORRECTED": condition(**{g: True for g in GATES}),
}
ABLATIONS = {f"B5_WITHOUT_{g.upper()}": condition(**{h: h != g for h in GATES}) for g in GATES}
