# V7 primary-shock semantic-review QA

The frozen semantic policy was applied to all 8,178 V6 title/source-metadata candidates. No price or return data were loaded. Ambiguous metadata failed closed.

- QA sample: 400 candidates, selected deterministically and independently of price outcomes.
- Reviewer A: deterministic concept/negation policy.
- Reviewer B: independently encoded conservative lexical rulebook.
- Overall agreement: 0.870
- Cohen's kappa: 0.776
- Primary-shock precision against reviewer B: 0.974
- False-primary rate: 0.026
- False-nonprimary rate: 0.051
- Ambiguous events admitted as primary: 0
- Semantic validation gate: **PASS_WITH_WARNINGS**

The second label is an independent deterministic metadata review, not a human review of full documents. That limitation is retained even when the frozen numerical thresholds pass.

## Agreement by market

| market | agreement |
| --- | --- |
| Indonesia | 0.8672566371681416 |
| Malaysia | 0.9615384615384616 |
| Thailand | 0.8599221789883269 |
| Vietnam | 1.0 |

## Full candidate disposition

| market | semantic_status | events |
| --- | --- | --- |
| Indonesia | HIGH_CONFIDENCE_PRIMARY_SHOCK | 14 |
| Indonesia | NOT_ASSESSABLE | 1143 |
| Indonesia | REJECTED_AS_PRIMARY | 12 |
| Indonesia | ROUTINE_EVENT | 840 |
| Indonesia | SECONDARY_EVENT | 102 |
| Malaysia | HIGH_CONFIDENCE_PRIMARY_SHOCK | 2 |
| Malaysia | NOT_ASSESSABLE | 269 |
| Malaysia | REJECTED_AS_PRIMARY | 1 |
| Malaysia | ROUTINE_EVENT | 402 |
| Malaysia | SECONDARY_EVENT | 5 |
| Thailand | HIGH_CONFIDENCE_PRIMARY_SHOCK | 64 |
| Thailand | NOT_ASSESSABLE | 804 |
| Thailand | REJECTED_AS_PRIMARY | 306 |
| Thailand | ROUTINE_EVENT | 3703 |
| Thailand | SECONDARY_EVENT | 504 |
| Vietnam | NOT_ASSESSABLE | 6 |
| Vietnam | SECONDARY_EVENT | 1 |
