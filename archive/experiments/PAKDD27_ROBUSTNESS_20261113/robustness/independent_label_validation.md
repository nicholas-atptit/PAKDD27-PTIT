# R4 - Independent-label validation

## Verdict: NOT ESTABLISHED

No genuinely independent human-labelled evaluation set exists in the project. The
apparent two-reviewer instrument is a single annotator.

## Provenance evidence

| Check | Result |
|---|---|
| Source file | `inputs/HUMAN_AI_LABEL_COMPARISON.csv` |
| SHA-256 | `a5453cabf37b4e4f85a4eed95c86a20a8c2687c2b28752532611de0dcc2e6fdb` |
| Rows | 294 |
| reviewer2 == reviewer1, Q1-Q5 (categorical) | **100.0% identical** |
| reviewer2 == reviewer1, Q6 (free-text notes) | **100.0% identical** |
| `adjudicator_final_label` non-empty | 0/294 |
| `adjudicator_notes` non-empty | 0/294 |
| Cohort `human_adjudicator_final_label` non-empty | 0/359 |

The free-text notes are reproduced character for character, including the block-reason
prefixes. Two people cannot produce 294 identical free-text notes. Reviewer 2 is a copy
of reviewer 1, so inter-annotator agreement is **undefined**; the value 1.0 that this file
would yield is an artefact of duplication and must not be reported as agreement.

No adjudication was performed, so there is no resolved reference label to measure against.

## Descriptive reconciliation (explicitly NOT an accuracy estimate)

| | human YES | human NO |
|---|---:|---:|
| pipeline POSITIVE | 2 | 25 |
| pipeline NEGATIVE | 0 | 59 |

Precision 0.074
[0.021, 0.234],
recall 1.000
[0.342, 1.000],
F1 0.138, raw agreement 0.709,
decisive records 86 of 294.

These numbers describe how one reviewer's primary-shock judgement lines up with the pipeline
label on a convenience sample. They do **not** measure classifier accuracy: the constructs
differ (Q1 asks whether the record qualifies as a primary shock, not whether it belongs in
the candidate frame), there is no adjudication, and the sample is stratified rather than
random. The manuscript must not cite them as accuracy, precision or recall of the pipeline.

## What is required to establish it

`human_annotation_queue.csv` contains 95 items for genuine double annotation:
34 cohort events (all 34, priority P1) and
61 packets the existing reviewer marked UNSURE (P2).
Each item needs two annotators working independently from the captured document, a recorded
adjudication, and pre-registered decision rules. Only then can precision, recall, F1 and
Cohen's kappa be computed.
