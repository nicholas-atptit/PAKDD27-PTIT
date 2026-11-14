# Philippines Price Forensic V4

The 62 V3-unresolved Philippine jumps are isolated from all other markets. V4 identifies 17 exact +50% pre-24-March-2020 observations as `TRUE_MARKET_MOVE` under the then-applicable PSE upper static threshold. The remaining rows stay unresolved. This limited classification does not establish corporate-action safety, because the repository histories are raw/unadjusted and no complete official action-factor ledger exists.

PSE materials describe static price thresholds and adjusted reference-price mechanics; the [PSE investor page](https://www.pse.com.ph/investing-at-pse/) records the +50% ceiling, while the [2020 PSE notice](https://www.pse.com.ph/pse-reduces-lower-static-threshold-of-share-prices/) documents the later lower-threshold change. These rules make exact ceiling moves plausible but cannot repair or certify the full series.

`PRICE_LAYER_PH_READY = FALSE`. Philippine rows are not allowed to contaminate the ID/MY/TH proof-of-concept.

| classification | jumps |
| --- | --- |
| UNRESOLVED | 46 |
| TRUE_MARKET_MOVE | 17 |
| TICKER_OR_SECURITY_MAPPING | 1 |
| PROVIDER_SPLICE | 1 |
