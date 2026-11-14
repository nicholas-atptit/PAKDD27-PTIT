# V8 residual acquisition requirements

All 717 V7 queue rows were consumed. No new route established completed security-year enumeration, so zero cells were falsely closed. The exact manual, paid, issuer, or exchange action remains in the CSV.

| market | requirement_type | cells |
| --- | --- | --- |
| Indonesia | MANUAL_PUBLIC | 59 |
| Indonesia | PAID_VENDOR | 118 |
| Malaysia | MANUAL_PUBLIC | 198 |
| Thailand | ARCHIVE_UNAVAILABLE | 84 |
| Vietnam | EXCHANGE_REQUEST | 248 |
| Vietnam | ISSUER_REQUEST | 10 |

## Live route audit

| market | route | official_url | access_status | historical_scope_observed | enumeration_complete | new_interface_found | repeated_dead_end_avoided | coverage_cells_closed | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Indonesia | IDX historical listed-company disclosure export | https://www.idx.co.id/ | PUBLIC_SITE_DISCOVERY_ONLY | No new complete 2021-2026 per-security export established | False | False | True | 0 | V7 paid/export requirements remain; HTTP success is not enumeration proof. |
| Malaysia | Bursa company-announcement interface | https://www.bursamalaysia.com/market_information/announcements/company_announcement | PUBLIC_MANUAL_INTERFACE | Search form available but no complete 198-cell export captured; historical package/licence information remains separate | False | True | True | 0 | Cloudflare was not bypassed and no failed automated request was repeated. |
| Thailand | SET company-news interface | https://www.set.or.th/en/market/news-and-alert/news | PUBLIC_MANUAL_INTERFACE_WITH_FIVE_YEAR_LIMIT | Interface states back to five years and did not establish the missing 2021-01-01 through 2021-08-23 enumeration | False | True | True | 0 | No HTTP-400 endpoint retry; exchange export or issuer/SEC evidence remains required. |
| Vietnam | HOSE and issuer disclosure routes | https://www.hsx.vn/ | ISSUER_DOCUMENT_ROUTES_FOUND_FOR_TARGETED_SEMANTICS | Targeted 2025-2026 documents found but no complete 2021-2026 per-security archive enumeration | False | True | True | 0 | Semantic documents cannot prove full security-year census closure. |
