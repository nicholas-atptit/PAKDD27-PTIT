# V5 Input and Provenance Report

V5 re-hashed the sealed V0, V1.0–V1.6, recovery_v2, event_registry_v3, and V4 manifests and every artifact listed by those manifests. The strict PIT universe remains 292 securities and the unfiltered multi-arm union remains 293.

Repository search covered the V4 ontology, registry, adjusted-price cache, all located Vietnam OHLC/cache variants, provider manifests, action metadata, ticker/security mappings, exchange calendar, and benchmark/processed price materializations. VNDIRECT, SSI, TCBS, CafeF, and Fiin historical caches were not present.

The repository called for OpenScience when scientific retrieval materially applies, but no `openscience_research` tool or MCP server was exposed in this session. No OpenScience result was fabricated; acquisition and adjudication are documented directly below.

| artifact_type | path | row_count | security_count | semantics | used_in_v5 |
| --- | --- | --- | --- | --- | --- |
| CANONICAL_RAW_OHLC | research_data/point_in_time/processed/pit_historical_raw_ohlc_recovered_v8.parquet | 604422 | 257 | MIXED_RAW_PROVIDER_SEMANTICS | True |
| FROZEN_VCI_ACQUISITION_MANIFEST | paper_outputs/asean_event_recovery_v5_vietnam_mandatory/raw_acquisition/VN_VCI_ACQUISITION_MANIFEST_V5.json | NOT_TABULAR | NOT_AVAILABLE | ACQUISITION_PROVENANCE | True |
| FROZEN_VCI_ACTION_EVENTS | paper_outputs/asean_event_recovery_v5_vietnam_mandatory/raw_acquisition/vci_vn_corporate_events_2015_2026.csv | 30396 | 1826 | DOCUMENTED_VENDOR_REFERENCE_EVENTS | True |
| FROZEN_VCI_DAILY_PRICES | paper_outputs/asean_event_recovery_v5_vietnam_mandatory/raw_acquisition/vci_prices | NOT_AGGREGATED | NOT_AGGREGATED | CORPORATE_ACTION_NORMALIZED_VENDOR_PRICE_WITH_WARNINGS | True |
| OPENSCIENCE_INTEGRATION | TOOL_ENVIRONMENT | NOT_APPLICABLE | NOT_APPLICABLE | NO_OPENSCIENCE_RESEARCH_TOOL_EXPOSED | False |
| PIT_VIETNAM_RAW_FRAGMENTS | research_data/point_in_time/raw_prices/Vietnam | NOT_AGGREGATED | NOT_AGGREGATED | MIXED_KBS_YAHOO_RAW | True |
| PROCESSED_VN_SOURCE_HISTORY | data/processed/paper/source_history/vietnam_vnstock_daily_2016_2026-06-01.parquet | 68393 | 30 | ADJ_CLOSE_NULL | False |
| REPOSITORY_OHLC_CACHE | data/ohlcv/1d | NOT_AGGREGATED | NOT_AGGREGATED | RAW_UNADJUSTED | False |
| SECURITY_MASTER | research_data/point_in_time/processed/security_master_v2.parquet | 221 | 221 | IDENTITY_METADATA | True |
| STRICT_PIT_MEMBERSHIP | research_data/point_in_time/processed/pit_membership_daily_all_arms_v8.parquet | 897141 | 293 | POINT_IN_TIME | True |
| TICKER_HISTORY | research_data/point_in_time/processed/ticker_history_v2.parquet | 1979 | 219 | DATED_IDENTITY_METADATA | True |
| TRADING_CALENDAR | paper_outputs/information_safe_cross_market_v1/audits/asean_exchange_calendar_v1_20260812.csv | 6465 | NOT_AVAILABLE | OBSERVED_AND_RULED_SESSIONS | True |
| V3_ACTION_METADATA | paper_outputs/asean_event_registry_v3_authoritative_pit/CORPORATE_ACTION_REGISTRY_V3.csv | 2296 | 121 | TERMS_UNVERIFIED | True |
| V4_ADJUSTED_PRICE_CACHE | paper_outputs/asean_event_recovery_v4_end_to_end/RECOVERY_PRICE_PANEL_V4.parquet | 252251 | 109 | DOCUMENTED_VENDOR_ADJUSTED_PRICE_LEVEL | True |
| V4_EVENT_REGISTRY | paper_outputs/asean_event_recovery_v4_end_to_end/CANONICAL_EVENT_REGISTRY_V4.csv | 1460 | 37 | SEALED_ADDITIVE_REGISTRY | True |
| V4_PRIMARY_SHOCK_ONTOLOGY | paper_outputs/asean_event_recovery_v4_end_to_end/RECOVERY_EVENT_ONTOLOGY_V4.yaml | NOT_TABULAR | NOT_AVAILABLE | SEALED_EX_ANTE_ONTOLOGY | True |
| V4_SEARCH_DENOMINATOR | paper_outputs/asean_event_recovery_v4_end_to_end/FULL_EVENT_ACQUISITION_COVERAGE_V4.csv | 1752 | 292 | SEARCH_PROCESS_METADATA | True |
| VNSTOCK_KBS_DAILY_CACHE | data/cache/vnstock_daily_2016 | NOT_AGGREGATED | NOT_AGGREGATED | ADJUSTMENT_SEMANTICS_UNVERIFIED | True |
| VNSTOCK_KBS_MANIFEST | data/manifests/vietnam_daily_extension_manifest.csv | 30 | 30 | EXPLICIT_ADJUSTED_CLOSE_UNAVAILABLE | True |
| VNSTOCK_KBS_QUALITY | data/quality/vietnam_2016_daily_coverage.csv | 30 | 30 | ADJUSTMENT_SEMANTICS_UNVERIFIED | True |
| VNSTOCK_RAW_2021_CACHE | data/raw/vnstock/1d | NOT_AGGREGATED | NOT_AGGREGATED | RAW_UNADJUSTED | False |
