# Table and figure reconciliation

Manuscript: `PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/manuscript_revision/main_R4_parent_corrected.tex`
(compiled 12 pp; table/figure floats parsed mechanically from the LaTeX tabular bodies).
Artifacts: sealed release `paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z` (read-only, unmodified).

## Conventions used in the CSVs

- Cells reproduce the manuscript as printed, including explicit `+` signs (`+0.06`),
  composite forms (`291/363`, `[-30.76, -1.60]`, `57/33/12`) and the markers `NI`
  (not identified) and `--` (not applicable).
- Minus signs are ASCII `-`. The PDF typesets math-mode minus as U+2212; the LaTeX source and
  these CSVs use ASCII, for spreadsheet/pandas readability. Glyph difference only.
- The two `--` cells in Table 1 typeset as an en dash in the PDF because `--` is a TeX ligature;
  the CSV keeps the source token `--`.
- Table 2's first header cell is blank in the manuscript and is kept blank here rather than
  given an invented column name.
- Every non-empty cell of all four CSVs was also located in the text layer of
  `main_R4_parent_corrected.pdf`, so each CSV matches the printed page, not merely the TeX source.

Method: every cell of each tabular was parsed from the manuscript source and compared with the
artifact value rendered at the manuscript's own printed precision. A cell is VERIFIED when
|printed - artifact| <= half a unit in the last printed decimal place, or when a categorical
marker (NI, --) agrees. A cell is MISMATCH when it does not. Prose cells and printed row/column
labels carry no artifact value and are marked NOT_TRACEABLE. The CSV files reproduce the
MANUSCRIPT: no manuscript number was altered to match an artifact.

## Status by table

| Table | cells checked (numeric + key) | VERIFIED | MISMATCH | NOT_TRACEABLE (labels/prose) | float label | manuscript lines |
|---|---|---|---|---|---|---|
| Table 1 | 44 | 44 | 0 | 22 | `tab:failures` | 107-131 |
| Table 2 | 24 | 24 | 0 | 12 | `tab:cohort` | 157-202 |
| Table 3 | 21 | 21 | 0 | 7 | `tab:common` | 157-202 |
| Table 4 | 54 | 54 | 0 | 0 | `tab:ablation` | 236-254 |

## Discrepancies: 0

No manuscript value disagrees with its artifact at the printed precision. Every data cell
in all four tables reconciles. Rounding-only differences (where the printed value is the
artifact rounded to fewer decimals) are recorded per cell in the cell table below and are
not counted as discrepancies.

## Figures

- `Figure_1.pdf` - 23,108 bytes
- `Figure_1.png` - 96,429 bytes
- `Figure_2.pdf` - 21,878 bytes
- `Figure_2.png` - 57,263 bytes

`Figure_1_caption.txt` / `Figure_2_caption.txt` hold the `\caption{...}` argument verbatim from the
manuscript source (LaTeX, one paragraph, unmodified).

## Cell-by-cell record

### Table 1 (66 cells)

| Row | Column | Printed as | Artifact at printed precision | Artifact raw (full precision) | Kind | Status | Note | Source field |
|---|---|---|---|---|---|---|---|---|
| Semantic | Mode | `Semantic` | `SEMANTIC` | - | KEY | **VERIFIED** | row key resolves to artifact failure_mode=SEMANTIC | QC_FAILURE_MODE_EVIDENCE.csv: failure_mode |
| Semantic | Failure mechanism | `routine notice matched a primary-event concept` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase; artifact label = 'Invalid event-semantic matches' (no numeric content) | QC_FAILURE_MODE_EVIDENCE.csv: mechanism prose |
| Semantic | Count (unit) | `4/107 (orig.)` | `4/107` | - | DATA | **VERIFIED** | n/denominator compared; the parenthetical unit is verified as its own cell | QC_FAILURE_MODE_EVIDENCE.csv: actual_affected_record_count/denominator |
| Semantic | Count (unit) - unit shorthand | `orig.` | `original registry disclosures` | - | KEY | **VERIFIED** | shorthand resolves to artifact unit 'original registry disclosures' | QC_FAILURE_MODE_EVIDENCE.csv: unit |
| Semantic | B0 | `4` | `4` | - | DATA | **VERIFIED** | -- = not applicable/absent | QC_FAILURE_MODE_EVIDENCE.csv: affected_b0_outcomes |
| Semantic | Control | `source facts; routine exclusions` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase of the corrected behaviour; no numeric content | QC_FAILURE_MODE_EVIDENCE.csv: corrected_behavior |
| Subject | Mode | `Subject` | `SUBJECT` | - | KEY | **VERIFIED** | row key resolves to artifact failure_mode=SUBJECT | QC_FAILURE_MODE_EVIDENCE.csv: failure_mode |
| Subject | Failure mechanism | `issuer filing container taken as transaction subject` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase; artifact label = 'Insider/issuer subject control checks' (no numeric content) | QC_FAILURE_MODE_EVIDENCE.csv: mechanism prose |
| Subject | Count (unit) | `5/359 (review)` | `5/359` | - | DATA | **VERIFIED** | n/denominator compared; the parenthetical unit is verified as its own cell | QC_FAILURE_MODE_EVIDENCE.csv: actual_affected_record_count/denominator |
| Subject | Count (unit) - unit shorthand | `review` | `selected review-registry disclosures` | - | KEY | **VERIFIED** | shorthand resolves to artifact unit 'selected review-registry disclosures' | QC_FAILURE_MODE_EVIDENCE.csv: unit |
| Subject | B0 | `0` | `0` | - | DATA | **VERIFIED** | -- = not applicable/absent | QC_FAILURE_MODE_EVIDENCE.csv: affected_b0_outcomes |
| Subject | Control | `focal entity separate from issuer` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase of the corrected behaviour; no numeric content | QC_FAILURE_MODE_EVIDENCE.csv: corrected_behavior |
| Instrument | Mode | `Instrument` | `INSTRUMENT` | - | KEY | **VERIFIED** | row key resolves to artifact failure_mode=INSTRUMENT | QC_FAILURE_MODE_EVIDENCE.csv: failure_mode |
| Instrument | Failure mechanism | `warrant or rights notice treated as share event` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase; artifact label = 'Warrant/share and rights/share confusion' (no numeric content) | QC_FAILURE_MODE_EVIDENCE.csv: mechanism prose |
| Instrument | Count (unit) | `11/107 (orig.)` | `11/107` | - | DATA | **VERIFIED** | n/denominator compared; the parenthetical unit is verified as its own cell | QC_FAILURE_MODE_EVIDENCE.csv: actual_affected_record_count/denominator |
| Instrument | Count (unit) - unit shorthand | `orig.` | `original registry disclosures` | - | KEY | **VERIFIED** | shorthand resolves to artifact unit 'original registry disclosures' | QC_FAILURE_MODE_EVIDENCE.csv: unit |
| Instrument | B0 | `11` | `11` | - | DATA | **VERIFIED** | -- = not applicable/absent | QC_FAILURE_MODE_EVIDENCE.csv: affected_b0_outcomes |
| Instrument | Control | `instrument-specific eligibility` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase of the corrected behaviour; no numeric content | QC_FAILURE_MODE_EVIDENCE.csv: corrected_behavior |
| Realization | Mode | `Realization` | `REALIZATION` | - | KEY | **VERIFIED** | row key resolves to artifact failure_mode=REALIZATION | QC_FAILURE_MODE_EVIDENCE.csv: failure_mode |
| Realization | Failure mechanism | `proposal or petition treated as realized event` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase; artifact label = 'Proposal/petition versus realized event' (no numeric content) | QC_FAILURE_MODE_EVIDENCE.csv: mechanism prose |
| Realization | Count (unit) | `8/107 (orig.)` | `8/107` | - | DATA | **VERIFIED** | n/denominator compared; the parenthetical unit is verified as its own cell | QC_FAILURE_MODE_EVIDENCE.csv: actual_affected_record_count/denominator |
| Realization | Count (unit) - unit shorthand | `orig.` | `original registry disclosures` | - | KEY | **VERIFIED** | shorthand resolves to artifact unit 'original registry disclosures' | QC_FAILURE_MODE_EVIDENCE.csv: unit |
| Realization | B0 | `8` | `8` | - | DATA | **VERIFIED** | -- = not applicable/absent | QC_FAILURE_MODE_EVIDENCE.csv: affected_b0_outcomes |
| Realization | Control | `stage kept; realization timed separately` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase of the corrected behaviour; no numeric content | QC_FAILURE_MODE_EVIDENCE.csv: corrected_behavior |
| Canonical | Mode | `Canonical` | `CANONICAL` | - | KEY | **VERIFIED** | row key resolves to artifact failure_mode=CANONICAL | QC_FAILURE_MODE_EVIDENCE.csv: failure_mode |
| Canonical | Failure mechanism | `stages of one transaction counted as separate events` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase; artifact label = 'Follow-up and canonicalization errors' (no numeric content) | QC_FAILURE_MODE_EVIDENCE.csv: mechanism prose |
| Canonical | Count (unit) | `10/107 (orig.)` | `10/107` | - | DATA | **VERIFIED** | n/denominator compared; the parenthetical unit is verified as its own cell | QC_FAILURE_MODE_EVIDENCE.csv: actual_affected_record_count/denominator |
| Canonical | Count (unit) - unit shorthand | `orig.` | `original registry disclosures` | - | KEY | **VERIFIED** | shorthand resolves to artifact unit 'original registry disclosures' | QC_FAILURE_MODE_EVIDENCE.csv: unit |
| Canonical | B0 | `7` | `7` | - | DATA | **VERIFIED** | -- = not applicable/absent | QC_FAILURE_MODE_EVIDENCE.csv: affected_b0_outcomes |
| Canonical | Control | `source-linked identity; earliest qualifying root` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase of the corrected behaviour; no numeric content | QC_FAILURE_MODE_EVIDENCE.csv: corrected_behavior |
| Missing ID | Mode | `Missing ID` | `MISSING_ID` | - | KEY | **VERIFIED** | row key resolves to artifact failure_mode=MISSING_ID | QC_FAILURE_MODE_EVIDENCE.csv: failure_mode |
| Missing ID | Failure mechanism | `two blank identifiers scored as equal` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase; artifact label = 'Missing-ID evaluation errors' (no numeric content) | QC_FAILURE_MODE_EVIDENCE.csv: mechanism prose |
| Missing ID | Count (unit) | `291/363 (pairs)` | `291/363` | - | DATA | **VERIFIED** | n/denominator compared; the parenthetical unit is verified as its own cell | QC_FAILURE_MODE_EVIDENCE.csv: actual_affected_record_count/denominator |
| Missing ID | Count (unit) - unit shorthand | `pairs` | `two-missing-ID pair comparisons` | - | KEY | **VERIFIED** | shorthand resolves to artifact unit 'two-missing-ID pair comparisons' | QC_FAILURE_MODE_EVIDENCE.csv: unit |
| Missing ID | B0 | `--` | `--` | - | DATA | **VERIFIED** | -- = not applicable/absent | QC_FAILURE_MODE_EVIDENCE.csv: affected_b0_outcomes |
| Missing ID | Control | `missing endpoint: not evaluable` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase of the corrected behaviour; no numeric content | QC_FAILURE_MODE_EVIDENCE.csv: corrected_behavior |
| Price clock | Mode | `Price clock` | `PRICE_CLOCK` | - | KEY | **VERIFIED** | row key resolves to artifact failure_mode=PRICE_CLOCK | QC_FAILURE_MODE_EVIDENCE.csv: failure_mode |
| Price clock | Failure mechanism | `stale or suspended rows advance the event clock` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase; artifact label = 'Suspended/stale or unverified trading observations' (no numeric content) | QC_FAILURE_MODE_EVIDENCE.csv: mechanism prose |
| Price clock | Count (unit) | `8/57 (B0)` | `8/57` | - | DATA | **VERIFIED** | n/denominator compared; the parenthetical unit is verified as its own cell | QC_FAILURE_MODE_EVIDENCE.csv: actual_affected_record_count/denominator |
| Price clock | Count (unit) - unit shorthand | `B0` | `B0 outcome events` | - | KEY | **VERIFIED** | shorthand resolves to artifact unit 'B0 outcome events' | QC_FAILURE_MODE_EVIDENCE.csv: unit |
| Price clock | B0 | `8` | `8` | - | DATA | **VERIFIED** | -- = not applicable/absent | QC_FAILURE_MODE_EVIDENCE.csv: affected_b0_outcomes |
| Price clock | Control | `only clock-valid rows count` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase of the corrected behaviour; no numeric content | QC_FAILURE_MODE_EVIDENCE.csv: corrected_behavior |
| Reference | Mode | `Reference` | `REFERENCE` | - | KEY | **VERIFIED** | row key resolves to artifact failure_mode=REFERENCE | QC_FAILURE_MODE_EVIDENCE.csv: failure_mode |
| Reference | Failure mechanism | `stale or non-traded pre-event anchor` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase; artifact label = 'Invalid pre-event references' (no numeric content) | QC_FAILURE_MODE_EVIDENCE.csv: mechanism prose |
| Reference | Count (unit) | `6/57 (B0)` | `6/57` | - | DATA | **VERIFIED** | n/denominator compared; the parenthetical unit is verified as its own cell | QC_FAILURE_MODE_EVIDENCE.csv: actual_affected_record_count/denominator |
| Reference | Count (unit) - unit shorthand | `B0` | `B0 outcome events` | - | KEY | **VERIFIED** | shorthand resolves to artifact unit 'B0 outcome events' | QC_FAILURE_MODE_EVIDENCE.csv: unit |
| Reference | B0 | `6` | `6` | - | DATA | **VERIFIED** | -- = not applicable/absent | QC_FAILURE_MODE_EVIDENCE.csv: affected_b0_outcomes |
| Reference | Control | `valid anchor ≤5 sessions old` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase of the corrected behaviour; no numeric content | QC_FAILURE_MODE_EVIDENCE.csv: corrected_behavior |
| Boundary | Mode | `Boundary` | `BOUNDARY` | - | KEY | **VERIFIED** | row key resolves to artifact failure_mode=BOUNDARY | QC_FAILURE_MODE_EVIDENCE.csv: failure_mode |
| Boundary | Failure mechanism | `cached next-event boundary persists after repair` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase; artifact label = 'Contamination-boundary propagation' (no numeric content) | QC_FAILURE_MODE_EVIDENCE.csv: mechanism prose |
| Boundary | Count (unit) | `2/18 (matched)` | `2/18` | - | DATA | **VERIFIED** | n/denominator compared; the parenthetical unit is verified as its own cell | QC_FAILURE_MODE_EVIDENCE.csv: actual_affected_record_count/denominator |
| Boundary | Count (unit) - unit shorthand | `matched` | `source-linked matched underlying events` | - | KEY | **VERIFIED** | shorthand resolves to artifact unit 'source-linked matched underlying events' | QC_FAILURE_MODE_EVIDENCE.csv: unit |
| Boundary | B0 | `2` | `2` | - | DATA | **VERIFIED** | -- = not applicable/absent | QC_FAILURE_MODE_EVIDENCE.csv: affected_b0_outcomes |
| Boundary | Control | `rebuild from corrected timeline` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase of the corrected behaviour; no numeric content | QC_FAILURE_MODE_EVIDENCE.csv: corrected_behavior |
| Corp. action | Mode | `Corp. action` | `CORPORATE_ACTION` | - | KEY | **VERIFIED** | row key resolves to artifact failure_mode=CORPORATE_ACTION | QC_FAILURE_MODE_EVIDENCE.csv: failure_mode |
| Corp. action | Failure mechanism | `price comparability assumed without validated terms` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase; artifact label = 'Unvalidated economic price adjustment' (no numeric content) | QC_FAILURE_MODE_EVIDENCE.csv: mechanism prose |
| Corp. action | Count (unit) | `2/107 (orig.)` | `2/107` | - | DATA | **VERIFIED** | n/denominator compared; the parenthetical unit is verified as its own cell | QC_FAILURE_MODE_EVIDENCE.csv: actual_affected_record_count/denominator |
| Corp. action | Count (unit) - unit shorthand | `orig.` | `original registry disclosures` | - | KEY | **VERIFIED** | shorthand resolves to artifact unit 'original registry disclosures requiring issuer-rights mapping' | QC_FAILURE_MODE_EVIDENCE.csv: unit |
| Corp. action | B0 | `0` | `0` | - | DATA | **VERIFIED** | -- = not applicable/absent | QC_FAILURE_MODE_EVIDENCE.csv: affected_b0_outcomes |
| Corp. action | Control | `withhold outcome until validated` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase of the corrected behaviour; no numeric content | QC_FAILURE_MODE_EVIDENCE.csv: corrected_behavior |
| Survival tail | Mode | `Survival tail` | `SURVIVAL_TAIL` | - | KEY | **VERIFIED** | row key resolves to artifact failure_mode=SURVIVAL_TAIL | QC_FAILURE_MODE_EVIDENCE.csv: failure_mode |
| Survival tail | Failure mechanism | `KM carried beyond last censored time` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase; artifact label = 'Unidentified survival-estimator tails' (no numeric content) | QC_FAILURE_MODE_EVIDENCE.csv: mechanism prose |
| Survival tail | Count (unit) | `2/5 (estimands)` | `2/5` | - | DATA | **VERIFIED** | n/denominator compared; the parenthetical unit is verified as its own cell | QC_FAILURE_MODE_EVIDENCE.csv: actual_affected_record_count/denominator |
| Survival tail | Count (unit) - unit shorthand | `estimands` | `main Recovery@20/40/60/100 and RMST100 estimands` | - | KEY | **VERIFIED** | shorthand resolves to artifact unit 'main Recovery@20/40/60/100 and RMST100 estimands' | QC_FAILURE_MODE_EVIDENCE.csv: unit |
| Survival tail | B0 | `--` | `--` | - | DATA | **VERIFIED** | -- = not applicable/absent | QC_FAILURE_MODE_EVIDENCE.csv: affected_b0_outcomes |
| Survival tail | Control | `identification check; bounds only` | `` | - | PROSE | **NOT_TRACEABLE** | manuscript paraphrase of the corrected behaviour; no numeric content | QC_FAILURE_MODE_EVIDENCE.csv: corrected_behavior |

### Table 2 (36 cells)

| Row | Column | Printed as | Artifact at printed precision | Artifact raw (full precision) | Kind | Status | Note | Source field |
|---|---|---|---|---|---|---|---|---|
| Events/securities/repeat |  | `Events/securities/repeat` | `` | - | LABEL | **NOT_TRACEABLE** | label/prose cell; no artifact value | table row label |
| Events/securities/repeat | B0 original | `57/33/12` | `57/33/12` | - | DATA | **VERIFIED** | exact match at printed precision | BASELINE_VS_FINAL.csv: n/securities/recurrent_securities (B0_ORIGINAL_FROZEN) |
| Events/securities/repeat | Final | `34/27/4` | `34/27/4` | - | DATA | **VERIFIED** | exact match at printed precision | BASELINE_VS_FINAL.csv: n/securities/recurrent_securities (FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS) |
| Valid references |  | `Valid references` | `` | - | LABEL | **NOT_TRACEABLE** | label/prose cell; no artifact value | table row label |
| Valid references | B0 original | `51/57` | `51/57` | - | DATA | **VERIFIED** | exact match at printed precision | BASELINE_VS_FINAL.csv: valid_reference_n/reference_denominator (B0_ORIGINAL_FROZEN) |
| Valid references | Final | `34/34` | `34/34` | - | DATA | **VERIFIED** | exact match at printed precision | BASELINE_VS_FINAL.csv: valid_reference_n/reference_denominator (FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS) |
| Median MRL |  | `Median MRL` | `` | - | LABEL | **NOT_TRACEABLE** | label/prose cell; no artifact value | table row label |
| Median MRL | B0 original | `-14.7436` | `-14.7436` | mrl_full_median=-0.14743590 (fraction) -> -14.74358962 pp | DATA | **VERIFIED** | exact match at printed precision | BASELINE_VS_FINAL.csv: mrl_full_median x100 (%) (B0_ORIGINAL_FROZEN) |
| Median MRL | Final | `-16.9953` | `-16.9953` | mrl_full_median=-0.16995324 (fraction) -> -16.99532441 pp | DATA | **VERIFIED** | exact match at printed precision | BASELINE_VS_FINAL.csv: mrl_full_median x100 (%) (FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS) |
| Q25, Q75 |  | `Q25, Q75` | `` | - | LABEL | **NOT_TRACEABLE** | label/prose cell; no artifact value | table row label |
| Q25, Q75 | B0 original | `[-30.76, -1.60]` | `[-30.76, -1.60]` | Q25=-30.75630222 pp, Q75=-1.60298639 pp | DATA | **VERIFIED** | exact match at printed precision | BASELINE_VS_FINAL.csv: mrl_full_q25/q75 x100 |
| Q25, Q75 | Final | `[-25.15, -2.71]` | `[-25.15, -2.71]` | Q25=-25.15038114 pp, Q75=-2.71481670 pp | DATA | **VERIFIED** | exact match at printed precision | BASELINE_VS_FINAL.csv: mrl_full_q25/q75 x100 |
| Recovery@20 |  | `Recovery@20` | `` | - | LABEL | **NOT_TRACEABLE** | label/prose cell; no artifact value | table row label |
| Recovery@20 | B0 original | `89.0526` | `89.0526` | recovery=0.89052632 | DATA | **VERIFIED** | exact match at printed precision | SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv: recovery@h=20 x100 (identified=True) |
| Recovery@20 | Final | `94.1176` | `94.1176` | recovery=0.94117647 | DATA | **VERIFIED** | exact match at printed precision | SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv: recovery@h=20 x100 (identified=True) |
| Recovery@40 |  | `Recovery@40` | `` | - | LABEL | **NOT_TRACEABLE** | label/prose cell; no artifact value | table row label |
| Recovery@40 | B0 original | `89.0526` | `89.0526` | recovery=0.89052632 | DATA | **VERIFIED** | exact match at printed precision | SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv: recovery@h=40 x100 (identified=True) |
| Recovery@40 | Final | `97.0588` | `97.0588` | recovery=0.97058824 | DATA | **VERIFIED** | exact match at printed precision | SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv: recovery@h=40 x100 (identified=True) |
| Recovery@60 |  | `Recovery@60` | `` | - | LABEL | **NOT_TRACEABLE** | label/prose cell; no artifact value | table row label |
| Recovery@60 | B0 original | `91.7895` | `91.7895` | recovery=0.91789474 | DATA | **VERIFIED** | exact match at printed precision | SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv: recovery@h=60 x100 (identified=True) |
| Recovery@60 | Final | `97.0588` | `97.0588` | recovery=0.97058824 | DATA | **VERIFIED** | exact match at printed precision | SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv: recovery@h=60 x100 (identified=True) |
| Recovery@100 |  | `Recovery@100` | `` | - | LABEL | **NOT_TRACEABLE** | label/prose cell; no artifact value | table row label |
| Recovery@100 | B0 original | `91.7895` | `91.7895` | recovery=0.91789474 | DATA | **VERIFIED** | exact match at printed precision | SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv: recovery@h=100 x100 (identified=True) |
| Recovery@100 | Final | `NI` | `NI` | identified=False; bounds [0.970588, 1.000000] | DATA | **VERIFIED** | categorical: printed='NI' artifact='NI' | SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv: recovery@h=100 x100 (identified=False) |
| RMST100 (obs.) |  | `RMST100 (obs.)` | `` | - | LABEL | **NOT_TRACEABLE** | label/prose cell; no artifact value | table row label |
| RMST100 (obs.) | B0 original | `12.6954` | `12.6954` | rmst_to_t_max=12.69543860 | DATA | **VERIFIED** | exact match at printed precision | BASELINE_VS_FINAL.csv: rmst_to_t_max where rmst100_identifiable else NI (B0_ORIGINAL_FROZEN) |
| RMST100 (obs.) | Final | `NI` | `NI` | rmst100_identifiable=False; rmst100=NA | DATA | **VERIFIED** | categorical: printed='NI' artifact='NI' | BASELINE_VS_FINAL.csv: rmst_to_t_max where rmst100_identifiable else NI (FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS) |
| RMST20 (secondary) |  | `RMST20 (secondary)` | `` | - | LABEL | **NOT_TRACEABLE** | label/prose cell; no artifact value | table row label |
| RMST20 (secondary) | B0 original | `5.1418` | `5.1418` | rmst_h=5.14175439 | DATA | **VERIFIED** | exact match at printed precision | SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv: rmst_h at horizon 20 |
| RMST20 (secondary) | Final | `4.2941` | `4.2941` | rmst_h=4.29411765 | DATA | **VERIFIED** | exact match at printed precision | SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv: rmst_h at horizon 20 |
| Relapse |  | `Relapse` | `` | - | LABEL | **NOT_TRACEABLE** | label/prose cell; no artifact value | table row label |
| Relapse | B0 original | `11/48` | `11/48` | - | DATA | **VERIFIED** | exact match at printed precision | BASELINE_VS_FINAL.csv: relapse_n/relapse_den (B0_ORIGINAL_FROZEN) |
| Relapse | Final | `7/31` | `7/31` | - | DATA | **VERIFIED** | exact match at printed precision | BASELINE_VS_FINAL.csv: relapse_n/relapse_den (FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS) |
| Censored: next/admin. |  | `Censored: next/admin.` | `` | - | LABEL | **NOT_TRACEABLE** | label/prose cell; no artifact value | table row label |
| Censored: next/admin. | B0 original | `3/1` | `3/1` | - | DATA | **VERIFIED** | exact match at printed precision | BASELINE_VS_FINAL.csv: censored_next_shock/censored_admin (B0_ORIGINAL_FROZEN) |
| Censored: next/admin. | Final | `0/1` | `0/1` | - | DATA | **VERIFIED** | exact match at printed precision | BASELINE_VS_FINAL.csv: censored_next_shock/censored_admin (FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS) |

### Table 3 (28 cells)

| Row | Column | Printed as | Artifact at printed precision | Artifact raw (full precision) | Kind | Status | Note | Source field |
|---|---|---|---|---|---|---|---|---|
| Complete h=20 | Estimand | `Complete h=20` | `COMPLETE_COMMON_HORIZON_20` | - | LABEL | **NOT_TRACEABLE** | estimand name maps to artifact design | COMMON_SUPPORT_ANALYSIS.csv: design / MATCHED_EVENT_COMPARISON.csv |
| Complete h=20 | Pairs | `15` | `15` | - | DATA | **VERIFIED** | exact match at printed precision | COMMON_SUPPORT_ANALYSIS.csv: supported SOURCE_LINKED rows, design=COMPLETE_COMMON_HORIZON_20, paired_common_mrl_delta x100 [row count] |
| Complete h=20 | Mean | `+0.06` | `0.06` | mean=0.05763641 pp, median=0.00000000 pp (n=15) | DATA | **VERIFIED** | printed +0.06 = artifact 0.06 rounded to 2 dp | COMMON_SUPPORT_ANALYSIS.csv: supported SOURCE_LINKED rows, design=COMPLETE_COMMON_HORIZON_20, paired_common_mrl_delta x100 [mean] |
| Complete h=20 | Med. | `0` | `0.00` | mean=0.05763641 pp, median=0.00000000 pp (n=15) | DATA | **VERIFIED** | printed 0 = artifact 0.00 rounded to 0 dp | COMMON_SUPPORT_ANALYSIS.csv: supported SOURCE_LINKED rows, design=COMPLETE_COMMON_HORIZON_20, paired_common_mrl_delta x100 [median] |
| Complete h=40 | Estimand | `Complete h=40` | `COMPLETE_COMMON_HORIZON_40` | - | LABEL | **NOT_TRACEABLE** | estimand name maps to artifact design | COMMON_SUPPORT_ANALYSIS.csv: design / MATCHED_EVENT_COMPARISON.csv |
| Complete h=40 | Pairs | `12` | `12` | - | DATA | **VERIFIED** | exact match at printed precision | COMMON_SUPPORT_ANALYSIS.csv: supported SOURCE_LINKED rows, design=COMPLETE_COMMON_HORIZON_40, paired_common_mrl_delta x100 [row count] |
| Complete h=40 | Mean | `0` | `0.00` | mean=0.00000000 pp, median=0.00000000 pp (n=12) | DATA | **VERIFIED** | printed 0 = artifact 0.00 rounded to 0 dp | COMMON_SUPPORT_ANALYSIS.csv: supported SOURCE_LINKED rows, design=COMPLETE_COMMON_HORIZON_40, paired_common_mrl_delta x100 [mean] |
| Complete h=40 | Med. | `0` | `0.00` | mean=0.00000000 pp, median=0.00000000 pp (n=12) | DATA | **VERIFIED** | printed 0 = artifact 0.00 rounded to 0 dp | COMMON_SUPPORT_ANALYSIS.csv: supported SOURCE_LINKED rows, design=COMPLETE_COMMON_HORIZON_40, paired_common_mrl_delta x100 [median] |
| Complete h=60 | Estimand | `Complete h=60` | `COMPLETE_COMMON_HORIZON_60` | - | LABEL | **NOT_TRACEABLE** | estimand name maps to artifact design | COMMON_SUPPORT_ANALYSIS.csv: design / MATCHED_EVENT_COMPARISON.csv |
| Complete h=60 | Pairs | `12` | `12` | - | DATA | **VERIFIED** | exact match at printed precision | COMMON_SUPPORT_ANALYSIS.csv: supported SOURCE_LINKED rows, design=COMPLETE_COMMON_HORIZON_60, paired_common_mrl_delta x100 [row count] |
| Complete h=60 | Mean | `0` | `0.00` | mean=0.00000000 pp, median=0.00000000 pp (n=12) | DATA | **VERIFIED** | printed 0 = artifact 0.00 rounded to 0 dp | COMMON_SUPPORT_ANALYSIS.csv: supported SOURCE_LINKED rows, design=COMPLETE_COMMON_HORIZON_60, paired_common_mrl_delta x100 [mean] |
| Complete h=60 | Med. | `0` | `0.00` | mean=0.00000000 pp, median=0.00000000 pp (n=12) | DATA | **VERIFIED** | printed 0 = artifact 0.00 rounded to 0 dp | COMMON_SUPPORT_ANALYSIS.csv: supported SOURCE_LINKED rows, design=COMPLETE_COMMON_HORIZON_60, paired_common_mrl_delta x100 [median] |
| Complete h=100 | Estimand | `Complete h=100` | `COMPLETE_COMMON_HORIZON_100` | - | LABEL | **NOT_TRACEABLE** | estimand name maps to artifact design | COMMON_SUPPORT_ANALYSIS.csv: design / MATCHED_EVENT_COMPARISON.csv |
| Complete h=100 | Pairs | `10` | `10` | - | DATA | **VERIFIED** | exact match at printed precision | COMMON_SUPPORT_ANALYSIS.csv: supported SOURCE_LINKED rows, design=COMPLETE_COMMON_HORIZON_100, paired_common_mrl_delta x100 [row count] |
| Complete h=100 | Mean | `0` | `0.00` | mean=0.00000000 pp, median=0.00000000 pp (n=10) | DATA | **VERIFIED** | printed 0 = artifact 0.00 rounded to 0 dp | COMMON_SUPPORT_ANALYSIS.csv: supported SOURCE_LINKED rows, design=COMPLETE_COMMON_HORIZON_100, paired_common_mrl_delta x100 [mean] |
| Complete h=100 | Med. | `0` | `0.00` | mean=0.00000000 pp, median=0.00000000 pp (n=10) | DATA | **VERIFIED** | printed 0 = artifact 0.00 rounded to 0 dp | COMMON_SUPPORT_ANALYSIS.csv: supported SOURCE_LINKED rows, design=COMPLETE_COMMON_HORIZON_100, paired_common_mrl_delta x100 [median] |
| Equal clock | Estimand | `Equal clock` | `EQUAL_VALID_CLOCK_PREFIX` | - | LABEL | **NOT_TRACEABLE** | estimand name maps to artifact design | COMMON_SUPPORT_ANALYSIS.csv: design / MATCHED_EVENT_COMPARISON.csv |
| Equal clock | Pairs | `18` | `18` | - | DATA | **VERIFIED** | exact match at printed precision | COMMON_SUPPORT_ANALYSIS.csv: supported SOURCE_LINKED rows, design=EQUAL_VALID_CLOCK_PREFIX, paired_common_mrl_delta x100 [row count] |
| Equal clock | Mean | `+0.80` | `0.80` | mean=0.79565097 pp, median=0.00000000 pp (n=18) | DATA | **VERIFIED** | printed +0.80 = artifact 0.80 rounded to 2 dp | COMMON_SUPPORT_ANALYSIS.csv: supported SOURCE_LINKED rows, design=EQUAL_VALID_CLOCK_PREFIX, paired_common_mrl_delta x100 [mean] |
| Equal clock | Med. | `0` | `0.00` | mean=0.79565097 pp, median=0.00000000 pp (n=18) | DATA | **VERIFIED** | printed 0 = artifact 0.00 rounded to 0 dp | COMMON_SUPPORT_ANALYSIS.csv: supported SOURCE_LINKED rows, design=EQUAL_VALID_CLOCK_PREFIX, paired_common_mrl_delta x100 [median] |
| Identical dates | Estimand | `Identical dates` | `IDENTICAL_CALENDAR_INTERSECTION` | - | LABEL | **NOT_TRACEABLE** | estimand name maps to artifact design | COMMON_SUPPORT_ANALYSIS.csv: design / MATCHED_EVENT_COMPARISON.csv |
| Identical dates | Pairs | `17` | `17` | - | DATA | **VERIFIED** | exact match at printed precision | COMMON_SUPPORT_ANALYSIS.csv: supported SOURCE_LINKED rows, design=IDENTICAL_CALENDAR_INTERSECTION, paired_common_mrl_delta x100 [row count] |
| Identical dates | Mean | `+1.32` | `1.32` | mean=1.31631515 pp, median=0.00000000 pp (n=17) | DATA | **VERIFIED** | printed +1.32 = artifact 1.32 rounded to 2 dp | COMMON_SUPPORT_ANALYSIS.csv: supported SOURCE_LINKED rows, design=IDENTICAL_CALENDAR_INTERSECTION, paired_common_mrl_delta x100 [mean] |
| Identical dates | Med. | `0` | `0.00` | mean=1.31631515 pp, median=0.00000000 pp (n=17) | DATA | **VERIFIED** | printed 0 = artifact 0.00 rounded to 0 dp | COMMON_SUPPORT_ANALYSIS.csv: supported SOURCE_LINKED rows, design=IDENTICAL_CALENDAR_INTERSECTION, paired_common_mrl_delta x100 [median] |
| Full path | Estimand | `Full path` | `full retained path` | - | LABEL | **NOT_TRACEABLE** | estimand name maps to artifact design | COMMON_SUPPORT_ANALYSIS.csv: design / MATCHED_EVENT_COMPARISON.csv |
| Full path | Pairs | `18` | `18` | - | DATA | **VERIFIED** | exact match at printed precision | MATCHED_EVENT_COMPARISON.csv: SOURCE_LINKED rows, paired_mrl_delta x100 (full retained path) [row count] |
| Full path | Mean | `-2.64` | `-2.64` | mean=-2.63564777 pp, median=0.00000000 pp (n=18) | DATA | **VERIFIED** | exact match at printed precision | MATCHED_EVENT_COMPARISON.csv: SOURCE_LINKED rows, paired_mrl_delta x100 (full retained path) [mean] |
| Full path | Med. | `0` | `0.00` | mean=-2.63564777 pp, median=0.00000000 pp (n=18) | DATA | **VERIFIED** | printed 0 = artifact 0.00 rounded to 0 dp | MATCHED_EVENT_COMPARISON.csv: SOURCE_LINKED rows, paired_mrl_delta x100 (full retained path) [median] |

### Table 4 (54 cells)

| Row | Column | Printed as | Artifact at printed precision | Artifact raw (full precision) | Kind | Status | Note | Source field |
|---|---|---|---|---|---|---|---|---|
| Semantic | Removed gate | `Semantic` | `FINAL_WITHOUT_SEMANTIC` | - | KEY | **VERIFIED** | row key resolves to artifact removed_gate=semantic | FINAL_QC_ABLATIONS.csv: removed_gate |
| Semantic | N | `56` | `56` | 56 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: n (FINAL_WITHOUT_SEMANTIC) |
| Semantic | Added | `25` | `25` | 25 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: events_added (FINAL_WITHOUT_SEMANTIC) |
| Semantic | Removed | `3` | `3` | 3 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: events_removed (FINAL_WITHOUT_SEMANTIC) |
| Semantic | Matched | `31` | `31` | 31 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: matched_records (FINAL_WITHOUT_SEMANTIC) |
| Semantic | Δpaths | `1` | `1` | 1 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: changed_matched_paths (FINAL_WITHOUT_SEMANTIC) |
| Semantic | Δcens. | `0` | `0` | 0 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: changed_matched_censoring (FINAL_WITHOUT_SEMANTIC) |
| Semantic | Paired Δ | `+1.74` | `1.74` | 1.74409656 pp | DATA | **VERIFIED** | printed +1.74 = artifact 1.74 rounded to 2 dp | FINAL_QC_ABLATIONS.csv: mean_paired_mrl_delta x100 (pp) (FINAL_WITHOUT_SEMANTIC) |
| Semantic | Rec@20 Δ | `-5.23` | `-5.23` | -5.22875817 pp | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: recovery20_delta x100 (pp) (FINAL_WITHOUT_SEMANTIC) |
| Canonical | Removed gate | `Canonical` | `FINAL_WITHOUT_CANONICAL` | - | KEY | **VERIFIED** | row key resolves to artifact removed_gate=canonical | FINAL_QC_ABLATIONS.csv: removed_gate |
| Canonical | N | `38` | `38` | 38 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: n (FINAL_WITHOUT_CANONICAL) |
| Canonical | Added | `5` | `5` | 5 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: events_added (FINAL_WITHOUT_CANONICAL) |
| Canonical | Removed | `1` | `1` | 1 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: events_removed (FINAL_WITHOUT_CANONICAL) |
| Canonical | Matched | `33` | `33` | 33 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: matched_records (FINAL_WITHOUT_CANONICAL) |
| Canonical | Δpaths | `3` | `3` | 3 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: changed_matched_paths (FINAL_WITHOUT_CANONICAL) |
| Canonical | Δcens. | `0` | `0` | 0 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: changed_matched_censoring (FINAL_WITHOUT_CANONICAL) |
| Canonical | Paired Δ | `+0.87` | `0.87` | 0.86818845 pp | DATA | **VERIFIED** | printed +0.87 = artifact 0.87 rounded to 2 dp | FINAL_QC_ABLATIONS.csv: mean_paired_mrl_delta x100 (pp) (FINAL_WITHOUT_CANONICAL) |
| Canonical | Rec@20 Δ | `-2.01` | `-2.01` | -2.01238390 pp | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: recovery20_delta x100 (pp) (FINAL_WITHOUT_CANONICAL) |
| Boundaries | Removed gate | `Boundaries` | `FINAL_WITHOUT_BOUNDARIES` | - | KEY | **VERIFIED** | row key resolves to artifact removed_gate=boundaries | FINAL_QC_ABLATIONS.csv: removed_gate |
| Boundaries | N | `32` | `32` | 32 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: n (FINAL_WITHOUT_BOUNDARIES) |
| Boundaries | Added | `0` | `0` | 0 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: events_added (FINAL_WITHOUT_BOUNDARIES) |
| Boundaries | Removed | `2` | `2` | 2 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: events_removed (FINAL_WITHOUT_BOUNDARIES) |
| Boundaries | Matched | `32` | `32` | 32 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: matched_records (FINAL_WITHOUT_BOUNDARIES) |
| Boundaries | Δpaths | `3` | `3` | 3 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: changed_matched_paths (FINAL_WITHOUT_BOUNDARIES) |
| Boundaries | Δcens. | `0` | `0` | 0 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: changed_matched_censoring (FINAL_WITHOUT_BOUNDARIES) |
| Boundaries | Paired Δ | `+2.36` | `2.36` | 2.35659857 pp | DATA | **VERIFIED** | printed +2.36 = artifact 2.36 rounded to 2 dp | FINAL_QC_ABLATIONS.csv: mean_paired_mrl_delta x100 (pp) (FINAL_WITHOUT_BOUNDARIES) |
| Boundaries | Rec@20 Δ | `-0.37` | `-0.37` | -0.36764706 pp | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: recovery20_delta x100 (pp) (FINAL_WITHOUT_BOUNDARIES) |
| Price clock | Removed gate | `Price clock` | `FINAL_WITHOUT_PRICE_CLOCK` | - | KEY | **VERIFIED** | row key resolves to artifact removed_gate=price_clock | FINAL_QC_ABLATIONS.csv: removed_gate |
| Price clock | N | `34` | `34` | 34 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: n (FINAL_WITHOUT_PRICE_CLOCK) |
| Price clock | Added | `0` | `0` | 0 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: events_added (FINAL_WITHOUT_PRICE_CLOCK) |
| Price clock | Removed | `0` | `0` | 0 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: events_removed (FINAL_WITHOUT_PRICE_CLOCK) |
| Price clock | Matched | `34` | `34` | 34 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: matched_records (FINAL_WITHOUT_PRICE_CLOCK) |
| Price clock | Δpaths | `2` | `2` | 2 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: changed_matched_paths (FINAL_WITHOUT_PRICE_CLOCK) |
| Price clock | Δcens. | `0` | `0` | 0 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: changed_matched_censoring (FINAL_WITHOUT_PRICE_CLOCK) |
| Price clock | Paired Δ | `0` | `0.00` | 0.00000000 pp | DATA | **VERIFIED** | printed 0 = artifact 0.00 rounded to 0 dp | FINAL_QC_ABLATIONS.csv: mean_paired_mrl_delta x100 (pp) (FINAL_WITHOUT_PRICE_CLOCK) |
| Price clock | Rec@20 Δ | `0` | `0.00` | 0.00000000 pp | DATA | **VERIFIED** | printed 0 = artifact 0.00 rounded to 0 dp | FINAL_QC_ABLATIONS.csv: recovery20_delta x100 (pp) (FINAL_WITHOUT_PRICE_CLOCK) |
| Reference | Removed gate | `Reference` | `FINAL_WITHOUT_REFERENCE` | - | KEY | **VERIFIED** | row key resolves to artifact removed_gate=reference | FINAL_QC_ABLATIONS.csv: removed_gate |
| Reference | N | `34` | `34` | 34 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: n (FINAL_WITHOUT_REFERENCE) |
| Reference | Added | `0` | `0` | 0 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: events_added (FINAL_WITHOUT_REFERENCE) |
| Reference | Removed | `0` | `0` | 0 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: events_removed (FINAL_WITHOUT_REFERENCE) |
| Reference | Matched | `34` | `34` | 34 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: matched_records (FINAL_WITHOUT_REFERENCE) |
| Reference | Δpaths | `0` | `0` | 0 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: changed_matched_paths (FINAL_WITHOUT_REFERENCE) |
| Reference | Δcens. | `0` | `0` | 0 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: changed_matched_censoring (FINAL_WITHOUT_REFERENCE) |
| Reference | Paired Δ | `0` | `0.00` | 0.00000000 pp | DATA | **VERIFIED** | printed 0 = artifact 0.00 rounded to 0 dp | FINAL_QC_ABLATIONS.csv: mean_paired_mrl_delta x100 (pp) (FINAL_WITHOUT_REFERENCE) |
| Reference | Rec@20 Δ | `0` | `0.00` | 0.00000000 pp | DATA | **VERIFIED** | printed 0 = artifact 0.00 rounded to 0 dp | FINAL_QC_ABLATIONS.csv: recovery20_delta x100 (pp) (FINAL_WITHOUT_REFERENCE) |
| Corporate action | Removed gate | `Corporate action` | `FINAL_WITHOUT_CORP_ACTION` | - | KEY | **VERIFIED** | row key resolves to artifact removed_gate=corp_action | FINAL_QC_ABLATIONS.csv: removed_gate |
| Corporate action | N | `34` | `34` | 34 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: n (FINAL_WITHOUT_CORP_ACTION) |
| Corporate action | Added | `0` | `0` | 0 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: events_added (FINAL_WITHOUT_CORP_ACTION) |
| Corporate action | Removed | `0` | `0` | 0 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: events_removed (FINAL_WITHOUT_CORP_ACTION) |
| Corporate action | Matched | `34` | `34` | 34 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: matched_records (FINAL_WITHOUT_CORP_ACTION) |
| Corporate action | Δpaths | `0` | `0` | 0 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: changed_matched_paths (FINAL_WITHOUT_CORP_ACTION) |
| Corporate action | Δcens. | `0` | `0` | 0 | DATA | **VERIFIED** | exact match at printed precision | FINAL_QC_ABLATIONS.csv: changed_matched_censoring (FINAL_WITHOUT_CORP_ACTION) |
| Corporate action | Paired Δ | `0` | `0.00` | 0.00000000 pp | DATA | **VERIFIED** | printed 0 = artifact 0.00 rounded to 0 dp | FINAL_QC_ABLATIONS.csv: mean_paired_mrl_delta x100 (pp) (FINAL_WITHOUT_CORP_ACTION) |
| Corporate action | Rec@20 Δ | `0` | `0.00` | 0.00000000 pp | DATA | **VERIFIED** | printed 0 = artifact 0.00 rounded to 0 dp | FINAL_QC_ABLATIONS.csv: recovery20_delta x100 (pp) (FINAL_WITHOUT_CORP_ACTION) |

