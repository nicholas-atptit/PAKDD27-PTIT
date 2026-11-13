# V4 Validation Report

| check | observed | expected | status |
| --- | --- | --- | --- |
| STRICT_PIT_292 | 292 | 292 | PASS |
| UNFILTERED_UNION_293 | 293 | 293 | PASS |
| RAW_OHLC_STARTING_ROWS | 604422 | 604422 | PASS |
| SAFE_PANEL_UNIQUE_KEYS | 0 | 0 | PASS |
| V3_STRICT_ONTOLOGY_ROWS | 1424 | 1424 | PASS |
| SEMANTIC_REVIEWS | 36 | 36 | PASS |
| V4_STRICT_VALIDATED | 1445 | 1445 | PASS |
| FULL_COVERAGE_LEDGER | 1752 | 1752 | PASS |
| FUTURE_LEAKAGE | 0 | 0 | PASS |
| MODIFIED_LEGACY_FILES | 0 | 0 | PASS |
| RECOVERY_OUTPUTS_ABSENT_WHEN_BLOCKED | 0 | 0 | PASS |
| TESTS | 0 | 0 | PASS |

The event-registry and restart gates fail by design because coverage completeness is scientifically insufficient, not because a validation assertion was bypassed.
