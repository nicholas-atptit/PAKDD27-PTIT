"""Write the supervisor-facing README and independent-validation note, then manifest and ZIP."""
from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

import pandas as pd

W = Path(r"K:/PAKDD27_FINAL_EXPERIMENTS_20261114")
SUP = W / "READY_FOR_SUPERVISOR"

V1 = pd.read_csv(W / "VALIDATION/v1/numbers.csv")
V2 = pd.read_csv(W / "VALIDATION/v2/numbers.csv")
V1F = (W / "VALIDATION/v1/findings.md").read_text(encoding="utf-8")
V2F = (W / "VALIDATION/v2/findings.md").read_text(encoding="utf-8")
R2M = json.loads((W / "R2/run_metadata.json").read_text(encoding="utf-8"))
R4S = json.loads((W / "R4/validation_status.json").read_text(encoding="utf-8"))
R3C = pd.read_csv(W / "R3/independent_reconciliation.csv")


def verdict_counts(df):
    return df.verdict.astype(str).str.upper().value_counts().to_dict()


v1c, v2c = verdict_counts(V1), verdict_counts(V2)
n_all = len(V1) + len(V2)
n_conf = v1c.get("CONFIRMED", 0) + v2c.get("CONFIRMED", 0)
n_diff = v1c.get("DIFFERS", 0) + v2c.get("DIFFERS", 0)
n_nr = v1c.get("NOT_REPRODUCIBLE", 0) + v2c.get("NOT_REPRODUCIBLE", 0)

ival = f"""# Independent validation

Two validators were run with separate working directories and wrote their own code. Neither
imported the scripts they were checking. Their full reports are in `validation/`.

| validator | scope | verdicts |
|---|---|---|
| v1 | R2 boundary policy and R3 evidence quality, recomputed from the raw panel | {v1c} |
| v2 | ablation cross-checks and label provenance | {v2c} |

Across {n_all} checked quantities: **{n_conf} confirmed, {n_diff} differ, {n_nr} not reproducible.**

## The two disagreements, stated plainly

Both concern definitions rather than arithmetic, and both are resolved in the tables rather than
in the prose.

1. **Recovery@100 = 1.0 in six R3 scenarios is an artefact, not an estimate.** v1 is right that
   every scenario reporting an identified Recovery@100 has zero censored events, so $S(t_{{\\max}})=0$
   by construction. The manuscript already refuses to report an interval for Recovery@100; the R3
   note now states the mechanism instead of calling it "identified".
2. **"Better evidence moves the median toward zero" was wrong.** v1 is right: the strictest Phase-1
   subset sits *further* from zero ($-21.04\\%$) than the document-confirmed subset ($-13.88\\%$).
   The claim has been replaced with the accurate one - the shift is not monotone in strictness,
   because every restriction removes an event worse than the median it is removed from.

## The two not-reproducible rows

v1 could not reproduce the revised (`N_E*`) evidence labels **from the sealed release**, because
that instrument is not in the release: it is the source re-read ledger, which is shipped here as
`robustness/R3_EVIDENCE/event_evidence_ledger.csv` (SHA-256
`48df89107a4faf11ca7a809ed98c1a8e2873fce0d40f16e5530ab65d2d4dc77f`, 34 rows, 38 columns). The
membership those scenarios use is therefore traceable to a file with a hash, not to an assertion;
what remains open is only whether a reader accepts the re-read itself, which is argued in
`evidence_summary.md` and in the case notes, not proved by arithmetic.

## What v2 added

v2 found an artifact this pass had missed: `PRIORITIZED_FINAL_ADJUDICATION.xlsx`, a prepared
third-party adjudication of 147 records with six decision fields, every one of them empty, whose own
README states that no final answers have been selected. It is now in the R4 audit. v2 also
sharpened the ablation explanation: the reference gate is not inert, it rejects three Thai
candidates at 919-1015 sessions of staleness, and removing the corporate-action gate gives seven
excluded candidates a 202-session path.

## Consequence

Where a validator disagreed, the disagreement is recorded rather than smoothed: see the
per-quantity tables in `validation/v1_numbers.csv` and `validation/v2_numbers.csv`. No quantity in
the manuscript is reported as an estimate when a validator showed it to be an artefact; the two
cases above were changed, not annotated.
"""
(SUP / "independent_validation.md").write_text(ival, encoding="utf-8")

readme = f"""# README FIRST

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
"""
(SUP / "README_FIRST.md").write_text(readme, encoding="utf-8")

# ---------------------------------------------------------------- manifest + zip
manifest = SUP / "SHA256SUMS.txt"
zpath = SUP / "PAKDD2027_final_evidence_package.zip"
for stale in (manifest, zpath):
    if stale.exists():
        stale.unlink()

entries = []
for p in sorted(SUP.rglob("*")):
    if p.is_file():
        entries.append((hashlib.sha256(p.read_bytes()).hexdigest(), p.relative_to(SUP).as_posix()))
manifest.write_text("\n".join(f"{d}  {n}" for d, n in entries) + "\n", encoding="utf-8")

with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in sorted(SUP.rglob("*")):
        if p.is_file() and p != zpath:
            z.write(p, p.relative_to(SUP).as_posix())

names = zipfile.ZipFile(zpath).namelist()
print(f"manifest {len(entries)} files; zip {len(names)} entries; self-included:",
      any("final_evidence_package.zip" in n for n in names))

bad = 0
for line in manifest.read_text(encoding="utf-8").splitlines():
    d, n = line.split("  ", 1)
    if hashlib.sha256((SUP / n).read_bytes()).hexdigest() != d:
        bad += 1
print("manifest verification failures:", bad)
