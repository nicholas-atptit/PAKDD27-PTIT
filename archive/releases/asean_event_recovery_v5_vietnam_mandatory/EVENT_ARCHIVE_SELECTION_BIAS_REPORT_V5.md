# Event Archive Selection Bias Report V5

Completeness is defined by the acquisition process, never by observed event count. Only 87 of 828 targeted security-year cells have terminal authoritative search states. The distribution is uneven across mandatory markets, so archive selection is **MATERIALLY_SELECTED** and the empirical scope is **NOT_SCIENTIFICALLY_READY**.

Official portal inspection confirmed that portal existence does not equal a complete denominator: Bursa returned 403 to the research client; SET exposes a symbol/category interface with a five-year boundary; IDX and HOSE/HNX did not yield frozen exhaustive symbol-year results. Authentication or technical controls were not bypassed.

| market | safe_securities | security_windows | complete | no_event_after_complete_search | partial | manual_required | paid_required | blocked | terminal_cells | terminal_share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Indonesia | 30 | 180 | 15 | 0 | 21 | 0 | 144 | 0 | 15 | 0.08333333333333333 |
| Malaysia | 30 | 180 | 30 | 0 | 0 | 150 | 0 | 0 | 30 | 0.16666666666666666 |
| Thailand | 49 | 294 | 27 | 3 | 6 | 0 | 258 | 0 | 30 | 0.10204081632653061 |
| Vietnam | 29 | 174 | 12 | 0 | 24 | 138 | 0 | 0 | 12 | 0.06896551724137931 |

Incomplete and inaccessible cells are retained as `MANUAL_REQUIRED`, `PAID_REQUIRED`, `PARTIAL`, or blocked states. Zero records in those cells are never interpreted as no event.
