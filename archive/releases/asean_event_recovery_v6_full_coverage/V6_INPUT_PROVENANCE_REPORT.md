# V6 input provenance and starting-state report

## Starting state verified

- Strict four-market PIT universe: 248 securities (Indonesia 59, Malaysia 43, Thailand 84, Vietnam 62).
- V5 safe subset: 138/248; by market {'Indonesia': 30, 'Malaysia': 30, 'Thailand': 49, 'Vietnam': 29}.
- V5 canonical registry: 797 events; 108 primary shocks.
- V5 census denominator: 828 cells; 87 terminal.
- V5 restart gate: FALSE.
- The 2021-01-01 through 2026-06-01 target was not narrowed.

## Provenance controls

All acquisition was separated from deterministic analysis. Repository sources were searched first. OpenScience was materially relevant but not callable in this session; this limitation is recorded without inventing a research conclusion.

| path | version | source_type | coverage_status | used_in_v6 |
| --- | --- | --- | --- | --- |
| research_data/point_in_time/processed/pit_membership_daily_all_arms_v8.parquet | PIT_V8 | PIT_MEMBERSHIP | FROZEN_AVAILABLE | True |
| research_data/point_in_time/processed/security_master_v2.parquet | V2 | SECURITY_MASTER | FROZEN_AVAILABLE | True |
| research_data/point_in_time/processed/ticker_history_v2.parquet | V2 | TICKER_HISTORY | FROZEN_AVAILABLE | True |
| research_data/point_in_time/processed/pit_historical_raw_ohlc_recovered_v8.parquet | PIT_V8 | HISTORICAL_PRICE | FROZEN_AVAILABLE | True |
| paper_outputs/asean_event_recovery_v6_full_coverage/raw_acquisition/prices/YAHOO_PRICE_ACQUISITION_V6.csv | V6 | PRICE_ACQUISITION_MANIFEST | FROZEN_AVAILABLE | True |
| paper_outputs/asean_event_recovery_v6_full_coverage/raw_acquisition/prices/KBS_VN_COMPARATOR_ACQUISITION_V6.csv | V6 | PRICE_COMPARATOR_MANIFEST | FROZEN_AVAILABLE | True |
| paper_outputs/asean_event_recovery_v5_vietnam_mandatory/manifest.json | V5 | SEALED_LEGACY_RELEASE | FROZEN_AVAILABLE | True |
| paper_outputs/asean_event_recovery_news_v1_2_historical_coverage_2021/PIT_NEWS_V1_2_PILOT.csv | V1.2 | AUTHORITATIVE_DISCLOSURE | FROZEN_AVAILABLE | True |
| paper_outputs/asean_event_recovery_news_v1_3_common_discovery_2021/COMMON_DISCOVERY_NEWS_V1_3.csv | V1.3 | SECONDARY_DISCOVERY | FROZEN_AVAILABLE | True |
| paper_outputs/asean_event_recovery_news_v1_6_public_archive_recovery_2021/PIT_NEWS_V1_6_PUBLIC_ARCHIVE_ADDITIONS.csv | V1.6 | SECONDARY_DISCOVERY | FROZEN_AVAILABLE | True |
| paper_outputs/asean_event_recovery_v6_full_coverage/FULL_248_EVENT_ACQUISITION_COVERAGE_V6.csv | V6 | AUTHORITATIVE_COVERAGE_LEDGER | FROZEN_AVAILABLE | True |
| paper_outputs/asean_event_recovery_v6_full_coverage/FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet | V6 | RECOVERY_PRICE_PANEL | FROZEN_AVAILABLE | True |
| config/event_recovery/recovery_v6/PRICE_AND_RECALL_POLICY_V6.yaml | V6_POLICY | FROZEN_POLICY | FROZEN_AVAILABLE | True |
| paper_outputs/asean_event_recovery_v6_full_coverage/raw_acquisition/events/official | V6_RAW | OFFICIAL_DISCLOSURE_SNAPSHOT_DIRECTORY | 248_SNAPSHOTS_MIXED_ACCESS_STATUS | True |
| OPENSCIENCE_TOOL_CAPABILITY | ACTIVE_SESSION | SCIENTIFIC_RESEARCH_INTEGRATION | UNAVAILABLE_IN_ACTIVE_TOOL_CONTEXT | False |
