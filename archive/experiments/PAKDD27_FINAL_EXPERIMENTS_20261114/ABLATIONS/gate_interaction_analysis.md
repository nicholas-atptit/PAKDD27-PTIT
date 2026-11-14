# Gate interaction analysis

## Execution order

The six gates are applied inside one pass of `e4_measure.measure()` in this fixed order:

`semantic -> canonical -> price_clock -> reference -> corp_action -> boundaries`

Removing an upstream gate changes what every downstream gate sees, so the six contrasted runs
are not six independent experiments on a common sample. Each was nevertheless started from the
identical baseline context: the same registry (359 records), the same panel, the same
parameters, and a freshly built context. Nothing was chained from a previous ablation.

## What each gate can move

| gate | membership | canonical root | boundary | path length | censoring |
|---|---|---|---|---|---|
| semantic | yes | no | yes | yes | no |
| canonical | yes | no | yes | yes | no |
| price_clock | no | no | no | yes | no |
| reference | no | no | no | no | no |
| corp_action | no | no | no | no | no |
| boundaries | yes | no | yes | yes | no |

Three distinct kinds of effect appear, and the table above separates them:

1. **Membership** - `semantic` admits 25 records and drops
   3; `canonical` admits
   5 and drops 1.
2. **Path at fixed membership** - `price_clock` changes
   2 path lengths and no outcome;
   `boundaries` changes 3 paths and removes
   2 events.
3. **Estimand availability** - removing `semantic` readmits a censored episode, the KM curve reaches
   zero again, and Recovery@100 becomes arithmetically "identified" at
   0.9383. That identification is produced by admitting
   events the study rejects; it is not evidence that the tail is estimable.

## Why three gates are null here - and why "null" is not "inert"

- **reference**: inside the included cohort every reference is clock-valid and at most one session
  stale, so the gate has nothing left to reject *there*. It is binding at the candidate stage: three
  THAI candidates are excluded with reference staleness of 919, 990 and 925 sessions against a
  ceiling of 5. Removing the gate flips their exclusion reason to `ZERO_RETAINED_VALID_CLOCK` and
  they still cannot enter, because the path that remains is empty. The null result is a statement
  about the final cohort, not evidence that the gate does no work.
- **corp_action**: the whole panel contains exactly two `CORPORATE_ACTION_UNRESOLVED` observations
  and neither falls inside an included window. The rule nevertheless fires at the candidate stage:
  with the gate off, seven excluded THAI candidates move from 0 to a 202-observation path, and they
  remain excluded for reasons that have nothing to do with this gate.
- **price_clock**: removing it lengthens two included paths by exactly five observations each
  (381 -> 386 for BTS, 451 -> 456 for ADVANC). The added dates are 16-20 September 2024 with
  validity class `STALE_OR_PROVIDER_CARRIED`, and their closes sit 14.4% and 20.1% *above* the
  reference, so the running minimum - and therefore MRL - does not move. The gate binds on the
  tail of the path, not on the trough.

These are properties of the realised cohort, verified from the data. They are not evidence that
the gates are useless, and the script that produces them is the same one that produces the
non-null effects.

## Why the effects must not be summed

`semantic` changes canonical roots and boundaries because the admitted records enter grouping and
chronology. `canonical` admits document stages that change boundaries. `boundaries` changes
membership because two events lose all valid observations. The mean paired delta column is a
contrast conditional on the records present in both runs, with a different denominator for each
gate (31, 33,
32, then 34, 34, 34). Adding the six numbers would
double-count the same events and is not a decomposition of anything.
