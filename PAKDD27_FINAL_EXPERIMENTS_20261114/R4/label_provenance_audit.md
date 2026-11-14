# R4 - Label provenance audit

## Scope

Every label-bearing artifact in the project was examined: the review workbook
(`inputs/label.xlsx`, SHA-256 `21793f45f759f70064f06eb7b32ad6ed...`), a root-level copy
(`label (1).xlsx`, `e7530a2ac64b8571024042b0e3a04011...`), the merged comparison file
(`HUMAN_AI_LABEL_COMPARISON.csv`, `a5453cabf37b4e4f85a4eed95c86a20a...`) and the
176-record held-out key (`8cd32f934e2bafc6f35c24adb6a5d1d5...`).

The root-level copy differs from the release workbook by 18 bytes on disk but by
**0 cells** in content: it is the same workbook. It contains no additional
annotation.

## The seven provenance tests

| test | finding | verdict |
|---|---|---|
| Who produced the labels | Columns `reviewer1_*` and `reviewer2_*` exist, but `reviewer2_*` is a byte-identical copy of `reviewer1_*` on all six questions in all 294 rows, including the free-text notes. There is one annotator, not two. | **FAIL** |
| When annotation occurred | No timestamp, version or sign-off is recorded in the workbook, the CSV or the release manifest. The only date evidence is the release seal (2026-11-02). | **NOT ESTABLISHED** |
| Whether annotators saw pipeline output | The workbook contains an `ai_label` column in the same row as the reviewer fields. Whether it was populated before or after annotation cannot be determined from the artifacts. Under a double-blind standard this is disqualifying because it cannot be ruled out. | **NOT ESTABLISHED** |
| Whether definitions match the research task | Reviewer Q1 asks whether the record 'qualifies as a primary shock'. The pipeline label answers a broader eligibility question spanning five axes. The constructs overlap but are not the same. | **PARTIAL** |
| Whether the sample has both classes | Yes: {'NO': 225, '': 73, 'UNSURE': 57, 'YES': 4}. Both positive and negative human judgements exist, so a confusion matrix would be computable if the labels were valid. | **PASS** |
| Whether labels are adjudicated | `adjudicator_final_label` is empty in 0/294 rows and `human_adjudicator_final_label` is empty in 0/359 cohort rows. No adjudication was ever performed. | **FAIL** |
| Whether both pipelines share the observation universe | The sample sets are {'HELDOUT_176': 176, 'REGISTRY_107': 107, 'FN_TRACED_FIRST_DISCLOSURE': 11}. The 176 held-out and 107 registry records do not coincide with the 34-event cohort, and only some cohort events appear in the labelled packets. | **PARTIAL** |
| Whether a prepared adjudication packet was ever completed | `PRIORITIZED_FINAL_ADJUDICATION.xlsx` exists and holds 147 adjudication packets with 6 decision fields; every one of them is empty (0 non-null cells in total). Its own READ_ME says: \"First 145 pending records plus 2 explicitly requested EA rights-stage records; priorities use saved path dependencies, not outcome magnitudes.\". A third-party adjudication was designed and never executed, so it cannot supply the missing labels either. | **FAIL** |

## What the duplication means numerically

Inter-annotator agreement computed from this file would be **1.000 by construction** on every
question, because the two columns are the same values. That number is not evidence of
reliability; it is evidence that a second annotator does not exist. Any manuscript sentence of
the form "two reviewers agreed" is unsupported by these artifacts.

The free-text notes are the decisive check: two independent reviewers cannot produce 294
character-identical notes, including identical block-reason prefixes for blocked downloads.

## Conclusion

**No independent human-labelled evaluation set exists in this project.** The single reviewer's
workbook is usable as a *starting queue* (it records which packets a human found hard), not as
ground truth for accuracy. `validation_results.csv` is therefore not produced: producing it
would require inventing the second annotator.

What would change this verdict: two annotators labelling the same records independently,
without seeing `ai_label`, followed by recorded adjudication. The queue, codebook and scoring
code for that are supplied alongside this audit.
