# V8 event-census readiness policy

Frozen before V8 acquisition and adjudication on 2026-08-24. The denominator is the unchanged 248-security, four-market PIT universe over 2021–2026 (1,488 unique security-year cells). Vietnam is mandatory; neither the security universe nor the historical window may be narrowed.

`TRUE` requires 1,488/1,488 terminal cells, no blocking market/year concentration, no unresolved cell known to contain a candidate primary shock, and all four markets retained.

`PASS_WITH_WARNINGS` requires all of: overall terminal share at least 98%; each mandatory market terminal share at least 98%; no unresolved cell known to contain a candidate primary shock; no unresolved structural block concentrated entirely in one market-year; all four markets retained; and Vietnam retained.

`FALSE` applies otherwise. A failed access, empty truncated archive, paid/manual requirement, or unavailable provider is never `COMPLETE_NO_EVENT`. A market-year terminal share more than 10 percentage points below the four-market median sets `TEMPORAL_SELECTION_WARNING = TRUE` even when it does not change the gate.

