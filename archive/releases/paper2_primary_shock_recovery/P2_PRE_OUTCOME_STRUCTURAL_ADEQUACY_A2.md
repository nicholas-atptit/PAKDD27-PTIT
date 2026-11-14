# P2-A2 pre-outcome structural adequacy

Usable known-primary N under frozen A2 rules: **75** of 80 canonical primaries.

| dimension | scope | value | detail |
| --- | --- | --- | --- |
| USABLE_EVENT_N | ALL | 75 |  |
| EVENTS_BY_MARKET | Indonesia | 13 |  |
| UNIQUE_SECURITIES | Indonesia | 9 |  |
| UNIQUE_ISSUERS | Indonesia | 9 |  |
| EVENTS_PER_SECURITY_MEAN | Indonesia | 1.444444 |  |
| EVENTS_BY_MARKET | Malaysia | 2 |  |
| UNIQUE_SECURITIES | Malaysia | 1 |  |
| UNIQUE_ISSUERS | Malaysia | 1 |  |
| EVENTS_PER_SECURITY_MEAN | Malaysia | 2.0 |  |
| EVENTS_BY_MARKET | Thailand | 60 |  |
| UNIQUE_SECURITIES | Thailand | 20 |  |
| UNIQUE_ISSUERS | Thailand | 20 |  |
| EVENTS_PER_SECURITY_MEAN | Thailand | 3.0 |  |
| EVENTS_BY_MARKET | Vietnam | 0 |  |
| UNIQUE_SECURITIES | Vietnam | 0 |  |
| UNIQUE_ISSUERS | Vietnam | 0 |  |
| EVENTS_PER_SECURITY_MEAN | Vietnam | 0.0 |  |
| LARGEST_ISSUER_EVENT_SHARE | ALL | 0.146667 |  |
| ISSUER_EVENT_HHI | ALL | 0.061689 |  |
| LARGEST_MARKET_SHARE | ALL | 0.8 |  |
| NORMALIZED_FOUR_MARKET_ENTROPY | ALL | 0.417615 |  |
| EVENT_YEAR_DISTRIBUTION | ALL | {"2021": 7, "2022": 9, "2023": 13, "2024": 17, "2025": 22, "2026": 7} |  |
| MARKET_YEAR_DISTRIBUTION | ALL | {"Indonesia\|2023": 3, "Indonesia\|2024": 3, "Indonesia\|2025": 3, "Indonesia\|2026": 4, "Malaysia\|2024": 2, "Thailand\|2021": 7, "Thailand\|2022": 9, "Thailand\|2023": 10, "Thailand\|2024": 12, "Thailand\|2025": 19, "Thailand\|2026": 3} |  |
| CATEGORY_DISTRIBUTION | ALL | {"CAPITAL_ACTION": 13, "CREDIT_EVENT": 4, "CYBER_TECHNICAL": 1, "DEFAULT_DISTRESS": 5, "LEGAL_LITIGATION": 9, "M_AND_A": 20, "REGULATORY": 3, "RESTRUCTURING": 1, "SUSPENSION_LISTING": 19} |  |
| AVAILABLE_FOLLOWUP_MIN_SESSIONS | ALL | 14 |  |
| AVAILABLE_FOLLOWUP_MEDIAN_SESSIONS | ALL | 459.0 |  |
| EVENTS_WITH_NEXT_SHOCK_CENSOR_PLAN | ALL | 45 |  |
| NEXT_SHOCK_OFFSET_MIN_SESSIONS | ALL | 0 |  |
| REFERENCE_STALENESS_MAX_SESSIONS | ALL | 1 |  |
| PRICE_WARNING_SHARE_MAIN | ALL | 0.12 |  |
| ISSUER_IDENTITY_SOURCE_DISTRIBUTION | ALL | {"OFFICIAL_ISSUER_NAME": 5, "TICKER_PROXY_ISSUER_NAME_MISSING_IN_REGISTRY": 70} |  |

## Market presence vs inference adequacy

| market | usable_events | MARKET_PRESENT | MARKET_INFERENCE_ADEQUATE |
| --- | --- | --- | --- |
| Indonesia | 13 | True | PRE_OUTCOME_NOT_ASSESSABLE |
| Malaysia | 2 | True | PRE_OUTCOME_NOT_ASSESSABLE |
| Thailand | 60 | True | PRE_OUTCOME_NOT_ASSESSABLE |
| Vietnam | 0 | False | PRE_OUTCOME_NOT_ASSESSABLE |

Presence requires at least one usable observation; inference adequacy is assessed only AFTER outcomes exist (initial N, risk sets at 20/40/60/100, recoveries and censoring by market, KM CI width, RMST uncertainty), and never retroactively alters selection.

FINAL_PRIMARY_N=UNKNOWN_PRE_CENSUS_COMPLETION; FINAL_TECHNICAL_N=UNKNOWN_PRE_CENSUS_COMPLETION. The known-primary ceiling is 80; completed census acquisition may legitimately discover additional primaries through the full frozen semantic process.
