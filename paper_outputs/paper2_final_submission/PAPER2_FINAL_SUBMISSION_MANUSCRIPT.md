# Post-Shock Price Paths and Recovery Across Four ASEAN Equity-Market Samples: Point-in-Time Evidence from 2024–2026H1

## Abstract

We study post-shock price paths for point-in-time corporate-disclosure events entered from January 2024 through June 1, 2026. Before computing any outcome, we froze four disclosure-observable branches: 59 Indonesian securities, an observability-selected ten-security Malaysian subset, 84 Thai securities, and an observability-selected 43-security Vietnamese subset. The frozen registry contains 107 primary shocks and the price-integrity- and censor-clock-valid MAIN sample contains 57 events. Median full-path maximum reference-relative loss was -14.7%. Kaplan–Meier recovery probabilities were 89.1%, 89.1%, 91.8%, and 91.8% at 20, 40, 60, and 100 valid observations. RMST through 100 observations was 12.70 observations; larger RMST denotes slower recovery. Among 48 recovered events with an observed relapse or complete 20-observation post-recovery follow-up, 11 relapsed below 95% of the reference (22.9%). STRICT and isolated-shock sensitivities yielded Recovery@100 of 87.5% and 92.3%, respectively. Heterogeneity is described only across observed study samples. The Malaysian and Vietnamese branches are pre-outcome observability-selected subsets and do not represent complete national equity markets. The design is observational and supports neither causal nor trading claims.

## 1 Introduction

Corporate disclosures can begin price paths that combine immediate loss, continuing deterioration, eventual reference-price recovery, and renewed instability. Conventional event windows are useful for measuring short-run responses, but they compress duration, censoring, recurrent disclosures, and incomplete recovery into fixed summaries [1]. This study complements that tradition with a prespecified sequence: Resistance, Deterioration, Recovery, and Stability.

The design problem is not merely computational. A price path is scientifically interpretable only after the event population, timing convention, price semantics, corporate-action handling, and contamination boundary have been frozen. Disclosure archives also differ across markets. We therefore use one pre-outcome observability principle: a security enters a recent market branch only when its 2024, 2025, and 2026H1 disclosure cells are completely enumerable under the permitted evidence architecture. Outcomes, returns, volatility, event counts, and event severity play no role in this selection.

Our contribution is an empirical, auditable analysis of post-shock loss and recovery conditional on four frozen study samples. It is not a ranking of four national markets.

## 2 Related Literature

Financial event studies establish the importance of dated information and explicit event-time measurement [1]. Our estimands retain the pre-event reference and valid-observation clock but focus on path minima and first passage rather than abnormal-return attribution. Right-censored recovery uses the Kaplan–Meier product-limit estimator [2]. RMST is the area under the not-yet-recovered survival curve through a supported horizon and gives an interpretable duration summary without requiring proportional hazards [3]. Cox regression is a conditional extension only when event, covariate, dependence, and proportional-hazards diagnostics support it [4]. In this sample those model-support conditions fail, so no coefficient is forced.

## 3 Data and Sampling Architecture

The common event-entry cutoff is 2026-06-01. The exact entry period is January 1, 2024 through June 1, 2026; it does not imply observations through June 30. Later legitimate disclosures are used only where needed to establish a next-shock censor boundary.

Table 1 separates original and analytical universes. Indonesia and Thailand retain their complete recent observable point-in-time branches. Malaysia retains the already-frozen ten-security subset. Vietnam is reconstructed security by security and includes only securities whose 2024, 2025, and 2026H1 cells are all terminal.

**Table 1. Original and final recent universes**

| Market | Original securities / cells | Final analysis securities / cells | Terminality and interpretation |
|---|---:|---:|---|
| Indonesia | 59 / 177 | 59 / 177 | Full recent observable PIT branch; 177/177 terminal |
| Malaysia | 43 / 129 | 10 / 30 | Original census 30/129 terminal; final subset 30/30 terminal |
| Thailand | 84 / 252 | 84 / 252 | Full recent observable PIT branch; 252/252 terminal |
| Vietnam | 62 / 186 | 43 / 129 | Original census has 28 unresolved cells; final subset 129/129 terminal |
| Total analysis | — | 196 / 588 | 588/588 included cells terminal by construction |

Selection was completed while empirical outcome N equaled zero. The final universe hash, manifest, and checksums were sealed before post-event prices were read.

![Original and final sample architecture](figures/FIG_P2_FINAL_01_SAMPLE_ARCHITECTURE.png)

## 4 Event Registry and Multilingual Validation

The source pipeline reapplied frozen filtering, deduplication, update-chain logic, clustering, ontology classification, semantic validation, and adversarial validation. The final registry contains 107 primary shocks: Indonesia 11, Malaysia 2, Thailand 36, and Vietnam 58. Classification did not use returns or future prices.

Within each included security, all validated primaries were ordered deterministically. Previous and next primaries were reconstructed rather than copied from the parent release. A legitimate later disclosure can define the censor boundary, but the price observation on that next-shock session is never attributed to the earlier event.

## 5 Price Integrity

The frozen corporate-action screen separates semantic validity, technical validity, and economic price comparability. Rights offerings remain valid events, but all 41 final MAIN rights rows lack the authoritative terms required for a defensible economic ex-rights adjustment. They are therefore excluded from outcomes without fabricated terms. A further 6 non-rights MAIN rows retain zero observations strictly before the next primary shock. They remain in technical MAIN but are excluded from outcome estimation before any post-event price value is examined.

The final outcome cohort is therefore a price-integrity and censor-clock cohort, not a result-selected cohort.

## 6 Recovery Framework and Censoring

Let $P_i^0$ be the last valid close strictly before the effective event session. Let $a_i$ be the number of valid post-event observations before administrative termination and $n_i$ the number strictly before the next validated same-security primary, with $n_i=\infty$ if no later primary exists. For horizon $H$,

$$c_i(H)=\min(a_i,n_i,H).$$

The retained path is $P_i(1),\ldots,P_i(c_i(H))$. The event session and next-shock session are excluded.

Resistance is maximum reference-relative loss,

$$\mathrm{MRL}_i(H)=\min_{1\le h\le c_i(H)}\left[\frac{P_i(h)}{P_i^0}-1\right].$$

This is not conventional running-peak maximum drawdown. Deterioration is the one-based valid-observation index of the first tied minimum. Recovery is the first passage

$$T_i^R=\inf\{h\ge 1:P_i(h)\ge P_i^0\},$$

where equality counts. An unrecovered path is right-censored at its last retained observation. Kaplan–Meier survival is the probability of remaining not yet recovered [2]. RMST is its area through 100 observations when risk support reaches 100; larger RMST means slower recovery [3].

Only recovered events are relapse candidates. The main relapse is the first subsequent strict breach below $0.95P_i^0$ within 20 valid observations. Equality to 95% is not a breach. A recovered event without a breach and without all 20 subsequent observations is follow-up censored and excluded from the relapse denominator.

## 7 Final Analytical Samples

**Table 2. Frozen event cohorts by market**

| Cohort | Indonesia | Malaysia | Thailand | Vietnam | Total |
|---|---:|---:|---:|---:|---:|
| Primary registry | 11 | 2 | 36 | 58 | 107 |
| Technical MAIN | 10 | 2 | 34 | 58 | 104 |
| Technical STRICT | 3 | 1 | 2 | 14 | 20 |
| Outcome-eligible MAIN | 8 | 1 | 33 | 15 | 57 |
| Outcome-eligible STRICT | 3 | 1 | 2 | 10 | 16 |

Malaysia contributes only 1 MAIN outcome row. We report its row descriptively but do not present a standalone Malaysian Kaplan–Meier curve, national-market ranking, or market coefficient.

## 8 Empirical Results

### 8.1 Resistance

Across 57 MAIN events, the median full retained-path maximum reference-relative loss was -14.7%, with interquartile range -30.8% to -1.6%. These values summarize the deepest observed reference-relative loss before recovery or censoring and do not imply profitability or abnormal performance.

![Sample-conditional maximum reference-relative loss](figures/FIG_P2_FINAL_03_SAMPLE_MRL.png)

### 8.2 Deterioration

The median first-bottom time was 64.0 valid observations. Ties were resolved at the first minimum. Because censor boundaries vary, this is a distribution of observed first minima on retained paths rather than an unconstrained time-to-global-bottom statistic.

### 8.3 Recovery

**Table 3. Main recovery results**

| Horizon | Initial N | Risk set at H | Recovered by H | Censored before H | KM Recovery@H |
|---:|---:|---:|---:|---:|---:|
| 20 | 57 | 6 | 50 | 1 | 89.1% |
| 40 | 57 | 4 | 50 | 3 | 89.1% |
| 60 | 57 | 3 | 51 | 3 | 91.8% |
| 100 | 57 | 2 | 51 | 4 | 91.8% |

Horizon estimates treat censoring before $H$ as incomplete information, not non-recovery.

### 8.4 Kaplan–Meier and RMST

The full-path analysis observed 53 recoveries and 4 right-censored events. The Kaplan–Meier curve reports the remaining not-yet-recovered state. Risk support reaches 100 observations, permitting RMST100 of 12.70 valid observations.

![Kaplan–Meier not-yet-recovered curve](figures/FIG_P2_FINAL_02_KM_MAIN.png)

### 8.5 Stability / Relapse

Among 48 events with adequate relapse ascertainment, 11 breached below 95% of reference within 20 observations after recovery, a descriptive rate of 22.9%. Recovered events with shorter non-breach follow-up are explicitly censored from this denominator.

### 8.6 Sample Heterogeneity

**Table 4. Descriptive results across observed study samples**

| Observed sample | Outcome N | Risk set 20 | KM Recovery@20 | KM Recovery@100 | Median full MRL | Support status |
|---|---:|---:|---:|---:|---:|---|
| Indonesia | 8 | 0 | 100.0% | 100.0% | -20.8% | DESCRIPTIVE_SAMPLE_CONDITIONAL_ONLY |
| Malaysia | 1 | 0 | 100.0% | 100.0% | -46.1% | INSUFFICIENT_SUPPORT_FOR_STANDALONE_KM_OR_INFERENCE |
| Thailand | 33 | 4 | 86.9% | 93.5% | -7.7% | DESCRIPTIVE_SAMPLE_CONDITIONAL_ONLY |
| Vietnam | 15 | 2 | 86.7% | 86.7% | -18.2% | DESCRIPTIVE_SAMPLE_CONDITIONAL_ONLY |

These estimates describe heterogeneity conditional on frozen, asymmetric sampling frames. They do not identify which national market is most or least resilient.

## 9 Sensitivity Analyses

**Table 5. Prespecified cohort sensitivities**

| Analysis | N | Recoveries | KM Recovery@20 | KM Recovery@100 | Median full MRL |
|---|---:|---:|---:|---:|---:|
| MAIN | 57 | 53 | 89.1% | 91.8% | -14.7% |
| STRICT | 16 | 16 | 87.5% | 87.5% | -23.7% |
| Isolated shock (no next primary within 100 observations) | 39 | 38 | 89.7% | 92.3% | -22.3% |
| Rights excluded | 57 | 53 | 89.1% | 91.8% | -14.7% |

The rights-excluded branch is identical to MAIN by construction because unresolved rights rows were removed before the primary outcome cohort was sealed. Event-family strata are reported descriptively in the supplementary sensitivity table and are not mined to replace MAIN.

![Prespecified sensitivities](figures/FIG_P2_FINAL_04_SENSITIVITIES.png)

## 10 Conditional Models if Supported

Cox and AFT models were not run. The Malaysian observable branch contributes only 1 outcome row, event-family cells are sparse, and recurrent events require dependence handling that is not stably supported. These are structural covariate and dependence limitations rather than an arbitrary total-N cutoff. Accordingly, both statuses are `NOT_RUN_INSUFFICIENT_SUPPORT`.

## 11 Discussion

The empirical paths show that loss depth, bottom timing, recovery, and post-recovery stability are distinct features. A fixed return window cannot substitute for these jointly because an event may reach a deep minimum, recover early, or remain censored without a reference crossing. The valid-observation clock also prevents suspended or missing sessions from being fabricated.

The design's strongest protection is chronological. Universe selection was completed from disclosure terminality while outcome N was zero. Registry classification remained price-free. The price-integrity and zero-retained-path exclusions were also fixed using source terms and observation dates, not price behavior. Only after the universe, registry, order, cohorts, numeric oracle, and checksums passed did the runner read post-event closes.

Cross-sample differences remain scientifically interesting, but the samples are not exchangeable national-market frames. The Indonesian and Thai branches are full recent observable PIT branches; Malaysia and Vietnam are observability-selected subsets. Interpretation must remain conditional on those architectures.

## 12 Limitations

The original 43-security Malaysian census is incomplete, and the analysis uses a ten-security observable subset. The original 62-security Vietnamese recent universe contains 28 unresolved cells, and the analysis uses a 43-security observable subset. Selection is pre-outcome, but it can favor issuers with more enumerable disclosure histories and therefore limits external validity. Sampling frames are asymmetric; no representative four-national-market ranking follows.

The event-entry period is recent and ends June 1, 2026. Unresolved rights offerings are excluded because shareholder-value-equivalent adjustments cannot be reconstructed without authoritative terms. Six otherwise technical MAIN rows are excluded because the next-shock clock retains no post-event observation. Next-shock censoring may be informative if shock recurrence relates to issuer condition. Multilingual semantic validation is AI-assisted rather than a human gold-standard exercise. The design is observational, not causal, and says nothing about implementable profitability, alpha, or trading strategy performance.

## 13 Conclusion

An observability-only pre-outcome freeze supports an internally consistent empirical analysis of 57 post-shock price paths across four ASEAN equity-market study samples. The study reports reference-relative loss, first-bottom timing, censored recovery, RMST, and relapse under one valid-observation clock. Results are conditional on the frozen samples, especially the Malaysian and Vietnamese observable subsets. The evidence supports descriptive statements about observed path heterogeneity, not causal interpretation, national-market rankings, or trading claims.

## Data and Reproducibility Statement

The submission directory includes the security-level universe, 588-cell census, primary registry, event order, censor map, technical and price-integrity cohorts, pre-outcome authorization and checksums, event-level outcomes and audits, numerical oracle, tables, figures, defect register, deterministic replay result, and test report. Parent releases remain unchanged.

## References

1. Campbell, J. Y., Lo, A. W., & MacKinlay, A. C. (1997). *The Econometrics of Financial Markets*. Princeton University Press. ISBN 978-0-691-04301-2.
2. Kaplan, E. L., & Meier, P. (1958). Nonparametric estimation from incomplete observations. *Journal of the American Statistical Association*, 53, 457–481. https://doi.org/10.1080/01621459.1958.10501452
3. Royston, P., & Parmar, M. K. B. (2013). Restricted mean survival time: an alternative to the hazard ratio for the design and analysis of randomized trials with a time-to-event outcome. *BMC Medical Research Methodology*, 13, 152. https://doi.org/10.1186/1471-2288-13-152
4. Cox, D. R. (1972). Regression models and life-tables. *Journal of the Royal Statistical Society: Series B*, 34, 187–202. https://doi.org/10.1111/j.2517-6161.1972.tb00899.x
