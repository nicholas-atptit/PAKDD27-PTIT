# Paper 2 readiness tree

```
MAXIMUM-FEASIBLE CENSUS ACQUISITION   (80% floor = minimum only; continue to maximum feasible)
        |
        v
FINAL PRE-OUTCOME CENSUS SNAPSHOT          P2_FINAL_PRE_OUTCOME_CENSUS_FROZEN
        |
        v
FINAL PRIMARY REGISTRY                     P2_FINAL_PRIMARY_REGISTRY_REBUILT      (FINAL_PRIMARY_N may exceed 80)
        |
        v
EVENT ORDER REBUILD                        P2_FINAL_EVENT_ORDER_REBUILT_AFTER_CENSUS
        |
        v
NEXT-SHOCK CENSOR PLAN REBUILD             P2_FINAL_NEXT_SHOCK_CENSOR_PLAN_REBUILT  (hash-bound to final registry)
        |
        v
MAIN + STRICT COHORT REBUILD               P2_FINAL_MAIN_COHORT_FROZEN / P2_STRICT_FINAL_COHORT_REBUILT
        |
        v
FINAL COHORT FREEZE                        P2_FINAL_ANALYSIS_COHORT_FROZEN
        |
        v
GLOBAL RECOVERY AUTHORIZATION              P2_RECOVERY_RESTART_ALLOWED
        |
        v
FIRST RECOVERY OUTCOME RUN
        |
        +----------------------+
        |                      |
        v                      v
MAIN DESCRIPTIVE         STRICT DESCRIPTIVE
RECOVERY                 SENSITIVITY              P2_STRICT_OUTCOME_SENSITIVITY_AUTHORIZED
        |                                         (STRICT_EVIDENCE_SENSITIVITY_OUTCOMES)
        v
POST-OUTCOME ADEQUACY
        |
        +------------------------------+
        |                              |
        v                              v
FOUR-MARKET INFERENCE       COX/AFT/STRICT INFERENCE
if supported                if separately supported   P2_STRICT_INFERENTIAL_ROBUSTNESS_READY
```

Current position: BEFORE the first node's completion â€” census floor unmet (ID/MY/VN/overall), external acquisition incomplete,
interim artifacts unfrozen; therefore every downstream gate including P2_RECOVERY_RESTART_ALLOWED is FALSE and no outcome exists.
