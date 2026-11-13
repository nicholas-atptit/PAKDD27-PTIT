# Final cohort freeze policy (P2-A2)

Current event ordering and next-shock censor plans are **INTERIM**. After ANY legitimate census expansion that changes the disclosure/event universe, the pipeline invalidates current final-primary assumptions, chronological ordering, censor plan, overlap status, main cohort, and strict cohort, then executes IN ORDER:

1. INGEST_ALL_FINAL_EVIDENCE
2. DEDUPLICATE
3. REBUILD_UPDATE_CHAINS
4. REBUILD_DISCLOSURE_CLUSTERS
5. RERUN_FROZEN_SEMANTIC_PRIMARY_SHOCK_PROCESS
6. REBUILD_FINAL_PRIMARY_REGISTRY
7. PERMIT_FINAL_PRIMARY_N_GT_80
8. CHRONOLOGICALLY_ORDER_PRIMARIES_WITHIN_SECURITY
9. RECOMPUTE_NEXT_PRIMARY_SHOCK_SESSION
10. RECOMPUTE_OVERLAP_AND_CENSOR_PLAN
11. RECOMPUTE_PRICE_ELIGIBILITY
12. RECOMPUTE_TIMING_ELIGIBILITY
13. RECOMPUTE_REFERENCE_PRICE_ELIGIBILITY
14. REBUILD_FINAL_MAIN_COHORT
15. REBUILD_FINAL_STRICT_EVIDENCE_SENSITIVITY_COHORT
16. HASH_FINAL_REGISTRY_AND_BOTH_COHORTS
17. FREEZE_ALL
18. AUTHORIZE_RECOVERY_ONLY_AFTERWARD

FINAL_PRIMARY_N may legitimately exceed 80 (step 7). Recovery authorization requires ALL six new final-cohort gates TRUE; until then P2_RECOVERY_RESTART_ALLOWED remains FALSE.

## Stale-censor invariant

Every next-shock censor plan records `parent_primary_registry_sha256`. If it differs from the FINAL primary registry SHA256, `P2_FINAL_NEXT_SHOCK_CENSOR_PLAN_REBUILT=FALSE` and recovery code MUST refuse execution. No stale censor plan may ever enter outcome computation.

## Shared lineage

Final MAIN and STRICT cohorts must be derived from the identical parent final registry (verified by SHA256 in P2_FINAL_COHORT_LINEAGE.json); no outcome may use cohorts from different registries.
