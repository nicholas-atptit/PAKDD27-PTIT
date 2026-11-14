# Data Validity and Downstream Integrity Report

**Study.** *Post-Shock Price Paths and Recovery in Four ASEAN Equity-Market Samples, January 2024–1 June 2026* (frozen release `paper_outputs/paper2_final_submission`).

**Workspace.** `paper_outputs/PAKDD2027_DATA_VALIDITY_EXPERIMENTS_20261101T104910/`.

**Ruleset.** VDQ-QC-1.1.1. All corrections are a **retrospective, post-hoc** data-quality evaluation; the original results had been inspected before any rule was written.

## 1. Research objective

Determine:

1. whether rule-based quality controls detect and remove measurement-invalid registry events and price observations in a multilingual, four-market disclosure-event dataset;
2. how those corrections propagate, directly and through event ordering and censoring, into the study's path estimands (MRL, first bottom, first-passage recovery and KM, RMST100, relapse).

## 2. Original data problems (verified in this experiment)

| Problem | Evidence | Scale |
|---|---|---|
| Insider/related-party trades in share-purchase rights accepted as issuer **rights offerings** | Frozen lexicon `quyền mua cổ phiếu` has no subject check (`p2_a32_vietnamese_bridge.py:875`); headlines name the insider | 38 of the 41 frozen "rights" rows (SHB 22, HCM 9, GMD 7) |
| Warrant expiry/delisting notices accepted as **share suspensions** | `<TICKER>-W<n>` instrument in headline | 10 primaries (31 such notices in the population) |
| **Diacritic-folding collision**: company name "No Va" + "khoản vay" (loan) matched the fire/explosion rule | Rule `n[oổ]` (accent optional) + unbounded `kho` (`…bridge.py:869`); NVL evidence span | 1 primary (and other NVL records outside the window) |
| Rights issue recorded as a non-rights capital action | "Deadline of Trading of Rights Issue … (TOWR-R)" | 1 primary |
| **Canonicalization failures**: notices, offer documents, regulator letters and result reports of one tender offer treated as separate primaries; identical record-date notices; a re-posted warrant notice | Same targets (NBB, SBB, REE, TCC Land) and session clusters | 12 duplicate/update rows; these created spurious next-shock boundaries |
| **Vacuous price-validity flag**: `safe_for_recovery=True` on 100% of 296,741 rows | Panel profile | — |
| **Suspended-security stale prices** | THAI close constant at 3.2066 Dec 2024–Jul 2025, 0 volume; official SET disclosure "trading resumption on SET from August 4, 2025" | 1,021 rows; 6 outcome paths |
| **Market-wide provider-carried rows** | 20+ Thai securities with zero volume and an unchanged close on the same five sessions (9–15 Jul and 16–20 Sep 2024) | 160+ rows |

## 3. Validation evidence and adjudication coverage

Details are in `QC_EVIDENCE_COVERAGE.md`. **No human labels exist** in the repository: the 600 prepared review packets are all pending. This experiment therefore uses four sources:

- **AI-assisted provisional adjudication of all 107 registry rows.** In-sample, because these rows were also the rule-development set.
- **A blinded, AI-adjudicated held-out sample of 176 rejected disclosures.** Stratified by market × detector stratum and drawn after the ruleset freeze; its hashes are recorded.
- **Official disclosures** (suspension, rehabilitation, resumption) as independent evidence for price flags.
- **Cross-sectional market patterns** as independent evidence for provider gaps.

Human-verified precision and recall are **NOT_ESTIMABLE**.

## 4. Corrected data construction

| Output | Content |
|---|---|
| `outputs/CORRECTED_EVENT_REGISTRY.csv` | 107 rows, original vs. corrected family, eligibility, canonical ID, duplicate group, boundaries, rationale |
| `outputs/EVENT_ADJUDICATION_LEDGER.csv` | Rule decision vs. AI reference label, verification level, review queue |
| `outputs/CORRECTED_PRICE_VALIDITY_FLAGS.parquet` | 297,736 rows; validity class and reason; no prices redistributed |
| `outputs/CORRECTED_EVENT_TIMELINE.csv` | Effective session, reference (date, class, staleness), boundary, a_i, n_i, path length, eligibility |
| `outputs/CORRECTED_OUTCOME_COHORT.parquet`, `outputs/CORRECTED_EVENT_LEVEL_OUTCOMES.csv` | 33 events from 25 securities |

The frozen release is untouched; all 50 SHA-256 checks pass (`test_frozen_release_untouched`).

**Registry adjudication (107):**

| Status | Rows | Detail |
|---|---|---|
| CONFIRMED_VALID | 38 | |
| CONFIRMED_INVALID | 49 | 38 insider/holder trades, 10 warrant administration, 1 debt documentation |
| DUPLICATE_OR_UPDATE | 12 | |
| WRONG_EVENT_FAMILY | 2 | TOWR → rights; BTS 2024-08-02 → compound announcement including a rights offering |
| REQUIRES_HUMAN_REVIEW | 6 | |

The review queue holds 8 rows.

**Rights resolution.** Of the 41 frozen rights rows:

- 38 are insider/related-party trades, so they are not primaries;
- 2 are identical GMD record-date notices (one underlying offering);
- 1 is the LPB board resolution.

Issuer-level rights events after correction number 4: GMD, LPB, TOWR, and BTS (compound). All remain outcome-ineligible because the offer terms are unavailable.

**Thai suspension-related records.** All 10 warrant notices are invalid; THAI's resumption notice goes to review; the YTLPOWR share-trading halt remains valid. No other warrant-administration notice was a primary (31 in the population, 10 accepted).

**NVL and TOWR.**

- NVL is invalid: routine debt documentation, with no fire concept under exact diacritics.
- TOWR is a valid issuer rights event and outcome-ineligible under the frozen rights rule.

## 5. Quality-control design

Ten gates (QC1–QC10) are specified in `QC_GATE_SPECIFICATIONS.md`. Every gate is deterministic, parameterized, versioned and reason-coded.

No gate uses an event ID or ticker. A test enforces this, and also that QC code never imports the reference standard.

There are 18 tests (unit with labelled synthetic fixtures, integration, regression, governance); all pass (`logs/pytest_junit.xml`).

## 6. Detection effectiveness (Experiment A)

Unweighted counts with Wilson 95% CIs. Sources: `outputs/QC_DETECTION_EFFECTIVENESS.csv`, `QC_ERROR_CONFUSION_MATRICES.csv`.

| Gate | Set | TP/FP/FN/TN (review) | Precision | Recall |
|---|---|---|---|---|
| QC2+QC3 semantic invalidity | Registry 107, **in-sample** | 49/0/0/50 (8) | 1.00 [0.93, 1.00] | 1.00 [0.93, 1.00] |
| QC3 family consistency | Registry, in-sample | 1/1/0/105 | 0.50 [0.09, 0.91] | 1.00 [0.21, 1.00] |
| QC4 canonicalization v1.0 | Registry valid subset (58), in-sample | 8/1/4/45 | 0.89 [0.57, 0.98] | 0.67 [0.39, 0.86] |
| QC4 canonicalization v1.1 | same | 11/1/1/45 | 0.92 [0.65, 0.99] | 0.92 [0.65, 0.99] |
| QC2 insider/holder-trade detector | **Held-out 176** | 8/13/13/142 | **0.38 [0.21, 0.59]** | **0.38 [0.21, 0.59]** |
| QC2 warrant-administration detector | Held-out | 0/0/2/174 | NOT_ESTIMABLE | 0.00 [0.00, 0.66] |
| QC3 debt-documentation detector | Held-out | 24/3/1/148 | 0.89 [0.72, 0.96] | 0.96 [0.80, 0.99] |
| QC3 concept screen as missed-primary flag | Held-out (34 uncertain abstained) | 13/45/1/83 | 0.22 [0.14, 0.35] | 0.93 [0.69, 0.99] |
| QC7 stale/suspended runs | All 32 flagged runs | 27 confirmed, 5 unverified, 0 contradicted | 1.00 [0.88, 1.00] on verified runs | — (no unflagged non-trading found in 8 official-disclosure checks) |
| QC8 reference validity | 104 events with series | 5/0/0/99 | 1.00 [0.57, 1.00] | FN not independently estimable |

**Price negative controls.**

- 0 of 35,083 traded unchanged-close rows were rejected.
- 0 of 3,512 isolated zero-volume rows were rejected.
- 1,213 of 297,736 rows (0.41%) were removed from the clock: 1,021 suspended, 190 stale, 2 discontinuities.

**Takeaways.**

- **Effective** on this dataset: the semantic gates on Vietnamese records, the price gates, and canonicalization v1.1.
- **Unreliable:** the insider detector on English/Malay text, measured out of sample.
- **Weak precision:** the concept screen for missed primaries; it is suitable only as a triage queue.
- **Cannot be concluded:** human-verified accuracy, because the necessary data does not exist.

## 7. False-positive and false-negative analysis

Every FP and FN is listed in `outputs/QC_FALSE_POSITIVE_FALSE_NEGATIVE_AUDIT.csv`. The root causes and status are in `QC_RESIDUAL_FAILURES.md` (R1–R11). The most important for interpretation:

- **R8, original-registry false exclusions.** 14/176 held-out rejected disclosures qualify under the frozen ontology:
  - WSKT PKPU insolvency proceedings ×4;
  - regulator and customs penalties;
  - court and arbitration rulings;
  - major contracts;
  - an issuer rights record date;
  - a takeover result.

  The design-weighted estimate is about 590 of 25,550 (SE ≈ 431), or about 160 within concept-flagged strata. The corrected registry is a **cleaned subset, not a complete registry**.
- **R2.** Same-session distinct events (TPIPL) are merged as a joint shock.
- **R4.** The insider detector does not transfer to English/Malay disclosures.

## 8. Downstream measurement changes (Experiment B)

Details are in `DOWNSTREAM_ESTIMATE_IMPACT.md`.

| Metric | B0 original | B5 corrected | Change |
|---|---|---|---|
| Outcome events / securities | 57 / 33 | 33 / 25 | −24 / −8 |
| Recovery@20 | 89.05% | 90.91% | +1.86 pp |
| Recovery@100 [pointwise CI] | 91.79% [82.00, 97.38] | 93.94% [82.38, 98.92] | +2.15 pp |
| Median full-path MRL | −14.74% | −19.51% | −4.77 pp |
| RMST100 | 12.70 | **not supported** (no path at risk at 100) | — |
| Relapse | 11/48 (22.92%) | 8/28 (28.57%) | +5.65 pp; denominator −20 |
| Recovered at first observation | 31 | 18 | −13 |

**Event-level paths.**

- 31 of 57 original outcome paths changed directly or indirectly: 27 removed (11 invalid, 9 duplicate/update, 5 stale-reference, 2 rights) and 4 retained paths changed.
- 3 events became newly eligible.
- 26 are unchanged.

**Matched events (30).** Rec@100 rose by 3.33 pp and median MRL fell by 2.99 pp. Most of the total-cohort change is therefore **composition**.

**Exploratory cluster bootstrap.** Rec@100 is [83.5, 100] in B0 and [83.3, 100] in B5. The changes are **correction-induced estimate changes**; no claim of a statistically significant difference is made.

**Rule-version sensitivity.** Under ruleset v1.0, B5 gives N=35, Rec@100 91.43%, and RMST100 12.49. The headline numbers depend on the canonicalization revision.

## 9. QC ablation (Experiment C)

`outputs/QC_ABLATION_RESULTS.csv` and FIG7.

- Semantic and canonical gates each carry large, independent value.
- Price-clock and reference gates are mutually redundant here; removing both re-admits all 5 stale references.
- The corporate-action gate has no marginal effect in B5.
- Boundary rebuild prevents 3 spurious zero-clock exclusions.

Effects are not additive; causal attribution is supported only for the single-gate reversions listed per event in `EVENT_LEVEL_CHANGE_ATTRIBUTION.csv`. Interactions are labelled.

## 10. Cross-market robustness (Experiment D)

`outputs/CROSS_MARKET_QC_SUMMARY.csv`. These are not national-market quality rankings.

| Market | Invalid | Wrong family | Duplicates | Price rows removed | Outcome N (B0 → B5) |
|---|---|---|---|---|---|
| Vietnam | 39 | 0 | 7 | 0 | 15 → 10 |
| Thailand | 10 | 1 | 3 | 1,205 (98.7% coverage retained) | 33 → 15 |
| Indonesia | 0 | 1 | 2 | 8 | 8 → 7 |
| Malaysia | 0 | 0 | 0 | 0 | 1 → 1 (no inference possible) |

Defect types are market-specific: semantic and canonicalization defects in Vietnam, instrument and price defects in Thailand.

**Price-rule robustness** (`outputs/PRICE_RULE_ROBUSTNESS.csv`). The prespecified K=5 was not tuned.

| K | Rows flagged | Of which unverified | B5 N | B5 Rec@100 |
|---|---|---|---|---|
| 2 | 2,737 | 299 | 33 | 95.45% |
| 3 | 1,711 | 143 | 33 | 95.45% |
| 5 | 1,211 | 90 | 33 | 93.94% |
| 10 | 1,052 | 31 | 33 | 93.94% |
| 20 | 1,052 | 31 | 33 | 93.94% |

Shorter thresholds raise the share of unverified rejections, which is the false-rejection risk. The cohort is invariant across K.

## 11. Remaining scientific limitations

1. All semantic reference labels are AI-assisted and provisional. The registry metrics are in-sample. The held-out labels were produced by the same agent that wrote the rules.
2. False exclusions in the original registry are not corrected. The corrected cohort inherits that selection, and adding missed primaries would also change boundaries.
3. 8 registry rows await human review. B5 includes 5 review-status outcome events (B5 excluding them: N=28).
4. Rights events remain unmeasured, because the terms are unavailable.
5. The corrected cohort is small (33 events, 25 securities, 5 with recurrent events). KM intervals assume independence; the cluster bootstrap is exploratory and wide.
6. RMST100 is no longer supported.
7. Next-shock censoring may be informative.
8. The Malaysian and Vietnamese branches remain observability-selected.
9. Ruleset revisions (v1.1, v1.1.1) were made after inspecting outputs: groupings for v1.1, a unit test for v1.1.1. Both versions are reported.

## 12. Reproducibility assessment

Instructions are in `README_REPRODUCE.md`; schemas in `DATASET_SCHEMAS.md`; checksums in `SHA256SUMS.txt` and `outputs/INPUT_CHECKSUMS.csv`.

- B0 reproduces the frozen release event by event: 0 mismatches.
- Corrected runs are deterministic (tested).
- Outputs were byte-identical before and after the v1.1.1 fix.

Limits:

- The original release generator cannot be re-executed: `paper2_primary_shock_recovery_a3/` is missing.
- Upstream disclosure acquisition was not re-run.
- There is no lockfile; versions are pinned in the log (Python 3.12.10, pandas 2.3.3, numpy 2.4.4).

## 13. Final scientific verdict

**Gates** (`DATA_VALIDITY_ACCEPTANCE_GATES.md`):

| Gate | Verdict |
|---|---|
| A | PASS |
| B | PASS_WITH_LIMITATIONS |
| C | PASS_WITH_LIMITATIONS |
| D | PASS |
| E | PASS_WITH_LIMITATIONS |
| F | PASS |
| G | PASS_WITH_LIMITATIONS |
| H | PASS_WITH_LIMITATIONS |
| I | PASS |

The experiments establish four things:

1. The frozen registry and price panel contained systematic, rule-detectable measurement defects with identifiable root causes.
2. Characteristic-based gates remove them with no observed false rejection of legitimate price observations. Semantic validity is supported only by AI-assisted labels.
3. The corrections change cohort composition substantially, deepen the median loss, raise relapse, and remove RMST100 support.
4. The original registry also has false exclusions that these gates do not repair.

The corrected dataset is **more valid than the frozen one, but it is not a validated event universe**. Human adjudication of the review queue and of a probability sample of the rejected population is the necessary next step before the corrected estimates are treated as the study's primary results.
