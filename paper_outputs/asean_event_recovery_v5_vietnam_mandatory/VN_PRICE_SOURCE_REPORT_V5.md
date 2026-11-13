# Vietnam Price Source Report V5

## Decision

VCI history, frozen through Vnstock before deterministic adjudication, is selected as an **independently validated corporate-action-normalized price source with warnings**. It is not labelled shareholder total return. The package documentation exposes VCI and KBS quote sources ([Vnstock quote documentation](https://github.com/vnstock-hq/vnstock-agent-guide/blob/main/docs/vnstock/advanced-usage/06-quote-price-api.md)); the VCI reference layer also exposes dated corporate events ([Vnstock reference-layer documentation](https://vnstocks.com/docs/vnstock-data/reference-layer-v3)). Vietcap's exchange guidance explains that ex-right reference prices are adjusted for dividends and rights ([Vietcap HSX trading guidance](https://www.vietcap.com.vn/san-pham-tai-chinh/quy-dinh-chung-khoan-co-so/quy-dinh-giao-dich-san-hsx)).

Those documents do not explicitly label the API `close` field as adjusted. Therefore semantics are `PASS_WITH_WARNINGS`, supported empirically by independent KBS return-path agreement, stable security-specific level ratios, and no large discontinuities on mapped action dates. No universal level factor is used.

## Inventory

| provider | source_path | security_count | date_start | date_end | frequency | open_field | high_field | low_field | close_field | adjusted_close_field | split_adjusted | dividend_adjusted | total_return_adjusted | documented_semantics | corporate_action_support | ticker_mapping_quality | trading_calendar_quality | access_type | source_authority | candidate_for_recovery |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VCI_VIA_VNSTOCK | paper_outputs/asean_event_recovery_v5_vietnam_mandatory/raw_acquisition/vci_prices | 62 | 2015-01-05 | 2026-06-01 | DAILY | open | high | low | close | NONE_EXPLICIT | EMPIRICALLY_SUPPORTED_WITH_WARNINGS | EMPIRICALLY_SUPPORTED_WITH_WARNINGS | False | VCI history field not explicitly labelled adjusted; action-date behavior and independent KBS return paths support corporate-action-normalized price semantics | VCI/Vnstock Reference.events.calendar frozen separately | EXACT_STRICT_PIT_TICKER_TO_SECURITY_ID | OBSERVED_VCI_SESSIONS | PUBLIC_PYTHON_CLIENT_FROZEN_SNAPSHOT | DOCUMENTED_TRUSTED_VENDOR_NOT_EXCHANGE_ACTION_MASTER | True |
| KBS_VIA_VNSTOCK_DATA | data/cache/vnstock_daily_2016 | 30 | 2016-01-04 | 2026-06-01 | DAILY | open | high | low | close | NONE | UNVERIFIED | UNVERIFIED | False | Repository manifest explicitly blocks adjusted-return labels | NONE_VERIFIED | EXACT_CURRENT_VN30 | OBSERVED_KBS_SESSIONS | FROZEN_REPOSITORY_CACHE | VENDOR_CACHE | False |
| CANONICAL_V8_MIXED_KBS_YAHOO | research_data/point_in_time/processed/pit_historical_raw_ohlc_recovered_v8.parquet | 48 | 2016-01-04 | 2026-06-01 | DAILY | open | high | low | close | NONE | MIXED_UNRESOLVED | MIXED_UNRESOLVED | False | Raw provenance retained; 26 synchronized Yahoo/KBS splices plus one MBB transition | DIAGNOSTIC_ONLY | SECURITY_ID_RESOLVED | OBSERVED_SESSIONS | FROZEN_REPOSITORY_PANEL | MIXED_VENDOR | False |
| VNDIRECT | NOT_FOUND_IN_REPOSITORY | 0 |  |  | NOT_AVAILABLE |  |  |  |  |  | NOT_ASSESSABLE | NOT_ASSESSABLE | NOT_ASSESSABLE | NO_REPOSITORY_ARTIFACT | NOT_AVAILABLE | NOT_ASSESSABLE | NOT_ASSESSABLE | NOT_AVAILABLE | NOT_ASSESSABLE | False |
| SSI | NOT_FOUND_IN_REPOSITORY | 0 |  |  | NOT_AVAILABLE |  |  |  |  |  | NOT_ASSESSABLE | NOT_ASSESSABLE | NOT_ASSESSABLE | NO_REPOSITORY_ARTIFACT | NOT_AVAILABLE | NOT_ASSESSABLE | NOT_ASSESSABLE | NOT_AVAILABLE | NOT_ASSESSABLE | False |
| TCBS | NOT_FOUND_IN_REPOSITORY | 0 |  |  | NOT_AVAILABLE |  |  |  |  |  | NOT_ASSESSABLE | NOT_ASSESSABLE | NOT_ASSESSABLE | NO_REPOSITORY_ARTIFACT | NOT_AVAILABLE | NOT_ASSESSABLE | NOT_ASSESSABLE | NOT_AVAILABLE | NOT_ASSESSABLE | False |
| CAFEF | NOT_FOUND_IN_REPOSITORY | 0 |  |  | NOT_AVAILABLE |  |  |  |  |  | NOT_ASSESSABLE | NOT_ASSESSABLE | NOT_ASSESSABLE | NO_REPOSITORY_ARTIFACT | NOT_AVAILABLE | NOT_ASSESSABLE | NOT_ASSESSABLE | NOT_AVAILABLE | NOT_ASSESSABLE | False |
| FIIN | NOT_FOUND_IN_REPOSITORY | 0 |  |  | NOT_AVAILABLE |  |  |  |  |  | NOT_ASSESSABLE | NOT_ASSESSABLE | NOT_ASSESSABLE | NO_REPOSITORY_ARTIFACT | NOT_AVAILABLE | NOT_ASSESSABLE | NOT_ASSESSABLE | NOT_AVAILABLE | NOT_ASSESSABLE | False |

## Cross-source result

- Safe Vietnam securities: **29 / 62 (46.8%)**.
- All safe series have at least 500 overlap observations, return correlation ≥ 0.99, out-of-sample ratio drift ≤ 5%, and zero 2021+ absolute jumps ≥ 40%.
- Excluded identities remain in `VN_SECURITY_PRICE_READINESS_V5.csv`; the most common blocker is absent independent KBS overlap.

| ticker | overlap_rows | daily_return_correlation | out_of_sample_ratio_drift | vci_absolute_jumps_ge_40pct | safe_for_recovery | exclusion_reason |
| --- | --- | --- | --- | --- | --- | --- |
| MBB | 1345 | 0.9996785840208753 | 0.0005142098978299092 | 0 | True | NONE |
| HHS | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| PLX | 1345 | 0.9999759482090634 | 0.00011323219603909251 | 0 | True | NONE |
| LPB | 1345 | 0.9997904887222805 | 0.00237038353314567 | 0 | True | NONE |
| VNM | 1345 | 0.9999789723080985 | 0.0020791241248616643 | 0 | True | NONE |
| HCM | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| NVL | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| ACB | 1345 | 0.9997219939831531 | 0.00016957697419683893 | 0 | True | NONE |
| PVT | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| VIC | 1345 | 0.9999981093466715 | 0.0 | 0 | True | NONE |
| BID | 1345 | 0.9999558196794377 | 7.518773816794777e-05 | 0 | True | NONE |
| VPB | 1345 | 0.9999165026369956 | 0.0009289363678588458 | 0 | True | NONE |
| HDB | 1345 | 0.9997798852375829 | 0.0010362694300518616 | 0 | True | NONE |
| VJC | 1345 | 0.9999958110801485 | 0.0 | 0 | True | NONE |
| KBC | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| ITA | 0 |  |  | 0 | False | PRICE_END_BEFORE_2026_05;INSUFFICIENT_OVERLAP |
| VCB | 1345 | 0.9999749749859318 | 0.00045938338267581535 | 0 | True | NONE |
| TCH | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| GMD | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| PDR | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| HSG | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| SHB | 1342 | 0.9996747675237627 | 8.47318800878405e-06 | 0 | True | NONE |
| ROS | 0 |  |  | 0 | False | VCI_ROWS_LT_500;PRICE_END_BEFORE_2026_05;INSUFFICIENT_OVERLAP |
| FLC | 0 |  |  | 0 | False | PRICE_END_BEFORE_2026_05;INSUFFICIENT_OVERLAP |
| CII | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| VHM | 1345 | 0.9999752011855455 | 0.0 | 0 | True | NONE |
| CTG | 1345 | 0.9999076642870485 | 0.0002315239284599313 | 0 | True | NONE |
| SBT | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| POW | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| PVD | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| HAG | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| NT2 | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| TPB | 1345 | 0.9997844139090635 | 0.001636181299837558 | 0 | True | NONE |
| VRE | 1345 | 0.9999759275727482 | 0.0 | 0 | True | NONE |
| HPG | 1345 | 0.9998869314303203 | 0.00044136831185803693 | 0 | True | NONE |
| SAB | 1345 | 0.9999808395167098 | 1.4790796636354742e-06 | 0 | True | NONE |
| STB | 1345 | 1.0 | 0.0 | 0 | True | NONE |
| TCB | 1345 | 0.9999675408592537 | 0.0 | 0 | True | NONE |
| CTD | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| VIB | 1345 | 0.999776778823578 | 0.00035097975264386516 | 0 | True | NONE |
| DHG | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| PPC | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| SSB | 1293 | 0.9998430192545698 | 0.0020376979296699016 | 0 | True | NONE |
| PNJ | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| BCM | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| GAS | 1345 | 0.9999921948320614 | 0.0008621102868269226 | 0 | True | NONE |
| EIB | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| MWG | 1345 | 0.9999887021602866 | 0.0004032594672300771 | 0 | True | NONE |
| MSN | 1345 | 0.9999986090663404 | 0.0 | 0 | True | NONE |
| KDH | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| REE | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| HNG | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| BMP | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| HVG | 0 |  |  | 0 | False | PRICE_END_BEFORE_2026_05;INSUFFICIENT_OVERLAP |
| FPT | 1345 | 0.9999882505731064 | 7.339446691134732e-05 | 0 | True | NONE |
| KDC | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| VPL | 263 |  |  | 0 | False | VCI_ROWS_LT_500;INSUFFICIENT_OVERLAP |
| DGC | 1345 | 0.9999919912233177 | 0.0 | 0 | True | NONE |
| BVH | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
| SSI | 1345 | 0.9999204673906725 | 0.0014508346374542125 | 0 | True | NONE |
| GVR | 1345 | 0.9999834383017163 | 0.00048630240351577037 | 0 | True | NONE |
| DPM | 0 |  |  | 0 | False | INSUFFICIENT_OVERLAP |
