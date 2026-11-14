"""Re-run R4/classification_evaluation.py against a label file built from the project's own workbook.

The point is to show *why* it refuses, and to check that the refusal is caused by the workbook's
defects rather than by a broken or over-broad validator. Four constructions are tried:

  A  literal        the workbook's own columns, adjudicated_Q1 taken from adjudicator_final_label
  B  charitable     same, but adjudicator_final_label is empty, so fill adjudicated_Q1 with
                    reviewer1_Q1 (i.e. grant the workbook the benefit of the doubt that the single
                    reviewer's answer is the adjudicated answer)
  C  two ids        annotator ids forced distinct (R1/R2) so the "same annotator id" rule cannot fire
  D  control        A fully synthetic, genuinely independent annotation file. It must be *scored*.
                    If it is scored, the refusal in A-C is attributable to the workbook, not to a
                    validator that rejects everything. This output is NOT research evidence.

Nothing is written outside this directory.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

FROZEN = Path(r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
R4 = Path(r"K:/PAKDD27_FINAL_EXPERIMENTS_20261114/R4")
OUT = Path(__file__).resolve().parent
PY = sys.executable
SCORER = R4 / "classification_evaluation.py"

wb = pd.read_excel(FROZEN / "inputs/label.xlsx", sheet_name="packet", dtype=str, keep_default_na=False)
base = pd.DataFrame({
    "queue_id": wb.packet_id,
    "annotator_id_1": "REVIEWER_1",
    "annotator_id_2": "REVIEWER_2",
    "annotator_1_Q1": wb.reviewer1_Q1_qualifies_primary_shock_YES_NO_UNSURE.str.strip(),
    "annotator_2_Q1": wb.reviewer2_Q1_qualifies_primary_shock_YES_NO_UNSURE.str.strip(),
    "adjudicated_Q1": wb.adjudicator_final_label.str.strip(),
})


def write_xlsx(frame: pd.DataFrame, name: str) -> Path:
    p = OUT / name
    with pd.ExcelWriter(p, engine="openpyxl") as xw:
        frame.to_excel(xw, sheet_name="annotation", index=False)
    return p


def run(labels: Path, out_name: str) -> dict:
    cmd = [PY, str(SCORER), "--labels", str(labels),
           "--queue", str(R4 / "human_annotation_queue.csv"),
           "--decisions", str(R4 / "pipeline_decisions.csv"),
           "--out", str(OUT / out_name)]
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=str(OUT))
    return dict(exit_code=p.returncode, stdout=p.stdout.strip(), stderr=p.stderr.strip()[-1500:],
                out_written=(OUT / out_name).exists())


cases = {}

a = write_xlsx(base, "built_A_literal_from_workbook.xlsx")
cases["A_literal_workbook"] = dict(
    description="workbook columns verbatim; adjudicated_Q1 from adjudicator_final_label (empty)",
    file=str(a.name), **run(a, "validation_results_A.csv"))

b = base.copy()
b["adjudicated_Q1"] = b["annotator_1_Q1"]
bf = write_xlsx(b, "built_B_charitable_adjudication_backfilled.xlsx")
cases["B_charitable_backfill"] = dict(
    description=("adjudicator_final_label is empty, so the single reviewer's answer is promoted to "
                 "'adjudicated'; most favourable reading the workbook can support"),
    file=str(bf.name), **run(bf, "validation_results_B.csv"))

c = b.copy()
c["annotator_id_2"] = "REVIEWER_2_SECOND_PASS"
cf = write_xlsx(c, "built_C_distinct_annotator_ids.xlsx")
cases["C_distinct_ids"] = dict(
    description="same as B with distinct annotator ids, so only the independence rule can fire",
    file=str(cf.name), **run(cf, "validation_results_C.csv"))

# D: positive control - a genuinely independent synthetic annotation file
import numpy as np
rng = np.random.default_rng(20261114)
n = 60
truth = rng.choice(["YES", "NO"], n, p=[0.35, 0.65])
a1 = np.where(rng.random(n) < 0.82, truth, rng.choice(["YES", "NO", "UNSURE"], n))
a2 = np.where(rng.random(n) < 0.78, truth, rng.choice(["YES", "NO", "UNSURE"], n))
adj = np.where(a1 == a2, a1, truth)  # an adjudicator resolving disagreement
d = pd.DataFrame({"queue_id": [f"SYN-{i:04d}" for i in range(n)],
                  "annotator_id_1": "ANN_1", "annotator_id_2": "ANN_2",
                  "annotator_1_Q1": a1, "annotator_2_Q1": a2, "adjudicated_Q1": adj})
df = write_xlsx(d, "CONTROL_synthetic_independent.xlsx")
cases["D_synthetic_control"] = dict(
    description="NOT research evidence: synthetic independent annotators, to prove the scorer runs",
    file=str(df.name), **run(df, "CONTROL_synthetic_scored.csv"))

for k, v in cases.items():
    v["refused"] = v["exit_code"] == 2
    v["scored"] = v["exit_code"] == 0

summary = dict(
    scorer=str(SCORER), cases=cases,
    conclusion=dict(
        workbook_refused_in_all_constructions=all(cases[k]["refused"] for k in
                                                  ("A_literal_workbook", "B_charitable_backfill", "C_distinct_ids")),
        control_scored=cases["D_synthetic_control"]["scored"],
        no_validation_results_from_workbook=(not (OUT / "validation_results_A.csv").exists()
                                            and not (OUT / "validation_results_B.csv").exists()
                                            and not (OUT / "validation_results_C.csv").exists()),
    ),
)
(OUT / "scorer_refusal_checks.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

for k, v in cases.items():
    print(f"--- {k}: exit={v['exit_code']} refused={v['refused']} scored={v['scored']}")
    print(v["stdout"][:900])
print(json.dumps(summary["conclusion"], indent=2))
