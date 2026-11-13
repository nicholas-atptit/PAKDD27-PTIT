# Adversarial statistical review — PAKDD 2027 financial-event study

**Reviewer role:** independent adversarial statistician.
**Object reviewed:** `K:/PAKDD27_ROBUSTNESS_20261113` (baseline verification, LOSO, cluster
bootstrap, boundary policies, evidence-quality scenarios, six gate ablations) against the frozen
release `K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`.
**Frozen release touched:** no. Read-only throughout; nothing under `K:/VSEF NEW PAPER` was written.
**Interpreter:** `K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/env/pakdd2027-repro/Scripts/python.exe`
(pandas 3.0.1, numpy 2.2.6, pyarrow 23.0.1).
**Independence:** every estimator was re-implemented from the raw price panel in
`independent_review/scripts/indep_estimators.py`. No project module is imported for MRL, recovery,
duration, KM, bounds, RMST or the bootstrap. The release's `vdq/estimands.py` and
`scripts/rb_core.py` were **read** only to recover *definitions* (relapse rule, identifiability
rule), never executed.

---

## 0. Bottom line

| question | answer |
|---|---|
| Are the numbers reproducible? | **Yes, essentially without exception.** 49 of 64 checked quantities reproduce to ≤1e-6 (all but two to ≤1e-9, most to 1e-16); the two exceptions are compared against values that the package itself printed rounded to 6 dp. This covers all 34 rebuilt price paths, all 27 LOSO scenarios, all 7 gate ablations, all 4 boundary policies, all 9 evidence scenarios, and the entire 2 000-replicate cluster bootstrap. |
| Any arithmetic error? | **None found.** 0 of 64 claims are NOT_REPRODUCIBLE. |
| Any invalid inference? | **Yes, 11 structural problems**, four of them material to how the paper reads. They are *not* coding errors: the code does what it says. They are problems of what the numbers mean and how much weight they can carry. |
| Single most consequential | The entire horizon-based survival analysis (Recovery@20/40/60, RMST) is estimated on **2, 1 and 1 events at risk**, and the release's own support floor is 10 events / 5 security clusters. The paper discloses this in one sentence in the results, but prints the numbers as results in a table and does not repeat the caveat in the abstract. |
| Second most consequential | **26 of 34 events have their maximum drawdown *after* the coded "recovery"**, because recovery is the first close ≥ reference measured from the pre-event reference. Recovery@20 = 94.12% means "the first post-event session did not close below the pre-event close", not "recovered from a decline". Re-anchoring the clock at the trough gives Recovery@20 = **29.41%**. |
| Third | Every reported median MRL (‑16.9953, ‑16.3866, ‑13.8020, ‑10.0000, ‑9.7501, ‑9.5002) is an **average of two order statistics or a single event's value**; 25 of the 27 LOSO medians are built from the same two events. The "range" in the abstract is a parity artefact, not stability. |
| Fourth | Policy A0 and the `WITHOUT_BOUNDARIES` ablation are **the same manipulation**, produce the identical ‑9.7501%, and are reported as if they corroborate each other. |

Verdict counts over `reproduced_numbers.csv` (64 rows): **CONFIRMED 49, DIFFERS 4,
METHODOLOGICALLY_INVALID 11, NOT_REPRODUCIBLE 0.**

---

## 1. Reproduction protocol

For each of the 34 events I rebuilt the path from
`E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet` using only the frozen protocol:

1. `date > effective_session` (strict),
2. `date < boundary` when a boundary exists (strict; `boundary` is `NaT` for 24 of 34),
3. truncate at the first `CORPORATE_ACTION_UNRESOLVED` observation for that security,
4. keep `validity_class ∈ {VALID_TRADED_OBSERVATION, VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE}`.

Then `r_t = analysis_close_t / reference_price − 1`;
`MRL = min_t r_t`; `t_bottom` = 1-indexed first argmin;
`T = min{k : close_k ≥ reference}`; `duration = T` if recovered else `len(path)`.

**Path rebuild result: 34/34 exact.**

| check | max abs difference |
|---|---|
| path length (`c_full`) | **0** mismatches (min 5, max 583 observations) |
| MRL | **9.45e-17** |
| `rec_obs` | **0** |
| `t_bottom` | **0** |
| `reference_price` | 2.8e-14 (float32 storage in the release) |
| recovery flag | **0 flips** |

The parent's `logs/path_rebuild_check.csv` claims max |ΔMRL| = 1.15e-16 and 0 mismatches. That is
CONFIRMED; the difference between their 1.15e-16 and my 9.45e-17 is float-reduction order, not
disagreement.

---

## 2. Baseline cohort statistics — all CONFIRMED

| metric | claimed | my recomputation | abs diff | verdict |
|---|---|---|---|---|
| n / securities | 34 / 27 | 34 / 27 | 0 | CONFIRMED |
| recoveries / censored | 33 / 1 | 33 / 1 | 0 | CONFIRMED |
| recovered at observation 1 | 18 | 18 | 0 | CONFIRMED |
| never below reference | 5 | 5 | 0 | CONFIRMED |
| median MRL | −0.16995324409356288 | −0.16995324409356294 | 5.6e-17 | CONFIRMED |
| mean MRL | −0.16579051492937452 | −0.16579051492937455 | 2.8e-17 | CONFIRMED |
| q25 / q75 MRL | −0.2515038114047638 / −0.0271481670281476 | identical | 0 | CONFIRMED |
| Recovery@20 | 0.9411764705882353 | 0.9411764705882353 | 0 | CONFIRMED |
| Recovery@40 | 0.9705882352941176 | 0.9705882352941176 | 0 | CONFIRMED |
| Recovery@60 | 0.9705882352941176 | 0.9705882352941176 | 0 | CONFIRMED |
| Recovery@100 | NOT IDENTIFIED | NOT IDENTIFIED | — | CONFIRMED |
| Recovery@100 bound | [0.970588, 1] | [0.970588, 1] | 0 | CONFIRMED |
| RMST@20 / @40 / @60 | 4.294117647058823 / 5.088235294117647 / 5.6764705882352935 | identical | 0 | CONFIRMED |
| RMST(100) | NOT IDENTIFIED, [5.676471, 6.852941] | identical | 0 | CONFIRMED |
| path observations (total / median) | 9205 / 345 | 9205 / 345 | 0 | CONFIRMED |
| median duration | 1 | 1 | 0 | CONFIRMED |
| relapse n / den / rate | 7 / 31 / 0.225806 | 7 / 31 / 0.225806 | 0 | CONFIRMED |

Two notes on "33 of 33 published metrics reproduce to 1e-12"
(`logs/baseline_reproduction_check.csv`):

* the comparison is sound, but **two of the 33 rows are `km_rec_100` and `rmst100`, whose
  "published" and "recomputed" cells are both empty**. They are scored `pass_check=True` on
  `blank == blank`. The real count of informative checks is **31**, of which
  `censored_next_shock` and `censored_discontinuity` are trivially 0 by construction. I reproduce
  all 31; the claim should be restated as "31 of 31 non-vacuous metrics".
* the claim in `READY_FOR_SUPERVISOR/results_summary.md` that "RMST20/40/60/**100** agree exactly"
  is not what `logs/rmst_crosscheck.csv` shows — its `rmst100` row is empty. RMST@100 is *not
  identified*, so there is no value to cross-check. The sentence overstates the check.

### 2.1 The Kaplan–Meier estimator is decorative in this cohort

Every recovery time is an integer, and the single censoring time (60) is the **maximum** observed
duration. Therefore no subject is ever censored while still at risk, the product-limit factors are
all of the form `1 − d/n` with `n` decreasing only through deaths, and

```
KM == empirical CDF of the durations, exactly  (verified to 1e-12 at every jump)
```

So `Recovery@20 = 32/34` and `Recovery@40 = Recovery@60 = 33/34` *exactly*. This is not an error —
it is a property of the data — but it means the paper's appeal to KM/censoring machinery buys no
censoring adjustment here; every survival number in the paper is a simple ratio `k/34`. A reader
who sees "Kaplan–Meier" will assume censoring is doing work. It is not. Two independent KM
implementations (vectorised and an explicit per-record loop with a different tie convention) agree
to 0.0.

---

## 3. RMST integration — CONFIRMED, and the verification has no power

`RMST(τ) = ∫₀^τ Ŝ(u)du` with `Ŝ` right-continuous. My exact-rectangle integration on the breakpoints
reproduces **4.294117647058823, 5.088235294117647, 5.6764705882352935** exactly (`abs_diff = 0`).

On the specific risk the brief asked me to check — an integer-grid or step-edge error:

* **The value is right.** Hand integration of the eleven intervals gives 4.294117647.
* **But the "independent grid" cross-check is vacuous.** Every KM jump sits on an integer
  observation index, so *any* unit-grid left-endpoint Riemann sum is algebraically identical to the
  exact step integral. `logs/rmst_crosscheck.csv` reporting `0.0` difference for 20/40/60 is a
  tautology, not evidence.
* **What a step-edge error would have cost** (value carried from *before* the jump on each
  interval): 5.529412 vs 4.294118 at 20; 6.911765 vs 5.088235 at 40; 8.088235 vs 5.676471 at 60.
  A convention error would have inflated RMST by **1.24–2.41 observations**, i.e. 29–42%. It is
  absent: the reported values match the correct right-continuous convention to 1e-15.
* A continuous quadrature (trapezoid, step 1e-3) gives 4.293647 / 5.087750 / 5.675985 — the
  expected O(h) deficit at jump cells, confirming the exact values from a second direction.

**Conclusion:** the RMST numbers are correct; the *verification* should be replaced by a
non-aligned-grid or analytic check, because the current one cannot fail.

---

## 4. "Recovery@100 is NOT IDENTIFIED" — correct, and driven by exactly one firm

The claim is CONFIRMED. The mechanism, which the paper states but does not quantify:

* The largest observed duration is **60**, and it is a **censoring time**, not an event time. The
  largest *recovery* is at **27** (EXCL).
* `Ŝ(60) = 1/34 = 0.029412`, with **1 subject at risk** and **0 events** in (27, 60].
* Identification rule: `h ≤ max duration OR Ŝ = 0`. At `h = 100` neither holds → not identified,
  bounds `[1 − Ŝ(60), 1] = [0.970588, 1]`, width `1/34 = 0.029412`.
* The single censored event is **BTS `V9EVT-5f45fa1a661f2469d4dee7c3`**, censored at the panel edge
  (path 2026-03-04 → 2026-06-01, 60 valid observations, `panel.date.max() == 2026-06-01`). Its
  censoring is genuinely administrative: I confirm there are no BTS rows after 2026-06-01.

So the identifiability frontier of the study's headline horizon is set by **1 of 34 events**, and
specifically by the fact that its last observation is a censoring. This is why "removing BTS makes
Recovery@100 identified at 1.000" — that is not a robustness finding, it is the definition of the
problem restated. `results_summary.md` and the manuscript both say this; the abstract lists it among
the results without the "one firm" qualifier.

**Definitional caveat I accept:** the rule `h ≤ max observed duration` is the standard
"KM estimable up to the largest follow-up time" convention and I do not call it wrong. My objection
is to inference built on it (below), not to its statement.

---

## 5. Risk-set adequacy of Recovery@20 / @40 / @60 — the material objection

| horizon | events at risk | security clusters at risk | value | release's own verdict |
|---|---|---|---|---|
| 20 | **2** | 2 | 0.941176 | `presentation_support = False` (floor 10 events / 5 clusters) |
| 40 | **1** | 1 | 0.970588 | `presentation_support = False` |
| 60 | **1** | 1 | 0.970588 | `presentation_support = False` |
| 100 | 0 | 0 | not identified | `presentation_support = False` |

Source: `SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv`, condition
`FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS`, with `minimum_risk_floor = 10`,
`minimum_security_floor = 5`, `precision_status = SPARSE_RISK_SET_SECONDARY_DIAGNOSTIC_ONLY`.
I reproduce the at-risk counts 2 / 1 / 1 independently.

Consequences, stated quantitatively:

1. **Recovery@40 and Recovery@60 are the same number printed twice.** Both equal `33/34` and both
   equal `Recovery@27`. There is no information between 27 and 60 observations; the two table rows
   look like independent horizon estimates agreeing with each other, but they are one estimate.
2. **The Greenwood log-log CI is not wrong but is misleading in its narrowness.** I reproduced
   `[0.869904, 0.997751]` for Recovery@40 exactly (the CI is evaluated at the last death time ≤ h,
   t = 27, which is the correct implementation). It is a 33/34 binomial-type interval. With 1
   subject at risk it conveys the precision of a proportion computed on 34 events of which 33 are
   identical in outcome, not the precision of a "recovery by 40 observations" rate.
3. **The paper's own text already concedes the point** ("the final cohort has 2, 1 and 1 events at
   risk at 20, 40 and 60 … far below the fixed floor of 10–12, so no horizon meets the
   presentation-support rule"). My objection is therefore narrow and mechanical: the numbers still
   appear, unqualified, in the results table (Recovery@40 = 97.0588, @60 = 97.0588) and the abstract
   mentions only the @100 failure. If the release's floor is the standard, the @20–@60 rows should
   carry the same marker as @100.

**Where I would push back on my own objection:** the cluster bootstrap *does* reflect this
fragility, and its interval for Recovery@40 (`[0.903206, 1.0]`) is *narrower* than the Greenwood
interval (`[0.870, 0.998]`). So the published CI is conservative in that dimension, not
anti-conservative. The problem is the point estimate's interpretation, not its interval width.

---

## 6. The estimand objection: "recovery" that precedes the drawdown

This is the largest substantive finding and it is **not** disclosed anywhere in the package.

Because `T` is the first close ≥ reference counted from the pre-event reference, an event whose
first post-event session does not close below the reference is coded as "recovered at observation 1"
even if it subsequently falls 50%.

* **18 of 34 events (52.9%) have duration = 1**, so `Ŝ` drops from 1 to 0.470588 at `t = 1`. The
  median duration is 1.
* **26 of 34 events (76.5%) have `t_bottom > rec_obs`**: the maximum drawdown happens *after* the
  coded recovery. The response variable "time to recovery" and the outcome variable "MRL" are
  computed on the same path but are **temporally incoherent** for three quarters of the sample.
* Of the 18 events that "recover at observation 1", **11 go on to lose more than 5%**, and six lose
  more than 25%: BTS −52.2% (trough at obs 348), 6742 −46.1% (436), SCC −44.6% (121),
  PTPP −28.9% (464), CII −27.5% (124), KBC −25.4% (75).

Quantitative consequence of the alternative, coherent definition ("first close ≥ reference at or
after the trough"):

| statistic | published definition | recovery anchored at the trough |
|---|---|---|
| Recovery@20 | 0.941176 | **0.294118** |
| Recovery@40 | 0.970588 | **0.352941** |
| Recovery@60 | 0.970588 | **0.352941** |
| Recovery@100 | NOT IDENTIFIED | **0.568627 (identified**, t_max = 493, Ŝ reaches 0) |
| RMST@20 | 4.294118 | **15.588235** |
| RMST@40 | 5.088235 | **29.382353** |
| RMST@60 | 5.676471 | **42.323529** |

The published survivorship is therefore not a recovery process; it is the distribution of "did the
first post-event close fall below the pre-event close". Three consequences follow, in order of
severity:

1. `Recovery@20 = 94.12%` cannot be read as "94% of failures recover within 20 sessions". The
   coherent reading is **29.41%**.
2. `RMST@20 = 4.29` is largely an artefact of 18 point masses at `t = 1`; it is not a mean time to
   recovery from a decline.
3. The **relapse** statistic is defined relative to the same reference and is therefore measured from
   a "recovery" that in 26 cases precedes the drawdown, which makes "relapse after recovery" close
   to vacuous for those events.

This is a *definitional* difference, not an arithmetic error, so the numbers themselves stay
CONFIRMED; the interpretation is what I contest. If the paper wants "time to recovery" to mean what
a finance reader will assume, the clock must start at the trough (or the event must be conditioned
on an initial decline). Either choice must be stated, because the headline moves by a factor of 3.2.

I also verified the strictly narrower claim that the paper *does* make — the relapse rule (a close
below `0.95·r_i` within 20 observations of recovery, evaluated where a relapse is seen or ≥20
post-recovery observations exist) reproduces exactly: **7 relapses / 31 eligible = 0.225806**, with
INTP and MAPI as the two incomplete-follow-up exclusions. CONFIRMED.

---

## 7. Leave-one-security-out — arithmetic right, inference wrong

All 27 scenarios reproduce to ≤1.4e-16 on median MRL, Recovery@20/40/60 and RMST@20/40/60
(`abs_diff` ≤ 8.9e-16). The episode-weighted rows and the BTS/SAB contrasts reproduce exactly.

What the 27 medians actually are:

| scenario | n | median | decomposition |
|---|---|---|---|
| baseline | 34 | −0.169953 | mean(CII −0.176041, **censored BTS** −0.163866) |
| remove BTS | 32 | −0.138020 | mean(CII −0.176041, MINT −0.100000) |
| remove SAB | 33 | −0.163866 | single order statistic: **BTS −0.163866** |
| remove BTS+SAB | 31 | −0.100000 | single order statistic: **MINT −0.100000** |
| episode-weighted | 33 | −0.163866 | single order statistic: BTS −0.163866 |
| omit KBANK (only scenario below baseline) | 32 | −0.178068 | mean(GGRM −0.180095, CII −0.176041) |

* **5 distinct values** across 27 scenarios.
* **25 of 27** are built from the same two events: 11 scenarios give −0.176041 (CII), 13 give
  −0.163866 (BTS), 1 gives their mean.
* The median moves only when `n` changes parity, because with even `n` it is the mean of two order
  statistics and with odd `n` it is a single event's MRL. Losing one event from an even-sized cohort
  can move the median by 0.006; losing two can move it by 0.032.
* Jackknife over **events** (not securities) leaves the median with only **2** possible values, a
  spread of **0.012175**. So the estimator is stable to dropping an event and unstable to dropping a
  *security* — the "‑17.8% to ‑13.8%" range in the abstract is entirely the effect of removing BTS's
  two events, one of which is a middle order statistic and one of which is the sample minimum.

**Verdict on the LOSO analysis: METHODOLOGICALLY_INVALID as a robustness test.** It changes the
sample size in every scenario, so it cannot distinguish "the median is stable" from "the median is
one of two numbers that happen to straddle the middle". A valid stability check is the cluster
bootstrap the package already runs (CI `[−0.210365, −0.060061]`, width 0.150 = **88% of the point
estimate's magnitude**), or a jackknife influence measure, both of which say plainly that the median
MRL is imprecisely determined.

---

## 8. Boundary policies — A0 is a different measurement window, and duplicates the ablation

All four policies reproduce exactly (A 34/‑0.169953, B 34/‑0.169953, C 33/‑0.095002,
A0 32/‑0.097501; Recovery@20 0.941176/0.941176/0.935354/0.937500).

What policy A0 actually does, which the summary table hides:

| event | path length A → A0 | MRL A → A0 |
|---|---|---|
| BTS `V9EVT-c2aab304` | 381 → **2** | −0.521531 → **+0.019139** |
| SAB `P2A32VN-a775f93` | 394 → **45** | −0.210365 → −0.016030 |
| REE `P2A32VN-bb0ffbd` | 428 → **32** | −0.057113 → −0.038006 |
| TPIPL `V9EVT-5928ab` | 82 → **0** | −0.195122 → (dropped) |
| MAPI `V9EVT-7101069` | 15 → **0** | +0.138996 → (dropped) |

Median path length falls from **345 to 179** observations. Three windows of 380–430 observations
become 2–45 observations, and two events acquire a zero-length window and are silently deleted
(n = 34 → 32).

Three objections:

1. **It is not a boundary sensitivity, it is a change of outcome variable.** A0 measures a 1–2
   session loss; A measures a loss over a 345-session window. The resulting ‑9.7501% is the median
   short-window loss. Reporting it next to ‑16.9953% as "the historical boundary policy attenuates
   it to ‑9.8%" attributes a window-length effect to a boundary convention.
2. **It drops two events by construction.** The n changes 34 → 32, so the median comparison also
   mixes composition change with order-statistic parity. The reported ‑0.097501 is exactly
   `mean(MINT −0.100000, DHG −0.095002)`.
3. **A0 and `WITHOUT_BOUNDARIES` are the same manipulation.** The gate ablation also drops exactly
   TPIPL‑5928 and MAPI (n = 32) and returns **the same ‑0.097501**, the same
   `mean(MINT, DHG)`. `results_summary.md` calls this "A0 independently reproduces the
   boundary-gate ablation". It is not independent: it is the same mechanism run twice. Presenting
   two identical numbers as mutual corroboration double-counts one 7.25 pp artefact in the evidence
   tally.

Policy C (33 events, ‑0.095002) is a single order statistic (MINT) and drops MAPI only; it is
internally consistent but equally parity-driven.

---

## 9. Security-cluster bootstrap — implementation CONFIRMED, one invalid interval

I re-implemented the bootstrap with no project code: resample the 27 securities with replacement,
2 000 replicates, `numpy.random.default_rng(2026110301)`, pool the events of the drawn clusters,
recompute the statistic.

The reproduction is exact, which also proves the design is what it claims to be:

| quantity | claimed | mine | abs diff |
|---|---|---|---|
| clusters / reps / seed | 27 / 2000 / 2026110301 | identical | 0 |
| median MRL CI | [−0.2103645147123407, −0.060060799073490094] | [−0.210365, −0.060061] | ≤5.6e-17 |
| mean MRL CI | [−0.2267645416009754, −0.11289629812172704] | identical | 0 |
| Recovery@20 CI | [0.8571428571428571, 1.0] | identical | 0 |
| Recovery@40 CI | [0.9032061369000787, 1.0] | identical | 1.1e-16 |
| identified / not-identified draws for Recovery@100 | 695 / 1305 | **695 / 1305** | 0 |

**Resampling unit: correct.** Resampling securities (not events) means all events of a security
enter a replicate together. I verified this from the draws: every per-ticker count is an integer
multiple of that security's cohort count (TPIPL 4, CII 3, KBANK 2, BTS 2), so within-security
event-level dependence is respected, and events per replicate range 27–48 (median 33).

**The one invalid interval.** `loso_bootstrap_ci.csv` reports
`rec100_ci_lo = rec100_ci_hi = 1.0`. My replication shows exactly why that is meaningless:

* Cross-tab of identification against whether BTS was drawn is degenerate:
  `identified ⟺ BTS absent` (695/695 vs 1305/1305, no off-diagonal cell).
* Therefore the interval is computed on the **34.75%** of replicates in which the estimator exists
  at all, and **in every one of those the value is 1.0 by construction** (with the censored cluster
  gone, Ŝ reaches 0 at t = 27).
* The correct statement is the one the manuscript and supervisor summary actually make
  ("1 305 of 2 000 resamples do not identify Recovery@100"). The manuscript does **not** print the
  [1, 1] interval, so this is a trap in the deliverable rather than a defect in the paper. It should
  be removed from the CSV or replaced by `rec100_ci = NOT_ESTIMABLE` plus the bounds per draw.
* Related: reporting a percentile interval for a quantity whose point estimate is NOT IDENTIFIED is
  internally inconsistent, and `rec100_valid_draws = 695` should never be read as "695 informative
  replicates" — those are the replicates in which the question disappears.

**Small-cluster caveat, quantified.** With 27 clusters the percentile intervals are coarse: the
bootstrap distribution of the median MRL has **66 distinct atoms**, and Recovery@20 has 125 and
Recovery@40 has 78. `Recovery@40 = 1.0` occurs in 34.75% of replicates, i.e. the entire upper half
of that interval is one atom. The paper's own hedge ("with 14–33 clusters such intervals are
approximate") is the right one and should be kept; BCa or a wild cluster bootstrap would be better
but the honest percentile interval is acceptable if it is labelled exploratory, which it is.

**Effect of cluster weighting on the target estimand.** The bootstrap preserves the event-weighted
estimand, which gives TPIPL weight 4 and CII weight 3. Collapsing to one row per security moves the
median from −0.169953 to **−0.136220** (a 3.4 pp shift, larger than the entire LOSO range). The
paper should state that "the median event" is the estimand, not "the median firm".

---

## 10. The TPIPL duplicate episode — handled consistently, disclosed, and small

CONFIRMED in every respect the package claims:

* `V9EVT-5928ab7bdb9fd4c1aa8cfada` and `V9EVT-770f8f78b970ccbd1b6f6fb6` have **byte-identical**
  paths: same 82 dates (2025-08-25 → 2025-12-22) and same closes; sha256 over `(date, close)` is
  identical. Across the 34 events there are **33 distinct paths** for 34 events, and this is the only
  collision.
* Both share `analysis_episode_id = SEC-4b2f559ab8f407c2d5d0eba5|2025-08-22` while carrying
  distinct `canonical_event_id` and distinct `underlying_event_id` (`UE-bb20d6c8…` vs
  `UE-6198a204…`). So the canonicalisation gate does not collapse them, even though the pipeline's
  own episode key says they are one episode.
* Episode-weighted results: n = 33, median MRL **−0.163866**, Recovery@20 **0.939394** — both
  reproduce exactly, and the deltas are **0.609 pp** and **0.178 pp**.
* The manuscript discloses this properly (median −16.9953 → −16.3866 %, Recovery@20 94.1176 →
  93.9394 %), so my verdict is CONFIRMED, not an objection.

Residual objection, minor but worth stating: the duplicate enters the KM risk set **twice** at
t = 13 for one market object, and the cluster bootstrap replicates it as two independent
observations whenever TPIPL is drawn. The distortion is small (0.18 pp on Recovery@20), so I do not
recommend changing the primary analysis; I recommend the paper say explicitly that the
event-weighted estimand double-counts one market object by 1 event out of 34.

Consistency point: the same canonical gate *does* suppress a MAPI pair three days apart
(`V9EVT-7101069`, effective 2026-05-08, is kept; `V9EVT-c0e50ce5`, 2026-05-11, is suppressed —
visible as the +5/−1 membership delta under `FINAL_WITHOUT_CANONICAL`). Deduplicating events three
days apart while retaining a same-session identical path is defensible only if the rule is "distinct
source events per session are distinct events"; that rule should be stated, because as written the
gate looks inconsistent.

---

## 11. Censoring logic — correct

* Exactly **1** censored event; `censor = ADMINISTRATIVE_END`; duration = path length = 60.
* The censoring is genuinely administrative: the path ends on `2026-06-01`, the panel maximum, and
  there are no BTS observations after that date. It is not a mislabelled next-event boundary.
* Censoring at `t = 60` is handled correctly in the risk set: the subject remains at risk for
  `t ≤ 60` and leaves afterwards. Because 60 is the maximum duration, no estimate is affected by
  censoring before the last event — consistent with `KM == empirical CDF` (§2.1).
* `censored_next_shock = 0` and `censored_discontinuity = 0` are correct, and I note the
  discontinuity channel is **structurally vacuous** for this cohort: the release contains only 2
  `CORPORATE_ACTION_UNRESOLVED` rows in the entire panel, for tickers TRUE and THAI, neither of
  which is in the 34-event cohort. The `WITHOUT_CORP_ACTION` gate is therefore guaranteed to be a
  no-op, and reporting "the corporate-action gate alters neither membership nor the loss measure"
  as a finding is close to tautological. It is correctly described as "structurally non-binding" in
  `results_summary.md` — keep that wording, and do not count it as robustness evidence.

---

## 12. Reference prices — clean, and one under-used fact

All 34 references are `VALID_TRADED_OBSERVATION` (32) or
`VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE` (2), all with
`reference_staleness_sessions = 1`, and the lag between `reference_date` and `effective_session` is
exactly **1 trading row** for all 34. There is no stale-reference contamination in the final cohort.
CONFIRMED, and it is a genuine strength: the `WITHOUT_REFERENCE` gate being a no-op is a real
result here because the references were repaired, not because the gate is trivial.

---

## 13. Ablation gates — all reproduce; two of the six cannot fail

All seven conditions reproduce exactly (max |Δ| = 1.1e-16):

| condition | n | median MRL | Recovery@20 |
|---|---|---|---|
| full pipeline | 34 | −0.169953 | 0.941176 |
| without semantic | 56 | −0.188811 | 0.888889 |
| without canonical | 38 | −0.097501 | 0.921053 |
| without price clock | 34 | −0.169953 | 0.941176 |
| without reference | 34 | −0.169953 | 0.941176 |
| without corporate action | 34 | −0.169953 | 0.941176 |
| without boundaries | 32 | −0.097501 | 0.937500 |

Objections, in order of consequence:

1. **`WITHOUT_CANONICAL` (n = 38) and `WITHOUT_BOUNDARIES` (n = 32) both return −0.097501**, i.e. the
   same `mean(MINT, DHG)` pair as policy A0. Three "independent" sensitivity analyses land on the
   same two order statistics. The manuscript reports the canonical shift as "+7.25 pp" and the
   boundary shift as "+7.25 pp" without noting they are numerically the same value from different
   reshuffles — which will read as agreement when it is coincidence of the middle pair.
2. **Three gates are structurally non-binding** (reference, clock, corporate action) and are
   correctly labelled as such. They should be reported once, as a data check, and excluded from any
   count of "six ablations".
3. **`WITHOUT_SEMANTIC` (n = 56) is not a robustness check of the same estimand.** It adds 22 events,
   including one with a **1-observation path** (`V9EVT-91cf895c`, VGI, effective 2025-08-01,
   boundary 2025-08-05). A one-observation path yields duration 1 and satisfies the identifiability
   rule trivially. Its inclusion is defensible for a "what if we had kept everything" question but
   not as evidence about the survival curve; the median MRL shift to −0.188811 is a composition
   change, not a stability result.
4. Minor: `km_t_max_type = CENSORING` with `km_n_risk_at_t_max = 1` for the baseline is recorded in
   `gate_summary.csv` but the same file's `km_rec_*_carry_forward_unvalidated` columns hold the
   estimate values rather than flags, which invites misreading. Rename or split the column.

---

## 14. Evidence-quality scenarios E0–E6 — arithmetic CONFIRMED, one interpretive trap

All nine reproduce exactly (median MRL, Recovery@20/40/100, `t_max`):

| scenario | n | median MRL | Rec@20 | Rec@100 | t_max | verdict on the claim |
|---|---|---|---|---|---|---|
| E0 original | 34 | −0.169953 | 0.941176 | NI | 60 | CONFIRMED |
| E1 historical-valid | 13 | −0.210365 | 0.923077 | **1.0 identified** | **27** | arithmetic CONFIRMED; interpretation over-reaches |
| E2 source-confirmed | **2** | −0.503884 | 1.0 | **1.0 identified** | **2** | arithmetic CONFIRMED; not a rate |
| E3 confirmed+supported | 13 | −0.210365 | 0.923077 | 1.0 identified | 27 | CONFIRMED (see caveat) |
| E4 exclude contradicted | 33 | −0.163866 | 0.939394 | NI | 60 | CONFIRMED |
| E5 exclude unresolved | 27 | −0.100000 | 0.925926 | NI | 60 | CONFIRMED |
| E6 event-weighted | 34 | −0.169953 | 0.941176 | NI | 60 | CONFIRMED |
| E6 episode-weighted | 33 | −0.163866 | 0.939394 | NI | 60 | CONFIRMED |

The trap: E1/E3 report **"Recovery@100 = 1.0, IDENTIFIED"** from a cohort of 13 events whose maximum
follow-up is **27 observations**, and E2 reports the same from **2 events with 2 observations of
follow-up**. Under the stated rule these are *logically* correct — if every event recovered by 27,
then every event recovered by 100, so the KM tail really is zero and 1.0 is identified, not a
carry-forward. I therefore do **not** call the numbers wrong. But the identification is manufactured
by **deleting the only censored observation**: E1's 13 events are a subset of the 34 that excludes
BTS. Reporting "Recovery@100 is identified at 1.0" as a sensitivity result invites the reader to
conclude the long-horizon rate is recoverable, when what has happened is that the informative
observation was removed. Any sentence pairing "identified at 1.000" with E1/E2/E3 must say "after
excluding the only administratively censored event, whose follow-up was the sole support above
27 observations."

E5's −0.100000 is, again, one event's MRL (MINT). E1 and E3 are the same 13 events and are not
independent corroboration — the package already says so; keep that.

---

## 15. What I could not verify

* **`NOT_COMPUTED` — the 18-event matched comparison.** `MATCHED_EVENT_COMPARISON.csv` has 63 rows
  with 25 non-missing `paired_mrl_delta`; the paper's "18 pairs / 14 unchanged / mean −2.6356 pp /
  median 0" subset is defined by a `match_scope`/`membership` filter outside my brief, and my naive
  mean over all 25 non-missing pairs (−0.0197) differs from the quoted −0.025856 because it is a
  different subset. I did not pin down the exact filter, so I make **no verdict** on that block.
* **`NOT_COMPUTED` — the independent label validation (R4).** Byte-identical reviewer copies and
  empty adjudicator fields are outside the statistical scope here.
* **`NOT_COMPUTED` — B0 (n = 57).** I did not rebuild B0's 57 paths; the abstract's −14.74 % is
  taken from `BASELINE_VS_FINAL.csv` and matches. See §17 for the objection that does not require it.

---

## 16. What is genuinely strong, stated plainly

1. **Reproducibility is real.** Every path, every scenario, and a 2 000-replicate RNG-seeded
   bootstrap reproduce to machine precision from independent code. That is rare and it is the
   paper's actual contribution.
2. **The identifiability discipline is correct and unusual.** Refusing to report Recovery@100 and
   RMST100, publishing the bounds, and flagging the risk-set floor are the right behaviours; most
   applied papers carry the KM curve forward and report a number with no data behind it.
3. **The TPIPL duplicate was found, disclosed, and quantified** rather than hidden.
4. **The censoring and reference-price repairs are verifiable and clean** (1 censored event,
   correctly labelled; 34/34 valid references at 1 session of staleness).
5. **RMST is integrated correctly**, with no integer-grid artefact — even though the check offered
   for it cannot fail.

---

## 17. Objections ranked by consequence for the manuscript

| # | objection | quantitative consequence | severity |
|---|---|---|---|
| 1 | "Recovery" precedes the drawdown in 26/34 events; the survival estimand is "no initial drop", not "recovery" | Recovery@20 94.12% → **29.41%**; RMST@20 4.29 → **15.59** under the coherent clock | **high** — changes what the paper's second outcome means |
| 2 | Abstract attributes a median shift of 2.25 pp (−14.74 → −17.00) to "correction"; the release's own flag is `DIFFERENT_COMPOSITION_NOT_PAIRED_CAUSAL_EFFECT`, the paper's own matched analysis gives a **median paired difference of 0**, and the bootstrap CI for the final median is `[−21.04, −6.01]`, i.e. 15 pp wide | the headline empirical claim is inside the noise of the paper's own interval | **high** — it is the sentence most likely to be quoted |
| 3 | Recovery@20/40/60 rest on 2 / 1 / 1 events at risk, below the release's floor of 10 events / 5 clusters; @40 and @60 are the same number (`33/34`) printed twice | table shows 97.06 twice as if two horizons agreed | **high** — presentational, cheap to fix |
| 4 | LOSO "range −17.8% to −13.8%" is a parity artefact; 25/27 medians come from two events; jackknife over events gives a spread of only 0.0122 | the range overstates instability in one direction and understates it in another; the honest statement is the bootstrap CI of width 0.150 | **medium-high** |
| 5 | Policy A0 and the boundary ablation are the same manipulation (−0.097501 twice), and A0 also changes the measurement window (median 345 → 179 obs) and deletes 2 events | "independent reproduction" is not independent; 7.25 pp is a window effect | **medium-high** |
| 6 | `rec100_ci = [1.0, 1.0]` in `loso_bootstrap_ci.csv` is computed on the 34.75% of replicates where the statistic exists and equals 1 by construction | an invalid interval sitting in a deliverable, correctly absent from the paper | **medium** — delete from CSV |
| 7 | `WITHOUT_CANONICAL` (38) and `WITHOUT_BOUNDARIES` (32) both land on −0.097501 = `mean(MINT, DHG)` | three sensitivity analyses share two order statistics | **medium** |
| 8 | Two of the 33 "reproduced" metrics are blank-vs-blank passes; the RMST cross-check is tautological (integer jumps) and its `rmst100` row is empty | verification claims are stronger than the verification | **low-medium** |
| 9 | Every reported median is 2 order statistics (or 1), yet is quoted to 17 significant digits | precision theatre; the CI is 88% of the point estimate | **low** |
| 10 | E1/E2/E3 report "Recovery@100 identified = 1.0" after deleting the only censored event | identification manufactured by selection | **low-medium** |

---

## 18. Files produced

| file | content |
|---|---|
| `scripts/indep_estimators.py` | independent MRL / recovery / KM / RMST / bounds implementation |
| `scripts/01_rebuild_baseline.py` | rebuilds all 34 paths from the raw panel, recomputes every baseline statistic |
| `scripts/02_diagnostics.py` | order-statistic decomposition, duration distribution, second KM implementation, censoring audit, TPIPL audit |
| `scripts/03_loso_and_bootstrap.py` | independent 27-scenario LOSO and 2 000-replicate cluster bootstrap |
| `scripts/04_scenarios.py` | independent gate ablations, boundary policies A/B/C/A0, horizon support, relapse |
| `scripts/05_estimand_attacks.py` | trough-vs-recovery incoherence, re-anchored recovery clock, release support floors, reference provenance, duplicate scan |
| `scripts/06_final_table.py` | E0–E6 rebuild, RMST quadrature diagnostics, median decomposition, emits the CSV |
| `reproduced_numbers.csv` | 64 rows: claim, recomputation, absolute difference, verdict, definition used |
| `out_event_metrics.csv` | per-event MRL / duration / path length from my rebuild |
| `out_bootstrap_draws.csv` | 2 000 bootstrap replicates (all statistics plus BTS-drawn flag) |
| `out_path_audit.csv`, `out_recovery_clock.csv`, `out_boundary_policies.csv`, `out_gates.csv`, `out_bootstrap_summary.json` | supporting audit tables |
| `steering_note.md` | the changes required in the manuscript |

## 19. Release-integrity observation (not caused by this review)

While confirming that nothing under `K:/VSEF NEW PAPER` was written, two things surfaced that the
parent should know, because both bear on the paper's reproducibility claim:

* `SEAL_VERIFICATION.json` reports **`status: FAIL`, `pass_check: false`**, with
  `changed: ["README_REPRODUCE.md"]` (current sha256 `906485d2…`, sealed `e2d1f624…`). That file's
  mtime is 2026-11-03 01:52, i.e. the frozen release was already failing its own seal before this
  review began. Either the seal covers a file that was legitimately rewritten after sealing, or the
  manifest was regenerated — either way, the phrase "frozen release" should not be accompanied by
  "verified intact" without addressing it.
* Two files (`E4_CORRECTED_EVENT_REGISTRY.csv`, `evidence/Q5_RECIPROCAL_LINK_CHECK.csv`) have mtimes
  of 2026-11-13 22:01:57, inside this review's window. **Neither was written by me** (no script of
  mine references them; I only ever read the release) and both still hash exactly to their sealed
  values (`5f237cb1…`, `a3148d09…`), so their *content* is unchanged — they were rewritten with
  identical bytes by something else running concurrently. Worth stopping whatever process is
  rewriting the frozen directory, even when the bytes come out the same.

## 20. Definitions used (so disagreements can be adjudicated)
* **MRL** = `min_t (close_t / reference − 1)` over the retained path. Same as the release.
* **Recovery / duration** = first 1-indexed observation with `close ≥ reference`; censored at path
  length otherwise. Same as the release for the published numbers; the *re-anchored* variant used in
  §6 starts the search at `t_bottom` and is labelled as such.
* **KM** = product-limit, risk set `{i : duration_i ≥ t}` immediately before `t`, ties handled with
  the common risk set. Same as the release.
* **Identifiability** = `h ≤ max observed duration` **or** `S(t_max) = 0`. Same as the release; I
  accept the convention and contest only the risk-set consequences.
* **Bounds** = `[1 − S(t_max), 1]`. Note a definitional difference: for *identified* horizons the
  release sets `bound_lo = estimate` (degenerate); I set `bound_lo = 1 − S(t_max)`. This is a
  labelling convention, not a numerical disagreement, and it does not affect any reported value.
* **RMST** = `∫₀^τ S(u)du` with `S` right-continuous, exact rectangles on the breakpoints. Same as
  the release.
* **Bootstrap** = percentile interval over 2 000 security-cluster resamples,
  `default_rng(2026110301)`, event-weighted statistics within each replicate.
