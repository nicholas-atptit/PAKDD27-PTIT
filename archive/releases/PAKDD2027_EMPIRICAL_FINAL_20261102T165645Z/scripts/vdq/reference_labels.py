"""Provisional AI-adjudicated reference labels for the 107 registry rows (rule-development set).

Adjudicator: Claude (AI). NOT human-verified. Every one of the 107 frozen headlines (and the
Vietnamese body text where available) was read. Labels are given by *characteristics* of each record
(ticker + event date + reason), because this file is a reference standard and not a QC rule. QC code
never imports this module (enforced by tests/test_no_hardcoded_ids.py).

Default reference label = the record's literal reading, as follows:
  * insider / related-party trades in share-purchase rights (31 SHB/HCM/GMD rows): INVALID_ROUTINE
  * Thai "Trading Suspension and termination of listing status of <TICKER>-W<n>" (10 rows): INVALID_ROUTINE
  * NVL 2024-06-19 board resolution on borrowings: INVALID_ROUTINE (routine debt documentation)
  * everything else: VALID, unless listed in EXCEPTIONS below
Duplicate/update membership is labelled separately in DUPLICATE_REFERENCE.
"""
from __future__ import annotations

# (ticker, event_date) -> (reference_label, rationale)
EXCEPTIONS = {
    ("TOWR", "2025-07-17"): ("WRONG_FAMILY_RIGHTS", "Deadline of trading of the issuer's own rights issue (TOWR-R); a rights event, not a non-rights capital action"),
    ("BTS", "2024-08-02"): ("REQUIRES_HUMAN_REVIEW", "Compound board resolution: voluntary tender offers for ROCTEC/RABBIT plus an issuer rights offering; which concept governs is a judgment"),
    ("INTP", "2026-04-14"): ("REQUIRES_HUMAN_REVIEW", "Share-withdrawal plan through capital reduction; realization not established by the headline"),
    ("MAPI", "2026-05-08"): ("REQUIRES_HUMAN_REVIEW", "Mandatory tender offer plan after change of control; plan-stage disclosure"),
    ("TU", "2024-01-26"): ("REQUIRES_HUMAN_REVIEW", "Rating affirmation, not a rating change"),
    ("THAI", "2025-07-23"): ("REQUIRES_HUMAN_REVIEW", "Notice of fulfilment of qualifications to resume trading; a resumption, not a suspension"),
    ("GGRM", "2025-03-03"): ("REQUIRES_HUMAN_REVIEW", "Capital reduction of a named other entity (PT Surya Kerta Agung); focal-issuer status unclear"),
    ("CII", "2024-04-16"): ("REQUIRES_HUMAN_REVIEW", "Charter-capital reduction at a named limited-liability company, not the issuer"),
}

# Underlying-event groups (reference): members beyond the first are DUPLICATE_OR_UPDATE.
DUPLICATE_REFERENCE = [
    ("REE", ["2024-09-05", "2024-09-05", "2024-09-06", "2024-10-23"], "One tender offer for REE shares by Platinum Victory: notice, offer document, SSC letter, result"),
    ("SAB", ["2024-09-06", "2024-10-24", "2024-12-27"], "One tender offer for SBB (Bia Sai Gon Binh Tay): board approval, offer notice, result"),
    ("CII", ["2024-08-15", "2024-10-07"], "One tender offer for NBB: notice and result"),
    ("MAPI", ["2026-05-08", "2026-05-08", "2026-05-11"], "One mandatory tender offer process after change of control"),
    ("BJC", ["2025-12-17", "2026-02-02"], "One acquisition of TCC Land International: board resolution and clarification"),
    ("THAI", ["2025-02-26", "2025-03-06"], "One capital reduction by par-value reduction: resolution and registration"),
    ("GMD", ["2024-10-11", "2024-10-18"], "Identical record-date notices for one rights exercise"),
    ("VGI", ["2025-08-01", "2025-08-04"], "Identical warrant-expiry notice re-posted (Edit template)"),
    ("6742", ["2024-05-27", "2024-05-28"], "Trading suspension pending, and the announcement of, the same multiple-proposal transaction"),
]
# Same-session co-occurrence that is NOT one underlying event (reference says distinct events):
DISTINCT_SAME_SESSION = [
    ("TPIPL", "2025-08-21", "Two Supreme Court judgments in different civil cases (Sor Wor 1/2560 vs 4/2559 and 6/2559)"),
]

WARRANT_PREFIX = "Trading Suspension and termination of listing status of"
INSIDER_MARKERS = ("người nội bộ", "tổ chức có liên quan", "TCCLQ", "NLQ", "CLQ", "TCLQ")


def reference_label(ticker: str, event_date: str, headline: str) -> tuple[str, str]:
    if (ticker, event_date) in EXCEPTIONS:
        return EXCEPTIONS[(ticker, event_date)]
    if headline.strip().startswith(WARRANT_PREFIX) and "-W" in headline:
        return "INVALID_ROUTINE", "Warrant expiry/delisting administration notice; the warrant, not the issuer's shares"
    # case-insensitive (fix logged in REPRODUCIBILITY_AND_RUN_LOG: first run missed "Người nội bộ" with capital N)
    h = headline.lower()
    if "quyền mua" in h and any(m.lower() in h for m in INSIDER_MARKERS):
        return "INVALID_ROUTINE", "Insider or related-party trade in share-purchase rights; minor shareholding notification"
    if ticker == "NVL" and event_date == "2024-06-19":
        return "INVALID_ROUTINE", "Board resolution approving borrowings; routine debt documentation, no fire or explosion"
    return "VALID", "Headline describes a qualifying, issuer-level ontology event"
