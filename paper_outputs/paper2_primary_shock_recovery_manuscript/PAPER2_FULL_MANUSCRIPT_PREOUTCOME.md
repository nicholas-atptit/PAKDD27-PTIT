# Post-Event Recovery and Stability Across Four ASEAN Equity Markets: Evidence from Point-in-Time Corporate Shocks

**Full pre-outcome manuscript. Recovery estimation is not authorized and no outcome result is contained in this document.**

## Abstract

Corporate shocks can initiate price deterioration, delayed recovery, and recurrent instability, but those dynamics are interpretable only when events, timing, and missing evidence are defined point in time. We develop a pre-outcome recovery design for 248 large-cap securities across Indonesia, Malaysia, Thailand, and Vietnam over 2021–2026. The registry uses fail-closed disclosure-census rules, a frozen PRIMARY_SHOCK ontology, deterministic event clustering, and permitted daily price histories. A Vietnamese semantic-ingestion failure was identified before outcomes, repaired through a bilingual bridge, and followed by an adversarial event-level audit: 169 of 330 provisional candidates remained canonical events. The audited four-market registry contains 249 primary shocks. Reapplication of the frozen timing, reference-price, overlap, censoring, and price rules yields 232 MAIN technical events, including 156 Vietnam events, and a 60-event strict evidence-sensitivity subset. The methods prespecify resistance as maximum drawdown, deterioration as time to bottom, recovery as right-censored time to regain the pre-event reference price, and stability as post-recovery relapse. No recovery outcome is calculated in this release. Census coverage remains 177/354 cells in Indonesia, 60/258 in Malaysia, 420/504 in Thailand, and 338/372 in Vietnam. Because Indonesia and Malaysia remain below the prespecified per-market 80% minimum floor, recovery estimation is not scientifically authorized. The manuscript therefore reports verified pre-outcome structure and reserves outcome tables without populating artificial zeroes.

**Keywords:** corporate shocks; recovery; maximum drawdown; survival analysis; point-in-time data; ASEAN equity markets; multilingual semantic validation

## 1. Introduction

Corporate disclosures can mark abrupt changes in firm value, financing, operations, or legal status. The post-event path may show immediate resistance, continuing deterioration, eventual recovery, or recovery followed by relapse. Standard event-window averages compress these states into a single response and can obscure timing, censoring, and recurrent shocks [1], [2].

This paper asks how equity prices resist, deteriorate, recover, and remain stable after validated corporate shocks in Indonesia, Malaysia, Thailand, and Vietnam. The analysis is conditional on a trustworthy PIT registry. Paper 1 establishes the reliability, missingness, provenance, and scientific-authorization infrastructure; Paper 2 uses that infrastructure for the distinct empirical purpose of recovery measurement.

The present release is intentionally pre-outcome. It freezes definitions, rebuilds technical cohorts from the audited 249-event parent, and reports structural adequacy and remaining evidence constraints. Recovery remains blocked because Indonesia and Malaysia do not meet the per-market census floor.

![Figure 1. Full Paper 2 research pipeline.](FIG_P2_1_RESEARCH_PIPELINE.png)

## 2. Related Literature

Event-study methods traditionally summarize security responses around dated information releases [1], [2]. Recovery analysis adds a duration dimension: observations that do not regain a reference level within the available series are censored rather than coded as permanent failures. Kaplan–Meier estimation provides a nonparametric survival framework under censoring [6]. Multiple market and sensitivity comparisons, if eventually supported, will use declared families rather than unadjusted discovery searches [7].

The design also draws on annotation-reliability principles [3], [4]. Multilingual semantic processing is treated as a measurement layer that must be validated before price behavior is accessible. Model-assisted reviewers are not described as human adjudicators.

Market-efficiency research motivates careful interpretation of information responses but does not convert an observational event path into a causal or profitable strategy claim [5].

## 3. Research Questions and Conceptual Framework

The study separates four questions. Resistance asks how far prices fall after the effective event session. Deterioration asks how long the path takes to reach its lowest level. Recovery asks whether and when the price regains the pre-event reference. Stability asks whether a recovered price subsequently relapses below that reference.

These are descriptive and associational constructs. The design does not identify causal effects, trading profits, alpha, or arbitrage. Market heterogeneity and event-family comparisons remain conditional on the selected PIT registry and its evidence boundaries.

## 4. Point-in-Time Event Registry and Four-Market Universe

The strict universe contains 248 securities: 59 Indonesian, 43 Malaysian, 84 Thai, and 62 Vietnamese. Each security-year from 2021 through 2026 is retained as a census cell. The audited pre-outcome registry contains 249 canonical primary-shock events, including 169 Vietnam events validated through a bilingual semantic bridge and an adversarial event-level audit.

**Table 1. Four-market universe and census status.**

| Market | PIT securities | Cells | Terminal | Coverage | 80% gap |
| --- | --- | --- | --- | --- | --- |
| Indonesia | 59 | 354 | 177 | 50.0% | 107 |
| Malaysia | 43 | 258 | 60 | 23.3% | 147 |
| Thailand | 84 | 504 | 420 | 83.3% | 0 |
| Vietnam | 62 | 372 | 338 | 90.9% | 0 |
| Overall | 248 | 1488 | 995 | 66.9% | 196 overall-only / 254 joint |

**Table 4. Audited PRIMARY_SHOCK registry by market.**

| Market | Audited primary N |
| --- | --- |
| Indonesia | 14 |
| Malaysia | 2 |
| Thailand | 64 |
| Vietnam | 169 |

![Figure 5. Audited primary-event distribution by market.](FIG_P2_5_PRIMARY_EVENTS_BY_MARKET.png)

## 5. Corporate Shock Ontology

`PRIMARY_SHOCK` is frozen from V7. The ontology includes explicit high-confidence concepts such as formal trading suspension, regulatory sanction, capital reduction, rights offering, material litigation judgment, plant fire or explosion, formal merger or takeover, and major asset transactions. A disclosure does not become primary merely because it uses severe vocabulary.

The MAIN analysis includes every audited frozen-ontology primary that passes technical rules. Event-family stratification is prespecified as Sensitivity 1. `RIGHTS_OFFERING_EXCLUDED` is Sensitivity 2; rights offerings are not removed from MAIN because they are numerous.

## 6. Disclosure Census and Missing-Evidence Policy

Terminality requires complete enumeration for the intended source and period. Unresolved archive access is not a verified zero-event state. Current terminal coverage is 995/1,488 overall, but the operational gate requires the ceiling-based 80% floor in every market as well as overall. Indonesia needs 107 additional terminal cells and Malaysia 147; the joint per-market gap is 254. The distinct overall-only gap is 196.

**Table 2. Acquisition and terminal-cell coverage by market.**

| Market | Cells | Terminal | Coverage | 80% gap |
| --- | --- | --- | --- | --- |
| Indonesia | 354 | 177 | 50.0% | 107 |
| Malaysia | 258 | 60 | 23.3% | 147 |
| Thailand | 504 | 420 | 83.3% | 0 |
| Vietnam | 372 | 338 | 90.9% | 0 |
| Overall | 1488 | 995 | 66.9% | 196 overall-only / 254 joint |

![Figure 2. Census coverage by market.](FIG_P2_2_CENSUS_COVERAGE.png)

## 7. Multilingual Semantic Classification and Vietnam Bridge Validation

Vietnam archive enumeration expanded at A3, but the initial semantic adapter failed to preserve or use critical Vietnamese category/body inputs. A3.1 established that the resulting zero-primary count was not scientifically interpretable. A3.2 introduced a bilingual bridge that mapped Vietnamese evidence to the unchanged V7 ontology without price or outcome data.

A3.2 identified 330 provisional candidates. They were not accepted as final events. A3.2b tested frozen-rule provenance, evidence sufficiency, focal subject, realization state, clustering, and two blind challenge roles.

**Table 3. Semantic classification and audit history.**

| Stage | Vietnam disclosures | Primary interpretation | Finding |
| --- | --- | --- | --- |
| A3 | 16143 | Not interpretable | Critical Vietnamese category/body evidence was not processed correctly |
| A3.1 | 16143 | Not interpretable | Zero-primary output failed semantic-integrity gate |
| A3.2 | 16143 | 330 provisional candidates | Bilingual bridge; frozen V7 ontology; no outcomes |
| A3.2b | 330 | 169 audited events | 155 unresolved; 6 merged; 169 confirmed |

![Figure 4. Vietnam bilingual semantic-validation pipeline.](FIG_P2_4_VIETNAM_BRIDGE_VALIDATION.png)

## 8. Event Canonicalization and Adversarial Validation

Of 330 provisional Vietnam primary candidates identified by the repaired semantic bridge, 169 remained canonical primary-shock events after subject, event-state, clustering, and adversarial evidence review. Subject failures numbered 149; planned, historical, proposal, or unlinked-update failures numbered 15; Role D raised 159 challenges; 155 cases remained unresolved and failed closed; six records were merged into documented event clusters.

**Table 5. Vietnam A3.2b adversarial-audit waterfall.**

| Disposition | N |
| --- | --- |
| Provisional A3.2 candidates | 330 |
| Subject-audit failures | 149 |
| Event-state failures | 15 |
| Role-D challenges | 159 |
| Unresolved fail-closed | 155 |
| Merged dispositions | 6 |
| Audit-confirmed canonical events | 169 |

The audited 169-event distribution differs from the provisional distribution. `RIGHTS_OFFERING` accounts for 95 events (56.21%), not 239/330 as in the provisional set.

**Table 6. Audited Vietnam event-family distribution.**

| V7 event family | N | Share |
| --- | --- | --- |
| CAPITAL_REDUCTION | 7 | 0.04142011834319527 |
| FORMAL_MERGER_OR_TAKEOVER | 15 | 0.08875739644970414 |
| FORMAL_TRADING_SUSPENSION | 11 | 0.0650887573964497 |
| MAJOR_ASSET_SALE_OR_ACQUISITION | 7 | 0.04142011834319527 |
| MATERIAL_LITIGATION_JUDGMENT | 2 | 0.011834319526627219 |
| PLANT_FIRE_OR_EXPLOSION | 5 | 0.029585798816568046 |
| REGULATORY_SANCTION_OR_PENALTY | 27 | 0.15976331360946747 |
| RIGHTS_OFFERING | 95 | 0.5621301775147929 |

![Figure 3. Event-registry attrition and semantic audit waterfall.](FIG_P2_3_SEMANTIC_AUDIT_WATERFALL.png)

![Figure 6. Audited Vietnam event-family distribution.](FIG_P2_6_EVENT_FAMILY_DISTRIBUTION.png)

## 9. Price Data, Event Timing, and Reference-Price Construction

Daily prices come from the frozen permitted four-market panel and the documented SCB overlay. Effective sessions use market-specific close times: same-session assignment at or before close, next-session assignment after close, next-valid-session assignment on non-session dates, and conservative next-session assignment for date-only timestamps.

For event $i$, let $s_i$ be the effective session and $P_{i,t}$ the permitted adjusted analysis close. The reference is the last valid close strictly before the event:

$$P_i^0 = P_{i,t_i^0}, \qquad t_i^0 = \max\{t < s_i : P_{i,t}\text{ is valid}\}.$$

MAIN permits a reference within five observed sessions; STRICT requires one. No interpolation, forward filling, future backfill, or synthetic corporate-action factor is allowed. A3.2c finds 156/169 Vietnam events price, reference, and follow-up ready; thirteen events for ITA, ROS, FLC, and DPM lack a permitted series.

## 10. Overlapping Shocks and Censoring Design

Primary events are ordered chronologically within security. If another validated primary occurs before the analysis horizon, the original event is right-censored at the next effective primary session. This prevents later price behavior from being attributed to the earlier shock after contamination.

The policy does not guarantee independent censoring. Recurrent shocks may correlate with issuer risk, making next-shock censoring informative. Prespecified sensitivities are isolated-shock-only, event-family-stratified, and an all-shocks dependence-aware analysis if final support permits.

## 11. Recovery Measurement Framework

### 11.1 Resistance

For horizon $H \in \{20,40,60,100\}$, resistance is summarized by maximum drawdown from the reference:

$$\operatorname{MDD}_i(H)=\min_{1\leq h\leq H_i^*}\left(\frac{P_{i,s_i+h}}{P_i^0}-1\right),$$

where $H_i^*$ is truncated by the next shock, end of series, or prespecified horizon. More negative values indicate less resistance.

### 11.2 Deterioration

Time to bottom is

$$T_i^{\min}=\arg\min_{1\leq h\leq H_i^*} P_{i,s_i+h}.$$

Ties use the first observed minimum. Short follow-up remains visible and is not coded as an outcome failure.

### 11.3 Recovery

Recovery time is the first observed session on which price regains the reference:

$$T_i^R=\inf\{h\geq1:P_{i,s_i+h}\geq P_i^0\}.$$

If recovery is not observed before the earliest censoring boundary, the event is right-censored. `Recovery@20/40/60/100` is estimated only among events with compatible risk-set support. Kaplan–Meier curves and restricted mean recovery time through 100 sessions (`RMST100`) are reserved until authorization [6].

### 11.4 Stability and Relapse

An event becomes relapse-eligible only after observed recovery. Relapse is the first subsequent valid session below the reference within the retained follow-up window. Events that never recover are not placed in the relapse denominator. Stability therefore concerns persistence after recovery, not merely crossing the threshold once.

## 12. Technical Cohort Construction

A3.2c rebuilds ordering, next-primary relationships, overlap, censoring plans, effective sessions, price-series eligibility, references, follow-up, and corporate-action checks from the audited parent. MAIN requires an audited primary, valid PIT event and security, deterministic session, permitted price, valid reference, at least one post-event observation, and an available censor plan. Cell terminality is a global authorization condition, not a row-level existence requirement.

The rebuilt MAIN cohort contains 232 events: Indonesia 13, Malaysia 2, Thailand 61, and Vietnam 156. The strict evidence-sensitivity subset contains 60: 3, 1, 4, and 52 respectively. The previous 76/8 values are retired stale diagnostics; their legacy portions are independently reproduced inside the new rebuild.

**Table 7. Technical cohort construction after A3.2c.**

| Market | Audited primary | MAIN technical | STRICT evidence |
| --- | --- | --- | --- |
| Indonesia | 14 | 13 | 3 |
| Malaysia | 2 | 2 | 1 |
| Thailand | 64 | 61 | 4 |
| Vietnam | 169 | 156 | 52 |

![Figure 7. Technical eligibility waterfall after A3.2c.](FIG_P2_7_TECHNICAL_ELIGIBILITY_WATERFALL.png)

## 13. Pre-Outcome Structural Adequacy

### 13.1 Verified pre-outcome findings

Structural adequacy is descriptive and does not impose an arbitrary total $N\geq100$ rule. It records market-specific counts, unique securities and issuers, market entropy, issuer concentration, event-family concentration, year composition, follow-up, and warnings. Post-outcome risk sets and recovery counts remain unavailable.

**Table 8. Pre-outcome structural sample adequacy.**

| Metric | Scope | Value | Detail |
| --- | --- | --- | --- |
| TOTAL_USABLE_EVENT_N | ALL | 232 |  |
| EVENT_N | Indonesia | 13 |  |
| UNIQUE_SECURITIES | Indonesia | 9 |  |
| UNIQUE_ISSUERS | Indonesia | 9 |  |
| EVENT_N | Malaysia | 2 |  |
| UNIQUE_SECURITIES | Malaysia | 1 |  |
| UNIQUE_ISSUERS | Malaysia | 1 |  |
| EVENT_N | Thailand | 61 |  |
| UNIQUE_SECURITIES | Thailand | 21 |  |
| UNIQUE_ISSUERS | Thailand | 21 |  |
| EVENT_N | Vietnam | 156 |  |
| UNIQUE_SECURITIES | Vietnam | 28 |  |
| UNIQUE_ISSUERS | Vietnam | 28 |  |
| ISSUER_HHI | ALL | 0.04488703923900119 |  |
| LARGEST_ISSUER_SHARE | ALL | 0.10775862068965517 |  |
| NORMALIZED_MARKET_ENTROPY | ALL | 0.5919141181032667 |  |
| EVENT_RULE_DISTRIBUTION | ALL | {"CAPITAL_ACTION": 14, "CAPITAL_REDUCTION": 7, "CREDIT_EVENT": 4, "CYBER_TECHNICAL": 1, "DEFAULT_DISTRESS": 5, "FORMAL_MERGER_OR_TAKEOVER": 15, "FORMAL_TRADING_SUSPENSION": 1, "LEGAL_LITIGATION": 9, "MAJOR_ASSET_SALE_OR_ACQUISITION": 6, "MATERIAL_LITIGATION_JUDGMENT": 1, "M_AND_A": 20, "PLANT_FIRE_OR_EXPLOSION": 5, "REGULATORY": 3, "REGULATORY_SANCTION_OR_PENALTY": 26, "RESTRUCTURING": 1, "RIGHTS_OFFERING": 95, "SUSPENSION_LISTING": 19} |  |
| YEAR_DISTRIBUTION | ALL | {"2021": 48, "2022": 37, "2023": 27, "2024": 91, "2025": 22, "2026": 7} |  |
| FOLLOWUP_MIN | ALL | 14 |  |
| FOLLOWUP_MEDIAN | ALL | 583.0 |  |
| FOLLOWUP_LT_20 | ALL | 3 |  |
| PRICE_REFERENCE_WARNINGS | ALL | 10 |  |

The adequacy framework has four distinct tiers. First, **pre-outcome structural adequacy** reports usable event N, market-specific N, unique securities and issuers, concentration, normalized market entropy, issuer HHI, event-rule and year distributions, follow-up, and price/reference warnings. Second, **descriptive recovery readiness** requires the census gate, Vietnam presence, final registry, final event ordering, final cohort freeze, and zero leakage. Third, **post-outcome inference adequacy** will assess horizon-specific risk sets, recoveries, censoring, and uncertainty only after authorized outcomes exist. Fourth, **model-specific adequacy** will evaluate Cox and AFT support separately; neither model is authorized merely because MAIN has a large total N.

### 13.2 Outcome results — reserved

All empirical recovery cells remain `[RESULT PENDING — RECOVERY NOT AUTHORIZED]`. No blank cell in this manuscript represents an observed zero, non-recovery, or absence of relapse.

## 14. Planned Recovery Analyses

When and only when recovery is authorized, the analysis will report event-level MDD and time to bottom, Recovery@20/40/60/100, overall and supported market-specific Kaplan–Meier curves, RMST100, and relapse summaries. The inferential unit, censoring state, risk set, and uncertainty interval will accompany every estimate.

**Table 9. Resistance and deterioration.**

| Outcome table | Status | Authorization |
| --- | --- | --- |
| Resistance and deterioration | NOT YET COMPUTED | P2_RECOVERY_RESTART_ALLOWED = FALSE |

**Table 10. Recovery@20/40/60/100.**

| Outcome table | Status | Authorization |
| --- | --- | --- |
| Recovery at horizons | NOT YET COMPUTED | P2_RECOVERY_RESTART_ALLOWED = FALSE |

**Table 11. Kaplan–Meier and RMST.**

| Outcome table | Status | Authorization |
| --- | --- | --- |
| Kaplan–Meier and RMST | NOT YET COMPUTED | P2_RECOVERY_RESTART_ALLOWED = FALSE |

**Table 12. Stability and relapse.**

| Outcome table | Status | Authorization |
| --- | --- | --- |
| Stability and relapse | NOT YET COMPUTED | P2_RECOVERY_RESTART_ALLOWED = FALSE |

## 15. Planned Sensitivity and Robustness Analyses

Prespecified analyses include event-family strata, `RIGHTS_OFFERING_EXCLUDED`, isolated shocks, alternative supported horizons, strict evidence sensitivity, and all-shocks dependence-aware analysis if support permits. Multiplicity correction will follow declared families [7]. Selection cannot change in response to observed recovery outcomes.

**Table 13. Market heterogeneity.**

| Outcome table | Status | Authorization |
| --- | --- | --- |
| Market heterogeneity | NOT YET COMPUTED | P2_RECOVERY_RESTART_ALLOWED = FALSE |

**Table 14. Sensitivity analyses.**

| Outcome table | Status | Authorization |
| --- | --- | --- |
| Sensitivity analyses | NOT YET COMPUTED | P2_RECOVERY_RESTART_ALLOWED = FALSE |

## 16. Current Readiness and Remaining Evidence Constraints

The final registry, ordering, censor plan, MAIN cohort, and STRICT cohort are rebuilt and hash-linked to the audited A3.2b parent. Nevertheless, descriptive recovery readiness remains false because the census gate is unmet. Indonesia is 177/354 and Malaysia 60/258; their gaps are 107 and 147 cells.

All outcome slots are therefore marked `[RESULT PENDING — RECOVERY NOT AUTHORIZED]`. A missing outcome is not represented as zero, and no likely direction is inferred.

## 17. Discussion of Research Design

The design prioritizes a stable event definition over nominal sample expansion. Vietnam demonstrates why: archive acquisition alone did not solve semantic integrity, and a broad bilingual mapping produced a provisional distribution dominated by rights offerings. Event-level adversarial review changed the accepted count and family composition before prices were used.

The framework also separates valid observed events from universe completeness. A primary in a nonterminal cell may be technically usable, while the global registry remains scientifically unauthorized because unobserved events could alter selection. This is why 232 mechanically usable observations do not license outcome estimation.

## 18. Limitations

Archive coverage remains incomplete and non-random, particularly in Malaysia and Indonesia. Thirteen audited Vietnam events lack permitted price histories. Event-family concentration remains material: rights offerings form 56.21% of audited Vietnam events. Multilingual auditing is model-assisted rather than human adjudication. Next-shock censoring may be informative, and model-specific adequacy cannot be judged before recovery and censoring counts exist.

The study is observational and pre-outcome. It makes no causal, profitability, alpha, or prospective trading claim.

## 19. Conclusion

The pre-outcome design establishes a 249-event audited registry and a 232-event technical MAIN cohort across four mandatory markets. Vietnam contributes 169 audited events and 156 technically usable events after a documented semantic-repair and adversarial-audit sequence. These are structural findings, not recovery results.

Recovery estimation remains gated by the disclosure census. Until Indonesia and Malaysia meet the prespecified evidence floor and the authorization gate becomes true, outcome tables and figures remain reserved rather than populated with artificial zeroes.

## References

1. Campbell, J. Y., Lo, A. W., and MacKinlay, A. C. The Econometrics of Financial Markets. Princeton University Press.
2. Kothari, S. P., and Warner, J. B. Econometrics of Event Studies. Handbook of Corporate Finance.
3. Fleiss, J. L. (1971). Measuring nominal scale agreement among many raters. Psychological Bulletin, 76(5).
4. McEnery, T., and Hardie, A. Corpus Linguistics: Method, Theory and Practice.
5. Fama, E. F. (1991). Efficient capital markets: II. Journal of Finance, 46(5).
6. Kaplan, E. L., and Meier, P. (1958). Nonparametric estimation from incomplete observations. Journal of the American Statistical Association, 53.
7. Benjamini, Y., and Hochberg, Y. (1995). Controlling the false discovery rate. Journal of the Royal Statistical Society: Series B, 57(1).

## Supplement and Appendices

### Appendix A. Current verified artifacts

The A3.2b registry, adjudication, and manifest establish semantic lineage. A3.2c contains the full 249-row technical audit, event ordering, next-shock censor plan, 232-row MAIN cohort, 60-row STRICT cohort, Vietnam price audit, event-family distribution, structural adequacy table, readiness gates, and two-run replay control.

### Appendix B. Reserved outcomes

- KM curves: `[RESULT PENDING — RECOVERY NOT AUTHORIZED]`
- RMST comparison: `[RESULT PENDING — RECOVERY NOT AUTHORIZED]`
- Recovery@horizon: `[RESULT PENDING — RECOVERY NOT AUTHORIZED]`
- MDD distributions: `[RESULT PENDING — RECOVERY NOT AUTHORIZED]`
- Relapse profiles: `[RESULT PENDING — RECOVERY NOT AUTHORIZED]`
