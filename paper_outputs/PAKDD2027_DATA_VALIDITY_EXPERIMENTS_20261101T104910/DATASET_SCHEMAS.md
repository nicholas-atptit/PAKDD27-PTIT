# Dataset Schemas (generated from the output files by scripts/write_schemas.py)

Prices are deliberately not redistributed in CORRECTED_PRICE_VALIDITY_FLAGS.parquet (keys and flags only).

## CORRECTED_EVENT_REGISTRY.csv

Rows: 107; columns: 22

| column | dtype | non-null | example |
|---|---|---|---|
| original_event_id | object | 107 | V9EVT-46585ac5f8048fa431c1cd59 |
| corrected_canonical_id | object | 58 | V9EVT-46585ac5f8048fa431c1cd59 |
| security_id | object | 107 | SEC-1f8ef4a4b2230c2d46165bb6 |
| ticker | object | 107 | TLKM |
| market | object | 107 | Indonesia |
| event_date | object | 107 | 2024-06-26 |
| event_timestamp | object | 107 | 2024-06-26T22:29:47+07:00 |
| effective_session | object | 107 | 2024-06-27 |
| original_family | object | 107 | CYBER_TECHNICAL |
| corrected_family | object | 107 | CYBER_TECHNICAL |
| original_eligibility | object | 107 | OUTCOME_ELIGIBLE |
| corrected_eligibility | object | 107 | OUTCOME_ELIGIBLE |
| adjudication_status | object | 107 | CONFIRMED_VALID |
| duplicate_group | object | 107 | G-V9EVT-46585ac5f8048fa431c1cd59 |
| group_role | object | 107 | CANONICAL |
| original_next_boundary | object | 67 | 2025-06-30 |
| corrected_next_boundary | object | 15 | 2025-06-30 |
| corrected_boundary_event_id | object | 15 | V9EVT-780709eff1c64956c43bc7f4 |
| source | object | 107 | V6_AUTHORITATIVE_EXCHANGE_ENUMERATION |
| source_headline | object | 107 | Cyber Attack (Ransomware Brain Chiper) to the System of Clou |
| change_rationale | object | 73 | QC3_REALIZATION_UNCERTAIN_PLAN_ONLY |
| evidence_status | object | 107 | AI_ASSISTED_PROVISIONAL_NOT_HUMAN_VERIFIED |

## EVENT_ADJUDICATION_LEDGER.csv

Rows: 107; columns: 22

| column | dtype | non-null | example |
|---|---|---|---|
| event_id | object | 107 | V9EVT-46585ac5f8048fa431c1cd59 |
| market | object | 107 | Indonesia |
| ticker | object | 107 | TLKM |
| event_date | object | 107 | 2024-06-26 |
| headline | object | 107 | Cyber Attack (Ransomware Brain Chiper) to the System of Clou |
| original_family | object | 107 | CYBER_TECHNICAL |
| rule_semantic_status | object | 107 | CONFIRMED_VALID |
| rule_reasons | object | 58 | QC3_REALIZATION_UNCERTAIN_PLAN_ONLY |
| rule_routine_type | object | 49 | ADMINISTRATIVE_LISTING_NOTICE |
| instrument | object | 107 | SHARE |
| subject | object | 107 | ISSUER |
| rights_subtype | object | 43 | RECORD_DATE_OR_IMPLEMENTATION_NOTICE |
| corrected_family | object | 107 | CYBER_TECHNICAL |
| canonical_role | object | 107 | CANONICAL |
| canonicalization_rule | object | 12 | C2_SAME_EFFECTIVE_SESSION_CLUSTER |
| adjudication_status | object | 107 | CONFIRMED_VALID |
| reference_label_ai | object | 107 | VALID |
| reference_rationale | object | 107 | Headline describes a qualifying, issuer-level ontology event |
| reference_duplicate_or_update | bool | 107 | False |
| verification_level | object | 107 | AI_ASSISTED_PROVISIONAL_NOT_HUMAN_VERIFIED |
| evidence_basis | object | 107 | frozen exchange headline |
| human_review_queue | bool | 107 | False |

## DISCLOSURE_CLASSIFICATION_EVALUATION.csv

Rows: 176; columns: 23

| column | dtype | non-null | example |
|---|---|---|---|
| eval_id | object | 176 | H000 |
| event_id_v9 | object | 176 | V9EVT-ea44b76bb9d8566ade73a5c1 |
| market | object | 176 | Indonesia |
| stratum | object | 176 | R+ |
| ticker | object | 176 | MBMA |
| event_date | object | 176 | 2025-03-11 |
| event_category | object | 176 | DEBT_FINANCING |
| semantic_status | object | 176 | NOT_ASSESSABLE |
| headline_or_description | object | 176 | Readiness of Funds for Payment of Principal and Fourth Inter |
| P_primary_under_ontology | object | 176 | N |
| I_insider_or_holder_trade | object | 176 | N |
| W_warrant_admin | object | 176 | N |
| D_routine_debt_doc | object | 176 | Y |
| note | object | 48 | major contract or tariff agreement, scope unclear |
| adjudicator | object | 176 | Claude (AI) provisional; not human-verified |
| weight | float64 | 176 | 28.25 |
| det_insider | bool | 176 | False |
| det_warrant_admin | bool | 176 | False |
| det_debt_doc | bool | 176 | True |
| det_routine_type | object | 48 | ROUTINE_DEBT_DOCUMENTATION |
| det_concepts | object | 96 | CAPITAL_ACTION |
| det_any_concept | bool | 176 | False |
| frozen_decision | object | 176 | REJECTED_NOT_PRIMARY |

## CORRECTED_PRICE_VALIDITY_FLAGS.parquet

Rows: 297736; columns: 15

| column | dtype | non-null | example |
|---|---|---|---|
| security_id | object | 297736 | SEC-0029721e6acfc2a850af9e04 |
| market | object | 297736 | Vietnam |
| ticker | object | 297736 | MBB |
| date | datetime64[ns] | 297736 | 2021-01-04 |
| price_source | object | 297736 | VCI_VIA_VNSTOCK_FROZEN_V5 |
| zero_volume | bool | 297736 | False |
| unchanged_close | bool | 297736 | False |
| stale_run_len | int64 | 297736 | 0 |
| session_gap_before | int64 | 297736 | 0 |
| validity_class | object | 297736 | VALID_TRADED_OBSERVATION |
| validity_reason | object | 297736 | TRADED_VOLUME_POSITIVE |
| clock_eligible | bool | 297736 | True |
| corporate_action_flag | bool | 297736 | False |
| ruleset_version | object | 297736 | VDQ-QC-1.0.0 |
| frozen_safe_for_recovery | bool | 297736 | True |

## CORRECTED_EVENT_TIMELINE.csv

Rows: 107; columns: 24

| column | dtype | non-null | example |
|---|---|---|---|
| event_id | object | 107 | V9EVT-46585ac5f8048fa431c1cd59 |
| ticker | object | 107 | TLKM |
| market | object | 107 | Indonesia |
| security_id | object | 107 | SEC-1f8ef4a4b2230c2d46165bb6 |
| event_date | object | 107 | 2024-06-26 |
| effective_session | object | 107 | 2024-06-27 |
| semantic_status | object | 107 | CONFIRMED_VALID |
| corrected_family | object | 107 | CYBER_TECHNICAL |
| group_role | object | 107 | CANONICAL |
| canonical_event_id | object | 107 | V9EVT-46585ac5f8048fa431c1cd59 |
| rights_event | bool | 107 | False |
| reference_date | object | 104 | 2024-06-26 |
| reference_price | float64 | 104 | 2571.294921875 |
| reference_class | object | 104 | VALID_TRADED_OBSERVATION |
| reference_staleness_sessions | float64 | 104 | 1.0 |
| boundary | object | 15 | 2025-06-30 |
| boundary_event_id | object | 15 | V9EVT-780709eff1c64956c43bc7f4 |
| a_i | float64 | 104 | 460.0 |
| n_i | float64 | 15 | 195.0 |
| path_len | float64 | 104 | 460.0 |
| discontinuity_date | object | 2 | 2025-08-04 |
| overlap_100 | object | 104 | False |
| outcome_eligible | bool | 107 | True |
| exclusion_reason | object | 74 | RIGHTS_TERMS_UNAVAILABLE |

## CORRECTED_OUTCOME_COHORT.parquet

Rows: 33; columns: 24

| column | dtype | non-null | example |
|---|---|---|---|
| event_id | object | 33 | V9EVT-46585ac5f8048fa431c1cd59 |
| ticker | object | 33 | TLKM |
| market | object | 33 | Indonesia |
| security_id | object | 33 | SEC-1f8ef4a4b2230c2d46165bb6 |
| event_date | object | 33 | 2024-06-26 |
| effective_session | datetime64[ns] | 33 | 2024-06-27 |
| semantic_status | object | 33 | CONFIRMED_VALID |
| corrected_family | object | 33 | CYBER_TECHNICAL |
| group_role | object | 33 | CANONICAL |
| canonical_event_id | object | 33 | V9EVT-46585ac5f8048fa431c1cd59 |
| rights_event | bool | 33 | False |
| reference_date | datetime64[ns] | 33 | 2024-06-26 |
| reference_price | float64 | 33 | 2571.294921875 |
| reference_class | object | 33 | VALID_TRADED_OBSERVATION |
| reference_staleness_sessions | float64 | 33 | 1.0 |
| boundary | datetime64[ns] | 9 | 2025-06-30 |
| boundary_event_id | object | 33 |  |
| a_i | float64 | 33 | 460.0 |
| n_i | float64 | 9 | 195.0 |
| path_len | float64 | 33 | 460.0 |
| discontinuity_date | datetime64[ns] | 0 |  |
| overlap_100 | bool | 33 | False |
| outcome_eligible | bool | 33 | True |
| exclusion_reason | object | 33 |  |

## CORRECTED_EVENT_LEVEL_OUTCOMES.csv

Rows: 33; columns: 27

| column | dtype | non-null | example |
|---|---|---|---|
| c_full | int64 | 33 | 460 |
| mrl_full | float64 | 33 | -0.2366666654006864 |
| t_bottom | int64 | 33 | 187 |
| recovered | bool | 33 | True |
| rec_obs | float64 | 31 | 1.0 |
| duration | int64 | 33 | 1 |
| first_obs_rel | float64 | 33 | 0.0433332662363852 |
| mrl_20 | float64 | 33 | -0.0133333345993135 |
| mrl_40 | float64 | 33 | -0.0700000303835236 |
| mrl_60 | float64 | 33 | -0.0700000303835236 |
| mrl_100 | float64 | 33 | -0.1566666578048056 |
| relapse_elig | bool | 33 | True |
| relapse | bool | 33 | False |
| post_rec_n | int64 | 33 | 20 |
| event_id | object | 33 | V9EVT-46585ac5f8048fa431c1cd59 |
| security_id | object | 33 | SEC-1f8ef4a4b2230c2d46165bb6 |
| market | object | 33 | Indonesia |
| ticker | object | 33 | TLKM |
| family | object | 33 | CYBER_TECHNICAL |
| censor | object | 2 | NEXT_PRIMARY_SHOCK |
| first_date | object | 33 | 2024-06-28 |
| last_date | object | 33 | 2026-05-29 |
| reference_price | float64 | 33 | 2571.294921875 |
| reference_date | object | 33 | 2024-06-26 |
| overlap_100 | bool | 33 | False |
| frozen_strict_technical | bool | 33 | True |
| semantic_status | object | 33 | CONFIRMED_VALID |

## QC_DETECTION_EFFECTIVENESS.csv

Rows: 10; columns: 21

| column | dtype | non-null | example |
|---|---|---|---|
| gate | object | 10 | QC2+QC3 semantic invalidity (routine/subject/instrument) |
| evaluation_set | object | 10 | REGISTRY_107_IN_SAMPLE_DEVELOPMENT |
| records_evaluated | int64 | 10 | 107 |
| abstained_or_review | int64 | 10 | 8 |
| detected | int64 | 10 | 49 |
| TP | int64 | 10 | 49 |
| FP | int64 | 10 | 0 |
| FN | int64 | 10 | 0 |
| TN | int64 | 10 | 50 |
| precision | float64 | 9 | 1.0 |
| precision_ci95 | object | 10 | [0.927, 1.000] |
| recall | float64 | 10 | 1.0 |
| recall_ci95 | object | 10 | [0.927, 1.000] |
| F1 | float64 | 9 | 1.0 |
| false_positive_rate | float64 | 9 | 0.0 |
| false_negative_rate | float64 | 10 | 0.0 |
| review_rate | float64 | 10 | 0.0747663551401869 |
| evidence_standard | object | 10 | AI-assisted provisional reference labels (not human) |
| note | object | 10 | In-sample: rules were developed on these records; explorator |
| design_weighted_precision | float64 | 2 | 0.816972972972973 |
| design_weighted_recall | float64 | 3 | 0.1019557368821539 |

## QC_ERROR_CONFUSION_MATRICES.csv

Rows: 10; columns: 7

| column | dtype | non-null | example |
|---|---|---|---|
| gate | object | 10 | QC2+QC3 semantic invalidity (routine/subject/instrument) |
| evaluation_set | object | 10 | REGISTRY_107_IN_SAMPLE_DEVELOPMENT |
| TP | int64 | 10 | 49 |
| FP | int64 | 10 | 0 |
| FN | int64 | 10 | 0 |
| TN | int64 | 10 | 50 |
| abstained_or_review | int64 | 10 | 8 |

## QC_FALSE_POSITIVE_FALSE_NEGATIVE_AUDIT.csv

Rows: 59; columns: 9

| column | dtype | non-null | example |
|---|---|---|---|
| gate | object | 59 | QC3 |
| set | object | 59 | registry |
| record | object | 59 | V9EVT-f3b6a0c089b315460bfdbeb4 |
| ticker | object | 59 | BTS |
| date | object | 59 | 2024-08-02 |
| type | object | 59 | DISAGREEMENT_REVIEW |
| rule | object | 54 | WRONG_EVENT_FAMILY |
| reference | object | 59 | REQUIRES_HUMAN_REVIEW |
| detail | object | 59 | Compound board resolution: voluntary tender offers for ROCTE |

## BASELINE_VS_CORRECTED_RESULTS.csv

Rows: 624; columns: 10

| column | dtype | non-null | example |
|---|---|---|---|
| condition | object | 624 | B0_ORIGINAL_FROZEN |
| gates_on | object | 585 | semantic,boundaries |
| include_review | bool | 624 | True |
| metric | object | 624 | n |
| B0_original | float64 | 624 | 57.0 |
| corrected | float64 | 617 | 57.0 |
| absolute_difference | float64 | 617 | 0.0 |
| difference_unit | object | 624 | count_or_observations |
| absolute_difference_display | float64 | 617 | 0.0 |
| relative_difference | float64 | 345 | 0.0 |

## QC_ABLATION_RESULTS.csv

Rows: 16; columns: 21

| column | dtype | non-null | example |
|---|---|---|---|
| condition | object | 16 | B0_ORIGINAL_FROZEN |
| gates_on | object | 15 | semantic,boundaries |
| include_review | bool | 16 | True |
| outcome_n | int64 | 16 | 57 |
| securities | int64 | 16 | 33 |
| defect_invalid_semantic_in_cohort | int64 | 16 | 11 |
| defect_duplicate_or_update_in_cohort | int64 | 16 | 10 |
| defect_rights_misfamily_in_cohort | int64 | 16 | 1 |
| defect_stale_reference_in_cohort | int64 | 16 | 6 |
| review_status_events_in_cohort | int64 | 16 | 5 |
| excluded_valid_reference_label | int64 | 16 | 0 |
| censored_next_shock | int64 | 16 | 3 |
| censored_admin | int64 | 16 | 1 |
| censored_discontinuity | int64 | 16 | 0 |
| path_obs_total | int64 | 16 | 12311 |
| km_rec_20 | float64 | 16 | 0.8905263157894737 |
| km_rec_100 | float64 | 16 | 0.9178947368421052 |
| mrl_full_median | float64 | 16 | -0.1474358962299028 |
| rmst100 | float64 | 9 | 12.695438596491227 |
| relapse | object | 16 | 11/48 |
| recovered_at_obs1 | int64 | 16 | 31 |

## EVENT_LEVEL_CHANGE_ATTRIBUTION.csv

Rows: 60; columns: 29

| column | dtype | non-null | example |
|---|---|---|---|
| event_id | object | 60 | P2A32VN-0eb254f9b2d4d1177a2ed087 |
| ticker | object | 60 | SAB |
| market | object | 60 | Vietnam |
| event_date | object | 60 | 2024-12-27 |
| in_B0 | bool | 60 | True |
| in_B5 | bool | 60 | False |
| B0_exclusion | object | 3 | ZERO_RETAINED_CLOCK |
| B5_exclusion | object | 27 | DUPLICATE_OR_UPDATE |
| change_category | object | 60 | REMOVED_DUPLICATE_OR_UPDATE |
| gates_whose_removal_reverts_change | object | 34 | canonical |
| B0_boundary | object | 27 | 2024-08-16 |
| B5_boundary | object | 14 | 2024-08-16 |
| B5_boundary_event_id | object | 14 | P2A32VN-dedcd74a9000afbb05573dc8 |
| B0_c_full | float64 | 57 | 348.0 |
| B5_c_full | float64 | 33 | 583.0 |
| B0_mrl_full | float64 | 57 | -0.2365180467091295 |
| B5_mrl_full | float64 | 33 | -0.3911416094822209 |
| B0_duration | float64 | 57 | 233.0 |
| B5_duration | float64 | 33 | 2.0 |
| B0_recovered | object | 57 | True |
| B5_recovered | object | 33 | True |
| B0_rec_obs | float64 | 53 | 233.0 |
| B5_rec_obs | float64 | 31 | 2.0 |
| B0_relapse | object | 57 | True |
| B5_relapse | object | 33 | False |
| B0_censor | object | 4 | ADMINISTRATIVE_END |
| B5_censor | object | 2 | ADMINISTRATIVE_END |
| paired_delta_mrl_pp | float64 | 30 | 0.0 |
| paired_delta_c_full | float64 | 30 | 0.0 |

## COHORT_COMPOSITION_CHANGES.csv

Rows: 142; columns: 4

| column | dtype | non-null | example |
|---|---|---|---|
| condition | object | 142 | B0_ORIGINAL_FROZEN |
| dimension | object | 142 | market |
| value | object | 142 | Indonesia |
| outcome_events | int64 | 142 | 8 |

## CENSORING_AND_RISK_SET_CHANGES.csv

Rows: 16; columns: 18

| column | dtype | non-null | example |
|---|---|---|---|
| condition | object | 16 | B0_ORIGINAL_FROZEN |
| n | int64 | 16 | 57 |
| censored | int64 | 16 | 4 |
| censored_next_shock | int64 | 16 | 3 |
| censored_admin | int64 | 16 | 1 |
| censored_discontinuity | int64 | 16 | 0 |
| risk_20 | int64 | 16 | 6 |
| risk_40 | int64 | 16 | 4 |
| risk_60 | int64 | 16 | 3 |
| risk_100 | int64 | 16 | 2 |
| cens_before_20 | int64 | 16 | 1 |
| cens_before_40 | int64 | 16 | 3 |
| cens_before_60 | int64 | 16 | 3 |
| cens_before_100 | int64 | 16 | 4 |
| rmst100_support_risk_at_100 | int64 | 16 | 2 |
| relapse_den | int64 | 16 | 48 |
| relapse_incomplete_followup | int64 | 16 | 5 |
| path_obs_total | int64 | 16 | 12311 |
