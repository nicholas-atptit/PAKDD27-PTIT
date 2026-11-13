# PAKDD 2027 — Event-Data Validity Audit of a Four-Market ASEAN Primary-Shock Registry

**Repository:** `nicholas-atptit/PAKDD27-PTIT` (private)
**Paper:** *When Financial Event Data Fail* — formatted for PAKDD/LNCS. **This manuscript is not
intended for submission to the PAKDD conference**; the format is used for typesetting only.
**Manuscript status:** unpublished, under internal audit. Do not redistribute.

---

## What this project is

An event study needs a registry that turns heterogeneous corporate disclosures into dated
events. This project audits one such registry for four ASEAN markets (Indonesia, Malaysia,
Thailand, Vietnam; January 2024 – June 2026) and traces construction errors to the outcomes
they distort.

The empirical contribution is a set of **reproducible failure mechanisms and controls — not
validated population error rates.** That distinction is load-bearing and is stated in the paper.

Reported cohort:

| Quantity | Value |
|---|---:|
| Historical (B0) outcomes | 57 events / 33 securities |
| B0 canonical disclosures | 107 |
| Final candidate events | 46 |
| Final cohort | **34 outcome records / 27 securities / 4 markets** |
| Distinct price-path episodes | **33** |
| Source-linked matched pairs | 18 pairs / 14 securities |
| Median maximum reference-relative loss (MRL) | **−16.9953 %** (from −14.7436 % in B0) |
| Strictly source-confirmed outcomes | **2 of 34** |

---

## Repository layout

```
src/                     research code (drop-in for the release's scripts/ tree)
  ingestion/             source acquisition, document views, evidence assembly
  canonicalization/      price-clock and corporate-action normalisation
  event_registry/        registry construction and chronology
  eligibility/           primary-shock policy, focal entity, instrument, lexicon
  outcome_construction/  MRL, censoring, price QC
  statistical_analysis/  estimands, KM/RMST, sensitivity, figures
  validation/            reproduction, repeatability, preservation, sealing
configs/                 historical pipeline configuration (verbatim) + policy documents
data/
  processed/             derived analytical tables (event-level, matched, sensitivity)
  final_cohort/          cohort event metadata
  metadata/              human review workbook, registry manifests
results/                 derived results, figures, B0 and final outputs
evidence/
  source_manifest/       document and input manifests (hashes, URLs) — NO document bytes
  provenance/            provenance and preservation records
environments/            pinned environment manifest
tests/                   shipped test suite
scripts/                 operational and audit scripts
manuscript/              final paper.tex/pdf + references
audit/                   phase1 / phase2 / phase3 / independent_review evidence
READY_FOR_SUPERVISOR/    self-contained supervisor delivery folder
archival/                original release manifests and seal records
docs/                    release documentation and author handoff notes
```

`src/` sits exactly one level below the repository root, which is where the release's
`scripts/` directory sat. `common.py` resolves `ROOT = Path(__file__).resolve().parents[1]`,
so **no import or relative-path semantics change**. This is deliberate: renaming or
re-nesting the code would have broken reproducibility.

---

## Quick start

```bash
git clone https://github.com/nicholas-atptit/PAKDD27-PTIT.git
cd PAKDD27-PTIT
python -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r environments/requirements-repo.txt
python -m pytest tests/ -q
```

Full details, including **what cannot be run without the licensed price series**, are in
[`REPRODUCIBILITY.md`](REPRODUCIBILITY.md). Read that before attempting a pipeline run.

---

## Data availability — read this before filing an issue

This repository deliberately **does not contain**:

1. **The licensed market price series.** Row-level exchange prices (297,736 security-days)
   for HOSE, IDX, SET and Bursa are governed by the exchanges' market-data terms and cannot be
   redistributed here. Three derived price files are also withheld for the same reason.
2. **Third-party disclosure documents.** 314 files of issuer/exchange filings, captured pages
   and their extracted text. They are publicly accessible but are not licensed to us for
   republication.

Both are recorded with SHA-256 hashes, original URLs and retrieval instructions in
[`DATA_AVAILABILITY.md`](DATA_AVAILABILITY.md) and in `evidence/source_manifest/`.

Everything needed to **reconstruct the analysis logic, the cohort definition, the policy
rules and the reported statistics** is present.

---

## Scientific status — stated plainly

This repository is honest about what it does not establish.

- **2 of 34 outcomes are strictly source-confirmed.** The other 32 are retained under a
  versioned comparability policy; 21 carry `UNRESOLVED` underlying-event validity in the
  registry itself.
- **No human-labelled validation set exists.** Classification accuracy is
  **NOT ESTABLISHED**. Do not read the failure-mode counts as precision or recall.
- **34 event records correspond to 33 price-path episodes.** Two TPIPL judgments share one
  bitwise-identical 82-observation path.
- **The mechanism taxonomy has two independent channels, not three.** `reference_price` is by
  construction the prior session's close (verified on 418/418 event arms), so "re-anchoring"
  is the timing decision expressed in the level.
- **Two of four controlled contrasts are not identified** as unique decompositions
  (SAB and INTP are order-dependent); only MAPI is order-independent.
- **Recovery@100 and RMST100 are NOT IDENTIFIED** in the final cohort (last duration is a
  censoring with Ŝ(60) = 0.0294 > 0).

The full register of 24 issues with evidence is in
`audit/independent_review/final_scientific_issue_register.md`, and the supervisor-facing
summary is `READY_FOR_SUPERVISOR/README_FIRST.md`.

---

## Citation

See [`CITATION.cff`](CITATION.cff). **This work is unpublished.** Please cite the repository,
not a venue, until a publication record exists.

---

## Licence

Code: MIT (see [`LICENSE`](LICENSE)). Data and third-party documents: see
[`DATA_AVAILABILITY.md`](DATA_AVAILABILITY.md) — the MIT licence does **not** extend to
licensed market data or to third-party filings, which are not distributed here.
