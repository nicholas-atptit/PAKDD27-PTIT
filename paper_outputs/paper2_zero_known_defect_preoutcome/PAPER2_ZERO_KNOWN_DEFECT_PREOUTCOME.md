# Measuring Post-Shock Price Paths Across Four ASEAN Equity Markets: A Point-in-Time Pre-Outcome Protocol and Measurement Audit

**Pre-outcome manuscript. Recovery estimation is not authorized.**

**Keywords:** corporate shocks; point-in-time data; ASEAN equity markets; event-time measurement; right censoring; recovery time; restricted mean survival time; multilingual validation

## Abstract

Corporate disclosures can initiate price paths whose depth, speed, recovery, and persistence are not summarized by a short event-window return. We develop a four-stage Resistance-Deterioration-Recovery-Stability framework for corporate shocks in four mandatory ASEAN equity markets and report its measurement-validity and execution-readiness evidence before any recovery outcome is authorized. The point-in-time design covers 248 securities and 1,488 security-year census cells in Indonesia, Malaysia, Thailand, and Vietnam. Disclosures are classified fail-closed under a frozen primary-shock ontology, ordered within security, linked to deterministic effective sessions and strictly pre-event reference prices, and assigned provisional next-shock censor boundaries. A multilingual integrity failure made an initial Vietnam zero-primary output uninterpretable; repairing source-field and language interoperability without changing the ontology produced 330 provisional disclosure candidates, of which independent adversarial adjudication retained 169 canonical primary events. The current pre-outcome audited registry contains 249 events. Frozen technical rules yield a current MAIN cohort of 232 events, including 156 Vietnam events, and a current STRICT evidence-sensitivity cohort of 60. Census coverage is 995/1,488 cells overall, but Indonesia is 177/354 and Malaysia 60/258. The joint per-market gap to the prespecified 80% floor is 254 cells. Consequently, the registry, ordering, censor plans, and cohorts are not the future final analysis sample; recovery authorization remains false and no empirical loss, time-to-bottom, recovery, Kaplan-Meier, RMST, relapse, Cox, or AFT result is generated. The contribution at this stage is a reproducible pre-outcome measurement and estimand architecture with explicit evidence limits.

## 1. Introduction

Corporate disclosures arrive as dated pieces of information, but their economic interpretation often unfolds as a path. A trading suspension may interrupt price discovery before trading resumes. A regulatory penalty may be understood immediately or may reveal wider operational weakness over subsequent sessions. A rights offering can combine financing information with a mechanical change in the quoted ex-rights price. A merger announcement can be followed by revisions, conditions, competing bids, or cancellation. A plant accident can create an immediate discontinuity and a longer process of production restoration. For each case, a narrow event-window return answers only one question: how the observed price changed in a selected interval around the disclosure. It does not separately identify how far the retained path fell relative to its pre-event anchor, when the lowest observation occurred, whether the anchor was regained, or whether that regained level persisted.

Paper 2 treats those dimensions as distinct descriptive objects. Resistance describes the worst retained reference-relative loss after an effective event session. Deterioration records the valid post-event session of the first observed bottom. Recovery is a first-passage process in which the price regains or exceeds the pre-event reference. Stability begins only after observed recovery and asks whether the price subsequently breaches a prespecified fraction of the same reference. The separation matters because two events can have the same short-window return and very different paths. One can fall sharply and recover quickly; another can decline gradually; a third can cross the reference once and relapse. Collapsing these paths into one return can hide scientifically relevant differences.

The path perspective also makes missingness and contamination central rather than peripheral. If prices end before a horizon, the unobserved future cannot be coded as failure. If a second validated primary shock occurs, later observations cannot be attributed without qualification to the first shock. If a security is suspended, nonexistent sessions cannot be fabricated. If a corporate action changes the price scale, a mechanical discontinuity cannot be interpreted automatically as economic deterioration. These conditions motivate time-to-event methods, explicit right censoring, event-order reconstruction, and a separate price-integrity layer (Kaplan and Meier, 1958; Cox, 1972; Andersen and Gill, 1982; Royston and Parmar, 2011).

The design is point-in-time because the event universe itself can otherwise leak future information. A current-constituent sample observed backward can omit failed, delisted, or replaced securities and can distort apparent price dynamics (Brown et al., 1992; Shumway, 1997). The present universe instead retains 248 securities represented in reconstructed membership histories across Indonesia, Malaysia, Thailand, and Vietnam. Each security-year from 2021 through 2026 is a census cell. A cell is terminal only when the permitted acquisition process supports complete enumeration for its defined source-period scope. An unresolved archive is not a verified no-event cell. This distinction prevents data absence from being converted into event absence.

Multilingual evidence adds another measurement problem. A frozen English concept rule applied to Vietnamese source fields can return a deterministic answer while failing to measure the intended construct. That failure occurred in the upstream workflow: the initial Vietnam result contained no accepted primary shock, but the source-to-semantic bridge had not preserved and interpreted the relevant Vietnamese category and body fields. The zero therefore could not be interpreted as evidence of no qualifying events. The repair did not broaden the ontology. It restored source fields, added deterministic Vietnamese-to-existing-concept mappings, created an independent normalization path, and subjected provisional candidates to adversarial event-level validation. This sequence is a measurement-validation result, not evidence about recovery.

The current evidence supports structural findings. The audited registry contains 249 current primary events, of which 169 are in Vietnam. Applying frozen timing, price, reference, follow-up, overlap, and evidence rules yields 232 current MAIN technical events and 60 current STRICT evidence-sensitivity events. These totals establish that a technically usable four-market path dataset can be constructed. They do not establish balanced four-market inference: Malaysia contributes two current MAIN events, Vietnam contributes 156, and rights offerings alone account for 95 events. Structural presence and inferential adequacy are therefore kept separate.

The manuscript is intentionally pre-outcome. Indonesia and Malaysia remain below the required per-market census floor, the overall census is also below 80%, and additional evidence can change the registry, event order, next-shock map, and both cohorts. The future final sample sizes are unknown. No empirical recovery path is calculated or previewed. This withholding is not an incomplete presentation of an already executed study; it is the scientific consequence of a prespecified authorization rule.

The contribution has four parts. First, the paper formalizes a replicable four-stage path framework that distinguishes reference-relative loss from conventional peak-to-trough drawdown. Second, it integrates point-in-time event enumeration, multilingual semantic validation, recurrent-shock ordering, and right censoring into one pre-outcome protocol. Third, it reports the current audited registry, technical cohorts, concentration, and evidence blockers as legitimate pre-outcome results. Fourth, it supplies a future final-census rebuild contract so that no current order or censor plan is reused after the event universe changes. The paper makes no causal, profitability, alpha, trading-strategy, or market-efficiency conclusion from the current structural evidence.

## 2. Related Literature

### 2.1 Event studies, information arrival, and path measurement

Event-study methods provide the natural starting point for studying how security prices respond to information. Their central discipline is temporal alignment: the event, estimation window, expected-return model, and test window must be defined before interpreting abnormal returns (Brown and Warner, 1985; MacKinlay, 1997; Kothari and Warner, 2007; Campbell et al., 1997). Daily-return event studies are powerful for localized responses, but their conventional estimand is not a full post-event trajectory. A cumulative return over a chosen interval combines the depth and timing of movements inside that interval and can change with the endpoints. Paper 2 does not reject that estimand. It asks a different set of questions about the observed path relative to a strictly pre-event anchor.

Information-based interpretations require restraint. Market prices aggregate information under institutional frictions, heterogeneous beliefs, and changing uncertainty, but an observed post-disclosure path does not by itself identify the disclosure's causal effect (Fama, 1991). Serial dependence, reversal, momentum, and changing volatility can coexist with event-related adjustment and can influence the same observed path (Lo and MacKinlay, 1988; De Bondt and Thaler, 1985; Jegadeesh and Titman, 1993; Lehmann, 1990). International evidence further shows that price dynamics vary across markets and periods (Rouwenhorst, 1998, 1999; Asness et al., 2013). For that reason, the framework uses descriptive and associational language: prices observed following an audited event, conditional on the retained registry and censoring policy.

Short-window and path estimands can be complementary. A conventional event study can quantify a localized return response against a benchmark. The Resistance-Deterioration-Recovery-Stability sequence can then describe the shape and duration of the retained observed adjustment without relabeling the path as a causal treatment effect. The latter requires an explicit reference, a session index, censor rules, and a clear meaning for each crossing. It also requires distinguishing a reference-relative loss from peak-to-trough drawdown. In this paper, the worst loss is the minimum price relative to the fixed pre-event reference. A price can rise after the event and then fall while remaining above that reference; the conventional peak-to-trough drawdown can be negative even though the paper's reference-relative loss is nonnegative. The two quantities answer different questions.

### 2.2 Underreaction, overreaction, and post-event drift

Research on momentum, reversal, and delayed price adjustment motivates attention to trajectories beyond the announcement session. Long-horizon reversal has been interpreted as evidence consistent with overreaction in some settings, while medium-horizon momentum and post-event drift motivate underreaction or gradual information diffusion interpretations (De Bondt and Thaler, 1985; Jegadeesh and Titman, 1993; Rouwenhorst, 1998). These literatures do not imply that every corporate shock should recover or that every continuation is underreaction. They show why endpoint choice matters and why a path can contain both initial and subsequent phases.

Emerging-market evidence reinforces the need for market-specific support. Emerging equity volatility, risk exposure, institutional structure, liquidity, and information environments vary over time and across countries (Harvey, 1995; Bekaert and Harvey, 1997; Auer, 2016). Southeast Asian markets are economically connected but not interchangeable. Evidence of regional integration does not eliminate national segmentation, regulatory differences, trading arrangements, or issuer composition (Click and Plummer, 2005; Wongbangpo and Sharma, 2002). Findings on predictability, volatility, or momentum in Indonesia or Vietnam provide context, not a license to pool sparse market strata without checking risk sets (Nartea et al., 2011; Pham and Kim, 2017; Sharma et al., 2019; Vo and Truong, 2018).

Paper 2 therefore avoids a universal adjustment story. Resistance may reflect immediate repricing, thin trading, price limits, or a mechanical corporate-action scale change. Deterioration can be fast or gradual. Recovery can be absent within the observed window without implying permanent impairment. Relapse can reflect renewed information, market-wide movement, or recurrence of firm-specific risk. The eventual analysis will report the observable estimands first and reserve explanatory models for covariates that are point-in-time, prespecified, and adequately supported.

### 2.3 Survival analysis, censoring, and recurrent shocks

Recovery is naturally expressed as a first-passage time. Kaplan-Meier estimation permits right-censored durations to contribute to the risk set until their censor times rather than treating every censored path as a nonrecovery (Kaplan and Meier, 1958). In this application, the survival state is not issuer survival. It is the state of remaining not yet recovered relative to the event-specific reference. An observed recovery is the event transition. This language must be explicit because conventional survival terminology can otherwise be misread in a finance setting.

The Cox proportional-hazards model can relate a transition rate to covariates without specifying a baseline hazard, but its interpretation and validity depend on proportionality, event support, covariate design, and dependence structure (Cox, 1972). Repeated events from the same security and recurrent corporate shocks violate a naive independent-record picture. Counting-process formulations and clustered inference provide relevant methodological guidance, but they do not erase dependence or guarantee sufficient information (Andersen and Gill, 1982). Competing-risk methods also remind the analyst that another process can change the interpretation of the event of interest (Fine and Gray, 1999). Here, a later primary shock is treated primarily as an attribution boundary rather than as a competing recovery type.

Censoring at a subsequent shock is scientifically defensible because later prices are contaminated for attribution to the earlier event. It may nevertheless be informative. Issuers with repeated shocks can have different latent risk from issuers with isolated shocks. Paper 2 therefore does not assert independent censoring. The main plan uses next-shock censoring, the mandatory sensitivity restricts to isolated shocks, and a dependence-aware all-shocks model is conditional on support. The future report must show how many paths are censored by recurrence, by end of series, and by each horizon.

Restricted mean survival time offers an interpretable summary when proportional hazards are doubtful. It integrates the not-yet-recovered survival curve through a chosen restriction time (Royston and Parmar, 2011). In this setting, a larger RMST means more accumulated time not yet recovered and thus slower recovery. That direction is the opposite of a naive reading in which a larger number sounds more stable. The paper fixes the interpretation before outcomes and permits `tau=100` only if the future risk set supports it.

Dependent data also affect uncertainty. Security-level clustering, repeated events, overlapping market dates, and common shocks can invalidate independent-observation intervals. Block bootstrap methods preserve selected forms of temporal dependence, but block length and resampling unit must match the estimand (Kunsch, 1989; Politis and Romano, 1994; Hall et al., 1995). The protocol does not force one resampling method across every future table. Each inferential object must declare its unit and dependence treatment.

### 2.4 Corporate-event families and price integrity

Corporate shocks are heterogeneous in both economic content and price mechanics. Rights offerings can reveal financing needs and adverse-selection concerns, while the ex-rights price also reflects the separation of subscription rights from the quoted share (Eckbo and Masulis, 1992). A return series that is merely labeled adjusted may not represent shareholder total return under every rights structure. Capital reductions, splits, reverse splits, and stock dividends can change scale. Mergers can involve cash, shares, ticker succession, or delisting. Suspensions can produce stale prices and discontinuous observation times. Operational accidents can generate direct loss, regulatory response, and changing information over time (Andrade et al., 2001; Capelle-Blancard and Laguna, 2010).

The current permitted panel documents adjusted Yahoo prices for Indonesia, Malaysia, and Thailand and vendor-normalized VCI closes for Vietnam. International vendor data still require careful identity, adjustment, and delisting checks (Ince and Porter, 2006; Shumway, 1997). The paper does not infer that every mechanical issue is solved because a Boolean field is true. Instead, it records the source semantics and keeps the rights-offering-excluded sensitivity mandatory. This is especially important because rights offerings account for more than half of the audited Vietnam registry.

### 2.5 Multilingual financial text and annotation integrity

Financial language is domain-specific. Terms that appear negative in general language can have technical meanings, while formulaic disclosures can contain a material event in a title, category, body, or attachment. Dictionary choice and context affect classification (Loughran and McDonald, 2011). Media content can be associated with market behavior, but a language model or lexicon remains a measurement instrument, not an independent source of event truth (Tetlock, 2007). Corpus construction, language coverage, and source-field preservation are therefore part of validity, not mere preprocessing (McEnery and Hardie, 2012).

Agreement statistics are useful only when the units, labels, and raters are defined. Nominal agreement can quantify consistency, but it cannot rescue a task in which the evidence fields needed for judgment were absent (Fleiss, 1971; Artstein and Poesio, 2008). The Vietnam workflow first diagnosed the source-to-semantic integrity failure, then restored the missing language bridge, and only afterward evaluated event candidates. Independent challenge roles examined focal subject, realized event state, evidence sufficiency, and clustering. Unresolved cases failed closed. The output is an audited registry whose limitations remain visible.

### 2.6 Point-in-time data, multiplicity, and the research gap

Point-in-time sampling protects against learning from future membership and survivor status. Survivorship bias can create misleading return patterns, and omitted delisting outcomes can alter measured performance (Brown et al., 1992; Shumway, 1997). In a corporate-event study, incomplete disclosure enumeration creates a related problem: an unseen intervening event can change which shock is next and therefore change the censor boundary. Census completeness is not only a sample-size concern; it is part of the estimand's event-order definition.

Multiplicity must also be tied to actual hypothesis families. False-discovery-rate procedures are valuable when many related tests are performed, with dependence requiring explicit consideration (Benjamini and Hochberg, 1995; Benjamini and Yekutieli, 2001). They should not be applied mechanically to descriptive counts, every horizon estimate, every model coefficient, and every sensitivity as if all numbers belonged to one family. Data-snooping concerns instead require the planned comparisons, model selection, and reporting hierarchy to be declared before outcomes (White, 2000). Paper 2 prespecifies logical families but will instantiate them only after the supported analyses are known.

The gap addressed here is therefore integrative rather than a claim that recovery has never been studied. Existing event-study, survival, recurrent-event, corporate-finance, emerging-market, and multilingual-measurement literatures each solve parts of the problem. This paper combines them in a four-market point-in-time workflow where event identity, event order, technical eligibility, and authorization are auditable before outcomes. It distinguishes structural readiness from empirical recovery and refuses to optimize the sample or method after observing a result.

## 3. Research Questions and Conceptual Framework

The framework asks four sequential questions. RQ1, Resistance: among valid observations retained after a primary shock, what is the maximum loss relative to the pre-event reference at each supported horizon? RQ2, Deterioration: at which valid post-event session does the first tied minimum occur? RQ3, Recovery: whether and when does the price first regain or exceed the reference before censoring? RQ4, Stability: among events that recover, whether and when does a subsequent observation fall below a prespecified fraction of the reference?

![Figure 1. Four-stage framework and authorization firewall.](figures/FIG_P2_01_FRAMEWORK.png)

The questions are nested by eligibility, not by a claim of deterministic economic stages. Every technically retained event contributes a potential loss and bottom path. Recovery is observed only if the first-passage condition is met before censoring. Relapse is defined only among recovered paths. The framework therefore prevents unrecovered events from entering a stability denominator and prevents missing follow-up from becoming a negative outcome.

The current manuscript stops before the outcome layer. It reports the registry and technical structure needed to answer the questions later. The future analysis will remain descriptive before it becomes comparative. Market and event-family comparisons will require adequate risk sets and uncertainty. No market ranking is prespecified as a headline result.

| Dimension | Manuscript term | Exact current definition |
| --- | --- | --- |
| Resistance | Maximum reference-relative loss | Minimum valid post-event return relative to the strictly pre-event reference; not peak-to-trough MDD |
| Deterioration | Time to first bottom | One-based valid post-event session of the first tied minimum within the retained window |
| Recovery | First-passage time | First one-based valid post-event session with price at or above the reference |
| Stability | Post-recovery relapse | First single-session strict breach below 95% of reference within 20 valid sessions after recovery |

### 3.1 Estimand map and interpretation boundaries

Each research question has a distinct population and denominator. Resistance and deterioration are defined for authorized technical events with at least one valid retained post-event observation. Recovery uses the same starting population but contributes an observed transition only when the threshold is crossed before censoring. Stability narrows the population to events with observed recovery and adequate post-recovery observation. A market comparison narrows it again to supported market-specific risk sets. These changes are part of the estimand, not missing footnotes.

The framework also separates event-time and calendar-time interpretations. Event timing is determined on an exchange-session calendar, reference staleness is counted on that calendar, and next-shock distance uses that calendar. Outcome positions, however, index valid observed analysis prices. A suspension can therefore lengthen calendar elapsed time without adding an outcome observation. The future report must label the valid-observation clock and may add a separately specified calendar-duration sensitivity, but it cannot alternate between clocks within one estimand.

No component identifies a counterfactual price path without the disclosure. `MRL` is not an abnormal return, $T_i^R$ is not a causal duration, and a relapse does not prove renewed harm from the original event. Market-wide news, issuer fundamentals, liquidity, and subsequent information continue to affect prices. The wording "following the event" describes temporal order. It does not assert that the event alone produced the path.

The design is falsifiable at the implementation level. A reference on or after the event fails parity. A zero-based first-passage output fails parity. A next-shock observation included in the earlier attributable path fails parity. An unrecovered event with a relapse value fails parity. A pooled family table that mixes category and concept levels fails parity. These conditions are tested or audited before any numerical outcome can be accepted.

## 4. Point-in-Time Universe and Disclosure Census

The mandatory market scope is Indonesia, Malaysia, Thailand, and Vietnam. The PIT universe contains 59 Indonesian, 43 Malaysian, 84 Thai, and 62 Vietnamese securities, for 248 securities overall. The census unit is a security-year cell from 2021 through 2026, giving 1,488 cells. A terminal cell supports complete enumeration under its defined source and period. A nonterminal cell can contain observed disclosures, but it does not establish that every qualifying disclosure was found.

| Market | PIT securities | Security-year cells | Terminal cells | Coverage | Per-market 80% gap |
| --- | --- | --- | --- | --- | --- |
| Indonesia | 59 | 354 | 177 | 50.0% | 107 |
| Malaysia | 43 | 258 | 60 | 23.3% | 147 |
| Thailand | 84 | 504 | 420 | 83.3% | 0 |
| Vietnam | 62 | 372 | 338 | 90.9% | 0 |
| Overall | 248 | 1488 | 995 | 66.9% | 254 joint; 196 overall-only |

Current terminal coverage is 995/1,488, or 66.9%. The operational floor requires at least 80% overall and at least 80% in every market, with integer targets rounded upward. Thailand and Vietnam currently exceed the market floor. Indonesia needs 107 additional terminal cells and Malaysia needs 147. The joint per-market gap is therefore 254. The overall-only arithmetic gap is 196, but closing only that overall gap would not satisfy the market-level conjunction.

![Figure 2. Current disclosure-census coverage by market.](figures/FIG_P2_02_CENSUS_COVERAGE.png)

The 80% floor is an authorization minimum, not an instruction to stop acquisition at 80%. Evidence acquisition continues toward the maximum legitimately achievable coverage. Paid archives, access controls, unavailable historical interfaces, and issuer or exchange responses remain external constraints. None of those states is converted into a no-event observation.

## 5. Frozen Corporate-Shock Ontology

The primary analysis is restricted to `PRIMARY_SHOCK` under the frozen V7 ontology. Qualifying concepts include bankruptcy or insolvency, payment default, formal trading suspension, material operational shutdown, formal merger or takeover, regulatory sanction or penalty, material litigation judgment, major asset transaction, rights offering, capital reduction, credit-rating action, material cyber breach, and major contract gain or termination when the frozen evidence conditions are met. Routine reports, ordinary dividends, routine meetings, ordinary appointments, administrative listing notices, generic forms, corrections, and nonindependent update-chain records do not become primary merely because their language sounds severe.

The ontology is price-free. A large subsequent price move cannot promote an event. Lower classes are not promoted to increase sample size. Ambiguous evidence fails closed. These constraints protect the event definition from outcome-driven selection.

Legacy Indonesia, Malaysia, and Thailand records retain upstream registry category labels, whereas the audited Vietnam branch records V7 semantic concepts. Those two label systems are not silently pooled. The main manuscript reports the Vietnam concept distribution at one defined level and treats legacy labels only within their original branch until a documentary one-to-one crosswalk exists.

## 6. Multilingual Event Measurement

Vietnam archive acquisition produced a large disclosure population, but the initial semantic handoff did not preserve and interpret the category and body fields required by the frozen classifier. The resulting all-not-assessable pattern and zero accepted primaries were technically reproducible but scientifically uninterpretable. The defect was a mismatch between the source evidence and the measurement interface, not evidence that Vietnam lacked corporate shocks.

The repair preserved the ontology and changed only language interoperability. Vietnamese expressions were mapped to existing V7 concepts under recorded minimum-evidence and negative-context rules. An independent normalization path produced a second semantic representation. Both paths called the same frozen classifier. Concept matches were treated as evidence inputs rather than automatic labels. Price, return, recovery, drawdown, relapse, and future-market fields were forbidden.

The repaired process produced 330 provisional disclosure candidates. A candidate remained a disclosure-level object until subject, event-state, evidence, cluster, and challenge review established one canonical event. This distinction is essential: 330 is not an event count, and the diagnostic flags applied to those candidates are not mutually exclusive attrition stages.

## 7. Adversarial Validation and Canonicalization

The adversarial audit evaluated whether each candidate concerned the focal listed issuer, represented a realized rather than proposed or historical event, met evidence sufficiency, belonged to an existing cluster, and survived two independent challenge roles. A subject flag, an event-state flag, and a challenge could occur on the same candidate. They therefore cannot be subtracted sequentially from 330.

**Panel A reports overlapping diagnostics.**

| Panel A diagnostic | N | Unit/status |
| --- | --- | --- |
| Provisional disclosure candidates | 330 | Population |
| Subject-audit flags | 149 | Overlapping diagnostic |
| Event-state flags | 15 | Overlapping diagnostic |
| Role-D challenges | 159 | Overlapping diagnostic |

*Note: Diagnostic flags may overlap and therefore do not sum to the provisional candidate total.*

**Panel B reports the mutually exclusive adjudication.**

| Panel B mutually exclusive disposition | N |
| --- | --- |
| Audit-confirmed canonical primary event | 169 |
| Audit-unresolved / fail-closed disclosure candidate | 155 |
| Disclosure candidate merged into another canonical event | 6 |
| Total provisional disclosure candidates | 330 |

The exclusive identity is exact: 169 audit-confirmed canonical events plus 155 unresolved fail-closed candidates plus six candidates merged into another canonical event equals 330 provisional candidates. Only this exclusive panel is suitable for a waterfall or stacked disposition display.

![Figure 3. Vietnam overlapping diagnostics and mutually exclusive adjudication.](figures/FIG_P2_03_VIETNAM_VALIDATION.png)

The audit does not claim human gold-standard annotation. It is a deterministic, model-assisted, evidence-recorded validation process with known language and source limits. Its scientific role is to prevent a broken zero-primary output and unreviewed broad bridge output from entering the price study.

## 8. Current Audited Event Registry

The current pre-outcome audited registry contains 249 canonical primary-shock events: 14 in Indonesia, two in Malaysia, 64 in Thailand, and 169 in Vietnam. The registry is current because the disclosure census is still incomplete. Additional legitimate evidence can add, merge, or reclassify events under the frozen process.

| Market | Audited primary | Current MAIN | Current STRICT |
| --- | --- | --- | --- |
| Indonesia | 14 | 13 | 3 |
| Malaysia | 2 | 2 | 1 |
| Thailand | 64 | 61 | 4 |
| Vietnam | 169 | 156 | 52 |
| Overall | 249 | 232 | 60 |

The Vietnam concept distribution is dominated by rights offerings. Ninety-five of 169 audited Vietnam events are `RIGHTS_OFFERING`, a share of 56.213%. Regulatory sanctions contribute 27, formal mergers or takeovers 15, formal suspensions 11, capital reductions seven, major asset transactions seven, plant fires or explosions five, and material litigation judgments two.

| V7 semantic concept | N | Share of 169 |
| --- | --- | --- |
| RIGHTS_OFFERING | 95 | 56.21% |
| REGULATORY_SANCTION_OR_PENALTY | 27 | 15.98% |
| FORMAL_MERGER_OR_TAKEOVER | 15 | 8.88% |
| FORMAL_TRADING_SUSPENSION | 11 | 6.51% |
| CAPITAL_REDUCTION | 7 | 4.14% |
| MAJOR_ASSET_SALE_OR_ACQUISITION | 7 | 4.14% |
| PLANT_FIRE_OR_EXPLOSION | 5 | 2.96% |
| MATERIAL_LITIGATION_JUDGMENT | 2 | 1.18% |

![Figure 5. Audit-confirmed Vietnam event families at the V7 concept level.](figures/FIG_P2_05_VIETNAM_EVENT_FAMILIES.png)

This composition is a measurement result. It does not imply that rights offerings have larger or smaller recovery effects. The concentration does, however, require prespecified family sensitivity so that a pooled result is not mistaken for broad event-family support.

## 9. Price Data and Corporate-Action Integrity

The permitted four-market panel contains daily analysis closes for securities that pass source, coverage, and price-quality controls. Indonesia, Malaysia, and Thailand primarily use documented adjusted Yahoo prices. Vietnam uses vendor-normalized VCI prices checked against permitted comparators, stable price ratios, coverage anchors, and large-jump diagnostics. A documented SCB overlay supplies one permitted Thai series. No price series is fabricated or interpolated to rescue an event.

The technical path uses observed valid rows only. Suspended sessions are not synthesized. Delisted or unavailable histories fail closed when no permitted series exists. Provider splices and nearby corporate-action flags remain visible. Seventeen audited events are currently excluded because the permitted series is unavailable; reference and follow-up are consequently unavailable as downstream facts rather than independent initial causes.

Price adjustment is not treated as a universal semantic guarantee. Yahoo adjusted closes are documented as split- and distribution-adjusted. The Vietnam source is described as corporate-action normalized rather than shareholder total return. For a rights offering, the market value of detached rights and subscription terms may not be represented by a price-only normalization. A mechanical ex-rights change could therefore resemble deterioration or delay a reference-price crossing. The future analysis retains all audited frozen-ontology primaries in MAIN but must report the rights-offering-excluded and family-stratified sensitivities.

Merger and takeover events require security-succession checks. Formal suspensions require observed-session indexing and explicit end-of-series censoring. Capital reductions, splits, reverse splits, and stock dividends require verified scale continuity. Delisting requires a defensible terminal-price policy. These checks concern price interpretation; they do not change the event ontology.

## 10. Effective Event Timing

Each disclosure maps to a market-local effective trading session under a deterministic rule. Exact timestamps at or before the configured market close on a valid session map to that session. After-close timestamps map to the next valid session. Weekend and holiday timestamps map to the next valid session. Date-only disclosures map strictly after the stated date because the clock time is unknown and exposure on that date cannot be assumed.

The configured time zones and close constants are `Asia/Jakarta` at 16:00, `Asia/Kuala_Lumpur` at 17:00, `Asia/Bangkok` at 16:30, and `Asia/Ho_Chi_Minh` at 15:00. The calendars are reconstructed from the frozen permitted price panel. The current code and A2 policy agree. Live exchange-hours refresh was unavailable in this build, so those constants remain locally policy-verified rather than represented as independently current exchange verification.

The event session itself is excluded from all first-passage and bottom-session counts. The first valid observed analysis close strictly after the effective session is `h=1`. Same-day publication therefore affects which session is designated effective, but it does not allow the event-session close to count as a post-event recovery.

## 11. Reference-Price Construction

For event $i$ with effective session $s_i$, the reference date is the latest permitted observation strictly before that session:

$$t_i^0 = \max\{t < s_i : P_{i,t}\text{ is a valid permitted analysis close}\}.$$

The reference price is

$$P_i^0 = P_{i,t_i^0}.$$

MAIN permits a reference no more than five market sessions stale. STRICT permits no more than one market session stale. Staleness is counted on the market calendar rather than between adjacent observed rows for one security. This distinction matters when a security has missing or suspended sessions. No interpolation, forward fill, future backfill, or price-based reference choice is permitted.

All 232 current MAIN events with a valid price series have a one-session-stale reference under the corrected calendar count. The implementation correction therefore removes a latent mismatch without changing the current cohort totals.

## 12. Recurrent Shocks, Event Order, and Censoring

Audited primary events are ordered within security by effective session and deterministic event identifier. For event $i$, the current next-primary map identifies the earliest later audited primary for the same security. That later session is an attribution boundary: price information on or after the new shock cannot be interpreted unconditionally as continuation of the earlier shock.

Let $A_i$ be the last valid observed session supported by the price series, $N_i$ the next-shock boundary when present, and $H$ the analysis horizon. The retained censor boundary is

$$C_i(H) = \min\{A_i, N_i, H\},$$

with the path supplied to outcome primitives stopping before a next-shock observation is attributed to the earlier event. If recovery has not occurred earlier, the record is right-censored at the applicable boundary. A short history remains informative through its observed duration.

The map is provisional. Additional census evidence can reveal an earlier event between the current event and its current successor. That discovery changes ordering, overlap, and censoring for existing rows. After genuine census completion, the pipeline must rebuild every relationship from the new audited registry. No current censor plan can enter outcome estimation merely because its hash is internally consistent with the current registry.

Next-shock censoring may be informative because recurrent shocks can be associated with issuer risk. The paper therefore avoids an independence claim. The mandatory isolated-shock sensitivity removes paths with a later primary inside the horizon. A dependence-aware all-shocks analysis is optional and will be run only when repeated-event support is adequate.

## 13. Resistance: Maximum Reference-Relative Loss

For valid retained post-event observations $h=1,\ldots,C_i(H)$, define the reference-relative path

$$L_i(h) = \frac{P_i(h)}{P_i^0} - 1.$$

Resistance at horizon $H$ is summarized by the maximum reference-relative loss

$$MRL_i(H) = \min_{1 \le h \le C_i(H)} L_i(h).$$

More negative values indicate a deeper loss relative to the pre-event anchor. The quantity is not conventional peak-to-trough maximum drawdown. A conventional drawdown compares a price with a prior running peak, whereas `MRL` keeps $P_i^0$ fixed. The function name `max_drawdown` remains in the code for compatibility, but the manuscript term follows the implemented formula.

Horizons 20, 40, 60, and 100 refer to valid observed post-event sessions and are shortened by earlier censor boundaries. A full retained-path value can be reported where its administrative boundary is explicit. No empirical `MRL` distribution is generated in this release.

## 14. Deterioration: Time to First Bottom

The first bottom session is

$$T_i^{\min}(H) = \min\operatorname*{arg\,min}_{1 \le h \le C_i(H)} L_i(h).$$

The inner minimum identifies the lowest reference-relative observation; the outer minimum selects the first tied session. Because $P_i^0$ is positive and fixed, minimizing $L_i(h)$ is equivalent to minimizing the raw analysis close within the same retained path. The implementation returns the one-based valid post-event session, observed bottom price, and `MRL` value.

Deterioration is a descriptive timing object, not proof that the event caused a decline. When the first post-event observation is the minimum, $T_i^{\min}=1$. Missing and suspended sessions do not appear as artificial prices. The interpretation must state that time is counted in valid observed analysis sessions.

## 15. Recovery as a First-Passage Estimand

Recovery occurs at the first valid post-event session whose analysis close equals or exceeds the reference:

$$T_i^R = \inf\{h \ge 1 : P_i(h) \ge P_i^0\}.$$

Equality counts. A strict greater-than rule is not used. If the crossing occurs before the retained censor boundary, define $\delta_i=1$ and $Y_i=T_i^R$. Otherwise define $\delta_i=0$ and $Y_i=C_i$. Thus

$$Y_i = \min(T_i^R, C_i), \qquad \delta_i = I(T_i^R \le C_i).$$

The event session cannot count. Missing observations are not filled, and a period with no valid price does not create a recovery or nonrecovery. `Recovery@20`, `Recovery@40`, `Recovery@60`, and `Recovery@100` will be reported only with their compatible risk sets, censor counts, and uncertainty. Alternative thresholds 95% and 97.5% are sensitivity estimands rather than replacements chosen after observing results.

The Kaplan-Meier function estimates the probability that a path remains not yet recovered:

$$\widehat S_R(t) = \prod_{u \le t}\left(1 - \frac{d_u}{n_u}\right),$$

where $d_u$ is the number of observed recoveries at valid-session time $u$ and $n_u$ is the risk set immediately before that time. Censored observations leave the risk set without becoming recoveries. The state is financial first-passage status, not company survival.

## 16. Restricted Mean Time Not Yet Recovered

For a supported restriction time $\tau$, restricted mean time not yet recovered is

$$RMST(\tau) = \int_0^{\tau} S_R(t)\,dt.$$

The planned primary restriction is $\tau=100$ valid observed sessions if the future risk set supports estimation through that point. A larger value means more accumulated time in the not-yet-recovered state and therefore slower recovery. It is not evidence of stronger stability. The paper will report the restriction time, risk support, estimate, and interval together.

RMST can complement recovery probabilities because it summarizes the full curve through a fixed horizon without requiring proportional hazards. It does not remove censoring assumptions. Informative recurrence and administrative endings remain part of interpretation.

## 17. Stability and Relapse

Only an event with observed recovery is relapse eligible. If recovery occurs at $T_i^R$, the main relapse indicator is

$$R_i = I\left[\exists h \in \{T_i^R+1,\ldots,T_i^R+20\}: P_i(h) < 0.95P_i^0\right].$$

The recovery session is excluded from the relapse search. A single valid observed session strictly below 95% triggers the main relapse definition; equality does not. Sensitivity windows are 10, 20, and 40 valid sessions, and sensitivity thresholds are 90%, 95%, and 97.5%. The path remains subject to next-shock and administrative censoring.

An unrecovered event has no relapse indicator and does not enter the denominator. A recovered event with insufficient post-recovery follow-up is censored for time-to-relapse and cannot automatically be called stable. Future tables must show the number recovered, the number relapse-eligible, post-recovery follow-up, and censoring.

## 18. Current MAIN and STRICT Technical Cohorts

MAIN requires an audited canonical primary event, valid PIT identity, deterministic effective session, permitted price series, reference within five market sessions, at least one valid post-event observation, an available current censor plan, and corporate-action handling permitted by the frozen price policy. Cell terminality is not a row-level event-existence requirement, but the global census gate remains mandatory before outcomes.

STRICT is a predefined evidence-sensitivity subset. It additionally requires terminal cell status, no overlapping primary within 100 sessions, `READY` price quality, reference staleness no more than one session, and the stricter semantic confirmation. It is not described as better data in the abstract. It is a narrower policy lens and does not replace MAIN based on result favorability.

The independent reconstruction yields 232 current MAIN events and 60 current STRICT events. MAIN contains 13 Indonesian, two Malaysian, 61 Thai, and 156 Vietnamese events. STRICT contains three, one, four, and 52. These are current pre-outcome cohorts, not future final cohorts.

### 18.1 Row-level eligibility and global authorization

Row-level eligibility and global authorization answer different questions. Row-level eligibility asks whether one observed event can support a technically interpretable price path under the current evidence. A canonical event in a nonterminal cell can satisfy that question because an authoritative disclosure is not made nonexistent by an incomplete search of the rest of the year. Requiring terminality for MAIN would discard known valid events and make cell search status a property of event existence.

Global authorization asks whether the event universe is sufficiently enumerated to freeze the analysis registry and its derived order. This question cannot be answered one row at a time. Missing events elsewhere in the same security history can change the next-primary map, and uneven market coverage can change the composition of the pooled registry. The four-market census floor therefore remains a mandatory global gate even though terminality is not a MAIN row predicate. STRICT retains terminality as an evidence-sensitivity restriction, which makes the policy contrast observable without conflating it with the primary sample.

This separation avoids two opposite errors. The first would treat every observed event in a nonterminal cell as invalid, reducing the technical sample for a reason unrelated to that event's evidence. The second would treat 232 currently usable paths as authorization to estimate outcomes despite an unstable event universe. MAIN solves the first problem; the global gate prevents the second. Both conditions must be reported together.

![Figure 4. Current audited registry, MAIN, and STRICT by market.](figures/FIG_P2_04_COHORTS_BY_MARKET.png)

Seventeen audited events fail current technical eligibility: one Indonesian WSKT event; two INTUCH and one GULF event in Thailand; and 13 Vietnam events across FLC, ITA, ROS, and DPM. Their common primary blocker is absence of a permitted price series. Reference and follow-up failures are downstream consequences, and corporate-action validity is not assessable without a series.

| market | ticker | primary_blocker | N |
| --- | --- | --- | --- |
| Indonesia | WSKT | PERMITTED_PRICE_SERIES_UNAVAILABLE | 1 |
| Thailand | GULF | PERMITTED_PRICE_SERIES_UNAVAILABLE | 1 |
| Thailand | INTUCH | PERMITTED_PRICE_SERIES_UNAVAILABLE | 2 |
| Vietnam | DPM | PERMITTED_PRICE_SERIES_UNAVAILABLE | 1 |
| Vietnam | FLC | PERMITTED_PRICE_SERIES_UNAVAILABLE | 5 |
| Vietnam | ITA | PERMITTED_PRICE_SERIES_UNAVAILABLE | 4 |
| Vietnam | ROS | PERMITTED_PRICE_SERIES_UNAVAILABLE | 3 |

## 19. Structural Adequacy and Concentration

The current MAIN cohort has observations in all four markets, but its distribution is highly uneven. Vietnam contributes 67.2% of current MAIN; Malaysia contributes 0.9%. The market HHI is 0.524487 and normalized market entropy is 0.591914. The issuer HHI is 0.044887. These measures describe concentration and do not define a universal adequacy threshold.

![Figure 6. Market shares in the current MAIN cohort.](figures/FIG_P2_06_MARKET_IMBALANCE.png)

| Metric | Analytical unit | Value | Interpretation boundary |
| --- | --- | --- | --- |
| Current MAIN events | Event | 232 | Four markets; not a claim of balanced support |
| Unique securities | Security | 59 | Current MAIN |
| Unique issuers | Issuer | 59 | Current MAIN |
| Market HHI | Market share | 0.524487 | Higher values indicate more concentration |
| Normalized market entropy | Market share | 0.591914 | 1 would be equal market shares |
| Issuer HHI | Issuer share | 0.044887 | Repeated events by issuer retained |
| Largest issuer share | Issuer share | 10.78% | Current MAIN |
| Audited Vietnam rights offerings | Canonical event | 95 | 56.21% of audited Vietnam events |
| MAIN rights offerings | Canonical technical event | 95 | 40.95% of overall current MAIN; 60.90% of Vietnam MAIN |

Rights offerings remain the largest family. All 95 audited Vietnam rights offerings currently pass MAIN, so rights offerings are 40.948% of overall MAIN and 60.9% of Vietnam MAIN. The current MAIN year distribution is 2021: 48, 2022: 37, 2023: 27, 2024: 91, 2025: 22, 2026: 7. Minimum valid follow-up is 14 sessions and median follow-up is 583.0 sessions, but those summaries do not substitute for horizon-specific future risk sets.

Adequacy is assessed in four tiers. Tier 1 is pre-outcome structural adequacy: events, markets, securities, issuers, concentration, follow-up, and warning composition. Tier 2 is recovery execution readiness: final census, registry, ordering, censor plan, cohort hashes, price integrity, and zero leakage. Tier 3 is post-outcome inferential adequacy: recoveries, censoring, risk sets, and interval precision by planned contrast. Tier 4 is model-specific adequacy for Cox, AFT, recurrent-event, or other conditional models. A total `N >= 100` is not a universal approval rule.

## 20. Prespecified Sensitivity Analyses

The primary analysis will retain all audited frozen-ontology events in the authorized MAIN cohort. Sensitivity S1 excludes `RIGHTS_OFFERING`. Sensitivity S2 stratifies by event family where the taxonomy level and sample support are defensible. Because no frozen one-to-one crosswalk maps every legacy registry category to a V7 semantic concept, pooled four-market family inference will not be created by an ad hoc post-outcome grouping.

The isolated-shock-only sensitivity removes events with a later primary inside the horizon. STRICT evaluates the predefined evidence restrictions. Alternative recovery thresholds are 95%, 97.5%, and 100%. Alternative relapse windows and thresholds follow the frozen sets. Market-relative recovery is conditional on point-in-time safe benchmark data and a separately frozen formula. Equal-event, equal-security, and one-event-per-security weighting can be reported only if their inferential units and selection rules are declared before execution.

Sensitivity results will not be mined to replace MAIN. A sensitivity can show that an estimate changes under a specified evidence or composition restriction; it cannot retroactively change which sample is called primary.

## 21. Planned Conditional Models and Multiplicity

Cox proportional-hazards and accelerated failure-time models are conditional, not guaranteed outputs. Cox requires enough observed recoveries, stable covariate support, proportional-hazards diagnostics, and dependence treatment. Ex-ante covariates can include market, event category, PIT-safe sign or materiality, pre-event volatility, liquidity, market state, and size. Post-event loss, bottom timing, and recovery information cannot appear in an ex-ante model. A separately labeled post-event associational analysis is possible only with adequate support and cannot be described causally.

AFT modeling requires adequate observed transitions, distributional checks, convergence, and stable uncertainty. Candidate distributions such as Weibull or log-normal are compared under a prespecified diagnostic rule. Unsupported models are reported `NOT RUN`, not forced.

Multiplicity families will be declared by scientific question. Possible families are market contrasts, supported event-family contrasts, horizon contrasts, and coefficients within a retained model. Descriptive registry counts and point estimates do not automatically enter a hypothesis-testing family. BH adjustment is used only when its dependence conditions are defensible; a dependence-robust alternative or a narrower family is used otherwise (Benjamini and Hochberg, 1995; Benjamini and Yekutieli, 2001).

### 21.1 Post-authorization analysis sequence

Once authorization is true, execution will proceed in a fixed order. First, the event-level path builder will enforce the shared future final registry hash, construct effective-session and reference-price joins, truncate each path before the next-shock boundary observation, and record the administrative reason and duration. Second, event-level primitives will calculate `MRL`, first-bottom position, recovery first passage, and relapse eligibility. Third, validation will check one-based indices, threshold equality, censor precedence, tied minima, missing-session handling, and absence of outcome values for ineligible rows.

Only a validated event-level panel can be aggregated. The first aggregate report will be descriptive: counts, risk sets, recovery events, censoring, medians where identifiable, Kaplan-Meier curves, RMST where supported, and relapse denominators. Sensitivity panels will be generated from frozen membership flags rather than from filters chosen after looking at estimates. Every table will retain the analytical unit and denominator.

Inference follows description. Supported market or family comparisons will declare their testing family and dependence unit. Model-specific input tables will then be constructed from point-in-time covariates without post-event leakage. Diagnostics can veto a model but cannot alter event inclusion. This ordering prevents a successful Cox or AFT fit from becoming the criterion by which the sample is retrospectively defined.

The sequence ends with a new outcome-release manifest, not with silent insertion into this package. Outcome artifacts will have their own hashes, execution environment, risk-set audit, citation updates, table and figure checks, and claim-strength review. The current pre-outcome release remains immutable evidence of what was specified before those outcomes existed.

Reproducibility also requires replaying scientific decisions, not only reproducing file bytes. A byte-identical table can still carry an incorrect label or denominator. The future release must therefore verify both deterministic artifact hashes and semantic invariants: one event per registry identifier, one declared unit per table, a strictly pre-event reference, no use of the next-shock boundary price for the earlier event, a null relapse state for unrecovered paths, and exact agreement between equations and executable functions. These invariant checks are part of the analysis, not optional presentation QA.

## 22. Verified Pre-Outcome Findings

The pre-outcome findings concern measurement and structure. The PIT universe contains 248 securities and 1,488 security-year cells. Current terminal coverage is 995 cells. The multilingual bridge established that the initial Vietnam zero-primary output was uninterpretable, not a valid absence finding. The repaired process identified 330 provisional disclosure candidates. Exclusive adjudication retained 169 canonical primary events, failed 155 unresolved cases closed, and merged six candidates.

The current audited registry contains 249 primary events across four markets. The current MAIN technical cohort contains 232, and current STRICT contains 60. Seventeen events are technically excluded because no permitted price series exists. Vietnam contributes 156 current MAIN events. Rights offerings contribute 95 audited and 95 current MAIN events. Market and family concentration are material.

These are empirical structural results because they are reconstructed from row-level evidence and technical predicates. They are not recovery results. No statement about the direction, speed, or market ranking of recovery follows from them.

## 23. Current Readiness and Authorization

| Gate or state | Current status | Evidence |
| --- | --- | --- |
| Four-market census floor | FAIL | Indonesia 50.0%; Malaysia 23.3%; overall 66.9% |
| Current audited registry | AVAILABLE | 249 current audited primary events; not final |
| Current technical cohorts | AVAILABLE | MAIN 232; STRICT 60; not final |
| Final registry/order/censor plan | NOT YET FROZEN | Must be rebuilt after genuine census completion |
| Recovery authorization | FALSE | Global census and final-lineage conjunction not satisfied |
| Empirical recovery outcomes | 0 GENERATED | All outcome cells remain reserved |

The authorization conjunction is false. Indonesia, Malaysia, and the overall census fail the 80% requirement. Future evidence can change the event universe, so the current event order and censor plans are provisional. The future final registry, MAIN, and STRICT sizes are unknown.

| Analysis | Status | Prespecified scope |
| --- | --- | --- |
| Resistance | NOT YET COMPUTED - RECOVERY NOT AUTHORIZED | MAIN; horizons 20/40/60/100/full where supported |
| Deterioration | NOT YET COMPUTED - RECOVERY NOT AUTHORIZED | First-bottom session and reference-relative loss |
| Recovery | NOT YET COMPUTED - RECOVERY NOT AUTHORIZED | Recovery@20/40/60/100 and full first passage |
| Kaplan-Meier / RMST | NOT YET COMPUTED - RECOVERY NOT AUTHORIZED | Not-yet-recovered survival state; RMST through tau=100 if support permits |
| Stability / relapse | NOT YET COMPUTED - RECOVERY NOT AUTHORIZED | Recovered events only |
| Market and family heterogeneity | NOT YET COMPUTED - RECOVERY NOT AUTHORIZED | Only strata with adequate risk sets |
| Cox / AFT | CONDITIONAL - NOT RUN | Run only if model-specific support and diagnostics pass |

Every reserved cell states `NOT YET COMPUTED - RECOVERY NOT AUTHORIZED`. A zero would be misleading because it could be read as an observed estimate. `N/A` would also be ambiguous because the analyses are planned but gated. The explicit status preserves the distinction between unavailable, unsupported, and observed-zero results.

## 24. Discussion

The current release shows that constructing a post-shock recovery study is not equivalent to applying a formula to a list of announcements. The scientific object depends on the event registry, event order, language measurement, trading-session convention, reference price, price semantics, and censor boundaries. Any one of those layers can change the meaning of a recovery time. By auditing them before outcomes, the study reduces the opportunity to adjust methods in response to an attractive result.

The Vietnam sequence is the clearest example. A deterministic pipeline initially produced no accepted primary event, which could have been reported superficially as a market fact. The semantic-integrity audit instead showed that the measurement interface had not carried the Vietnamese evidence required by the frozen ontology. The repair preserved the scientific definition while restoring language interoperability. It then subjected 330 broad candidates to event-level challenge. The accepted count of 169 was not obtained by selecting a target sample size. It was the residue of explicit focal-subject, realized-state, evidence, and clustering rules. This is a stronger measurement story than either the zero or the unreviewed 330, but it remains model-assisted and evidence-limited.

The distinction between a disclosure candidate and a canonical event also changes how audit counts should be communicated. Subject flags, event-state flags, and adversarial challenges answer different diagnostic questions and can overlap. Presenting them as sequential losses makes the arithmetic appear impossible and exaggerates the impression of a deterministic funnel. The exclusive 169/155/6 adjudication is the correct population accounting. Retaining both panels lets readers see where concerns arose without confusing diagnostics with dispositions.

The path framework separates questions that a cumulative return can conflate. Maximum reference-relative loss records depth relative to the pre-event anchor; it does not search for a prior post-event peak and therefore should not be called conventional maximum drawdown. Time to first bottom adds a deterioration-speed dimension. First-passage recovery records a threshold crossing. Relapse then asks whether the crossing persists. These measures can disagree in informative ways. A path with a deep loss and fast recovery differs from a shallow but prolonged path, even if both recover within 100 sessions.

Censoring is equally substantive. End-of-series censoring preserves what is observed without declaring an unobserved failure. Next-shock censoring protects attribution after recurrent shocks. Yet recurrence can be informative: issuers with repeated shocks may be systematically different. The design therefore treats censoring as an assumption-bearing choice. The isolated-shock sensitivity tests a cleaner but selected subset. A dependence-aware all-shocks analysis can retain more events but requires enough repeated observations and a defensible variance model. Neither specification is automatically superior.

Point-in-time census status affects more than representativeness. A newly discovered primary event can sit between two currently ordered events for the same security. It then changes the next-shock boundary of the earlier event and can alter its available path. The incomplete Indonesia and Malaysia censuses therefore create event-order uncertainty in addition to missing-event uncertainty. This is why current technical usability is insufficient for outcome authorization. The final-census rebuild contract makes the dependency explicit.

The market composition also limits interpretation. A total of 232 current MAIN events can look substantial, but Malaysia contributes only two and Vietnam 156. A pooled estimate would be heavily influenced by Vietnam, and a four-market comparison would have very different precision by market. The normalized entropy and market HHI quantify that imbalance without inventing an arbitrary minimum. Future reporting must show market-specific risk sets and uncertainty. Structural presence is not adequate four-market inference.

Event-family composition adds a second imbalance. Rights offerings form 56.2% of audited Vietnam events, 60.9% of Vietnam MAIN, and 40.9% of overall current MAIN. This concentration can dominate a pooled path. It also creates a special price-integrity risk because a quoted ex-rights price can change mechanically when rights detach. The frozen MAIN definition retains these valid ontology events, but the rights-offering-excluded sensitivity is not optional decoration. It is necessary to show whether pooled conclusions depend on a family with distinctive financing and price mechanics.

MAIN and STRICT serve different purposes. MAIN represents the primary audited technical path under the frozen policy. STRICT imposes tighter semantic, cell, overlap, price-quality, and reference restrictions. Calling STRICT better would hide the tradeoff: it may reduce some measurement concerns while increasing selection and sparsity. Its Malaysia count is one. The proper interpretation is evidence sensitivity, not an independent powered replication. Directional similarity can be described only after estimates exist, and inferential confirmation requires its own support.

The four-stage framework also disciplines model ambition. A Cox model is not automatically informative because the total event count exceeds a threshold. The number of observed recoveries, risk-set composition, repeated issuers, covariate support, and proportionality determine whether it is estimable. AFT models have separate distributional and convergence demands. The plan therefore permits `NOT RUN`. Scientific completeness does not require every named model to produce a coefficient.

Withholding outcomes is consequential. It prevents the reader from learning whether the eventual results will be favorable, null, or heterogeneous. It also prevents the methods from being tuned to those results. The current release can still make substantive contributions: it identifies the measurement failure, documents the audited registry, corrects the estimand terminology, quantifies concentration, and establishes the exact conditions for future execution. A pre-outcome paper is valuable when it makes later flexibility observable and when its structural results are genuinely evidence-backed.

The design does not imply that every unresolved external limitation must disappear before any study is possible. It requires that the limitation be represented at the correct layer. Archive gaps block the census gate. Missing prices exclude specific events. Vendor-normalized rights-offering prices create an interpretation limitation and mandatory sensitivity. Unverified live exchange schedules require a refresh before execution. Bibliographic metadata without live DOI resolution are labeled locally verified. Treating each limitation explicitly is more defensible than collapsing them into a generic quality score.

Ultimately, the paper's scientific claim is modest but useful. It provides an auditable way to move from multilingual corporate disclosures to censored post-event path estimands across heterogeneous markets, while showing precisely why the current evidence does not yet authorize those estimands. The future empirical contribution will stand or fall on the same frozen definitions and on the support available after the final census, not on whether a positive narrative can be constructed.

## 25. Limitations

First, disclosure-census coverage is incomplete. Indonesia has 177 terminal cells out of 354 and Malaysia 60 out of 258; overall coverage is 995/1,488. Missingness is not plausibly random because archive access, source design, issuer history, and year vary. The consequence is uncertainty about unobserved events and about event order. The mitigation is not imputation. It is continued legitimate acquisition, explicit unresolved states, and a full rebuild after the future final census.

Second, the future final sample is unknown. The current 249-event registry and 232/60 cohorts are reproducible current states, but additional evidence can add events, merge records, or change censor boundaries. Reporting them as final would create false certainty. The mitigation is the rebuild contract and null future-final counts in the provenance layer.

Third, market support is severely imbalanced. Malaysia contributes two current MAIN events and one current STRICT event, whereas Vietnam contributes 156 and 52. A pooled estimate cannot be read as equal four-market evidence. The mitigation is explicit market shares, concentration measures, market-specific risk sets, and conditional contrasts rather than a forced omnibus narrative.

Fourth, rights offerings dominate the Vietnam branch. They account for 95/169 audited Vietnam events and 95/156 Vietnam MAIN events. The consequence is event-family concentration and sensitivity to ex-rights price mechanics. The mitigation is to retain the frozen ontology in MAIN while requiring rights-offering-excluded and family-stratified analyses before interpreting pooled recovery.

Fifth, 17 audited events lack a permitted price series. These include WSKT, GULF, INTUCH, FLC, ITA, ROS, and DPM records. Their references, follow-up, and corporate-action validity cannot be established from absent series. The mitigation is fail-closed exclusion and event-level blocker reporting, not interpolation or synthetic histories.

Sixth, corporate-action price semantics are not uniform. Yahoo adjusted prices are documented for three markets, whereas Vietnam relies on vendor-normalized closes that are not independently shown to equal shareholder total return for every rights offering. Merger succession, capital reductions, suspensions, and delistings create additional risks. The mitigation is source-specific interpretation, action audits, exclusion where continuity is unresolved, and mandatory family sensitivities.

Seventh, next-shock censoring may be informative. Recurrent shocks can signal issuer fragility, so censored paths can differ systematically from isolated paths. The mitigation is to avoid an independence assertion, report censor reasons, retain the isolated-shock sensitivity, and use dependence-aware methods only when supported. No sensitivity can prove that informative censoring is absent.

Eighth, multilingual validation is model-assisted rather than a human gold standard. The bridge and adversarial roles are deterministic and evidence-recorded, but they can share conceptual blind spots. The ontology also recognizes a bounded set of explicit concepts and can fail closed on events described indirectly. The mitigation is preserved evidence spans, dual paths, negative controls, unresolved status, and future targeted human review where resources permit.

Ninth, event timing uses frozen market-local close constants and session calendars. The code-to-policy mapping is verified locally, but a live exchange-schedule refresh was unavailable in this build. Trading phases, special sessions, and historical rule changes can matter. The mitigation is a pre-execution schedule refresh that does not consult price outcomes and a versioned timing audit.

Tenth, the reference and horizon clocks count valid observed analysis sessions. Suspended sessions are not synthesized, so elapsed valid-session time is not the same as calendar time or every scheduled exchange session. This choice matches the executable price path but must accompany every estimate. A calendar-duration sensitivity could answer a different question and would need its own pre-outcome specification.

Eleventh, survival assumptions remain untested because no recovery outcome exists. Proportional hazards, AFT distributional fit, risk-set adequacy, and precision cannot be inferred from technical event counts. The mitigation is model-specific post-outcome gates and the permission to report `NOT RUN`.

Twelfth, external reference verification is limited. The bibliography is locally metadata-checked, but the live web and Crossref channels were unavailable. No source is represented as live DOI-verified. The mitigation is an explicit reference audit and a required DOI refresh before submission.

Finally, the study is observational. Corporate events are not randomized, disclosure timing can be endogenous, and market-wide information continues to arrive. The design describes prices following audited shocks conditional on its registry and censoring rules. It does not establish causality, alpha, profitability, outperformance, a deployable strategy, or market efficiency. Transaction costs, capacity, portfolio construction, and investor welfare are outside the current estimand.

## 26. Conclusion

This pre-outcome study defines how post-shock price depth, deterioration timing, recovery, and stability will be measured across four mandatory ASEAN equity markets. It reconstructs a 248-security PIT universe, a 1,488-cell disclosure census, a current 249-event audited primary registry, a current 232-event MAIN technical cohort, and a current 60-event STRICT evidence-sensitivity cohort. It also resolves the Vietnam measurement failure through a frozen-ontology bilingual bridge and exclusive adversarial adjudication, retaining 169 canonical events from 330 provisional disclosure candidates.

The release corrects the scientific terminology and implementation contract. Resistance is maximum reference-relative loss rather than conventional maximum drawdown. Deterioration and recovery use one-based valid post-event sessions. Relapse begins strictly after recovery and excludes unrecovered events. Reference staleness and next-shock distance use market calendars. Pooled event-family reporting no longer mixes legacy categories with V7 concepts.

The current structure is not an authorization to estimate recovery. Indonesia, Malaysia, and the overall census remain below the required floor, and the joint per-market gap is 254 cells. Additional evidence can change the registry and censoring of existing events. Recovery authorization is therefore false, and zero empirical recovery outcomes are generated.

The future empirical study must follow the documented rebuild contract, share one hashed parent registry across MAIN and STRICT, pass the outcome firewall and technical gates, and report unsupported models as not run. The present contribution is the auditable measurement architecture and its verified pre-outcome evidence boundary.

## References

- Andersen, P. K.; Gill, R. D. (1982). Cox's Regression Model for Counting Processes: A Large Sample Study. *The Annals of Statistics 10(4):1100-1120*. https://doi.org/10.1214/aos/1176345976
- Andrade, G.; Mitchell, M.; Stafford, E. (2001). New Evidence and Perspectives on Mergers. *Journal of Economic Perspectives 15(2):103-120*. https://doi.org/10.1257/jep.15.2.103
- Artstein, R.; Poesio, M. (2008). Inter-Coder Agreement for Computational Linguistics. *Computational Linguistics 34(4):555-596*. https://doi.org/10.1162/coli.07-034-R2
- Asness, C. S.; Moskowitz, T. J.; Pedersen, L. H. (2013). Value and Momentum Everywhere. *The Journal of Finance 68(3):929-985*. https://doi.org/10.1111/jofi.12021
- Auer, B. R. (2016). On Time-Varying Predictability of Emerging Stock Market Returns. *Emerging Markets Review 27:1-13*. https://doi.org/10.1016/j.ememar.2016.02.005
- Bekaert, G.; Harvey, C. R. (1997). Emerging Equity Market Volatility. *Journal of Financial Economics 43(1):29-77*. https://doi.org/10.1016/S0304-405X(96)00889-6
- Benjamini, Y.; Hochberg, Y. (1995). Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing. *Journal of the Royal Statistical Society: Series B 57(1):289-300*. https://doi.org/10.1111/j.2517-6161.1995.tb02031.x
- Benjamini, Y.; Yekutieli, D. (2001). The Control of the False Discovery Rate in Multiple Testing under Dependency. *The Annals of Statistics 29(4):1165-1188*. https://doi.org/10.1214/aos/1013699998
- Brown, S. J.; Goetzmann, W. N.; Ibbotson, R. G.; Ross, S. A. (1992). Survivorship Bias in Performance Studies. *The Review of Financial Studies 5(4):553-580*. https://doi.org/10.1093/rfs/5.4.553
- Brown, S. J.; Warner, J. B. (1985). Using Daily Stock Returns: The Case of Event Studies. *Journal of Financial Economics 14(1):3-31*. https://doi.org/10.1016/0304-405X(85)90042-X
- Campbell, J. Y.; Lo, A. W.; MacKinlay, A. C. (1997). The Econometrics of Financial Markets. *Princeton University Press*.
- Capelle-Blancard, G.; Laguna, M.-A. (2010). How Does the Stock Market Respond to Chemical Disasters?. *Journal of Environmental Economics and Management 59(2):192-205*. https://doi.org/10.1016/j.jeem.2009.11.002
- Click, R. W.; Plummer, M. G. (2005). Stock Market Integration in ASEAN after the Asian Financial Crisis. *Journal of Asian Economics 16(1):5-28*. https://doi.org/10.1016/j.asieco.2004.11.018
- Cox, D. R. (1972). Regression Models and Life-Tables. *Journal of the Royal Statistical Society: Series B 34(2):187-220*. https://doi.org/10.1111/j.2517-6161.1972.tb00899.x
- De Bondt, W. F. M.; Thaler, R. (1985). Does the Stock Market Overreact?. *The Journal of Finance 40(3):793-805*. https://doi.org/10.1111/j.1540-6261.1985.tb05004.x
- Diebold, F. X.; Mariano, R. S. (1995). Comparing Predictive Accuracy. *Journal of Business and Economic Statistics 13(3):253-263*. https://doi.org/10.1080/07350015.1995.10524599
- Eckbo, B. E.; Masulis, R. W. (1992). Adverse Selection and the Rights Offer Paradox. *Journal of Financial Economics 32(3):293-332*. https://doi.org/10.1016/0304-405X(92)90020-2
- Fama, E. F. (1991). Efficient Capital Markets: II. *The Journal of Finance 46(5):1575-1617*. https://doi.org/10.1111/j.1540-6261.1991.tb04636.x
- Fine, J. P.; Gray, R. J. (1999). A Proportional Hazards Model for the Subdistribution of a Competing Risk. *Journal of the American Statistical Association 94(446):496-509*. https://doi.org/10.1080/01621459.1999.10474144
- Fleiss, J. L. (1971). Measuring Nominal Scale Agreement among Many Raters. *Psychological Bulletin 76(5):378-382*. https://doi.org/10.1037/h0031619
- Giacomini, R.; White, H. (2006). Tests of Conditional Predictive Ability. *Econometrica 74(6):1545-1578*. https://doi.org/10.1111/j.1468-0262.2006.00718.x
- Hall, P.; Horowitz, J. L.; Jing, B.-Y. (1995). On Blocking Rules for the Bootstrap with Dependent Data. *Biometrika 82(3):561-574*. https://doi.org/10.1093/biomet/82.3.561
- Harvey, C. R. (1995). Predictable Risk and Returns in Emerging Markets. *The Review of Financial Studies 8(3):773-816*. https://doi.org/10.1093/rfs/8.3.773
- Ince, O. S.; Porter, R. B. (2006). Individual Equity Return Data from Thomson Datastream: Handle with Care!. *Journal of Financial Research 29(4):463-479*. https://doi.org/10.1111/j.1475-6803.2006.00189.x
- Jegadeesh, N.; Titman, S. (1993). Returns to Buying Winners and Selling Losers: Implications for Stock Market Efficiency. *The Journal of Finance 48(1):65-91*. https://doi.org/10.1111/j.1540-6261.1993.tb04702.x
- Kaplan, E. L.; Meier, P. (1958). Nonparametric Estimation from Incomplete Observations. *Journal of the American Statistical Association 53(282):457-481*. https://doi.org/10.1080/01621459.1958.10501452
- Kothari, S. P.; Warner, J. B. (2007). Econometrics of Event Studies. *Handbook of Corporate Finance: Empirical Corporate Finance, Volume 1*. https://doi.org/10.1016/B978-0-444-53265-7.50015-9
- Kunsch, H. R. (1989). The Jackknife and the Bootstrap for General Stationary Observations. *The Annals of Statistics 17(3):1217-1241*. https://doi.org/10.1214/aos/1176347265
- Lehmann, B. N. (1990). Fads, Martingales, and Market Efficiency. *The Quarterly Journal of Economics 105(1):1-28*. https://doi.org/10.2307/2937816
- Lo, A. W.; MacKinlay, A. C. (1988). Stock Market Prices Do Not Follow Random Walks: Evidence from a Simple Specification Test. *The Review of Financial Studies 1(1):41-66*. https://doi.org/10.1093/rfs/1.1.41
- Loughran, T.; McDonald, B. (2011). When Is a Liability Not a Liability? Textual Analysis, Dictionaries, and 10-Ks. *The Journal of Finance 66(1):35-65*. https://doi.org/10.1111/j.1540-6261.2010.01625.x
- MacKinlay, A. C. (1997). Event Studies in Economics and Finance. *Journal of Economic Literature 35(1):13-39*. https://doi.org/10.1257/jel.35.1.13
- McEnery, T.; Hardie, A. (2012). Corpus Linguistics: Method, Theory and Practice. *Cambridge University Press*. https://doi.org/10.1017/CBO9780511981395
- Nartea, G. V.; Ward, B. D.; Yao, L. J. (2011). Idiosyncratic Volatility and Cross-Sectional Stock Returns in Southeast Asian Stock Markets. *Accounting and Finance 51(4):1031-1054*. https://doi.org/10.1111/j.1467-629X.2010.00384.x
- Pham, T. P.; Kim, J. H. (2017). Stock Return Weak-Form Efficiency of ASEAN Stock Markets. *SSRN Electronic Journal*. https://doi.org/10.2139/ssrn.2902307
- Politis, D. N.; Romano, J. P. (1994). The Stationary Bootstrap. *Journal of the American Statistical Association 89(428):1303-1313*. https://doi.org/10.1080/01621459.1994.10476870
- Rouwenhorst, K. G. (1998). International Momentum Strategies. *The Journal of Finance 53(1):267-284*. https://doi.org/10.1111/0022-1082.95722
- Rouwenhorst, K. G. (1999). Local Return Factors and Turnover in Emerging Stock Markets. *The Journal of Finance 54(4):1439-1464*. https://doi.org/10.1111/0022-1082.00151
- Royston, P.; Parmar, M. K. B. (2011). The Use of Restricted Mean Survival Time to Estimate the Treatment Effect in Randomized Clinical Trials when the Proportional Hazards Assumption Is in Doubt. *BMC Medical Research Methodology 11:71*. https://doi.org/10.1186/1471-2288-11-71
- Sharma, S. S.; Narayan, P. K.; Thuraisamy, K.; Laila, N. (2019). Is Indonesia's Stock Market Different when It Comes to Predictability?. *Emerging Markets Review 40:100623*. https://doi.org/10.1016/j.ememar.2019.100623
- Shumway, T. (1997). The Delisting Bias in CRSP Data. *The Journal of Finance 52(1):327-340*. https://doi.org/10.1111/j.1540-6261.1997.tb03818.x
- Tashman, L. J. (2000). Out-of-Sample Tests of Forecasting Accuracy: An Analysis and Review. *International Journal of Forecasting 16(4):437-450*. https://doi.org/10.1016/S0169-2070(00)00065-0
- Tetlock, P. C. (2007). Giving Content to Investor Sentiment: The Role of Media in the Stock Market. *The Journal of Finance 62(3):1139-1168*. https://doi.org/10.1111/j.1540-6261.2007.01232.x
- Vo, X. V.; Truong, Q. B. (2018). Does Momentum Work? Evidence from Vietnam Stock Market. *Journal of Behavioral and Experimental Finance 17:10-15*. https://doi.org/10.1016/j.jbef.2017.12.002
- West, K. D. (1996). Asymptotic Inference about Predictive Ability. *Econometrica 64(5):1067-1084*. https://doi.org/10.2307/2171956
- White, H. (2000). A Reality Check for Data Snooping. *Econometrica 68(5):1097-1126*. https://doi.org/10.1111/1468-0262.00152
- Wongbangpo, P.; Sharma, S. C. (2002). Stock Market and Macroeconomic Fundamental Dynamic Interactions: ASEAN-5 Countries. *Journal of Asian Economics 13(1):27-51*. https://doi.org/10.1016/S1049-0078(01)00111-7

## Appendices

### Appendix A. Census detail

The census audit is supplied in `PAPER2_INDEPENDENT_NUMERICAL_ORACLE.csv` and the A3 row-level snapshot. The analytical unit is the security-year cell. Terminality and event presence remain distinct.

### Appendix B. Vietnam semantic-integrity audit

The integrity audit established that the initial zero-primary output was not interpretable because required Vietnamese evidence fields and language support were absent from the semantic handoff. No price outcome was involved.

### Appendix C. Bilingual bridge validation

The bridge maps Vietnamese expressions only to existing V7 concepts, requires recorded evidence levels, and retains independent path outputs. Unmapped and insufficient cases fail closed.

### Appendix D. Adversarial validation

Panel A diagnostics overlap. Panel B dispositions are mutually exclusive and sum to 330. The row-level adjudication remains in the immutable A3.2b parent.

### Appendix E. Event-family taxonomy

`PAPER2_EVENT_FAMILY_TAXONOMY_AUDIT.csv` records the registry branch, raw label, canonical mapping status, basis, version, and permitted scientific use. No unsupported cross-branch merge is introduced.

### Appendix F. Technical exclusions

`PAPER2_TECHNICAL_EXCLUSION_AUDIT.csv` lists all 17 excluded events and separates the primary missing-series blocker from downstream reference and follow-up consequences.

### Appendix G. Timing policy

Exact, after-close, non-session, and date-only mappings are documented in `PAPER2_EVENT_TIMING_FORENSIC_AUDIT.md`.

### Appendix H. Reference-price policy

The reference is strictly pre-event, bounded by market-calendar staleness, and never interpolated. MAIN uses five sessions; STRICT uses one.

### Appendix I. Resistance definition

The code and manuscript use the reference-relative formula. Conventional peak-to-trough drawdown is not reported under the Resistance label.

### Appendix J. Deterioration definition

The first tied minimum is returned on a one-based valid post-event observation clock after censor truncation.

### Appendix K. Recovery estimand

The first passage uses `P >= P0`, begins at `h=1`, and treats absent crossings before the boundary as right-censored.

### Appendix L. RMST definition

RMST integrates the not-yet-recovered survival curve. Larger values mean slower recovery.

### Appendix M. Relapse definition

Relapse begins after observed recovery, uses a strict threshold breach, and excludes unrecovered events from the denominator.

### Appendix N. Next-shock censoring

The current map is provisional. New census evidence invalidates current ordering and requires a full rebuild.

### Appendix O. MAIN and STRICT comparison

`PAPER2_MAIN_STRICT_POLICY_COMPARISON.csv` defines every difference. STRICT is an evidence-sensitivity subset, not a result-selected replacement.

### Appendix P. Structural adequacy

Market shares, entropy, HHI, issuer concentration, family concentration, year distribution, and follow-up describe Tier 1. They do not approve Tier 3 or Tier 4 inference.

### Appendix Q. Sensitivity plan

Prespecified sensitivities include rights-offering exclusion, supported event-family strata, isolated shocks, STRICT evidence, threshold and window alternatives, and dependence-aware all-shocks analysis only if supported.

### Appendix R. Future final-census rebuild contract

`PAPER2_FINAL_CENSUS_REBUILD_CONTRACT.md` specifies the ordered rebuild. FINAL_PRIMARY_N, FINAL_MAIN_N, and FINAL_STRICT_N are UNKNOWN.

### Appendix S. Outcome-insertion map

`PAPER2_OUTCOME_INSERTION_MAP.md` gives every reserved object and its insertion gate. Reserved cells never contain artificial zeros.

### Appendix T. Reproducibility and provenance

`PAPER2_PROVENANCE.json`, `manifest.json`, `SHA256SUMS.txt`, and `PAPER2_DETERMINISTIC_BUILD_REPLAY.json` identify parent hashes, source hashes, artifact hashes, and two independent rebuild comparisons. Recovery authorization and outcome count are machine-readable.
