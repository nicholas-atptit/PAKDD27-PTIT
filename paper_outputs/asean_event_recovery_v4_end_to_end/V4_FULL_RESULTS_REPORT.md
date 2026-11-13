# ASEAN Event Recovery V4 — Full Results Report

## A. Repository changes
Added an isolated V4 runner, frozen ontology and price policy, focused tests, and outputs under `paper_outputs/asean_event_recovery_v4_end_to_end`.

## B. Legacy immutability
All 477 manifest-listed sealed files were hashed before and after; modified legacy files = **0**.

## C. Starting-state verification
Strict PIT = 292 ({'Indonesia': 59, 'Malaysia': 43, 'Philippines': 44, 'Thailand': 84, 'Vietnam': 62}); unfiltered union = 293; canonical raw OHLC = 604,422 rows / 257 securities; V3 registry = 1,460 episodes.

## D. Recovery-event ontology
Frozen before integration and independent of price outcomes.

| recovery_class | events |
| --- | --- |
| SECONDARY_EVENT_SAMPLE | 907 |
| PRIMARY_SHOCK_SAMPLE | 308 |
| ROUTINE_EXCLUDED | 230 |
| NOT_ASSESSABLE | 15 |

## E. Existing-event reclassification
All 1,424 strict V3 events received reproducible primary/secondary/routine/not-assessable V4 decisions without rewriting V3.

## F. Semantic-review results
21 of 36 focused PSE documents were validated from official subjects; 15 remain quarantined because the content was inaccessible or generic. Strict V4 events = **1,445**.

## G. Price-source inventory
The only multi-market documented adjusted field is the frozen Yahoo cache. Philippine Yahoo history is unavailable; Vietnam semantics remain unverified.

## H. Price semantics
V4 claims documented split- and distribution-adjusted vendor prices, not official action-master certification and not shareholder total return.

## I. Vietnam provider-splice forensic results
All 26 confirmed jumps share provider-transition evidence, but heterogeneous ratios prohibit a global correction. Vietnam remains excluded.

## J. Philippines price forensic results
17/62 are exact historical +50% ceiling moves; this does not make the raw series action-safe. Philippines remains excluded.

## K. Corporate-action reconstruction
2,297 records were normalized. Verified deterministic action factors = 0; no factor was inferred from a price jump.

## L. Market-level price readiness
| market | gate | safe_panel_securities | safe_panel_rows | adjusted_absolute_jumps_ge_40pct |
| --- | --- | --- | --- | --- |
| Indonesia | PASS_WITH_WARNINGS | 30 | 67927 | 0 |
| Malaysia | PASS_WITH_WARNINGS | 30 | 73084 | 0 |
| Philippines | FALSE | 0 | 0 | 0 |
| Thailand | PASS_WITH_WARNINGS | 49 | 111240 | 0 |
| Vietnam | FALSE | 0 | 0 | 0 |

## M. Safe price-panel coverage
252,251 unique security-date rows for 109 securities: {'Indonesia': 30, 'Malaysia': 30, 'Thailand': 49}. TRUE is excluded at its verified new-entity listing break.

## N. Full event acquisition
The 292×6 ledger contains 1,752 security-years. Only 154 are marked fully searched; unsearched and inaccessible cells are never interpreted as zero events.

| status | security_years |
| --- | --- |
| PAID_REQUIRED | 738 |
| MANUAL_REQUIRED | 714 |
| PARTIAL | 146 |
| COMPLETE | 138 |
| NO_EVENT_FOUND_AFTER_COMPLETE_SEARCH | 16 |

## O. Event-registry coverage
The additive registry has 1,445 strict events across 37 securities, but the archive selection remains a 50-security feasibility pilot rather than a defensible full census. `EVENT_REGISTRY_READY = FALSE`.

## P. Event density / overlap QA
Density and trading-session overlap audits are emitted. They diagnose disclosure inflation and repeated-event dependence; they do not silently drop events.

## Q. Event-price eligibility
140 rows are engineering-eligible before the global registry gate. They are audit candidates only and are not an empirical recovery sample.

## R. Restart gate
`RECOVERY_RESTART_ALLOWED = FALSE` because `EVENT_REGISTRY_READY = FALSE`. Partial price readiness cannot cure material event-census selection bias.

## S. Drawdown results
NOT_APPLICABLE — `RECOVERY_RESTART_ALLOWED = FALSE`; no empirical recovery, survival, heterogeneity, relapse, robustness, Tier-2 comparison, or recovery-case validation was computed.

## T. Time-to-bottom
NOT_APPLICABLE — `RECOVERY_RESTART_ALLOWED = FALSE`; no empirical recovery, survival, heterogeneity, relapse, robustness, Tier-2 comparison, or recovery-case validation was computed.

## U. Recovery outcomes
NOT_APPLICABLE — `RECOVERY_RESTART_ALLOWED = FALSE`; no empirical recovery, survival, heterogeneity, relapse, robustness, Tier-2 comparison, or recovery-case validation was computed.

## V. Kaplan–Meier
NOT_APPLICABLE — `RECOVERY_RESTART_ALLOWED = FALSE`; no empirical recovery, survival, heterogeneity, relapse, robustness, Tier-2 comparison, or recovery-case validation was computed.

## W. Cross-market heterogeneity
NOT_APPLICABLE — `RECOVERY_RESTART_ALLOWED = FALSE`; no empirical recovery, survival, heterogeneity, relapse, robustness, Tier-2 comparison, or recovery-case validation was computed.

## X. Cox/AFT
NOT_APPLICABLE — `RECOVERY_RESTART_ALLOWED = FALSE`; no empirical recovery, survival, heterogeneity, relapse, robustness, Tier-2 comparison, or recovery-case validation was computed.

## Y. Relapse
NOT_APPLICABLE — `RECOVERY_RESTART_ALLOWED = FALSE`; no empirical recovery, survival, heterogeneity, relapse, robustness, Tier-2 comparison, or recovery-case validation was computed.

## Z. Robustness
NOT_APPLICABLE — `RECOVERY_RESTART_ALLOWED = FALSE`; no empirical recovery, survival, heterogeneity, relapse, robustness, Tier-2 comparison, or recovery-case validation was computed.

## AA. Tier-2 exploratory extension
NOT_APPLICABLE — `RECOVERY_RESTART_ALLOWED = FALSE`; no empirical recovery, survival, heterogeneity, relapse, robustness, Tier-2 comparison, or recovery-case validation was computed.

## AB. Hand validation
Recovery-case validation is not applicable. Price-case validation is reported separately in `PRICE_HAND_VALIDATION_V4.csv`.

## AC. Tests
Test recording status: **COMPLETE**. Substantive failures: 0.

## AD. Reproducibility
Frozen snapshots only; no nondeterministic acquisition was performed. Core hash match to prior run: **True**.

## AE. Scientific findings
The repository supports a three-market adjusted-price engineering subset, not yet a scientifically defensible post-event recovery study. The event archive is too selected to support market recovery comparisons.

## AF. Limitations
Incomplete authoritative archives, nonofficial vendor adjustment metadata, incomplete price-security coverage, unavailable Philippine adjusted history, unverified Vietnam semantics, and no accessible OpenScience integration in this session.

## AG. Exact readiness gates
| gate | value |
| --- | --- |
| RECOVERY_EVENT_ONTOLOGY_READY | TRUE |
| PRICE_LAYER_ID_READY | PASS_WITH_WARNINGS |
| PRICE_LAYER_MY_READY | PASS_WITH_WARNINGS |
| PRICE_LAYER_PH_READY | FALSE |
| PRICE_LAYER_TH_READY | PASS_WITH_WARNINGS |
| PRICE_LAYER_VN_READY | FALSE |
| RECOVERY_PRICE_LAYER_READY | PARTIAL |
| EVENT_REGISTRY_READY | FALSE |
| RECOVERY_RESTART_ALLOWED | FALSE |
| RECOVERY_ANALYSIS_READY | NOT_RUN |
| PAPER_EMPIRICAL_CORE_READY | FALSE |

## AH. Key output paths
See `README_V4.md`, `V4_READINESS_GATES.json`, `RECOVERY_PRICE_PANEL_V4.parquet`, `CANONICAL_EVENT_REGISTRY_V4.csv`, and `manifest.json` in this release directory.
