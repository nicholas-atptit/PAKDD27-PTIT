# Case studies: BTS, SAB, MAPI, INTP

Four of the 18 source-linked pairs change path between B0 and the final pipeline. Every
number below is recomputed from the shipped panel and the shipped matched-pair table; the
decomposition uses the pipeline's own boundary counterfactual, which restores the matched
historical boundary while holding final timing, reference, clock and corporate-action
handling fixed.

## What actually varies in each case

| case | root replaced | reference changed | timing changed | boundary changed | delta MRL (pp) | boundary-induced (pp) | residual (pp) |
|---|---|---|---|---|---|---|---|
| BTS | no | no | no | no | +0.00 | +0.00 | +0.00 |
| BTS | no | no | no | yes | -54.07 | -54.07 | +0.00 |
| SAB | yes | yes | yes | yes | -18.57 | +nan | n/a |
| MAPI | yes | yes | yes | no | +12.53 | -0.00 | +12.53 |
| INTP | yes | yes | yes | no | +12.67 | -0.00 | +12.67 |

## BTS - the only pair where the mechanism is separable

BTS has two source-linked pairs. The unchanged pair moves by exactly 0.00 pp. The changed
pair keeps its canonical root and its reference price (4.18 throughout) and its observation
window is cut from 2 observations to 381, because the boundary moves from
2024-08-02 to 2026-03-02. The entire -54.07 pp change is
therefore boundary propagation: restoring the historical boundary reproduces the B0 value
(0.019139) to 1.11e-14 pp.
BTS is the one case that supports a clean causal statement about boundaries.

Removing the BTS security from the cohort moves median MRL from
-0.1700 to -0.1380 (+3.19 pp),
and it is the only security whose removal makes Recovery@100 identified
(1.000 vs NOT IDENTIFIED in the full cohort). BTS alone carries the single
censored episode that exhausts the risk set at t=60.

## SAB - root replacement and boundary move together

SAB replaces its canonical root (P2A32VN-a61abfe124261467db09628b -> P2A32VN-a775f9347001b3244a121e76), which moves the
effective session, the reference price (46.20 -> 45.54) and
the boundary in the same step (historical boundary 2024-10-25, final boundary empty,
so the final window is administratively open). No boundary counterfactual is available for
this pair: the root change is what creates the new boundary. The
-18.57 pp delta therefore cannot be attributed to a single mechanism, and any
framing that treats "root replacement" and "boundary propagation" as separately identified
effects does not hold here.

## MAPI - root re-anchored to an earlier date, no boundary change

MAPI moves its root from 2026-05-11 to 2026-05-08, 14 observations
to 15, with a different reference (1445.43 -> 1286.48) and no
boundary change. The +12.53 pp delta is a re-anchoring plus reference change;
the boundary-induced component is -5.55e-15 pp, i.e. exactly zero by
construction.

## INTP - re-anchored to a different, later document

INTP moves from the registry record V9EVT-8de720d108a3cd80045ec4e0 to a newly sourced public disclosure
(E4PUB-d2a30a19c17dfd9345b9) with 31 observations becoming 5 and the reference
changing from 4821.55 to 4355.24. The
+12.67 pp delta is again re-anchoring plus reference, not boundary.

## Why "four independently identified mechanism effects" is not supportable

Across the four changed pairs the design matrix is:

- boundary alone: 1 (BTS)
- root replacement alone: 2 (MAPI, INTP)
- root replacement + boundary together: 1 (SAB)
- reference-price change: 3 of 4
- timing change: 3 of 4

With four observations and four co-moving factors, no additive decomposition can separate
root replacement from re-anchoring, from reference change, or from observation-support
variation. Only the boundary channel is identified, and only in BTS. The correct claim is
that the final pipeline's measurement differences are dominated by boundary and
canonical-root decisions, with the individual contributions **NOT IDENTIFIED** from four pairs.

## Leave-one-security-out context for these cases

| scenario | n | median MRL | Recovery@20 | Recovery@40 | Recovery@100 |
|---|---:|---:|---:|---:|---|
| full baseline | 34 | -0.1700 | 0.9412 | 0.9706 | NOT IDENTIFIED |
| remove BTS | 32 | -0.1380 | 0.9688 | 1.0000 | 1.0000 |
| remove SAB | 33 | -0.1639 | 0.9394 | 0.9697 | NOT IDENTIFIED |
| remove BTS and SAB | 31 | -0.1000 | 0.9677 | 1.0000 | 1.0000 |
