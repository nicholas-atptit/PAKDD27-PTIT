# Results summary

Environment: CPython 3.13.5, pandas 3.0.1, numpy 2.2.6, pyarrow 23.0.1 (the release's own declared
pins). Working directory `K:/PAKDD27_ROBUSTNESS_20261113`; the frozen release was never written to.

## 1. Baseline reproduction (gate for everything else)

- 31 of 31 non-vacuous published baseline metrics reproduce to 1e-12
  (`logs/baseline_reproduction_check.csv`). Two further rows, Recovery@100 and RMST100, compare
  blank to blank and are excluded rather than counted as matches.
- All 34 event paths rebuilt from the raw panel: maximum absolute MRL difference
  **1.15e-16**; 0 path-length, 0 recovery and 0 first/last-date mismatches.
- RMST20/40/60/100 agree exactly (0.0 difference) between the frozen step integrator and an
  independently written product-limit integrator (`logs/rmst_crosscheck.csv`). The agreement is exact
  partly because every KM jump sits on an integer time; a wrong step convention would show as an
  error of 1.2 to 2.4 observations, so the check does exclude that class of error.

## 2. R1 Leave-one-security-out

- Baseline: N=34, securities=27, median MRL -0.1700,
  Recovery@20 0.9412, Recovery@40 0.9706, Recovery@100 NOT IDENTIFIED.
- All 27 omission scenarios executed. Median MRL spans **-0.1781 to
  -0.1380**.
- Remove BTS: median -0.1380,
  Recovery@100 becomes identified at 1.000.
- Remove SAB: median -0.1639.
- Remove both: median -0.1000,
  Recovery@40 1.000.
- Cluster bootstrap (2000 reps, seed 2026110301): median-MRL interval
  [-0.2104, -0.0601]; 695 of 2000 draws
  identify Recovery@100, i.e. the long-horizon estimand fails in 65% of resamples.

## 3. R2 Boundary policy

| policy | deployable | N | median MRL | paths changed | events losing support |
|---|---|---:|---:|---:|---:|
| A next active event | yes | 34 | -0.1700 | 0 | 0 |
| B next outcome-eligible | **no** | 34 | -0.1700 | 0 | 0 |
| C next any disclosure | yes | 33 | -0.0950 | 14 | 1 |
| A0 historical frozen | yes | 32 | -0.0975 | 5 | 2 |

Policy B is identical to A because no non-eligible active candidate lies between two eligible
events of the same security. A0 independently reproduces the boundary-gate ablation (N=32,
median -0.0975), so the gate and the policy are the same mechanism.

## 4. R3 Evidence quality

Median MRL by scenario: E0 -0.1700,
E1 -0.2104,
E2 -0.5039 (N=2),
E3 -0.2104,
E4 -0.1639,
E5 -0.1000,
E6 episode-weighted -0.1639.
E1 and E3 contain the same 13 events, so they are not independent corroboration.

## 5. R4 Independent labels

NOT ESTABLISHED. reviewer2 is a byte-identical copy of reviewer1 across 294 records and six
questions including free-text notes; adjudicator fields are empty. A queue of 95 items was built
for genuine double annotation.

## 6. Six gate ablations

All six re-executed with the original `omit` switch and reconciled against the archive on every
archived field (n, securities, median MRL, recoveries, censored, observations, Recovery@20/40/60):
**6 of 6 match to 1e-12**. Three gates are structurally non-binding on this cohort (all references
valid, no corporate-action break inside a window, clock-invalid observations never contain the
minimum), which is verified from the data rather than assumed.

## 7. Findings that changed the manuscript

Four findings from the verification pass forced wording changes rather than new numbers.

1. **Recovery is not durable recovery.** Recovery is the first return to the pre-event anchor. In
   **26 of the 34** events the running minimum falls *after* the coded recovery time; BTS is coded
   recovered at observation 1 and then falls 52.15% by observation 348. 18 of 34 are recovered at
   observation 1. The estimand is retained because it is the paper's defined one, but the manuscript
   now says explicitly what it does and does not mean.
2. **The LOSO range is a parity artefact.** 27 scenarios produce only 5 distinct medians and 24 of
   them return one of two adjacent order statistics. The 34-event median is literally the mean of
   CII (−17.60%) and the censored BTS event (−16.39%). A leave-one-event-out jackknife produces two
   medians spanning 1.22 pp. Only the sign is robust, and the text now says so.
3. **A second source contradiction.** BTS 2026-02-27 states, in its own text layer, that the
   transaction "does not fall under the disclosure requirement… Material Transactions". Verified
   directly from the release PDF, not from a secondary report. It is the cohort's only censored
   event, so the survival tail rests on contested evidence.
4. **The Recovery@100 bootstrap interval is degenerate.** All 695 identifying draws equal 1.0 by
   construction, because omitting the only censored event makes every remaining event a recovery.
   Reporting `[1.0, 1.0]` as an interval is meaningless; the manuscript reports the 695/1305 split.

The manuscript also now uses 29 rather than 34 as the denominator for "failures", because five
events never trade below their anchor.

## 8. Manuscript

`manuscript/main_R6_verified.pdf`, 16 pages, compiles with no undefined references. Adds
Section 6 *Robustness and Sensitivity Analyses* and amends the abstract, definition of recovery,
survival diagnostics, limitations and conclusion. Supplementary tables:
`manuscript/supplementary.pdf`, 6 pages.
