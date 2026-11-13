# Steering note — what to change in the manuscript

Everything below is backed by `reproduced_numbers.csv` and `adversarial_review.md`.
No number in the package failed to reproduce (0 NOT_REPRODUCIBLE / 64). These are
framing and reporting changes, not bug fixes.

---

## Must change (blocks the claim)

**1. Do not read Recovery@h as recovery from a decline.**
`T` is the first close ≥ the *pre-event* reference, so it is 1 for 18/34 events (52.9%) and, in
**26/34** events, the maximum drawdown occurs *after* the coded recovery (BTS: "recovered" at obs 1,
trough at obs 348, −52.2%). Either (a) re-anchor the clock at the trough and report
Recovery@20 = **0.294118** instead of 0.941176, or (b) keep the present definition and rename the
outcome to what it measures — e.g. "share of events whose first post-event close is not below the
pre-event reference" — and add one sentence in §Method saying the recovery clock precedes the trough
for 26 of 34 events. Silently reporting "94.12% recovered by 20 observations" is not defensible.

**2. Abstract sentence on −14.74% → −17.00%.**
"Correction … moves the median maximum reference-relative loss from −14.74% to −17.00%" attributes a
composition shift to correction. The release's own row flag is
`DESCRIPTIVE_COHORT_CONTRAST; DIFFERENT_COMPOSITION_NOT_PAIRED_CAUSAL_EFFECT`, the paper's own matched
analysis reports a **median paired difference of 0**, and the package's own 95% cluster-bootstrap
interval for the final median is **[−21.04, −6.01]** — 15 pp wide, i.e. the 2.25 pp "move" is deep
inside the paper's own noise. Rewrite to: the median in the corrected cohort is −17.00%
(95% exploratory cluster interval −21.04 to −6.01); matched events show a median paired change of 0.

**3. Mark Recovery@40 and @60 as unsupported, or drop them from the table.**
At-risk counts are **2 / 1 / 1** at 20 / 40 / 60, against the release's own floor of 10 events and 5
security clusters (`SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv`). @40 and @60 are the *same number*
(33/34 = Recovery@27) printed twice; the apparent agreement across horizons is one estimate. Apply
the same NI/unsupported marker that @100 already carries, and say in the caption that @40 = @60 = @27.

---

## Should change (over-claims the evidence)

**4. LOSO range.** Replace "keeps the median loss between −17.8% and −13.8%" with the mechanism:
removing a security changes `n`, and the median is the mean of two order statistics (odd `n`: a single
event's value). 27 scenarios produce only **5 distinct values**; **25 of 27** are built from the same
two events (CII −17.60%, BTS −16.39%). Jackknife over *events* leaves the median with 2 possible
values, spread 1.22 pp. If a stability claim is wanted, use the bootstrap interval (width 15.0 pp,
88% of the point estimate) and say the median is imprecisely determined.

**5. Policy A0 is not independent of the boundary ablation.** Both drop TPIPL‑5928 and MAPI, both give
n = 32 and **−0.097501**, both equal `mean(MINT −10.000%, DHG −9.500%)`. Delete the word
"independently" from `results_summary.md` §3 and from §6 of the paper. Also state that A0 changes the
measurement window (median path 345 → 179 observations; BTS 381 → 2), so its −9.75% is a short-window
loss, not a boundary-convention effect.

**6. Three sensitivity analyses share two order statistics.** A0, `WITHOUT_BOUNDARIES` (−0.097501)
and `WITHOUT_CANONICAL` (−0.097501) all land on `mean(MINT, DHG)`; `WITHOUT_SEMANTIC`'s −0.188811 and
E5's −0.100000 are also composition/parity moves. Report the number of *distinct* median values the
sensitivity grid produces (5) rather than the number of scenarios (12+).

**7. "33 of 33 published metrics reproduce."** Two of the 33 rows (`km_rec_100`, `rmst100`) compare
blank to blank. Say "31 of 31 non-vacuous metrics". Also drop "RMST20/40/60/**100** agree exactly":
`logs/rmst_crosscheck.csv` has no rmst100 value (it is not identified), and the grid cross-check is
exact by construction because every KM jump is at an integer — replace it with the analytic check
(a wrong step convention would show an error of +1.24 to +2.41 observations).

**8. E1/E2/E3 "Recovery@100 identified at 1.0".** Correct under the rule (all events recovered by
27, so 1.0 holds at 100), but the identification is created by deleting the only censored event. Pair
every such statement with "after excluding the only administratively censored event, whose follow-up
was the sole support beyond 27 observations." E2 (n = 2, t_max = 2) should not appear as a recovery
rate at all.

**9. Delete `rec100_ci = [1.0, 1.0]` from `robustness/loso_bootstrap_ci.csv`.** It is computed on the
34.75% of replicates where the statistic exists, and in every one of them the value is 1.0 by
construction (identified ⟺ BTS absent; 695/695 vs 1305/1305, no off-diagonal). Emit
`NOT_ESTIMABLE` plus the per-draw bounds. The manuscript text is already correct; the CSV is a trap.

**10. State the estimand as "the median event", not "the median firm".** Event weighting gives TPIPL
weight 4 and CII weight 3; collapsing to one row per security moves the median from −16.995% to
−13.622% — larger than the whole LOSO range.

---

## Fix if cheap

**11.** Quote medians to 4 decimal places, not 17. −0.16995324409356288 is the average of two numbers
that are themselves only meaningful to 6 digits.

**12.** Say explicitly that event weighting double-counts one market object by 1 event in 34 (TPIPL's
two same-session events share a byte-identical 82-observation path), that this moves the median by
0.61 pp and Recovery@20 by 0.18 pp, and that the canonical gate suppresses a 3-day-apart MAPI pair
while retaining this identical pair — so the dedup rule needs one sentence of statement.

**13.** Reclassify the corporate-action, reference and clock gates as *data checks that cannot fail*
(the panel contains only 2 `CORPORATE_ACTION_UNRESOLVED` rows, for TRUE and THAI, neither in the
cohort). Do not count them toward "six ablations".

**14.** Rename `km_rec_*_carry_forward_unvalidated` in `ablations/gate_summary.csv` — the columns hold
estimate values, not flags.

---

## Keep as is (verified, and a real strength)

* All 34 paths, all 27 LOSO scenarios, all 7 gates, all 4 boundary policies, all 9 evidence scenarios
  and the 2 000-replicate bootstrap reproduce to machine precision from independent code.
* The refusal to report Recovery@100 / RMST100, with published bounds, is correct and unusually
  disciplined.
* The single censored event is correctly classified as administrative (path ends on the panel's last
  date, 2026-06-01) and handled correctly in the risk set.
* All 34 reference prices are valid at exactly 1 session of staleness — no stale-reference
  contamination.
* RMST is integrated correctly with the right-continuous convention (the only convention that gives
  4.294 / 5.088 / 5.676).
