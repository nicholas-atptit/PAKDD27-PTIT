# V7 full results report

## A. Repository changes

Added isolated `scripts/event_recovery/recovery_v7`, focused tests, four frozen V7 policies, and isolated V7 output/acquisition directories. V0-V6 were not edited.

## B. Legacy immutability

PASS: 1251 manifest-listed legacy artifacts re-hashed; modified = 0.

## C. Starting-state verification

V6 verified at 248 securities (59/43/84/62), 226 price-ready, 771 terminal cells, 717 nonterminal cells, 39,496 clusters, and 8,178 title candidates.

## D. Coverage-ledger normalization

Exactly 1,488 unique security-year cells, one primary status each, no missing/duplicate/multi-status cell; secondary diagnostic flags remain separate.

## E. Cell-closure acquisition

All 717 nonterminal cells received exact-gap attempts. HTTP outcomes: {'HTTP_200': 435, 'HTTP_403': 198, 'HTTP_400': 84}. No false zero closure was made.

## F. Indonesia closure

177/354 terminal. Exact old-window IDX queries returned HTTP 200 without complete historical enumeration; 118 paid-required and 59 partial cells remain.

## G. Malaysia closure

60/258 terminal. All 198 targeted Bursa requests returned HTTP 403; Cloudflare/access controls were not bypassed.

## H. Thailand closure

420/504 terminal. The 84 exact 2021-01-01..2021-08-23 gaps returned HTTP 400 and are classified ARCHIVE_UNAVAILABLE.

## I. Vietnam closure

114/372 terminal. 258 old-window HOSE requests returned syntactic HTTP 200 responses without authoritative full-archive enumeration; exchange/issuer requests remain.

## J. Residual inaccessible cells

717 cells remain nonterminal; terminal coverage is 771/1,488 (51.8%).

## K. Manual / exchange / issuer acquisition requirements

`V7_MANUAL_ACQUISITION_PACK.csv/.md` contains one exact action, interface, date gap, source hierarchy, expected record type, and coverage impact for every unresolved cell.

## L. Primary-shock semantic policy

Frozen before adjudication; official title/source metadata only; ambiguous cases fail closed; price outcomes forbidden.

## M. Semantic adjudication results

| semantic_status | candidates |
| --- | --- |
| ROUTINE_EVENT | 4945 |
| NOT_ASSESSABLE | 2222 |
| SECONDARY_EVENT | 612 |
| REJECTED_AS_PRIMARY | 319 |
| HIGH_CONFIDENCE_PRIMARY_SHOCK | 80 |

## N. Semantic-review QA

400 cases; agreement=0.870; kappa=0.776; primary precision=0.974; gate=PASS_WITH_WARNINGS.

## O. A/B matching forensic

| matching_status | B_records |
| --- | --- |
| B_ONLY_DUPLICATE | 10553 |
| B_ONLY_NON_EVENT | 2872 |
| MATCHED_TO_A | 478 |
| B_ONLY_UNVERIFIED | 48 |
| B_ONLY_VALID_EVENT | 15 |

## P. Secondary-only valid events

15 B-only valid events received a full A-registry security/date +/-3-day backlink search; none was promoted to a primary shock without authoritative semantic evidence.

## Q. Capture / saturation diagnostics

| market | a_only | b_only | a_intersection_b | observed | estimable | estimated_total | saturation | diagnostic_only | assumption_violations | population_completeness_claim_permitted |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Indonesia | 14 | 0 | 0 | 14 | False | NOT_ESTIMABLE | NOT_ESTIMABLE | True | CHANNEL_DEPENDENCE;HETEROGENEOUS_CAPTURE_PROBABILITY;HIGH_PROFILE_EVENT_BIAS;LANGUAGE_BIAS;ISSUER_SIZE_BIAS;ARCHIVE_AVAILABILITY | False |
| Malaysia | 2 | 0 | 0 | 2 | False | NOT_ESTIMABLE | NOT_ESTIMABLE | True | CHANNEL_DEPENDENCE;HETEROGENEOUS_CAPTURE_PROBABILITY;HIGH_PROFILE_EVENT_BIAS;LANGUAGE_BIAS;ISSUER_SIZE_BIAS;ARCHIVE_AVAILABILITY | False |
| Thailand | 64 | 0 | 0 | 64 | False | NOT_ESTIMABLE | NOT_ESTIMABLE | True | CHANNEL_DEPENDENCE;HETEROGENEOUS_CAPTURE_PROBABILITY;HIGH_PROFILE_EVENT_BIAS;LANGUAGE_BIAS;ISSUER_SIZE_BIAS;ARCHIVE_AVAILABILITY | False |
| Vietnam | 0 | 0 | 0 | 0 | False | NOT_ESTIMABLE | NOT_ESTIMABLE | True | CHANNEL_DEPENDENCE;HETEROGENEOUS_CAPTURE_PROBABILITY;HIGH_PROFILE_EVENT_BIAS;LANGUAGE_BIAS;ISSUER_SIZE_BIAS;ARCHIVE_AVAILABILITY | False |
| FOUR_MARKET_TOTAL | 80 | 0 | 0 | 80 | False | NOT_ESTIMABLE | NOT_ESTIMABLE | True | CHANNEL_DEPENDENCE;HETEROGENEOUS_CAPTURE_PROBABILITY;HIGH_PROFILE_EVENT_BIAS;LANGUAGE_BIAS;ISSUER_SIZE_BIAS;ARCHIVE_AVAILABILITY | False |

## R. Independent missed-event challenge

100 cells, 25/market, six years, 600 successful route attempts, 100 evaluable, registry seed violations=0.

## S. Event-recall result

TRUE: critical misses=0, valid miss rate=0.0000, known rediscoveries=2. Low rediscovery yield remains a limitation.

## T. Final event registry

39,496 clusters retained; 80 semantically validated primary shocks; no V6 mutation.

## U. Event-density / clustering QA

40 high-density cells. | density_diagnosis | cells |
| --- | --- |
| DUPLICATE_CLUSTERING_REVIEW_REQUIRED | 30 |
| ROUTINE_FILING_DENSITY | 9 |
| TRUE_DISCLOSURE_INTENSITY | 1 |

## V. Event-census readiness

FALSE under the frozen policy: 51.8% overall terminal coverage is below both TRUE (100%) and warning (98%) thresholds, with large market/year concentration.

## W. Event-price eligibility

All 39,496 clusters evaluated; update chains fail closed before price/census eligibility; the final exact attrition is reported in `EVENT_RECOVERY_ATTRITION_V7.csv`.

## X. Final sample attrition

| step | stage | remaining | dropped_from_prior |
| --- | --- | --- | --- |
| 1 | ALL_EVENT_CLUSTERS | 39496 | 0 |
| 2 | STRICT_VALIDATED_EVENTS | 39496 | 0 |
| 3 | SEMANTICALLY_VALIDATED_PRIMARY_SHOCKS | 80 | 39416 |
| 4 | PRICE_SAFE_SECURITIES | 75 | 5 |
| 5 | TERMINAL_CENSUS_CELL | 65 | 10 |
| 6 | RECALL_VALID_CENSUS | 0 | 65 |
| 7 | VALID_EFFECTIVE_SESSION | 0 | 0 |
| 8 | VALID_REFERENCE_PRICE | 0 | 0 |
| 9 | POST_EVENT_RISK_SET_ENTRY | 0 | 0 |
| 10 | OVERLAP_POLICY_ISOLATED_SHOCK | 0 | 0 |
| 11 | PRIMARY_RECOVERY_SAMPLE | 0 | 0 |

## Y. Overlap structure

Overlap flags at 5/10/20/40/60/100 observed price sessions are recorded for every event. The primary analysis requires isolated shocks; alternatives censor at next shock or cluster events.

## Z. Recovery restart gate

FALSE. FULL_FOUR_MARKET_EVENT_CENSUS_READY=FALSE; PRIMARY_RECOVERY_SAMPLE_ADEQUATE=FALSE; VIETNAM_VALID_OBSERVATIONS=0.

## AA. Resistance / drawdown

NOT_APPLICABLE - recovery was not authorized because FULL_FOUR_MARKET_EVENT_CENSUS_READY=FALSE; PRIMARY_RECOVERY_SAMPLE_ADEQUATE=FALSE; VIETNAM_VALID_OBSERVATIONS=0.

## AB. Time-to-bottom

NOT_APPLICABLE - recovery was not authorized because FULL_FOUR_MARKET_EVENT_CENSUS_READY=FALSE; PRIMARY_RECOVERY_SAMPLE_ADEQUATE=FALSE; VIETNAM_VALID_OBSERVATIONS=0.

## AC. Recovery outcomes

NOT_APPLICABLE - recovery was not authorized because FULL_FOUR_MARKET_EVENT_CENSUS_READY=FALSE; PRIMARY_RECOVERY_SAMPLE_ADEQUATE=FALSE; VIETNAM_VALID_OBSERVATIONS=0.

## AD. Kaplan-Meier

NOT_APPLICABLE - recovery was not authorized because FULL_FOUR_MARKET_EVENT_CENSUS_READY=FALSE; PRIMARY_RECOVERY_SAMPLE_ADEQUATE=FALSE; VIETNAM_VALID_OBSERVATIONS=0.

## AE. RMST

NOT_APPLICABLE - recovery was not authorized because FULL_FOUR_MARKET_EVENT_CENSUS_READY=FALSE; PRIMARY_RECOVERY_SAMPLE_ADEQUATE=FALSE; VIETNAM_VALID_OBSERVATIONS=0.

## AF. Four-market heterogeneity

NOT_APPLICABLE - recovery was not authorized because FULL_FOUR_MARKET_EVENT_CENSUS_READY=FALSE; PRIMARY_RECOVERY_SAMPLE_ADEQUATE=FALSE; VIETNAM_VALID_OBSERVATIONS=0.

## AG. Vietnam-specific results

NOT_APPLICABLE - recovery was not authorized because FULL_FOUR_MARKET_EVENT_CENSUS_READY=FALSE; PRIMARY_RECOVERY_SAMPLE_ADEQUATE=FALSE; VIETNAM_VALID_OBSERVATIONS=0.

## AH. Cox

NOT_APPLICABLE - recovery was not authorized because FULL_FOUR_MARKET_EVENT_CENSUS_READY=FALSE; PRIMARY_RECOVERY_SAMPLE_ADEQUATE=FALSE; VIETNAM_VALID_OBSERVATIONS=0.

## AI. AFT

NOT_APPLICABLE - recovery was not authorized because FULL_FOUR_MARKET_EVENT_CENSUS_READY=FALSE; PRIMARY_RECOVERY_SAMPLE_ADEQUATE=FALSE; VIETNAM_VALID_OBSERVATIONS=0.

## AJ. Relapse

NOT_APPLICABLE - recovery was not authorized because FULL_FOUR_MARKET_EVENT_CENSUS_READY=FALSE; PRIMARY_RECOVERY_SAMPLE_ADEQUATE=FALSE; VIETNAM_VALID_OBSERVATIONS=0.

## AK. Overlap robustness

NOT_APPLICABLE - recovery was not authorized because FULL_FOUR_MARKET_EVENT_CENSUS_READY=FALSE; PRIMARY_RECOVERY_SAMPLE_ADEQUATE=FALSE; VIETNAM_VALID_OBSERVATIONS=0.

## AL. Security-weight robustness

NOT_APPLICABLE - recovery was not authorized because FULL_FOUR_MARKET_EVENT_CENSUS_READY=FALSE; PRIMARY_RECOVERY_SAMPLE_ADEQUATE=FALSE; VIETNAM_VALID_OBSERVATIONS=0.

## AM. Price-quality robustness

NOT_APPLICABLE - recovery was not authorized because FULL_FOUR_MARKET_EVENT_CENSUS_READY=FALSE; PRIMARY_RECOVERY_SAMPLE_ADEQUATE=FALSE; VIETNAM_VALID_OBSERVATIONS=0.

## AN. Event-class robustness

NOT_APPLICABLE - recovery was not authorized because FULL_FOUR_MARKET_EVENT_CENSUS_READY=FALSE; PRIMARY_RECOVERY_SAMPLE_ADEQUATE=FALSE; VIETNAM_VALID_OBSERVATIONS=0.

## AO. Market-state robustness

NOT_APPLICABLE - recovery was not authorized because FULL_FOUR_MARKET_EVENT_CENSUS_READY=FALSE; PRIMARY_RECOVERY_SAMPLE_ADEQUATE=FALSE; VIETNAM_VALID_OBSERVATIONS=0.

## AP. Market-relative recovery

NOT_APPLICABLE - recovery was not authorized because FULL_FOUR_MARKET_EVENT_CENSUS_READY=FALSE; PRIMARY_RECOVERY_SAMPLE_ADEQUATE=FALSE; VIETNAM_VALID_OBSERVATIONS=0.

## AQ. Multiple testing

NOT_APPLICABLE - recovery was not authorized because FULL_FOUR_MARKET_EVENT_CENSUS_READY=FALSE; PRIMARY_RECOVERY_SAMPLE_ADEQUATE=FALSE; VIETNAM_VALID_OBSERVATIONS=0.

## AR. Hand validation

NOT_APPLICABLE - recovery was not authorized because FULL_FOUR_MARKET_EVENT_CENSUS_READY=FALSE; PRIMARY_RECOVERY_SAMPLE_ADEQUATE=FALSE; VIETNAM_VALID_OBSERVATIONS=0.

## AS. Tests

Focused V7: 15 passed, zero failures/errors. Full repository: 426 passed, zero failures/errors.

## AT. Reproducibility

Two process-level deterministic replays compared 22 artifacts; status PASS with 0 mismatches.

## AU. Scientific findings

Supported: near-full price layer, strict semantic candidate reduction, and prespecified recall challenge pass. Descriptive: registry and coverage. Not assessable: recovery, heterogeneity, relapse, models, and robustness.

## AV. Limitations

717 structurally unresolved cells; Bursa HTTP 403; archive truncation/rejections in ID/TH/VN; only two exact-date known-event rediscoveries; deterministic metadata reviewers rather than two full-document human reviewers; zero validated Vietnam primary shocks; OpenScience unavailable.

## AW. Exact readiness gates

| gate | status |
| --- | --- |
| EVENT_RECALL_AUDIT_READY | TRUE |
| FULL_FOUR_MARKET_EVENT_CENSUS_READY | FALSE |
| FULL_FOUR_MARKET_PRICE_SCOPE_READY | PASS_WITH_WARNINGS |
| PAPER_EMPIRICAL_CORE_READY | FALSE |
| PRICE_LAYER_ID_READY | TRUE |
| PRICE_LAYER_MY_READY | TRUE |
| PRICE_LAYER_TH_READY | PASS_WITH_WARNINGS |
| PRICE_LAYER_VN_READY | TRUE |
| PRIMARY_RECOVERY_SAMPLE_ADEQUATE | FALSE |
| PRIMARY_SHOCK_SEMANTIC_VALIDATION_READY | PASS_WITH_WARNINGS |
| RECOVERY_ANALYSIS_READY | NOT_RUN |
| RECOVERY_EVENT_ONTOLOGY_READY | TRUE |
| RECOVERY_RESTART_ALLOWED | FALSE |

## AX. Key output paths

Start with `README_V7.md`, `V7_READINESS_GATES.json`, `V7_VALIDATION_REPORT.md`, `MANUSCRIPT_FINDINGS_V7.md`, `manifest.json`, and `SHA256SUMS.txt`.
