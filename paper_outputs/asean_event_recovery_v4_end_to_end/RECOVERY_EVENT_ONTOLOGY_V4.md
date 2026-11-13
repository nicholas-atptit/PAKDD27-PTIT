# Recovery Event Ontology V4

The ontology was frozen at `2026-08-24T00:00:00+00:00` before event-price integration. It implements a hierarchy from valid event to recovery relevance, primary shock, broader secondary event, routine exclusion, and fail-closed not-assessable status. Event category, materiality, and sign use contemporaneous metadata only; the classifier accepts no price argument.

Primary categories cover distress, restructuring, operational disruption, cyber/technical events, major legal or regulatory matters, suspension/listing events, M&A, material asset/contract/operating events, and credit events. Scheduled filings, ordinary dividends, AGM/administrative notices, and routine financing documentation are excluded or retained only as secondary events. A strong explicit shock term can override generic filing language, while dividend-category defaults remain routine.

Sign remains `NOT_ASSESSABLE` when event-time text does not support a direction. Insufficient semantics fail closed.

## Frozen V3-event classification

| class | events |
| --- | --- |
| SECONDARY_EVENT_SAMPLE | 899 |
| PRIMARY_SHOCK_SAMPLE | 303 |
| ROUTINE_EXCLUDED | 222 |

## Focused 36-document review

| status | events |
| --- | --- |
| VALIDATED | 21 |
| QUARANTINED | 15 |
