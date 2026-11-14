# Annotation codebook

Version 1.0. This is the definition sheet for independent annotation of the PAKDD 2027
disclosure queue. It is written so that two annotators working separately, without access to
any pipeline output, can produce comparable labels.

## Unit of annotation

One row = one **candidate disclosure record** (a packet). Annotate the record, not the issuer,
not the day. Where two records describe the same underlying event, both are annotated and Q5
records the relationship.

## Blinding

The annotation template deliberately omits every model-derived column. Annotators must not open
`HUMAN_AI_LABEL_COMPARISON.csv`, the registry, or any file containing `ai_label`, `semantic_status`,
`evidence_tier` or `outcome_eligible` until both have submitted.

## Q1 - Does this record announce a qualifying primary disclosure?

Answer YES / NO / UNSURE.

YES requires all of:
1. The issuer named in the record is the listed company whose security is traded (not a
   shareholder, not a subsidiary filing about its own affairs, not a regulator).
2. The record announces a corporate event that has occurred or is irrevocably committed:
   a court judgment, a signed transaction, a completed acquisition or disposal, a rating action,
   a suspension or delisting decision, a capital reduction, a tender result.
   Proposals, intentions, clarifications, reminders and routine notices are NO.
3. The event is new information about that issuer, not a restatement of an earlier record.

UNSURE is the correct answer when the record is truncated, machine-unreadable, or refers to an
event whose completion cannot be verified from the document. UNSURE is not a failure; it is the
honest answer and it is analysed separately.

## Q2 - Event concept

Free text from this list only: BANKRUPTCY_OR_INSOLVENCY, LITIGATION_JUDGMENT, TAKEOVER_OR_TENDER,
MAJOR_ASSET_ACQUISITION, MAJOR_ASSET_DISPOSAL, CAPITAL_ACTION, CREDIT_RATING, TRADING_SUSPENSION,
OTHER.

## Q3 - Is the focal entity the issuer?

YES / NO / UNSURE. NO when the subject is a shareholder, a director, a subsidiary acting for
itself, or a third party.

## Q4 - Is the measured instrument the listed ordinary share?

YES / NO / UNSURE. NO for warrants, preferred shares, stapled securities, bonds, or a subsidiary's
shares.

## Q5 - Same underlying event as another packet?

Enter the other packet id, or NONE, or UNSURE. Two records are the same underlying event when they
describe the same transaction, judgment or corporate action, even if filed on different dates or
by different entities.

## Q6 - Duplicate or attachment?

DUPLICATE (same document re-filed), ATTACHMENT (exhibit to another filing), UPDATE (supersedes an
earlier record), ORIGINAL (none of these).

## Q7 - Notes

Verbatim quotes that decided Q1, with page numbers where possible. Quote, do not paraphrase.

## Decision rules for hard cases

- **Threshold statements.** If the issuer states the transaction did not require disclosure under
  a materiality rule, Q1 may still be YES for the *event* while the notes must quote the statement.
  Annotators do not adjudicate materiality; they record what the document says.
- **Later corroboration.** A record published after the event date that merely confirms an earlier
  announcement is NO for Q1, and the notes must name the earlier record.
- **Language.** Work in the document's language. Do not translate the quoted evidence.
- **Blocked or unreadable sources.** Write UNSURE and record the access failure verbatim.

## Adjudication

After both annotators submit, a third person resolves disagreements using only the two
annotation sheets and the source documents. The adjudicator records a final label and a reason.
Adjudication is blind to any pipeline output.

## What the scoring code expects

`classification_evaluation.py` reads a completed template and requires, per row: `annotator_1_Q1`,
`annotator_2_Q1`, `adjudicated_Q1`, and `annotator_id_1` != `annotator_id_2`. It refuses to run if
the two annotator columns are identical on every row (the defect this project already has) or if
adjudication is incomplete.
