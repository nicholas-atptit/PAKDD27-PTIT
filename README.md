# PAKDD 2027 — Event-Data Validity Audit of a Four-Market ASEAN Primary-Shock Registry

**Repository:** `nicholas-atptit/PAKDD27-PTIT` (private)
**Paper:** *When Financial Event Data Fail* — typeset for PAKDD/LNCS. **This manuscript is not
intended for submission to the PAKDD conference**; the format is used for typesetting only.
**Manuscript status:** unpublished, under internal audit. Do not redistribute.

---

## What this repository is

An event study needs a registry that turns heterogeneous corporate disclosures into dated
events. This project audits one such registry across four ASEAN markets (Indonesia, Malaysia,
Thailand, Vietnam; January 2024 – June 2026) and traces construction errors to the outcomes
they distort.

The empirical contribution is a set of **reproducible failure mechanisms and controls — not
validated population error rates.** That distinction is load-bearing and is stated in the paper.

### Reconciled cohort figures

| Quantity | Value |
|---|---:|
| Historical (B0) canonical disclosures | 107 |
| B0 outcome events | 57 |
| B0 securities | 33 |
| Final candidate events | 46 |
| Final outcome records | **34** |
| Final securities | **27** |
| Distinct price-path episodes | **33** |
| Source-linked matched pairs | 18 |
| Matched securities | 14 |
| Strictly source-confirmed outcomes | **2 of 34** |
| Median maximum reference-relative loss (MRL) | **−16.9953 %** |

The 46 candidates sit on **34 securities**, which is not the 27 of the main cohort; the
34-record cohort is a 34-of-46 subset. 34 event records correspond to **33 price episodes**
because two TPIPL judgments share one bitwise-identical path.

Verify all of these yourself:

```bash
python audit/independent_review/scripts/verify_phase5_gate.py .     # 17/17 targets
```

---

## Repository layout

The PAKDD corpus is preserved at its **original relative paths**, because the pipeline code
addresses sibling paths by name and a reorganisation breaks it. Six release generations plus
two audit workspaces are included verbatim:

```
paper_outputs/
  PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/         sealed release: pipeline, config, cohort
  PAKDD2027_HUMAN_LABEL_INTEGRATION_20261102T094734/  human-label integration experiments
  PAKDD2027_SOURCE_ONTOLOGY_RECONCILIATION_20261102T120436/
  PAKDD2027_DATA_VALIDITY_EXPERIMENTS_20261101T104910/
  PAKDD2027_ACTIVE_REMEDIATION_20261102T062437Z/      active remediation campaign
  PAKDD2027_FINAL_EDITORIAL_REVIEW_20261101T034752/   editorial review, grammar-corrected PDFs
  asean_event_recovery_v6_full_coverage/              price panel + canonical registries
  asean_event_recovery_v7_census_closure/
  asean_event_recovery_v8_final_evidence/
  asean_event_recovery_v9_integrity_recovery/
  paper2_primary_shock_recovery_a31/ a32/             primary-shock registry generations
  paper2_primary_shock_recovery/ paper2_final_submission/
  paper2_zero_known_defect_preoutcome/ paper2_primary_shock_recovery_manuscript/
  asean_event_registry_v3_authoritative_pit/
  asean_event_recovery_v4_end_to_end/ v5_vietnam_mandatory/
PAKDD2027_AUDIT_20261112/                             phase 1–4 audit workspaces
PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/           independent adversarial audit + R4 manuscript
repository_audit/INVENTORY.csv                        PAKDD rows only (filtered from 143,612)
scripts/pakdd_paths.py                                path-resolution layer for absolute refs
READY_FOR_SUPERVISOR/                                 self-contained delivery package
audit/publication/                                    source manifest + exclusion register
```

Each release directory keeps its own `scripts/`, `config/`, `tests/`, `inputs/`, `outputs/`,
`figures/`, `logs/`, `evidence/` and `manuscript/` as shipped. That is deliberate: these are
frozen historical generations, and their internal relative paths are what make them runnable.

---

## Quick start

```bash
git clone https://github.com/nicholas-atptit/PAKDD27-PTIT.git
cd PAKDD27-PTIT
python3.13 -m venv .venv && . .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/environments/requirements-repo.txt
```

Then read [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) **before** attempting a pipeline run — it
states exactly which steps work from a clone and which need licensed data.

---

## Data availability — read this before filing an issue

Deliberately **not** in this repository:

1. **Licensed market price series** — row-level exchange prices (297,736 security-days) for
   HOSE, IDX, SET and Bursa, plus three derived price files. Governed by the exchanges'
   market-data terms; not redistributable.
2. **Third-party disclosure documents** — 314 files of issuer/exchange filings, captured
   pages, their extracted text and page renders. Publicly accessible but not licensed to us
   for republication.

Both are recorded with SHA-256, original URLs and retrieval instructions in
[`DATA_AVAILABILITY.md`](DATA_AVAILABILITY.md) and
`audit/publication/EXCLUSION_REGISTER.csv` (8,576 rows, each with category, bytes, hash,
reason and access route).

Everything needed to **reconstruct the analysis logic, the cohort definition, the policy rules
and every reported statistic** is present.

---

## Scientific status — stated plainly

- **2 of 34 outcomes are strictly source-confirmed.** The other 32 are retained under a
  versioned comparability policy; 21 of 34 carry `UNRESOLVED` underlying-event validity
  (203 of 359 registry rows).
- **No human-labelled validation set exists.** `human_adjudicator_final_label` is blank in all
  359 registry rows. Classification accuracy is **NOT ESTABLISHED**; do not read the
  failure-mode counts as precision or recall.
- **34 event records, 33 price episodes.** Two TPIPL judgments share one identical path.
- **The mechanism taxonomy has two independent channels, not three.** `reference_price` is by
  construction the prior session's close (verified 418/418 event arms, max deviation 2.8e-14),
  so "re-anchoring" is the timing decision expressed in the level.
- **Two of four controlled contrasts are not identified** as unique decompositions (SAB and
  INTP are order-dependent; SAB spans 0.29 pp); only MAPI is order-independent.
- **Recovery@100 and RMST100 are NOT IDENTIFIED** in the final cohort (last duration is a
  censoring with Ŝ(60) = 0.0294 > 0).

The full 24-issue register is
`PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/docs/final_scientific_issue_register.md`.

---

## Citation

See [`CITATION.cff`](CITATION.cff). **This work is unpublished.** Cite the repository, not a
venue, until a publication record exists.

---

## Licence

Code: MIT (see [`LICENSE`](LICENSE)). Data and third-party documents: see
[`DATA_AVAILABILITY.md`](DATA_AVAILABILITY.md). The MIT licence does **not** extend to licensed
market data or to third-party filings, which are not distributed here.
