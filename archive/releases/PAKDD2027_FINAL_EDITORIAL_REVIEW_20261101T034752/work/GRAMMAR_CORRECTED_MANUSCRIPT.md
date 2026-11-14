---
title: "Post-Shock Price Paths and Recovery in Four ASEAN Equity-Market Samples, January 2024–1 June 2026"
---

# Abstract

This study describes post-shock price paths for corporate-disclosure events entered from 1 January 2024 through 1 June 2026 in four point-in-time ASEAN equity-market samples. A "primary shock" is a material, issuer-specific disclosure event selected by a frozen ontology irrespective of its expected price direction. Before any post-event outcome statistic, price-path direction, recovery result, or effect magnitude was computed within the release pipeline, the analytical universe and outcome-eligibility rules were frozen. The analytical scope comprises 59 Indonesian securities, an observability-selected 10-security Malaysian subset, 84 Thai securities, and an observability-selected 43-security Vietnamese subset: 196 securities and 588/588 terminal security-period cells. The frozen registry contains 107 primary shocks from 40 securities; 104 satisfy technical MAIN rules, and 57 events from 33 securities are outcome eligible after 41 unresolved Vietnamese rights-related rows and six zero-retained-clock non-rights events are excluded. Resistance, deterioration, recovery, and stability are treated as distinct path estimands rather than mandatory chronological stages. Median full-path maximum reference-relative loss (MRL) is −14.74% (interquartile range, −30.76% to −1.60%), and the median first-bottom time is 64 valid observations (interquartile range, 3 to 160). Kaplan–Meier recovery (first close at or above the pre-event reference) is 89.05% by 20 and 40 valid observations (pointwise 95% confidence interval, 79.28%–95.54%) and 91.79% by 60 and 100 (82.00%–97.38%); 31 of the 57 paths are already at or above the reference at the first post-event observation. Full follow-up records 53 recoveries and four right-censored paths; restricted mean not-yet-recovered time through 100 observations is 12.70 observations. Relapse below 95% of the reference occurs in 11 of 48 adequately ascertained recovered paths (22.92%). An independent audit reproduced every reported outcome from the frozen price panel but identified integrity defects in 18 of the 57 outcome events—stale constant prices for a suspended security, warrant-expiry notices coded as share suspensions, a duplicate notice, a family-label error, and an unflagged rights issue—and semantic and canonicalization defects among the excluded rights-related rows. A post-hoc audit sensitivity excluding the 18 flagged events gives Recovery@100 of 89.74% (78.02%–96.74%) and a median full-path MRL of −17.60%. The asymmetric samples, administrative follow-up endpoints, outcome exclusions, registry-classification defects, and potentially informative next-shock censoring preclude causal, national-market-ranking, or trading claims.

Keywords—corporate disclosures; point-in-time sampling; event studies; survival analysis; recovery; ASEAN equity markets

# 1. Introduction

Corporate disclosures can initiate price paths whose economically relevant features are not exhausted by a single return measured over a fixed window. A path may show little initial loss but weaken later, fall deeply and recover quickly, cross its pre-event reference and subsequently relapse, or remain below the reference when observation ends. Each pattern answers a different descriptive question. Conventional event-study methods remain the natural benchmark for disciplined event dating and short-window measurement \[1\]–\[4\], but the present study asks a complementary set of path questions: how deep was the loss relative to a strictly pre-event reference, when was the retained-path minimum first reached, when did the price first close at or above the reference, and was that crossing stable?

Those questions are deceptively demanding in a multi-market setting. The event population must be enumerated without consulting outcomes; disclosure timestamps must be translated into effective trading sessions; the reference price must be strictly pre-event; corporate actions must not create artificial losses or recoveries; and later primary shocks must delimit attribution to the earlier event. In addition, archived disclosure visibility is uneven across issuers, years, and markets. If unresolved archive cells are silently treated as zero-event cells, the registry can appear complete while being selected by evidence availability. Point-in-time (PIT) and survivorship concerns in financial data show why the composition of the observed sample is itself part of the estimand \[5\], \[6\].

The design therefore begins with an observability freeze. A security-period cell is terminal only when the permitted disclosure architecture supports complete enumeration for that security and period, ending either in COMPLETE\_WITH\_EVENTS or COMPLETE\_NO\_EVENT. Access failure, unresolved pagination, uncertain issuer identity, or another incomplete search state is not converted into a verified zero. The recent analytical branches contain only securities meeting their frozen branch rule across 2024, 2025, and the entry period ending 1 June 2026. This produces full recent observable branches for Indonesia and Thailand and observability-selected subsets for Malaysia and Vietnam. The latter two are study samples, not national-market censuses.

The outcome firewall protects the ordering of decisions. The scientifically relevant statement is precise: within the release pipeline, no post-event outcome statistic, price-path direction, recovery result, or effect magnitude was computed or inspected before the analytical universe and outcome-eligibility rules were frozen. Observation dates and price-series availability were permitted inputs to pre-outcome technical predicates. That distinction matters. It is legitimate to establish that a series exists, that a reference session precedes an event, or that zero observations fall strictly before the next primary shock without inspecting whether prices rose or fell. It would be different to select events because their losses were large or their recoveries attractive.

The final empirical cohort is correspondingly narrower than the registry. Of 107 frozen primary shocks, 104 satisfy technical MAIN predicates. Three registry events lack a permitted price series and consequently lack a valid reference and follow-up. Forty-one technically valid rows labeled as rights events, all Vietnamese, lack the complete authoritative terms required for a defensible economic ex-rights adjustment. Six additional non-rights rows have no retained price observation strictly before the next same-security primary shock. These 47 outcome exclusions were fixed before outcome calculation, leaving 57 MAIN paths. The exclusions are scientific boundaries, not evidence that an event did not matter.

The analysis uses a valid-observation clock. Suspended, missing, non-trading, or otherwise absent observations are not synthesized by the outcome code; however, Section 5.4 documents that the frozen price panel itself carried stale constant closes for one suspended security, which the clock therefore treated as valid observations. A later validated same-security primary shock censors the earlier path strictly before the later shock’s effective session. Administrative censoring occurs at the last valid permitted observation for the security. This construction makes the observed path auditable, although it cannot guarantee noninformative censoring: issuers experiencing recurrent shocks may differ systematically from issuers without another shock. Recurrent-event methods emphasize that within-issuer dependence cannot be ignored merely because event rows are distinct \[7\].

The study contributes a transparent empirical description rather than a causal model. It reports loss depth, bottom timing, first-passage recovery, restricted mean not-yet-recovered time, and post-recovery relapse under one frozen clock. It also makes several negative boundaries explicit. High recovery by 20 observations need not imply shallow losses. The deepest retained-path loss can occur after the first reference crossing because maximum reference-relative loss (MRL) is not truncated at recovery. Recovery and stability are therefore different objects. Because primary shocks are not signed, a large share of "recoveries" are paths that were never observed below the reference: first passage measures whether a close at or above the reference was observed, not whether a prior loss was repaired. Market rows are conditional descriptions of asymmetric observed samples; Malaysia contributes one outcome-eligible event and is not assigned a standalone Kaplan–Meier curve or inferential interpretation.

A further contribution is negative and methodological. An independent audit of the frozen release (Section 10.2) reproduces every outcome from the frozen price panel, but it also shows that an automated, fail-closed registry pipeline with recorded provenance can still admit routine notices, duplicate filings, mislabeled event families, and stale suspended-security prices. The paper reports the prespecified MAIN results unchanged, discloses these defects, and adds a clearly labeled post-hoc audit sensitivity, so that readers can judge how much the descriptive conclusions depend on them.

The remainder of the paper connects the design to relevant literature, describes disclosure and price sources, documents the point-in-time registry and multilingual validation, specifies timing and censoring, defines the four estimands, reconciles the final cohorts, presents frozen results and sensitivities, and discusses interpretation and limitations. Repository lineage and software-release history are kept outside the main scientific narrative. The objective is an empirical measurement framework whose claims remain auditable against a frozen point-in-time evidence base.

# 2. Related Literature

The first foundation is conventional event-study methodology. Daily-return event studies require explicit event dates, estimation choices, and awareness that overlapping information and cross-sectional dependence can complicate inference \[2\]–\[4\]. This paper does not estimate abnormal returns or claim that reference-relative movements are event-attributable causal effects. Instead, it borrows the discipline of event-time alignment and a pre-event benchmark, then follows the observed level path after an audited disclosure. The distinction is important: MRL is a descriptive reference-relative path minimum, not a cumulative abnormal return and not a market-model residual.

The second foundation concerns point-in-time sample integrity. Survivorship bias can materially change conclusions when only later-observable entities are studied \[5\], and delisting or missing terminal observations can distort return histories when disappearance is treated casually \[6\]. Price databases also require source-specific screening because errors, stale values, identifier changes, and unadjusted discontinuities can create economically implausible returns \[8\]. These lessons motivate explicit membership, terminal-cell states, fail-closed price eligibility, and cautious language about the Malaysian and Vietnamese observable subsets. Pre-outcome observability selection limits one class of outcome-driven bias, but it does not make the selected subset representative. The stale-price defect documented in Section 5.4 is a concrete instance of the database-screening problem described in \[8\].

The third foundation is survival analysis. First-passage recovery is a time-to-event outcome with right censoring, so the Kaplan–Meier (KM) product-limit estimator provides the appropriate nonparametric summary of the probability of remaining not yet recovered \[9\]. The risk set must be defined at each observation time, and censored records contribute information only while observed. In this discrete valid-observation clock, the frozen horizon field counts paths with observed duration of at least *H*: the number at risk immediately before observation *H* is processed. It is not necessarily the number remaining after processing *H*, a distinction that becomes visible when censoring occurs exactly at a horizon.

Restricted mean survival time (RMST) supplies a complementary duration summary. It is the area under the not-yet-recovered survival curve through a specified supported horizon \[10\]. Here RMST100 is measured in valid price observations rather than calendar days. A larger value indicates more accumulated not-yet-recovered time through 100 observations. It should not be described as an average recovery time among recovered events, because it also incorporates right-censored risk information and truncation at the prespecified horizon.

Repeated events within a security raise dependence issues. Counting-process extensions of survival models formalize how recurrent events and within-unit dependence change risk-set interpretation and variance estimation \[7\]. The 57 outcome events come from 33 securities, and 12 securities contribute recurrent events (up to six events per security). The sparse and asymmetric design does not support a stable Cox specification. The Cox model remains an important reference for hazard regression \[11\], but a named model is not scientifically required when covariate support, dependence handling, diagnostics, or stable estimation are inadequate. Accordingly, Cox and accelerated-failure-time models are not estimated. For the same reason, the pointwise Kaplan–Meier intervals reported below, which treat event paths as independent, are likely to understate uncertainty.

Corporate actions create a separate measurement problem. Rights offerings alter the relation between quoted price, subscription rights, and shareholder value, so a raw ex-rights price discontinuity is an unsafe proxy for economic loss unless the offer terms are known. The rights-offer literature also shows that the choice and announcement of rights issues are themselves subject to adverse selection and flotation-method selection \[12\]. The present analysis does not attempt a new theoretical or empirical rights-offering adjustment. It applies the frozen price-integrity decision: a rights event remains semantically and technically valid, but no outcome is computed without authoritative terms sufficient for a defensible economic ex-rights reconstruction.

Financial-text research shows that media content predicts short-run market prices and trading volume \[14\] and that word meanings must be interpreted in the financial domain rather than through generic dictionaries \[13\]. A disclosure becomes a primary shock here because it matches the frozen event ontology, evidence level, focal issuer, realization state, and canonical clustering rules—not because its wording sounds negative or because a later price movement confirms it. Multilingual processing adds the risk that translation or category normalization will erase legally or financially important distinctions. Corpus-linguistic methodology emphasizes explicit, reproducible annotation schemes and the retention of the textual evidence on which each classification rests \[15\]. Section 4.4 shows that this risk materialized: Vietnamese notices of insiders' trades in share-purchase rights were normalized to the rights-offering concept.

Annotation and semantic-validation research also cautions against treating agreement as truth. Agreement measures can diagnose consistency among coders or procedures, but their interpretation depends on prevalence, label structure, and the independence of judgments \[16\]. The bilingual bridge and adversarial roles in this study are AI-assisted validation procedures with preserved evidence and fail-closed outcomes. They are not a human gold-standard annotation exercise, and the manuscript does not present them as one. That boundary is especially important where multiple automated roles may share model or prompt assumptions.

Taken together, these literatures justify a deliberately modular design. Event-study work disciplines timing; point-in-time research disciplines sample composition; data-integrity work disciplines price semantics; survival analysis disciplines censoring; recurrent-event methods discipline dependence; rights-offering research disciplines corporate-action interpretation; and text-measurement work disciplines multilingual classification. None of these foundations turns the observed paths into causal estimates. Their role is to make the descriptive estimands interpretable and auditable.

# 3. Data Sources and Sampling Architecture

## 3.1 Event-Entry Window and Market Branches

The event-entry window begins on 1 January 2024 and ends on 1 June 2026, inclusive. The endpoint is exact and should not be paraphrased as “2026H1,” which could imply 30 June 2026. Entry eligibility concerns the dated disclosure event. It is distinct from outcome follow-up, which is determined by the frozen permitted price series and is documented in Section 6.4. Later disclosures outside the entry window may be used only as contamination boundaries when they are legitimate next primary shocks; they do not become focal registry events for this analysis. The earliest and latest registry event dates are 15 January 2024 and 11 May 2026.

The final scope contains four branches. Indonesia contributes 59 securities and 177 recent cells; Thailand contributes 84 securities and 252 recent cells. Each of those included recent cells is terminal. Malaysia begins from a recent 43-security, 129-cell context in which only 30 cells are terminal. The analytical branch is the already-frozen 10-security subset whose three recent cells are all terminal, giving 30/30 included terminal cells. Vietnam begins from 62 securities and 186 recent cells, of which 158 are terminal and 28 unresolved. A security-by-security rule retains the 43 securities whose 2024, 2025, and entry-period 2026 cells are all terminal, giving 129/129 included terminal cells. Of the 588 included cells, 557 end in COMPLETE\_WITH\_EVENTS and 31 in COMPLETE\_NO\_EVENT.

Table: Table 1. Original context and final analytical scope

| Market | Original recent context | Final analytical securities | Final analytical cells | Terminality and claim boundary |
|:-------------|:---------------------|:-------------:|:-------------:|:------------------------------------|
| Indonesia | 59 securities / 177 cells | 59 | 177 | 177/177 terminal; full recent observable PIT branch |
| Malaysia | 43 securities / 129 cells | 10 | 30 | Original context 30/129 terminal; observability-selected subset 30/30 terminal |
| Thailand | 84 securities / 252 cells | 84 | 252 | 252/252 terminal; full recent observable PIT branch |
| Vietnam | 62 securities / 186 cells | 43 | 129 | Original context 158/186 terminal and 28 unresolved; observability-selected subset 129/129 terminal |
| Total analytical scope | — | 196 | 588 | 588/588 included cells terminal |

## 3.2 Disclosure Evidence Sources

Disclosure enumeration uses market-specific frozen evidence channels. Indonesian cells are enumerated through the permitted IDX canonical-mirror branch; Malaysian cells use the frozen Bursa Malaysia public-announcement branch; Thai cells use the Stock Exchange of Thailand public news interface; and Vietnamese cells use the HOSE public disclosure interfaces recorded in the final census \[17\]–\[20\]. These source labels describe the evidence architecture actually frozen in the release; they do not imply identical archive depth, timestamp precision, or document content across markets.

The source hierarchy prioritizes enumeration and provenance. Each disclosure record retains a security identity, event date or timestamp where available, source path, and cell status. A terminal positive cell means the permitted source was completely enumerated and produced one or more disclosures. A terminal negative cell means complete enumeration supported no qualifying disclosure record for that cell. An unresolved cell remains unresolved. This three-way distinction prevents access failure from masquerading as a substantive zero.

## 3.3 Definition of a Terminal Security-Period Cell

The analytical unit for the census is a security-period cell, not an event. For this final recent design, the periods are 2024, 2025, and the 2026 entry period through 1 June. A cell is terminal when the frozen source-specific enumeration procedure has reached a conclusive end state: COMPLETE\_WITH\_EVENTS or COMPLETE\_NO\_EVENT. Terminality does not require a primary shock; it requires that the permitted search space has been resolved. Conversely, a visible disclosure inside an otherwise unresolved archive does not make the entire cell terminal.

This definition explains why sample counts and event counts must be kept separate. The 196 securities and 588 terminal cells define where the registry may be interpreted as completely enumerated under the branch rule. The 107 primary shocks are the subset of enumerated disclosures that pass semantic and canonicalization rules; they are concentrated in 40 of the 196 securities. Technical and outcome eligibility are later filters. No event count, event-family concentration, return, volatility, loss, or recovery value enters the terminal-cell decision. Terminality concerns completeness of enumeration; it does not by itself certify that every enumerated disclosure was correctly classified (Section 4.4).

## 3.4 Why Malaysia Uses 10 Securities and Vietnam 43

Malaysia’s 10-security branch is not a claim that these issuers represent the Malaysian market. It is the frozen subset for which all three recent cells were terminal. The original 43-security context remains visible precisely because 99 of its 129 recent cells are unresolved. The final analysis avoids imputing those unresolved cells, but the cost is a strong external-validity limitation. Any pooled result is conditional on this enumerability-selected Malaysian branch. This observability-based restriction is therefore a source-availability selection problem rather than a representative sampling design \[5\], \[6\].

Vietnam’s 43-security branch follows the same all-three-cells principle but begins from a different evidence pattern. The original recent universe has 158 terminal and 28 unresolved cells distributed across 62 securities. Retaining every security with three terminal recent cells yields 43 securities and 129 cells. Partially terminal securities are not mixed into the final branch. This improves internal enumeration consistency while selecting toward issuers with more accessible disclosure histories. The manuscript therefore preserves both the 62-security context and the 43-security analytical subset. The resulting external-validity limitation is consistent with the broader survivorship and incomplete-history concerns that motivate point-in-time sample control \[5\], \[6\].

![Figure 1. Original context and final observability-selected analytical universes. Malaysia and Vietnam are observable subsets rather than complete national-market censuses.](FIG1_SAMPLE_ARCHITECTURE_FROZEN.png){width=6in}

# 4. PIT Event Registry and Multilingual Validation

## 4.1 Primary-Shock Definition and Canonicalization

The registry applies the frozen PRIMARY\_SHOCK ontology to disclosures inside the analytical branches and entry window. Qualifying concepts include realized, issuer-specific events such as formal trading suspension, regulatory sanction, capital reduction, rights offering, material litigation judgment, plant fire or explosion, formal merger or takeover, and other prespecified material corporate events. Severe vocabulary alone is insufficient. The focal issuer, event state, evidence strength, and relation to other updates must support the classification. The rule-based, domain-specific interpretation is consistent with the financial-text and annotation principles discussed in \[13\]–\[16\]. The ontology defines materiality, not direction. The frozen registry's own sign field codes 11 of the 57 outcome events as NEGATIVE, 5 as POSITIVE, 15 as CONTEXT\_DEPENDENT, and 26 as NOT\_ASSESSABLE; "shock" in this paper therefore means a material issuer-specific disclosure, not necessarily adverse news.

Canonicalization is intended to prevent repeated filings about one underlying event from becoming independent shocks. Update chains, duplicate notices, and clustered documents are linked under deterministic rules. Within each security, confirmed primaries are ordered by effective trading session and deterministic event identifier. The final registry contains 107 canonical primary shocks: 11 from Indonesia, two from Malaysia, 36 from Thailand, and 58 from Vietnam. Classification and ordering are frozen without reference to price direction or recovery magnitude. Section 4.4 reports where this intention was not achieved.

## 4.2 Multilingual Semantic Bridge

Vietnamese evidence is mapped to the unchanged ontology through a bilingual semantic bridge. The bridge preserves the original text or category evidence, maps only supported expressions to existing concepts, and fails closed when the focal subject, realization state, or evidence level is unresolved. It does not create a separate Vietnam-specific outcome definition. The purpose is semantic comparability under heterogeneous disclosure language, not literal word-for-word translation.

The validation architecture includes independent paths and adversarial challenge roles. Candidate records are tested for provenance, issuer focus, event realization, duplicate or update status, and compatibility with the frozen rule. Challenges that cannot be resolved from permitted evidence remain excluded or unresolved. Negative controls and recorded justifications help expose overly broad mappings, especially where routine administrative announcements contain words that resemble material-event concepts.

This procedure is AI assisted. It is not human gold-standard annotation, and no agreement statistic is interpreted as proof of factual correctness. Automated roles can share model priors, translation conventions, or prompt-induced blind spots. The scientifically defensible claim is narrower: the final records passed the documented multilingual and adversarial validation workflow under the frozen evidence boundary. Preserved evidence and fail-closed decisions make later human review possible; they do not substitute for it \[15\], \[16\]. The audit in Section 4.4 confirms that passing this workflow is not sufficient evidence of correct classification.

## 4.3 Outcome Firewall

The firewall separates information permitted before the cohort freeze from outcome information prohibited before it. Before the freeze, the workflow may inspect disclosure evidence, security identity, timestamps, market-session calendars, the existence and date coverage of permitted price series, reference-session availability, corporate-action flags, and the count of valid dates before a next-shock boundary. These are technical predicates. It may not compute or inspect post-event outcome statistics, price-path direction, recovery results, or effect magnitudes.

The final audit records an outcome N of zero at the universe freeze and at outcome authorization. It records observability-only selection and no outcome-driven universe selection. The appropriate statement is therefore: **No post-event outcome statistic, price-path direction, recovery result, or effect magnitude was computed or inspected by the release pipeline before the analytical universe and outcome-eligibility rules were frozen.** This wording does not overclaim that dates or series availability were invisible; those inputs were deliberately used under pre-outcome technical rules. The firewall is enforced by the pipeline's seal: the outcome stage verifies the pre-outcome checksums and refuses to run if outcome files already exist. Version-control history for the release and its generating code is not available, so the chronology is attested by the release's internal manifests rather than by an external timestamp. The firewall also governs the release pipeline only; it cannot certify what researchers knew about individual securities from other sources.

## 4.4 Post-Freeze Audit of Registry Classification

A post-freeze inspection of the frozen headlines found classification and canonicalization defects that the automated workflow did not catch. All 41 rows labeled as rights events come from four Vietnamese securities: SHB (22 rows), HCM (9), GMD (9), and LPB (1). The 22 SHB rows and the 9 HCM rows are individual notices or result reports of insiders' or related parties' transactions in share-purchase rights (for example, a notice that a named insider will trade employee-share-purchase rights), not distinct issuer-level rights offerings; 11 of the SHB rows map to a single effective session. The GMD rows comprise two record-date notices for one rights exercise and seven related-party rights-trading reports. Only the LPB row, a board resolution implementing a rights offering to existing shareholders, describes an issuer-level offering decision. These rows were normalized to the rights-offering concept because the Vietnamese phrase for share-purchase rights was mapped to it, and they were not clustered into a single underlying event.

These defects do not change any reported outcome number: none of the 41 rows enters the outcome cohort, and none acts as the next-shock boundary of an outcome path. They do mean that the counts 107 (registry), 104 (technical MAIN), and 41 (rights exclusions) are counts produced by the frozen pipeline, not validated counts of distinct material events. Defects that do affect the outcome cohort are documented in Sections 5.4 and 10.2.

# 5. Price Data and Corporate-Action Integrity

## 5.1 Permitted Price Sources

The outcome clock uses the frozen permitted four-market price panel. Indonesia, Malaysia, and Thailand use documented Yahoo adjusted closes within that panel, with one separately permitted Thai SCB overlay; Yahoo Finance documents the adjusted-close series and its split/dividend adjustments \[21\]. Vietnam uses vendor-normalized VCI closes through the frozen Vnstock/VCI data path \[22\]. Only rows marked safe for recovery enter the series. No alternative vendor is selected event by event, and no post-freeze source substitution is permitted.

Provider semantics are not assumed interchangeable. Adjusted-close labeling in the three Yahoo branches is carried with the frozen panel, while the Vietnamese VCI field is described as corporate-action-normalized rather than demonstrated shareholder total return for every action. Price-series quality warnings, provider-splice flags, suspensions, and corporate-action proximity remain visible in the technical audit. Data-integrity research motivates this source-specific caution because mechanical database artifacts can dominate measured returns \[8\]. Accordingly, source-specific adjustment semantics and database-quality controls are interpreted jointly rather than treated as interchangeable labels \[8\], \[21\], \[22\].

## 5.2 Reference-Price Construction

For event *i*, the reference price is the last valid permitted analysis close strictly before the effective event session *s~i~*:

$$P_i^0=P_{i,t_i^0},\qquad t_i^0=\max\{t<s_i:\ P_{i,t}\ \text{is a valid permitted observation}\}.$$

The rule forbids interpolation, forward filling, use of a future close, and backfilling from a post-event session. MAIN permits reference staleness of at most five market sessions; STRICT permits at most one. In the frozen final technical MAIN cohort every accepted reference has observed staleness one, so the looser MAIN ceiling does not alter a current included reference. Staleness is measured on the permitted market-session calendar, not by pretending that an absent security observation occurred. A staleness of one session establishes only that a panel row exists for the preceding session; it does not establish that the security traded on that session (Section 5.4).

## 5.3 Corporate-Action Screening

The technical screen asks whether a corporate action occurs near the event, whether the permitted source is adjusted under its frozen semantics, whether a provider splice is present, and whether the price path is otherwise technically usable. A non-rights row with adjusted data and no unresolved continuity problem may proceed under MAIN. Split, reverse-split, stock-dividend, merger succession, delisting, suspension, and capital-reduction risks remain matters for the recorded integrity checks rather than ad hoc manual repair.

Rights offerings receive stricter outcome treatment because quoted price alone may omit the value of subscription rights and the economic effect depends on event-specific terms \[12\]. All 41 rows labeled as rights events in the final technical MAIN cohort remain members of the registry and technical cohort. However, the frozen official evidence does not provide complete terms for a defensible economic ex-rights adjustment. They are therefore outcome ineligible. The workflow neither fabricates terms nor treats exclusion as a finding about their price behavior. The rights flag was not applied consistently across markets: one Indonesian outcome event (TOWR, 17 July 2025) is the announcement of the trading deadline of a rights issue, yet it was classified as a non-rights capital action and entered the outcome cohort.

Six additional non-rights technical MAIN rows pass semantic, timing, reference, and permitted-series rules but retain zero valid observations strictly before the next same-security primary shock. Their exclusion is a clock fact based on dates, not a price-direction fact. Together, 41 unresolved rights rows and six zero-clock rows account for all 47 technical-MAIN-to-outcome exclusions, with no overlapping reason double counted.

## 5.4 Stale Prices during Suspension

The frozen panel marks rows as safe for recovery on the basis of provider and corporate-action checks, not trading activity. For Thai Airways International (THAI), whose shares were suspended from trading during the relevant period, the panel carries an unchanged adjusted close (3.2066) on every session from December 2024 through July 2025, with zero recorded volume on every one of the 20 sessions preceding each of its six outcome events. Each THAI reference price is therefore a stale carried value, and each THAI path closes exactly at the reference on its first post-event observation, which the first-passage rule counts as an immediate recovery with a full-path MRL of exactly zero. These six paths are artifacts of the price panel rather than observed post-disclosure trading. They are retained in the frozen MAIN results, which are reported as prespecified, and are excluded in the post-hoc audit sensitivity of Section 10.2.

# 6. Event Timing, Reference Price, and Censoring

## 6.1 Market-Local Session Mapping

Disclosure time is interpreted in the market’s local time zone: Asia/Jakarta for Indonesia, Asia/Kuala\_Lumpur for Malaysia, Asia/Bangkok for Thailand, and Asia/Ho\_Chi\_Minh for Vietnam. The frozen operational timing cutoffs are 16:00, 17:00, 16:30, and 15:00 local time, respectively. These cutoffs are fixed inputs to the audited timing policy rather than claims that each value is the exchange’s final auction timestamp. Official exchange trading-hour materials provide the corresponding market-session context \[23\]–\[26\].

An exact timestamp on a valid market session maps to that same session when it is at or before the configured close. An after-close timestamp maps to the next valid session. A weekend, holiday, or other non-session date maps to the next valid session. A date-only disclosure maps conservatively to the first valid session strictly after the stated date. Price direction never participates in this mapping. The final technical audit records 39 same-session mappings, 43 after-close mappings, 20 non-session next-valid-session mappings, and two conservative date-only mappings among the 104 MAIN events. This conservative event-time alignment follows the general event-study requirement that information timing and the measurement window be defined explicitly \[1\]–\[4\].

The event session itself is excluded from the post-event path. The first possible outcome observation is the first valid permitted observation strictly after the effective session. This conservative convention avoids mixing a close that may precede or overlap information arrival with the post-event path. It also means “observation 1” is not automatically the next calendar day; it is the next valid observed analysis close. A corollary is that any price reaction on the effective session itself is absorbed before observation 1, so a path can be at or above the reference at observation 1 even if the event-session close was below it.

## 6.2 Next-Primary Ordering and Contamination Boundary

All validated primaries for an included security are ordered, including legitimate later primaries needed to establish the next-shock boundary. Let *n~i~* denote the number of valid price observations strictly after event *i*’s effective session and strictly before the next primary’s effective session. If no later primary exists, *n~i~* = ∞ for the next-shock component. The later primary’s session is never attributed to the earlier event.

This boundary addresses overlapping shocks by stopping attribution rather than deleting every recurrent event. If recovery occurs before the boundary, its first-passage time is observed. If recovery has not occurred, the path is right censored at its last observation before the next shock. The rule is deterministic, but the censoring mechanism may be informative: a new shock can be related to issuer condition. The isolated-shock sensitivity therefore describes a cohort without a next primary inside 100 observations, while the MAIN result retains the full frozen cohort under censoring. The concern is analogous to recurrent-event and censoring problems in time-to-event analysis \[7\], \[9\]. Because the boundary is defined by registry primaries, classification errors propagate into censoring: for example, the first VGI warrant-expiry notice (1 August 2025) is censored after one observation by a re-posted copy of the same notice (4 August 2025).

## 6.3 Administrative Censoring Rule

Let *a~i~* be the number of valid permitted observations strictly after the effective event session through the end of that security’s frozen price series. For *H* ∈ {20, 40, 60, 100}, the retained count is

$$c_i(H)=\min\{a_i,\ n_i,\ H\}.$$

For the full path, the horizon term is omitted, giving *c~i~*(full) = min{*a~i~*, *n~i~*}, and the retained path ends at the earlier of the administrative series endpoint and the next-primary boundary. An unrecovered event is right censored at its last retained observation. No price is interpolated beyond the series endpoint, and a missing scheduled session does not advance the valid-observation clock.

## 6.4 Event Entry versus Outcome Follow-Up

The **event-entry window** is 1 January 2024 through 1 June 2026. The **outcome follow-up window** is security specific and depends on the frozen price series. In the permitted panel, available Indonesian and Malaysian series end on 29 May 2026; available Thai and Vietnamese series end on 1 June 2026. The permitted SCB overlay also ends on 1 June 2026. Thus administrative endpoints align by market in this release, although the implemented rule remains the last valid observation of each security’s actual series.

These endpoints imply that events entering late in 2026 can have short or zero outcome follow-up. Entry before the cutoff does not guarantee 20, 40, 60, or 100 observations. A registry event must still pass technical price, reference, and at-least-one-post-observation predicates to enter MAIN, and an outcome row must retain at least one observation before the next-shock or administrative boundary. Late events are neither extrapolated nor coded as non-recoveries merely because the panel ends. If an unrecovered path reaches the administrative endpoint, it is right censored; if no eligible observation exists, no outcome is defined.

# 7. Estimands

## 7.1 One Path, Four Distinct Questions

Resistance, deterioration, recovery, and stability are distinct path estimands. They are **not required to occur as four mutually exclusive chronological stages**. A path can cross the recovery threshold and later fall to a lower observation before censoring. A path can reach its retained minimum early but recover late. A path can recover and then relapse, or remain recovered through the available relapse window. The estimands share a path and clock, but each summarizes a different feature.

## 7.2 Resistance: Maximum Reference-Relative Loss

For retained observations *P~i~*(1), …, *P~i~*(*c~i~*(*H*)), maximum reference-relative loss is

$$\mathrm{MRL}_i(H)=\min_{1\le h\le c_i(H)}\left[\frac{P_i(h)}{P_i^0}-1\right].$$

MRL is the deepest reference-relative loss over the retained observation path through the applicable horizon or censor boundary. It is not a conventional running-peak maximum drawdown, and it is not truncated at first recovery. A value of zero means the retained path never closes below the reference, and a positive value means every retained close is above it; more negative values indicate a deeper observed loss. The full-path MRL scans all retained observations through the next-shock or administrative boundary, even when first-passage recovery occurred earlier.

This definition resolves a potentially consequential interpretation error. A loss scan that stopped at first recovery would contradict the frozen executable equation. Consequently, a recovered event can later set a new, deeper MRL. Horizon-specific MRL similarly uses the available retained path through *H* or earlier censoring and should be read with its path-support limitation.

## 7.3 Deterioration: Time to First Bottom

Deterioration is the one-based valid-observation index of the first occurrence of the retained-path minimum:

$$T_i^{\min}(H)=\min\left\{h:\ P_i(h)=\min_{1\le k\le c_i(H)}P_i(k),\ 1\le h\le c_i(H)\right\}.$$

Ties use the first minimum. The statistic describes bottom timing on the observed retained path, not an unconstrained global minimum that would have occurred without censoring. A late first bottom may reflect a genuinely gradual decline, a long observed path, or the fact that the path continued after an earlier recovery. It is measured in valid observations, not calendar days.

## 7.4 Recovery: First Passage to the Reference

Recovery is the first valid post-event observation at or above the reference:

$$T_i^{R}=\inf\{h\ge 1:\ P_i(h)\ge P_i^0\}.$$

Equality counts as recovery. If the crossing is observed before the applicable boundary, the event time is *T~i~^R^*. If no crossing is observed, duration is the last retained observation and the record is right censored. Recovery is a first-passage estimand: it does not assert that the price remains above the reference, that losses were shallow, or that an investor earned an abnormal return. Because the scan begins at observation 1, *T~i~^R^* = 1 whenever the first post-event close is at or above the reference, including paths that are never observed below it. "Recovery" therefore denotes the first observed close at or above the pre-event reference, not necessarily the repair of an observed loss.

Kaplan–Meier recovery at horizon *H* is one minus the estimated probability of remaining not yet recovered through the valid-observation clock \[9\]:

$$\widehat{\mathrm{Rec}}(H)=1-\hat S(H),\qquad \hat S(H)=\prod_{u_j\le H}\left(1-\frac{d_j}{r_j}\right),$$

where *u~j~* are the distinct observed recovery times, *d~j~* the recoveries at *u~j~*, and *r~j~* the paths with observed duration of at least *u~j~*. Censoring before *H* is incomplete information, not failure. The frozen horizon-risk field counts paths with observed duration of at least *H*, corresponding to the number at risk immediately before observation *H* is processed. At *H* = 60, one path is censored exactly at 60; therefore three paths are at risk immediately before processing observation 60, while only two remain afterward. Table 5 uses this convention consistently.

## 7.5 Restricted Mean Not-Yet-Recovered Time

RMST100 is the area under the Kaplan–Meier not-yet-recovered step function through 100 valid observations \[10\]:

$$\mathrm{RMST}_{100}=\int_0^{100}\hat S(u)\,du .$$

Its unit is valid observations. Because the step function equals one on \[0, 1), every path contributes at least one unit, so RMST100 estimates the restricted mean of min(*T~i~^R^*, 100) and is bounded below by one. Larger RMST100 means more accumulated time in the not-yet-recovered state through the horizon. It is reported only where risk support reaches 100 under the frozen rule. The overall, STRICT, isolated-shock, and Vietnam rows meet their recorded support conditions; unsupported market-specific RMST cells remain blank rather than being replaced with arithmetic means.

## 7.6 Stability and Relapse

Stability is evaluated only after observed recovery. The MAIN relapse event is the first subsequent valid observation strictly below 0.95 × *P~i~^0^* within 20 observations after recovery. Equality to 95% is not a breach. The recovery observation itself is not part of the relapse window. A recovered path enters the relapse denominator if a breach is observed or if all 20 post-recovery observations are available without a breach.

A recovered event with no observed breach but fewer than 20 post-recovery observations is follow-up censored and excluded from the relapse denominator. An unrecovered event is never labeled stable or relapsed. This denominator discipline prevents incomplete follow-up from being coded as successful stability. It also reinforces why recovery and stability cannot be collapsed into a single binary outcome.

## 7.7 Uncertainty

The frozen Kaplan–Meier routine outputs pointwise 95% confidence limits based on Greenwood's variance with the complementary log-log transformation:

$$\hat S(H)^{\exp(\pm z_{0.975}\hat\sigma_H)},\qquad \hat\sigma_H^2=\frac{\sum_{u_j\le H} d_j/[r_j(r_j-d_j)]}{\left[\log \hat S(H)\right]^2}.$$

An audit of the frozen curve file found that the routine collapses the interval to zero width at times where only censoring occurs (observations 30, 38, and 60 in MAIN), instead of carrying forward the interval from the last recovery time. The intervals reported in this paper apply the standard carry-forward convention; they are identical to the frozen values at every recovery time and were independently reproduced with a third-party implementation (lifelines 0.30.3). They are pointwise, not simultaneous, and they treat event paths as independent. Because 12 securities contribute recurrent events, these intervals are likely too narrow, and they should be read as approximate. No uncertainty measure was prespecified for MRL quantiles, bottom timing, RMST100, relapse proportions, or market rows; those quantities remain descriptive point estimates, and no post-outcome resampling procedure is introduced for them.

# 8. Final Analytical Cohorts

The sample flow separates registry validity, technical validity, and outcome eligibility. The audited registry has 107 primary shocks. Three rows fail technical MAIN because no permitted price series is available: Indonesia’s WSKT event dated 30 May 2024, Thailand’s GULF event dated 1 April 2025, and Thailand’s INTUCH event dated 10 February 2025. For each, the unavailable series also prevents a valid reference and post-event follow-up. These are three event-level exclusions with one compound frozen reason each, not nine separate exclusions.

Technical MAIN contains 104 events. It requires an audited canonical primary, a valid point-in-time event and security, a deterministic effective session, a permitted price series, a strictly pre-event reference within the MAIN staleness ceiling, at least one valid post-event observation in the administrative series, an available censor plan, and acceptable frozen corporate-action handling. Technical STRICT is an evidence-sensitivity subset that also requires stricter semantic confirmation, terminality of the event cell, no next primary within 100 valid observations, READY price quality without warning, and reference staleness no greater than one session. STRICT contains 20 events and is not selected on outcomes.

Outcome eligibility then applies the price-integrity and retained-clock rules. Forty-one unresolved rights rows (all Vietnamese) and six zero-retained-clock non-rights events (two Indonesian, two Vietnamese, one Malaysian, and one Thai) are excluded from technical MAIN, leaving 57 outcome-eligible MAIN events. The analogous STRICT path leaves 16 outcome-eligible events. No exclusion reason overlaps within the flow. The rights exclusion therefore falls almost entirely on Vietnam, whose 58 technical MAIN events yield 15 outcome events.

Table: Table 2. Publication sample flow

| Stage | Events remaining | Change | Frozen reason |
|:--------------------------|:-----------:|:----------------:|:------------------------------------------|
| Frozen PRIMARY\_SHOCK registry | 107 | — | Frozen canonical primaries (40 securities) |
| Technical MAIN | 104 | −3 | No permitted series: WSKT, GULF, INTUCH |
| Less: unresolved rights rows | 63 | −41 | Rights terms insufficient for economic adjustment (all Vietnamese) |
| Less: zero-clock non-rights rows | 57 | −6 | No observation before next primary |
| Outcome-eligible MAIN | 57 | −47 from technical MAIN | Non-rights integrity and clock pass (33 securities) |

Table: Table 3. Frozen cohorts by observed market sample

| Cohort | Indonesia | Malaysia | Thailand | Vietnam | Total |
|:---|:---:|:---:|:---:|:---:|:---:|
| Primary registry | 11 | 2 | 36 | 58 | 107 |
| Technical MAIN | 10 | 2 | 34 | 58 | 104 |
| Technical STRICT | 3 | 1 | 2 | 14 | 20 |
| Outcome-eligible MAIN | 8 | 1 | 33 | 15 | 57 |
| Outcome-eligible STRICT | 3 | 1 | 2 | 10 | 16 |

Malaysia contributes one MAIN outcome row. It is retained as a descriptive event because it passes every frozen rule, but it cannot support a standalone Malaysian Kaplan–Meier curve, a market coefficient, or national-market inference. Vietnam’s 15 outcomes similarly describe the selected 43-security branch rather than a census of Vietnamese equities.

Table 3B reports the frozen event-family and registry-sign composition of the 57 outcome events. These are pre-outcome registry fields. Merger, acquisition, and takeover families account for 19 events, and only 11 events carry a NEGATIVE registry sign, which bears directly on how the recovery estimand should be read (Section 11).

Table: Table 3B. Frozen event-family and registry-sign composition of the 57 MAIN outcome events

| Frozen event family | Events | Frozen registry sign | Events |
|:----------------------------------------------|:---------:|:------------------------|:---------:|
| M\_AND\_A | 11 | NEGATIVE | 11 |
| SUSPENSION\_LISTING | 11 | POSITIVE | 5 |
| CAPITAL\_ACTION | 8 | CONTEXT\_DEPENDENT | 15 |
| FORMAL\_MERGER\_OR\_TAKEOVER | 8 | NOT\_ASSESSABLE | 26 |
| LEGAL\_LITIGATION | 5 | | |
| REGULATORY\_SANCTION\_OR\_PENALTY | 4 | | |
| DEFAULT\_DISTRESS | 3 | | |
| CREDIT\_EVENT; CAPITAL\_REDUCTION | 2; 2 | | |
| CYBER\_TECHNICAL; REGULATORY; PLANT\_FIRE\_OR\_EXPLOSION | 1; 1; 1 | | |
| Total | 57 | Total | 57 |

# 9. Empirical Results

All results in this section are reconciled to the frozen empirical release and were independently reproduced from the frozen price panel (Data and Reproducibility Statement). Kaplan–Meier recovery estimates are accompanied by approximate pointwise 95% confidence intervals (CIs; Section 7.7); all other quantities are descriptive point estimates. Percentages are rounded to two decimal places in tables and prose.

## 9.1 Resistance

Horizon-specific MAIN median MRL becomes progressively more negative as more of the retained path is admitted: −2.07% at 20 observations, −3.75% at 40, −5.08% at 60, and −6.99% at 100. Full-path median MRL is −14.74%, with interquartile range −30.76% to −1.60%. The difference between horizon and full-path summaries is expected because the full path can extend beyond 100 observations and, crucially, continues after first recovery until the applicable censor boundary. Eleven of the 57 paths never close below the reference over the full retained path (six of them are the stale-price THAI paths of Section 5.4).

Table: Table 4. MAIN resistance by retained-path horizon

| Horizon | Initial N | Median MRL |
|:---|:---:|:---:|
| 20 | 57 | −2.07% |
| 40 | 57 | −3.75% |
| 60 | 57 | −5.08% |
| 100 | 57 | −6.99% |
| Full retained path | 57 | −14.74% |

These values should not be read as a monotone trajectory for a typical single event. Each horizon statistic is the median of event-level minima over a differently truncated path. Nor do they measure abnormal performance or realizable strategy returns. They show that later observations contain additional downside for enough paths to deepen the cross-event median.

![Figure 2. Distribution of full-path maximum reference-relative loss (MRL) across observed study samples. Malaysia contributes N = 1 and therefore does not support distributional interpretation. The Thailand sample includes six THAI paths with MRL exactly zero produced by stale suspended-security prices (Section 5.4).](FIG2_SAMPLE_MRL_FROZEN.png){width=6in}

## 9.2 Deterioration

The median time to the first full-path bottom is 64 valid observations, with interquartile range 3 to 160. This broad distribution illustrates why immediate response and eventual depth are separate. Some paths set their retained minimum almost immediately, while others reach a lower observation much later. Because the statistic scans the full retained path, late bottoms can occur after a first-passage recovery.

Bottom timing is conditional on the observation boundary. A next primary may censor an issuer before a later minimum could be seen, while another security may remain observable to the administrative endpoint. The result therefore describes the first minimum of what was retained, not a counterfactual terminal bottom in an uncontaminated infinite path. It is nonetheless useful because the same deterministic retention rule is applied to every event.

## 9.3 Recovery

The Kaplan–Meier recovery estimates are 89.05% (95% CI, 79.28%–95.54%) by 20 observations, unchanged at 40, and 91.79% (82.00%–97.38%) by both 60 and 100. Fifty events recover by 20, 50 by 40, and 51 by 60 and 100. Censored-before-horizon counts are one, three, three, and four. These figures treat censoring as incomplete information rather than non-recovery.

The early recovery mass is concentrated at the first observation. Thirty-one of the 57 paths (54.39%) close at or above the reference at observation 1, so the Kaplan–Meier estimate already reaches 54.39% at the first post-event observation. Recovery@20 therefore mainly reflects how many paths were not below the reference when the post-event path began, rather than how quickly observed losses were repaired.

Table: Table 5. MAIN recovery and discrete horizon support

| Horizon H | At risk immediately before H | Recovered by H | Censored before H | KM Recovery@H | Pointwise 95% CI |
|:---|:---:|:---:|:---:|:---:|:---:|
| 20 | 6 | 50 | 1 | 89.05% | 79.28%–95.54% |
| 40 | 4 | 50 | 3 | 89.05% | 79.28%–95.54% |
| 60 | 3 | 51 | 3 | 91.79% | 82.00%–97.38% |
| 100 | 2 | 51 | 4 | 91.79% | 82.00%–97.38% |

The horizon support column is deliberately labeled “at risk immediately before H.” It is generated by observed\_duration\_full ≥ H. No recovery occurs exactly at a listed horizon. One censoring occurs exactly at 60, so three paths are at risk immediately before processing observation 60 and two remain afterward. Relabeling the frozen value as “remaining after H” would therefore be incorrect. Confidence intervals use the carry-forward convention of Section 7.7; the frozen curve file reports a zero-width interval at observation 60, which is an implementation artifact rather than a statement of certainty.

The recovery estimates are high relative to the deep full-path MRL, but those facts are not contradictory. First passage can occur early even when a later decline becomes the deepest loss. A path that is at or above the reference on observation 1 counts as recovered at 1; if it falls sharply on observation 80, full-path MRL records that later loss. Recovery@20 therefore answers whether a crossing occurred, not whether the entire path was shallow or stable.

## 9.4 Kaplan–Meier and RMST

Full follow-up contains 53 observed recoveries and four right-censored paths. Of the four censored paths, three end at a next-primary boundary and one at the administrative series endpoint. The Kaplan–Meier curve plots the estimated probability of remaining not yet recovered. It falls rapidly because many crossings occur early, then retains a small tail of unrecovered risk.

![Figure 3. Kaplan–Meier estimate of the probability of remaining not yet recovered in the MAIN cohort. The shaded band is the pointwise 95% Greenwood log-log interval with the carry-forward convention of Section 7.7; it assumes independent event paths and is therefore approximate. Tick marks denote censoring. The dashed line is the post-hoc audit sensitivity of Section 10.2. The figure is regenerated from the independently reproduced event-level outcomes; the earlier rendering showed an interval that vanished between observations 30 and 56 because of the frozen routine's censoring-time defect.](FIG3_KM_MAIN_REVISED.png){width=6in}

Risk support reaches 100 observations under the frozen rule, permitting RMST100 of 12.70 valid observations. This is the area under the not-yet-recovered curve through 100, not the median or arithmetic mean of observed recovery times. Although the frozen support criterion permits RMST100, only two paths remain at risk immediately before observation 100; both are Vietnamese and both recover at observation 233, and one of them carries a family label contradicted by its headline (Section 10.2). The tail of the estimate should therefore be interpreted cautiously. The estimate is descriptive because the frozen release does not contain an RMST standard error or confidence interval.

## 9.5 Stability and Relapse

Forty-eight recovered paths have adequate relapse ascertainment: either an observed breach below 95% of the reference or a complete 20-observation post-recovery window without a breach. Eleven relapse, giving 11/48 = 22.92%. Thirty-seven have complete no-relapse follow-up. Five additional recovered events have shorter non-breach follow-up and are excluded from the denominator; four unrecovered events are never relapse eligible.

The relapse result demonstrates why first passage is not stability. A path can satisfy recovery at one observation and return below the stability threshold soon afterward. Conversely, not observing relapse in a short incomplete follow-up is not evidence of stability. The denominator rule makes the latter state explicit rather than silently coding it as no relapse.

## 9.6 Sample-Conditional Heterogeneity

Market rows describe observed study samples under asymmetric branch definitions. Indonesia has eight outcome events, Malaysia one, Thailand 33, and Vietnam 15. For Indonesia, Thailand, and Vietnam, KM Recovery@100 is 100.00%, 93.47%, and 86.67%, respectively. Malaysia’s sole outcome event recovered by both 20 and 100 observations and is reported as 1/1 rather than as a percentage to avoid implying a distributional estimate. Median full MRL is −20.84%, −46.14%, −7.65%, and −18.25% for Indonesia, Malaysia, Thailand, and Vietnam, respectively. These figures are not national-market rankings and should not be compared as if the sampling frames were exchangeable. The Thailand row is particularly fragile: 16 of its 33 events carry an audit flag (six stale-price THAI paths and ten warrant-expiry notices), and nine Thai paths never close below the reference.

Table: Table 6. Descriptive results by observed study sample

| Sample | N | Risk at 20 | Rec.@20 | Rec.@100 | Median MRL | Relapse |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| Indonesia | 8 | 0 | 100.00% | 100.00% | −20.84% | 1/6 (16.67%) |
| Malaysia subset | 1 | 0 | 1/1 | 1/1 | −46.14% | 1/1 |
| Thailand | 33 | 4 | 86.95% | 93.47% | −7.65% | 8/26 (30.77%) |
| Vietnam subset | 15 | 2 | 86.67% | 86.67% | −18.25% | 1/15 (6.67%) |

*Malaysia contributes a single outcome-eligible event. Recovery and relapse are therefore reported as counts (1/1), not percentages; N=1 precludes distributional or market-level interpretation. Vietnam has more events, but its 43-security branch remains selected on complete recent disclosure enumerability. The table is retained to expose composition rather than invite league-table interpretation. Confidence intervals are not shown for market rows because of their small and dependent samples.*

# 10. Sensitivity Analyses

## 10.1 Prespecified Cohort Sensitivities

The STRICT sensitivity contains 16 outcome-eligible events: three Indonesian, one Malaysian, two Thai, and 10 Vietnamese events. All 16 recover during full follow-up. Recovery@20, @40, @60, and @100 are each 87.50% (95% CI, 67.20%–97.93%). Median full MRL is −23.66%, RMST100 is 15.19 valid observations, and relapse occurs in 2/15 adequately ascertained recovered paths (13.33%). STRICT is an evidence and isolation sensitivity; it is not an outcome-selected “better” sample.

The isolated-shock sensitivity contains 39 events without a next primary within 100 valid observations. Thirty-eight recover and one is right censored. Recovery@20 and @40 are 89.74% (78.02%–96.74%); Recovery@60 and @100 are 92.31% (81.34%–98.01%). Median full MRL is −22.29%, RMST100 is 11.41 observations, and relapse occurs in 10/37 (27.03%). Its broad similarity in recovery probability does not prove that MAIN next-shock censoring is noninformative; it only describes the prespecified isolated subset. The overlapping confidence intervals likewise do not establish equivalence between cohorts.

Table: Table 7A. Frozen cohort sensitivities: recovery

| Analysis | N | Recoveries | Rec.@20 | Rec.@40 | Rec.@60 | Rec.@100 |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| MAIN | 57 | 53 | 89.05% | 89.05% | 91.79% | 91.79% |
| STRICT | 16 | 16 | 87.50% | 87.50% | 87.50% | 87.50% |
| Isolated shock 100 | 39 | 38 | 89.74% | 89.74% | 92.31% | 92.31% |

Table: Table 7B. Frozen cohort sensitivities: depth, duration, and stability

| Analysis | Median full MRL | RMST100 | Relapse |
|:---|:---:|:---:|:---:|
| MAIN | −14.74% | 12.70 | 11/48 (22.92%) |
| STRICT | −23.66% | 15.19 | 2/15 (13.33%) |
| Isolated shock 100 | −22.29% | 11.41 | 10/37 (27.03%) |

The frozen rights-excluded sensitivity is identical to MAIN because unresolved rights rows were removed before the outcome cohort was sealed. This identity is a design fact, not an empirical robustness victory. Event-family strata in the frozen supplement remain descriptive and sparse. The manuscript does not promote a favorable family row to replace MAIN, does not add a multiplicity procedure, and does not force a market or family regression.

The model-adequacy audit records 12 securities with recurrent events, one Malaysian outcome row, and five event-family strata with fewer than three rows. A dependence-aware clustered model is not stably supported, and proportional-hazards or distributional diagnostics cannot be reported for a model that was not fit. Cox and accelerated-failure-time statuses therefore remain NOT\_RUN\_INSUFFICIENT\_SUPPORT. The manuscript does not treat model nonexecution as missing work; it is the prespecified scientific response to inadequate support. This restraint is consistent with recurrent-event dependence and proportional-hazards considerations in \[7\], \[11\].

## 10.2 Post-Hoc Audit Sensitivity

An independent audit screened the 57 outcome events with rules that use only headline text, registry fields, and price-series integrity, never losses or recoveries. It flagged 18 events (16 Thai, one Indonesian, one Vietnamese): six THAI paths with stale constant prices and zero volume at the reference (Section 5.4); ten Thai notices of trading suspension and termination of listing of expiring warrants (for example, BTS-W7, KKP-W5, and TTB-W1), which concern the warrant rather than a suspension of the issuer's shares (one of these ten is a re-posted duplicate of a VGI notice published three days earlier); one Vietnamese event (NVL, 19 June 2024) whose headline is a board resolution approving borrowings but whose frozen family is PLANT\_FIRE\_OR\_EXPLOSION; and the Indonesian TOWR rights-issue notice of Section 5.3. The flags and their evidence are released with the audit materials.

This sensitivity was defined after the frozen outcomes had been inspected and is therefore exploratory. It does not replace MAIN, and the remaining 39 events have not been re-adjudicated by a human expert. With that qualification, excluding the 18 flagged events gives Recovery@20, @40, @60, and @100 of 89.74% (95% CI, 78.02%–96.74%), a median full MRL of −17.60% (interquartile range, −28.18% to −3.05%), a median first-bottom time of 64 observations, an RMST100 of 13.64 observations, and relapse in 8/32 (25.00%). Nineteen of the 39 paths (48.72%) still close at or above the reference at observation 1. Excluding only the six stale-price paths gives Recovery@100 of 90.82% (80.07%–97.09%), a median full MRL of −18.01%, and relapse in 11/43 (25.58%). The qualitative pattern—high first-passage recovery together with a substantial full-path loss and frequent relapse—survives these exclusions, while the exact MAIN magnitudes depend on the flagged events.

Table: Table 7C. Post-hoc audit sensitivity (exploratory; not prespecified)

| Analysis | N | Recoveries | Rec.@20 | Rec.@100 (95% CI) | Median full MRL | RMST100 | Relapse |
|:--------------|:---:|:----------:|:--------:|:------------------:|:---------:|:--------:|:-------------:|
| MAIN (frozen) | 57 | 53 | 89.05% | 91.79% (82.00–97.38) | −14.74% | 12.70 | 11/48 (22.92%) |
| Excluding stale-price paths | 51 | 47 | 87.76% | 90.82% (80.07–97.09) | −18.01% | 14.07 | 11/43 (25.58%) |
| Excluding all 18 flagged events | 39 | 36 | 89.74% | 89.74% (78.02–96.74) | −17.60% | 13.64 | 8/32 (25.00%) |

![Figure 4. Recovery@100 across cohorts. Error bars are approximate pointwise 95% Greenwood log-log intervals that assume independent event paths. The first three cohorts are prespecified; the post-hoc audit sensitivity is exploratory. Values are descriptive summaries and are not model-based comparative estimates.](FIG4_SENSITIVITIES_REVISED.png){width=6in}

# 11. Discussion

The empirical results show why loss depth, bottom timing, first-passage recovery, and post-recovery stability should remain separate. The Kaplan–Meier Recovery@20 estimate is high, at 89.05%, yet full-path median MRL is −14.74% and the lower quartile is −30.76%. A first crossing can occur before a later deep loss. The data therefore do not support the intuitive but false shortcut that rapid recovery implies shallow exposure.

The recovery estimand must also be read in light of what a primary shock is. The ontology selects material disclosures, not adverse ones: merger, acquisition, and takeover notices make up a third of the outcome cohort, and only 11 of 57 events carry a NEGATIVE registry sign. Combined with the exclusion of the event session from the path, this explains why more than half of the paths are at or above the reference at the first post-event observation. For these paths, "recovery" is a statement that no loss was observed at the start of the path, not that a loss was repaired. A reader interested specifically in recovery from adverse news would need a signed event definition, which this frozen design does not provide; restricting the present cohort by sign after inspecting outcomes would be post hoc.

MRL and recovery differ in both stopping rule and object. Recovery stops conceptually at the first observation satisfying *P~i~*(*h*) ≥ *P~i~^0^*, while full-path MRL continues to inspect retained observations through the next-shock or administrative boundary. That code-equation parity is central to interpretation. An early recovered path can later reach a lower observation, contribute a severe full-path MRL, and perhaps relapse below 95% of the reference. The four estimands are linked descriptions of one path, not stages that permanently move from damage to healing.

Bottom timing adds information that neither MRL nor recovery contains. A loss of a given depth reached on observation 3 represents a different observed evolution from the same depth reached on observation 160. The wide first-bottom interquartile range of 3 to 160 suggests substantial path-shape heterogeneity. Yet the timing statistic must remain conditional on retention: next-shock censoring can hide later bottoms, and longer administratively observed paths have more opportunity to set a new minimum.

The relapse result separates threshold crossing from persistence. Eleven of 48 adequately followed recovered events fall strictly below 95% of the reference within 20 subsequent observations. A recovery label therefore should not be used as shorthand for restored stability. At the same time, five recovered paths have insufficient non-breach follow-up and cannot be declared stable. This explicit censoring of relapse ascertainment prevents an optimistic bias from incomplete post-recovery observation.

Next-shock censoring is substantively plausible and statistically uncomfortable. A later primary shock may reflect continuing issuer distress, restructuring, litigation, or other conditions related to the earlier path. If so, censoring is informative. MAIN uses the deterministic boundary because attributing post-second-shock prices to the first event would be worse, but the boundary does not make missing future paths random. The isolated-shock sensitivity offers a transparent comparison, not a cure or proof of independence.

The valid-observation clock is similarly a tradeoff. It avoids inventing prices during suspension, missing data, or non-trading days and keeps every equation aligned with executable observations. However, 20 valid observations can span different calendar durations across securities. RMST100 is therefore an observation-time summary, not a calendar-time welfare measure. Readers should not translate it mechanically into weeks without the market calendar and the security’s actual observation pattern. The clock is only as valid as the panel's notion of a valid observation: the THAI paths show that a provider-carried constant close during a suspension can enter the clock as if it were a traded price.

The cross-sample rows illustrate composition more than geography. Indonesia and Thailand use full recent observable branches, whereas Malaysia and Vietnam use observability-selected subsets. Event-family mix, issuer mix, archive completeness, and follow-up support differ. Pooling is still useful for describing the 57 frozen paths, but it does not create equal national-market evidence. A formal ranking would require representative, comparable sampling frames and much stronger uncertainty support.

Pre-outcome selection protects internal credibility in a limited but meaningful way. The cohort was not chosen because losses were deep, recoveries fast, or sensitivities favorable. Observation dates and availability were used to enforce feasible measurement, while direction and magnitude remained prohibited. This is stronger than an undocumented retrospective filter, but it does not remove selection on disclosure observability, price availability, corporate-action resolvability, or retained-clock length. Nor does it guarantee classification validity: the audit shows that a fail-closed, provenance-preserving automated pipeline still admitted warrant-expiry notices, insider-trading notices, duplicates, and a mislabeled family. Outcome blindness and semantic validity are separate properties, and the former is no substitute for human review of the latter.

The uncertainty reported here is deliberately limited. Pointwise Kaplan–Meier intervals were produced by the frozen routine and are reported with a corrected carry-forward convention, but they ignore within-security dependence and are not simultaneous bands. Apparent differences—especially market rows with small N—must not be treated as statistically resolved. No bootstrap procedure was prespecified in the frozen analysis, so adding one after outcome inspection would alter the inferential design. The appropriate response is transparent descriptive labeling and an explicit limitation, not retrofitted precision.

Finally, no outcome here is a causal effect or a trading signal. The reference is a pre-event price, not a counterfactual no-event price. Market-wide information, issuer fundamentals, liquidity, and other disclosures continue to arrive. No abnormal-return model, transaction costs, portfolio construction, capacity, or implementability analysis is present. Consequently, the results describe observed paths following frozen registry shocks and cannot establish alpha, profitability, or an investable strategy.

# 12. Limitations

First, the original Malaysian disclosure context is incomplete. Only 30 of 129 recent security-period cells are terminal, and the analysis uses the 10 securities whose three recent cells are all terminal. This is a strong observable-subset selection. The one outcome-eligible Malaysian event is descriptive only and cannot represent the national market.

Second, the original Vietnamese recent universe is incomplete. It has 158 terminal cells and 28 unresolved cells among 186. Requiring all three recent cells retains 43 of 62 securities. The rule is fixed before outcomes, but it favors issuers with more enumerable disclosure histories and limits external validity.

Third, market sampling is asymmetric. Indonesia and Thailand contribute full recent observable branches, while Malaysia and Vietnam contribute selected branches. Security counts, event counts, event-family composition, and outcome support differ. No national-market ranking follows from pooled or market-specific rows.

Fourth, event entry ends exactly on 1 June 2026. The title and prose retain that date rather than “2026H1.” Events after the cutoff are not focal entries, although a legitimate later primary may delimit contamination for an earlier event.

Fifth, outcome follow-up is administratively limited. Frozen permitted series end on 29 May 2026 in Indonesia and Malaysia and 1 June 2026 in Thailand and Vietnam. Late-entry events can therefore have short or zero follow-up, and no extrapolation is allowed. The effective window differs from the entry window and from a complete half-year.

Sixth, 41 unresolved rights rows, all Vietnamese, are excluded from outcomes. Their event status is preserved, but complete authoritative terms are unavailable for a defensible economic ex-rights adjustment. This exclusion changes the empirical event-family mix and means MAIN outcomes do not describe rights-offering paths. The concern is the same ex-rights economic comparability problem described in the rights-offering literature \[12\]. In addition, most of these rows are insider or related-party rights-trading notices or duplicate notices rather than distinct issuer-level offerings (Section 4.4).

Seventh, six non-rights technical MAIN rows are excluded because the next-primary clock retains zero valid observations. This is not a result-based exclusion, but it removes tightly clustered shocks for which the earlier event has no separable price path.

Eighth, next-shock censoring may be informative. Recurrent primary shocks can be related to issuer condition. The deterministic boundary prevents contamination but does not guarantee independent censoring, and the isolated-shock sensitivity cannot establish that the assumption holds. This limitation follows directly from recurrent-event and censoring considerations \[7\], \[9\].

Ninth, price semantics remain provider and corporate-action dependent. Yahoo adjusted closes are used for Indonesia, Malaysia, and Thailand, with a permitted SCB overlay, while Vietnam uses vendor-normalized VCI closes. Recorded adjustment flags do not prove shareholder-total-return equivalence for every corporate action. Fail-closed rights treatment reduces one risk but does not eliminate all continuity concerns. Source-specific database quality and provider adjustment semantics therefore remain material to interpretation \[8\], \[21\], \[22\]. Concretely, the frozen safe-for-recovery flag admitted six stale-price paths for a suspended security.

Tenth, multilingual semantic validation is AI assisted rather than a human gold standard. The bilingual bridge, evidence retention, negative controls, and adversarial roles improve traceability, but automated procedures can share blind spots. The study does not claim human adjudication or population-level annotation accuracy. Corpus and inter-coder methodology likewise caution against treating automated agreement as ground truth \[15\], \[16\]. The audit documents classification and canonicalization errors in both languages (Sections 4.4 and 10.2); the registry should not be reused as a validated event dataset without human re-adjudication.

Eleventh, uncertainty reporting is limited. Only pointwise Kaplan–Meier intervals are available; they rely on an independence assumption that recurrent events violate, and the frozen routine's censoring-time defect had to be corrected. No uncertainty measure exists for MRL, bottom timing, RMST100, or relapse. The estimates are therefore descriptive, and small differences should not be overinterpreted.

Twelfth, the observation clock counts valid price observations rather than calendar time. Suspensions and missing observations are not synthesized by the outcome code, but the panel itself can carry stale values (Section 5.4). Equal observation horizons can cover different elapsed durations, which limits direct calendar-time interpretation.

Thirteenth, the observational design cannot isolate the causal effect of a disclosure. Confounding information, endogenous disclosure timing, market movements, and issuer-specific developments remain. The reference-relative path is not an abnormal-return counterfactual. This boundary is consistent with the distinction between descriptive event-time measurement and causal abnormal-return attribution in the event-study literature \[1\]–\[4\].

Fourteenth, the study makes no alpha, profitability, or trading conclusion. It contains no transaction costs, execution assumptions, capacity model, portfolio rule, or prospective test. A price crossing or loss estimate is not evidence of an implementable strategy.

Fifteenth, primary shocks are unsigned. Because the ontology selects materiality rather than direction, the recovery estimand mixes paths that fell and recovered with paths that never fell, and its magnitude cannot be interpreted as resilience to adverse news.

Sixteenth, the post-hoc audit sensitivity is exploratory. Its exclusion rules were defined after outcomes had been seen, and the 39 retained events have not been independently re-adjudicated.

Finally, Cox and accelerated-failure-time models are not reported because the frozen adequacy audit finds sparse asymmetric market and event-family support plus recurrent-event dependence that is not stably accommodated. Model nonexecution limits conditional comparisons but avoids unsupported coefficients and unverified diagnostics.

# 13. Conclusion

This manuscript reports a frozen descriptive analysis of post-shock price paths in four ASEAN equity-market study samples. The analytical scope contains 196 securities and 588/588 terminal recent cells. A 107-event frozen primary registry yields 104 technical MAIN events and 57 outcome-eligible MAIN paths from 33 securities after 41 unresolved rights rows and six zero-retained-clock non-rights rows are excluded. The outcome cohort is fixed by observability, technical feasibility, and price-integrity rules rather than observed direction or magnitude.

The results separate four features that a single return window cannot represent. Full-path median MRL is −14.74%, the median first bottom occurs at 64 valid observations, Kaplan–Meier Recovery@100 is 91.79% (approximate 95% CI, 82.00%–97.38%), RMST100 is 12.70 observations, and 11/48 adequately followed recovered paths relapse below 95% of the reference. High early recovery coexists with deep later loss because MRL continues through the retained boundary after first passage. Recovery is therefore not stability, and the four estimands are not mandatory sequential stages. Because more than half of the paths are at or above the reference from the first observation, high first-passage recovery mostly reflects the absence of an initial observed loss in an unsigned event population.

An independent audit reproduced every outcome from the frozen price panel but found that 18 of the 57 outcome events carry objective integrity defects and that most excluded rights-related rows were misclassified insider-trading or duplicate notices. Excluding the flagged events in an exploratory sensitivity leaves the qualitative pattern intact (Recovery@100 89.74%, median full-path MRL −17.60%) but changes the magnitudes. Interpretation remains conditional. The Malaysian and Vietnamese branches are observable subsets, follow-up ends no later than 29 May or 1 June 2026, depending on the market, next-shock censoring may be informative, and the available uncertainty intervals are pointwise and ignore within-security dependence. The findings do not rank national markets and do not identify causal effects, alpha, profitability, or trading strategies.

The main contribution is an auditable empirical measurement architecture: exact event entry, terminal-cell sampling, multilingual and adversarial registry validation, market-local effective sessions, strictly pre-event references, source-specific price integrity, deterministic contamination boundaries, and distinct path estimands. The audit shows both the value and the limit of that architecture: because every input and rule was preserved, the defects could be located and their influence bounded; but auditability did not by itself prevent them. Signed event definitions, trading-activity screens on reference and path prices, and human adjudication of registry classifications are the necessary next steps before the registry is reused or the results are generalized.

# Data and Reproducibility Statement

The quantitative source of truth is the frozen final scientific release archived with the study materials. It contains the 196-security universe, 588-cell census, 107-event registry, event order and next-shock map, technical MAIN and STRICT cohorts, price-integrity audits, outcome-eligible cohorts, 57 event-level outcomes, horizon and market results, sensitivity results, Kaplan–Meier outputs, model-adequacy audit, figures, checksums, and release gates. The revised manuscript is additive and does not modify the frozen scientific release.

All 50 checksummed files of the frozen release were verified against its SHA-256 manifest. An independent re-implementation, which does not import the project code, rebuilt all 57 event paths from the frozen four-market price panel and the SCB overlay and reproduced every event-level field (reference price, retained length, horizon and full-path MRL, first-bottom index, recovery time, censoring reason, and relapse status) with zero mismatches, as well as every Kaplan–Meier, RMST, median, relapse, market, and sensitivity value reported here. Effective-session mapping, reference sessions, staleness, and the *a~i~* and *n~i~* clock counts were re-derived independently for all 104 technical MAIN events, also with zero mismatches. Upstream stages—disclosure enumeration, semantic classification, and canonicalization—were checked for internal count consistency and by headline inspection but were not re-executed. The audit scripts, logs, event-level integrity flags, and reproduced outputs are archived with the revision materials. Raw vendor prices and full source captures are not redistributed. Tables and equations remain editable in Word, figures are embedded, and the author version uses a single-column A4 layout.

# References

\[1\] J. Y. Campbell, A. W. Lo, and A. C. MacKinlay, *The Econometrics of Financial Markets*. Princeton, NJ, USA: Princeton University Press, 1997, doi: 10.1515/9781400830213.

\[2\] A. C. MacKinlay, “Event studies in economics and finance,” *Journal of Economic Literature*, vol. 35, no. 1, pp. 13–39, 1997.

\[3\] S. J. Brown and J. B. Warner, “Using daily stock returns: The case of event studies,” *Journal of Financial Economics*, vol. 14, no. 1, pp. 3–31, 1985, doi: 10.1016/0304-405X(85)90042-X.

\[4\] S. P. Kothari and J. B. Warner, “Econometrics of event studies,” in *Handbook of Empirical Corporate Finance*, vol. 1, B. E. Eckbo, Ed. Amsterdam, The Netherlands: Elsevier, 2007, pp. 3–36, doi: 10.1016/B978-0-444-53265-7.50015-9.

\[5\] S. J. Brown, W. N. Goetzmann, R. G. Ibbotson, and S. A. Ross, “Survivorship bias in performance studies,” *The Review of Financial Studies*, vol. 5, no. 4, pp. 553–580, 1992, doi: 10.1093/rfs/5.4.553.

\[6\] T. Shumway, “The delisting bias in CRSP data,” *The Journal of Finance*, vol. 52, no. 1, pp. 327–340, 1997, doi: 10.1111/j.1540-6261.1997.tb03818.x.

\[7\] P. K. Andersen and R. D. Gill, “Cox’s regression model for counting processes: A large sample study,” *The Annals of Statistics*, vol. 10, no. 4, pp. 1100–1120, 1982, doi: 10.1214/aos/1176345976.

\[8\] O. S. Ince and R. B. Porter, “Individual equity return data from Thomson Datastream: Handle with care!,” *Journal of Financial Research*, vol. 29, no. 4, pp. 463–479, 2006, doi: 10.1111/j.1475-6803.2006.00189.x.

\[9\] E. L. Kaplan and P. Meier, “Nonparametric estimation from incomplete observations,” *Journal of the American Statistical Association*, vol. 53, no. 282, pp. 457–481, 1958, doi: 10.1080/01621459.1958.10501452.

\[10\] P. Royston and M. K. B. Parmar, “Restricted mean survival time: An alternative to the hazard ratio for the design and analysis of randomized trials with a time-to-event outcome,” *BMC Medical Research Methodology*, vol. 13, Art. no. 152, 2013, doi: 10.1186/1471-2288-13-152.

\[11\] D. R. Cox, “Regression models and life-tables,” *Journal of the Royal Statistical Society: Series B (Methodological)*, vol. 34, no. 2, pp. 187–202, 1972, doi: 10.1111/j.2517-6161.1972.tb00899.x.

\[12\] B. E. Eckbo and R. W. Masulis, “Adverse selection and the rights offer paradox,” *Journal of Financial Economics*, vol. 32, no. 3, pp. 293–332, 1992, doi: 10.1016/0304-405X(92)90030-2.

\[13\] T. Loughran and B. McDonald, “When is a liability not a liability? Textual analysis, dictionaries, and 10-Ks,” *The Journal of Finance*, vol. 66, no. 1, pp. 35–65, 2011, doi: 10.1111/j.1540-6261.2010.01625.x.

\[14\] P. C. Tetlock, “Giving content to investor sentiment: The role of media in the stock market,” *The Journal of Finance*, vol. 62, no. 3, pp. 1139–1168, 2007, doi: 10.1111/j.1540-6261.2007.01232.x.

\[15\] T. McEnery and A. Hardie, *Corpus Linguistics: Method, Theory and Practice*. Cambridge, U.K.: Cambridge University Press, 2011, doi: 10.1017/CBO9780511981395.

\[16\] R. Artstein and M. Poesio, “Inter-coder agreement for computational linguistics,” *Computational Linguistics*, vol. 34, no. 4, pp. 555–596, 2008, doi: 10.1162/coli.07-034-R2.

\[17\] Indonesia Stock Exchange, “Indonesia Stock Exchange,” https://www.idx.co.id/ (accessed Aug. 28, 2026).

\[18\] Bursa Malaysia, “Company Announcements,” https://www.bursamalaysia.com/market\_information/announcements/company\_announcement (accessed Aug. 28, 2026).

\[19\] The Stock Exchange of Thailand, “News,” https://www.set.or.th/en/market/news-and-alert/news (accessed Aug. 28, 2026).

\[20\] Ho Chi Minh Stock Exchange, “Công bố thông tin,” https://www.hsx.vn/vi/quy-dinh-hose/cong-bo-thong-tin (accessed Aug. 28, 2026).

\[21\] Yahoo Finance, “What is the adjusted close?,” Yahoo Help, https://help.yahoo.com/kb/SLN28256.html (accessed Aug. 28, 2026).

\[22\] Vnstock, “Dữ liệu cổ phiếu,” https://vnstocks.com/docs/du-lieu-tong-hop/co-phieu (accessed Aug. 28, 2026).

\[23\] Indonesia Stock Exchange, “Trading Hours and Mechanism,” https://www.idx.id/en/products-services/trading-hours-and-mechanism/ (accessed Aug. 28, 2026).

\[24\] Bursa Malaysia, “Trading Sessions,” https://www.bursamalaysia.com/trade/trading\_resources/equities/trading\_sessions (accessed Aug. 28, 2026).

\[25\] The Stock Exchange of Thailand, “Trading Hours,” https://www.set.or.th/en/market/information/trading-procedure/trading-hours (accessed Aug. 28, 2026).

\[26\] Ho Chi Minh Stock Exchange, “Trading,” https://www.hsx.vn/en/quy-dinh-hose/giao-dich (accessed Aug. 28, 2026).
