# Data lineage and provenance — PAKDD 2027 robustness package

Prepared: 2026-11-13. Companion files in this directory: `data_inventory.csv` (machine-readable,
47 rows) and `raw_input_completeness.md` (per-input EXISTS/PARTIAL/MISSING verdicts and the
count reconciliation).

**Read-only discipline.** Nothing under `K:/VSEF NEW PAPER` was modified. Every hash below was
computed in this session by reading the file bytes (`hashlib.sha256`, 1 MiB chunks). No hash is
copied from a manifest unless the computed value is stated alongside it, and where a computed
value disagrees with a recorded one that is flagged (§8).

**Hashing rule.** Files ≤ 36.8 MB (the largest single data file here, the A32B registry) were
hashed in full. Two directories (`evidence/documents/`, 115 files, 107,955,696 bytes;
`evidence/acquisition/`, 65 entries, 18,992,265 bytes) are recorded as directories with file
counts, not as a single digest — a directory has no single SHA-256. Their per-file hashes live in
`evidence/DOCUMENT_MANIFEST.csv` and in the SHA-256 filenames of the acquisition store.

---

## 1. Authority chain — which copy is the release of record

| Tier | Location | Role |
|---|---|---|
| **Sealed release of record** | `paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z` (`E4-1.0.0` / `FINAL_EMPIRICAL_1.0.0`) | Every table, figure and claim in the manuscript resolves here. Self-checks with `SHA256SUMS.txt` (1,072 covered files) and `SEAL_VERIFICATION.json`. |
| Immutable engine baseline | `paper_outputs/PAKDD2027_ACTIVE_REMEDIATION_20261102T062437Z` | Named in `config/run_v1.json` as `baseline_e4`; the `E4_CORRECTED_*` tables are its outputs. |
| Upstream source reconciliation | `paper_outputs/PAKDD2027_SOURCE_ONTOLOGY_RECONCILIATION_20261102T120436` | Source-fact reconciliation feeding `config/reviewed_*_facts_v1.json`. |
| Human label release | `paper_outputs/PAKDD2027_HUMAN_LABEL_INTEGRATION_20261102T094734` | `inputs/HUMAN_*` tables and the review workbook lineage. |
| Historical validity experiments | `paper_outputs/PAKDD2027_DATA_VALIDITY_EXPERIMENTS_20261101T104910` | `FINAL_CLOSEOUT_20261101T143506/` supplies the B0–B6/H1–H3 baselines. |
| Frozen original pipeline (B0) | `paper_outputs/paper2_final_submission` | `P2_FINAL_*` — the 107-record registry and 57 outcomes being audited. |
| Disclosure enumeration | `paper_outputs/paper2_primary_shock_recovery_a32b` | `AUDITED_A32B_PRIMARY_REGISTRY.csv`, the 39,665-row audited corpus. |
| Permitted price panel | `paper_outputs/asean_event_recovery_v6_full_coverage` | `FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet` + raw acquisition. |
| Rights-terms audit | `paper_outputs/paper2_rights_offering_price_integrity` | `P2_A32D_RIGHTS_TERMS_AUDIT.csv`. |
| Effective-session policy record | `paper_outputs/paper2_primary_shock_recovery` | `P2_EFFECTIVE_SESSION_RESCUE.csv` + policy A2. |
| Publication branch | `K:/PAKDD27_GITHUB_PUBLICATION` | **Subset by design.** Registry, cohort and result tables are byte-identical to the sealed release (spot-verified: `FINAL_EVENT_REGISTRY.csv` = `5f237cb1…`, same file in both trees). Vendor prices, per-observation paths and document bytes are **absent** (§8.3). |

---

## 2. Provenance graph

```
official exchange / issuer disclosures (public web)
        │  acquisition V6 (raw_acquisition/events/official, 248 snapshots)
        ▼
AUDITED_A32B_PRIMARY_REGISTRY.csv        39,665 disclosures / 205 securities / 2021-01-04..2026-07-01
        │  filter: security_id ∈ P2_FINAL_STUDY_UNIVERSE (196) ∧ 2024-01-01 ≤ event_date ≤ 2026-06-01
        ▼
disclosure_population_25,657              187 securities (9 universe names have no row in window)
        │                                    ├── primary_shock_final = True → 107  ──► B0 registry (107)
        │                                    └── 25,550 non-primary rows
        │  adjudication packets HA-0001.. (287 packets used; 294 in label.xlsx)
        ▼
FINAL_EVENT_REGISTRY.csv   359 reviewed records  = 107 original_registry_member + 252 added (of which
        │                                          6 are E4PUB-* public-intake records outside the corpus)
        ├── five record axes ──► EVENT_CLASSIFICATION_RECONCILIATION.csv
        │
        │  six gates (semantic → canonical → price_clock → reference → corp_action → boundaries)
        ▼
FINAL_ANALYTICAL_COHORT.parquet   359 × 13 conditions = 4,667 rows
        ├── active = True             → 46 candidates (33 securities, 44 packets)
        │        └── outcome_eligible → 34 events (27 securities, 33 episodes)
        ▼
FINAL_EVENT_LEVEL_OUTCOMES.csv    418 condition-event rows (34 for the main condition)
        ├── observation clocks ← outputs/E4_PRICE_PATH_OBSERVATIONS.parquet (111,586 rows; 9,205 main)
        ├── references/clocks  ← E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet (297,736 rows)
        ├── boundaries + censoring (7/34 finite boundary, 27 administrative end 2026-06-01)
        └── KM/RMST → SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv, outputs/FINAL_KM_CURVES.csv

parallel audit arm (not nested in the above):
  paper2_final_submission  P2_FINAL_PRIMARY_REGISTRY.csv (107) → P2_FINAL_EVENT_LEVEL_OUTCOMES.csv (57)
        └── outputs/B0_RECONSTRUCTED_PATHS.parquet (57 events, 12,311 observations)
        └── MATCHED_EVENT_COMPARISON.csv (18 source-linked pairs, 14 unchanged)

price substrate used by every measurement:
  FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet (296,741 rows, 226 securities)
        + SCB overlay SEC-a6e2fb0f72c7ab6ba0a455e9.csv (995 rows)  =  297,736 rows  ≡ price flags table
        └── session calendar = distinct panel dates per market (derived, see §6)
```

---

## 3. Grain table (why the counts do not add up)

| Artifact | Rows | One row is… | Primary key (verified unique) |
|---|---:|---|---|
| `AUDITED_A32B_PRIMARY_REGISTRY.csv` | 39,665 | one enumerated official disclosure for one security | `event_id_v9` |
| 25,657 view | 25,657 | same, restricted to the 196-security universe and the 2024–26H1 entry window | `event_id_v9` |
| `FINAL_EVENT_REGISTRY.csv` | 359 | one **reviewed record** (a disclosure taken into adjudication) | `event_id` |
| `EVENT_CLASSIFICATION_RECONCILIATION.csv` | 359 | same record, five axis decisions + reason codes | `event_id` |
| `FINAL_ANALYTICAL_COHORT.parquet` | 4,667 | one record **under one condition** (359 × 13) | `condition`+`event_id` |
| `FINAL_EVENT_LEVEL_OUTCOMES.csv` | 418 | one **outcome-eligible** event under one condition | `condition`+`event_id` |
| main condition outcomes | 34 | one final event outcome | `event_id` |
| `inputs/HUMAN_INFORMED_EVENT_REGISTRY.csv` (B0 slice) | 107 | one canonical B0 disclosure | `condition`+`event_id` |
| `inputs/HUMAN_INFORMED_EVENT_LEVEL_OUTCOMES.csv` (B0 slice) | 57 | one B0 outcome-eligible disclosure | `condition`+`event_id` |
| `outputs/B0_RECONSTRUCTED_PATHS.parquet` | 12,311 | one observation on one B0 event path (57 events) | `event_id`+`date` |
| `outputs/E4_PRICE_PATH_OBSERVATIONS.parquet` | 111,586 | one observation on one condition-specific event clock | `condition`+`event_id`+`clock_index` |
| `E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet` | 297,736 | one security-day of price with validity/reference flags | `security_id`+`date` |
| `MATCHED_EVENT_COMPARISON.csv` | 63 | one comparison unit (18 source-linked pairs + 7 same-record diagnostics + 38 unmatched composition rows: 29 removed, 9 added) | `underlying_event_id` |
| `COMMON_SUPPORT_ANALYSIS.csv` | 150 | one pair × one estimand design | `underlying_event_id`+`design` |
| `SOURCE_TO_EVENT_LINEAGE.csv` | 117 | one (event, document) support relation | `event_id`+`document_sha256` |

None of 25,657 / 359 / 107 / 57 / 46 / 34 is a subset relation of the others in a single
grain — see `raw_input_completeness.md` §2 for the full reconciliation.

---

## 4. The five record-axis fields

Defined in the manuscript taxonomy and coded, per reviewed record, in
`EVENT_CLASSIFICATION_RECONCILIATION.csv` (359 rows). Counts below are from that file.

| Axis | Column | Observed values (count) |
|---|---|---|
| (i) Underlying-event validity | `underlying_event_validity` | UNRESOLVED 203 · NOT_ELIGIBLE 116 · VALID 40 |
| (ii) Disclosure role | `disclosure_role` | UNRESOLVED 188 · INITIAL_DISCLOSURE 68 · PKPU_PROCEEDING_STAGE_UNRESOLVED 54 · FOLLOW_UP 14 · OUTCOME_NOTICE 10 · PROPOSAL 9 · IMPLEMENTATION_NOTICE 9 · AMENDMENT 5 · PETITION 1 · INITIAL_SUSPENSION_DECISION_AND_MERGER_IMPLEMENTATION 1 |
| (iii) Focal entity | `focal_entity` | ISSUER 234 · INSIDER_OR_RELATED_PARTY 50 · ISSUER_AS_ACQUIRER 9 · ISSUER_VIA_SUBSIDIARY 9 · … 46 distinct labels in total (long tail of 1–4) |
| (iv) Instrument | `event_instrument` | SHARE 219 · WARRANT 22 · ORDINARY_SHARES 10 · TARGET_ORDINARY_SHARES 9 · SUBSIDIARY_EQUITY 7 · TARGET_EQUITY 6 · … 68 distinct labels |
| (v) Equity-outcome eligibility | `equity_outcome_eligibility` | ELIGIBLE 34 · SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY 91 · FROZEN_RULE_CLEAR_METADATA_EXCLUSION 85 · PKPU_TITLE_NOT_PROOF_OF_GRANTED_INSOLVENCY_ORDER 54 · SOURCE_ESTABLISHES_NO_NEW_FROZEN_QUALIFYING_CHANGE 30 · SOURCE_FACTS_ESTABLISHED_MATERIALITY_OR_REALIZATION_UNRESOLVED 24 · SOURCE_SUPPORTS_QUALIFYING_MATERIAL_CHANGE 10 · PROPOSAL_OR_PETITION_IS_NOT_REALIZED_OUTCOME 10 · NO_PERMITTED_PRICE_SERIES 5 · PREWINDOW_UNDERLYING_TRANSACTION_NOT_NEW_EVENT 5 · REFERENCE_STALENESS_EXCEEDS_CEILING 3 · ZERO_RETAINED_VALID_CLOCK 2 · ISSUER_CASH_RIGHTS_VALID_BUT_INITIAL_PUBLIC_AUTHORIZATION_UNRECOVERED 2 · 4 singleton reasons |

Two adjacent fields are retained but are **not** counted as axes: `materiality_status`
(60 distinct strings, 243 UNRESOLVED) and `realization_status` (98 distinct strings, 188
SOURCE_DOCUMENT_UNAVAILABLE). The reviewer-facing origin of the axes is the workbook
`inputs/label.xlsx` (sheet `packet`, 294 packets, `reviewer1_Q1…Q6` / `reviewer2_…` /
adjudicator columns); the adjudicator column is empty for all 359 records, which is the H4
`NOT_ESTABLISHED` evidence.

---

## 5. The six quality gates and their audit trails

`GATES = (semantic, canonical, price_clock, reference, corp_action, boundaries)` — defined in
`scripts/vdq/pipeline.py`, frozen in `config/e4_policy_v1.json`, executed as 13 jobs in
`scripts/run_e4.py` (7 membership/sensitivity conditions + 6 single-gate removals).

| Gate | Decision it makes | Ablated cohort n | Audit trail file(s) |
|---|---|---:|---|
| semantic | is the disclosure a non-routine initial primary shock for the issuer? | 56 | `E4_QC_ABLATION_RESULTS.csv`, `FINAL_QC_ABLATIONS.csv`, `QC_FAILURE_MODE_EVIDENCE.csv` (SEMANTIC 4/107) |
| canonical | is this record a new underlying event or a follow-up of an existing one? | 38 | same + `inputs/HUMAN_CANONICAL_EVENT_RECONCILIATION.csv` (294 packets), `E4_CORRECTED_CANONICAL_GROUPS.csv` (359) |
| price_clock | is the row a valid traded observation, or stale/suspended? | 34 | `E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet`, `QC_FAILURE_MODE_EVIDENCE.csv` (PRICE_CLOCK 8/57) |
| reference | is the anchor a clock-valid pre-event close within 5 sessions? | 34 | same + `reference_class`, `reference_staleness_sessions` columns (REFERENCE 6/57) |
| corp_action | is the price series adjusted/validated across the event window? | 34 | `CORPORATE_ACTION_MASTER_V6.csv`, `P2_A32D_RIGHTS_TERMS_AUDIT.csv` (CORPORATE_ACTION 2/107) |
| boundaries | does the path end at the next primary event / unresolved discontinuity? | 32 | `boundary`/`boundary_event_id`, `outputs/ABLATION_MATCHED_PATH_DETAILS.csv` (BOUNDARY 2/18 pairs) |

Gate-removal effects that the manuscript reports are readable directly from
`FINAL_QC_ABLATIONS.csv` (matched denominators, MRL/KM columns) and from
`E4_QC_ABLATION_RESULTS.csv` (`events_added`, `events_removed`, `mrl_median_delta`,
`recovery100_delta`). The three measurement-only gates (price_clock, reference, corp_action)
return n = 34 in the engine ablation table, i.e. they change paths, not membership.

---

## 6. Measurement chain — where each number is born

1. **Trading session / effective session.** `market_calendars()` in `scripts/vdq/price_qc.py`
   builds each market's session index as the sorted distinct `date` values of the price panel
   (ID 1,320 · MY 1,346 · TH 1,330 · VN 1,345 sessions; 5,341 market-date pairs). The effective
   session is then: same session if the local timestamp is at or before the market cutoff
   (Jakarta 16:00, Kuala Lumpur 17:00, Bangkok 16:30, Ho Chi Minh City 15:00 — `config/historical_qc_params_v1_1.json`),
   otherwise the next session. **There is no standalone exchange-calendar artifact** in any
   release; the calendar is an emergent property of the vendor panel. 80 event-level mapping
   decisions are persisted with reason codes in `P2_EFFECTIVE_SESSION_RESCUE.csv`.
2. **Clock validity.** `price_qc.classify()` flags stale/provider-carried runs
   (`stale_run_min_sessions` = 5), unresolved corporate-action discontinuities, and zero-volume
   rows; only `VALID_TRADED_OBSERVATION` (109,575 of 111,586 path rows) and
   `VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE` (2,001) advance the clock. 10 path rows are
   STALE_OR_PROVIDER_CARRIED and are retained only as evidence of the defect.
3. **Reference price.** latest clock-valid close strictly before the effective session, admissible
   only within 5 sessions. Persisted as `reference_price`, `reference_date`, `reference_class`,
   `reference_staleness_sessions`; 33 distinct security-date reference rows in the flags table for
   the 34 events (two events can share one anchor date).
4. **Boundary.** `b_i` = effective session of the next primary event on the same security;
   `κ_i` = first unresolved corporate-action discontinuity. 7 of the 34 outcome records carry a
   finite boundary (6 distinct dates), the other 27 are right-censored administratively at
   2026-06-01. 13 of the 46 active candidates carry a boundary, so six candidates are excluded by
   later gates after their boundary is computed.
5. **Path and outcome.** Retained observations between `s_i` and `min(b_i, κ_i)`; MRL = min
   (P/ref − 1) over the condition-specific retained observations; recovery = first retained
   observation at or above reference; `duration` is censored otherwise (main condition:
   33 recovered, 1 `ADMINISTRATIVE_END`). 9,205 retained observations, 33 analysis episodes.
6. **Estimands.** `outputs/FINAL_KM_CURVES.csv` (26 rows) and
   `SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv` (16 rows) carry KM/RMST identification and risk
   sets; no prespecified 20/40/60/100 horizon passes the support rule in
   `config/final_analysis_v1.json` (identified, ≥ max(10, ⌈0.2N⌉) at risk, ≥ 5 securities).
7. **Bootstrap.** `config/e4_policy_v1.json`: `bootstrap_reps` = 2,000, `bootstrap_seed` = 2026110205,
   `fresh_evaluation_seed` = 2026110204. Outputs: `outputs/E4_SECURITY_CLUSTER_BOOTSTRAP.json`
   (per condition/horizon, with `rec_draws_not_identified`), `outputs/SURVIVAL_CLUSTER_BOOTSTRAP.json`
   (B0 arm, e.g. 188/2,000 non-identified draws at h=100), `outputs/PAIRED_SECURITY_BOOTSTRAP.json`
   (seed 2026110301, 18 pairs, 14 security clusters, mean-delta CI [−9.15 pp, +2.72 pp]).

---

## 7. Redistribution status of every tier

| Status | Artifacts | Basis |
|---|---|---|
| **Vendor-restricted** | `FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet`, `SEC-a6e2fb0f…csv` (SCB overlay), `AUDITED_A32B_PRIMARY_REGISTRY.csv` (contains provider headlines/URLs), and everything derived at row level: `E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet`, `outputs/E4_PRICE_PATH_OBSERVATIONS.parquet`, `outputs/B0_RECONSTRUCTED_PATHS.parquet` | Exchange EOD terms (HOSE/IDX/SET/Bursa). The publication branch withholds exactly these and records their SHA-256 so a rights-holder can rebuild/verify (`DATA_AVAILABILITY.md`). |
| **Project-generated** | registry, cohort, outcomes, ablations, bootstrap JSONs, manifests, matched/common-support tables, policy/config files | Author-produced; redistributable with the package subject to the repository licence. |
| **Captured public document** | `evidence/documents/` (115), `evidence/text/` (115), `evidence/pages/` (19), `evidence/acquisition/` (65), `SOURCE_TO_EVENT_LINEAGE.csv`, `DOCUMENT_MANIFEST.csv`, `RECOVERED_DOCUMENT_REVIEW.csv`, `P2_A32B_VN_330_PRIMARY_PROVENANCE.csv` | Publicly reachable issuer/exchange filings, but copyright stays with the issuer/exchange — publicly accessible is not re-licensable. Shipped as hashes + URLs in the publication branch, bytes only in the private release. |
| **Derived view (no independent bytes)** | 25,657 population; 34-event outcome slice; reference/boundary slices; derived session calendar | Reproduced by code from a parent artifact; the inventory records the parent's hash and states the derivation rule. |

---

## 8. Integrity findings from this pass

1. **All 45 hashed inventory files verify.** The inventory has 47 rows: 45 carry a computed file
   SHA-256 (the other two are directories) and every one of the 45 that lives inside the sealed
   release matches its `SHA256SUMS.txt` entry byte for byte. Files outside the release (A32B, V6
   panel, `P2_FINAL_*`, `P2_A32D`, `P2_EFFECTIVE_SESSION_RESCUE.csv`) are outside the manifest by
   construction; their hashes were recomputed and match `evidence/ANALYSIS_INPUT_CHECKSUMS.csv` and
   `V6_INPUT_PROVENANCE_AUDIT.csv` where those record them (e.g. panel
   `f357219c8483e2564f52c75c70d2dd6333b0a8550d217857e420227293c93848`).
2. **The release's own seal currently reports FAIL — one file.** `SEAL_VERIFICATION.json`
   (2026-11-12) lists `changed: ["README_REPRODUCE.md"]` against 1,072 covered files. Confirmed
   here: actual `906485d2c428558b2c876e75cb9b1dd9cfa73e94111eb4d9ddaae9d595658193` vs manifest
   `e2d1f624d3d4e8ee1f931f5460435ae2a369608df878dc21971701cc805d7f48`. No data or result file is
   implicated; the documentation file was edited after sealing and the manifest was not re-cut.
3. **The publication branch is a subset, as designed.** Present: registries, cohort, outcome,
   ablation and result tables (byte-identical to the release, e.g. `FINAL_EVENT_REGISTRY.csv`
   `5f237cb1ce727c20…` in both trees). Absent: the price panel, the 297,736-row price/clock flags,
   the 111,586-row path observations, the 12,311-row B0 paths, and all document bytes. Any
   robustness check that needs per-observation prices must run against the private release.
4. **Six reviewed records have no parent in the 25,657 corpus.** `E4PUB-20d651ea…`,
   `E4PUB-8e03beb7…`, `E4PUB-9f88143c…`, `E4PUB-ab3530d4…`, `E4PUB-d2a30a19…`,
   `E4PUB-dc0868d4…` (all Indonesia) exist only via public-source intake
   (`outputs/E4_NEW_SOURCE_INTAKE_EVENTS.csv`). The cohort labels them
   `sampling_frame_membership = OUTSIDE_ORIGINAL_EXCHANGE_DISCLOSURE_FRAME`; the other 353 are
   `ORIGINAL_EXCHANGE_DISCLOSURE_FRAME`.
5. **Source coverage is 27 of 34, not 34 of 34.** `SOURCE_TO_EVENT_LINEAGE.csv` covers 27 of the
   34 final events (115 distinct documents). The 7 without a captured original are
   `P2A32VN-5379a84d…` (CII), `P2A32VN-bb0ffbd6…` (REE), `P2A32VN-ec576e77…` (CII),
   `V9EVT-32d2d5a4…` (GGRM), `V9EVT-de73de3e…` (PTPP), `V9EVT-e7e67abe…` (BJC),
   `V9EVT-fbd93fa4…` (BCP). Only one of the seven (`V9EVT-de73de3e…`) appears in the 53-packet
   `SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv` ledger, which is otherwise dominated by Malaysian
   packets (28 of 53). **The missing-original ledger does not enumerate all seven gap cases.**
6. **Calendar is derived, never captured.** Consequence: an exchange holiday that the vendor
   omitted is invisible to every session count, clock index and horizon in the study. This is a
   structural limitation of the design, not a defect introduced by the audit.
7. **The review frame is packet-driven, not flag-driven.** The population carries
   `manual_review_flag = True` on 1,374 of 25,657 disclosures; only 85 of the 353 in-population
   reviewed records carry that flag. The 359 records map to 287 adjudication packets
   (`HA-####`, 294 packets in `inputs/label.xlsx`). A reviewer reconstructing the review sample
   by filtering `manual_review_flag` will not reproduce the 359.

---

## 9. How to rebuild, and what cannot be rebuilt

```powershell
# verify the sealed release without regenerating anything
$env:PYTHONDONTWRITEBYTECODE='1'
python -X utf8 scripts/seal_release.py --verify        # currently reports the README mismatch of §8.2

# full re-derivation (copy the release to a new additive directory first)
python -X utf8 scripts/run_finalization.py
```

Cannot be rebuilt from the publication branch alone: per-observation prices and every table that
depends on them (price/clock flags, path observations, B0 paths). Can be rebuilt from the
publication branch: registry, five axes, cohort membership, ablations, matched and common-support
summaries, bootstrap JSONs (seeds and replication counts are in the files), source manifests.
