# R4 - Independent-label validation: verdict and requirements

## Verdict: ACCURACY NOT ESTABLISHED

This is an identification limitation of the study, not a software failure. No authorized
independent human annotation exists in the project, so precision, recall, F1, inter-annotator
agreement and any B0-versus-Final accuracy comparison cannot be computed. They are not
computed, and no placeholder is substituted.

## What exists, and why it cannot serve as ground truth

| artifact | content | why it fails |
|---|---|---|
| `inputs/label.xlsx` (294 packets) | two reviewer column sets, six questions, adjudicator fields | reviewer 2 is a byte-identical copy of reviewer 1 |
| `label (1).xlsx` (project root) | same workbook | 0 differing cells against the release copy |
| `HUMAN_AI_LABEL_COMPARISON.csv` | the same 294 rows plus `ai_label` | human and machine labels share one row; the order of completion is unknowable |
| `HELDOUT_SAMPLE_KEY.csv` (176 rows) | sample key only | contains no labels |
| cohort `human_label` (34 events) | 4 YES / 57 UNSURE / 225 NO / 73 empty over 359 records | single annotator, unadjudicated, and a different question |

Two structural facts decide the matter:

1. **There is one annotator.** `reviewer2_*` equals `reviewer1_*` on all six questions in all
   294 rows, including the free-text notes, character for character. Agreement computed from
   these columns is 1.000 by construction, which measures the duplication, not reliability.
2. **Nothing was adjudicated.** `adjudicator_final_label` is empty in 294 of 294 rows and
   `human_adjudicator_final_label` is empty in 359 of 359 cohort records.

A third design problem compounds them: the machine label sits in the same workbook as the
human fields, so the blind condition cannot be demonstrated even for the single annotator.

## What was built instead

| deliverable | content |
|---|---|
| `human_annotation_queue.csv` | 95 items: all 34 cohort events (P1) and 61 packets the existing reviewer marked UNSURE (P2), each with market, ticker, date and headline |
| `annotation_codebook.md` | unit of annotation, blinding rule, Q1-Q7 definitions, decision rules for threshold statements, later corroboration, language and blocked sources, adjudication procedure |
| `annotation_template.xlsx` | instructions, blank annotation sheet, allowed values, adjudication sheet |
| `classification_evaluation.py` | scorer for a completed template: confusion matrix, precision/recall/F1 with Wilson intervals, Cohen's kappa, paired B0-vs-Final comparison |
| `pipeline_decisions.csv` | the B0 and Final decisions for the 34 cohort events, ready to join to completed labels |
| `validation_status.json` | machine-readable record of the NOT ESTABLISHED verdict and its cause |

### The scorer refuses invalid input

Run against the project's own workbook, `classification_evaluation.py` exits with status 2 and
prints:

```
REFUSING TO SCORE. The annotation file is not valid ground truth:
 - annotator_1_Q1 and annotator_2_Q1 are identical on every row
   (this is the defect present in the project's existing workbook)
 - adjudication is incomplete
```

That refusal is the deliverable. A scorer that returned numbers here would manufacture an
accuracy estimate from a duplicated column.

The code's arithmetic is exercised by `--selftest`, which runs on random arrays and writes
`classification_selftest.json` marked `SYNTHETIC_SELFTEST_NOT_RESEARCH_EVIDENCE`. It proves the
code path executes; it is not evidence about the pipeline.

## What would resolve it

1. Two annotators label the 95-item queue independently, from the source documents, without
   access to `ai_label`, `semantic_status`, `evidence_tier` or `outcome_eligible`.
2. A third person adjudicates disagreements using only the two sheets and the documents.
3. At least 30 cohort events must be labelled with a decisive YES or NO for the metrics to have
   any precision; at 34 events the Wilson interval on recall will remain wide, and that must be
   reported rather than hidden.

Until then the paper carries the sentence that classification accuracy is not established. The
manuscript already says this; the queue and codebook make it actionable rather than terminal.
