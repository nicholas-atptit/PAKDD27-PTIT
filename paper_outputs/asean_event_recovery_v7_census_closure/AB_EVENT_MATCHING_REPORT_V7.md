# V7 A/B event-matching forensic

- Channel A: 39,496 authoritative event clusters; 8,178 were V6 title-metadata primary candidates and 85 are V7 semantically validated primary shocks.
- Channel B: 13,966 discovery records; every record has exactly one V7 disposition.
- Existing backlinks were revalidated, then unmatched rows were scored on security identity, date (same day/±1/±3), category compatibility, and lexical semantics.
- Price behavior was never used.
- Apparent B-only valid rows were searched against the full authoritative A registry for the same security within ±3 days.

| status | B_candidates |
| --- | --- |
| B_ONLY_DUPLICATE | 10553 |
| B_ONLY_NON_EVENT | 2872 |
| MATCHED_TO_A | 478 |
| B_ONLY_UNVERIFIED | 48 |
| B_ONLY_VALID_EVENT | 15 |
