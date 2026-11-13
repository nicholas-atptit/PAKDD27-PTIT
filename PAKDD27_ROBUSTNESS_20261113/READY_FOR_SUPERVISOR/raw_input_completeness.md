# Raw-input completeness — PAKDD 2027 robustness package

Prepared: 2026-11-13. Every verdict below rests on a path that was opened in this session and a
row count computed from it. "EXISTS" means a persisted artifact with the stated grain; "PARTIAL"
means the information exists but is incomplete, derived rather than captured, or stored only as
columns/flags rather than as its own artifact; "MISSING" means no artifact was found in the
private project tree or in any historical release. Nothing under `K:/VSEF NEW PAPER` was modified.

Roots searched: the sealed release `PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`, its upstream
releases (`paper2_final_submission`, `paper2_primary_shock_recovery_a32b`,
`asean_event_recovery_v6_full_coverage`, `paper2_rights_offering_price_integrity`,
`paper2_primary_shock_recovery`, `PAKDD2027_HUMAN_LABEL_INTEGRATION`, `PAKDD2027_ACTIVE_REMEDIATION`),
the prior audit root `PAKDD2027_AUDIT_20261112`, and the publication branch
`K:/PAKDD27_GITHUB_PUBLICATION`. Session calendars and the price panel were deliberately searched
outside the publication branch, which excludes vendor price data by design.

---

## 1. Verdict table

| # | Required input | Verdict | Path (evidence) | Rows |
|---|---|---|---|---:|
| 1 | Original disclosure corpus | **EXISTS** | `paper_outputs/paper2_primary_shock_recovery_a32b/AUDITED_A32B_PRIMARY_REGISTRY.csv` | 39,665 disclosures, 205 securities, 2021-01-04 → 2026-07-01 |
| 2 | The reported 25,657 disclosures | **EXISTS as a derived view** (no separate artifact) | same file, filtered by `scripts/vdq/io.py::population()`; 187 securities, 2024-01-02 → 2026-06-01 | 25,657 (PK `event_id_v9` unique) |
| 3 | The 359 reviewed records | **EXISTS** | `FINAL_EVENT_REGISTRY.csv` (byte-identical to `E4_CORRECTED_EVENT_REGISTRY.csv`) | 359 across 287 packets, 101 securities, 2024-01-04 → 2026-05-29 |
| 4 | Five record-axis fields and definitions | **EXISTS with caveat** | `EVENT_CLASSIFICATION_RECONCILIATION.csv` (coded values); definitions in manuscript §taxonomy and `config/e4_policy_v1.json`; reviewer origin `inputs/label.xlsx` sheet `packet` | 359 axis rows; 294 packets in workbook; adjudicator column empty in all 359 |
| 5 | Six quality-gate decisions and audit trails | **EXISTS** | `E4_QC_ABLATION_RESULTS.csv` (6 gate rows), `FINAL_QC_ABLATIONS.csv` (6 conditions), `QC_FAILURE_MODE_EVIDENCE.csv` (11 modes), `outputs/E4_RELEASE_GATES.csv` (8 gates) | 6 / 6 / 11 / 8 |
| 6 | B0 canonical disclosures (107) | **EXISTS** | `inputs/HUMAN_INFORMED_EVENT_REGISTRY.csv`, condition `B0_ORIGINAL_FROZEN`; identical to population `primary_shock_final = True` | 107 (all `active = True`) |
| 7 | Final active candidates (46) | **EXISTS as a flag** (no standalone table) | `FINAL_ANALYTICAL_COHORT.parquet`, `condition = FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS ∧ active = True` | 46 across 33 securities, 44 packets, 46 canonical groups |
| 8 | The 34-event final cohort | **EXISTS as a filter** (no standalone table) | `FINAL_EVENT_LEVEL_OUTCOMES.csv`, `condition = FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS` | 34 events, 27 securities, 33 analysis episodes, 9,205 path observations |
| 9 | The 18 source-linked matched pairs | **EXISTS inside a larger table** | `MATCHED_EVENT_COMPARISON.csv`, `match_scope = SOURCE_LINKED_UNDERLYING_EVENT` | 18 of 63 rows (14 `paths_unchanged = True`, 4 changed) |
| 10 | Historical OHLCV price observations | **EXISTS (vendor-restricted)** | `asean_event_recovery_v6_full_coverage/FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet` + `raw_acquisition/prices/yahoo_chart/Thailand/SEC-a6e2fb0f72c7ab6ba0a455e9.csv` | 296,741 + 995 = 297,736 security-days, 227 securities, 2020-12-01 → 2026-06-01 |
| 11 | Trading-session calendars and effective-session mappings | **PARTIAL** | No satellite calendar file exists. Sessions are derived: `scripts/vdq/price_qc.py::market_calendars()` = distinct panel dates per market (ID 1,320 · MY 1,346 · TH 1,330 · VN 1,345). Event-level mappings persisted in `paper2_primary_shock_recovery/P2_EFFECTIVE_SESSION_RESCUE.csv` | 5,341 market-date pairs derived; 80 persisted mapping decisions with reason codes |
| 12 | Reference-price calculations | **EXISTS as columns** (no standalone table) | `FINAL_EVENT_LEVEL_OUTCOMES.csv` (`reference_price`, `reference_date`); `E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet` records which security-days were used as anchors | 34 references for 34 events (33 distinct security-date anchors, 27 securities) |
| 13 | Next-event / next-outcome-eligible boundaries | **EXISTS as columns** | `boundary`, `boundary_event_id` in the cohort/outcome tables; counterfactual in `E4_WITHOUT_BOUNDARIES` | 7 of 34 outcome records carry a finite boundary on 6 dates; 27 run to 2026-06-01; 13 of 46 active candidates carry a boundary |
| 14 | Event-level observation clocks | **EXISTS** | `outputs/E4_PRICE_PATH_OBSERVATIONS.parquet` (`clock_index`, `validity_class`, `boundary`) | 111,586 rows over 13 conditions (9,205 for the 34-event main condition); validity: VALID_TRADED 109,575 · LIMITED_EVIDENCE 2,001 · STALE_OR_PROVIDER_CARRIED 10 |
| 15 | Recovery and censoring records | **EXISTS** | `FINAL_EVENT_LEVEL_OUTCOMES.csv` (`recovered`, `censor`, `duration`, `rec_obs`, `relapse*`); `SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv`; `outputs/FINAL_KM_CURVES.csv` | 418 outcome rows (34 main: 33 recovered, 1 `ADMINISTRATIVE_END`); 16 identifiability rows; 26 KM rows |
| 16 | Original gate-ablation outputs and scripts | **EXISTS** | `E4_QC_ABLATION_RESULTS.csv`, `FINAL_QC_ABLATIONS.csv`, `outputs/ABLATION_MATCHED_PATH_DETAILS.csv`, `scripts/run_e4.py`, `scripts/final_analysis.py` | 6 engine gates / 6 final conditions; 110-line `run_e4.py` and 213-line `final_analysis.py` |
| 17 | Bootstrap configurations, seeds and outputs | **EXISTS** | `config/e4_policy_v1.json` (`bootstrap_reps` 2,000 · `bootstrap_seed` 2026110205 · `fresh_evaluation_seed` 2026110204); `outputs/PAIRED_SECURITY_BOOTSTRAP.json` (seed 2026110301, 18 pairs, 14 clusters); `outputs/SURVIVAL_CLUSTER_BOOTSTRAP.json`; `outputs/E4_SECURITY_CLUSTER_BOOTSTRAP.json` | 3 output files; 2,000 replications each |
| 18 | Source artifacts for all 34 events | **PARTIAL — 27 of 34** | `SOURCE_TO_EVENT_LINEAGE.csv` + `evidence/documents/` (115 files, 107,955,696 bytes) + `evidence/text/` (115) + `evidence/pages/` (19). Seven events have no captured original: `P2A32VN-5379a84d`, `P2A32VN-bb0ffbd6`, `P2A32VN-ec576e77`, `V9EVT-32d2d5a4`, `V9EVT-de73de3e`, `V9EVT-e7e67abe`, `V9EVT-fbd93fa4` | 117 lineage rows / 116 events / 115 distinct documents; 27 of the 34 outcome events covered |
| 19 | Source recovery and validation records | **PARTIAL** | `RECOVERED_DOCUMENT_REVIEW.csv` (115), `evidence/DOCUMENT_MANIFEST.csv` (86), `evidence/DOCUMENT_PROCESSING_INDEX.csv` (86), `SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv` (53), `evidence/acquisition/` (65 entries incl. `REQUESTS.jsonl` with 113 request records), `evidence/ISSUER_ROUTE_INSPECTION.csv` (6) | Ledger covers 53 packets / 51 events, 28 Malaysia + 25 Indonesia — but only **1 of the 7** uncovered final events above |

**Score (19 inputs): 11 EXISTS (1, 3, 4, 5, 6, 9, 10, 14, 15, 16, 17), 5 EXISTS-but-derived
(2, 7, 8, 12, 13), 3 PARTIAL (11, 18, 19), 0 MISSING.** No required input is wholly absent: the
one thing that could have been missing — the vendor price panel — was located in the V6 release
rather than the publication branch, as instructed, and its session calendar turned out never to
have existed as a captured artifact.

---

## 2. Count reconciliation: seven numbers, four populations, one nested chain

### 2.1 What each number counts

| Number | Population it counts | Definition as implemented | Evidence |
|---:|---|---|---|
| **25,657** | enumerated disclosures | every official disclosure row in the audited A32B registry whose `security_id` is one of the 196 study-universe securities **and** whose `event_date` falls in 2024-01-01 → 2026-06-01. Includes routine notices: `semantic_status` = ROUTINE_EVENT 23,602 · NOT_ASSESSABLE 1,369 · SECONDARY_EVENT 359 · UPDATE_CHAIN 207 · HIGH_CONFIDENCE_PRIMARY_SHOCK 58 · PRIMARY_SHOCK_HIGH_CONFIDENCE_METADATA 49 · DUPLICATE 12 · REJECTED 1. Markets: Indonesia 8,067 · Thailand 7,899 · Malaysia 5,245 · Vietnam 4,446; 187 securities span the window, 9 of the 196 have no row in it. Filter flags: `primary_shock_final = True` on **107**, `manual_review_flag = True` on **1,374** | `AUDITED_A32B_PRIMARY_REGISTRY.csv` + `scripts/vdq/io.py::population()` |
| **359** | reviewed disclosure records | one row per disclosure taken into adjudication: **107** `original_registry_member = True` (the B0 canonical set) + **252** added by review. 353 sit inside the 25,657 population; 6 are `E4PUB-*` records built from public-source intake and are labelled `OUTSIDE_ORIGINAL_EXCHANGE_DISCLOSURE_FRAME`. Grain = reviewed disclosure; 287 adjudication packets; 101 securities | `FINAL_EVENT_REGISTRY.csv`, `FINAL_ANALYTICAL_COHORT.parquet` |
| **107** | canonical B0 disclosures | records the original pipeline treated as primary shocks and carried as its registry, 2024-01-15 → 2026-05-11, 40 securities. Exactly equals `primary_shock_final = True` in the 25,657 population and equals `B0_ORIGINAL_FROZEN` rows, all `active = True`. All 107 survive into the 359 | `inputs/HUMAN_INFORMED_EVENT_REGISTRY.csv` (B0 slice), `paper2_final_submission/P2_FINAL_PRIMARY_REGISTRY.csv` |
| **57** | B0 outcome-eligible disclosures | the 107 minus 50 excluded at B0 for measurement reasons recorded in the table: `RIGHTS_TERMS_UNAVAILABLE` 41 · `ZERO_RETAINED_CLOCK` 6 · `FROZEN_TECHNICAL_FAIL_NO_PERMITTED_SERIES` 3. `outcome_eligible = True` on 57, across 33 securities. These are the "57 post-event price paths" the paper reproduces | `inputs/HUMAN_INFORMED_EVENT_LEVEL_OUTCOMES.csv` (B0 slice), `outputs/B0_RECONSTRUCTED_PATHS.parquet` (12,311 observations) |
| **46** | final active candidates | main-condition records that remain in the working cohort after the semantic, canonical and instrumental gates, before the measurement gates: `condition = FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS ∧ active = True`. 33 securities, 44 packets, 46 canonical groups, 13 of them with a finite boundary. Sensitivity range across the 13 conditions: 4 (strict) to 110 (semantic gate removed) | `FINAL_ANALYTICAL_COHORT.parquet` |
| **34** | final outcome records | the 46 minus 12 excluded by the measurement gates with recorded reasons: `NO_PERMITTED_PRICE_SERIES` 5 · `REFERENCE_STALENESS_EXCEEDS_CEILING` 3 · `ZERO_RETAINED_VALID_CLOCK` 2 · `ISSUER_RIGHTS_ECONOMIC_ADJUSTMENT_UNVALIDATED` 1 · `STAPLED_SECURITY_PRICE_EXPOSURE_MAPPING_UNRESOLVED` 1. `outcome_eligible = True` on 34, across 27 securities, 33 analysis episodes (one security contributes two episodes), 9,205 retained observations; 33 recovered, 1 censored `ADMINISTRATIVE_END` at 2026-06-01 | `FINAL_EVENT_LEVEL_OUTCOMES.csv` (`FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS`) |
| (aux) **18** | matched pairs | source-linked underlying-event pairs used for paired contrasts: 18 of 63 rows in `MATCHED_EVENT_COMPARISON.csv`; 14 paths unchanged, 4 changed; the remaining rows are 7 same-record diagnostics and 38 unmatched composition rows (29 removed, 9 added) | `MATCHED_EVENT_COMPARISON.csv` |

### 2.2 The identities that do hold

```
107 + 252                     = 359      reviewed records (107 B0 members carried forward)
57  ⊂ 107,  107 − 57          =  50      B0 outcome exclusions
34  ⊂ 46  ⊂ 359               =         nested membership (34 of the 46 survivors)
46 − 34                       =  12      measurement-gate exclusions
359 × 13 conditions           = 4,667    cohort rows (13 = 1 main + 1 strict + 5 unresolved sensitivities + 6 gate ablations)
Σ per-condition outcomes      = 418      (56+46+38+34+34+34+34+33+32+32+30+13+2)
25,657 ∩ 359                  = 353      reviewed records inside the enumerated corpus
107 ∩ 359                     = 107      every B0 canonical record was reviewed
57  ∩ 34                      =  23      only 23 of the 57 B0 outcomes survive as final outcomes
296,741 panel + 995 overlay   = 297,736  price/clock flag rows
```

### 2.3 Why 25,657 → 359 is **not** an eligibility filter

This is the one step where the arithmetic can mislead. The 359 review records are not "the
qualifying subset" of the 25,657:

* The population's own triage flag (`manual_review_flag = True`, 1,374 rows) overlaps the 359 at
  only **85 records**. Re-filtering the corpus by that flag reproduces neither the 359 nor its
  membership.
* The review frame was assembled from **287 adjudication packets** (`packet_ids` are `HA-####`;
  `inputs/label.xlsx` holds 294 packets with `Q1…Q6` reviewer fields), each packet being a
  candidate disclosure raised for manual adjudication from the source reconciliation work. 6 of
  the 359 records (`E4PUB-*`) have no parent row in the corpus at all.
* Consequently 25,657 → 359 is a **selection into review**, unquantified as a probability sample
  (`REGISTRY_COMPLETENESS_LIMITS.csv`: "Distinct omitted underlying-event population total —
  NOT_ESTABLISHED"; `outputs/E4_PROBABILITY_SAMPLE_REASSESSMENT_176.csv` and
  `E4_FALSE_EXCLUSION_ESTIMATES.csv` exist precisely because inclusion probabilities are only
  partial). Nothing in the package licenses reading 34/25,657 as a rate.

### 2.4 Do the seven numbers share a grain?

**No — they occupy three different grains and two different vintages.**

| Grain | Members | Unit of observation |
|---|---|---|
| disclosure | 25,657; 107; 57 | one official disclosure row for one security |
| reviewed record | 359; 46; 34 | one adjudicated disclosure record (superset of the 107) |
| outcome | 57; 34 | one event with a valid reference, clock and retained path |
| comparison | 18 (and 63) | one underlying-event pair, not a disclosure |

Two vintages coexist inside that grain map: the **B0 vintage** (107 → 57) produced by the frozen
original pipeline from the 2024-01-15 → 2026-05-11 registry, and the **final vintage** (359 → 46
→ 34) produced by the audit from the 2024-01-04 → 2026-05-29 review frame. They are linked, not
nested: all 107 B0 records were reviewed, but only 23 of the 57 B0 outcomes remain outcome-eligible
after remediation, so the 34-event cohort is 23 survivors + 11 newly admitted events, not a subset
of the 57. Any sentence that reads "of the 57 original outcomes, 34 survive" is wrong on both the
denominator and the membership.

---

## 3. What a reviewer still cannot verify from the public branch

1. **Prices.** The panel, the 297,736-row flag table, the 111,586-row path observations and the
   12,311-row B0 paths are absent from `K:/PAKDD27_GITHUB_PUBLICATION` (verified by direct
   presence test). Every MRL, reference, clock and boundary claim needs the private panel or an
   equivalent licensed feed.
2. **Session calendars.** No exchange calendar was ever captured; sessions are the union of vendor
   dates. A missing trading day in the vendor feed cannot be detected from any shipped artifact.
3. **Seven source documents.** 27 of 34 final events are backed by captured bytes; the other seven
   have neither a document nor (except one) a missing-original ledger entry. The source-supported
   claim for those seven rests on titles/URLs, not on verified text.
4. **Human adjudication.** `human_adjudicator_final_label` is empty for all 359 records; the
   five-axis coding is machine-assisted with source citation, which is why H4 is recorded as
   `NOT_ESTABLISHED` rather than "human-validated".
5. **Seal state.** `scripts/seal_release.py --verify` will report FAIL until `README_REPRODUCE.md`
   is either restored to `e2d1f624…` or the manifest is re-cut; every data and result file
   currently matches its recorded digest.
