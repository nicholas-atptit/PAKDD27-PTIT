# Stratified false-exclusion uncertainty

The original 176 sampled rejected disclosures were regenerated exactly from the original seed, population order and stratification code. All 12 market x R+/C+/C- stratum populations and sample sizes match. Total rejected disclosure population: 25550. Inclusion probability is n_h/N_h; weight is N_h/n_h. No nonprobability candidate or traced packet alias enters this estimator.

| estimand | HT_scenario_total | variance_fpc_observed | SE_observed | normal95_lo | normal95_hi | simultaneous_hypergeom95_lo | simultaneous_hypergeom95_hi | sample_n | population_N | sample_hits | status | variance_warning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| REVIEWER_LITERAL_YES | 16.6167 | 151.73 | 12.3179 | 0 | 40.7593 | 2 | 10161 | 176 | 25550 | 2 | SCENARIO_NOT_FINAL_TRUTH_POINT_ESTIMATE | Zero-hit plug-in variance is zero; use simultaneous finite-population interval for uncertainty |
| SUPPORTED_YES_LOWER_COMPLETION | 0 | 0 | 0 | 0 | 0 | 0 | 10134 | 176 | 25550 | 0 | SCENARIO_NOT_FINAL_TRUTH_POINT_ESTIMATE | Zero-hit plug-in variance is zero; use simultaneous finite-population interval for uncertainty |
| POSSIBLE_YES_UPPER_COMPLETION | 6380.97 | 389200 | 623.859 | 5158.23 | 7603.71 | 3421 | 14661 | 176 | 25550 | 85 | SCENARIO_NOT_FINAL_TRUTH_POINT_ESTIMATE | Zero-hit plug-in variance is zero; use simultaneous finite-population interval for uncertainty |

The literal-reviewer HT projection is not a final source-adjudicated estimate. The evidence-qualified qualifying-disclosure total is **NOT_IDENTIFIED**. The lower and upper completions assign only unresolved labels, never alter a decisive supported NO. Their HT totals (0.000000, 6380.966667) are sensitivity projections, not deterministic population bounds. The historical approximately 148 and 92 are not accepted human results.

For a completed binary stratum, estimated total is sum_h N_h*y_h/n_h and estimated variance is sum_h N_h^2*(1-n_h/N_h)*p_h*(1-p_h)/(n_h-1). FPC, each contribution, variance, SE and the normal interval are recorded. Normal intervals use plug-in observed variation; a zero-hit stratum contributes zero estimated variance and does not prove absence. They are expressly unsuitable as evidence of no omissions.

Finite-population uncertainty uses exact hypergeometric equal-tail inversion for stratum totals, with alpha_h=0.05/12 (Bonferroni across 12 strata). Lower endpoints for confirmed-positive completions and upper endpoints for possible-positive completions yield a conservative simultaneous envelope [0, 14661]. This is broad and not an informative completeness certificate. Ordinary per-stratum Clopper-Pearson limits are also retained as binomial comparators; their simple sum is not called a simultaneous 95% interval.

Qualifying disclosure records, records of omitted underlying events, initial disclosures, and distinct canonical events are different estimands. Human Q1 often means 'not a new shock' for an update, and Q5 does not supply inclusion probabilities of full event clusters. The distinct omitted-event population total, its variance, and an initial-disclosure proxy are **NOT_ESTIMABLE**; no document total is relabeled as an event count. Cluster membership and first disclosures outside the packet require source and human adjudication. Zero-hit strata remain in every table; 12 observations cannot certify a large unflagged population complete.

