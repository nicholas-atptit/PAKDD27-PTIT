# README FIRST

PAKDD 2027 final experiments package, prepared 2026-11-14.

This package contains the executed R2 boundary-policy study, an independent rebuild of R3, the
R4 label investigation, all six gate-removal ablations, two independent validations, and the
manuscript revision that reflects them.

## Start here

| order | file | why |
|---:|---|---|
| 1 | `PAPER_FINAL.pdf` | manuscript R7, 16 pages |
| 2 | `results_summary.md` | every executed result with its number |
| 3 | `independent_validation.md` | what two validators independently confirmed or disputed |
| 4 | `limitations_and_claims.md` | 14 claims with status |
| 5 | `SUPPLEMENTARY_INFORMATION.pdf` | tables S1-S10 |

## The five things that changed

1. **Policy B is not deployable.** The next-outcome-eligible boundary is identical to the
   next-event rule on this cohort, and the eligibility it depends on is settled 1-91 days after
   the decision point.
2. **The evidence instrument changes the magnitude, not the sign.** With the improved document
   reading, document-confirmed events give -13.88% and excluding unresolved gives -9.75%,
   against -17.00% for the full cohort.
3. **Recovery is not durable recovery.** 26 of 34 events reach their minimum after the coded
   recovery; the paper now says so in the definition itself.
4. **The long-horizon non-identification rests on one censored event** whose own filing states
   the transaction did not require disclosure.
5. **Classification accuracy remains unestablished.** The apparent second annotator is a
   byte-identical copy and no adjudication exists; a 95-item queue and a scorer that refuses
   invalid input are supplied.

## Contents

```
README_FIRST.md                  this file
PAPER_FINAL.pdf                  manuscript R7
SUPPLEMENTARY_INFORMATION.pdf    S1-S10
results_summary.md               executed results
reproducibility_check.md         environment, run map, integrity
limitations_and_claims.md        claim register
paper_results_verified.xlsx      claim ledger + R2/R3/ablation sheets
final_34_events_audit.xlsx       34-event audit workbook
evidence_summary.md              source-evidence reconciliation
DATA_RECOVERY_MANIFEST.csv       every input with hash and grain
INPUT_DEPENDENCY_GRAPH.md        provenance chain
DATA_RECOVERY_REPORT.md          what was recovered, what was not
robustness/R1_LOSO/              leave-one-security-out (carried, verified earlier)
robustness/R2_BOUNDARY/          event-level table, summary, tests, look-ahead, methods, results
robustness/R3_EVIDENCE/          independent rebuild, reconciliation, bootstrap draws
robustness/R4_LABELS/            provenance audit, verdict, queue, codebook, template, scorer
ablations/                       all_six_gate_results.xlsx, interaction note, cross-checks, configs
validation/                      the two independent reports and their number tables
tables_and_figures/              manuscript source and figure files
scripts_and_configs/             every script that produced a number
execution_logs/                  run logs
independent_validation.md        validator synthesis
SHA256SUMS.txt                   manifest of this package
PAKDD2027_final_evidence_package.zip
```

## What is NOT established

- Classification accuracy (no independent labels).
- Population error rates (no probability sample).
- Registry completeness.
- Any causal effect.

## Reproduce

CPython 3.13.5 with pandas 3.0.1, numpy 2.2.6, pyarrow 23.0.1. Run `scripts_and_configs/` in the
order given in `reproducibility_check.md`. The ablation script must start from the release root;
it intercepts the four writes the project's registry builder would otherwise make inside the
frozen tree.
