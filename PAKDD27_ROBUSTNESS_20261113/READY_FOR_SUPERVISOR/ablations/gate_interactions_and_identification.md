# Gate interactions and identification limits

## Structure of the quality-control stack

The five record axes are separate fields in the registry (`underlying_event_validity`,
`disclosure_role`, `focal_entity`, `event_instrument`, `realization_status`/`materiality_status`).
The six gates are applied inside a single pass of `e4_measure.measure()`, in this order:
semantic -> canonical -> price_clock -> reference -> corp_action -> boundaries. Order matters
because each gate conditions what the next gate sees.

## Observed interaction channels

| removing | changes membership | changes canonical root | changes boundary | changes path length | changes censoring |
|---|---|---|---|---|---|
| semantic | yes | yes | yes | yes | no |
| canonical | yes | yes | yes | yes | no |
| price_clock | no | n/a | no | yes | no |
| reference | no | n/a | no | no | no |
| corp_action | no | n/a | no | no | no |
| boundaries | yes | n/a | yes | yes | no |

Reading the table: `semantic` and `canonical` act predominantly through composition - they
change who is measured, and therefore the cohort-level statistic - whereas `price_clock`,
`reference` and `corp_action` act, when they act at all, only on individual paths.
`boundaries` is the only gate that changes membership *and* paths at the same time, because
moving a window can leave an event with no valid observation.

## Identification limits

1. **No controlled isolation.** The `omit` switch disables a gate globally. There is no way to
   hold the canonical grouping fixed while re-running the semantic gate on exactly the same
   record set, because the record set is the semantic gate's output.
2. **Composition and measurement are entangled.** Every material gate changes both N and the
   median MRL. The cohort median therefore moves for two reasons at once, and the report
   separates them only through the matched-denominator paired contrast, which is itself
   conditional on the records surviving both runs.
3. **Identification is not monotone in admissibility.** The semantic ablation makes
   Recovery@100 'identified' by readmitting invalid events. Any statement of the form
   'the pipeline's tail is identified once the gate is removed' is an artefact of the
   admissibility rule.
4. **Denominators are run-specific.** Added and removed counts are not symmetric across gates
   and the matched denominators (31, 33, 32, 34, 34, 34) differ, so the six contrasts are
   not computed on a common sample.

## Consequence for the manuscript

The ablation section may report each contrast with its own denominator and must state that
the effects interact and are not additive. It may not present a sum, an average, or a
ranking of gate importance.
