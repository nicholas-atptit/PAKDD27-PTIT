# README FIRST — PAKDD 2027 robustness and re-audit package

Prepared 13 November 2026. Working root: `K:/PAKDD27_ROBUSTNESS_20261113`.
Frozen release audited read-only: `K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`.

## What this package is

A complete, executed robustness and verification pass over the 34-event PAKDD 2027 cohort, as
requested by the new supervisor checklist. Every number was produced by the scripts in
`scripts/` from the shipped panel and the shipped cohort, and was then attacked by an independent
statistical reviewer working from its own implementation. Nothing is transcribed from an earlier
workbook, and no experiment is reported as executed unless its log exists.

The frozen release was never modified in substance: 1,071 of 1,072 manifest files remain
byte-identical and the one difference is the authors' pre-existing post-seal README edit. See
`release_integrity_note.md`, which also records one accidental write and its exact repair.

## Headline results

| item | result | where |
|---|---|---|
| Baseline reproduction | 31/31 non-vacuous metrics to 1e-12; 34/34 paths rebuilt, max ‖ΔMRL‖ 1.2e-16 | `logs/baseline_reproduction_check.csv` |
| Leave-one-security-out | all 27 scenarios; 5 distinct medians, none crossing zero | `robustness/loso_security_results.csv` |
| BTS / SAB exclusion | −13.80% / −16.39% / −10.00% (both) | `robustness/loso_BTS_SAB_comparison.csv` |
| Boundary policies | A ≡ B (0/34 changed); A0 N=32, −9.75%; C N=33, −9.50% | `robustness/boundary_policy_comparison.xlsx` |
| Evidence quality | median MRL −10.00% to −21.04%; sign always negative | `robustness/evidence_quality_sensitivity.xlsx` |
| Six gate ablations | 6/6 re-executed; archive reconciled field by field | `ablations/all_six_gate_results.xlsx` |
| Independent labels | NOT ESTABLISHED — the "second reviewer" is a byte-identical copy | `robustness/independent_label_validation.md` |
| Adversarial review | 64 quantities checked, 0 not reproducible, 11 objections upheld | `independent_review/adversarial_review.md` |
| Manuscript | R6, 16 pp, no undefined references | `PAPER_FINAL.pdf` |

## What changed in the scientific claims

Six claims are weakened or corrected, and the manuscript has been amended rather than left
inconsistent. Full ledger with statuses: `limitations_and_claims.md` and the claim sheet of
`paper_results_verified.xlsx`.

1. **The 17.00% median loss is a defensible measurement, not a stable parameter.** The historical
   boundary policy and the exclusion of source-artifact-missing events each attenuate it by about
   7 pp. Status: CONDITIONAL.
2. **With 34 events the median is the mean of two adjacent order statistics** — CII (−17.60%) and
   the censored BTS event (−16.39%). The leave-one-security-out range is an n-parity artefact, not
   evidence of stability; only the sign is robust. Status: WITHDRAWN AS STATED.
3. **Recovery is not durable recovery.** In 26 of 34 events the running minimum falls *after* the
   coded recovery and 18 are coded recovered at observation 1. Status: WITHDRAWN AS STATED; the
   definition is now stated explicitly in the paper.
4. **The long-horizon non-identification belongs to one security, not to the design.** Removing
   BTS alone makes Recovery@100 identified at 1.000, and the Recovery@100 bootstrap interval is
   degenerate (all 695 identifying draws equal 1.0). Status: REVISED.
5. **A second source contradiction exists.** BTS 2026-02-27 states in its own text that the
   transaction "does not fall under the disclosure requirement… Material Transactions". It is the
   cohort's only censored event, so the survival tail rests on contested evidence. Status: REVISED.
6. **The four changed matched pairs do not identify four separate mechanisms**, and boundary policy
   A0 does not independently corroborate the boundary ablation — they are the same experiment.
   Status: WITHDRAWN.

Nothing reverses the direction of the principal result: the maximum reference-relative loss is
negative in every sensitivity population and every leave-one-security-out scenario, and 29 of 34
events have a negative maximum loss (five never trade below their anchor).

## What is not established

- Classification accuracy, precision and recall of the pipeline. No independent labels exist.
- Population error rates for ASEAN disclosures.
- Registry completeness.
- Any causal effect.

These are recorded with their evidence in `limitations_and_claims.md` and in the claim ledger of
`paper_results_verified.xlsx`.

## File map

```
README_FIRST.md                  this file
PAPER_FINAL.pdf                  manuscript R6, 16 pages
SUPPLEMENTARY_INFORMATION.pdf    8 tables, 6 pages
results_summary.md               every executed result with its number
reproducibility_check.md         environment, re-execution map, determinism
limitations_and_claims.md        23 claims with status and basis
paper_results_verified.xlsx      claim ledger + 9 evidence sheets
final_34_events_audit.xlsx       34-event workbook, 5 sheets
evidence_summary.md              source-evidence reconciliation
events_requiring_manual_review.md 24 items in P1-P4 tiers
event_error_propagation.csv      per-event gate to outcome chain
case_study_analysis.md           BTS, SAB, MAPI, INTP with separability analysis
data_inventory.csv               47 datasets with hashes and privileges
data_lineage.md                  provenance DAG, grains, five axes, six gates
raw_input_completeness.md        all 19 required inputs, EXISTS/PARTIAL/MISSING
robustness/                      R1-R4 outputs, figures, human annotation queue
ablations/                       six gate runs, reconciliation, interactions
tables_and_figures/              manuscript tables and figure sources
scripts_and_configs/             every script and config used
logs/                            execution logs and intermediate checks
independent_review/              the adversarial reviewer's report and numbers
source_audit_evidence_audit.md   full source audit
source_audit_event_evidence_ledger.csv  34 x 38 evidence ledger
release_integrity_note.md        what was touched in the release and how it was repaired
```

## How to reproduce

Environment: CPython 3.13.5 at
`K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/env/pakdd2027-repro/Scripts/python.exe`
with pandas 3.0.1, numpy 2.2.6, pyarrow 23.0.1 — the release's own declared pins.

```
cd "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
export PYTHONDONTWRITEBYTECODE=1
python -X utf8 K:/PAKDD27_ROBUSTNESS_20261113/scripts/01_verify_baseline.py
python -X utf8 K:/PAKDD27_ROBUSTNESS_20261113/scripts/02_R1_loso.py       # ~3 min
python -X utf8 K:/PAKDD27_ROBUSTNESS_20261113/scripts/03_R2_boundary.py
python -X utf8 K:/PAKDD27_ROBUSTNESS_20261113/scripts/04_R3_evidence.py
python -X utf8 K:/PAKDD27_ROBUSTNESS_20261113/scripts/05_ablations.py     # ~12 s
python -X utf8 K:/PAKDD27_ROBUSTNESS_20261113/scripts/06_R4_labels.py
```

Run `01` first: it is the gate. If the 33 published metrics do not reproduce, no downstream
contrast is interpretable.

## Outstanding issues

See `events_requiring_manual_review.md` for the event-level list and
`limitations_and_claims.md` for the claim-level list. The three that block stronger claims are:

1. Two of 34 outcomes are strictly source-confirmed and seven have no recoverable document.
2. No independent human annotation exists; a 95-item queue is ready in
   `robustness/human_annotation_queue.csv`.
3. The licensed price panel cannot be redistributed, so the package ships code, cohort and
   derived results only.
