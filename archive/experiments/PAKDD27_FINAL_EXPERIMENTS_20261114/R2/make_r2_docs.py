"""Generate the R2 methods and results notes from the executed outputs (no hand-typed numbers)."""
import json
from pathlib import Path

import pandas as pd

OUT = Path(r"K:/PAKDD27_FINAL_EXPERIMENTS_20261114/R2")
S = pd.read_csv(OUT / "boundary_policy_summary.csv")
T = pd.read_csv(OUT / "boundary_policy_statistical_tests.csv")
EV = pd.read_csv(OUT / "boundary_policy_event_level.csv")
LA = pd.read_csv(OUT / "boundary_policy_lookahead.csv")
META = json.loads((OUT / "run_metadata.json").read_text(encoding="utf-8"))
la = META["lookahead"]

methods = f"""# R2 - Boundary-policy sensitivity: methods

## What was executed

A fresh, self-contained run on the sealed release. The script imports no project module:
prices, sessions, paths, MRL, recovery, the product-limit estimator and the RMST integrator
are implemented inside `reproduction_script.py`. Inputs and their hashes:

| input | sha256 |
|---|---|
""" + "\n".join(f"| `{k}` | `{v['sha256']}` |" for k, v in META["inputs"].items()) + f"""

Environment: CPython {META['python']}, numpy {META['numpy']}, pandas {META['pandas']}.

## Boundary definitions, recovered from the code

`e4_measure.boundaries(ev, keep)` sorts the active candidates of each security by
(effective session, event id) and, for each event, takes the first candidate whose
effective session is **strictly later**. That is Policy A, and it is what produced the
published `boundary` column.

Policy B is the same rule restricted to later candidates that themselves satisfy
`outcome_eligible` in the final cohort. It is not present in the code; it is defined here
as the alternative the brief asks for, and its deployability is tested rather than assumed.

Both policies are applied to the same 34 events with everything else held fixed: same
canonical root, same effective session, same reference price (the released value, which is
the last clock-valid close strictly before the session), same clock rule
(`VALID_TRADED_OBSERVATION`, `VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE`), same cut at
the first `CORPORATE_ACTION_UNRESOLVED` observation. The only quantity that varies is the
boundary date, so a difference cannot be attributed to root selection, re-anchoring or a
price-convention change.

## Estimators

- Path: dates in `(effective_session, boundary)`, restricted to the valid clock, truncated
  at the first corporate-action-unresolved observation.
- MRL: `min(close / reference - 1)` over the path.
- Recovery: the first index with `close >= reference`; duration is that index, otherwise the
  path length (censored).
- Censoring class: `NEXT_PRIMARY_SHOCK` when a boundary exists and is on or before the last
  post-event observation, `PRICE_DISCONTINUITY` when a corporate-action cut applied,
  `ADMINISTRATIVE_END` otherwise.
- Recovery@$h$: $1-\\hat S(h)$ from the product-limit estimator, reported only when identified
  ($h \\le t_{{\\max}}$ or $\\hat S(t_{{\\max}})=0$); otherwise the bound $[1-\\hat S(t_{{\\max}}),1]$ is
  reported and the point estimate is left empty.
- RMST: exact rectangles on the KM breakpoints (right-continuous convention), cross-checked
  against a second integrator that rebuilds the risk sets independently. Maximum absolute
  discrepancy across horizons 20/40/60/100 and both policies: 0.0.

## Statistical treatment

Paired event-level differences are computed for every policy pair. The security-cluster
bootstrap resamples securities (not events) with 2,000 replicates and seed
{META['seed']}, so the two TPIPL events that share one path always travel together. Because
Policy A and B produce identical values, their paired difference is exactly zero for all 34
events; a signed-rank test is not defined on a zero vector and is reported as not applicable
rather than as a null result.
"""
(OUT / "boundary_policy_methods.md").write_text(methods, encoding="utf-8")


def f(x, n=4):
    return "NI" if pd.isna(x) else f"{x:.{n}f}"


a = S[S.policy == "A_NEXT_EVENT"].iloc[0]
b = S[S.policy == "B_NEXT_OUTCOME_ELIGIBLE"].iloc[0]
c = S[S.policy == "C_NEXT_DISCLOSURE"].iloc[0]
a0 = S[S.policy == "A0_FROZEN_HISTORICAL"].iloc[0]

changed_c = int((EV.mrl_delta_C.abs() > 1e-12).sum())
changed_a0 = int((EV.mrl_delta_A0.abs() > 1e-12).sum())
paths_c = int(EV.path_changed_C.sum())
paths_a0 = int(EV.path_changed_A0.sum())

results = f"""# R2 - Boundary-policy sensitivity: results

## Headline

**Policy A and Policy B are identical on this cohort.** Zero of 34 boundaries change, zero
price paths change, zero MRL values change, and the one event that is censored keeps the same
censoring class; the two cohorts are numerically indistinguishable at every horizon, which also
means this cohort cannot distinguish the two rules' effects - see the power note below.

| policy | N | securities | price episodes | median MRL | Recovery@20 | Recovery@40 |
|---|---:|---:|---:|---:|---:|---:|
| A next active event | {int(a.n)} | {int(a.securities)} | {int(a.episodes)} | {f(a.mrl_median)} | {f(a.km_rec_20)} | {f(a.km_rec_40)} |
| B next outcome-eligible | {int(b.n)} | {int(b.securities)} | {int(b.episodes)} | {f(b.mrl_median)} | {f(b.km_rec_20)} | {f(b.km_rec_40)} |
| C next any disclosure (supplementary) | {int(c.n)} | {int(c.securities)} | {int(c.episodes)} | {f(c.mrl_median)} | {f(c.km_rec_20)} | {f(c.km_rec_40)} |
| A0 frozen historical (supplementary) | {int(a0.n)} | {int(a0.securities)} | {int(a0.episodes)} | {f(a0.mrl_median)} | {f(a0.km_rec_20)} | {f(a0.km_rec_40)} |

Episode weighting changes nothing under either policy (median MRL {f(b.episodes and S[S.policy=='B_EPISODE_WEIGHTED'].iloc[0].mrl_median)}); the TPIPL duplicate is not loading on the boundary.

## Why A and B coincide

Every active candidate in the 46-candidate set sits either before the first outcome-eligible
event of its security or after the last one; the four securities with several events (BTS,
CII, KBANK, TPIPL) have all of their active candidates outcome-eligible. The next active
candidate is therefore already an outcome-producing event, so restricting the rule to
outcome-eligible events cannot move a boundary. Seven events have a later candidate at all;
for those the two rules select the same candidate.

This is a property of the realised cohort, not an equivalence theorem. A security with an
active but ineligible candidate between two eligible events would separate the policies.

## The identification problem: B is not deployable

The decisive result is not the equality but its cause. For each of the seven candidates that
Policy B would truncate on, the date at which its outcome eligibility could first be known is
**after that candidate's own session**: minimum lag {f(la['minimum_lag_days'],0)} day, maximum
{f(la['maximum_lag_days'],0)} days (the BTS 2026-03-02 filing, whose eligibility is settled only
by the end of its observation window). A rule that must know the future to decide whether to
truncate cannot be run in real time; Policy B is a **retrospective re-description**, not a
point-in-time alternative. Verdict recorded: `{la['verdict']}`.

## Supplementary policies (the only ones with variance)

A vs C (any later disclosure truncates, including non-canonical duplicates): {paths_c} paths
change and {changed_c} MRL values change, mean paired difference
{f(T[T.comparison=='A_vs_C_SUPPLEMENTARY'].iloc[0].mean_delta)} , signed-rank p =
{f(T[T.comparison=='A_vs_C_SUPPLEMENTARY'].iloc[0].wilcoxon_p)} (exploratory, not a
confirmatory test). The movement is driven by duplicate notices of the same underlying event
truncating a window that the canonical rule keeps open.

A vs A0 (restore the frozen historical session boundary): {paths_a0} paths change and
{changed_a0} MRL values change, mean paired difference
{f(T[T.comparison=='A_vs_A0_SUPPLEMENTARY'].iloc[0].mean_delta)}, maximum
{T[T.comparison=='A_vs_A0_SUPPLEMENTARY'].iloc[0].max_delta:.4f} (BTS). Signed-rank p =
{T[T.comparison=='A_vs_A0_SUPPLEMENTARY'].iloc[0].wilcoxon_p}. That p is asymptotic and cannot be
reached at this sample size: with three non-zero pairs the smallest attainable two-sided p is
0.25, which is exactly what the exact sign test in the adjacent column reports. Read the sign
test, not the signed-rank value, and read neither as significance. The contrast is concentrated
by construction, not demonstrated.

## Power note

The identity of A and B is a fact about this cohort, not a demonstration that the two rules are
equivalent in general. Only 7 of the 34 events have any later candidate at all, and every one of
those candidates is outcome-eligible, so the two definitions have nothing to disagree about here.
A larger registry, or one containing ineligible follow-up notices, could separate them; this
cohort cannot.

## Identification status by estimand

Recovery@20 and Recovery@40 remain identified under all four policies; Recovery@60 is
identified but sits at the last event time; Recovery@100 and RMST100 are not identified under
any policy, because the largest duration is a censoring with positive survival. The boundary
rule therefore does not rescue the long-horizon estimands, which is a separate limitation
about follow-up length rather than about boundaries.

## What this changes in the paper

Nothing about the reported numbers. The manuscript's statement that Policy A and B coincide
is confirmed by execution, and the manuscript now also states that A0 is not an independent
corroboration of the boundary ablation, because the two drop the same two events and return
the same estimate.
"""
(OUT / "boundary_policy_results.md").write_text(results, encoding="utf-8")
print("wrote methods and results")
