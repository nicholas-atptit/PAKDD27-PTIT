# Compile instructions

Source of `PAKDD2027_LAB_FINAL_BLIND.pdf` (internal laboratory competition manuscript, double-blind).

## Requirements

- A TeX distribution (TeX Live or MiKTeX) with `pdflatex`, `bibtex` and `latexmk`.
- Springer's official LNCS class `llncs.cls` (version 2.26 was used). The class file is **not** included
  here because it carries no redistribution licence statement. Install the `llncs` package from your TeX
  distribution or download it from Springer's LNCS author guidelines page.
- Packages: `lmodern`, `microtype`, `amsmath`, `amssymb`, `booktabs`, `tabularx`, `hyperref`, `graphicx`.
- `splncs04.bst` is included (LaTeX Project Public License, see its header).

## Build

```
latexmk -pdf main.tex
```

or manually: `pdflatex main && bibtex main && pdflatex main && pdflatex main`.

Expected result: 12 pages, abstract of 194 words.

## Contents

- `main.tex` -- manuscript source.
- `references.bib` -- 25 entries. Each entry was generated from a retrieved Crossref, OpenAlex, arXiv or
  ACL Anthology record.
- `splncs04.bst` -- Springer LNCS bibliography style (LPPL).
- `figures/fig_matched.{pdf,png}`, `figures/fig_km.{pdf,png}` -- the two figures used. They are
  re-rendered at LNCS text width from the sealed release's own data files:
  `figures/figure4_matched_impact_data.csv`, `COMMON_SUPPORT_ANALYSIS.csv` and `outputs/FINAL_KM_CURVES.csv`.
- `scripts/make_figures.py` -- regenerates both figures from the sealed release; no new computation.
  Usage: `python make_figures.py <release_dir> figures`.
- `verification/reconcile.py` and `verification/RECONCILIATION.csv` -- recompute every reported number
  from the sealed release and check that it appears in `main.tex` (69/69 checks pass).
- `verification/citation_ledger.py` and `verification/CITATION_CLAIM_LEDGER.csv` -- the
  citation-to-claim ledger (40 citation instances, 25 keys).

The empirical release (`PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`) is not redistributed here. It
contains provider price data and third-party documents.
