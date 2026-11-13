# E4 scientific results

Status: E4_REMEDIATION_COMPLETE_WITH_BOUNDED_SCIENTIFIC_DEPENDENCIES. These are executed E4 results. The final checksum state is independently recorded in SEAL_VERIFICATION.json; Gate H remains separate.

The rebuilt five-axis registry contains 359 disclosure records. Review covers all 86 previously recovered originals, including the image-only/unusable-text PDFs via rendered-page inspection, plus additional captures: 112 original artifacts in total ({'pdf': 93, 'html': 19}) and 1 clearly attributed distributor copy. The 19 contact sheets cover the 221 low-text pages. Reliable extraction and visual-page observations are distinct from human adjudicator decisions.

The principal source-supported condition has N=35 outcomes from 28 securities. The strict source-confirmed condition has N=2; it cannot support a broad empirical benchmark. Unresolved original members retained by the main comparability policy are visible and are excluded from the strict condition. The original frozen policy's fail-closed rule is not silently amended: the retention branch is a proposed versioned extension authorized for this task.

| condition | n | securities | valid_reference_n | km_rec_20 | km_rec_40 | km_rec_60 | km_rec_100 | mrl_full_median | rmst100 | relapse_n | relapse_den |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B0_ORIGINAL_FROZEN | 57 | 33 | 51 | 0.890526 | 0.890526 | 0.917895 | 0.917895 | -0.147436 | 12.6954 | 11 | 48 |
| B3_PRICE_VALIDITY_CORRECTED | 51 | 32 | 51 | 0.877647 | 0.877647 | 0.908235 | 0.908235 | -0.180095 | 14.0714 | 12 | 43 |
| B5C_EVIDENCE_CONFIRMED_CORRECTIONS_ONLY | 37 | 25 | 37 | 0.891892 | 0.918919 | 0.918919 | 0.918919 | -0.1825 | 12.2432 | 9 | 32 |
| H1_HUMAN_DECISIVE_CORRECTIONS | 35 | 24 | 35 | 0.885714 | 0.914286 | 0.914286 | 0.914286 | -0.195122 | 12.6 | 8 | 30 |
| E4_SOURCE_SUPPORTED_REMEDIATION | 35 | 28 | 35 | 0.942857 | 0.971429 | 0.971429 | NA | -0.176041 | NA | 7 | 32 |
| E4_STRICT_SOURCE_CONFIRMED | 2 | 2 | 2 | 1 | 1 | 1 | 1 | -0.503884 | 1.5 | 0 | 2 |

NA denotes unavailable or non-identifiable output, not zero. Percentages are stored as proportions. Full retained-path MRL and available-prefix MRL_h preserve historical definitions; complete-horizon MRL_h has its own support denominator. Reference validity is measured from actual retained reference classes. Main-cohort long-horizon identifiability is:

| estimand | identified | estimate | lower_bound | upper_bound | risk_set | t_max | tail_survival |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Recovery@20 | True | 0.942857 | 0.942857 | 0.942857 | 2 | 60 | 0.0285714 |
| Recovery@40 | True | 0.971429 | 0.971429 | 0.971429 | 1 | 60 | 0.0285714 |
| Recovery@60 | True | 0.971429 | 0.971429 | 0.971429 | 1 | 60 | 0.0285714 |
| Recovery@100 | False | NA | 0.971429 | 1 | 0 | 60 | 0.0285714 |
| RMST100 | False | NA | 5.54286 | 6.68571 | 0 | 60 | 0.0285714 |

No KM or RMST point estimate is extrapolated after the risk set is exhausted with positive survival. Identified bounds are not confidence intervals. Log-log intervals are descriptive independent-event calculations; recurrent observations are not independent markets. The security-cluster bootstrap is exploratory and records nonidentified resamples; intervals from identified resamples alone are conditional diagnostics, not unconditional 95% coverage claims.

KM summaries describe this retained and censored cohort. Inferential interpretation would additionally require an appropriate independent-censoring assumption; next-primary censoring may be informative, and this assumption has not been established. The five executed uncertainty configurations are finite alternatives, not mathematical bounds over every possible unknown registry. Completion-only requires completion for captured transaction commitments; unsourced baseline uncertainty is still visible under the comparability policy.

Each of the six QC gate ablations was actually run from the permitted price panel:

| removed_gate | n | events_added | events_removed | mrl_median_delta | recovery100_delta |
| --- | --- | --- | --- | --- | --- |
| semantic | 49 | 24 | 10 | -0.019081 | NA |
| canonical | 39 | 4 | 0 | 0.0760408 | NA |
| price_clock | 35 | 0 | 0 | 0 | NA |
| reference | 35 | 0 | 0 | 0 | NA |
| corp_action | 35 | 0 | 0 | 0 | NA |
| boundaries | 34 | 0 | 1 | 0.0785397 | NA |

A zero delta means the omitted gate made no difference to this condition's eligible observations; it does not establish that the gate is unnecessary in the full population. Missing Recovery@100 contrasts are not estimated from unsupported tails. SOURCE-supported semantic/canonical changes, reference and clock effects, and rebuilt-boundary effects are separated in the event and underlying-event attribution tables. The boundary counterfactual holds E4 membership/reference/clock fixed while restoring saved boundaries; the remaining additive MRL contrast includes timing/reference/clock differences. Cohort composition is reported separately.

| baseline | matched_underlying | added_underlying | removed_underlying | root_replacements | matched_mean_mrl_delta | matched_mean_duration_delta | matched_boundary_mean_mrl_delta |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B0_ORIGINAL_FROZEN | 26 | 9 | 28 | 2 | -0.023799 | 0.115385 | -0.0290043 |
| B3_PRICE_VALIDITY_CORRECTED | 26 | 9 | 23 | 2 | -0.023799 | 0.115385 | -0.0290043 |
| B5C_EVIDENCE_CONFIRMED_CORRECTIONS_ONLY | 23 | 12 | 12 | 2 | -0.0136986 | 0.130435 | -0.0319567 |
| H1_HUMAN_DECISIVE_CORRECTIONS | 21 | 14 | 12 | 2 | -0.0150032 | 0.142857 | -0.0350002 |

Matched means compare the same source-linked underlying events and expose replacement of the historical disclosure root. Added/removed underlying events are composition changes. Boundary attribution uses the actual E4 counterfactual, not a claim that all historical differences have one cause.

The 176-row original probability sample retains exact stratum inclusion probabilities and weights. It is now development data. 56/176 records have captured original evidence; 100/176 remain unresolved under current rules. Qualifying documents, initial disclosures and follow-ups are separate variables. Source-supported lower/upper classification scenarios are conditional on the working ontology interpretations, not a claim of final human truth.

| metric | sample_n | population_n | ht_total | se | ci95_lo | ci95_hi |
| --- | --- | --- | --- | --- | --- | --- |
| qualifying_disclosure_lower | 176 | 25550 | 78.4667 | 30.1953 | 19.285 | 137.648 |
| qualifying_disclosure_upper | 176 | 25550 | 20655.9 | 857.992 | 18974.3 | 22337.5 |
| documents_about_qualifying_underlying_lower | 176 | 25550 | 150.25 | 37.15 | 77.4374 | 223.063 |
| documents_about_qualifying_underlying_upper | 176 | 25550 | 21521.4 | 813.982 | 19926.1 | 23116.8 |
| initial_qualifying_lower | 176 | 25550 | 78.4667 | 30.1953 | 19.285 | 137.648 |
| initial_qualifying_upper | 176 | 25550 | 20655.9 | 857.992 | 18974.3 | 22337.5 |
| unresolved | 176 | 25550 | 21371.2 | 814.458 | 19774.9 | 22967.5 |
| source_original_available | 176 | 25550 | 3740.63 | 861.345 | 2052.43 | 5428.84 |
| follow_up_or_duplicate | 176 | 25550 | 974.667 | 511.601 | 0 | 1977.39 |

Design-normal uncertainty is computed within the original stratified without-replacement disclosure design. These are disclosure totals. Documents about valid underlying events are separated from qualifying initial disclosures; known proposals, follow-ups and pre-window events cannot count as new qualifying disclosures. Of 13 source-supported distinct underlying events observed in this sample, 8 are supported in-window omissions under the working event unit. Others are already represented, pre-window or missing initial chronology. No event-population expansion is made because event-cluster inclusion probabilities are unknown. The 66 historical nonprobability tracing candidates never receive probability weights; they differ from the 66 missing-source packet rows. The fresh sample preserves seed 2026110204, its frame and all 48 selected IDs. Human reference cells are unfilled, so genuine out-of-sample precision/recall is not estimable.

| evaluation | scope | records | evaluated | abstained | TP | FP | FN | TN | precision | recall | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Historical pair repair against literal partial Q5 links | PARTIAL_Q5_AGREEMENT_NOT_CANONICALIZATION_ACCURACY | 363 | 53 | 310 | 16 | 1 | 2 | 34 | 0.941176 | 0.888889 | 0.914286 |
| H1 historical source-evaluable pair behavior | PARTIAL_SOURCE_REFERENCE_IN_SAMPLE | 169 | 34 | 135 | 2 | 0 | 5 | 27 | 1 | 0.285714 | 0.444444 |
| E4 source-evaluable pair behavior | PARTIAL_SOURCE_REFERENCE_IN_SAMPLE | 169 | 34 | 135 | 13 | 0 | 0 | 21 | 1 | 1 | 1 |
| Q1 literal document-shock agreement | GENUINE_USER_SUPPLIED_LABELS_DIFFERENT_EVENT_ROLE_CONSTRUCT_NOT_POPULATION_ACCURACY | 294 | 233 | 61 | 3 | 5 | 1 | 224 | 0.375 | 0.75 | 0.5 |
| Historical semantic exclusion on source-verifiable polar cases | PRIMARY_SOURCE_FACTS_CODEX_REVIEW_IN_SAMPLE_RULE_VERIFICATION | 359 | 30 | 329 | 3 | 0 | 24 | 3 | 1 | 0.111111 | 0.2 |
| Source coverage | DEVELOPMENT_RECORD_CENSUS | 117 | NA | NA | NA | NA | NA | NA | NA | NA | NA |
| Source coverage | DEVELOPMENT_RECORD_CENSUS | 47 | NA | NA | NA | NA | NA | NA | NA | NA | NA |
| Source coverage | DEVELOPMENT_RECORD_CENSUS | 86 | NA | NA | NA | NA | NA | NA | NA | NA | NA |
| Source coverage | DEVELOPMENT_RECORD_CENSUS | 109 | NA | NA | NA | NA | NA | NA | NA | NA | NA |

These QC rows distinguish source-feature rule verification, literal human-Q1 agreement, partial Q5-link agreement, and evidence coverage. They are not population accuracy. Independent original documents establish factual attributes, but Codex interpretation of their ontology is not an independent human reference judgment.

Exact original filings have been recovered for 13/66 formerly missing packet rows. Distributor copies and later-stage EXCL documents do not masquerade as those original record bytes. Remaining source dependencies, actual HTTP outcomes and their consequences are in SOURCE_MISSING_RESIDUAL.csv. PGAS's generic contract category remains insufficient without authoritative material terms. WSKT petitions/trial titles do not establish granted insolvency; the indexed primary April verdict says its petition was rejected, while full original bytes still require recovery. A trial title alone can conceal the contents of a verdict and therefore cannot certify its stage.

Document-backed corrections include THAI petition versus termination order; issuer versus external-holder rights; issuer-credit GULF despite unavailable prices; SCCC formal tender versus result; separate TPIPL case identities; final litigation-resolution alternatives; EXCL agreement versus legal completion; and the NVL focal-entity correction. The NVL bond-case defendant is the listed Nova issuer, not a different NovaGroup entity. Its procedural discontinuance following claim withdrawal is not a merits judgment or full liability discharge. Fine existence for HCM/REE and other issuers is established where captured, while research materiality remains explicit uncertainty.

Executed test receipt: 114 tests, 0 failures/errors, pass=True. A failed initial joint collection caused generic-module namespace collisions; isolated suites retain the assertions and run any mutating historical-adapter tests only in an additive copy. Preservation receipt verifies 2567 protected files with no changed/missing bytes. Seven historical manifest mismatches predate this remediation and are not repaired or presented as pristine history.

The current evidence supports a bounded Applied Data Science failure-mechanism analysis of document/event conflation, source-role errors, blank-ID equality, clock/reference validity, boundary propagation and survival support. It does not establish complete four-market registry validity, calibrated population accuracy, causal market reactions, or a genuine completed H4.
