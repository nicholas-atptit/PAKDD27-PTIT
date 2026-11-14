# Authoritative Source Web Verification V3

Verification was limited to public official routes and the sealed V1.2 provider
audit. No CAPTCHA, authentication, rate limit, or access control was bypassed.

| market | source_name | official_domain | historical_archive_available | browser_access | programmatic_access | date_range_known | automation_blocked | manual_access_required | paid_access_required |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Indonesia | IDX Official Disclosures | www.idx.co.id | PARTIAL | PARTIAL_OR_403_AUTOMATION_DEPENDENT | PARTIAL_RATE_LIMITED | 2023-08 through 2026-07-01 in sealed V1.2 snapshot | False | True | True |
| Malaysia | Bursa Malaysia Company Announcements | www.bursamalaysia.com | COMPLETE_FOR_V3_WINDOW_IN_SEALED_PILOT | True | True | 2021-01-01 through 2026-07-01 in sealed V1.2 snapshot | False | False | False |
| Philippines | PSE EDGE Company Disclosures | edge.pse.com.ph | PARTIAL | True | PARTIAL | 2024-08 through 2026-07-01 in sealed V1.2 snapshot | False | True | False |
| Thailand | SET Company News and Market Alerts | www.set.or.th | ROLLING_FIVE_YEARS | True | True | 2021-08-20 through 2026-07-01 in sealed V1.2 snapshot | False | True | True |
| Vietnam | HOSE Listed-Organization Disclosures | www.hsx.vn | PARTIAL | JAVASCRIPT_REQUIRED | PARTIAL | 2025-01-01 through 2026-07-01 in sealed V1.2 snapshot | False | True | False |

Public official routes recorded in the registry:

- SET listed-company news: https://www.set.or.th/en/market/news-and-alert/news?newsType=company
- Bursa company announcements: https://www.bursamalaysia.com/bm/market_information/announcements/company_announcement
- PSE EDGE disclosures: https://edge.pse.com.ph/
- HOSE disclosures: https://www.hsx.vn/vi/quy-dinh-hose/cong-bo-thong-tin
- IDX official site: https://www.idx.co.id/ (generic automated access returned 403 during verification; the frozen official snapshot was not bypassed)

Only metadata, headline, timestamp, identifier, URL, and hashes are stored. Full
copyrighted article bodies are not copied into V3.
