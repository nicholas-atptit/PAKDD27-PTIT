# V1.2 Candidate Forensic Report

## Root cause

V1.2 did not record 1,460 individual validity failures. Its normalizer inherited
`validation_status=QUARANTINED` from V1.0, and V1.2 never performed record-level event
adjudication. The phase-level gate failed because only 1/5 markets had complete
authoritative archive searchability from 2021.

All 15,174 V1.2 records are frozen; 1,726
material-candidate records form 1,460 deterministic episodes. Original IDs,
statuses, tiers, URLs, and hashes were not changed.

## Normalized decomposition

| normalized_quarantine_reason | candidates | fraction |
| --- | --- | --- |
| OTHER | 1424 | 0.9753424657534246 |
| EVENT_SEMANTICS_AMBIGUOUS | 36 | 0.024657534246575342 |

Under the predefined V3 architecture, clear official headlines can be rehabilitated
as authoritative primary events. Generic disclosure titles remain quarantined for a
focused official-document review. A manual QA finding of “not material” is treated as
routine/recovery-inadmissible when the underlying official occurrence is still clear;
it is not automatically mislabeled as a nonexistent event.
