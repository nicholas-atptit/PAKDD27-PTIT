# Results summary

All numbers below were produced in this workspace (`K:/PAKDD27_FINAL_EXPERIMENTS_20261114`) from
the sealed release, and independently re-checked by the validators whose reports are in
`validation/`. Environment: CPython 3.13.5, pandas 3.0.1, numpy 2.2.6, pyarrow 23.0.1.

## R2 - Boundary policy

| policy | N | securities | episodes | median MRL | Recovery@20 | Recovery@40 |
|---|---:|---:|---:|---:|---:|---:|
| A next active event | 34 | 27 | 33 | -0.169953 | 0.9412 | 0.9706 |
| B next outcome-eligible | identical to A on every event | | | | | |

- Boundaries changed A->B: **0 of 34**. Paths changed: 0. MRL values changed: 0. Censoring
  classes changed: 0.
- Look-ahead test: the 7 candidates the rule would truncate on are
  settled between 1 and 91 days **after their own session**, so Policy B
  cannot be executed in real time. Verdict `RETROSPECTIVE_NOT_POINT_IN_TIME_DEPLOYABLE`.
- Supplementary: next-any-disclosure changes 14 paths and gives
  median -0.095002; the frozen historical boundary changes
  5 paths and gives -0.097501.

## R3 - Evidence quality, independently rebuilt

- Reconciliation against the prior R3: **99 comparable metrics PASS at 1e-12, 5 blank on both
  sides, 0 failures**. The estimator was reimplemented (vectorised cumulative-product KM,
  different RMST integrator) and shares no function with the prior run.
- Revised instrument (full re-read of the image-only scans) changes the populations:
  16 document-confirmed events give
  -0.138751; 26 excluding unresolved
  gives -0.097501; excluding the two contradicted filings gives
  -0.138020. The sign never changes; the magnitude does.
- Recovery@100 is identified at 1.0 only in populations that delete the single censored event.

## R4 - Independent labels

**ACCURACY NOT ESTABLISHED.** reviewer2 is a byte-identical copy of reviewer1 on all six
questions in 294 rows, including free-text notes; adjudication is empty in
0/294 rows and
0/359 cohort records. The scorer refuses the workbook and says why.
A 95-item queue, codebook, template and scoring code are supplied for genuine double annotation.

## Ablations - all six gates

| gate | events added | removed | paths changed | median MRL delta |
|---|---:|---:|---:|---:|
| semantic | 25 | 3 | 1 | -0.018858 |
| canonical | 5 | 1 | 3 | +0.072452 |
| price_clock | 0 | 0 | 2 | +0.000000 |
| reference | 0 | 0 | 0 | +0.000000 |
| corp_action | 0 | 0 | 0 | +0.000000 |
| boundaries | 0 | 2 | 3 | +0.072452 |

- 262 event-condition MRL values re-derived from the runs' own path tables: max |diff| **0.0**.
- 34 baseline paths rebuilt from the raw panel: max |diff| **0.0**, length mismatches
  **0**.
- The three null gates are structurally null (verified: all references valid, no corporate-action break
  inside a window, clock-invalid observations never contain the minimum). The price-clock removal does
  change two path lengths, which proves the switch takes effect.

## Independent validation

- Validator 1 (R2/R3): {'CONFIRMED': 56, 'DIFFERS': 2, 'NOT_REPRODUCIBLE': 2}
- Validator 2 (ablations/labels): {'CONFIRMED': 56}
