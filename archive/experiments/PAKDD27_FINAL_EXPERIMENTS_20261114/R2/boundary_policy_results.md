# R2 - Boundary-policy sensitivity: results

## Headline

**Policy A and Policy B are identical on this cohort.** Zero of 34 boundaries change, zero
price paths change, zero MRL values change, and the one event that is censored keeps the same
censoring class; the two cohorts are numerically indistinguishable at every horizon, which also
means this cohort cannot distinguish the two rules' effects - see the power note below.

| policy | N | securities | price episodes | median MRL | Recovery@20 | Recovery@40 |
|---|---:|---:|---:|---:|---:|---:|
| A next active event | 34 | 27 | 33 | -0.1700 | 0.9412 | 0.9706 |
| B next outcome-eligible | 34 | 27 | 33 | -0.1700 | 0.9412 | 0.9706 |
| C next any disclosure (supplementary) | 33 | 26 | 32 | -0.0950 | 0.9354 | 0.9677 |
| A0 frozen historical (supplementary) | 32 | 26 | 32 | -0.0975 | 0.9375 | 0.9688 |

Episode weighting changes nothing under either policy (median MRL -0.1639); the TPIPL duplicate is not loading on the boundary.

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
**after that candidate's own session**: minimum lag 1 day, maximum
91 days (the BTS 2026-03-02 filing, whose eligibility is settled only
by the end of its observation window). A rule that must know the future to decide whether to
truncate cannot be run in real time; Policy B is a **retrospective re-description**, not a
point-in-time alternative. Verdict recorded: `RETROSPECTIVE_NOT_POINT_IN_TIME_DEPLOYABLE`.

## Supplementary policies (the only ones with variance)

A vs C (any later disclosure truncates, including non-canonical duplicates): 14 paths
change and 8 MRL values change, mean paired difference
0.0455 , signed-rank p =
0.0117 (exploratory, not a
confirmatory test). The movement is driven by duplicate notices of the same underlying event
truncating a window that the canonical rule keeps open.

A vs A0 (restore the frozen historical session boundary): 5 paths change and
3 MRL values change, mean paired difference
0.0236, maximum
0.5407 (BTS). Signed-rank p =
0.1088094300405456. That p is asymptotic and cannot be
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
