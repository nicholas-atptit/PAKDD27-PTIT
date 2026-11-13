# Primary sample adequacy branch comparison V9

Technical eligibility applies the frozen V8 row-level formula only after semantic reconciliation is complete. `primary_analysis_eligible` is not reused because it is globally blocked by design.

## Branch totals

| branch | technical_primary_events | events_by_market | maximum_issuer_share | vietnam_events | minimum_total_events_pass | all_market_representation_pass | sample_adequacy_gate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CANONICAL_V9 | 44 | {"Indonesia": 7, "Malaysia": 1, "Thailand": 36, "Vietnam": 0} | 0.11363636363636363 | 0 | False | False | FALSE |
| SOURCE_DECLARED_PLURALITY_DIAGNOSTIC | 13 | {"Indonesia": 4, "Malaysia": 3, "Thailand": 6, "Vietnam": 0} | 0.15384615384615385 | 0 | False | False | FALSE |
| STRICT_FAIL_CLOSED_A1 | 11 | {"Indonesia": 3, "Malaysia": 3, "Thailand": 5, "Vietnam": 0} | 0.18181818181818182 | 0 | False | False | FALSE |

## Market detail

| branch | market | technical_primary_events | unique_issuers | years_represented | event_categories | minimum_events_pass | minimum_issuers_pass | year_distribution_pass | category_support_pass | available_followup_min |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CANONICAL_V9 | Indonesia | 7 | 6 | 3 | 4 | False | False | False | True | 15 |
| CANONICAL_V9 | Malaysia | 1 | 1 | 1 | 1 | False | False | False | False | 495 |
| CANONICAL_V9 | Thailand | 36 | 19 | 5 | 6 | True | True | True | True | 62 |
| CANONICAL_V9 | Vietnam | 0 | 0 | 0 | 0 | False | False | False | False | 0 |
| SOURCE_DECLARED_PLURALITY_DIAGNOSTIC | Indonesia | 4 | 4 | 3 | 3 | False | False | False | True | 15 |
| SOURCE_DECLARED_PLURALITY_DIAGNOSTIC | Malaysia | 3 | 2 | 2 | 2 | False | False | False | True | 487 |
| SOURCE_DECLARED_PLURALITY_DIAGNOSTIC | Thailand | 6 | 5 | 4 | 3 | False | False | True | True | 108 |
| SOURCE_DECLARED_PLURALITY_DIAGNOSTIC | Vietnam | 0 | 0 | 0 | 0 | False | False | False | False | 0 |
| STRICT_FAIL_CLOSED_A1 | Indonesia | 3 | 3 | 2 | 2 | False | False | False | True | 15 |
| STRICT_FAIL_CLOSED_A1 | Malaysia | 3 | 2 | 2 | 2 | False | False | False | True | 487 |
| STRICT_FAIL_CLOSED_A1 | Thailand | 5 | 4 | 3 | 2 | False | False | False | True | 108 |
| STRICT_FAIL_CLOSED_A1 | Vietnam | 0 | 0 | 0 | 0 | False | False | False | False | 0 |

The strict fail-closed A1 branch is the amended branch for reporting. It does not reach 100 technically eligible events, and Vietnam has zero technically eligible primary events. No three-market fallback is applied.
