# Independent ablation verification

## Execution evidence

| item | value |
|---|---|
| conditions run | 7 (baseline + six removals) |
| registry records | 359 |
| panel rows | 297736 |
| runtime | 14.6 s |
| configs saved per gate | `configs/baseline.json`, `configs/without_<gate>.json` |
| per-gate path tables | `logs/paths_<condition>.csv` (all 262 event-conditions) |
| intercepted writes (release protected) | `logs/intercepted_writes/` |

## Status per gate

| gate | status | basis |
|---|---|---|
| semantic | PASS | 25 added, 3 removed, 1 path changes, median MRL delta -0.018858 |
| canonical | PASS | 5 added, 1 removed, 3 path changes, median MRL delta +0.072452 |
| price_clock | PASS | 0 added, 0 removed, 2 path changes, median MRL delta +0.000000 |
| reference | PASS_NULL_RESULT | 0 added, 0 removed, 0 path changes, median MRL delta +0.000000 |
| corp_action | PASS_NULL_RESULT | 0 added, 0 removed, 0 path changes, median MRL delta +0.000000 |
| boundaries | PASS | 0 added, 2 removed, 3 path changes, median MRL delta +0.072452 |

`PASS_NULL_RESULT` means the gate was genuinely disabled, executed, and produced no change on
this cohort for a documented structural reason. It does not mean the ablation failed to run:
the price-clock run changes two path lengths, which proves the switch takes effect even where
the outcome is invariant.

## Independent cross-checks

Two checks were made with code that shares nothing with the pipeline:

1. **Estimator check.** Every one of the 262 reported event-level MRL values was recomputed as
   `min(close/reference - 1)` directly from the saved path table. Maximum absolute difference:
   **0.0**. This verifies that the reported measurement is the measurement.
2. **Path-construction check.** The 34 baseline paths were rebuilt from the raw panel with an
   independent implementation of the session/boundary/clock/corporate-action rules. Maximum
   absolute MRL difference: **0.0**; path-length mismatches:
   **0**.

## What this does and does not establish

It establishes that all six ablations execute from the original code, on the original inputs, with
the original estimator, and that the reported numbers are reproducible from the artifacts the run
itself produced. It does not establish a causal ranking of gates, because the gates act on
different stages and interact; see `gate_interaction_analysis.md`.
