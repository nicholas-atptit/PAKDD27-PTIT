# Semantic review QA V8

The prespecified 600-row sample is present, but reviewer labels are deterministic rules, not two human reviewers. The candidate universe still contains unbounded full-document gaps, so the semantic gate fails regardless of nominal agreement.

| sample_size | overall_agreement | cohen_kappa | primary_precision | primary_recall | false_primary_rate | false_nonprimary_rate | price_outcome_used_count | reviewer_types | independent_human_reviewers | unbounded_not_assessable | gate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 600 | 0.9133333333333333 | 0.8228530872959546 | 0.95 | 1.0 | 0.05 | 0.0 | 0 | ['DETERMINISTIC_RULE'] | 0 | 2216 | FALSE |

## Agreement by market

| market | agreement |
| --- | --- |
| Indonesia | 0.952076677316294 |
| Malaysia | 0.9615384615384616 |
| Thailand | 0.8599221789883269 |
| Vietnam | 1.0 |
