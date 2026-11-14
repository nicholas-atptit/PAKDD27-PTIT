# ASEAN Event Registry V3 Results Report

## A. Scope

V3 constructs an additive authoritative PIT event-adjudication layer and audits the
raw price layer. It does not run recovery inference.

## B. Legacy immutability

V0 through V1.6 and recovery-v2 were hash-verified before and after execution. The
required result is `modified_legacy_files = 0`.

## C. Correct PIT security universe

The strict POINT_IN_TIME universe contains exactly 292 securities: Indonesia 59,
Malaysia 43, Philippines 44, Thailand 84, and Vietnam 62. The unfiltered union has
293 securities because EMI appears only in the non-PIT backward-applied control arm.
No event count is forced to equal the security count.

## D. V1.2 forensic candidate audit

All 1,460 preserved candidate episodes were audited one-by-one from
1,726 candidate source records.
The original V1.2 status remains `QUARANTINED` in every row.

## E. Quarantine root causes

The original blanket status came from a V1.0 default that V1.2 never replaced with
record-level adjudication, combined with a phase coverage gate failure. Under the
predefined V3 adjudication: OTHER=1424 (97.53%); EVENT_SEMANTICS_AMBIGUOUS=36 (2.47%). `OTHER` means no candidate-specific
defect was found in the frozen official metadata; it does not erase the historical
phase-level coverage failure.

## F. V3 evidence hierarchy

Class A authoritative primary evidence may validate one event if entity, timestamp,
semantics, provenance, PIT scope, and clustering pass. Class B requires two genuinely
independent secondary origins. Class C is supported but not strict; Class D remains
discovery-only. Validation and recovery admissibility are separate.

## G. Authoritative-source availability

| market | source_name | historical_archive_available | date_range_known | manual_access_required | paid_access_required |
| --- | --- | --- | --- | --- | --- |
| Indonesia | IDX Official Disclosures | PARTIAL | 2023-08 through 2026-07-01 in sealed V1.2 snapshot | True | True |
| Malaysia | Bursa Malaysia Company Announcements | COMPLETE_FOR_V3_WINDOW_IN_SEALED_PILOT | 2021-01-01 through 2026-07-01 in sealed V1.2 snapshot | False | False |
| Philippines | PSE EDGE Company Disclosures | PARTIAL | 2024-08 through 2026-07-01 in sealed V1.2 snapshot | True | False |
| Thailand | SET Company News and Market Alerts | ROLLING_FIVE_YEARS | 2021-08-20 through 2026-07-01 in sealed V1.2 snapshot | True | True |
| Vietnam | HOSE Listed-Organization Disclosures | PARTIAL | 2025-01-01 through 2026-07-01 in sealed V1.2 snapshot | True | False |

## H. Pilot universe

The frozen V1.2 feasibility pilot is reused deterministically: 50 securities, exactly
10 per market. It was balanced by market and not chosen from future returns or V3
validation outcomes. PIT-safe sector and historical-size fields are unavailable, so
those dimensions are reported as not assessable.

## I. Candidate rehabilitation

1,424 V1.2 episodes meet strict V3 authoritative-primary rules;
36 remain quarantined.
Rehabilitation is additive and does not mutate the sealed V1.2 field.

## J. Newly discovered authoritative events

Newly discovered events: 0. V3 did not claim a new-event census
beyond the frozen authoritative snapshot because four markets lack complete target-
window archive searchability. Missing retrieval is not interpreted as no event.

## K. Event validation results

| status | events |
| --- | --- |
| VALIDATED_AUTHORITATIVE_PRIMARY | 1424 |
| QUARANTINED | 36 |

## L. Market/year/category coverage

| market | strict_events |
| --- | --- |
| Indonesia | 176 |
| Malaysia | 361 |
| Philippines | 108 |
| Thailand | 426 |
| Vietnam | 353 |

| market | year | strict_events |
| --- | --- | --- |
| Indonesia | 2023.0 | 37 |
| Indonesia | 2024.0 | 37 |
| Indonesia | 2025.0 | 74 |
| Indonesia | 2026.0 | 28 |
| Malaysia | NOT_APPLICABLE | 361 |
| Philippines | 2024.0 | 11 |
| Philippines | 2025.0 | 46 |
| Philippines | 2026.0 | 51 |
| Thailand | 2021.0 | 24 |
| Thailand | 2022.0 | 82 |
| Thailand | 2023.0 | 90 |
| Thailand | 2024.0 | 69 |
| Thailand | 2025.0 | 99 |
| Thailand | 2026.0 | 62 |
| Vietnam | 2025.0 | 267 |
| Vietnam | 2026.0 | 86 |

| market | event_category | strict_events |
| --- | --- | --- |
| Indonesia | CAPITAL_ACTION | 15 |
| Indonesia | DEBT_FINANCING | 47 |
| Indonesia | DIVIDEND_DISTRIBUTION | 2 |
| Indonesia | EARNINGS | 3 |
| Indonesia | MANAGEMENT_GOVERNANCE | 39 |
| Indonesia | M_AND_A | 22 |
| Indonesia | OTHER_MATERIAL_EVENT | 48 |
| Malaysia | DEBT_FINANCING | 1 |
| Malaysia | DIVIDEND_DISTRIBUTION | 136 |
| Malaysia | EARNINGS | 42 |
| Malaysia | LEGAL_LITIGATION | 3 |
| Malaysia | MANAGEMENT_GOVERNANCE | 86 |
| Malaysia | M_AND_A | 81 |
| Malaysia | PRODUCTION_DISRUPTION | 2 |
| Malaysia | REGULATORY | 4 |
| Malaysia | SUSPENSION_LISTING | 6 |
| Philippines | DIVIDEND_DISTRIBUTION | 22 |
| Philippines | MANAGEMENT_GOVERNANCE | 9 |
| Philippines | M_AND_A | 68 |
| Philippines | OTHER_MATERIAL_EVENT | 9 |
| Thailand | CAPITAL_ACTION | 19 |
| Thailand | DEBT_FINANCING | 17 |
| Thailand | DIVIDEND_DISTRIBUTION | 62 |
| Thailand | EARNINGS | 210 |
| Thailand | EQUITY_ISSUANCE | 1 |
| Thailand | LEGAL_LITIGATION | 1 |
| Thailand | MANAGEMENT_GOVERNANCE | 61 |
| Thailand | M_AND_A | 43 |
| Thailand | OTHER_MATERIAL_EVENT | 5 |
| Thailand | PRODUCTION_DISRUPTION | 4 |
| Thailand | REGULATORY | 3 |
| Vietnam | DEBT_FINANCING | 107 |
| Vietnam | EARNINGS | 43 |
| Vietnam | MANAGEMENT_GOVERNANCE | 199 |
| Vietnam | M_AND_A | 4 |

Archive imbalance and recency bias prevent a balanced longitudinal-panel claim.

## M. Source-independence QA

1,460 clusters have explicit origin groups. Authoritative
exchange records do not need newspaper duplication; same-origin secondary copies do
not count twice. No V1.6 outcome was retroactively changed.

## N. Entity/timing/clustering QA

Resolved entities: 1,460/
1,460; timing-valid events:
1,460/1,460; future leakage:
0; clustered V3 events: 1,460;
evidence records: 1,726.

## O. Corporate-action audit

The registry contains 2,296 diagnostic action records:
481 authoritative event
announcements and 1,815
non-authoritative provider metadata records. None supplies the complete verified
ex-date/factor terms required for a deterministic rewrite.

## P. Price-layer readiness

257 price securities remain `UNRESOLVED`. Of 91 large jumps,
26 are confirmed
provider-scale splice errors and 65
remain unresolved. No analysis-safe price panel was emitted.

## Q. Manual/paid residual requirements

| market | requirement_type | security_years |
| --- | --- | --- |
| Indonesia | PAID_VENDOR | 42 |
| Philippines | MANUAL_PUBLIC | 48 |
| Thailand | PAID_VENDOR | 10 |
| Vietnam | MANUAL_PUBLIC | 46 |

The event manual queue has 36 focused semantic reviews. Residual
acquisition is non-random: recent, large, English-visible issuers and exchanges with
richer archives are easier to resolve.

## R. Reproducibility

Inputs, policies, sealed artifacts, and outputs are SHA-256 inventoried. The raw
snapshot is frozen before deterministic adjudication; no live retrieval occurs inside
the replayable pipeline.

## S. Tests

Recorded test status: `PASS`. Details are in
`TEST_RESULTS_V3.json` when present.

## T. Exact readiness gates

| gate | value | mechanical_evidence |
| --- | --- | --- |
| EVENT_REGISTRY_PILOT_READY | PASS_WITH_WARNINGS | strict_events=1424; markets_with_events=5/5; full_archives=1/5 |
| EVENT_REGISTRY_READY | FALSE | full_universe_securities_searched=50/292; coverage_complete=False |
| RECOVERY_PRICE_LAYER_READY | FALSE | unresolved_large_jumps=65; semantics_resolved=False; action_registry_complete=False |
| RECOVERY_RESTART_ALLOWED | FALSE | Logical AND of EVENT_REGISTRY_READY and RECOVERY_PRICE_LAYER_READY |

Scientific feasibility conclusion: **YES_WITH_LIMITATIONS**. A multi-market authoritative
registry can be built from the observed evidence, but a defensible full historical
census and corporate-action-safe price layer are not yet complete. Recovery restart
therefore remains forbidden.
