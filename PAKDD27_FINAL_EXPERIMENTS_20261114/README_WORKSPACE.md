# README FIRST - PAKDD 2027 final experiments package

Prepared 2026-11-14. Workspace: `K:/PAKDD27_FINAL_EXPERIMENTS_20261114`.
Frozen release, read-only: `K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`.
Publication: `nicholas-atptit/PAKDD27-PTIT`, branch `publication/clean` (private).

## What this package is

The execution record of R2, R3, R4 and all six gate ablations, run fresh in this workspace,
independently re-implemented where the brief required it, then re-checked by two validators
working from their own code. Nothing here is a copy of an earlier worksheet: every table was
regenerated and cross-checked, and where an earlier number was wrong it was corrected and the
correction is stated.

## Headline results

| item | result |
|---|---|
| R2 boundary policy | Policy A and B are identical on all 34 events: 0 boundaries, 0 paths, 0 MRL values, 0 censoring classes change |
| R2 deployability | the 7 candidates Policy B would truncate on are settled 1-91 days **after** their own session, so B is retrospective only |
| R3 reconciliation | 99 of 99 comparable metrics reproduce the prior R3 at 1e-12; 0 failures; 5 rows are blank on both sides |
| R3 revised instrument | document-confirmed events give -13.88%, excluding unresolved gives -9.75%; sign unchanged, magnitude not |
| R4 labels | ACCURACY NOT ESTABLISHED: reviewer2 is a byte-identical copy, adjudication is empty; scorer refuses the workbook |
| Ablations | all six execute; 262 event-condition MRLs re-derived at 0.0; 34 baseline paths rebuilt at 0.0 |
| Manuscript | R7, 16 pages, no undefined references; supplementary 6 pages with S9-S10 added |

## What is in each directory

```
DATA_RECOVERY/            manifest of every input with hashes, dependency graph, recovery report
R2/                       boundary-policy run, event-level table, tests, methods, results, log
R3/                       independent evidence-quality rebuild, reconciliation, bootstrap draws
R4/                       provenance audit, validation verdict, queue, codebook, template, scorer
ABLATIONS/                six runs with per-gate configs, path tables, cross-checks, interaction note
VALIDATION/               two independent validators (v1, v2) with their own code and numbers
MANUSCRIPT/               R7 source, figures, supplementary, build artefacts
READY_FOR_SUPERVISOR/     the supervisor package (see below)
```

## The supervisor package

`READY_FOR_SUPERVISOR/` contains `README_FIRST.md` (for the supervisor), `PAPER_FINAL.pdf`,
`SUPPLEMENTARY_INFORMATION.pdf`, the claim ledger, the data-recovery documents, `robustness/`
with R1-R4, `ablations/` with the six-gate workbook and supporting artifacts, `validation/` with
the two independent reports, `scripts_and_configs/`, `execution_logs/`, a SHA-256 manifest and
`PAKDD2027_final_evidence_package.zip` built without self-inclusion.

## Two corrections made during this pass

1. **A stale prose number.** Two earlier documents reported that the "any disclosure" boundary
   policy truncated 15 paths and the frozen policy 3. Re-execution from the same per-event table
   gives 14 and 5; the per-event tables always agreed, so this was a documentation error in prose,
   not a data difference. The paper now says 14.
2. **A reconciliation that looked cleaner than it was.** The first version of the R3
   reconciliation compared mismatched column names and reported 83 rows as "not comparable".
   It now compares the correct pairs: 99 PASS, 5 blank-both, 0 failures.

Two further claims were withdrawn after the independent validators reported, and the manuscript
was corrected rather than annotated:

3. **"The reference gate is never breached"** was true only for the included cohort. The gate is
   binding at the candidate stage, rejecting three Thai candidates at 919, 990 and 925 sessions of
   reference staleness. With the corporate-action gate off, seven excluded candidates acquire a
   202-session path. The ablation note and the paper now say this.
4. **"Better evidence moves the median toward zero"** was false. The strictest Phase-1 subset sits
   further from zero (-21.04%) than the document-confirmed subset (-13.88%). The manuscript now
   states that the shift is not monotone in strictness.

## Publication incident, recorded for transparency

The first staging pass copied seven `ABLATIONS/logs/paths_*.csv` files (68,572 per-observation
price rows) into the publication tree. They were detected before committing and removed; nothing
was ever committed. `stage_publication.py` now refuses any CSV that has more than 1,000 rows and a
price column in its header, so the guard is content-based rather than a filename rule. The fresh
clone contains 0 files matching `paths_*.csv`.

Final commit: `93aab41`, branch `publication/clean`, repository verified PRIVATE.

## What is not established

- Pipeline classification accuracy: no independent labels exist (R4).
- Population error rates: no probability sample.
- Registry completeness.
- Any causal effect.

## Reproducing

Environment: CPython 3.13.5 at
`K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/env/pakdd2027-repro/Scripts/python.exe`
with pandas 3.0.1, numpy 2.2.6, pyarrow 23.0.1.

```
python -X utf8 DATA_RECOVERY/recover_inputs.py
python -X utf8 R2/reproduction_script.py
python -X utf8 R3/independent_reproduction.py
python -X utf8 R4/build_r4.py
cd "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
python -X utf8 K:/PAKDD27_FINAL_EXPERIMENTS_20261114/ABLATIONS/scripts/run_ablations.py
```

The ablation script must be launched from the release root so the project modules resolve; it
intercepts the four writes that the project's own registry builder would otherwise make inside
the frozen tree.
