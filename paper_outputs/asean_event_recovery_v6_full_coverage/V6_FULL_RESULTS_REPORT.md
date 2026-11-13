# V6 full results report

## A. Repository changes

Added isolated `scripts/event_recovery/recovery_v6`, focused tests, frozen policy, and isolated V6 outputs. V0-V5 were not edited.

## B. Legacy immutability

PASS: 624 sealed manifests/artifacts re-hashed before and after; modified files = 0.

## C. Starting-state verification

Verified V5 at 138 safe securities, 797 canonical events, 108 primary shocks, 828 denominator cells, 87 terminal cells, and restart FALSE.

## D. Full four-market price expansion

| market | pit_securities | safe_securities | safe_share | excluded | unresolved | date_coverage | warning_count | coverage_class | full_four_market_scope_gate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Indonesia | 59 | 57 | 0.9661016949152542 | 0 | 2 | 2020-12-01..2026-05-29 | 0 | NEAR_FULL | PASS_WITH_WARNINGS |
| Malaysia | 43 | 42 | 0.9767441860465116 | 0 | 1 | 2020-12-01..2026-05-29 | 0 | NEAR_FULL | PASS_WITH_WARNINGS |
| Thailand | 84 | 71 | 0.8452380952380952 | 0 | 13 | 2020-12-01..2026-06-01 | 3 | HIGH | PASS_WITH_WARNINGS |
| Vietnam | 62 | 56 | 0.9032258064516128 | 0 | 6 | 2021-01-04..2026-06-01 | 56 | NEAR_FULL | PASS_WITH_WARNINGS |
| FOUR_MARKET_TOTAL | 248 | 226 | 0.9112903225806452 | 0 | 22 | 2020-12-01..2026-06-01 | 59 | NEAR_FULL | PASS_WITH_WARNINGS |

## E. Indonesia price expansion

| market | pit_securities | safe_securities | safe_share | excluded | unresolved | date_coverage | warning_count | coverage_class | full_four_market_scope_gate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Indonesia | 59 | 57 | 0.9661016949152542 | 0 | 2 | 2020-12-01..2026-05-29 | 0 | NEAR_FULL | PASS_WITH_WARNINGS |

## F. Malaysia price expansion

| market | pit_securities | safe_securities | safe_share | excluded | unresolved | date_coverage | warning_count | coverage_class | full_four_market_scope_gate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Malaysia | 43 | 42 | 0.9767441860465116 | 0 | 1 | 2020-12-01..2026-05-29 | 0 | NEAR_FULL | PASS_WITH_WARNINGS |

## G. Thailand price expansion

| market | pit_securities | safe_securities | safe_share | excluded | unresolved | date_coverage | warning_count | coverage_class | full_four_market_scope_gate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Thailand | 84 | 71 | 0.8452380952380952 | 0 | 13 | 2020-12-01..2026-06-01 | 3 | HIGH | PASS_WITH_WARNINGS |

## H. Vietnam price expansion

Vietnam expanded from 29 V5-safe identities to 56/62 under unchanged V5 comparator thresholds; six remain unresolved.

## I. Corporate-action validation

`CORPORATE_ACTION_MASTER_V6.csv` contains 3964 records/sentinels and represents all 248 securities.

## J. Large-jump audit

| classification | jumps |
| --- | --- |
| EXPLAINED_CORPORATE_ACTION | 2 |
| EXPLAINED_PRICE_LIMIT_MOVE | 12 |
| PLAUSIBLE_MARKET_MOVE | 103 |
| UNRESOLVED | 4 |

## K. Final price coverage

226/248 (91.1%) is NEAR_FULL. Scope is PASS_WITH_WARNINGS because Thailand is 71/84 (84.5%), below the frozen 85% clean-pass floor.

## L. Authoritative disclosure census

248 security snapshots were frozen with no acquisition ontology filter. Current-run records: IDX 9,965; SET 14,764; HOSE 5,953; Bursa was automation-blocked, with sealed V1.2 evidence retained for ten identities.

## M. Indonesia archive coverage

| market | security_period_cells | terminal_cells | complete_with_events | complete_no_event | partial | manual_remaining | paid_remaining | unavailable | coverage_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Indonesia | 354 | 177 | 177 | 0 | 59 | 0 | 118 | 0 | 0.5 |

## N. Malaysia archive coverage

| market | security_period_cells | terminal_cells | complete_with_events | complete_no_event | partial | manual_remaining | paid_remaining | unavailable | coverage_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Malaysia | 258 | 60 | 60 | 0 | 0 | 198 | 0 | 0 | 0.2325581395348837 |

## O. Thailand archive coverage

| market | security_period_cells | terminal_cells | complete_with_events | complete_no_event | partial | manual_remaining | paid_remaining | unavailable | coverage_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Thailand | 504 | 420 | 369 | 51 | 84 | 0 | 0 | 0 | 0.8333333333333334 |

## P. Vietnam archive coverage

| market | security_period_cells | terminal_cells | complete_with_events | complete_no_event | partial | manual_remaining | paid_remaining | unavailable | coverage_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Vietnam | 372 | 114 | 114 | 0 | 0 | 258 | 0 | 248 | 0.3064516129032258 |

## Q. Manual/public acquisition

Bursa public API and public-page probes were attempted. Cloudflare HTTP 403 was not bypassed. The challenge GDELT endpoint returned provider-wide HTTP 429 after two sentinel cells.

## R. Paid/unavailable residuals

717 nonterminal cells remain and are individually listed in `V6_FINAL_ACQUISITION_REQUIREMENTS.csv`.

## S. Secondary missed-event discovery

`SECONDARY_DISCOVERY_CANDIDATES_V6.csv` contains the sealed V1.3/V1.6 discovery corpus with authoritative backlinks and no article bodies.

## T. Event clustering

39496 canonical clusters were formed using exact security/date/normalized-title keys plus V5 security-date backlinks.

## U. Event taxonomy

The frozen V5-compatible ontology was applied after acquisition using title/source metadata only; post-event returns were never classification inputs.

## V. Full event registry

39496 clustered events: 8178 title-metadata primary candidates and 31352 routine events retained.

## W. Event census coverage

| market | security_period_cells | terminal_cells | complete_with_events | complete_no_event | partial | manual_remaining | paid_remaining | unavailable | coverage_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Indonesia | 354 | 177 | 177 | 0 | 59 | 0 | 118 | 0 | 0.5 |
| Malaysia | 258 | 60 | 60 | 0 | 0 | 198 | 0 | 0 | 0.2325581395348837 |
| Thailand | 504 | 420 | 369 | 51 | 84 | 0 | 0 | 0 | 0.8333333333333334 |
| Vietnam | 372 | 114 | 114 | 0 | 0 | 258 | 0 | 248 | 0.3064516129032258 |
| FOUR_MARKET_TOTAL | 1488 | 771 | 720 | 51 | 143 | 456 | 118 | 248 | 0.5181451612903226 |

## X. Capture/saturation diagnostics

| market | a_only | b_only | a_intersection_b | estimable | observed | estimated_total | saturation | diagnostic_only | assumption_violations | synthetic_events_created |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Indonesia | 2111 | 5 | 0 | False | 2116 |  |  | True | CHANNEL_DEPENDENCE;HIGH_PROFILE_EVENT_BIAS;HETEROGENEOUS_CAPTURE_PROBABILITY;SOURCE_LANGUAGE_DIFFERENCES | False |
| Malaysia | 679 | 0 | 0 | False | 679 |  |  | True | CHANNEL_DEPENDENCE;HIGH_PROFILE_EVENT_BIAS;HETEROGENEOUS_CAPTURE_PROBABILITY;SOURCE_LANGUAGE_DIFFERENCES | False |
| Thailand | 5381 | 1 | 0 | False | 5382 |  |  | True | CHANNEL_DEPENDENCE;HIGH_PROFILE_EVENT_BIAS;HETEROGENEOUS_CAPTURE_PROBABILITY;SOURCE_LANGUAGE_DIFFERENCES | False |
| Vietnam | 7 | 9 | 0 | False | 16 |  |  | True | CHANNEL_DEPENDENCE;HIGH_PROFILE_EVENT_BIAS;HETEROGENEOUS_CAPTURE_PROBABILITY;SOURCE_LANGUAGE_DIFFERENCES | False |
| FOUR_MARKET_TOTAL | 8178 | 15 | 0 | False | 8193 |  |  | True | CHANNEL_DEPENDENCE;HIGH_PROFILE_EVENT_BIAS;HETEROGENEOUS_CAPTURE_PROBABILITY;SOURCE_LANGUAGE_DIFFERENCES | False |

## Y. Missed-event challenge audit

40 registry-independent cells selected; 0 evaluable after provider rate limiting. No recall pass can be claimed.

## Z. Event-recall readiness

FALSE. Fresh independent challenge retrieval was rate-limited and the capture evidence did not satisfy the frozen policy.

## AA. Event-price eligibility

All validated clusters were evaluated. Primary analysis eligibility is fail-closed at zero because the census gate is FALSE.

## AB. Sample attrition

| step | stage | remaining | dropped_from_prior |
| --- | --- | --- | --- |
| 1 | ALL_AUTHORITATIVE_DISCLOSURE_CLUSTERS | 39496 | 0 |
| 2 | STRICT_VALIDATED_EVENTS | 39496 | 0 |
| 3 | PRIMARY_SHOCKS | 8178 | 31318 |
| 4 | PRICE_SAFE_SECURITIES | 7731 | 447 |
| 5 | TERMINAL_CENSUS_SUPPORT | 7062 | 669 |
| 6 | VALID_EVENT_SESSION | 7058 | 4 |
| 7 | VALID_REFERENCE_PRICE | 7054 | 4 |
| 8 | POST_EVENT_RISK_SET_ENTRY | 6575 | 479 |
| 9 | PRIMARY_RECOVERY_SAMPLE | 0 | 6575 |

## AC. Restart gate

FALSE. Recovery was not restarted and no conditional empirical table was created.

## AD. Drawdown

NOT_APPLICABLE — recovery gates failed.

## AE. Time-to-bottom

NOT_APPLICABLE — recovery gates failed.

## AF. Recovery outcomes

NOT_APPLICABLE — recovery gates failed.

## AG. Kaplan–Meier

NOT_APPLICABLE — recovery gates failed.

## AH. Four-market heterogeneity

NOT_APPLICABLE — recovery gates failed.

## AI. Vietnam-specific results

NOT_APPLICABLE for recovery; descriptive price coverage is 56/62.

## AJ. Cox/AFT

NOT_APPLICABLE — recovery gates failed.

## AK. Relapse

NOT_APPLICABLE — recovery gates failed.

## AL. Coverage robustness

NOT_APPLICABLE — no recovery estimand was authorized.

## AM. Price robustness

NOT_APPLICABLE — no recovery estimand was authorized.

## AN. Event-overlap robustness

NOT_APPLICABLE — no recovery estimand was authorized.

## AO. Event-class robustness

NOT_APPLICABLE — no recovery estimand was authorized.

## AP. Market-relative recovery

NOT_APPLICABLE — no recovery estimand was authorized.

## AQ. Hand validation

NOT_APPLICABLE as a recovery output; access and challenge limitations are documented in raw acquisition evidence.

## AR. Tests

Focused V6: 32 passed, zero failures/errors. Full repository: 411 passed, zero failures/errors.

## AS. Reproducibility

Two deterministic replays compared 25 output hashes; status PASS.

## AT. Scientific findings

Supported: near-full price coverage. Descriptive: 51.8% terminal event-cell coverage. Not assessable: recovery timing, heterogeneity, relapse, and model effects.

## AU. Limitations

Bursa automation block, pre-window IDX/SET/HOSE archive limits, five HOSE resolver gaps, 22 unresolved prices, and an unevaluable fresh challenge set.

## AV. Exact readiness gates

| gate | status |
| --- | --- |
| EVENT_RECALL_AUDIT_READY | FALSE |
| FULL_FOUR_MARKET_EVENT_CENSUS_READY | FALSE |
| FULL_FOUR_MARKET_PRICE_SCOPE_READY | PASS_WITH_WARNINGS |
| FULL_PRICE_COVERAGE_CLASS | NEAR_FULL |
| PAPER_EMPIRICAL_CORE_READY | FALSE |
| PRICE_LAYER_ID_READY | TRUE |
| PRICE_LAYER_MY_READY | TRUE |
| PRICE_LAYER_TH_READY | PASS_WITH_WARNINGS |
| PRICE_LAYER_VN_READY | TRUE |
| PRIMARY_RECOVERY_SAMPLE_ADEQUATE | FALSE |
| RECOVERY_ANALYSIS_READY | NOT_RUN |
| RECOVERY_EVENT_ONTOLOGY_READY | TRUE |
| RECOVERY_RESTART_ALLOWED | FALSE |

## AW. Key output paths

See `README_V6.md`, `manifest.json`, `SHA256SUMS.txt`, and the mandatory CSV/Markdown artifacts in this directory.
