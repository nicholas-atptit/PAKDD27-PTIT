# Paper 2 validation report

- Upstream verification: PASS (same shared scope as Paper 1).
- Protocol timing: pre-outcome freeze verified; conditional recovery outputs absent.
- Gates: P2_RECOVERY_RESTART_ALLOWED=FALSE; block reasons: P2_DESCRIPTIVE_SAMPLE_ADEQUATE;P2_FINAL_PRE_OUTCOME_CENSUS_FROZEN;P2_FOUR_MARKET_CENSUS_MINIMUM_READY;P2_VIETNAM_PRIMARY_SAMPLE_PRESENT.
- Isolation: no KM/RMST/Cox/AFT result artifacts exist; adequacy files record NOT_RUN_SAMPLE_UNSUPPORTED.
- Deterministic replay: see DETERMINISTIC_REPLAY_P2.json (two builds; zero mismatches required).
- Tests: focused Paper 2 tests and full repository suite must pass with zero substantive failures.

# P2-A2 validation

A2 frozen pre-outcome with ontology, 80% census floor, and R-D-R-S framework unchanged. Waterfall: 44 -> 51 (census-only diagnostic) -> 51 (validity separation) -> 75 (next-shock censoring); follow-up/session/reference/price audits produced no illegitimate inflation and five no-series events stay fail-closed. No recovery outcome computed anywhere. Deterministic replay must show zero mismatches across all A2 artifacts.

# Strict evidence-sensitivity gate separation

P2_STRICT_EVIDENCE_SENSITIVITY_READY=TRUE and P2_STRICT_INFERENTIAL_ROBUSTNESS_READY=FALSE are distinct gates. The main cohort (75 events) is independent of strict inferential readiness (P2_MAIN_ANALYSIS_INDEPENDENT_OF_STRICT_INFERENCE=TRUE). Final-census reassessment will recompute strict_total_n / n_by_market / unique_issuers / event-year distribution after final cohort freeze, and post-outcome risk-set/CI diagnostics alone may upgrade inferential readiness via the automatic rule-based criterion — never by altering sample inclusion.

# Arithmetic-oracle and lineage-semantics hotfix

Census-gap artifacts were re-derived and cross-checked against an INDEPENDENT integer-ceiling oracle that reads only market denominators and current terminal counts (never the generated gap files); the build now FAILS CLOSED on any artifact/oracle mismatch. Verified pairs (overall-only / joint-per-market): 80% 420/438; 85% 494/496; 90% 569/570; 95% 643/645; 98% 688/688; 100% 717/717. The previously pre-fix pairs (351/497, 569/631, 643/683, 688/713) are rejected by the independent regression fixture and never emitted by census-gap artifacts. Lineage semantics hardened: P2_FINAL_COHORT_LINEAGE.json now records lineage_state=INTERIM_PRE_FINAL_CENSUS with final_lineage_authorized=FALSE and ALL final_* registry fields null until the full six-gate final rebuild completes; no recovery code may execute while lineage_state != FINAL_FROZEN, and any census expansion invalidates any previous final-lineage candidate.

# Consistency hardening validation

Strict counts verified ID3/MY1/TH4/VN0 total 8 across all artifacts (stale Thailand-single statements found: 0). Overall-only 80% gap 420 versus joint per-market gap 438 are reported as distinct quantities with integer ceiling arithmetic. Final-cohort freeze policy, six new FALSE final gates, hash-bound censor-plan invariant, and shared interim-registry lineage (interim_same_parent_registry=TRUE) is enforced; final lineage remains unauthorized and all final registry fields remain null. P2_RECOVERY_RESTART_ALLOWED remains FALSE. Manifest exclusion policy uses an exact two-file whitelist; the two-paper audit reports 112 files with zero invalid states. TRUST_ROOT_V9 lineage revalidated (sha256 59502339ea90d856...). No recovery outcome computed.
