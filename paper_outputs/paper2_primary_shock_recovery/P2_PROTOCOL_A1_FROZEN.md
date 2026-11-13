# P2 Protocol A1 (frozen pre-outcome)

protocol_frozen_before_recovery_outcomes: TRUE
recovery_outcomes_previously_computed: FALSE
future_outcome_information_used_in_protocol_revision: FALSE
frozen_at_utc: 2026-08-25T00:00:00+00:00
parent_trust_root_v9_sha256: 59502339ea90d856a795ab82028d02a234fbd0ada944bb973bd141ae9a403fba

## 1. Scope and ontology

Four mandatory markets (Indonesia, Malaysia, Thailand, Vietnam; no three-market fallback). The event ontology is unchanged: PRIMARY_SHOCK only. SECONDARY_EVENT, ROUTINE_EVENT, and NOT_ASSESSABLE are never promoted to increase sample size, and price outcomes never promote events.

## 2. Census principle

- Minimum readiness floor: terminal-cell coverage >= 80% in EVERY market AND overall, using ceiling integer thresholds.
- The 80% floor is NOT the acquisition target and NOT a stopping rule. Acquisition continues to the maximum legitimately achievable coverage, preferably 100%, until every remaining cell is terminal or every accessible legitimate route is exhausted with the exact external blocker documented.
- Permitted final unresolved categories: PAID_ARCHIVE_REQUIRED, EXCHANGE_RESPONSE_REQUIRED, ISSUER_RESPONSE_REQUIRED, ACCESS_CONTROL_BOUNDARY, STRUCTURALLY_UNAVAILABLE_ARCHIVE, NO_LEGITIMATE_REMAINING_SOURCE, LICENSED_DATA_UNAVAILABLE.
- Unresolved archive cells are never interpreted as no-event observations.

## 3. Workflow order

evidence acquisition -> cross 80% minimum -> CONTINUE acquisition -> exhaust legitimate available routes -> freeze maximum-feasible pre-outcome census snapshot -> then, and only then, calculate recovery outcomes for the first time.

## 4. Framework definitions (unchanged)

Resistance: post-event maximum drawdown relative to the pre-event reference close (last valid analysis close immediately before the effective event session), over 20/40/60/100/full horizons in trading sessions.
Deterioration: trading-session time from the effective event session to the post-event trough (time_to_bottom, bottom_session, bottom_price, bottom_drawdown).
Recovery: first post-event session with P_t >= P_ref (100%); right-censored otherwise. Horizons Recovery@20/@40/@60/@100; robustness thresholds 95%/97.5%/100%.
Stability: relapse = after reaching >=100% of P_ref, falling below 95% of P_ref within 20 sessions; robustness windows 10/20/40; robustness thresholds 90%/95%/97.5%.

## 5. Semantic branches

Primary branch: CANONICAL V9 PRIMARY_SHOCK classifications ({deterministic, PIT-safe, price-free, cluster-controlled}). Robustness branches: strict A1 reconstruction from individual votes (4/4 CONSENSUS, 3/4 MAJORITY, otherwise NOT_ASSESSABLE fail-closed; no tie rule was frozen, so 2-1-1 and 2-2 are NOT_ASSESSABLE), high-consensus A1 subset, official-full-document evidence subset where feasible. The main sample is never silently replaced.

## 6. Sample adequacy policy

Analysis-specific adequacy replaces the old hard N>=100 rule. Descriptive survival (Recovery@H, KM, RMST100) may run when every mandatory market has valid observations, risk sets remain non-empty, uncertainty is estimable with CIs, and no market receives false precision. Cox/AFT are optional conditional analyses run only when observed recoveries support events-per-parameter and clustering requirements; otherwise NOT_RUN_SAMPLE_UNSUPPORTED without blocking descriptive analysis.

## 7. Models

Ex-ante Cox covariates are restricted to PIT-safe variables (market, category, sign/materiality if PIT-safe, pre-event volatility, liquidity, market state, size). Post-event MDD/time-to-bottom/recovery variables enter only a separately labelled POST_EVENT_ASSOCIATIONAL, explicitly noncausal analysis. AFT prefers Weibull/log-normal where justified. PH diagnostics and security-clustered inference where supported.

## 8. Overlap and robustness matrix

Primary: isolated primary shocks. Robustness: censor-at-next-shock; all shocks with dependence-aware inference; exclude overlap <=20 and <=40 sessions; equal-event / equal-security / one-shock-per-security weightings; strict vs validated price samples; recovery thresholds 95/97.5/100%; market-relative recovery where PIT-safe index data exist; semantic branches above. BH correction wherever multiple inferential comparisons are made.

## 9. Recall diagnostics

Independent recall validation remains a data-quality diagnostic distinguishing REGISTRY_CENSUS_VALIDITY from INDEPENDENT_RETRIEVER_PERFORMANCE. It is not an automatic mechanical restart blocker. A confirmed NEW primary shock inside a terminal cell IS a critical registry failure requiring invalidation, repair, and census-QA rerun.

## 10. Restart conjunction

P2_RECOVERY_RESTART_ALLOWED requires ALL of: EVENT_ONTOLOGY READY; PRICE_LAYER in {TRUE, PASS_WITH_WARNINGS}; FOUR_MARKET_CENSUS_MINIMUM_READY; CENSUS_ACQUISITION_EXHAUSTED; FINAL_PRE_OUTCOME_CENSUS_FROZEN; CANONICAL_SEMANTIC in {TRUE, PASS_WITH_WARNINGS}; CLUSTERING_READY; VIETNAM_PRIMARY_SAMPLE_PRESENT; DESCRIPTIVE_SAMPLE_ADEQUATE; FUTURE_LEAKAGE_ZERO.

Current status at freeze time: P2_RECOVERY_RESTART_ALLOWED=FALSE.
