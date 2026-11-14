# Strict evidence-sensitivity policy (P2-A2 clarification, frozen pre-outcome)

## Terminology fix

The former STRICT_ROBUSTNESS_COHORT label is replaced by **STRICT_EVIDENCE_SENSITIVITY_COHORT** (`P2_STRICT_EVIDENCE_SENSITIVITY_COHORT_A2.csv`; the legacy file `P2_STRICT_ROBUSTNESS_COHORT_A2.csv` is preserved unchanged for backward compatibility). N=8 is NOT described as a fully powered inferential robustness sample anywhere.

## Two distinct readiness gates

1. **P2_STRICT_EVIDENCE_SENSITIVITY_READY** — TRUE when the subset contains valid events passing all stricter conditions (semantic, census, overlap, price-quality, reference-price) and descriptive estimates are legitimately computable. No arbitrary total-N threshold.
2. **P2_STRICT_INFERENTIAL_ROBUSTNESS_READY** — TRUE only when the FINAL strict cohort supports inference: market-specific N; four-market presence; risk sets at 20/40/60/100; observed recoveries and censoring; unique issuers; CI precision; model-parameter support where applicable. Reassessed only AFTER final census acquisition, any new PRIMARY_SHOCK discovery through the full frozen process, semantic classification, price eligibility, event-order rebuild, final cohort freeze, AND the first outcome computation. Post-outcome diagnostics can never alter event inclusion; the upgrade is automatic and rule-based, never outcome-driven selection.

## Current verified pre-outcome status

Strict composition ID 3 / MY 1 / TH 4 / VN 0 (total 8):
- P2_STRICT_EVIDENCE_SENSITIVITY_READY = **TRUE**
- P2_STRICT_INFERENTIAL_ROBUSTNESS_READY = **FALSE** — reasons: FOUR_MARKET_PRESENCE_FAILS;VIETNAM_HAS_ZERO_STRICT_OBSERVATIONS;MALAYSIA_HAS_ONLY_ONE_STRICT_OBSERVATION.
- Status label: **NOT_RUN_SAMPLE_UNSUPPORTED** (not FAIL).

The strict subset does not block main Paper-2 analysis under any circumstance; it is a sensitivity layer, not a restart condition.

## Approved manuscript wording (Methods)

"A high-stringency evidence subset was prespecified as a sensitivity analysis requiring stricter semantic, census, overlap, price-quality, and reference-price conditions. Because its final size and market composition may be limited, it is not automatically treated as a fully powered inferential replication. Inferential analyses are conducted only when final market-specific risk sets and sample adequacy support them."

## Approved Results wording while strict N remains small

"The strict evidence subset is interpreted descriptively rather than as an independent inferential replication. Its estimates are used to assess the directional and magnitude sensitivity of the primary findings to stricter evidence requirements."

Forbidden unless inferential robustness is actually supported: "the robustness test confirms the result".
