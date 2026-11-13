# Human QC evaluation coverage and limits

| population | gate | reference | TP | FP | FN | TN | total_records | decisive_n | abstention_n | evidence_unavailable_n | inference |
|---|---|---|---|---|---|---|---|---|---|---|---|
| REGISTRY_107:ALL | QC2_QC3_INVALIDITY_POSITIVE | REVIEWER_DECISIVE_LITERAL | 49 | 0 | 26 | 2 | 107 | 77 | 30 | 2 | SAMPLE_ONLY; IN_SAMPLE_DEVELOPMENT |
| REGISTRY_107:ALL | QC2_QC3_INVALIDITY_POSITIVE | EVIDENCE_SCREENED_DECISIVE | 49 | 0 | 7 | 1 | 107 | 57 | 50 | 2 | SAMPLE_ONLY; IN_SAMPLE_DEVELOPMENT |
| REGISTRY_107:ALL | QC2_FOCAL_ISSUER_ERROR_POSITIVE | REVIEWER_DECISIVE_LITERAL | 38 | 0 | 4 | 61 | 107 | 103 | 4 | 2 | SAMPLE_ONLY; IN_SAMPLE_DEVELOPMENT |
| REGISTRY_107:ALL | QC2_NONSHARE_INSTRUMENT_POSITIVE | REVIEWER_DECISIVE_LITERAL | 11 | 1 | 38 | 56 | 107 | 106 | 1 | 2 | SAMPLE_ONLY; IN_SAMPLE_DEVELOPMENT |
| HELDOUT_176:ALL | QC3_MISSED_PRIMARY_CONCEPT_SCREEN | REVIEWER_DECISIVE_LITERAL | 1 | 61 | 1 | 89 | 176 | 152 | 24 | 44 | SAMPLE_ONLY; STRATIFIED_SELECTED_HELDOUT |
| HELDOUT_176:ALL | QC3_MISSED_PRIMARY_CONCEPT_SCREEN | EVIDENCE_SCREENED_DECISIVE | 0 | 21 | 0 | 70 | 176 | 91 | 85 | 44 | SAMPLE_ONLY; STRATIFIED_SELECTED_HELDOUT |
| HELDOUT_176:ALL | ORIGINAL_ACCEPTANCE_VALIDITY_POSITIVE | REVIEWER_DECISIVE_LITERAL | 0 | 0 | 2 | 150 | 176 | 152 | 24 | 44 | SAMPLE_ONLY; STRATIFIED_SELECTED_HELDOUT |
| HELDOUT_176:ALL | ORIGINAL_ACCEPTANCE_VALIDITY_POSITIVE | EVIDENCE_SCREENED_DECISIVE | 0 | 0 | 0 | 91 | 176 | 91 | 85 | 44 | SAMPLE_ONLY; STRATIFIED_SELECTED_HELDOUT |
| REGISTRY_SAME_SECURITY_PAIRS:ALL | QC4_DUPLICATE_GROUP | REVIEWER_Q5_GRAPH_LITERAL | 76 | 232 | 2 | 53 | 363 | 363 | 0 | NOT_ESTIMABLE | SAMPLE_ONLY; IN_SAMPLE_DEVELOPMENT |

Positive target differs by gate: invalidity, nonfocal issuer, nonshare instrument, qualifying missed disclosure, or same canonical group. Do not pool these confusion matrices or the 107-record development census and 176-record stratified held-out sample. Additional P1 first disclosures and the 66 nonprobability candidates are excluded from probability-sample metrics. The 11 first-disclosure packet rows contain aliases of sampled records, not 11 new probability observations.

Literal reviewer metrics use decisive YES/NO as an independent, user-attested human reference. They do not establish authoritative-source accuracy. Evidence-screened metrics exclude source/ontology conflicts and absent official metadata; this selected subset may favor easily verifiable routine records and is not an independent held-out performance estimate. The screen is machine-executed and never substitutes a new truth label. Q3/Q4 comparisons use their own questions. Q4 ambiguity for rating notices and rights events is visible rather than mapped into Q1.

`outputs/HUMAN_WEIGHTED_QC_SENSITIVITY.csv` also applies the original inclusion weights to held-out confusion totals and complete-case ratio projections by market. These are separated from unweighted sample metrics and are not labeled full-population truth estimates; unresolved membership prevents that interpretation. No binomial intervals are attached to weighted ratios.

Source availability and abstention counts by both market and sampling stratum are recorded in `evidence/SOURCE_AVAILABILITY_BY_STRATUM.csv`.

All numerators/denominators, per-market rows, NOT_ESTIMABLE values, and sharp marginal unknown-truth sensitivity bounds appear in `HUMAN_REFERENCED_QC_METRICS.csv`. Binomial Clopper-Pearson intervals are descriptive for these selected records, not design-based population intervals. No binomial intervals are assigned to dependent canonicalization pairs. UNSURE is excluded from decisive denominators and retained in coverage; source conflicts add unresolved evidence even for a decisive reviewer answer. Full-population precision, recall and macro accuracy are NOT_VERIFIABLE. Balanced accuracy is returned only if both truth classes exist. No cross-gate macro average is meaningful.

Price gates keep the historical independent source/marketwide validation separate from human event meaning. Reclassified price flags reproduce exactly. The retained evidence confirms 27/32 flagged stale/suspended runs, leaves five unverified and contradicts none; verified-flag precision is 27/27, with full-flag bounds 27/32 to 32/32. All five flagged invalid references are supported. Historical recall=1 and TN=99 fields are not promoted to current population performance because unflagged references were not independently validated. Current price recall and specificity remain NOT_ESTIMABLE; see `outputs/INDEPENDENT_PRICE_GATE_REFERENCE_RESULTS.csv` and the unchanged historical ledger in evidence/.

The exact unknown-truth bounds are not confidence intervals. A zero-positive reference makes recall undefined for a possible all-negative assignment; the CSV marks that limitation. Case selection is not prevalence in four national markets.

| set | market | human_consensus | source_evidence_level | supported_label | n |
|---|---|---|---|---|---|
| FN_TRACED_FIRST_DISCLOSURE | Indonesia | UNSURE | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | UNSURE | 4 |
| FN_TRACED_FIRST_DISCLOSURE | Thailand | NO | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | NO | 1 |
| FN_TRACED_FIRST_DISCLOSURE | Thailand | UNSURE | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | UNSURE | 2 |
| FN_TRACED_FIRST_DISCLOSURE | Vietnam | NO | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | UNRESOLVED | 3 |
| FN_TRACED_FIRST_DISCLOSURE | Vietnam | UNSURE | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | UNSURE | 1 |
| HELDOUT_176 | Indonesia | NO | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | NO | 28 |
| HELDOUT_176 | Indonesia | NO | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | UNRESOLVED | 4 |
| HELDOUT_176 | Indonesia | UNSURE | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | UNSURE | 11 |
| HELDOUT_176 | Indonesia | YES | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | UNRESOLVED | 1 |
| HELDOUT_176 | Malaysia | NO | SEALED_TITLE_ONLY_NO_OFFICIAL_RAW | UNRESOLVED | 37 |
| HELDOUT_176 | Malaysia | UNSURE | SEALED_TITLE_ONLY_NO_OFFICIAL_RAW | UNSURE | 6 |
| HELDOUT_176 | Malaysia | YES | SEALED_TITLE_ONLY_NO_OFFICIAL_RAW | UNRESOLVED | 1 |
| HELDOUT_176 | Thailand | NO | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | NO | 28 |
| HELDOUT_176 | Thailand | NO | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | UNRESOLVED | 10 |
| HELDOUT_176 | Thailand | UNSURE | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | UNSURE | 6 |
| HELDOUT_176 | Vietnam | NO | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | NO | 35 |
| HELDOUT_176 | Vietnam | NO | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | UNRESOLVED | 8 |
| HELDOUT_176 | Vietnam | UNSURE | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | UNSURE | 1 |
| REGISTRY_107 | Indonesia | NO | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | NO | 1 |
| REGISTRY_107 | Indonesia | NO | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | UNRESOLVED | 4 |
| REGISTRY_107 | Indonesia | UNSURE | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | UNSURE | 6 |
| REGISTRY_107 | Malaysia | NO | SEALED_TITLE_ONLY_NO_OFFICIAL_RAW | UNRESOLVED | 1 |
| REGISTRY_107 | Malaysia | UNSURE | SEALED_TITLE_ONLY_NO_OFFICIAL_RAW | UNSURE | 1 |
| REGISTRY_107 | Thailand | NO | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | NO | 12 |
| REGISTRY_107 | Thailand | NO | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | UNRESOLVED | 8 |
| REGISTRY_107 | Thailand | UNSURE | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | UNSURE | 14 |
| REGISTRY_107 | Thailand | YES | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | UNRESOLVED | 1 |
| REGISTRY_107 | Thailand | YES | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | YES | 1 |
| REGISTRY_107 | Vietnam | NO | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | NO | 43 |
| REGISTRY_107 | Vietnam | NO | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | UNRESOLVED | 6 |
| REGISTRY_107 | Vietnam | UNSURE | OFFICIAL_METADATA_TITLE_SUMMARY_ONLY | UNSURE | 9 |

