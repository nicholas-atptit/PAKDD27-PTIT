# V8 recall-validation policy

Frozen before V8 challenge selection and retrieval on 2026-08-24. Recall is a dataset-level QA authorization gate, never a requirement that each empirical row was sampled into the challenge.

The open missed-event challenge hides canonical rows and does not seed discovery from registry titles. `TRUE` requires at least 300 evaluable cells, at least 60 per market, all six years, zero critical primary misses, a one-sided 95% exact upper bound for the primary-shock miss probability no greater than 1%, and no independence/fallback violation.

The positive-control challenge requires at least 200 evaluable `COMPLETE_WITH_EVENTS` cells, hidden event metadata, general known-event rediscovery sensitivity at least 80%, and known-primary rediscovery sensitivity at least 90% when at least 40 primary controls are available. Exact confidence intervals and small-primary-control limitations are mandatory.

`PASS_WITH_WARNINGS` still requires zero critical primary misses and no independence violation, but permits 200 open cells, 40 per market, a primary-miss upper bound no greater than 2%, 100 positive-control cells, general sensitivity at least 70%, and primary sensitivity at least 80%. `FALSE` applies otherwise. Zero new discoveries alone never passes recall.

