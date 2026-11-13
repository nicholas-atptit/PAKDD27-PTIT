# R2 - Boundary-policy sensitivity

Boundary rule recovered from `e4_measure.boundaries` (next active candidate on a strictly
later session) and from `e4_measure.original_timeline_boundary` (historical frozen session).
Four policies were executed on the shipped panel; nothing below is quoted from an archive.

| statistic | A next active event | B next outcome-eligible | C next any disclosure | A0 historical frozen |
|---|---|---|---|---|
| n | 34 | 34 | 33 | 32 |
| securities | 27 | 27 | 26 | 26 |
| events_with_no_support | 0 | 0 | 1 | 2 |
| mrl_full_median | -0.169953 | -0.169953 | -0.095002 | -0.097501 |
| mrl_full_mean | -0.165791 | -0.165791 | -0.129481 | -0.150833 |
| recoveries | 33 | 33 | 31 | 31 |
| censored | 1 | 1 | 2 | 1 |
| censored_next_shock | 0 | 0 | 1 | 0 |
| censored_admin | 1 | 1 | 1 | 1 |
| km_rec_20 | 0.941176 | 0.941176 | 0.935354 | 0.937500 |
| km_rec_40 | 0.970588 | 0.970588 | 0.967677 | 0.968750 |
| km_rec_60 | 0.970588 | 0.970588 | 0.967677 | 0.968750 |
| rmst20 | 4.294118 | 4.294118 | 4.587879 | 4.125000 |
| rmst40 | 5.088235 | 5.088235 | 5.460606 | 4.968750 |
| rmst60 | 5.676471 | 5.676471 | 6.107071 | 5.593750 |
| rmst_to_t_max | 5.676471 | 5.676471 | 6.107071 | 5.593750 |
| median_duration | 1.000000 | 1.000000 | 1.000000 | 1.000000 |

Boundaries changed vs A: B 0/34, C 14/34, A0 5/34.
Paths changed: B 0, C 14, A0 5.
Events losing all outcome support: B 0, C 1, A0 2.

## Why B is identical to A

Every active candidate in the 46-candidate set sits either before the first eligible event of
its security or after the last eligible one, and the only multi-event securities (BTS, CII,
KBANK, TPIPL) have all of their active candidates outcome-eligible. The next active candidate
is therefore always itself an outcome-producing event, so restricting truncation to
outcome-eligible events cannot move a single boundary in this cohort. This is a property of
the cohort, not a proof of general equivalence: in a security with a non-eligible active
candidate between two eligible ones the policies must diverge.

## Why A0 does move

A0 restores the session boundary frozen in the original B0 registry. Where the final pipeline
re-anchored the canonical root, the frozen boundary can precede the final observation window,
which removes observations and, in the affected cases, removes the event's outcome support
altogether. The empirical boundary risk in this study is therefore historical-vs-recomputed,
not next-event-vs-next-eligible.

## Point-in-time status

A, C and A0 use only information available at the truncating record. B cannot be deployed: it
requires knowing that a later event *will* produce an outcome, which is settled by prices observed
after that later event. B is reported as a retrospective re-description only.
