# Independent audit of R2 (boundary policy) and R3 (evidence quality)

Audit of `K:/PAKDD27_FINAL_EXPERIMENTS_20261114/R2` and `/R3` against the sealed release
`K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z` (read only; nothing
outside `VALIDATION/v1/` was written). All code here is new; **no script in R2/ or R3/ was
imported, copied or read**. Their `.md` write-ups and `.csv` outputs were read, because those
are the claims under test.

Interpreter: `K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/env/pakdd2027-repro/Scripts/python.exe`
(pandas 3.0.1, numpy 2.2.6, scipy 1.16.1, pyarrow 23.0.1).

## Files in this directory

| file | what it is |
|---|---|
| `lib_estimators.py` | path construction, MRL, recovery/duration, product-limit, exact-rectangle RMST, boundary policies |
| `step1_reconstruct.py` | anchor: rebuild all 34 paths from the panel and compare with `FINAL_EVENT_LEVEL_OUTCOMES.csv` |
| `validate_r2.py` | policies A and B, per-event table, cohort metrics, comparison against R2's files |
| `validate_r2_secondary.py` | mechanism of A == B, deployability of B, A-vs-C / A-vs-A0 arithmetic |
| `validate_r3.py` | 13 scenarios: membership, 468 metric comparisons, reconciliation file |
| `diagnostics.py` | what "recovery" measures, selection by evidence standard, order statistics |
| `check_release_has_no_reread_labels.py` | proof that the R3 N_E\* evidence classes are absent from the sealed release |
| `make_report.py` | builds `numbers.csv` from the artefacts above |
| `numbers.csv` | 60 rows: quantity, claimed, recomputed, abs_diff, verdict (+ note) |
| `r2_*.csv/json`, `r3_*.csv/json`, `diag_*.csv`, `run_*.log` | the evidence behind every number |

Re-run in this order: `step1_reconstruct.py` → `validate_r2.py` → `validate_r2_secondary.py` →
`validate_r3.py` → `diagnostics.py` → `make_report.py`.

## Definitions used

Exactly the definitions in the brief, with no substitutions:

* observed path = panel rows with `date > effective_session` and `date < boundary` (no upper
  bound when the boundary is missing), truncated at the first
  `validity_class == 'CORPORATE_ACTION_UNRESOLVED'` (that row and everything after it dropped),
  then restricted to `{VALID_TRADED_OBSERVATION, VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE}`;
* MRL = `min(analysis_close / reference_price - 1)`, `reference_price` = the released value;
* recovery = first 1-based index with `analysis_close >= reference_price`, else censored at the
  path length (duration = path length);
* KM by product-limit, right-continuous steps; identified iff `h <= max duration` or `S(max) = 0`;
* RMST = exact rectangles of the right-continuous step function on
  `{0} ∪ {event times ≤ H} ∪ {H}`; no trapezoid, no fixed grid;
* median = numpy default (mean of the two middle order statistics at even n);
* boundary candidate set = the 359 rows of `condition == 'FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS'`,
  active == True, grouped by `security_id`, ordered by `(effective_session, event_id)`, Policy A =
  first candidate with a **strictly** later session, Policy B = same restricted to candidates that
  are themselves `outcome_eligible`. The 34 analysed events are `active & outcome_eligible`
  (all 34 eligible rows are also active; 46 rows are active).

**Anchor.** Before auditing anything I rebuilt the 34 paths from the price panel and compared
them with the release's own `FINAL_EVENT_LEVEL_OUTCOMES.csv`: path length max |diff| 0,
`mrl_full` max |diff| 9.5e-17, duration max |diff| 0, 0 recovery mismatches
(`step1_reconstruct.py`). The estimator used below is therefore the release's, not a variant.

Deviation in *auxiliary column conventions only* (documented, never silent): (i) I leave
`rec_h_bound_lo` empty when a horizon is identified, whereas R2/R3 copy the point estimate into
that column; (ii) I compute RMST at every horizon and suppress it only for reporting, whereas
R3 blanks RMST where it is unidentified; (iii) I label the censoring class of every event from
their stated rule, whereas their `censor_*` column is populated only for events that are actually
censored. None of these changes a point estimate; all are flagged where they occur in
`numbers.csv`.

---

# 1. Verdicts on the claims in the brief

## 1.1 R2 — Policy A and Policy B are identical on all 34 events: **CONFIRMED**

| quantity | claimed | recomputed |
|---|---|---|
| rows in `boundary_policy_event_level.csv` | 34 | 34 |
| boundaries changed | 0 | 0 |
| boundary *identifying event* changed | 0 | 0 |
| path lengths changed | 0 | 0 |
| MRL values changed | 0 | 0 |
| durations changed | 0 | 0 |
| max abs MRL difference | 0 | 0.0 (vectors bitwise equal) |
| events with a boundary | 7 | 7 |

My Policy-A reconstruction also reproduces the **published** `boundary` / `boundary_event_id`
columns of the release cohort with 0 mismatches on all 34 events, which independently confirms
their statement that Policy A is what produced the frozen column.

The mechanism they offer is right in substance and can be stated more sharply. Of the 9
securities that carry more than one active candidate, 4 (BTS 2/2, CII 3/3, KBANK 2/2, TPIPL 4/4)
have *all* of their active candidates eligible, 2 have exactly one of two eligible and 3 have
none; combined with the decisive fact that **no ineligible active candidate lies strictly between
two eligible sessions of the same security (0 cases)**, the only 4 active candidates whose next
active candidate is ineligible are themselves ineligible. So no analysed event's boundary can
move. Their sentence "the four securities with several events" is loose — there are nine
securities with several *active candidates* — but the conclusion is correct, and it is a property
of this cohort, not a theorem, as their own text says.

## 1.2 R2 — cohort baseline: **CONFIRMED**

| quantity | claimed | recomputed | abs diff |
|---|---|---|---|
| n | 34 | 34 | 0 |
| securities | 27 | 27 | 0 |
| distinct price episodes | 33 | 33 | 0 |
| median MRL | -0.16995324409356288 | -0.16995324409356294 | 6.0e-17 |
| Recovery@20 | 0.9411764705882353 | 0.9411764705882353 | 0 |
| Recovery@40 | 0.9705882352941176 | 0.9705882352941176 | 0 |
| Recovery@100 | not identified | not identified (S(60)=0.029412>0, 100>t_max=60) | 0 |
| RMST@20 / 40 / 60 | 4.294118 / 5.088235 / 5.676471 | identical | 0 |
| events recovered by session 20 | 32 | 32 | 0 |
| total observations | 9205 | 9205 | 0 |

Their supplementary contrasts also reproduce exactly, but only under their own conventions:
A-vs-C 14 paths / 8 MRL changes, mean 0.045546 and p 0.011719; A-vs-A0 5 paths / 3 MRL changes,
mean 0.023566, max 0.540670, p 0.108809. The means run over **33 and 32 pairable events**, not
34 (pairs with no computable MRL are dropped), and the p-values are the *asymptotic* signed-rank
test **without continuity correction**: with 8 non-zero pairs the exact test gives 0.0078125, and
with 3 non-zero pairs the exact minimum attainable p is 0.25 — which their own `sign_test_p`
column reports, while the prose quotes 0.1088. Quoting 0.1088 as a p-value at n=3 is not
defensible; the conclusion they draw from it ("not evidence of anything") is nevertheless right.

## 1.3 R3 — 13 scenarios and the five key medians: **CONFIRMED**

| quantity | claimed | recomputed |
|---|---|---|
| rows in `evidence_quality_independent_results.csv` | 13 | 13 |
| R_E0_FULL_34 n / median | 34 / -0.169953244094 | 34 / -0.16995324409356294 |
| R_E5_EXCLUDE_UNRESOLVED n / median | 27 / -0.100000 | 27 / -0.1000000795653891 |
| N_E2_SOURCE_CONFIRMED n / median | 16 / -0.138751 | 16 / -0.13875112561909045 |
| N_E5_EXCLUDE_UNRESOLVED n / median | 26 / -0.097501 | 26 / -0.097501165401785 |
| R_E6_EPISODE_WEIGHTED n / median | 33 / -0.163866 | 33 / -0.1638655824164904 |

Beyond the five headline numbers I recomputed **468 metric values** (13 scenarios × 36 fields:
n, securities, episodes, mean/median/quartiles/min/max/sd of MRL, recoveries, censored, duration
median, path totals, t_max, S(t_max), Recovery@20/40/60/100 with identification flags and bounds,
RMST@20/40/60/100, risk sets). **Zero mismatches** at 1e-9 (`r3_recomputed_vs_claimed.csv`).

Membership had to be split in two, and this is the one place where the R3 numbers are not
independently reproducible:

* **R_E\* (PHASE1_AUDIT, 8 scenarios): membership rebuilt from release columns alone** — R_E1/R_E3
  = `underlying_event_validity == VALID`, R_E2 = `strict_source_confirmed`, R_E4 = drop the SCC
  event, R_E5 = drop `realization_status == 'SOURCE_DOCUMENT_UNAVAILABLE'` (exactly 7), R_E6 =
  collapse identical `analysis_episode_id`. Symmetric difference with R3's membership file: **0
  for all 8**.
* **N_\* (FULL_RE_READ, 5 scenarios): NOT REPRODUCIBLE.** The class labels
  `SOURCE_CONFIRMED / PARTIALLY_VERIFIED / UNRESOLVED / CONTRADICTED` that define these sets
  appear **nowhere** in the sealed release: a scan of all 31 readable tables in the release
  (`check_release_has_no_reread_labels.py`) finds no cell containing `PARTIALLY_VERIFIED`,
  `CONTRADICTED` or `FULL_RE_READ`. I therefore took their membership as given and verified only
  that the estimators reproduce their published n, medians, KM and RMST from it. Conclusion: the
  N_\* arithmetic is internally consistent; the *instrument* that generates the N_\* populations
  is outside the release and was not audited. Any paper claim resting on N_E\* is as strong as an
  unaudited evidence classification, nothing more.

## 1.4 R3 — reconciliation file: **CONFIRMED, but it is a self-consistency check**

104 rows = 99 `PASS` + 5 `BOTH_NOT_IDENTIFIED` + 0 `FAIL`; the 5 are exactly the Recovery@100
cells that are empty on both sides; no row has one side empty; the tolerance column is 1e-12 on
every row and the largest |difference| is 1.11e-16. The stated claim ("99 PASS, 5 blank-both, 0
FAIL, tolerance 1e-12") is accurate.

What it is *not*: the "prior run" values are not in the sealed release, the estimator that
produced them is not inspectable, and the file covers only the 8 R_E\* scenarios. So it
demonstrates that two implementations agree with each other, not that either agrees with the
release. Given that both sides reduce to 13 numbers per scenario, agreement to 1e-16 is expected
of two competent implementations of the same definitions and should not be presented as
independent corroboration of the substantive result.

---

# 2. Is the 34-event median MRL an order statistic? Which two observations?

**Yes — it is nothing but the average of ranks 17 and 18, and it is worth stating explicitly
because the two values come from different securities and one of them is the single censored
observation.** Sorted `mrl_full` (full list in `r2_mrl_order_statistics.csv`):

| rank | MRL | event | security | path |
|---:|---:|---|---|---:|
| 16 | -0.180095 | GGRM `V9EVT-32d2d5a4f16fe977b69364a3` | SEC-40c5d4ec… | 292 |
| **17** | **-0.17604090577063547** | **CII `P2A32VN-5379a84dc546a24c12677662`** | SEC-73499400… | 82 |
| **18** | **-0.1638655824164904** | **BTS `V9EVT-5f45fa1a661f2469d4dee7c3`** | SEC-ca76e72f… | 60 |
| 19 | -0.100000 | MINT `V9EVT-6b5ffe73631f8f8b80185727` | SEC-8da90b79… | 135 |

`(-0.17604090577063547 + -0.1638655824164904)/2 = -0.16995324409356294`, which is the reported
median. Neither value is interpolated or modelled; the "median loss of 17%" is one CII event
(82 observations, truncated at the 2024-08-16 boundary) averaged with the one BTS event that is
right-censored at 60 sessions. The two TPIPL duplicates sit at **ranks 13 and 14**
(-0.19512192 twice, identical 82-observation path), so the median does not average the duplicate
pair directly — but it sits only three ranks above it, which is why deleting one duplicate
(n = 33) moves the median to exactly the old rank-18 value, -0.1638655824164904, i.e. the R3
`R_E6_EPISODE_WEIGHTED` median. **That "episode weighting moves the median by +0.0061" is a pure
rank shift: no observation changed value.** For a 34-event sample (27 securities, 33 distinct
paths) the median is a two-point statistic whose position depends on a duplicate three ranks
away; it should be reported with that fragility, not as a stable summary.

---

# 3. Is any "identified" Recovery@100 = 1.0 an artefact of deleting the censored event?

**Every one of them is.** Six scenarios report Recovery@100 = 1.000 with
`identified = True`: R_E1, R_E2, R_E3, N_E2, N_E3, N_E4. In all six, `censored = 0`; in all six
`t_max` is 27 (2 for R_E2); therefore `S(t_max) = 0`, so `1 - S(100) = 1` **mechanically**. The
value is identical to Recovery at the last observed duration and carries no information about
100 sessions. In no scenario that keeps the censored observation is Recovery@100 identified
(0 of 7). Identification at h = 100 is therefore *equivalent* to deleting
`V9EVT-5f45fa1a661f2469d4dee7c3` (BTS), the only censored event — and each of the six scenarios
deletes it for its own evidence reason (unresolved validity, not strict-confirmed, not
source-confirmed/partial, and in N_E4 explicitly **CONTRADICTED**).

R3's own interpretation text says this ("'identified' at 1.000 only in populations that delete
the censored BTS episode. That is an artefact of deletion"). The verdict confirms their caveat,
and two consequences follow that the text does not draw:

1. In N_E4 the deletion is not a data-availability accident but a *document judgement*
   (the filing is classed CONTRADICTED). The "identified" Recovery@100 is then a property of the
   exclusion rule, so quoting it as a recovery rate — even a caveated one — inverts the logic:
   the estimand becomes identifiable precisely when the study decides the event did not happen.
2. Because `h = 100` also exceeds `t_max = 27` in five of the six, Recovery@100 = 1.0 is
   simultaneously an extrapolation past the end of follow-up. The identification rule in the brief
   permits it; the table's "identified" flag should not be read as "estimated at h = 100".

Related internal inconsistency: R3's text says the strict population (N = 2) "supports no
interval and no horizon", yet its table reports Recovery@20/40/60/100 = 1.000 with
`identified = True` and RMST@20 = 1.5 for that population. Both cannot be right.

---

# 4. Methodological objections that change interpretation

### 4.1 "Recovery@20 = 0.94" is not a recovery rate; it mostly measures the absence of an immediate drop

Recovery is the first observed close at or above a reference price taken **one session before the
event**, scanned from the first post-event observation. Diagnostics on the 34 paths
(`diag_recovery_validity.csv`):

* 18 of 34 events are "recovered" at **index 1** — the first post-event close is already at or
  above the reference, before any decline;
* in **26 of the 33** recovered events the recovery index lies **strictly before the trough**
  (at or before the trough in 29 of 33);
* **12 of 34** paths end *below* the reference at their last observation while still being
  counted as recovered. The worst case in the cohort, SMGR (`mrl = -0.562`, ends 56% below the
  reference), is recorded as "recovered at session 2" with `t_bottom = 425`;
* median duration = 1.0 is the direct consequence: for half the cohort the recovery clock stops
  at the first observation.

So `Recovery@20 = 0.941` and `@40 = 0.971` describe *how rarely the price is already below the
pre-event close on the first day*, not how the cohort recovers from the event loss. The two
headline statistics of the same cohort — median MRL −17% and Recovery@20 94% — are consistent
only because they measure different things. Any sentence in the paper that reads Recovery@h as
"share of firms that recovered" is not supported by this definition. This is a property of the
specified estimand, not an implementation error in R2/R3 (both implement the brief's definition
faithfully, to 1e-16), but it does change what the numbers mean.

### 4.2 Policy B's "zero change" result cannot be evidence that boundaries do not matter

A == B holds because no ineligible active candidate ever sits between two eligible events of the
same security. Five of the nine multi-active securities have no eligible event at all, so their
candidates can never truncate an analysed path. The comparison therefore has essentially no
power: only 7 events have a boundary at all, and in all 7 the next active candidate happens to be
eligible. Their own framing ("a property of the realised cohort, not an equivalence theorem") is
correct; the risk is that "0 of 34 changed" is quoted elsewhere as robustness of the boundary
rule. It is not — Policy C moves 14 of 34 paths and 8 MRL values, which is the informative
contrast and belongs next to the A/B result.

### 4.3 Policy B is look-ahead by construction, not by an unlucky 91-day lag

Their `RETROSPECTIVE_NOT_POINT_IN_TIME_DEPLOYABLE` verdict is supported, and the reason is
stronger than the lag table: `outcome_eligible` is a function of data that exists only after the
candidate's own session. Among the 46 active candidates, all 34 eligible ones have a non-empty
observed path, 10 of the 12 ineligible ones have `path_len = 0`, and the other 2 are blocked by
issuer-rights adjustment (`GMD`) and stapled-security mapping (`5235SS`) rules that are only
resolved once the post-session price series exists. Eligibility is thus determined by post-session
prices and reference validity, so a rule keyed on it can never be run in real time. Confirmed
structurally, independently of the 91-day maximum lag they report.

### 4.4 "Better evidence moves the median toward zero" is not what the table shows

R3 concludes that restricting to better-evidenced events moves the median toward zero
(−0.169953 → −0.138751 → −0.097501). The same table contains the counter-example: the
**strictly best-evidenced Phase-1 subset, R_E1/R_E3 (n = 13, underlying validity VALID), has
median −0.210365 — further from zero than the full cohort.** And for N_E2 the median moves
toward zero while the mean moves *away* from it (−0.169861 included vs −0.162172 excluded). The
direction of the shift is a composition effect at small n, not a monotone evidence effect, so the
sentence "better evidence moves the median toward zero, not away from it" cannot be drawn from
these 13 rows.

### 4.5 The evidence-standard scenarios select on the outcome

In every scenario the events removed are, on average, worse than those kept — N_E3 excluded mean
−0.2235 vs included −0.1418; N_E5 excluded −0.2032 vs kept −0.1543; R_E5 excluded −0.1960 vs kept
−0.1580 (`diag_scenario_selection.csv`). Excluding events because their documents could not be
read, or because they were judged contradicted, is a defensible design decision, but it conditions
the estimand on a variable correlated with the loss being measured: the more complete the
exclusion, the smaller the reported median, for reasons that include the selection itself. The
correct reading of the spread −0.169953 … −0.088064 is "the estimand is not identified without an
evidence-standard choice", which R3 in effect says; it is not a sensitivity band around a
parameter.

### 4.6 Only 10 of the 13 scenarios are distinct populations

`R_E6_EVENT_WEIGHTED` is identical to `R_E0`/`N_E0` by construction (same 34 events, same numbers
to the last digit), and `R_E3_CONFIRMED_PLUS_SUPPORTED` is identical to `R_E1_HISTORICAL_VALID`
because `underlying_event_validity == VALID` is exactly the union of SOURCE_CONFIRMED and
SOURCE_SUPPORTED_INTERPRETATION. Thirteen rows therefore overstate independent variation; there
are 10 distinct populations. This does not invalidate any number, but "13 scenarios agree" is not
a robustness statement.

### 4.7 Reporting defects (no number wrong, but the files say more than they can support)

* **Censor class.** R2's methods text defines three censoring classes, but `censor_A`/`censor_B`
  are blank for all 33 recovered events and carry only `ADMINISTRATIVE_END` for the one censored
  event; the 7 boundary-truncated paths are *not* labelled `NEXT_PRIMARY_SHOCK`. Consequently "0
  censoring classes change between A and B" is vacuous for those 7. As a censoring-reason label
  the column is fine; as the per-event class the text describes it is not implemented.
* **RMST@100 / identification.** R2's text says RMST100 is "reported as bounds only", but the
  summary leaves the column empty and gives no bound. The mechanical value is 6.852941, exactly
  `RMST60 + 40*S(60)` = 5.676471 + 1.176471 — pure extrapolation of a flat tail, which is why
  suppressing it is right; the bound should then actually be printed.
* **Mean over pairable events.** The paired means (0.0455, 0.0236) are over 33 and 32 pairs, not
  over the 34-event cohort; they are not comparable to the cohort mean MRL of −0.1658.
* **p-values.** See §1.2: asymptotic signed-rank without continuity correction quoted at n = 3,
  where the exact minimum is 0.25.

---

# 5. Not verified (NOT_COMPUTED, with reasons)

* **Bootstrap intervals** (R2 `boot_*` columns; R3 `bootstrap_summary.csv`,
  `bootstrap_distributions.csv`, 2000 security-cluster replicates, seed 2026110301). Their
  resampling and percentile conventions are defined only inside their scripts, which I did not
  read; reimplementing a *different* bootstrap would not test theirs. Not part of the assigned
  claims. NOT_COMPUTED.
* **Policies C (next any disclosure) and A0 (frozen historical session).** My reproduction of
  their reported path/MRL changes and p-values is arithmetic on *their* per-event delta columns
  (`mrl_delta_C`, `mrl_delta_A0`, `path_changed_*`), not an independent rebuild of those boundary
  sets — Policy C needs the full disclosure registry including non-canonical duplicates, which is
  outside the assigned scope. Labelled as internal consistency, not reproduction.
* **N_E\* membership instrument** (FULL_RE_READ evidence classes). Absent from the sealed
  release; see §1.3.
* **The "prior run" in `independent_reconciliation.csv`.** Its values and code are not in the
  release; only the file's internal structure and arithmetic were verified.

# 6. Bottom line

The two R2 files and the R3 results file reproduce to floating-point exactness on every number I
could test: 34 events, identical policies A and B (0 boundaries, 0 paths, 0 MRL values changed),
median MRL −0.16995324409356294, Recovery@20/40 0.941176/0.970588 with Recovery@100 unidentified,
468/468 R3 metric values, and a reconciliation table that is exactly 99 PASS / 5 blank-both /
0 FAIL at 1e-12. The R_E\* populations are rebuildable from the release and match exactly; the
N_\* populations are not, because their evidence instrument lives outside the sealed release.

Four things change how the results should be read: (i) the median is a two-point order statistic
that averages a CII event with the single censored BTS event, and it sits three ranks above a
duplicated episode; (ii) "Recovery@h" is measured from the first post-event close against a
one-session stale reference, so 18/34 events are "recovered" before any decline and 12/34 end
below the reference — the 94% figure does not mean recovery from the loss; (iii) every
"identified" Recovery@100 = 1.0 exists only because the single censored event was deleted, and in
N_E4 it was deleted as *contradicted*, so identification follows the exclusion rule; (iv) A == B
is a no-power comparison (7 boundaries, all trivially eligible), and the "better evidence moves
toward zero" reading is contradicted by the best-evidenced Phase-1 subset itself (−0.210365).
