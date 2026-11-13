# V4 Input and Provenance Report

The inventory re-verifies the 292-security strict PIT universe and explicitly searches repository-resident adjusted-price, raw-price, corporate-action, ticker-history, benchmark, and archive artifacts. The canonical V8 OHLC remains immutable raw evidence, not an analysis-safe price series.

The frozen Yahoo cache is the only repository source with both historical daily OHLC and a provider-documented adjusted-close field for multiple markets. The Philippines Yahoo files are unavailable, and Vietnam provider documentation does not establish adjusted semantics. These facts determine the V4 proof-of-concept scope; they are not outcome-based exclusions.

OpenScience integration was called for by repository instructions, but no `openscience_research` tool or MCP server was available in this session. No OpenScience conclusion was invented; all conclusions below come from inspected frozen artifacts and cited primary provider/exchange documentation.

| artifact_type | path | row_count | security_count | semantics_known | used_in_v4 |
| --- | --- | --- | --- | --- | --- |
| ALTERNATE_PROCESSED_PRICE_PANELS | data/processed/paper | NOT_AGGREGATED | NOT_AGGREGATED | MIXED_YAHOO_ADJUSTED_AND_VN_UNVERIFIED | True |
| BENCHMARK_PRICE_COVERAGE_METADATA | data/quality/asean_ex_vn_eod_benchmark_coverage.csv | 140 | NOT_AVAILABLE | COVERAGE_REPORT_NOT_INDEX_RETURN_SERIES | True |
| CANONICAL_RAW_OHLC | research_data/point_in_time/processed/pit_historical_raw_ohlc_recovered_v8.parquet | 604422 | 257 | RAW_ONLY_CORPORATE_ACTION_UNRESOLVED | True |
| EXCHANGE_CALENDAR | paper_outputs/information_safe_cross_market_v1/audits/asean_exchange_calendar_v1_20260812.csv | 6465 | NOT_AVAILABLE | OBSERVED_AND_RULED_SESSIONS | True |
| PROVIDER_ACTION_METADATA | data/quality/corporate_action_anomalies.csv | 1887 | 168 | NONAUTHORITATIVE_DIAGNOSTIC | True |
| PSE_PUBLIC_RAW_CACHE | data/quarantine/psei_public_pse_source_20260705/ohlcv_1d/Philippines | NOT_AGGREGATED | NOT_AGGREGATED | RAW_UNADJUSTED | True |
| SEALED_50_SECURITY_COVERAGE | paper_outputs/asean_event_registry_v3_authoritative_pit/EVENT_ACQUISITION_COVERAGE_MATRIX.csv | 300 | 50 | SEARCH_COVERAGE_METADATA | True |
| SEALED_ACTION_METADATA | paper_outputs/asean_event_registry_v3_authoritative_pit/CORPORATE_ACTION_REGISTRY_V3.csv | 2296 | 121 | TERMS_UNVERIFIED | True |
| SEALED_CANDIDATE_FORENSICS | paper_outputs/asean_event_registry_v3_authoritative_pit/V12_CANDIDATE_FORENSIC_AUDIT.csv | 1460 | 37 | EVENT_TIME_METADATA | True |
| SEALED_EVENT_EVIDENCE | paper_outputs/asean_event_registry_v3_authoritative_pit/EVENT_EVIDENCE_LINKS_V3.csv | 1726 | NOT_AVAILABLE | METADATA_ONLY | True |
| SEALED_PRICE_FORENSICS | paper_outputs/asean_event_registry_v3_authoritative_pit/LARGE_PRICE_JUMP_AUDIT_V3.csv | 91 | 28 | RAW_JUMP_DIAGNOSTICS | True |
| SEALED_TIER2_CONTEXT | paper_outputs/asean_event_recovery_news_v1_6_public_archive_recovery_2021/PIT_NEWS_V1_6_PUBLIC_ARCHIVE_ADDITIONS.csv | 22 | 7 | DISCOVERY_ONLY | True |
| SEALED_V3_EVENT_REGISTRY | paper_outputs/asean_event_registry_v3_authoritative_pit/CANONICAL_EVENT_REGISTRY_V3.csv | 1460 | 37 | V3_ADDITIVE_ADJUDICATION | True |
| SECURITY_MASTER | research_data/point_in_time/processed/security_master_v2.parquet | 221 | 221 | IDENTITY_METADATA | True |
| STRICT_AND_COMPARISON_PIT_MEMBERSHIP | research_data/point_in_time/processed/pit_membership_daily_all_arms_v8.parquet | 897141 | 293 | KNOWN_POINT_IN_TIME_ARM_LABELS | True |
| TICKER_HISTORY | research_data/point_in_time/processed/ticker_history_v2.parquet | 1979 | 219 | DATED_IDENTITY_METADATA | True |
| VNSTOCK_DAILY_CACHE | data/cache/vnstock_daily_2016 | NOT_AGGREGATED | NOT_AGGREGATED | ADJUSTMENT_SEMANTICS_UNVERIFIED | True |
| YAHOO_CACHE_MANIFEST | data/manifests/asean_daily_extension_manifest.csv | 140 | 139 | PROVIDER_METADATA | True |
| YAHOO_CACHE_QUALITY | data/quality/yahoo_2016_coverage_by_ticker.csv | 140 | 139 | ADJ_CLOSE_AND_ACTION_FLAGS | True |
| YAHOO_DAILY_CACHE | data/cache/yahoo_daily_2016 | NOT_AGGREGATED | NOT_AGGREGATED | DOCUMENTED_ADJ_CLOSE_FIELD | True |
