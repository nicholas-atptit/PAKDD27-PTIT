# V5 Validation Report

| check | observed | expected | status |
| --- | --- | --- | --- |
| STRICT_PIT_SECURITIES | 292 | 292 | PASS |
| UNFILTERED_MULTI_ARM_UNION | 293 | 293 | PASS |
| VN_READINESS_ROWS | 62 | 62 | PASS |
| VN_SAFE_SECURITIES | 29 | >0_SCIENTIFICALLY_AUDITED | PASS |
| FOUR_MARKETS_PRESENT | 4 | 4 | PASS |
| FUTURE_LEAKAGE | 0 | 0 | PASS |
| PRIMARY_ANALYSIS_ELIGIBLE_WHEN_BLOCKED | 0 | 0 | PASS |
| MODIFIED_LEGACY_FILES | 0 | 0 | PASS |
| TEST_SUBSTANTIVE_FAILURES | 0 | 0 | PASS |

Focused V5 tests cover Vietnam source choice, segment ratios, splice rejection/correction, action proximity, mandatory-market hard stops, common support, search completeness, selection descriptions, reference price, drawdown, time-to-bottom, censoring, thresholds, relapse, balanced sampling, KM, and Cox inputs.

Recovery outputs are correctly absent because the restart gate is false.
