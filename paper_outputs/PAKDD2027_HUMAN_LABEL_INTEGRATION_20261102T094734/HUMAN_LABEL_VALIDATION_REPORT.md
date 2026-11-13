# Completed human workbook validation

Input: `C:\Users\luong\Downloads\label.xlsx`; immutable copy: `inputs/label.xlsx`.
SHA-256: `21793f45f759f70064f06eb7b32ad6ed22add8bd6d6c6e52a35d24bc91ff43eb`.

The actual workbook contains 294 packet rows. All 201 P1 rows have both reviewers' Q1-Q6 responses; `NONE` is a completed Q5 response. Every source/identity field matches the original blinded packet by packet_id (0 discrepancies). Identifiers are unique, no rows are missing, all categories are permitted, both families sheets match the frozen list, and all links resolve without self/cross-security links. Q6 strings were checked against actual workbook cells and preserved exactly. Per-cell data types, values, formats, every sheet and validation rule are in `evidence/WORKBOOK_*.csv`. The completed workbook has no Q2 dropdown validation object; actual Q2 values were nevertheless validated explicitly against the families sheet.

Q1: 4 YES / 229 NO / 61 UNSURE. Both reviewers' Q1-Q6 strings are identical. Observed Q1-Q5 agreement is 100%; Q1-Q4 Cohen kappa is 1.00 (nondegenerate marginal distributions). Q1 category-specific YES/NO/UNSURE agreement is 1.00 for each class; see exact counts and matrices in `REVIEWER_AGREEMENT_RESULTS.csv` and `evidence/REVIEWER_CONFUSION_MATRICES.csv`. Q5 exact and structurally normalized agreement are 100%; no reviewer-disagreement identity exists. No kappa was computed on Q6.

Reviewer independence is USER_ATTESTED: the user confirms two different people worked independently. Workbook metadata and exact textual agreement do not independently establish the review procedure, language competence, blinding or access to evidence. Agreement is not source-validity accuracy. Class imbalance is severe and 61/294 labels abstain.

All 294 final adjudicator labels and notes are empty. Consensus is stored separately from AI labels, source screening and final adjudication. No third reviewer was manufactured. The sealed key was joined only after validation and is absent from reviewer-only outputs.

| set | human_consensus | supported_label | packet_rows |
|---|---|---|---|
| FN_TRACED_FIRST_DISCLOSURE | NO | NO | 1 |
| FN_TRACED_FIRST_DISCLOSURE | NO | UNRESOLVED | 3 |
| FN_TRACED_FIRST_DISCLOSURE | UNSURE | UNSURE | 7 |
| HELDOUT_176 | NO | NO | 91 |
| HELDOUT_176 | NO | UNRESOLVED | 59 |
| HELDOUT_176 | UNSURE | UNSURE | 24 |
| HELDOUT_176 | YES | UNRESOLVED | 2 |
| REGISTRY_107 | NO | NO | 56 |
| REGISTRY_107 | NO | UNRESOLVED | 19 |
| REGISTRY_107 | UNSURE | UNSURE | 30 |
| REGISTRY_107 | YES | UNRESOLVED | 1 |
| REGISTRY_107 | YES | YES | 1 |

| classification | packet_rows |
|---|---|
| HUMAN_CONFIRMED_INVALID | 143 |
| HUMAN_UNSURE | 61 |
| HUMAN_SOURCE_CONFLICT | 59 |
| PENDING_ADJUDICATION | 25 |
| HUMAN_CONFIRMED_DUPLICATE_OR_UPDATE | 5 |
| HUMAN_CONFIRMED_VALID | 1 |

Q5 has 226 directed links; 36 are supported as record identities or matching source titles/named keys, and 190 require event-identity adjudication. Reciprocal/transitive links are allowed in an undirected same-event relation; they are not logically contradictory by themselves. Packet aliases of one population record are collapsed before event reconstruction and do not establish earlier/later disclosures. Structural graph validity is not canonical-event accuracy.

