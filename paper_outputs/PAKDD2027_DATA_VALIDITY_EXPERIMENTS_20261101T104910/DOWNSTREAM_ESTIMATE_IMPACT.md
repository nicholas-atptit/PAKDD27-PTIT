# Downstream Estimate Impact (Experiments B and C)

**Design.** Every condition was recomputed from the corrected analytical data by the same engine (`vdq/pipeline.py`). Estimand definitions are the frozen ones: MRL, first bottom, first passage at or above the reference, KM, RMST100 with the frozen support rule, and relapse below 95% within 20 observations. B0 reproduces the frozen release event by event (`outputs/BASELINE_REPRODUCTION.json`: 0 mismatches on every field for 57/57 events; cohort flow 57/41/6/3).

**Units.** Differences between recovery probabilities, and between MRL percentages, are given in **percentage points (pp)**.

**Uncertainty.** KM confidence intervals are pointwise Greenwood log-log and assume independence. No significance test was run, so no change below is described as statistically significant.

**Data source.** All values are from `outputs/BASELINE_VS_CORRECTED_RESULTS.csv`.

## 1. Results by condition (ruleset v1.1.1 unless stated)

| Condition | N | Securities | Rec@20 (%) | Rec@100 (%) [95% CI] | Median full MRL (%) [IQR] | Median first bottom | RMST100 | Relapse | Rec. at obs. 1 | Censored: next-shock/admin/discontinuity |
|---|---|---|---|---|---|---|---|---|---|---|
| B0 original frozen | 57 | 33 | 89.05 | 91.79 [82.00, 97.38] | −14.74 [−30.76, −1.60] | 64 | 12.70 (risk@100=2) | 11/48 (22.92%) | 31 | 3/1/0 |
| B1 event classification | 44 | 26 | 90.91 | 90.91 [80.29, 97.10] | −12.77 [−25.89, −1.19] | 48 | 11.89 (risk@100=1) | 8/37 (21.62%) | 25 | 2/1/0 |
| B2 canonicalization | 50 | 33 | 90.00 | 94.67 [85.39, 98.85] | −18.13 [−34.21, −2.71] | 74 | 10.45 (risk@100=1) | 11/44 (25.00%) | 28 | 1/1/0 |
| B3 price validity (QC7+QC8) | 51 | 32 | 87.76 | 90.82 [80.07, 97.09] | −18.01 [−33.64, −3.05] | 65 | 14.07 (risk@100=2) | 12/43 (27.91%) | 25 | 3/1/0 |
| B4 corporate action | 57 | 33 | 89.05 | 91.79 [82.00, 97.38] | −14.74 [−30.76, −1.60] | 64 | 12.70 | 11/47 (23.40%) | 31 | 3/1/0 |
| **B5 integrated corrected** | **33** | **25** | **90.91** | **93.94 [82.38, 98.92]** | **−19.51 [−30.76, −9.50]** | **82** | **not supported (risk@100=0)** | **8/28 (28.57%)** | **18** | **1/1/0** |
| B5 with ruleset v1.0 | 35 | 25 | 88.57 | 91.43 [79.43, 97.80] | −18.25 [−29.81, −3.49] | 74 | 12.49 (risk@100=1) | 9/30 (30.00%) | 18 | 1/1/0 |
| B5 excluding review cases | 28 | 21 | 89.29 | 92.86 [79.63, 98.74] | −21.12 [−31.19, −8.44] | 114 | not supported | 6/24 (25.00%) | 16 | 1/1/0 |

**B0 → B5 differences:**

- Cohort: N −24 (−42%); securities −8; recurrent-event securities 12 → 5.
- Rec@100: +2.15 pp. Rec@20: +1.86 pp.
- Median full MRL: −4.77 pp, i.e. deeper.
- Median first bottom: +18 observations.
- Relapse proportion: +5.65 pp. The denominator falls from 48 to 28.
- RMST100 becomes not estimable under the frozen support rule, because no corrected path is still unrecovered at 100 observations. The two B0 paths at risk at 100 were the NVL event (invalid: routine debt documentation mislabelled as plant fire) and the SAB 2024-12-27 results notice (an update of an earlier event).
- Exploratory security-cluster bootstrap (2,000 resamples of securities, seed 20261101):
  - Rec@100: B0 [83.5, 100.0]%, B5 [83.3, 100.0]%.
  - Median MRL: B0 [−22.3, −3.6]%, B5 [−24.5, −13.6]%.
  - Intervals overlap substantially. The point changes are **correction-induced estimate changes**, not demonstrated differences in population parameters.

## 2. Composition vs. outcome changes

Event-level detail is in `outputs/EVENT_LEVEL_CHANGE_ATTRIBUTION.csv`, which covers the union of the B0 and B5 cohorts plus newly eligible events.

| Change category | Events | Gate whose removal reverts the change |
|---|---|---|
| Unchanged | 26 | — |
| Removed: event invalidity | 11: NVL; 10 warrant-expiry notices (BTS-W7, JMART-W4, JMART-W5, JMT-W4, KKP-W5, KKP-W6, SAWAD-W2, TTB-W1, VGI-W4 ×2) | semantic; VGI 2025-08-04 is an interaction of semantic and canonical |
| Removed: duplicate or update | 9: SAB ×2, REE ×2, CII, MAPI 2026-05-11, BJC 2026-02-02, THAI 2025-03-06, one TPIPL case | canonical (THAI: interaction with price gates) |
| Removed: price / reference invalidity | 5 THAI (stale suspended reference, 895–1,015 sessions old) | interaction: price_clock and reference are each sufficient |
| Removed: rights reclassification | 2 (TOWR rights-issue deadline; BTS 2024-08-02 compound with rights offering) | semantic |
| Newly eligible | 3: REE 2024-09-05, TPIPL 2025-08-21 (other case record), MAPI 2026-05-08. Previously zero-clock because a duplicate on the same session cut their clock. | canonical + boundaries |
| Extended (invalid boundary removed) | 3: CII 2024-08-15 (34 → 442 obs; MRL +4.23 → −23.69 pp); SAB 2024-09-06 (33 → 428; −2.47 → −22.16); BJC 2025-12-17 (30 → 110; re-censored, unchanged MRL) | canonical + boundaries |
| Shortened | 1: TU 2024-01-26 (568 → 563 obs: verified market-wide provider gap removed; MRL unchanged) | price_clock |

**Matched-event comparison.** 30 events are in both B0 and B5; 4 paths changed.

- Matched-set Rec@100: 90.00% → 93.33% (+3.33 pp).
- Matched-set median MRL: −18.13% → −21.12% (−2.99 pp).
- Matched-set relapse: 6/25 → 7/26.

The total-cohort change (Rec@100 +2.15 pp, MRL −4.77 pp) is therefore mostly **composition**:

- removal of 11 invalid paths, which had an above-average share of shallow or positive MRL and first-observation "recoveries";
- removal of 9 duplicates;
- removal of 5 stale THAI paths, each with MRL exactly 0;
- removal of 2 rights-affected paths.

The rest comes from a small number of **boundary extensions** on retained events (CII, SAB). These two extensions alone move two matched paths from shallow to deep losses, because the frozen pipeline had cut them at a later update of the same tender offer.

## 3. Indirect effects (§7.4 of the brief)

| Mechanism | Observed? | Evidence |
|---|---|---|
| Removing duplicates extends earlier paths | Yes: CII, SAB, BJC | Attribution file |
| Correcting identities changes next-primary boundaries | Yes: removed invalid or duplicate events no longer bound. B5 without boundary rebuild has N=30 (vs 33) and 2 next-shock censorings (vs 1). | `QC_ABLATION_RESULTS.csv` |
| Removing stale prices changes the clock | Yes: THAI references fall outside the 5-session ceiling; TU loses 5 provider-carried observations | Attribution file |
| Invalid references change eligibility | Yes: 5 THAI events | `CORRECTED_EVENT_TIMELINE.csv` |
| Rights reclassification changes composition | Yes: TOWR and BTS 2024-08-02 leave. 38 of the 41 frozen "rights" rows are insider trades and stop being primaries at all. | Ledger |
| Censoring changes alter KM risk sets | Yes: risk@20 6 → 3, risk@100 2 → 0; next-shock censoring 3 → 1 | `CENSORING_AND_RISK_SET_CHANGES.csv` |
| Correcting one event changes another event's outcome | Yes: removing SAB 2024-10-24/12-27, CII 2024-10-07 and BJC 2026-02-02 extended their earlier canonical events; removing same-session duplicates made REE/TPIPL/MAPI records eligible | Attribution file |

## 4. Ablation (Experiment C)

Defect counts use the AI-assisted reference: invalid-semantic, duplicate, rights-misfamily, and stale-reference events present in the outcome cohort. They are reported alongside cohort size, not instead of it. Source: `outputs/QC_ABLATION_RESULTS.csv`.

| Condition | N | Defects in cohort (invalid / duplicate / rights / stale-ref) | Rec@100 | Median MRL | Relapse |
|---|---|---|---|---|---|
| B0 | 57 | 11 / 10 / 1 / 6 | 91.79% | −14.74% | 11/48 |
| B5 | 33 | 0 / 1 / 0 / 0 | 93.94% | −19.51% | 8/28 |
| B5 − semantic | 45 | 10 / 1 / 1 / 0 | 94.07% | −20.08% | 12/39 |
| B5 − canonical | 38 | 0 / 8 / 0 / 0 | 89.47% | −17.81% | 8/32 |
| B5 − price clock | 33 | 0 / 1 / 0 / 0 | 93.94% | −19.51% | 8/28 |
| B5 − reference | 33 | 0 / 1 / 0 / 0 | 93.94% | −19.51% | 8/28 |
| **B5 − price clock − reference** | 38 | 0 / 1 / 0 / **5** | 94.74% | −17.81% | 8/32 |
| B5 − corporate action | 33 | 0 / 1 / 0 / 0 | 93.94% | −19.51% | 8/28 |
| B5 − boundary rebuild | 30 | 0 / 1 / 0 / 0 | 90.00% | −18.13% | 6/25 |

**What the ablations show:**

- **Semantic and canonical gates** each have large, non-overlapping marginal value. Removing semantic re-admits 10 invalid events. Removing canonical re-admits 8 duplicates, shortens retained paths, and reduces Rec@100 by 4.47 pp.
- **Price-clock and reference gates are redundant with each other on this cohort.** Either one alone excludes all 5 stale THAI references. Removing both re-admits them. This is an interaction, so their effects are **not additive**.
- **Corporate-action gate** has no marginal effect in B5: the only affected security (THAI) is already excluded. In isolation (B4) it changes only one relapse denominator.
- **Boundary rebuild** matters even with corrected events. Without it, stale boundaries from removed events cut 3 eligible events to zero clock.

The residual duplicate in every B5 variant is YTLPOWR (R3 in `QC_RESIDUAL_FAILURES.md`).

## 5. Interpretation boundary

- These are measurement-validity corrections, judged against an AI-assisted reference and official disclosures. They are not bias corrections against a population truth.
- A deeper median loss and higher Rec@100 after correction is **not** evidence that quality improved. The quality evidence is the defect-removal record and the independent price evidence.
- The corrected cohort is still selected:
  - It inherits the frozen registry's unmeasured false exclusions (`QC_RESIDUAL_FAILURES.md` R8).
  - It inherits observability-selected Malaysian and Vietnamese branches.
  - 5 review-status events are included (B5 excluding review: N=28).
- Next-shock censoring may still be informative.
