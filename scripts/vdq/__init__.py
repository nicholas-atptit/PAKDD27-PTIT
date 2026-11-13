"""vdq: validity and data-quality controls for the ASEAN post-shock price-path study.

Retrospective, post-hoc data-quality remediation. The frozen release
(paper_outputs/paper2_final_submission) is read-only input; nothing here writes to it.
"""
RULESET_VERSION = "VDQ-QC-1.2.0"  # 1.2.0: KM/RMST identifiability (no carry-forward beyond last observed time when S>0); QC rules unchanged since 1.1.1
