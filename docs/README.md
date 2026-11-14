# Documentation

This directory holds the reader-facing documentation for the repository. It is deliberately
narrow: it explains **what the study did and what the numbers mean**, and links to the existing
authoritative records rather than restating them. Where a statement here and a statement in the
manuscript differ, the manuscript wins; where one here and one in a verification record differ,
the record wins.

| Page | Read it for | Primary source |
|---|---|---|
| [methodology.md](methodology.md) | effective sessions, anchors, estimands, identification, the five record axes, the six gates | manuscript Sections 3–5 (`manuscript/source/main.tex`) |
| [results.md](results.md) | failure mechanisms, cohort contrasts, paired and common-support estimands, ablations, sensitivity | manuscript Sections 6–8; `results/` |
| [limitations.md](limitations.md) | the stated limitations and what each one blocks | manuscript Section 9 |
| [path-migration.md](path-migration.md) | where the historical packages moved to, and which records were left untouched | `git diff -M` against `c254ec0` |
| [assets/](assets/) | the landing-page figures, as SVG with accessible titles and descriptions | original, drawn for this repository |

Documents that stay at the repository root because they are cited elsewhere:

- [`../REPRODUCIBILITY.md`](../REPRODUCIBILITY.md) — environment pins, the Linux porting record,
  verification semantics, exit codes, determinism, measured resources.
- [`../DATA_AVAILABILITY.md`](../DATA_AVAILABILITY.md) — what is included, what is withheld, its
  SHA-256, and how a party with rights supplies it.
- [`../SOURCE_PROVENANCE.md`](../SOURCE_PROVENANCE.md) — where the tree came from and what was
  reclassified on publication.
- [`../results/README.md`](../results/README.md) — which artefacts are published reference outputs
  and which are regenerated.

## Conventions used on these pages

- A number is written at the precision at which it is meaningful. Records hold four decimals;
  where the manuscript warns that a value is fixed by two order statistics, the prose quotes it to
  two decimals and the table shows the record value.
- `NOT_IDENTIFIED` and `NOT_ESTABLISHED` are **statuses, not zeros**. `NOT_IDENTIFIED` means the
  estimand is not identified by the data and no value is carried. `NOT_ESTABLISHED` means no
  admissible data exist for the question; the estimand carries no value, though the two R4 counts
  recorded beside it (1 annotator, 95 queue items) do reproduce exactly.
- Reproduction outcomes (determinism, tolerance agreement) are reported separately from
  scientific outcomes (estimates, identification, evidence quality). A reproduction PASS is not
  evidence that a scientific claim is correct.

## Figures

The four figures are original SVG, written for this repository, and carry `<title>` and
`<desc>` elements so they remain usable with a screen reader.

| File | Shows |
|---|---|
| [assets/research-title.svg](assets/research-title.svg) | typographic wordmark: the manuscript title and scope, with an abstract record-tick motif |
| [assets/methodology-overview.svg](assets/methodology-overview.svg) | the six-stage workflow, from captured disclosures to identified estimands |
| [assets/cohort-flow.svg](assets/cohort-flow.svg) | what survives the audit: 25,657 → 107 → 57 → 46 → 34 |
| [assets/verification-ledger.svg](assets/verification-ledger.svg) | the reproduction ledger: 136 quantities and 58 artefacts by status |

They contain no result that is not also in the manuscript, `reproducibility/verification_report.json`
or `reproducibility/artefact_content_diff.json`.
