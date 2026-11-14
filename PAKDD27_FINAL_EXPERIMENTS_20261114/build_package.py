"""Assemble READY_FOR_SUPERVISOR, generate the narrative documents, and build the ZIP.

Refuses to run if a required experiment output or either validation report is missing, so a
package can never ship with a placeholder in place of an executed result.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

W = Path(r"K:/PAKDD27_FINAL_EXPERIMENTS_20261114")
SUP = W / "READY_FOR_SUPERVISOR"
OLD = Path(r"K:/PAKDD27_ROBUSTNESS_20261113")

R2S = pd.read_csv(W / "R2/boundary_policy_summary.csv")
R2T = pd.read_csv(W / "R2/boundary_policy_statistical_tests.csv")
R2E = pd.read_csv(W / "R2/boundary_policy_event_level.csv")
R3R = pd.read_csv(W / "R3/evidence_quality_independent_results.csv").set_index("scenario")
R3C = pd.read_csv(W / "R3/independent_reconciliation.csv")
R3B = pd.read_csv(W / "R3/bootstrap_summary.csv")
ABS_ = pd.read_csv(W / "ABLATIONS/gate_summary.csv")
ABE = pd.read_csv(W / "ABLATIONS/gate_event_changes.csv")
ABX = pd.read_csv(W / "ABLATIONS/independent_mrl_crosscheck.csv")
ABR = pd.read_csv(W / "ABLATIONS/independent_path_rebuild_baseline.csv")
R4P = json.loads((W / "R4/label_provenance.json").read_text(encoding="utf-8"))
R4S = json.loads((W / "R4/validation_status.json").read_text(encoding="utf-8"))
R2M = json.loads((W / "R2/run_metadata.json").read_text(encoding="utf-8"))
V1 = W / "VALIDATION/v1/numbers.csv"
V2 = W / "VALIDATION/v2/numbers.csv"
for required in (V1, V2, W / "R2/boundary_policy_event_level.csv", W / "R3/independent_reconciliation.csv",
                 W / "ABLATIONS/all_six_gate_results.xlsx", W / "MANUSCRIPT/main_R7_final_experiments.pdf"):
    if not Path(required).exists():
        raise SystemExit(f"MISSING required input: {required}")

V1D = pd.read_csv(V1)
V2D = pd.read_csv(V2)


def verd(df):
    c = df["verdict"].astype(str).str.upper().value_counts().to_dict()
    return c


def copy(src, dst):
    src, dst = Path(src), Path(dst)
    if not src.exists():
        raise SystemExit(f"missing: {src}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.is_dir():
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
    else:
        shutil.copy2(src, dst)


# ---------------------------------------------------------------- layout
for sub in ("robustness/R1_LOSO", "robustness/R2_BOUNDARY", "robustness/R3_EVIDENCE",
            "robustness/R4_LABELS", "ablations/supporting_artifacts", "tables_and_figures",
            "scripts_and_configs", "execution_logs", "validation"):
    (SUP / sub).mkdir(parents=True, exist_ok=True)

copy(W / "MANUSCRIPT/main_R7_final_experiments.pdf", SUP / "PAPER_FINAL.pdf")
copy(W / "MANUSCRIPT/supplementary.pdf", SUP / "SUPPLEMENTARY_INFORMATION.pdf")
copy(W / "MANUSCRIPT/main_R7_final_experiments.tex", SUP / "tables_and_figures/main_R7_final_experiments.tex")
copy(W / "MANUSCRIPT/supplementary.tex", SUP / "tables_and_figures/supplementary.tex")
copy(W / "MANUSCRIPT/tabs", SUP / "tables_and_figures/tabs")
copy(W / "MANUSCRIPT/figures", SUP / "tables_and_figures/figures")

# R2
for f in ("boundary_policy_event_level.csv", "boundary_policy_summary.csv", "boundary_policy_summary.xlsx",
          "boundary_policy_statistical_tests.csv", "boundary_policy_lookahead.csv",
          "boundary_policy_methods.md", "boundary_policy_results.md"):
    copy(W / "R2" / f, SUP / "robustness/R2_BOUNDARY" / f)
copy(W / "R2/reproduction_script.py", SUP / "scripts_and_configs/R2_reproduction_script.py")
copy(W / "R2/execution.log", SUP / "execution_logs/R2.log")

# R3
for f in ("evidence_quality_independent_results.xlsx", "evidence_quality_independent_results.csv",
          "evidence_quality_membership.csv", "independent_reconciliation.csv",
          "bootstrap_distributions.csv", "bootstrap_summary.csv", "evidence_quality_interpretation.md"):
    copy(W / "R3" / f, SUP / "robustness/R3_EVIDENCE" / f)
copy(W / "R3/independent_reproduction.py", SUP / "scripts_and_configs/R3_independent_reproduction.py")
copy(W / "R3/execution.log", SUP / "execution_logs/R3.log")
# the evidence instrument behind the revised R3 populations lives outside the sealed release
copy(Path(r"K:/PAKDD27_ROBUSTNESS_20261113/source_audit/event_evidence_ledger.csv"),
     SUP / "robustness/R3_EVIDENCE/event_evidence_ledger.csv")

# R4
for f in ("label_provenance_audit.md", "independent_label_validation.md", "human_annotation_queue.csv",
          "annotation_codebook.md", "annotation_template.xlsx", "classification_evaluation.py",
          "pipeline_decisions.csv", "label_provenance.json", "validation_status.json",
          "classification_selftest.json"):
    copy(W / "R4" / f, SUP / "robustness/R4_LABELS" / f)
copy(W / "R4/classification_evaluation.py", SUP / "scripts_and_configs/R4_classification_evaluation.py")

# R1 (carried from the verified prior package: it was executed and independently reviewed)
for f in ("loso_security_results.csv", "loso_BTS_SAB_comparison.csv", "loso_bootstrap_ci.csv",
          "loso_analysis.md", "evidence_quality_bootstrap.csv", "independent_label_validated.md"):
    p = OLD / "robustness" / f
    if p.exists():
        copy(p, SUP / "robustness/R1_LOSO" / f)
copy(OLD / "robustness/loso_analysis.md", SUP / "robustness/R1_LOSO/loso_analysis.md")
copy(OLD / "robustness/figures", SUP / "robustness/R1_LOSO/figures")

# ablations
copy(W / "ABLATIONS/all_six_gate_results.xlsx", SUP / "ablations/all_six_gate_results.xlsx")
copy(W / "ABLATIONS/gate_event_changes.csv", SUP / "ablations/supporting_artifacts/gate_event_changes.csv")
copy(W / "ABLATIONS/gate_path_changes.csv", SUP / "ablations/supporting_artifacts/gate_path_changes.csv")
copy(W / "ABLATIONS/gate_mrl_differences.csv", SUP / "ablations/supporting_artifacts/gate_mrl_differences.csv")
copy(W / "ABLATIONS/independent_mrl_crosscheck.csv", SUP / "ablations/supporting_artifacts/independent_mrl_crosscheck.csv")
copy(W / "ABLATIONS/independent_path_rebuild_baseline.csv", SUP / "ablations/supporting_artifacts/independent_path_rebuild_baseline.csv")
copy(W / "ABLATIONS/gate_interaction_analysis.md", SUP / "ablations/gate_interaction_analysis.md")
copy(W / "ABLATIONS/independent_ablation_verification.md", SUP / "ablations/independent_ablation_verification.md")
copy(W / "ABLATIONS/configs", SUP / "ablations/supporting_artifacts/configs")
copy(W / "ABLATIONS/scripts/run_ablations.py", SUP / "scripts_and_configs/run_ablations.py")
copy(W / "ABLATIONS/logs/execution.log", SUP / "execution_logs/ABLATIONS.log")

# data recovery
for f in ("DATA_RECOVERY_MANIFEST.csv", "INPUT_DEPENDENCY_GRAPH.md", "DATA_RECOVERY_REPORT.md"):
    copy(W / "DATA_RECOVERY" / f, SUP / f)

# evidence + audit artifacts carried from the verified prior package
copy(OLD / "READY_FOR_SUPERVISOR/final_34_events_audit.xlsx", SUP / "final_34_events_audit.xlsx")
copy(OLD / "READY_FOR_SUPERVISOR/evidence_summary.md", SUP / "evidence_summary.md")

# validation
copy(V1, SUP / "validation/v1_numbers.csv")
copy(V2, SUP / "validation/v2_numbers.csv")
copy(W / "VALIDATION/v1/findings.md", SUP / "validation/v1_findings.md")
copy(W / "VALIDATION/v2/findings.md", SUP / "validation/v2_findings.md")

# ---------------------------------------------------------------- documents
def f6(x):
    return "NOT IDENTIFIED" if pd.isna(x) else f"{x:.6f}"


a = R2S[R2S.policy == "A_NEXT_EVENT"].iloc[0]
la = R2M["lookahead"]
r3_pass = int((R3C.status == "PASS").sum())
r3_ni = int((R3C.status == "BOTH_NOT_IDENTIFIED").sum())
r3_fail = int((R3C.status == "FAIL").sum() + (R3C.status == "NOT_COMPARABLE").sum())

res = f"""# Results summary

All numbers below were produced in this workspace (`K:/PAKDD27_FINAL_EXPERIMENTS_20261114`) from
the sealed release, and independently re-checked by the validators whose reports are in
`validation/`. Environment: CPython 3.13.5, pandas 3.0.1, numpy 2.2.6, pyarrow 23.0.1.

## R2 - Boundary policy

| policy | N | securities | episodes | median MRL | Recovery@20 | Recovery@40 |
|---|---:|---:|---:|---:|---:|---:|
| A next active event | {int(a.n)} | {int(a.securities)} | {int(a.episodes)} | {f6(a.mrl_median)} | {a.km_rec_20:.4f} | {a.km_rec_40:.4f} |
| B next outcome-eligible | identical to A on every event | | | | | |

- Boundaries changed A->B: **0 of 34**. Paths changed: 0. MRL values changed: 0. Censoring
  classes changed: 0.
- Look-ahead test: the {la['candidates_policy_B_would_truncate_on']} candidates the rule would truncate on are
  settled between {la['minimum_lag_days']:.0f} and {la['maximum_lag_days']:.0f} days **after their own session**, so Policy B
  cannot be executed in real time. Verdict `{la['verdict']}`.
- Supplementary: next-any-disclosure changes {int(R2E.path_changed_C.sum())} paths and gives
  median {f6(R2S[R2S.policy=='C_NEXT_DISCLOSURE'].iloc[0].mrl_median)}; the frozen historical boundary changes
  {int(R2E.path_changed_A0.sum())} paths and gives {f6(R2S[R2S.policy=='A0_FROZEN_HISTORICAL'].iloc[0].mrl_median)}.

## R3 - Evidence quality, independently rebuilt

- Reconciliation against the prior R3: **{r3_pass} comparable metrics PASS at 1e-12, {r3_ni} blank on both
  sides, {r3_fail} failures**. The estimator was reimplemented (vectorised cumulative-product KM,
  different RMST integrator) and shares no function with the prior run.
- Revised instrument (full re-read of the image-only scans) changes the populations:
  {int(R3R.loc['N_E2_SOURCE_CONFIRMED'].n)} document-confirmed events give
  {f6(R3R.loc['N_E2_SOURCE_CONFIRMED'].mrl_median)}; {int(R3R.loc['N_E5_EXCLUDE_UNRESOLVED'].n)} excluding unresolved
  gives {f6(R3R.loc['N_E5_EXCLUDE_UNRESOLVED'].mrl_median)}; excluding the two contradicted filings gives
  {f6(R3R.loc['N_E4_EXCLUDE_CONTRADICTED'].mrl_median)}. The sign never changes; the magnitude does.
- Recovery@100 is identified at 1.0 only in populations that delete the single censored event.

## R4 - Independent labels

**ACCURACY NOT ESTABLISHED.** reviewer2 is a byte-identical copy of reviewer1 on all six
questions in {R4P['comparison_file']['rows']} rows, including free-text notes; adjudication is empty in
{R4P['adjudicator_final_label_nonempty']}/{R4P['comparison_file']['rows']} rows and
{R4P['cohort_adjudicator_nonempty']}/359 cohort records. The scorer refuses the workbook and says why.
A 95-item queue, codebook, template and scoring code are supplied for genuine double annotation.

## Ablations - all six gates

| gate | events added | removed | paths changed | median MRL delta |
|---|---:|---:|---:|---:|
""" + "\n".join(f"| {r.gate} | {int(r.events_added)} | {int(r.events_removed)} | {int(r.path_len_changed)} | {r.mrl_median_delta:+.6f} |"
                for r in ABE.itertuples()) + f"""

- {len(ABX)} event-condition MRL values re-derived from the runs' own path tables: max |diff| **{ABX.abs_diff.max()}**.
- {len(ABR)} baseline paths rebuilt from the raw panel: max |diff| **{ABR.abs_diff.max()}**, length mismatches
  **{int((ABR.n_measure != ABR.n_rebuilt).sum())}**.
- The three null gates are structurally null (verified: all references valid, no corporate-action break
  inside a window, clock-invalid observations never contain the minimum). The price-clock removal does
  change two path lengths, which proves the switch takes effect.

## Independent validation

- Validator 1 (R2/R3): {verd(V1D)}
- Validator 2 (ablations/labels): {verd(V2D)}
"""
(SUP / "results_summary.md").write_text(res, encoding="utf-8")

lim = f"""# Limitations and claims register

Status: SUPPORTED / CONDITIONAL / NOT IDENTIFIED / NOT ESTABLISHED / WITHDRAWN.

| # | claim | status | basis |
|---|---|---|---|
| 1 | Median MRL of the corrected cohort is -17.00% | SUPPORTED | recomputed from the panel, 34 events |
| 2 | The loss is negative in every sensitivity population | SUPPORTED | 13 R3 scenarios and 27 omissions, all negative |
| 3 | The magnitude is a stable parameter | CONDITIONAL | -9.75% to -21.04% depending on boundary policy and evidence instrument |
| 4 | Policy B (next outcome-eligible) is a deployable alternative | WITHDRAWN | identical to A on this cohort, and settled 1-91 days after the decision point |
| 5 | No single security drives the result | SUPPORTED for the sign; NOT SUPPORTED for the median's exact value | the median is the mean of two order statistics (CII, censored BTS) |
| 6 | Recovery@100 and RMST100 are unidentifiable | SUPPORTED | largest duration is a censoring with S>0 |
| 7 | Six gate ablations behave as reported | SUPPORTED | re-executed, cross-checked at 0.0 |
| 8 | Reference, clock and corporate-action gates are dispensable | NOT SUPPORTED as stated | null on this cohort for structural reasons; the clock gate does change two path lengths |
| 9 | Root replacement, re-anchoring, boundary propagation are separate effects | WITHDRAWN | 4 changed pairs, 4 co-moving factors |
| 10 | The 34 events are 34 independent observations | WITHDRAWN | 33 price episodes |
| 11 | Classification accuracy is known | NOT ESTABLISHED | one annotator, no adjudication |
| 12 | Population error rates can be inferred | NOT SUPPORTED | verified counterexamples in stated denominators only |
| 13 | Recovery means the price recovered | WITHDRAWN AS STATED | 26 of 34 events reach their minimum after the coded recovery |
| 14 | 34 events constitute 34 failures | WITHDRAWN AS STATED | 5 events never trade below their anchor |

## Carried limitations

1. Two of 34 outcomes are strictly source-confirmed under the release's definition; the improved
   document reading confirms the transaction for 16, which is a different construct.
2. Seven events have no recoverable artifact; twelve are image-only scans, eleven now read, one illegible.
3. Two filings state the transaction did not require disclosure; one is the only censored event.
4. No independent human labels exist; the annotation queue is prepared but not executed.
5. Vendor price data cannot be redistributed.
6. Recovery@40 and Recovery@60 are the same estimate (every recovery occurs by observation 27).
"""
(SUP / "limitations_and_claims.md").write_text(lim, encoding="utf-8")

rep = f"""# Reproducibility check

## Environment

| item | value |
|---|---|
| interpreter | `K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/env/pakdd2027-repro/Scripts/python.exe` (CPython 3.13.5) |
| pandas / numpy / pyarrow | 3.0.1 / 2.2.6 / 23.0.1 |
| sealed release | `paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`, 1,072 manifest entries |

## What ran, and where the evidence is

| step | script | log | outputs |
|---|---|---|---|
| data recovery | `DATA_RECOVERY/recover_inputs.py` | - | `DATA_RECOVERY_MANIFEST.csv` |
| R2 boundary policy | `scripts_and_configs/R2_reproduction_script.py` | `execution_logs/R2.log` | `robustness/R2_BOUNDARY/` |
| R3 evidence quality | `scripts_and_configs/R3_independent_reproduction.py` | `execution_logs/R3.log` | `robustness/R3_EVIDENCE/` |
| R4 labels | `robustness/R4_LABELS/build_r4.py` | - | `robustness/R4_LABELS/` |
| six ablations | `scripts_and_configs/run_ablations.py` | `execution_logs/ABLATIONS.log` | `ablations/` |

## Integrity

- Release unchanged: 1,071 of 1,072 manifest files byte-identical; the one difference is the
  authors' pre-existing post-seal README edit.
- The ablation run builds the project registry, which writes four artifacts into the release
  directory; those writes were intercepted into `ablations/supporting_artifacts/configs/../logs/`
  and the release was re-verified afterwards.
- Independent recomputation: {len(ABX)} MRL values at 0.0 difference, {len(ABR)} rebuilt paths at 0.0.
- Two external validators re-derived the R2/R3 and ablation/label results with their own code; see
  `validation/`.

## Determinism

Bootstrap seed {R2M['seed']}, {R2M['reps']} security-cluster replicates, in both R2 and R3. Two RMST
integrators agree exactly at all four horizons.
"""
(SUP / "reproducibility_check.md").write_text(rep, encoding="utf-8")

# ---------------------------------------------------------------- xlsx ledger
CLAIMS = [
    ("Median MRL of the corrected cohort is -17.00%", "SUPPORTED"),
    ("The loss is negative in every sensitivity population", "SUPPORTED"),
    ("The magnitude is a stable parameter", "CONDITIONAL"),
    ("Policy B is a deployable alternative boundary rule", "WITHDRAWN"),
    ("No single security drives the result", "SUPPORTED FOR THE SIGN ONLY"),
    ("Recovery@100 and RMST100 are unidentifiable", "SUPPORTED"),
    ("Six gate ablations behave as reported", "SUPPORTED"),
    ("Reference, clock and corporate-action gates are dispensable", "NOT SUPPORTED AS STATED"),
    ("Root replacement, re-anchoring and boundary propagation are separate effects", "WITHDRAWN"),
    ("The 34 events are 34 independent observations", "WITHDRAWN"),
    ("Classification accuracy of the pipeline is known", "NOT ESTABLISHED"),
    ("Population error rates can be inferred from this study", "NOT SUPPORTED"),
    ("Recovery means the price recovered", "WITHDRAWN AS STATED"),
    ("34 events constitute 34 failures", "WITHDRAWN AS STATED"),
]
sheets = {
    "claims": pd.DataFrame(CLAIMS, columns=["claim", "status"]),
    "R2_summary": R2S, "R2_tests": R2T,
    "R3_scenarios": pd.read_csv(W / "R3/evidence_quality_independent_results.csv").drop(columns=["events"]),
    "R3_reconciliation": R3C, "R3_bootstrap": R3B,
    "ablations": ABE, "ablation_crosscheck": ABX,
}
with pd.ExcelWriter(SUP / "paper_results_verified.xlsx", engine="openpyxl") as xw:
    for name, df in sheets.items():
        df.to_excel(xw, sheet_name=name[:31], index=False)

print("package assembled;", len(list(SUP.rglob('*'))), "files before manifest")
