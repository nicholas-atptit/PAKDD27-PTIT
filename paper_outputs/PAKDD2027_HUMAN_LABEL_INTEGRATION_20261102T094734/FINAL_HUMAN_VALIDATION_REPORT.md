# Final human-referenced empirical validation

Workspace: `K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_HUMAN_LABEL_INTEGRATION_20261102T094734`. Source workbook: `C:\Users\luong\Downloads\label.xlsx`. Version: HUMAN-INTEGRATION-1.0.0.

Imported 294 rows, all 201 P1 complete. Reviewer Q1-Q6 strings match exactly; Q1-Q4 kappa=1.00. Independence is user-attested; accuracy against unavailable underlying documents remains unverified. Q1: 4 YES, 229 NO, 61 UNSURE; adjudicator fields blank. Source/ontology conflicts: 59; other evidence-pending decisions: 25; all 61 UNSURE remain unresolved.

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

| condition | N | securities | Recovery20 | Recovery60 | Recovery100 | median_MRL | RMST100 | relapse | next_censor | admin_censor |
|---|---|---|---|---|---|---|---|---|---|---|
| B0_ORIGINAL_FROZEN | 57 | 33 | 89.05% | 91.79% | 91.79% | -14.74% | 12.70 | 11/48 | 3 | 1 |
| B3_PRICE_VALIDITY_CORRECTED | 51 | 32 | 87.76% | 90.82% | 90.82% | -18.01% | 14.07 | 12/43 | 3 | 1 |
| B5C_EVIDENCE_CONFIRMED_CORRECTIONS_ONLY | 37 | 25 | 89.19% | 91.89% | 91.89% | -18.25% | 12.24 | 9/32 | 1 | 1 |
| B5_INTEGRATED_CORRECTED | 33 | 25 | 90.91% | 93.94% | NOT_IDENTIFIABLE | -19.51% | NOT_IDENTIFIABLE | 8/28 | 1 | 1 |
| B6_B5_PLUS_SOURCE_SUPPORTED_FALSE_NEGATIVES | 38 | 29 | 92.11% | 94.74% | NOT_IDENTIFIABLE | -18.13% | NOT_IDENTIFIABLE | 9/33 | 1 | 1 |
| H1_HUMAN_DECISIVE_CORRECTIONS | 35 | 24 | 88.57% | 91.43% | 91.43% | -19.51% | 12.60 | 8/30 | 1 | 1 |
| H2_HUMAN_CONSERVATIVE | 1 | 1 | 100.00% | 100.00% | 100.00% | -32.49% | 5.00 | 1/1 | 0 | 0 |
| H3_HUMAN_UNCERTAINTY_SENSITIVITY_ALL_POSSIBLE | 56 | 42 | 90.08% | 94.05% | 94.05% | -17.57% | 9.65 | 14/50 | 1 | 2 |
| H3_HUMAN_UNCERTAINTY_SENSITIVITY_REVIEWER_LITERAL | 3 | 3 | 66.67% | 100.00% | 100.00% | -5.03% | 11.00 | 1/3 | 0 | 0 |
| H3_HUMAN_UNCERTAINTY_SENSITIVITY_BOUNDARIES_ONLY | 1 | 1 | 100.00% | 100.00% | 100.00% | -32.49% | 5.00 | 1/1 | 0 | 0 |

No final source-adjudicated HT omission point estimate or distinct omitted-event total is identified. Literal-reviewer disclosure HT projection and finite-population uncertainty are in `FALSE_EXCLUSION_UNCERTAINTY_REPORT.md`. The original AI estimates are historical only. H4 is NOT_AVAILABLE.

| gate | verdict | basis |
|---|---|---|
| Actual human import and agreement | PASS | Workbook validated; all questions scored; user attestation recorded |
| Semantic QC effectiveness | PASS_WITH_LIMITATIONS | Independent reviewer reference exists; literal and screened denominators separated; low held-out resolution |
| Event-validity claims for a corrected universe | FAIL | Most potential valid events remain UNSURE or source/ontology conflicts; only one supported affirmative event |
| Registry completeness | FAIL | Weighted disclosure sensitivity computed; event-cluster total not estimable; wide exact envelope |
| Price integrity | PASS_WITH_LIMITATIONS | All flags reproduced; historical independent official/marketwide evidence retained; five runs unverified |
| Timeline and outcome execution | PASS | All base conditions and ablations regenerated from prices and rebuilt event timelines |
| Survival-estimand reporting | PASS_WITH_LIMITATIONS | Identifiability enforced; conditional censoring assumptions remain unverified |
| Incremental QC value | PASS_WITH_LIMITATIONS | Independent defects and measurement changes exist; some gate effects overlap; no generalization claim |
| Transferable failure-analysis lessons | PASS_WITH_LIMITATIONS | Subject/instrument ambiguity, event-role dependence, source availability and unsupported tail inference demonstrated locally |
| Final human adjudication | NOT_VERIFIABLE | H4 not available; no final labels supplied |
| Reproducibility and preservation | PASS | 50 executed tests; 1798 independent checks; historical current-state bytes unchanged |
| Author-led manuscript finalization | FAIL | Critical semantic adjudication and completeness claims remain unresolved |

Detailed source conflicts and original explanations: `HUMAN_SOURCE_CONFLICTS.md`. Corrected outcomes are explicitly condition-tagged; H1 retains unresolved baseline memberships, H2 is a conservative evidence-selected description, H3 is hypothetical sensitivity. Numerical identifiability is not generalizability or validated cohort membership. See `DOWNSTREAM_IMPACT_HUMAN.md` for matched-path changes and nonadditive ablations.

Executed validation: 50 tests passed (including the intact 19-test suite); 1798/1798 independent reconciliation checks passed. Reports are generated from executed CSVs. Historical bytes and scientific inputs remain unchanged. All deliverables, logs, source snapshots, exact commands, schemas and hashes are in this workspace.

Overall scientific verdict: **FAIL for current empirical finalization; PASS_WITH_LIMITATIONS for this auditable failure-analysis package.** Resolve the prioritized source/ontology adjudication, establish canonical event cluster inclusion and improve unflagged-stratum coverage before claiming a validated four-market study. Do not interpret the one-event conservative Recovery100 of 100% as favorable market evidence.

