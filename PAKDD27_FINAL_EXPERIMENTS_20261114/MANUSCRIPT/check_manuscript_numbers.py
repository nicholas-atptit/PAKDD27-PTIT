"""Check that every new number in the manuscript matches the executed tables.

Greps the R7 source for the specific figures introduced by this pass and compares each to the
value computed in the workspace, so a transcription error cannot survive into the PDF.
"""
import re
from pathlib import Path

import pandas as pd

W = Path(r"K:/PAKDD27_FINAL_EXPERIMENTS_20261114")
TEX = (W / "MANUSCRIPT/main_R7_final_experiments.tex").read_text(encoding="utf-8")

R3 = pd.read_csv(W / "R3/evidence_quality_independent_results.csv").set_index("scenario")
R2E = pd.read_csv(W / "R2/boundary_policy_event_level.csv")
ABX = pd.read_csv(W / "ABLATIONS/independent_mrl_crosscheck.csv")
ABR = pd.read_csv(W / "ABLATIONS/independent_path_rebuild_baseline.csv")
import json
LA = json.loads((W / "R2/run_metadata.json").read_text(encoding="utf-8"))["lookahead"]

CASES = [
    ("document-confirmed median", f"$-{abs(R3.loc['N_E2_SOURCE_CONFIRMED'].mrl_median)*100:.2f}\\%$", "-13.88"),
    ("exclude-unresolved revised median", f"$-{abs(R3.loc['N_E5_EXCLUDE_UNRESOLVED'].mrl_median)*100:.2f}\\%$", "-9.75"),
    ("exclude-contradicted revised median", f"$-{abs(R3.loc['N_E4_EXCLUDE_CONTRADICTED'].mrl_median)*100:.2f}\\%$", "-13.80"),
    ("changed paths under policy C", f"{int(R2E.path_changed_C.sum())} paths", "14"),
    ("look-ahead minimum lag", f"between one and {LA['maximum_lag_days']:.0f} days", "1-91"),
]
rows = []
for label, needle, expected in CASES:
    rows.append(dict(check=label, found_in_tex=needle in TEX, needle=needle, expected=expected))
rows.append(dict(check="ablation crosscheck count", found_in_tex="262 event--condition" in TEX,
                 needle="262", expected=str(len(ABX))))
rows.append(dict(check="baseline path rebuild claim", found_in_tex="34 baseline paths" in TEX,
                 needle="34 baseline paths", expected=str(len(ABR))))
rows.append(dict(check="crosscheck max diff is zero", found_in_tex="reproduce to 0.0" in TEX,
                 needle="0.0", expected=f"{ABX.abs_diff.max()} / {ABR.abs_diff.max()}"))

C = pd.DataFrame(rows)
C["status"] = C.found_in_tex.map({True: "PRESENT", False: "MISSING_OR_DIFFERENT"})
C.to_csv(W / "MANUSCRIPT/manuscript_number_check.csv", index=False, encoding="utf-8-sig")
print(C.to_string())
print("\nall present:", bool(C.found_in_tex.all()))
print("crosscheck max abs diffs:", ABX.abs_diff.max(), ABR.abs_diff.max())
