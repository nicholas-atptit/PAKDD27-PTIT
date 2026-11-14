# Paper 2 recall diagnostic report

Two distinct quantities are reported and never conflated.

## REGISTRY_CENSUS_VALIDITY

- Terminal-cell integrity challenge: historical campaign-three open-challenge searches covered 377 evaluable blinded cells with 0 critical primary-shock misses (one-sided 95% upper bound 0.000000). No NEW primary shock was ever confirmed inside a terminal cell, so no registry invalidation was triggered.
- Critical-failure rule (standing): a CONFIRMED new primary shock in a security-year cell already labeled terminal invalidates that terminal state, triggers registry repair, and reruns the relevant census QA before recovery.

## INDEPENDENT_RETRIEVER_PERFORMANCE

- Positive-control rediscovery (historical campaign-three): 0/400 controls rediscovered; known-primary rediscovery 0/80; general sensitivity point estimate 0.0. This is an independent-retriever sensitivity failure, NOT evidence about the registry's completeness, and under the frozen Paper 2 policy it is not by itself a mechanical restart blocker.
- Current authoritative AI-searcher packets (C/D): plans prepared, zero searches executed, because their routes overlap the V9 exhausted-route registry whose only retry clearance is documented material interface change or new licensed access. No recall bound from those packets is calculable today.

## Market-level diagnostics

| scope            | market    | year   | source      |   rediscovered |   trials |   sensitivity |   lower_95 |   upper_95 | status     |
|:-----------------|:----------|:-------|:------------|---------------:|---------:|--------------:|-----------:|-----------:|:-----------|
| POSITIVE_CONTROL | Indonesia | ALL    | MULTI_ROUTE |              0 |       44 |             0 |          0 |  0.0804199 | CALCULATED |
| POSITIVE_CONTROL | Malaysia  | ALL    | MULTI_ROUTE |              0 |       32 |             0 |          0 |  0.108881  | CALCULATED |
| POSITIVE_CONTROL | Thailand  | ALL    | MULTI_ROUTE |              0 |       94 |             0 |          0 |  0.0384834 | CALCULATED |
| POSITIVE_CONTROL | Vietnam   | ALL    | MULTI_ROUTE |              0 |       30 |             0 |          0 |  0.115703  | CALCULATED |
| POSITIVE_CONTROL | ALL       | ALL    | MULTI_ROUTE |              0 |      200 |             0 |          0 |  0.0182753 | CALCULATED |

No search result was fabricated; unexecuted assignments remain unexecuted.
