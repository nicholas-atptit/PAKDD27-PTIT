# Ablation verification - all six gate removals

Each gate was removed by re-executing the original implementation's own `omit` switch
(`e4_measure.measure(ctx, registry, 'MAIN', <gate>)`) on the shipped panel, holding every
other definition fixed. The archived `FINAL_QC_ABLATIONS.csv` was used only for reconciliation,
after execution. Nothing below was copied from the archive.

| gate | configuration handle | predicate | rejection effect | N | added | removed | Δpaths | Δboundary | Δ median MRL (pp) | archive match | class | status |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---|---|---|
| semantic | `e4_registry.select_members(..., semantic=True)` | record must be a non-routine qualifying primary disclosure; rights events and routine filings are excluded from candidacy | drops records whose corrected family is routine or whose realisation stage is not a qualifying completed stage | 56 | 25 | 3 | 1 | 1 | -1.886 | yes | MATERIAL | PASS |
| canonical | `select_members(..., canonical=True)` | one canonical root per underlying-event group; other documents attach to it | attached non-initial disclosures are not admitted as separate events | 38 | 5 | 1 | 3 | 3 | +7.245 | yes | MATERIAL | PASS |
| price_clock | `e4_measure.measure(..., omit)` / `price_qc.CLOCK_CLASSES` | only observations with a valid traded or limited-evidence validity class count in the event clock | invalid-clock observations are removed from the path | 34 | 0 | 0 | 2 | 0 | +0.000 | yes | COMPOSITION_ONLY | PASS |
| reference | `measure()` reference block | the last valid pre-event observation must be clock-valid and within `reference_max_staleness_sessions` | events without an acceptable pre-event anchor are dropped | 34 | 0 | 0 | 0 | 0 | +0.000 | yes | NULL | PASS_NULL_RESULT |
| corp_action | `measure()` discontinuity block | the path is truncated before the first `CORPORATE_ACTION_UNRESOLVED` observation | post-discontinuity observations are discarded and the event is censored at the break | 34 | 0 | 0 | 0 | 0 | +0.000 | yes | NULL | PASS_NULL_RESULT |
| boundaries | `e4_measure.boundaries` / `original_timeline_boundary` | the observation window ends at the next active candidate on a strictly later session | observations at or after the boundary are discarded | 32 | 0 | 2 | 3 | 3 | +7.245 | yes | MATERIAL | PASS |

## Reconciliation with the archived ablation table

6 of 6 gates reproduce every archived field to 1e-12 (n, securities, median MRL, recoveries, censored, path observations, Recovery@20/40/60). `all_match` is computed field by field in `gate_archive_reconciliation.csv`; fields absent from the archive are marked not-comparable instead of being silently treated as matches.

## Why three gates have a null result

- **reference**: all 34 cohort references are clock-valid and the maximum staleness is 1 sessions against a ceiling of 5. The gate's predicate is never breached, so removal cannot change a reference.
- **corp_action**: the panel contains only 2 `CORPORATE_ACTION_UNRESOLVED` observations in total and 0 of them fall inside a retained event window. The truncation branch cannot fire.
- **price_clock**: 2 matched events (BTS and ADVANC) gain 5 observations each when the gate is removed, but the maximum change in MRL is 0.0e+00. The observations are real but they never contain the minimum return, so the loss measure is invariant while observation support is not.

These are genuine properties of this cohort, verified from the data, not implementation defects: the gate code executes (the path lengths change) and produces the documented zero.

## Effects that are real but do not reach the outcome table

Three distinct kinds of effect appear in the six contrasts and they must not be conflated:

1. **Membership effects** - semantic (+25/-3) and canonical (+5/-1) change who is in the cohort.
2. **Path effects at fixed membership** - price_clock changes two paths without changing any
   outcome; boundaries changes three paths and removes two events.
3. **Estimand-availability effects** - removing the semantic gate revives a KM tail that reaches
   zero, so Recovery@100/RMST100 become arithmetically 'identified' by readmitting events the
   study rejects. Identification here is an artefact of the admissibility rule, not evidence.

## What cannot be attributed

No gate's contribution is additive. Removing `semantic` changes canonical roots and boundaries
because the admitted records enter grouping and chronology; removing `canonical` admits
document stages that change boundaries; removing `boundaries` changes membership because two
events lose all valid observations. The pipeline applies gates in sequence inside one function,
so each ablation changes the input to the next. The mean paired Δ column is therefore a
contrast, not an effect size, and the six numbers must not be summed.
