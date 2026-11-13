# Event Recall QA Policy V6

This policy was frozen on `2026-08-24T00:00:00+00:00` before V6 acquisition outcomes were counted.

The challenge set contains at least 40 terminal security-year cells, stratified by market and year with seed `20260824`. Its independent retrieval process must not use the canonical registry as a search seed. A critical missed event is never tolerated.

`TRUE` requires at least 20 independent-channel events, capture saturation of at least 95%, zero critical misses, and a missed-valid-event rate no greater than 1%. `PASS_WITH_WARNINGS` requires at least 20 independent-channel events, capture saturation of at least 90%, zero critical misses, and a missed-valid-event rate no greater than 2%. Fewer than 40 challenge cells, an underpowered independent channel, any critical miss, or worse recall yields `FALSE`.

Capture–recapture estimates are diagnostic only. They neither create synthetic events nor increase the registry count. Dependence between channels, event-profile bias, heterogeneous capture probability, and language/source differences must be reported.
