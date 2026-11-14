# Semantic model QA report V9 (full rebuild)

Two isolated evidence-only model-assisted passes reviewed all 600 blinded QA records. These are not human reviews and cannot satisfy the frozen two-human requirement.

| scope | value | reviewed_records | agreement | cohen_kappa | reviewer_A_primary_precision | reviewer_A_primary_recall | reviewer_B_primary_precision | reviewer_B_primary_recall | false_primary_rate | false_negative_rate | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OVERALL | ALL | 600 | 0.755 | 0.6612812172370226 | 1.0 | 1.0 | 0.8723404255319149 | 0.5125 | 0.01 | 0.4875 | MODEL_ASSISTED_COMPLETE_NOT_HUMAN_VALIDATION |

Label distribution:
- Reviewer A: {"NOT_ASSESSABLE": 222, "PRIMARY_SHOCK": 80, "ROUTINE_EVENT": 151, "SECONDARY_EVENT": 147}
- Reviewer B: {"NOT_ASSESSABLE": 188, "PRIMARY_SHOCK": 47, "ROUTINE_EVENT": 114, "SECONDARY_EVENT": 251}
- Adjudicated: {"NOT_ASSESSABLE": 170, "PRIMARY_SHOCK": 80, "ROUTINE_EVENT": 154, "SECONDARY_EVENT": 196}
