# V7 validation report

| check | observed | expected | status |
| --- | --- | --- | --- |
| COVERAGE_ROWS | 1488 | 1488 | PASS |
| CLOSURE_ATTEMPTS | 717 | 717 | PASS |
| SEMANTIC_CANDIDATES | 8178 | 8178 | PASS |
| SEMANTIC_QA_SAMPLE | 400 | 400 | PASS |
| AB_B_RECORDS | 13966 | 13966 | PASS |
| CHALLENGE_SELECTED | 100 | 100 | PASS |
| CHALLENGE_EVALUABLE | 100 | 100 | PASS |
| CANONICAL_EVENTS | 39496 | 39496 | PASS |
| SEMANTIC_PRIMARY_SHOCKS | 80 | 80 | PASS |
| TERMINAL_CELLS | 771 | 771 | PASS |
| FUTURE_LEAKAGE | 0 | 0 | PASS |
| READINESS_GATE_COUNT | 13 | 13 | PASS |
| RECOVERY_RESTART_ALLOWED | FALSE | FALSE | PASS |
| LEGACY_MODIFICATIONS | 0 | 0 | PASS |
| FOCUSED_TEST_FAILURES | 0 | 0 | PASS |
| FULL_REPO_TEST_FAILURES | 0 | 0 | PASS |
| DETERMINISTIC_REPLAY | PASS | PASS | PASS |
| CONDITIONAL_RECOVERY_FILES_PRESENT | 0 | 0 | PASS |

Focused V7: {'tests': 15, 'failures': 0, 'errors': 0, 'skipped': 0}. Full repository: {'tests': 426, 'failures': 0, 'errors': 0, 'skipped': 0}. All substantive failures are zero. All 43 always-required artifacts are created by the finalizer; all conditional recovery artifacts are absent because restart is false.
