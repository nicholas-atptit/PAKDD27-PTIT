# Four-reviewer AI semantic QA V9

This is a separate AI-model validation branch. It does not alter the blank historical human-review packet. All four reviewer labels, confidence values, reasons, and source-declared aggregation fields are retained.

## Reviewer provenance

| field | value |
| --- | --- |
| reviewer_role | INDEPENDENT_BLINDED_REVIEWER |
| reviewer_execution | AI_MODEL |
| review_protocol | HUMAN_STYLE_SEMANTIC_REVIEW |
| reviewer_independence | INDEPENDENT_CONFIGURED_PASSES |
| human_reviewer | FALSE |

## Agreement

| scope | value | details |
| --- | --- | --- |
| A_B | 0.9833333333333333 | cohen_kappa=0.973807590560 |
| A_C | 0.9966666666666667 | cohen_kappa=0.994828165809 |
| A_D | 0.6933333333333334 | cohen_kappa=0.584484406874 |
| B_C | 0.98 | cohen_kappa=0.968641934444 |
| B_D | 0.6833333333333333 | cohen_kappa=0.569801580413 |
| C_D | 0.69 | cohen_kappa=0.580189140591 |

Overall multi-rater agreement was 0.837777777778; Fleiss kappa was 0.760317825131. Unanimous rate was 0.680000000000; true 3-of-4 majority rate was 0.313333333333.

## Source-declared versus recomputed aggregation

| label | source_declared | strict_recomputed |
| --- | --- | --- |
| PRIMARY_SHOCK | 29 | 25 |
| SECONDARY_EVENT | 275 | 275 |
| ROUTINE_EVENT | 212 | 212 |
| NOT_ASSESSABLE | 84 | 88 |

The supplied `ai_majority_label` equals AI Reviewer A on every row. Four rows are declared as a 3-of-4 primary majority even though their raw pattern is 2 primary, 1 secondary, and 1 not assessable. Under the frozen fail-closed A1 policy, a pattern without a 3-of-4 majority is NOT_ASSESSABLE. The source-declared counts are preserved as input provenance but cannot open the multi-agent gate.

## Nonconforming aggregation rows

| review_packet_id | market | ticker | ai_reviewer_A_label | ai_reviewer_B_label | ai_reviewer_C_label | ai_reviewer_D_label | ai_vote_pattern | source_declared_four_agent_label | source_declared_consensus_status | four_agent_majority_label | four_agent_consensus_status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V9SEM-a46e37632fa6ca51a13fe39a | Indonesia | INTP | PRIMARY_SHOCK | SECONDARY_EVENT | PRIMARY_SHOCK | NOT_ASSESSABLE | PRIMARY_SHOCK\|SECONDARY_EVENT\|PRIMARY_SHOCK\|NOT_ASSESSABLE | PRIMARY_SHOCK | MAJORITY_3_OF_4 | NOT_ASSESSABLE | NO_3_OF_4_MAJORITY_FAIL_CLOSED |
| V9SEM-2747b7c718564ba5f066f052 | Indonesia | INTP | PRIMARY_SHOCK | SECONDARY_EVENT | PRIMARY_SHOCK | NOT_ASSESSABLE | PRIMARY_SHOCK\|SECONDARY_EVENT\|PRIMARY_SHOCK\|NOT_ASSESSABLE | PRIMARY_SHOCK | MAJORITY_3_OF_4 | NOT_ASSESSABLE | NO_3_OF_4_MAJORITY_FAIL_CLOSED |
| V9SEM-bb668ca95563216088b98a62 | Indonesia | EXCL | PRIMARY_SHOCK | SECONDARY_EVENT | PRIMARY_SHOCK | NOT_ASSESSABLE | PRIMARY_SHOCK\|SECONDARY_EVENT\|PRIMARY_SHOCK\|NOT_ASSESSABLE | PRIMARY_SHOCK | MAJORITY_3_OF_4 | NOT_ASSESSABLE | NO_3_OF_4_MAJORITY_FAIL_CLOSED |
| V9SEM-db3defda18fafc0c19774043 | Thailand | TOP | PRIMARY_SHOCK | SECONDARY_EVENT | PRIMARY_SHOCK | NOT_ASSESSABLE | PRIMARY_SHOCK\|SECONDARY_EVENT\|PRIMARY_SHOCK\|NOT_ASSESSABLE | PRIMARY_SHOCK | MAJORITY_3_OF_4 | NOT_ASSESSABLE | NO_3_OF_4_MAJORITY_FAIL_CLOSED |

## Strict market distribution

| market | PRIMARY_SHOCK | SECONDARY_EVENT | ROUTINE_EVENT | NOT_ASSESSABLE |
| --- | --- | --- | --- | --- |
| Indonesia | 7 | 93 | 74 | 63 |
| Malaysia | 3 | 41 | 36 | 10 |
| Thailand | 15 | 136 | 101 | 12 |
| Vietnam | 0 | 5 | 1 | 3 |

## Gate result

`SEMANTIC_MULTI_AGENT_VALIDATION_READY_V9=FALSE` and `PRIMARY_SHOCK_SEMANTIC_VALIDATION_READY_V9_AMENDED=FALSE` because source aggregation does not conform to the frozen 3-of-4 rule. The amendment timing is pre-outcome, but timing cannot repair a malformed aggregation. No price or recovery information was used in this semantic QA.
