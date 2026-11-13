"""Event-level quality-control gates QC1-QC4 and the event-level part of QC6 (rights handling).

Every decision is derived from record characteristics (text, instrument, subject, timing),
never from event identifiers or outcomes.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from . import lexicon as lx

CONCEPT_TO_FAMILY = {
    "BANKRUPTCY_OR_INSOLVENCY": "DEFAULT_DISTRESS", "PAYMENT_DEFAULT": "DEFAULT_DISTRESS",
    "FORMAL_TRADING_SUSPENSION": "SUSPENSION_LISTING", "PLANT_FIRE_OR_EXPLOSION": "PLANT_FIRE_OR_EXPLOSION",
    "FACTORY_OR_MINE_SHUTDOWN": "PLANT_FIRE_OR_EXPLOSION", "FORMAL_MERGER_OR_TAKEOVER": "FORMAL_MERGER_OR_TAKEOVER",
    "REGULATORY_SANCTION_OR_PENALTY": "REGULATORY_SANCTION_OR_PENALTY",
    "MATERIAL_LITIGATION_JUDGMENT": "LEGAL_LITIGATION", "RIGHTS_OFFERING": "RIGHTS_OFFERING",
    "CAPITAL_REDUCTION": "CAPITAL_REDUCTION", "CAPITAL_ACTION": "CAPITAL_ACTION", "CREDIT_RATING_ACTION": "CREDIT_EVENT",
    "MATERIAL_CYBER_BREACH": "CYBER_TECHNICAL",
}
FAMILY_GROUP = {
    "M_AND_A": "TAKEOVER", "FORMAL_MERGER_OR_TAKEOVER": "TAKEOVER", "LEGAL_LITIGATION": "LEGAL",
    "SUSPENSION_LISTING": "LISTING", "REGULATORY": "REGULATORY", "REGULATORY_SANCTION_OR_PENALTY": "REGULATORY",
    "CAPITAL_ACTION": "CAPITAL", "CAPITAL_REDUCTION": "CAPITAL", "RIGHTS_OFFERING": "CAPITAL",
    "DEFAULT_DISTRESS": "DISTRESS", "CREDIT_EVENT": "CREDIT",
}


@dataclass
class SemanticDecision:
    status: str
    corrected_family: str
    reasons: list[str] = field(default_factory=list)
    routine_type: str = ""
    instrument: str = "SHARE"
    subject: str = "ISSUER"
    rights_subtype: str = ""
    concepts: list[str] = field(default_factory=list)


def qc1_provenance(row: pd.Series) -> list[str]:
    reasons = []
    if not str(row.get("headline", "")).strip():
        reasons.append("QC1_MISSING_HEADLINE")
    if not str(row.get("source", "")).strip():
        reasons.append("QC1_MISSING_SOURCE")
    if not str(row.get("event_timestamp", "")).strip():
        reasons.append("QC1_MISSING_TIMESTAMP")
    return reasons


def semantic_decision(headline: str, family: str, body: str = "", params: dict | None = None,
                      issuer: str = "", ticker: str = "") -> SemanticDecision:
    """QC2 (subject/instrument) and QC3 (ontology/family) for one primary-candidate record."""
    text = lx.nfc(headline)
    full = lx.nfc(f"{headline} {body}")
    found = lx.concepts(text) or lx.concepts(full)
    d = SemanticDecision(status="CONFIRMED_VALID", corrected_family=family, concepts=found)

    # QC2 instrument and subject
    if lx.WARRANT_INSTRUMENT.search(text):
        d.instrument = "WARRANT"
    elif lx.RIGHTS_INSTRUMENT.search(text):
        d.instrument = "RIGHT"
    if lx.INSIDER_SUBJECT.search(text) and lx.TRANSACTION.search(text):
        d.subject = "INSIDER_OR_RELATED_PARTY"

    # QC3 routine patterns from the frozen V7 routine list
    if d.subject == "INSIDER_OR_RELATED_PARTY":
        d.routine_type = "MINOR_SHAREHOLDING_NOTIFICATION"
        d.reasons.append("QC2_SUBJECT_IS_INSIDER_OR_RELATED_PARTY_TRANSACTION")
    elif d.instrument == "WARRANT" and lx.LISTING_ADMIN.search(text):
        d.routine_type = "ADMINISTRATIVE_LISTING_NOTICE"
        d.reasons.append("QC2_INSTRUMENT_IS_WARRANT_NOT_UNDERLYING_SHARE")
    elif lx.DEBT_DOC.search(text) and not ({"BANKRUPTCY_OR_INSOLVENCY", "PAYMENT_DEFAULT", "CREDIT_RATING_ACTION"} & set(found)):
        d.routine_type = "ROUTINE_DEBT_DOCUMENTATION"
        d.reasons.append("QC3_ROUTINE_DEBT_DOCUMENTATION")

    # Rights subtype (event-level QC6)
    rights_like = "RIGHTS_OFFERING" in found or family == "RIGHTS_OFFERING" or d.instrument == "RIGHT"
    if rights_like:
        if d.subject == "INSIDER_OR_RELATED_PARTY":
            d.rights_subtype = "INSIDER_OR_RELATED_PARTY_RIGHTS_TRADE"
        elif lx.RECORD_DATE.search(text):
            d.rights_subtype = "RECORD_DATE_OR_IMPLEMENTATION_NOTICE"
        elif lx.ISSUER_RIGHTS_DECISION.search(text):
            d.rights_subtype = "ISSUER_RIGHTS_OFFERING_DECISION"
        else:
            d.rights_subtype = "RIGHTS_RELATED_UNRESOLVED"

    if d.routine_type:
        d.status = "CONFIRMED_INVALID"
        d.corrected_family = "ROUTINE:" + d.routine_type
        return d

    # Family support
    required = lx.FAMILY_REQUIRES.get(family, ())
    supported = (not required) or bool(set(required) & set(found))
    if rights_like and family != "RIGHTS_OFFERING":
        d.status, d.corrected_family = "WRONG_EVENT_FAMILY", "RIGHTS_OFFERING"
        d.reasons.append("QC3_RIGHTS_EVENT_NOT_LABELLED_RIGHTS")
    elif not supported:
        alternatives = [CONCEPT_TO_FAMILY[c] for c in found if c in CONCEPT_TO_FAMILY]
        if alternatives:
            d.status, d.corrected_family = "WRONG_EVENT_FAMILY", alternatives[0]
            d.reasons.append("QC3_FAMILY_NOT_SUPPORTED_BY_TEXT")
        else:
            d.status, d.corrected_family = "INSUFFICIENT_EVIDENCE", "UNSUPPORTED"
            d.reasons.append("QC3_NO_ONTOLOGY_CONCEPT_IN_EVIDENCE")

    # Review triggers (do not invalidate)
    m = lx.SUBSIDIARY_CAPITAL_ACTION.search(text)
    if m:
        named = lx.tokens(m.group(1) or m.group(2)) - {"pt", "tbk", "công", "tnhh", "mtv", "capital", "reduction"}
        own = lx.tokens(f"{issuer} {ticker}")
        if named and not (named & own):
            d.reasons.append("QC2_FOCAL_ENTITY_MAY_BE_SUBSIDIARY_REVIEW")
    if rights_like and family != "RIGHTS_OFFERING" and set(found) - {"RIGHTS_OFFERING"}:
        d.reasons.append("QC3_COMPOUND_ANNOUNCEMENT_INCLUDES_RIGHTS_OFFERING")
    if lx.RESUMPTION.search(text):
        d.reasons.append("QC3_RESUMPTION_NOT_SUSPENSION_REVIEW")
    if "CREDIT_RATING_ACTION" in found and lx.RATING_AFFIRMATION.search(text):
        d.reasons.append("QC3_RATING_AFFIRMATION_NOT_RATING_CHANGE_REVIEW")
    if lx.PLAN_WORDS.search(text) and not lx.DECISION_WORDS.search(text):
        d.reasons.append("QC3_REALIZATION_UNCERTAIN_PLAN_ONLY")
    if any(r.endswith("_REVIEW") or "REALIZATION_UNCERTAIN" in r for r in d.reasons) and d.status in ("CONFIRMED_VALID", "WRONG_EVENT_FAMILY"):
        d.status = "REQUIRES_HUMAN_REVIEW"
    return d


def canonicalize(ev: pd.DataFrame, session_index: dict[str, dict], params: dict) -> pd.DataFrame:
    """QC4: group disclosures of one underlying event.

    ev needs: event_id, security_id, market, effective_session (Timestamp), event_timestamp, headline, family.
    Rules: C1 normalized-headline duplicate; C2 same effective session; C3 shared entity key within
    `entity_window_sessions`; C4 token Jaccard >= `similarity_threshold` within `similarity_window_sessions`
    for the same family group. The earliest disclosure is canonical.
    """
    ev = ev.sort_values(["security_id", "effective_session", "event_timestamp", "event_id"], kind="mergesort").reset_index(drop=True)
    parent = list(range(len(ev)))
    rule = [""] * len(ev)

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i, j, why):
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[max(ri, rj)] = min(ri, rj)
            rule[j] = rule[j] or why

    for _, idx in ev.groupby("security_id").groups.items():
        idx = list(idx)
        for a in range(len(idx)):
            i = idx[a]
            for b in range(a + 1, len(idx)):
                j = idx[b]
                si, sj = ev.at[i, "effective_session"], ev.at[j, "effective_session"]
                cal = session_index[ev.at[i, "market"]]
                dist = abs(cal.get(sj, 10**6) - cal.get(si, -10**6))
                gi = FAMILY_GROUP.get(ev.at[i, "family"], ev.at[i, "family"])
                gj = FAMILY_GROUP.get(ev.at[j, "family"], ev.at[j, "family"])
                hi, hj = ev.at[i, "headline"], ev.at[j, "headline"]
                enabled = params.get("canonical_rules", ["C1", "C2", "C3", "C4"])
                if "C1" in enabled and lx.normalize_headline(hi) == lx.normalize_headline(hj):
                    union(i, j, "C1_NORMALIZED_HEADLINE_DUPLICATE")
                elif "C2" in enabled and dist == 0:
                    union(i, j, "C2_SAME_EFFECTIVE_SESSION_CLUSTER")
                elif "C3" in enabled and gi == gj and dist <= params["entity_window_sessions"] and (lx.entity_keys(hi) & lx.entity_keys(hj)):
                    union(i, j, "C3_SHARED_ENTITY_KEY_UPDATE_CHAIN")
                else:
                    ti, tj = lx.tokens(hi), lx.tokens(hj)
                    ki, kj = lx.entity_keys(hi), lx.entity_keys(hj)
                    conflict = bool(ki and kj and not (ki & kj))
                    if "C4" in enabled and gi == gj and not conflict and dist <= params["similarity_window_sessions"] and ti and tj \
                            and len(ti & tj) / len(ti | tj) >= params["similarity_threshold"]:
                        union(i, j, "C4_TOKEN_SIMILARITY_UPDATE_CHAIN")
                    elif "C5" in enabled and gi == gj and not conflict and dist <= params["entity_window_sessions"] \
                            and lx.RESULT_OR_CLARIFICATION.search(lx.nfc(hj)):
                        union(i, j, "C5_RESULT_OR_CLARIFICATION_OF_EARLIER_EVENT")
                    elif "C6" in enabled and gi == gj and not conflict and dist <= params["short_window_sessions"]:
                        union(i, j, "C6_SAME_FAMILY_SHORT_WINDOW_PROCESS")
    roots = [find(i) for i in range(len(ev))]
    ev["duplicate_group"] = [f"G-{ev.at[r, 'event_id']}" for r in roots]
    ev["canonical_event_id"] = [ev.at[r, "event_id"] for r in roots]
    ev["group_role"] = ["CANONICAL" if r == i else "DUPLICATE_OR_UPDATE" for i, r in enumerate(roots)]
    ev["canonicalization_rule"] = [rule[i] if roots[i] != i else "" for i in range(len(ev))]
    ev["group_size"] = ev.groupby("duplicate_group").event_id.transform("size")
    return ev
