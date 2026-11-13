# V7 attrition and gate-logic forensic

The 65→0 transition was a diagnostic/attrition-semantics bug, not a per-row recall-sample-membership bug. V7 set `recall_gate_ready=True` for every row because the recall challenge passed globally. It also set `census_ready=False` for every row, included both global flags inside `primary_analysis_eligible`, and labelled the combined step `RECALL_VALID_CENSUS`. V8 therefore restores **44** technically eligible rows before global gates while preserving an authorized sample of zero because the census gate remains false.

| audit_id | old_logic | new_logic | why_old_logic_was_wrong | affected_rows | affected_gates | v7_recall_membership_bug | v7_attrition_reporting_bug | technical_rows_after_hotfix | authorized_rows_while_census_false |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V7_COMPATIBILITY_HOTFIX | Row eligibility included global census_ready and global recall_gate_ready; attrition combined them as RECALL_VALID_CENSUS. | Compute row-level technical eligibility first; apply census, recall, semantic, and clustering only as named global authorization gates. | The output made 65 rows appear to disappear at a recall-labelled step although recall was globally TRUE and the global census gate caused the zero. | 65 | GLOBAL_CENSUS_GATE;GLOBAL_RECALL_GATE | False | True | 44 | 0 |
