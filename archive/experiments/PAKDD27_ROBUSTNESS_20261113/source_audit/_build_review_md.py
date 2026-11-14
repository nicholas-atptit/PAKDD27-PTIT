"""Generate READY_FOR_SUPERVISOR/events_requiring_manual_review.md from the ledger."""
import os

import pandas as pd

OUT = "K:/PAKDD27_ROBUSTNESS_20261113/source_audit"
READY = "K:/PAKDD27_ROBUSTNESS_20261113/READY_FOR_SUPERVISOR"
L = pd.read_csv(os.path.join(OUT, "event_evidence_ledger.csv"))
L = L.fillna("")

order = {"CONTRADICTED": 0, "UNRESOLVED": 1, "PARTIALLY_VERIFIED": 2, "SOURCE_CONFIRMED": 3}
L["o"] = L.evidence_classification.map(order)
R = L[L.manual_review_required == "YES"].sort_values(["o", "ticker"])

lines = []
lines.append("# Events requiring manual review\n")
lines.append("24 of the 34 cohort events carry an open question that a human must settle before the paper's\n"
             "source claim can be restated. 16 events are `SOURCE_CONFIRMED`; 10 of those are clean and are\n"
             "not listed here, the other 6 are listed under P4 only so their caveat survives into a methods\n"
             "appendix. Full evidence strings, verbatim quotes and hashes are in\n"
             "`source_audit/event_evidence_ledger.csv` and `source_audit/evidence_audit.md`.\n")
lines.append("Priority: **P1 = the paper's wording is currently contradicted by its own document**; "
             "**P2 = no readable evidence exists**; **P3 = evidence exists but supports less than the label says**; "
             "**P4 = event confirmed, caveat only**.\n")

for cls, title, prio, blurb in [
    ("CONTRADICTED", "P1 — contradicted by the retrieved document", "P1",
     "The document was found, hashed and read, and its own text is inconsistent with treating the row "
     "as a qualifying primary disclosure."),
    ("UNRESOLVED", "P2 — no readable evidence", "P2",
     "No artifact, or an artifact that cannot be read. Nothing can be confirmed or contradicted."),
    ("PARTIALLY_VERIFIED", "P3 — document retrieved, event only partly established", "P3",
     "A document exists and is authentic, but it confirms less than the label claims: wrong channel, "
     "later date, degraded text, or an issuer statement that undercuts materiality."),
    ("SOURCE_CONFIRMED", "P4 — event confirmed, caveat recorded", "P4",
     "The document confirms the event and nothing in it is inconsistent with the row. These are listed "
     "only because the caveat below should survive into any methods appendix; no wording change is required."),
]:
    sub = R[R.evidence_classification == cls]
    if not len(sub):
        continue
    lines.append("\n## %s\n\n%s\n" % (title, blurb))
    for _, r in sub.iterrows():
        lines.append("### %s %s — `%s`\n" % (r.ticker, r.disclosure_date, r.event_id))
        lines.append("| field | value |")
        lines.append("|---|---|")
        lines.append("| market / family | %s / %s |" % (r.market, r.family))
        lines.append("| canonical root | `%s` |" % r.canonical_root)
        lines.append("| focal entity / instrument | %s / %s |" % (r.focal_entity, r.instrument))
        lines.append("| disclosure role | %s |" % r.disclosure_role)
        lines.append("| underlying-event validity (release) | %s |" % r.underlying_event_validity_historical)
        lines.append("| evidence tier (release) | %s |" % r.historical_evidence_tier_registry)
        lines.append("| prior-audit class | %s |" % r.historical_evidence_class_prior_audit)
        lines.append("| this audit | **%s** |" % r.evidence_classification)
        lines.append("| artifact | %s |" % (r.artifact_path if r.artifact_present else "none in release"))
        lines.append("| sha256 match | %s |" % (r.sha256_match if r.artifact_present else "n/a"))
        lines.append("| text layer | %s (%s) |" % (r.text_layer_status, r.read_method))
        lines.append("| document date | %s (%s) |" % (r.document_publication_date or "n/a", r.document_vs_event_date))
        lines.append("| reference price / obs / MRL / censor | %s / %s / %s / %s |" %
                     (r.reference_price, r.observation_count, r.mrl_full, r.censoring_status))
        lines.append("")
        if r.contradicting_statement:
            lines.append("**Statement in the document:**\n")
            lines.append("> %s\n" % str(r.contradicting_statement).replace("  AND  ", "\n\n> "))
        lines.append("**Why it needs review:** %s\n" % r.manual_review_reason)
        label = "**What the document does establish:**" if str(r.artifact_present) == "True" else "**Evidence state:**"
        lines.append("%s %s\n" % (label, r.evidence_basis))

open(os.path.join(READY, "events_requiring_manual_review.md"), "w", encoding="utf-8").write("\n".join(lines))
print("wrote", len(R), "review items")
print(R.groupby("o").size())
