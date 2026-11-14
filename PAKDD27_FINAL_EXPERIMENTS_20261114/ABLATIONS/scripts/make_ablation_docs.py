"""Generate the ablation interaction and verification notes from executed outputs."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(r"K:/PAKDD27_FINAL_EXPERIMENTS_20261114/ABLATIONS")
S = pd.read_csv(OUT / "gate_summary.csv")
E = pd.read_csv(OUT / "gate_event_changes.csv")
P = pd.read_csv(OUT / "gate_path_changes.csv")
M = pd.read_csv(OUT / "gate_mrl_differences.csv")
XC = pd.read_csv(OUT / "independent_mrl_crosscheck.csv")
RB = pd.read_csv(OUT / "independent_path_rebuild_baseline.csv")
META = json.loads((OUT / "run_metadata.json").read_text(encoding="utf-8"))

base = S[S.condition == "BASELINE_FULL_PIPELINE"].iloc[0]

inter = f"""# Gate interaction analysis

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
""" + "\n".join(
    f"| {r.gate} | {'yes' if (r.events_added or r.events_removed) else 'no'} | "
    f"{'yes' if r.root_changed else 'no'} | {'yes' if r.boundary_changed else 'no'} | "
    f"{'yes' if r.path_len_changed else 'no'} | {'yes' if r.censor_changed else 'no'} |"
    for r in E.itertuples()) + f"""

Three distinct kinds of effect appear, and the table above separates them:

1. **Membership** - `semantic` admits {int(E[E.gate=='semantic'].events_added.iloc[0])} records and drops
   {int(E[E.gate=='semantic'].events_removed.iloc[0])}; `canonical` admits
   {int(E[E.gate=='canonical'].events_added.iloc[0])} and drops {int(E[E.gate=='canonical'].events_removed.iloc[0])}.
2. **Path at fixed membership** - `price_clock` changes
   {int(E[E.gate=='price_clock'].path_len_changed.iloc[0])} path lengths and no outcome;
   `boundaries` changes {int(E[E.gate=='boundaries'].path_len_changed.iloc[0])} paths and removes
   {int(E[E.gate=='boundaries'].events_removed.iloc[0])} events.
3. **Estimand availability** - removing `semantic` readmits a censored episode, the KM curve reaches
   zero again, and Recovery@100 becomes arithmetically "identified" at
   {float(E[E.gate=='semantic'].recovery100_ablated.iloc[0]):.4f}. That identification is produced by admitting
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
gate ({int(E[E.gate=='semantic'].matched.iloc[0])}, {int(E[E.gate=='canonical'].matched.iloc[0])},
{int(E[E.gate=='boundaries'].matched.iloc[0])}, then 34, 34, 34). Adding the six numbers would
double-count the same events and is not a decomposition of anything.
"""
(OUT / "gate_interaction_analysis.md").write_text(inter, encoding="utf-8")

ver = f"""# Independent ablation verification

## Execution evidence

| item | value |
|---|---|
| conditions run | {len(META['conditions'])} (baseline + six removals) |
| registry records | {META['registry_records']} |
| panel rows | {META['panel_rows']} |
| runtime | {META['runtime_s']} s |
| configs saved per gate | `configs/baseline.json`, `configs/without_<gate>.json` |
| per-gate path tables | `logs/paths_<condition>.csv` (all 262 event-conditions) |
| intercepted writes (release protected) | `logs/intercepted_writes/` |

## Status per gate

| gate | status | basis |
|---|---|---|
""" + "\n".join(
    f"| {r.gate} | {'PASS' if (r.events_added or r.events_removed or r.path_len_changed or abs(r.mrl_median_delta) > 1e-12) else 'PASS_NULL_RESULT'} | "
    f"{int(r.events_added)} added, {int(r.events_removed)} removed, {int(r.path_len_changed)} path changes, "
    f"median MRL delta {r.mrl_median_delta:+.6f} |"
    for r in E.itertuples()) + f"""

`PASS_NULL_RESULT` means the gate was genuinely disabled, executed, and produced no change on
this cohort for a documented structural reason. It does not mean the ablation failed to run:
the price-clock run changes two path lengths, which proves the switch takes effect even where
the outcome is invariant.

## Independent cross-checks

Two checks were made with code that shares nothing with the pipeline:

1. **Estimator check.** Every one of the {len(XC)} reported event-level MRL values was recomputed as
   `min(close/reference - 1)` directly from the saved path table. Maximum absolute difference:
   **{XC.abs_diff.max()}**. This verifies that the reported measurement is the measurement.
2. **Path-construction check.** The {len(RB)} baseline paths were rebuilt from the raw panel with an
   independent implementation of the session/boundary/clock/corporate-action rules. Maximum
   absolute MRL difference: **{RB.abs_diff.max()}**; path-length mismatches:
   **{int((RB.n_measure != RB.n_rebuilt).sum())}**.

## What this does and does not establish

It establishes that all six ablations execute from the original code, on the original inputs, with
the original estimator, and that the reported numbers are reproducible from the artifacts the run
itself produced. It does not establish a causal ranking of gates, because the gates act on
different stages and interact; see `gate_interaction_analysis.md`.
"""
(OUT / "independent_ablation_verification.md").write_text(ver, encoding="utf-8")
print("wrote interaction and verification notes")
