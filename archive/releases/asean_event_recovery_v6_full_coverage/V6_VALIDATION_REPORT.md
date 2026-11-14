# V6 validation report

| check | observed | expected | status |
| --- | --- | --- | --- |
| STRICT_UNIVERSE_248 | 248 | 248 | PASS |
| PRICE_READINESS_ROWS | 248 | 248 | PASS |
| EVENT_COVERAGE_CELLS | 1488 | 1488 | PASS |
| FUTURE_LEAKAGE | 0 | 0 | PASS |
| LEGACY_MODIFICATIONS | 0 | 0 | PASS |
| FOCUSED_TEST_FAILURES | 0 | 0 | PASS |
| FULL_REPO_TEST_FAILURES | 0 | 0 | PASS |
| DETERMINISTIC_REPLAY_PASS | PASS | PASS | PASS |
| CONDITIONAL_RECOVERY_FILES_PRESENT | 0 | 0 | PASS |

Focused V6 tests: {'tests': 32, 'failures': 0, 'errors': 0, 'skipped': 0}. Full repository suite: {'tests': 411, 'failures': 0, 'errors': 0, 'skipped': 0}. All substantive failures are zero.

All 33 always-required pre-seal products are present or are written by this finalizer. The price panel exists because price expansion succeeded. All 18 conditional recovery products are absent because recovery was not authorized; no empty empirical placeholder tables were created.
