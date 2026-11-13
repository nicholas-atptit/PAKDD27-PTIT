# V7 independent missed-event recall policy

Frozen on 2026-08-24 before selecting or evaluating V7 challenge results.

Select 100 terminal security-year cells deterministically, stratified by market, year, terminal state, and disclosure density, without using event lists or price outcomes as search seeds. Search through independent routes in the fixed fallback order. When one route is blocked, rate-limited, unavailable, or times out, attempt at least two further legitimate routes where available. Never bypass access controls.

`TRUE` requires at least 80 evaluable cells, at least 15 per market, all six years, zero critical misses, and a valid-event miss rate no greater than 1%. `PASS_WITH_WARNINGS` requires at least 60 evaluable cells, at least 10 per market, five years, zero critical misses, and a miss rate no greater than 2%. Unevaluable cells never count as successes.
