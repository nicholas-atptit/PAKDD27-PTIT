# V7 input provenance and starting-state report

The sealed V6 manifest verified before V7. Its 248-security universe, 226-safe-security price layer, 1,488-cell denominator, 39,496-event registry, and 8,178 title candidates were retained without redesign or period narrowing.

Live acquisition was isolated under `raw_acquisition/`; deterministic adjudication reads only frozen snapshots. OpenScience was materially relevant but unavailable in the active tool context, so no OpenScience conclusion was invented.

| path | version | source_type | coverage_status | used_in_v7 |
| --- | --- | --- | --- | --- |
| research_data/point_in_time/processed/security_master_v2.parquet | V2 | SECURITY_MASTER | AVAILABLE | True |
| research_data/point_in_time/processed/pit_membership_daily_all_arms_v8.parquet | PIT_V8 | PIT_MEMBERSHIP | AVAILABLE | True |
| paper_outputs/asean_event_recovery_v6_full_coverage/manifest.json | V6 | SEALED_STARTING_RELEASE | AVAILABLE | True |
| paper_outputs/asean_event_recovery_v6_full_coverage/CANONICAL_EVENT_REGISTRY_V6.csv | V6 | SEALED_EVENT_REGISTRY | AVAILABLE | True |
| paper_outputs/asean_event_recovery_v6_full_coverage/FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet | V6 | SEALED_PRICE_PANEL | AVAILABLE | True |
| paper_outputs/asean_event_recovery_v7_census_closure/EVENT_COVERAGE_LEDGER_V7.csv | V7 | COVERAGE_LEDGER | AVAILABLE | True |
| paper_outputs/asean_event_recovery_v7_census_closure/PRIMARY_SHOCK_SEMANTIC_AUDIT_V7.csv | V7 | SEMANTIC_ADJUDICATION | AVAILABLE | True |
| paper_outputs/asean_event_recovery_v7_census_closure/MISSED_EVENT_CHALLENGE_V7.csv | V7 | INDEPENDENT_RECALL_CHALLENGE | AVAILABLE | True |
| paper_outputs/asean_event_recovery_v7_census_closure/CANONICAL_EVENT_REGISTRY_V7.csv | V7 | CANONICAL_EVENT_REGISTRY | AVAILABLE | True |
| config/event_recovery/recovery_v7/PRIMARY_SHOCK_SEMANTIC_POLICY_V7.yaml | V7_POLICY | FROZEN_SEMANTIC_POLICY | AVAILABLE | True |
| config/event_recovery/recovery_v7/EVENT_RECALL_QA_POLICY_V7.yaml | V7_POLICY | FROZEN_RECALL_POLICY | AVAILABLE | True |
| config/event_recovery/recovery_v7/EVENT_CENSUS_READINESS_POLICY_V7.yaml | V7_POLICY | FROZEN_CENSUS_POLICY | AVAILABLE | True |
| config/event_recovery/recovery_v7/EVENT_OVERLAP_POLICY_V7.yaml | V7_POLICY | FROZEN_OVERLAP_POLICY | AVAILABLE | True |
| paper_outputs/asean_event_recovery_v7_census_closure/raw_acquisition/cell_closure/official_cell_attempts | V7_RAW | OFFICIAL_CELL_CLOSURE_CAPTURES | AVAILABLE | True |
| paper_outputs/asean_event_recovery_v7_census_closure/raw_acquisition/challenge/routes | V7_RAW | INDEPENDENT_CHALLENGE_ROUTE_CAPTURES | AVAILABLE | True |
| OPENSCIENCE_TOOL_CAPABILITY | ACTIVE_SESSION | SCIENTIFIC_RESEARCH_INTEGRATION | UNAVAILABLE_IN_ACTIVE_TOOL_CONTEXT | False |
