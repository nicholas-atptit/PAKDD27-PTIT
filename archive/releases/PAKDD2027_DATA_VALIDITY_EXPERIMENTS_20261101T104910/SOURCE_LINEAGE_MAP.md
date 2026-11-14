# Source-Lineage Map: Post-Shock Price-Path Study (frozen release P2_FINAL)

Discovered by filesystem inspection on 1 Nov 2026. "Read" means the item was opened by this experiment (read-only); "Exec" means it was re-executed. Checksums are in `outputs/INPUT_CHECKSUMS.csv`.

| Stage | Artifact / code (repository-relative) | Role | Used here |
|---|---|---|---|
| Census / PIT universe | `paper_outputs/paper2_final_submission/P2_FINAL_STUDY_UNIVERSE.csv` (196 securities), `P2_FINAL_ANALYSIS_SCOPE_CENSUS.csv` (588 cells) | Frozen analytical universe and terminal cells | Read (scope filter) |
| Raw disclosure population | `paper_outputs/paper2_primary_shock_recovery_a32b/AUDITED_A32B_PRIMARY_REGISTRY.csv` (39,665 rows; 25,657 in scope; 107 `primary_shock_final=True`) | Enumerated disclosures with frozen semantic status | Read (registry and rejected population) |
| Vietnamese evidence | `.../a32b/P2_A32B_VN_330_PRIMARY_PROVENANCE.csv` (title + body text, rule id, evidence span) | Multilingual bridge provenance | Read |
| Ontology | `paper_outputs/asean_event_recovery_v7_census_closure/PRIMARY_SHOCK_SEMANTIC_POLICY_V7.yaml` | Qualifying concepts and routine list (frozen 24 Aug 2026) | Read (QC3 rule basis) |
| Semantic classifier | `scripts/event_recovery/paper_split/p2_a32_vietnamese_bridge.py` (lexicon lines 869–875) | Original family assignment | Read (root-cause analysis) |
| Human QA | `paper_outputs/asean_event_recovery_v9_integrity_recovery/SEMANTIC_HUMAN_QA_V9.csv` (`NOT_RUN_NO_HUMAN_LABELS`), `SEMANTIC_HUMAN_REVIEW_BLINDED_V9.csv` (600 rows, all `PENDING_HUMAN_REVIEW`) | Human labels: **none exist** | Read |
| Technical cohort | `scripts/event_recovery/paper_split/p2_a32c_technical_rebuild.py`; `paper_outputs/paper2_primary_shock_recovery_a32c/*` | Effective sessions, references, censor plan | Read; logic re-implemented |
| Timing | `scripts/event_recovery/paper_split/a2.py` (`map_effective_session`, cutoffs lines 45–48) | Market-local session mapping | Re-implemented (QC5) |
| Rights integrity | `paper_outputs/paper2_rights_offering_price_integrity/*` (A32D) | Rights exclusion and terms audit | Read |
| Price panel | `paper_outputs/asean_event_recovery_v6_full_coverage/FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet` (296,741 rows; `safe_for_recovery=True` on **all** rows) + SCB overlay CSV | Valid-observation clock | Read |
| Release generator | `scripts/event_recovery/paper_split/p2_final_submission.py` (`_event_outcome` l.893, `_summarize_outcomes` l.1079, `build_sensitivities` l.1220); `recovery_math.py` (KM/RMST) | Outcomes, KM, RMST, relapse, sensitivities | Logic re-implemented independently; B0 regression |
| Frozen release | `paper_outputs/paper2_final_submission/` (50 checksummed files) | Historical baseline | Read; SHA-256 verified 50/50 (test `test_frozen_release_untouched`) |

**Lineage breaks:**

1. `paper_outputs/paper2_primary_shock_recovery_a3/` is referenced by the generator (`A3 = …`, STRICT semantic lookup) and by the release's parent-integrity record, but it is **absent** from disk. The original release therefore cannot be re-executed end to end with its own code. B0 was instead reproduced by independent re-implementation from the frozen inputs.
2. The generator and the release are untracked in Git. There is no version-control chronology.
3. The JUnit files cited by `P2_FINAL_TEST_REPORT.json` are absent.

**Grains used in this experiment** (the requirement in §2.1 of the brief):

| Grain | Key | Dedup rule |
|---|---|---|
| Raw disclosure document | `event_id_v9` (population row) | none; one row per enumerated document |
| Disclosure update / amendment | `event_id` within a QC4 `duplicate_group` with `group_role=DUPLICATE_OR_UPDATE` | QC4 rules C1–C6 |
| Underlying corporate event | `duplicate_group` | union-find over C1–C6 within security |
| Canonical primary event | `canonical_event_id` (earliest disclosure in group) | exactly one active row per group (test `test_b5_timeline_invariants`) |
| Security-event observation | (`security_id`, `canonical_event_id`, `effective_session`) | unique |
| Security-period census cell | (`security_id`, period) | frozen; unchanged |
| Eligible price-path observation | (`security_id`, `date`) with `clock_eligible=True`, strictly between effective session and boundary | QC7 classes |
