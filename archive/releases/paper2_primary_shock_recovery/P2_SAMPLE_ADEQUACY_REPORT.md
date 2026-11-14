# Paper 2 sample adequacy report

Technical primary events: 44. The old hard gate (N>=100) is removed; adequacy is analysis-specific.

Descriptive survival (Recovery@20/40/60/100, KM, RMST100) requires at least one valid observation in EVERY mandatory market including Vietnam. Current count: Vietnam technical events = 0, so descriptive adequacy = FALSE. No market would receive false precision; nothing is run.

Cox/AFT: optional conditional analyses; both currently NOT_RUN_SAMPLE_UNSUPPORTED. Observed recoveries/censored counts do not exist because recovery outcomes were never computed; the pre-outcome events-per-parameter upper bound is already below the prespecified preference.

# P2-A2 update (frozen pre-outcome)

The mechanical TOTAL_TECHNICAL_N>=100 rule remains deleted and is replaced by analysis-specific assessment. Pre-outcome structural adequacy for the frozen MAIN cohort (N=75) appears in P2_PRE_OUTCOME_STRUCTURAL_ADEQUACY_A2.md, distinguishing MARKET_PRESENT from MARKET_INFERENCE_ADEQUATE. Cox/AFT remain optional and currently NOT_RUN_SAMPLE_UNSUPPORTED; their readiness can never block descriptive KM/RMST.

# Strict evidence-sensitivity clarification (frozen pre-outcome)

The former STRICT_ROBUSTNESS_COHORT is renamed STRICT_EVIDENCE_SENSITIVITY_COHORT (legacy artifact preserved). Verified composition ID 3 / MY 1 / TH 4 / VN 0 (N=8): P2_STRICT_EVIDENCE_SENSITIVITY_READY=TRUE; P2_STRICT_INFERENTIAL_ROBUSTNESS_READY=FALSE with status NOT_RUN_SAMPLE_UNSUPPORTED because Vietnam has zero strict observations and Malaysia only one, so four-market inferential replication is unsupported. The subset never blocks main analysis. Permitted while inference is unsupported: descriptive sensitivity outputs only (strict N/composition, MDD and time-to-bottom distributions, Recovery@20/40/60/100, censoring, overall RMST if estimable, event-level table, direction/magnitude comparison with the main cohort). Prohibited: four-market log-rank, pairwise market tests, Cox/AFT on the strict subset, and replication claims. See P2_STRICT_EVIDENCE_SENSITIVITY_POLICY_A2.* and P2_STRICT_SAMPLE_ADEQUACY_REPORT.md.

# Consistency hardening: three-state strict model

Strict readiness is split into P2_STRICT_STRUCTURAL_SENSITIVITY_READY=TRUE (structural reporting only), P2_STRICT_OUTCOME_SENSITIVITY_AUTHORIZED=FALSE (requires global restart plus the full final-freeze chain), and P2_STRICT_INFERENTIAL_ROBUSTNESS_READY=FALSE / NOT_RUN_SAMPLE_UNSUPPORTED. Pre-authorization strict outputs are restricted to the explicit structural allowlist in P2_STRICT_PRE_OUTCOME_ALLOWED_OUTPUTS.yaml; MDD/time-to-bottom/Recovery@H/KM/RMST/log-rank/relapse/Cox/AFT are PROHIBITED before global recovery authorization. Thailand carries FOUR strict observations; only THAILAND_SMALL_SAMPLE_LIMITS_PRECISION may be stated, with no arbitrary minimum N.
