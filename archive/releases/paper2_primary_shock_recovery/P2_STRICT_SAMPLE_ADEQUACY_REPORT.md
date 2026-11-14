# Strict sample adequacy (evidence-sensitivity subset)

Strict TOTAL N = **8** (ID 3 / MY 1 / TH 4 / VN 0); unique issuers 7.

| dimension | scope | value | assessment |
| --- | --- | --- | --- |
| STRICT_TOTAL_N | ALL | 8 |  |
| STRICT_N_BY_MARKET | Indonesia | 3 | PRESENT |
| STRICT_N_BY_MARKET | Malaysia | 1 | SINGLE_OBSERVATION_PRESENT_CANNOT_SILENTLY_SUPPORT_A_MARKET_LEVEL_INFERENTIAL_CLAIM |
| STRICT_N_BY_MARKET | Thailand | 4 | PRESENT |
| STRICT_N_BY_MARKET | Vietnam | 0 | ZERO_OBSERVATIONS_PREVENTS_MARKET_LEVEL_INFERENCE |
| STRICT_UNIQUE_ISSUERS | ALL | 7 |  |
| STRICT_EVENT_YEAR_DISTRIBUTION | ALL | {"2022": 1, "2023": 1, "2024": 3, "2025": 2, "2026": 1} |  |
| FOUR_MARKET_PRESENCE | ALL | False | REQUIRED_FOR_INFERENTIAL_ROBUSTNESS |
| SINGLE_OBSERVATION_MARKETS | ALL | MALAYSIA_HAS_ONLY_ONE_STRICT_OBSERVATION | CANNOT_SILENTLY_SUPPORT_A_MARKET_LEVEL_INFERENTIAL_CLAIM |
| SMALL_SAMPLE_PRECISION_MARKETS | ALL | INDONESIA_SMALL_SAMPLE_LIMITS_PRECISION;THAILAND_SMALL_SAMPLE_LIMITS_PRECISION | NO_ARBITRARY_MINIMUM_N_ASSIGNED |
| STRICT_RISK_SET_20/40/60/100 | ALL | POST_OUTCOME_NOT_ASSESSABLE | ASSESSED_ONLY_AFTER_FIRST_RECOVERY_COMPUTATION_ON_FROZEN_FINAL_COHORT |
| STRICT_RECOVERED_N/CENSORED_N | ALL | POST_OUTCOME_NOT_ASSESSABLE | NO_OUTCOME_MAY_ALTER_SAMPLE_INCLUSION |
| STRICT_KM_CI_WIDTH/RMST_UNCERTAINTY | ALL | POST_OUTCOME_NOT_ASSESSABLE | UPGRADE_CRITERION_FOR_P2_STRICT_INFERENTIAL_ROBUSTNESS_READY |

## Interpretation

The high-stringency evidence subset is a SENSITIVITY layer, not an automatically powered inferential replication sample. P2_STRICT_EVIDENCE_SENSITIVITY_READY may be TRUE once its events pass the stricter semantic/census/overlap/price-quality/reference conditions and descriptive estimates are legitimately computable. P2_STRICT_INFERENTIAL_ROBUSTNESS_READY requires FINAL market-specific N, full four-market presence, risk sets at 20/40/60/100, observed recoveries and censoring, unique issuers, confidence-interval precision, and model-parameter support where applicable; it is reassessed only AFTER final cohort construction and the first outcome computation, and post-outcome diagnostics can never alter event inclusion.

**Current status:** P2_STRICT_EVIDENCE_SENSITIVITY_READY=TRUE; P2_STRICT_INFERENTIAL_ROBUSTNESS_READY=FALSE (FOUR_MARKET_PRESENCE_FAILS;VIETNAM_HAS_ZERO_STRICT_OBSERVATIONS;MALAYSIA_HAS_ONLY_ONE_STRICT_OBSERVATION). Unsupported strict inference is labeled NOT_RUN_SAMPLE_UNSUPPORTED, never FAIL. Main Paper-2 recovery analysis does NOT require strict inferential robustness.
