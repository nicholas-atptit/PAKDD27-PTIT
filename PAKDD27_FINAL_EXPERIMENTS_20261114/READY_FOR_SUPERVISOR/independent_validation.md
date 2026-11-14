# Independent validation

Two validators were run with separate working directories and wrote their own code. Neither
imported the scripts they were checking. Their full reports are in `validation/`.

| validator | scope | verdicts |
|---|---|---|
| v1 | R2 boundary policy and R3 evidence quality, recomputed from the raw panel | {'CONFIRMED': 56, 'DIFFERS': 2, 'NOT_REPRODUCIBLE': 2} |
| v2 | ablation cross-checks and label provenance | {'CONFIRMED': 56} |

Across 116 checked quantities: **112 confirmed, 2 differ, 2 not reproducible.**

## The two disagreements, stated plainly

Both concern definitions rather than arithmetic, and both are resolved in the tables rather than
in the prose.

1. **Recovery@100 = 1.0 in six R3 scenarios is an artefact, not an estimate.** v1 is right that
   every scenario reporting an identified Recovery@100 has zero censored events, so $S(t_{\max})=0$
   by construction. The manuscript already refuses to report an interval for Recovery@100; the R3
   note now states the mechanism instead of calling it "identified".
2. **"Better evidence moves the median toward zero" was wrong.** v1 is right: the strictest Phase-1
   subset sits *further* from zero ($-21.04\%$) than the document-confirmed subset ($-13.88\%$).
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
