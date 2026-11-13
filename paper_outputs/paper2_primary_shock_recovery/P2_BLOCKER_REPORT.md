# Paper 2 blocker report

Frozen at 2026-08-25T00:00:00+00:00. P2_RECOVERY_RESTART_ALLOWED=FALSE; therefore no recovery outcome is computed anywhere in this release.

## Census distance to the 80% minimum floor (ceil integer thresholds)

| market | target_pct | required_terminal_cells | current_terminal_cells | gap_cells_to_target | floor_already_passed | overall_target_cells | overall_current_cells | overall_only_gap | joint_per_market_gap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Indonesia | 80 | 284 | 177 | 107 | False | 1191 | 771 | 420 | 438 |
| Malaysia | 80 | 207 | 60 | 147 | False | 1191 | 771 | 420 | 438 |
| Thailand | 80 | 404 | 420 | 0 | True | 1191 | 771 | 420 | 438 |
| Vietnam | 80 | 298 | 114 | 184 | False | 1191 | 771 | 420 | 438 |
| OVERALL | 80 | 1191 | 771 | 420 | False | 1191 | 771 | 420 | 438 |

The floor is a MINIMUM readiness criterion, not a target: acquisition continues toward 100% wherever legitimate routes exist.

## Remaining-work decomposition

| market | terminal_cells | total_cells | coverage | coverage_80_reached | coverage_85_reached | coverage_90_reached | coverage_95_reached | coverage_98_reached | coverage_100_reached | remaining_cells | remaining_publicly_actionable | remaining_external_only | remaining_structurally_unavailable | minimum_floor_cells_at_80_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Indonesia | 177 | 354 | 0.5 | False | False | False | False | False | False | 177 | 0 | 177 | 0 | 284 |
| Malaysia | 60 | 258 | 0.232558 | False | False | False | False | False | False | 198 | 0 | 198 | 0 | 207 |
| Thailand | 420 | 504 | 0.833333 | True | False | False | False | False | False | 84 | 0 | 0 | 84 | 404 |
| Vietnam | 114 | 372 | 0.306452 | False | False | False | False | False | False | 258 | 0 | 258 | 0 | 298 |
| OVERALL | 771 | 1488 | 0.518145 | False | False | False | False | False | False | 717 | 0 | 633 | 84 | 1191 |

All public automation routes are exhausted and hash-documented (EXHAUSTED_ROUTE_REGISTRY_V9.csv); every remaining cell maps to exactly one permitted external category. Missing evidence is not zero; no cell below is interpreted as a no-event observation.

## Blockers by category

| blocker | minimum external work needed |
| --- | --- |
| EXCHANGE_RESPONSE_REQUIRED | Formal exchange request + licensed bulk historical export per affected window. |
| ISSUER_RESPONSE_REQUIRED | Issuer-provided full-year disclosure index or investor-relations archive extract. |
| PAID_ARCHIVE_REQUIRED | Licensed commercial archive subscription covering the full window. |
| ACCESS_CONTROL_BOUNDARY | Authenticated/licensed access path satisfying the access-control boundary; automation alone cannot clear it. |
| STRUCTURALLY_UNAVAILABLE_ARCHIVE | Archive does not publicly exist for the window; requires exchange/regulator digitization program. |

## Vietnam blocker

Vietnam has 0 validated PRIMARY_SHOCK events because Vietnamese disclosure evidence for the affected windows sits behind the same access boundaries (258 of 372 VN cells remain nonterminal). Vietnam remains mandatory; no three-market fallback; no ontology broadening; no fabricated events.

## Other sample blockers

- Descriptive adequacy fails solely because at least one mandatory market has zero valid observations (Vietnam).
- Cox/AFT unsupported independent of outcomes (events-per-parameter upper bound below the prespecified preference even before outcome computation).
- Final pre-outcome census snapshot freeze is NOT authorized: the maximum-feasible freeze occurs only after the floor is crossed and routes are exhausted.

# P2-A2 update (frozen pre-outcome)

After separating event validity from census completeness and applying censoring-based rescues, KNOWN_PRIMARY_SCIENTIFICALLY_USABLE_N = 75/80. Remaining known-primary blockers: five events in securities with NO authoritative local price series (licensed acquisition required; nothing interpolated). Global gates unchanged: the census minimum floor is unmet in ID/MY/VN/overall, Vietnam has zero validated primaries, and the maximum-feasible snapshot freeze is not yet authorized. FINAL_PRIMARY_N=UNKNOWN_PRE_CENSUS_COMPLETION.

# Strict evidence-sensitivity note

Strict-subset limitation recorded: N=8 with Vietnam zero and Malaysia single-observation prevents strict inferential robustness (NOT_RUN_SAMPLE_UNSUPPORTED); this is a sensitivity-layer constraint only and is not a blocker for main-cohort recovery authorization.

# Consistency hardening: global vs row-level blockers

Blockers are now DERIVED FROM LIVE GATES ONLY (see P2_GLOBAL_VS_ROW_BLOCKERS.csv). The five canonical primaries without authoritative local price histories are ROW_LEVEL exclusions (blocks_main_restart=FALSE); they are NOT global blockers. Global blockers: census minimum floor unmet, external acquisition incomplete, entire final-freeze chain FALSE, BLOCK_VIETNAM_PRIMARY derived from the false positive gate P2_VIETNAM_PRIMARY_SAMPLE_PRESENT, descriptive recovery not ready. P2_AUTONOMOUS_PUBLIC_ACQUISITION_EXHAUSTED=TRUE while P2_EXTERNAL_ACQUISITION_COMPLETE=FALSE; the legacy gate P2_CENSUS_ACQUISITION_EXHAUSTED is explicitly DEPRECATED_LEGACY_ALIAS_OF_AUTONOMOUS_PUBLIC_ACQUISITION_EXHAUSTED. Vietnam blocker derivation is positive-predicate only: BLOCK_VIETNAM_PRIMARY = NOT P2_VIETNAM_PRIMARY_SAMPLE_PRESENT; double-negative gates are forbidden.
