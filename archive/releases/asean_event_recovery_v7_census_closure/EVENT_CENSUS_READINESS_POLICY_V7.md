# V7 event-census readiness policy

Frozen on 2026-08-24 before V7 cell-closure results.

The denominator remains all 1,488 security-year cells. `TRUE` requires complete terminal coverage in every market, zero structurally unresolved cells, a `TRUE` recall gate, and zero critical misses. `PASS_WITH_WARNINGS` requires at least 98% terminal overall, at least 95% in every market, at most 2% structurally unresolved overall, at most 5% unresolved in any market or year, a passing recall gate, zero critical misses, and a valid B-only event rate no greater than 1%. Otherwise the gate is `FALSE`.

Inaccessible cells are never converted to `COMPLETE_NO_EVENT`, and the denominator is never reduced.
