# Author results handoff

This is structured empirical evidence and a placement map, not substantive manuscript prose. Authors retain responsibility for the final scientific narrative and conference-policy compliance. Values below are generated from executed artifacts.

Frozen E4 reconciliation: COMPLETE. Final executed test count: 135; repeatability status: True; preservation status: True. Final checksum state is recorded separately in SEAL_VERIFICATION.json.

Table1 — full-cohort contrasts (MRL and recovery are proportions).

| condition | n | securities | valid_reference_n | mrl_full_median | km_rec_20 | km_rec_40 | km_rec_60 | km_rec_100 | rmst100 | relapse_n | relapse_den | censored_next_shock | censored_admin | censored_discontinuity |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B0_ORIGINAL_FROZEN | 57 | 33 | 51 | -0.147436 | 0.890526 | 0.890526 | 0.917895 | 0.917895 | 12.6954 | 11 | 48 | 3 | 1 | 0 |
| SEALED_E4_BEFORE_FINALIZATION | 35 | 28 | 35 | -0.176041 | 0.942857 | 0.971429 | 0.971429 | NA | NA | 7 | 32 | 0 | 1 | 0 |
| FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS | 34 | 27 | 34 | -0.169953 | 0.941176 | 0.970588 | 0.970588 | NA | NA | 7 | 31 | 0 | 1 | 0 |
| FINAL_STRICT_SOURCE_CONFIRMED | 2 | 2 | 2 | -0.503884 | 1 | 1 | 1 | 1 | 1.5 | 0 | 2 | 0 | 0 | 0 |
Table2 — observed failure/control evidence. Units differ and are not additive error counts.

| failure_mode | actual_affected_record_count | denominator | unit | affected_b0_outcomes | evidence_status |
| --- | --- | --- | --- | --- | --- |
| SEMANTIC | 4 | 107 | original registry disclosures | 4 | DIRECTLY_ESTABLISHED |
| SUBJECT | 5 | 359 | selected review-registry disclosures | 0 | DIRECTLY_ESTABLISHED |
| INSTRUMENT | 11 | 107 | original registry disclosures | 11 | DIRECTLY_ESTABLISHED |
| REALIZATION | 8 | 107 | original registry disclosures | 8 | DIRECTLY_ESTABLISHED |
| CANONICAL | 10 | 107 | original registry disclosures | 7 | DIRECTLY_ESTABLISHED |
| MISSING_ID | 291 | 363 | two-missing-ID pair comparisons | NA | DIRECTLY_ESTABLISHED |
| PRICE_CLOCK | 8 | 57 | B0 outcome events | 8 | DIRECTLY_ESTABLISHED |
| REFERENCE | 6 | 57 | B0 outcome events | 6 | DIRECTLY_ESTABLISHED |
| BOUNDARY | 2 | 18 | source-linked matched underlying events | 2 | SUPPORTED_UNDER_EXPLICIT_ASSUMPTIONS |
| SURVIVAL_TAIL | 2 | 5 | main Recovery@20/40/60/100 and RMST100 estimands | NA | DIRECTLY_ESTABLISHED |
| CORPORATE_ACTION | 2 | 107 | original registry disclosures requiring issuer-rights mapping | 0 | SUPPORTED_UNDER_EXPLICIT_ASSUMPTIONS |
Blank-ID detail: 291 two-missing-ID equality comparisons; 231.0 apparent FP artifacts against partial Q5 links; 310.0 total pairs are not evaluable after the repair. These are three different counts.

Table3 — paired source-linked analysis and separately labeled same-record diagnostics. Paired MRL deltas are proportions; duration deltas use valid-observation clocks.

| match_scope | n | securities | unchanged_paths | changed_paths | root_replacements | mean_paired_mrl_delta | median_paired_mrl_delta | both_observed_recoveries | mean_observed_recovery_time_delta | median_observed_recovery_time_delta | boundary_decomposition_n | mean_boundary_induced_mrl_delta | reference_changes | timing_changes | boundary_changes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SAME_RECORD_MEASUREMENT_DIAGNOSTIC_NO_SOURCE_LINK | 7 | 6 | 6 | 1 | 0 | -0.00272957 | 0 | 7 | 0 | 0 | 7 | -0.00272957 | 0 | 0 | 1 |
| SOURCE_LINKED_UNDERLYING_EVENT | 18 | 14 | 14 | 4 | 3 | -0.0263565 | 0 | 17 | 0.176471 | 0 | 17 | -0.0318041 | 3 | 3 | 2 |
Table4 — common-support estimands (source-linked pairs only).

| match_scope | design | matched_pairs | supported_pairs | securities | mean_paired_common_mrl_delta | median_paired_common_mrl_delta | median_common_observations | estimate_status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SOURCE_LINKED_UNDERLYING_EVENT | COMPLETE_COMMON_HORIZON_100 | 18 | 10 | 9 | 0 | 0 | 100 | COMPLETE_WITH_DOCUMENTED_LIMITATIONS |
| SOURCE_LINKED_UNDERLYING_EVENT | COMPLETE_COMMON_HORIZON_20 | 18 | 15 | 12 | 0.000576364 | 0 | 20 | COMPLETE_WITH_DOCUMENTED_LIMITATIONS |
| SOURCE_LINKED_UNDERLYING_EVENT | COMPLETE_COMMON_HORIZON_40 | 18 | 12 | 10 | 0 | 0 | 40 | COMPLETE_WITH_DOCUMENTED_LIMITATIONS |
| SOURCE_LINKED_UNDERLYING_EVENT | COMPLETE_COMMON_HORIZON_60 | 18 | 12 | 10 | 0 | 0 | 60 | COMPLETE_WITH_DOCUMENTED_LIMITATIONS |
| SOURCE_LINKED_UNDERLYING_EVENT | EQUAL_VALID_CLOCK_PREFIX | 18 | 18 | 14 | 0.00795651 | 0 | 120.5 | COMPLETE_WITH_DOCUMENTED_LIMITATIONS |
| SOURCE_LINKED_UNDERLYING_EVENT | IDENTICAL_CALENDAR_INTERSECTION | 18 | 17 | 13 | 0.0131632 | 0 | 135 | COMPLETE_WITH_DOCUMENTED_LIMITATIONS |
Table5 — actual six ablations. Positive paired MRL delta means the ablated retained path has a less negative minimum; it does not measure data accuracy.

| removed_gate | n | events_added | events_removed | matched_records | changed_matched_paths | changed_matched_censoring | mean_paired_mrl_delta | median_paired_mrl_delta | recovery20_delta | recovery100_delta |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| boundaries | 32 | 0 | 2 | 32 | 3 | 0 | 0.023566 | 0 | -0.00367647 | NA |
| canonical | 38 | 5 | 1 | 33 | 3 | 0 | 0.00868188 | 0 | -0.0201238 | NA |
| corp_action | 34 | 0 | 0 | 34 | 0 | 0 | 0 | 0 | 0 | NA |
| price_clock | 34 | 0 | 0 | 34 | 2 | 0 | 0 | 0 | 0 | NA |
| reference | 34 | 0 | 0 | 34 | 0 | 0 | 0 | 0 | 0 | NA |
| semantic | 56 | 25 | 3 | 31 | 1 | 0 | 0.017441 | 0 | -0.0522876 | NA |
Table6 — secondary recovery support. RMST_h is evaluated at each displayed h; unidentified points stay NA. Do not promote the60-session estimate into a replacement headline for100.

| condition | horizon | at_risk_start | at_risk_security_clusters | recoveries_by_horizon | censored_before | identified | recovery | rmst_h | presentation_support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B0_ORIGINAL_FROZEN | 20 | 6 | 5 | 50 | 1 | True | 0.890526 | 5.14175 | False |
| B0_ORIGINAL_FROZEN | 40 | 4 | 4 | 50 | 3 | True | 0.890526 | 7.33123 | False |
| B0_ORIGINAL_FROZEN | 60 | 3 | 3 | 51 | 3 | True | 0.917895 | 9.41123 | False |
| B0_ORIGINAL_FROZEN | 100 | 2 | 2 | 51 | 4 | True | 0.917895 | 12.6954 | False |
| FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS | 20 | 2 | 2 | 32 | 0 | True | 0.941176 | 4.29412 | False |
| FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS | 40 | 1 | 1 | 33 | 0 | True | 0.970588 | 5.08824 | False |
| FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS | 60 | 1 | 1 | 33 | 0 | True | 0.970588 | 5.67647 | False |
| FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS | 100 | 0 | 0 | 33 | 1 | False | NA | NA | False |
Table7 — methodological definitions.

| term | definition |
| --- | --- |
| Full retained-path MRL | Minimum(P/ref − 1) over the condition-specific retained valid observations; window may change with registry/boundary. |
| Available-prefix MRL_h | Minimum over first min(h,n) retained observations. It does not require h observations. |
| Complete-horizon MRL_h | Minimum over first h retained observations only where n≥h. Missing support remains NA. |
| Equal-clock common prefix | Both matched paths use min(n_B0,n_final) valid observations; their calendar dates may differ. |
| Calendar-date intersection | Both paths restricted to identical observed dates, with their own pre-event references; recovery here is not event-origin recovery time. |
| Recovery and censoring | First retained observation at/above reference; otherwise duration is censored. Paired observed recovery-time differences require recovery in both arms. |
| RMST_h | Integral of KM survival to h only where mathematically identified. RMST20 remains secondary because tail risk sets are sparse. |
| Risk-set support rule | Both cohorts: identified plus at least max(10,ceil(0.20N)) at risk and five security clusters at h. Applied to prespecified20/40/60/100; none qualifies. |
| Cluster dependence | Repeated events share security clusters. Exploratory bootstrap resamples securities, not independent markets; nonidentified survival draws are counted. |
| Boundary decomposition | Hold final event timing/reference/clock/CA fixed, restore matched B0 boundary, then compare MRL. Residual includes timing/reference/clock interactions; unavailable counterfactuals remain NA. |
Source exposure — the53 packets missing originals at E4 seal. Newly captured context does not count as recovery of those original filing bytes. Cases without current observed exposure do not block the downstream demonstration. The exposure universe does not rule out all unobserved earlier disclosures.

| priority | downstream_exposure | packets |
| --- | --- | --- |
| 1 | DIRECT_OR_CONDITIONAL_EXPOSURE_QUANTIFIED | 4 |
| 2 | DIRECT_OR_CONDITIONAL_EXPOSURE_QUANTIFIED | 3 |
| 3 | DIRECT_OR_CONDITIONAL_EXPOSURE_QUANTIFIED | 8 |
| 4 | NO_OBSERVED_OUTCOME_OR_BOUNDARY_EXPOSURE_UNDER_VERSIONED_RULES | 34 |
| 5 | NO_OBSERVED_OUTCOME_OR_BOUNDARY_EXPOSURE_UNDER_VERSIONED_RULES | 4 |
Final correction ledger: 5 changed disclosure records relative to sealed E4; all source roles and before/after fields are preserved in FINAL_CORRECTION_LEDGER.csv. Two new official contextual documents support MAPI/YTL relationships; neither is mislabeled an exact original of the missing packet. The rights deadline is classified by explicit official metadata, without inventing an original document.

Section placement map.

| author_section | table_figure | authoritative_artifact | placement_constraint |
| --- | --- | --- | --- |
| Data/provenance | Table1; Figure1 | FINAL_EVENT_REGISTRY.csv; SOURCE_TO_EVENT_LINEAGE.csv | Selected frame versus outside-frame public records; source status and unresolved membership |
| Failure mechanisms / controls | Table2; Figure2 | QC_FAILURE_MODE_EVIDENCE.csv; outputs/FAILURE_CASE_LEDGER.csv | Observed counterexamples versus source-supported control behavior; correct denominators |
| Experimental cohorts | Table1; Figure3 | BASELINE_VS_FINAL.csv; outputs/COHORT_COMPOSITION.csv | Full-cohort composition is separate from pairing; display crosswalk is explicit |
| Matched and common-support results | Tables3-4; Figure4 | MATCHED_EVENT_COMPARISON.csv; COMMON_SUPPORT_ANALYSIS.csv | Source-linked pairs primary; seven same-record unsourced diagnostics separate |
| Control ablations | Table5; Figure5 | FINAL_QC_ABLATIONS.csv; outputs/ABLATION_MATCHED_PATH_DETAILS.csv | Interacting gate contrasts; actual matched support and zero findings |
| Secondary survival diagnostics | Table6; Figure6 | SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv | Risk sets, censoring, RMST20 and unsupported100 tails; no primary supported recovery horizon |
| Limitations / reporting scope | Claim matrix; scope closeout | REGISTRY_COMPLETENESS_LIMITS.csv; SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv | No independent semantic accuracy, event-population completeness or H4 claim |

Scope-specific closeout.

| question_id | question | status | evidence_and_scope |
| --- | --- | --- | --- |
| 1 | Is the computational experiment reproducible? | COMPLETE | Executed final tests, deterministic repeatability, input/output hash receipts; standalone checksum verification remains authoritative. |
| 2 | Are documented failure mechanisms supported? | COMPLETE_WITH_DOCUMENTED_LIMITATIONS | Source/metadata facts, explicit counterexamples and reproduced measurement algebra; selected cases do not establish population accuracy. |
| 3 | Have technically correctable defects been repaired? | COMPLETE_WITH_DOCUMENTED_LIMITATIONS | E4 repairs retained; rights deadline role corrected; MAPI/YTL contextual source relations implemented; ablation intake and new-root boundary counterfactuals repaired. Unknown source facts stay unresolved. |
| 4 | Are observed downstream consequences reproducible? | COMPLETE | Final paths, 57 reconstructed B0 paths, paired/common-support calculations and actual six ablations. |
| 5 | Are matched and composition effects separated? | COMPLETE_WITH_DOCUMENTED_LIMITATIONS | 18 source-linked pairs; seven same-record unsourced diagnostics separately labeled; additions/removals never used as pairs. |
| 6 | Are survival estimates restricted to support? | COMPLETE_WITH_DOCUMENTED_LIMITATIONS | No final Recovery@100/RMST100 point. Full risk-set counts and shorter RMST20 retained; no prespecified horizon meets the common presentation-support rule. |
| 7 | Are remaining limitations bounded? | COMPLETE_WITH_DOCUMENTED_LIMITATIONS | 53 missing-original packets have exposure classifications; finite scenarios, uncertain membership, source coverage and independent accuracy limits remain explicit. |
| 8 | Can authors construct the limited failure-analysis manuscript? | COMPLETE_WITH_DOCUMENTED_LIMITATIONS | Structured tables, six figures, exact source-to-claim mapping and definitions are delivered. No claim of exhaustive registry validation, human H4, causal effects or population QC accuracy. |
| H4 | Fully human-adjudicated four-market benchmark | NOT_ESTABLISHED | Final human adjudicator fields are unfilled; this stronger objective is separate from failure-analysis completion. |

Evaluation limitations.

| quantity | status | evidence | prohibited_overinterpretation |
| --- | --- | --- | --- |
| Weighted rejected-disclosure totals under working classification scenarios | COMPLETE_WITH_DOCUMENTED_LIMITATIONS | E4_FALSE_EXCLUSION_ESTIMATES.csv; exact176 inclusion probabilities | No event-population expansion or untouched-holdout claim |
| Distinct omitted underlying-event population total | NOT_ESTABLISHED | Unknown event-cluster inclusion probabilities | No registry-completeness percentage |
| Independent classification accuracy | NOT_ESTABLISHED | 48 fresh selected IDs; 0 genuine reference decisions | No synthetic reference, population precision/recall or in-sample-as-held-out claim |
| Fully human-adjudicated H4 | NOT_ESTABLISHED | Preserved human final-adjudicator cells blank | No human-confirmed label for Codex source interpretation |
| Bounded failure-analysis contribution | COMPLETE_WITH_DOCUMENTED_LIMITATIONS | Source cases, executable mechanisms and reproduced matched outcomes | No exhaustive validated four-market benchmark or causal market-effect claim |

Timing provenance: the new MAPI custodian source was published17June2026, after the entry-window end, and retrospectively corroborates8May control-acquisition facts. The8May official metadata timestamp remains the observed filing time, not the publication date of the later source. YTL context was published18June2024 after its28May transaction notice. These are retrospective source-supported repairs; they do not establish point-in-time availability of every factual attribute or live detection accuracy. Source publication, capture, transaction and observed disclosure dates must not be conflated.

Reporting constraints: main membership retains unresolved original groups under a proposed comparability policy; source-linked identity does not certify all event materiality. Strict is a selective two-outcome sensitivity. The original176 rows are development data;48 fresh references and final human adjudicator fields remain blank. No population QC accuracy, causal market reaction, statistical significance, complete registry or public redistribution authorization is established. Seven pre-existing historical manifest mismatches remain disclosed; protected historical bytes are unchanged.
