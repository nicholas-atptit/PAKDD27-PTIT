# Results

Transcribed from manuscript Sections 6–8 (`manuscript/source/main.tex`, labels `sec:results`,
`sec:ablation`, `sec:robustness`) and cross-checked against the published reference outputs in
`results/`. Every table names the artefact that carries it, so a reader can go from this page to
the manuscript and to the committed CSV.

> **Read the estimates and the statuses separately.** A number here is a measurement under stated
> assumptions. `NOT_IDENTIFIED` and `NOT_ESTABLISHED` are not zeros, not "pending", and not
> failures of the software: they mean the data do not identify the estimand or no admissible data
> exist, and the release carries no value.

## 1. Failure mechanisms

Manuscript Table 1. Units: **orig.** = 107 original registry disclosures; **review** = 359
review-registry disclosures; **pairs** = 363 historical comparison pairs; **B0** = 57 original
outcomes; **matched** = 18 matched events; **estimands** = five main survival estimands.
**Counts are not additive** — the denominators differ by row, and the semantic, instrument,
realization and canonical counts are verified counterexamples, not population error rates.

| Mode | Failure mechanism | Count (unit) | B0 exposed | Control applied |
|---|---|---:|---:|---|
| Semantic | routine notice matched a primary-event concept | 4/107 (orig.) | 4 | source facts; routine exclusions |
| Subject | issuer filing container taken as transaction subject | 5/359 (review) | 0 | focal entity kept separate from issuer |
| Instrument | warrant or rights notice treated as a share event | 11/107 (orig.) | 11 | instrument-specific eligibility |
| Realization | proposal or petition treated as a realized event | 8/107 (orig.) | 8 | stage kept; realization timed separately |
| Canonical | stages of one transaction counted as separate events | 10/107 (orig.) | 7 | source-linked identity; earliest qualifying root |
| Missing ID | two blank identifiers scored as equal | 291/363 (pairs) | — | missing endpoint: not evaluable |
| Price clock | stale or suspended rows advance the event clock | 8/57 (B0) | 8 | only clock-valid rows count |
| Reference | stale or non-traded pre-event anchor | 6/57 (B0) | 6 | valid anchor at most 5 sessions old |
| Boundary | cached next-event boundary persists after repair | 2/18 (matched) | 2 | rebuild from the corrected timeline |
| Corporate action | price comparability assumed without validated terms | 2/107 (orig.) | 0 | withhold the outcome until validated |
| Survival tail | KM carried beyond the last censored time | 2/5 (estimands) | — | identification check; bounds only |

Three of these deserve emphasis.

- **Instrument confusion** was the most frequent original-registry failure: warrant-expiry and
  rights-trading notices filed under an issuer's code entered the share-price study although the
  measured instrument was the ordinary share.
- **The missing-identifier failure was an evaluation bug, not a price error.** 291 of 363
  preserved same-security comparisons had both identifiers blank and were scored as matches.
  Separately, 231 apparent false positives arose against a partial historical link file, and after
  repair 310 pairs are reported as not evaluable. Those are three different counts, and no
  canonicalisation accuracy figure is reported.
- **Boundary propagation** arises only after other repairs: re-timing or removing an event changes
  the next-event boundary of the preceding event on the same security, and a pipeline that caches
  boundaries keeps the old truncation.

Artefact: `archive/releases/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/QC_FAILURE_MODE_EVIDENCE.csv`.

## 2. Full-cohort contrast

Manuscript Table 2. Descriptive: the composition differs between the two columns, and no causal
effect is claimed.

| Measure | B0 original | Final |
|---|---:|---:|
| Events / securities / recurring securities | 57 / 33 / 12 | 34 / 27 / 4 |
| Valid pre-event references | 51/57 | 34/34 |
| Median MRL (%) | −14.7436 | −16.9953 |
| MRL Q25, Q75 (%) | −30.76, −1.60 | −25.15, −2.71 |
| Recovery@20 (KM, %) | 89.0526 | 94.1176 |
| Recovery@40 (KM, %) | 89.0526 | 97.0588 |
| Recovery@60 (KM, %) | 91.7895 | 97.0588 |
| Recovery@100 (KM, %) | 91.7895 | **NOT_IDENTIFIED** |
| RMST(100), observations | 12.6954 | **NOT_IDENTIFIED** |
| RMST(20), read from the survival table | 5.1418 | 4.2941 |
| Relapse | 11/48 | 7/31 |
| Censored: next event / administrative | 3 / 1 | 0 / 1 |

Artefacts: `results/baseline/BASELINE_VS_FINAL.csv`,
`results/baseline/SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv`.

Two accounting notes that matter for any downstream use:

- **34 events, 33 price-path episodes.** Two TPIPL events (Supreme Court judgment 1/2560; judgments
  4/2559 and 6/2559, both notified 21 August 2025) share one analysis episode and one price path —
  the series are identical in all 82 observations, so one window enters the distribution twice.
  Reweighting to episodes changes no conclusion: median MRL −16.9953 → −16.3866 %, Recovery@20
  94.1176 → 93.9394 %.
- **Five of the 34 events never trade below their anchor.** Their MRL is positive and their
  recovery is recorded at the first observation, so "34 failures" is not a valid denominator; 29
  events have a negative maximum loss.

## 3. Matched events and common support

Manuscript Table 3. Fourteen of the 18 source-linked pairs have identical paths. The four that
change give a mean paired difference of **−2.6356 pp** and a **median of 0**, with an exploratory
security-cluster bootstrap interval for the mean of **[−9.15, +2.72] pp** (14 clusters, 2,000
resamples, fixed seed, no significance test).

| Estimand | Pairs | Mean (pp) | Median (pp) |
|---|---:|---:|---:|
| Complete common horizon h = 20 | 15 | +0.06 | 0 |
| Complete common horizon h = 40 | 12 | 0 | 0 |
| Complete common horizon h = 60 | 12 | 0 | 0 |
| Complete common horizon h = 100 | 10 | 0 | 0 |
| Equal valid-clock prefix | 18 | +0.80 | 0 |
| Identical-calendar intersection | 17 | +1.32 | 0 |
| Full retained path | 18 | −2.64 | 0 |

Changed pairs lack complete support at long horizons, so the complete-horizon contrast excludes
exactly the events that construction errors affect, while the full-path contrast mixes path length
with price behaviour. That is the point of reporting all four.

### The four changed pairs, and their mechanism

| Pair | Mechanism | Path length (obs.) | Paired Δ, full path (pp) |
|---|---|---:|---:|
| BTS (Thailand), final legal judgment | boundary rule changed from next-event to next-outcome-eligible; root, timing and reference unchanged. 77.9 % of the change accrues past observation 200; at any shared horizon up to 200 the contrast is −11.96 pp | 2 → 381 | −54.07 |
| SAB (Vietnam), tender offer | three B0 disclosures of one transaction collapse to one event with a later qualifying root; the B0 path had been truncated on the corrected root's own session. Anchor channel +1.13 pp at final support, boundary channel −19.70 pp; the split is order-dependent by 0.29 pp, so no unique allocation exists | 33 → 394 | −18.57 |
| MAPI (Indonesia), control acquisition | root moves three days earlier to the official metadata timestamp; the earlier anchor is lower, so on the same 14 calendar dates MRL rises. Decided by a 14-minute margin against the 16:00 Jakarta cutoff | 14 → 15 | +12.53 |
| INTP (Indonesia), treasury-share capital reduction | root moves 14 April → 21 May 2026, shortening the path; membership unresolved in both arms. Estimand-specific: +9.85 pp on the five dates the final arm observes, +9.55 pp on full B0 support, +0.93 pp on the equal-clock prefix — the five shared dates exclude the B0 minimum, and no unique split exists | 31 → 5 | +12.67 |

The four changes decompose into three mechanisms, and only one of them isolates a single one:
root replacement (SAB, MAPI, INTP) and boundary propagation (BTS). The column above is the full
retained path; the estimand-specific values in the table body show how much the same pair moves
when the window is held fixed.

The boundary component averages −3.18 pp over the 17 pairs where it is defined — one pair's
−54.07 pp divided by 17, not seventeen mechanism instances. The seven unsourced same-record pairs
(no source link) show one changed path, mean −0.27 pp, and are never pooled with the 18.

Artefacts: `results/baseline/MATCHED_EVENT_COMPARISON.csv`,
`results/baseline/COMMON_SUPPORT_ANALYSIS.csv`.

## 4. Survival support

| Horizon | B0 at risk / identified | Final at risk / identified | Presentation support |
|---|---:|---:|---|
| 20 | 6 / yes | 2 / yes | below the fixed floor |
| 40 | 4 / yes | 1 / yes | below the fixed floor |
| 60 | 3 / yes | 1 / yes | below the fixed floor |
| 100 | 2 / yes | 0 / **no** | not identified |

Every recovery in the final cohort occurs by observation 27 — 32 of the 33 by observation 20 — so
Recovery@40 and Recovery@60 are the same estimate printed twice rather than two horizons. In the
exploratory bootstrap, **1,305 of 2,000** resamples do not identify Recovery@100; in all 695 that
do, the estimate is exactly 1.0 by construction, because omitting the single censored security
leaves a cohort in which all events are recoveries. That resampling distribution is degenerate:
the only interval it supports is [1.0, 1.0], which is not a usable interval and is not reported as
one.

The censored event is one of two whose own filing states the transaction did not require
disclosure under the material-transaction rule. The survival tail therefore rests on contradicted
evidence as well as on one security. **MRL is the primary outcome for that reason.**

## 5. Ablations

<a id="ablations"></a>

Manuscript Table 4. Each gate removed one at a time through the implementation's own `omit`
switch, from an identical baseline context and a fixed source-intake universe. Paired Δ is the
mean over records present in both runs; a positive value means a less negative MRL without the
gate. **Effects interact and are not additive.**

| Removed gate | N | Added | Removed | Matched | Δ paths | Δ censoring | Paired Δ (pp) | Rec@20 Δ (pp) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Semantic | 56 | 25 | 3 | 31 | 1 | 0 | +1.74 | −5.23 |
| Canonical | 38 | 5 | 1 | 33 | 3 | 0 | +0.87 | −2.01 |
| Boundaries | 32 | 0 | 2 | 32 | 3 | 0 | +2.36 | −0.37 |
| Price clock | 34 | 0 | 0 | 34 | 2 | 0 | 0 | 0 |
| Reference | 34 | 0 | 0 | 34 | 0 | 0 | 0 | 0 |
| Corporate action | 34 | 0 | 0 | 34 | 0 | 0 | 0 | 0 |

- Removing **semantic** readmits 25 events, including 11 non-initial disclosures and 13 records
  that metadata or sources show to be invalid. The KM curve again reaches zero, so RMST100
  becomes "identified" only because invalid events re-enter.
- Removing **canonical** readmits five source-documented non-initial disclosures as separate
  events, raises recurrent securities from 4 to 7 and moves the cohort median by +7.25 pp.
- Removing **boundaries** restores cached truncation points, shortens three matched paths and
  removes two events; the median again moves by +7.25 pp.
- The three zero rows are **not** evidence that those gates are unnecessary. Removing them admits
  no event, because the B0 events with invalid anchors or clock exposure (6 and 8 of 57) no longer
  reach that stage. Removing the price clock still lengthens two matched paths (ten non-clock-valid
  rows dated 16–20 September 2024 enter the clock, trading 14.4 % and 20.1 % above their
  references, so the minimum is untouched), and with the corporate-action gate off seven excluded
  Thai candidates acquire a 202-session path while remaining excluded for other reasons.

All 262 event–condition MRL values reproduce to 0.0 from the run's own path table, and the 34
baseline paths rebuilt independently from the raw panel match in length and in loss to 0.0.

Artefacts: `results/baseline/FINAL_QC_ABLATIONS.csv`, `results/ablations/gate_summary.csv`,
`results/ablations/gate_event_changes.csv`, `results/ablations/gate_mrl_differences.csv`.

## 6. Sensitivity analyses

### R1 — leave-one-security-out

All 27 securities, one at a time. Only **five distinct medians** appear — −17.81, −17.60, −17.00,
−16.39, −13.80 % — and 24 of 27 scenarios return one of two adjacent values, because with n = 33
the median is a single order statistic that alternates between the 17th and 18th values. The
observed range is a parity artefact, not a sequence of independent perturbations; a jackknife over
events produces two distinct medians spanning 1.22 pp.

The 34-event median is the mean of two adjacent order statistics — one security at −17.60 % and
the censored event at −16.39 % — so its exact value is fixed by those two observations. The
defensible statement is narrow: **no single-security removal moves the median across zero or
changes its sign.** The largest displacement is that censored security (−13.80 %), then its joint
removal with one other (−10.00 %). The security-cluster bootstrap gives a 95 % percentile interval
of **−21.04 to −6.01 %**, whose width (15.0 pp) is 88 % of the point estimate.

Artefacts: `archive/experiments/PAKDD27_ROBUSTNESS_20261113/robustness/loso_security_results.csv` (the 27 single-omission
scenarios and their medians), `loso_bootstrap_ci.csv` (the percentile interval) and
`results/robustness/loso_summary.json` (the cohort-level summary: 34 events, 33 episodes, 27
securities, 35 scenarios).

### R2 — boundary policy

| Policy | Definition | Events | Median MRL (%) |
|---|---|---:|---:|
| A | next active event (the pipeline default) | 34 | −17.00 |
| B | next outcome-eligible event | 34 | −17.00 |
| C | next disclosure of any kind | 33 | −9.50 |
| A0 | historical frozen session | 32 | −9.75 |

Policy B reproduces A exactly, with none of the 34 boundaries changing, because no non-eligible
active candidate lies between two eligible events of the same security. It is also **not
deployable**: a later event's eligibility depends on prices observed after it. That dependence was
measured, not asserted — for each of the seven candidates the rule would truncate on, the date at
which its eligibility is settled falls between 1 and 91 days after that candidate's own session,
so at the moment the truncation decision would have to be taken, the answer does not yet exist.

Policy C changes 14 paths, so skipping non-canonical duplicates — not the eligibility restriction
— is what moves the estimate. A0 is the binding contrast and reduces the cohort by two events.
Boundary construction accounts for about 7 pp of the 17 pp headline loss, and that 7 pp is **not**
independent corroboration of the boundary ablation: A0 and the gate removal drop the same two
events and return the same point estimate, so they are the same experiment described twice.

Artefact: `results/robustness/boundary_policy_cohort_stats.csv`.

### R3 — evidence quality

Two families of sensitivity populations were run with explicit event-level membership. Both are
sensitivity scenarios, not revised cohorts: the 34-event cohort is preserved.

**Pipeline-side populations** (`results/robustness/evidence_quality_scenarios.csv`):

| Scenario | Population | n | Median MRL (%) |
|---|---|---:|---:|
| `E0_ORIGINAL_34` | the final cohort itself | 34 | −17.00 |
| `E1_HISTORICAL_VALID_ONLY` | pipeline-valid underlying events | 13 | −21.04 |
| `E2_SOURCE_CONFIRMED_ONLY` | strictly source-confirmed | 2 | −50.39 |
| `E3_CONFIRMED_PLUS_SUPPORTED` | confirmed plus source-supported | 13 | −21.04 |
| `E4_EXCLUDE_CONTRADICTED` | excluding the case whose own source undercuts its framing | 33 | −16.39 |
| `E5_EXCLUDE_UNRESOLVED` | excluding the 7 events with no recoverable source | 27 | −10.00 |
| `E6_EPISODE_WEIGHTED` | one row per price-path episode (two events share one path) | 33 | −16.39 |

**Document re-read populations** (`archive/experiments/PAKDD27_FINAL_EXPERIMENTS_20261114/R3/evidence_quality_independent_results.csv`),
built after the image-only scans were re-read:

| Scenario | Population | n | Median MRL (%) |
|---|---|---:|---:|
| `N_E2_SOURCE_CONFIRMED` | the document establishes the transaction | 16 | −13.88 |
| `N_E3_CONFIRMED_PLUS_PARTIAL` | confirmed plus partially supported | 24 | −8.81 |
| `N_E4_EXCLUDE_CONTRADICTED` | excluding the two filings that deny disclosure was required | 32 | −13.80 |
| `N_E5_EXCLUDE_UNRESOLVED` | excluding unresolved evidence | 26 | −9.75 |

The shift is **not monotone in strictness**: the pipeline's strictest subset sits further from
zero than the document-based subset does, because each restriction removes an event that is worse
than the median it is removed from. Two conceptually different rules — pipeline validity and
source-supported reading — select the same 13 events in the original instrument, so they cannot
corroborate each other. The strictly source-confirmed population (two events) supports no estimate.

Across the executed grid — 27 omissions, four boundary policies and nine evidence populations —
the cohort median takes only **ten distinct values**, so the number of scenarios run overstates
the amount of independent variation examined. Recovery@100 is 1.0 in three of those populations
only because they exclude the single censored event: an artefact of deletion, not evidence of a
recovery rate.

Collapsing to one row per security moves the median from −17.00 % to **−13.62 %** — a larger change
than any single-security omission produces. The estimand is the median event, not the median firm.

### R4 — independent labels

**Classification accuracy is not established.** The two apparent annotator columns are identical
for all 294 records across all six questions, including the free-text notes, and the adjudicator
fields are empty. A prepared third-party adjudication packet of 147 records was never completed —
its own README states that no final answers have been selected. There is one annotator and no
adjudication, so inter-annotator agreement and accuracy are undefined. A descriptive comparison
against the pipeline label is confounded by a different question construct and a convenience
sample, and is not reported as accuracy. The robustness run emits a 95-item annotation queue for
genuine independent labelling.

### Source contradictions

Re-reading the captured documents in full confirmed the SCC contradiction reported by the earlier
audit and surfaced a second one it did not report. Two of the 34 filings state in their own text
that the transaction did not require disclosure under the material-transaction rule — the SCC
subsidiary acquisition (1.75 % and 1.78 % of consolidated assets) and the BTS acquisition of
Westbridge Company Limited (THB 160 million). In both cases the *transaction* is confirmed; what
the issuer denies is that it crossed the disclosure threshold. Under the study's eligibility rule
both remain eligible and neither is silently removed. The consequence is still material: the BTS
filing is the cohort's only censored event, so the survival tail, the non-identification of
Recovery@100, and the largest leave-one-security-out displacement all rest on an event whose
disclosure status its own source contradicts.

## 7. Where each number lives

| Analysis | Artefact |
|---|---|
| Full-cohort contrast | `results/baseline/BASELINE_VS_FINAL.csv` |
| Survival support and identification | `results/baseline/SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv` |
| Matched pairs and common support | `results/baseline/MATCHED_EVENT_COMPARISON.csv`, `results/baseline/COMMON_SUPPORT_ANALYSIS.csv` |
| Per-event outcomes | `results/baseline/FINAL_EVENT_LEVEL_OUTCOMES.csv` |
| Gate ablations (cohort-level) | `results/baseline/FINAL_QC_ABLATIONS.csv` |
| Leave-one-security-out | `results/robustness/loso_summary.json`, `archive/experiments/PAKDD27_ROBUSTNESS_20261113/robustness/loso_security_results.csv` |
| Boundary policy | `results/robustness/boundary_policy_cohort_stats.csv` |
| Evidence quality | `results/robustness/evidence_quality_scenarios.csv` |
| Gate ablations (per gate) | `results/ablations/gate_summary.csv`, `results/ablations/gate_event_changes.csv`, `results/ablations/gate_mrl_differences.csv` |
| Declared values and tolerances used by the verifier | `reproducibility/expected_results.json` |

`results/` holds **published reference outputs**, copied from the frozen research releases.
Regenerated artefacts are written to `reproducibility/runs/` and are never placed here, so a
reproduction run cannot be mistaken for the published record.
