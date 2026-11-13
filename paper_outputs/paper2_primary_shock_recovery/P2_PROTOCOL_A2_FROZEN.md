# P2 Protocol A2 (frozen pre-outcome)

protocol_frozen_before_recovery_outcomes: TRUE
recovery_outcomes_previously_computed: FALSE
future_recovery_information_used: FALSE
primary_shock_ontology_unchanged: TRUE
census_minimum_floor_unchanged: 0.80
frozen_at_utc: 2026-08-25T00:00:00+00:00

## Amendments frozen before outcomes

1. EVENT VALIDITY SEPARATED FROM CENSUS COMPLETENESS. Row-level recovery entry no longer requires CELL_TERMINAL; census completeness remains the mandatory GLOBAL gate (overall AND every market >= 80%, ceiling thresholds, floor-not-stopping-rule).
2. NEXT-SHOCK OVERLAP IS CENSORED, NOT DELETED. next_shock_censor_session = first subsequent validated PRIMARY_SHOCK session of the same security; unrecovered observations censor at min(next shock, last valid price, horizon). ISOLATED-only becomes STRICT ROBUSTNESS.
3. SHORT FOLLOW-UP IS RIGHT-CENSORED. Minimum valid follow-up = at least one post-event observation plus valid timing/reference. Audit finding: the upstream FOLLOWUP_VALID flag already equals exactly this rule, so zero events are rescued here; the rule is frozen to prevent regression.
4. EFFECTIVE SESSION MAPPING FROZEN. Same-session at/before market close; after-close, weekend/holiday, and DATE_ONLY map to the next valid trading session (DATE_ONLY deliberately conservative). Identical to the upstream event_registry_v3 convention, deterministic, never chosen by price movement.
5. REFERENCE PRICE BOUNDED LOOKBACK FROZEN. Last uncontaminated analysis close strictly before the effective session with staleness <= 5 sessions (primary), <= 1 (strict-cohort sensitivity). No interpolation, no future data, fail closed beyond bound.
6. TARGETED PRICE RESCUE LIMITED TO LEGITIMATE LOCAL SOURCES. Five upstream-unresolved securities were audited against every permitted route; none rescuable without new licensed evidence; nothing fabricated.
7. COHORTS FROZEN BEFORE OUTCOMES: P2_MAIN_EVENT_COHORT and P2_TERMINAL_CELL_STRICT_COHORT are separate artifacts, never mixed, and cohort choice cannot depend on outcome strength.

Every amendment is a PRE-OUTCOME methodological change justified by standard survival-analysis practice (right-censoring), never by observed recovery behavior.
