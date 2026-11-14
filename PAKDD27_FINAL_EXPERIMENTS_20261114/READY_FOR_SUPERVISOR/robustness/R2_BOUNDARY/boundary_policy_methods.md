# R2 - Boundary-policy sensitivity: methods

## What was executed

A fresh, self-contained run on the sealed release. The script imports no project module:
prices, sessions, paths, MRL, recovery, the product-limit estimator and the RMST integrator
are implemented inside `reproduction_script.py`. Inputs and their hashes:

| input | sha256 |
|---|---|
| `panel` | `841c5d7331b26d658f136b950a571e2139129e2ce882a855b9935deb45be9a93` |
| `cohort` | `7367cde94098feef808864bdd787d73b2f5d2d561a626414ba0f87ff9d55ef90` |
| `outcomes` | `ff4de7e10640dd2f678aa44391fe02789afac3971b53dfa5a16ec98b16dfc3bb` |
| `params` | `2fb0c48827b90658448f7e8fe54ec3932b4b62867ee90df1bb291c7079e5a529` |

Environment: CPython 3.13.5, numpy 2.2.6, pandas 3.0.1.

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
- Recovery@$h$: $1-\hat S(h)$ from the product-limit estimator, reported only when identified
  ($h \le t_{\max}$ or $\hat S(t_{\max})=0$); otherwise the bound $[1-\hat S(t_{\max}),1]$ is
  reported and the point estimate is left empty.
- RMST: exact rectangles on the KM breakpoints (right-continuous convention), cross-checked
  against a second integrator that rebuilds the risk sets independently. Maximum absolute
  discrepancy across horizons 20/40/60/100 and both policies: 0.0.

## Statistical treatment

Paired event-level differences are computed for every policy pair. The security-cluster
bootstrap resamples securities (not events) with 2,000 replicates and seed
2026110301, so the two TPIPL events that share one path always travel together. Because
Policy A and B produce identical values, their paired difference is exactly zero for all 34
events; a signed-rank test is not defined on a zero vector and is reported as not applicable
rather than as a null result.
