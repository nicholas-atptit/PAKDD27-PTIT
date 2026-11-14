# Data availability, licensing and access limitations

This repository contains the **research code, configuration, policy rules, cohort definitions
and derived analytical results**. It does **not** contain two classes of input, for legal
reasons, not for convenience. This document records exactly what is withheld, why, its
SHA-256, and how a party with the appropriate rights can obtain it.

---

## 1. What IS included

| Class | Location | Note |
|---|---|---|
| Pipeline source code | `src/` | Complete, verbatim from the sealed release |
| Historical configuration | `config/` | Verbatim; absolute paths preserved as provenance |
| Policy definitions | `configs/policy/` | `PRIMARY_SHOCK_SEMANTIC_POLICY_V7` |
| Event registry and cohort metadata | `data/final_cohort/`, `data/processed/` | Event identity, labels, dates, classification axes |
| Derived analytical results | `results/` | MRL, KM/RMST, ablations, matched pairs, sensitivity |
| Document manifests (hashes + URLs) | `evidence/source_manifest/` | Provenance without document bytes |
| Human review workbook | `inputs/label.xlsx` | `reviewer1`/`reviewer2`/`adjudicator` columns; **no personal identifiers**; `adjudicator_final_label` is empty, which is the H4 `NOT_ESTABLISHED` evidence |
| Environment manifest | `reproducibility/environments/` | Exact pins |
| Test suite | `tests/` | 3 shipped test modules |
| Audit evidence | `archive/publication-audit/` | Phases 1–4, independent adversarial review |
| Manuscript | `manuscript/` | Final corrected `.tex` + `.pdf` + `manuscript/references.bib` |

---

## 2. What is WITHHELD — licensed market data

Redistribution of these files is governed by the market-data terms of the Ho Chi Minh Stock
Exchange (HOSE), Indonesia Stock Exchange (IDX), Stock Exchange of Thailand (SET) and Bursa
Malaysia. Publishing them from a public repository would breach those terms. They are
therefore **not** in this repository.

| File (in the sealed release) | Bytes | SHA-256 | Why withheld |
|---|---:|---|---|
| `E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet` | 14,398,748 | `841c5d7331b26d658f136b950a571e2139129e2ce882a855b9935deb45be9a93` | Row-level prices for **297,736 security-days** (open/high/low/close, corporate-action factors). This is the licensed series itself. |
| `outputs/E4_PRICE_PATH_OBSERVATIONS.parquet` | 313,059 | `89c72aeae5f767735ebc8c69b7c58edcde2121dbde4cd01fa4cfc62aeb837c15` | Per-observation adjusted closes for 1,123 event×condition windows; derived from the licensed series. |
| `outputs/B0_RECONSTRUCTED_PATHS.parquet` | 62,943 | `6ce4f17aa12375cccf4d7a2f740e9ef2f7ddec3efbe8a5924ceacacbae8edc3d` | Per-observation closes for the 57 B0 windows; same constraint. |

Full-precision hashes are in `evidence/source_manifest/ANALYSIS_INPUT_CHECKSUMS.csv`
(entry `price_panel`) and in `EXCLUSION_REGISTER` shipped with the audit records.

**How to obtain with rights.** The analysis uses
`FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet`, whose SHA-256 is
`f357219c8483e2564f52c75c70d2dd6333b0a8550d217857e420227293c93848` (14,249,923 bytes).
It is built from exchange end-of-day feeds licensed to the authors. A party holding equivalent
HOSE/IDX/SET/Bursa entitlements can rebuild it with `scripts/acquire_public_sources.py`
and the configuration in `config/`; the panel schema is documented in
`REPRODUCIBILITY.md`.

---

## 3. What is WITHHELD — third-party disclosure documents

314 files: issuer and exchange filings (PDF/HTML), their extracted text, and rendered page
images. These are **publicly accessible** but that does **not** mean they are licensed for
republication — copyright in a filing remains with the issuer or exchange.

| Group | Files | Bytes | Example |
|---|---:|---:|---|
| `evidence/documents/` | 115 | 149 MB | Exchange filings, hash-named |
| `evidence/acquisition/` | — | — | Captured issuer/exchange pages |
| `evidence/text/` | 115 | — | Extracted text of the above |
| `evidence/pages/` | 19 | — | Rendered contact sheets |

**What is shipped instead.** `evidence/source_manifest/DOCUMENT_MANIFEST.csv` records, for
every document, its identifier, SHA-256 and (where known) original URL. That is sufficient for
a reviewer to fetch the same document from the exchange and verify the hash matches, without
this repository redistributing it.

**How to obtain.** Most cohort documents are still retrievable from the original exchange
endpoints recorded in the manifest. Verified retrieval patterns established during this audit:

- **HOSE (Vietnam):** `https://staticfile.hsx.vn/Uploads/News/<id>/<filename>.PDF` returns the
  original bytes with HTTP 200. The HOSE JSON APIs (`api.hsx.vn`) are dead (404).
- **IDX (Indonesia):** `https://www.idx.co.id/primary/ListedCompany/GetAnnouncement?kodeEmiten=<TICKER>&emitenType=s&indexFrom=0&pageSize=200`
  works and yields announcement metadata plus attachment URLs.
- **SET (Thailand):** HTML `newsdetails?id=…&symbol=…` pages are fetchable; attachments live at
  `https://weblink.set.or.th/dat/news/…`. SET's JSON search APIs return 403.
- **trisrating.com** returns 403 to direct fetch; use the issuer's IR mirror of the same report.

Three cohort documents were confirmed byte-identical between the live exchange URL and the
hash the release declared, which validates this retrieval route.

---

## 4. What is WITHHELD — build artefacts and duplicates

| Class | Files | Bytes | Reason |
|---|---:|---:|---|
| `legacy_validation/` | 458 | 131.5 MB | Byte-identical duplicate of `evidence/`, `inputs/` and `outputs/`, kept by the release only for its own self-check. Adds no information. |
| `vendor/` | 74 | 8.1 MB | Vendored `pdfium.dll` wheel. Reinstalled from the pinned environment instead. |
| `__pycache__`, logs, caches | — | — | Not source. |

The full machine-readable register is
`archive/publication-audit/independent_review/records/EXCLUSION_REGISTER.csv`, one row per excluded file with
size, SHA-256 where ≤5 MB, and a category.

---

## 5. Summary of the accounting

Derived from the audit workspace's `mirror_report.json`, which is produced by the same single decision
that built this repository. The invariant is asserted in code, not by hand:

```
221 included + 853 registered-as-not-included = 1074 = 1074 sealed-release files
```

| | Files | Size |
|---|---:|---:|
| **Included in repository** (from the release) | 221 | 18.6 MB |
| Third-party documents and their derived text/images/captures (withheld) | 314 | 143.3 MB |
| Licensed price series and its derived paths (withheld) | 3 | 14.8 MB |
| Duplicate validation tree (dropped, twin retained) | 457 | 131.5 MB |
| Vendored binaries (dropped, reinstalled from pins) | 74 | 8.1 MB |
| Build artefacts (dropped) | 1 | 0.0 MB |
| Re-homed, still included (archival/, environments/, docs/) | 4 | 0.17 MB |
| **Release total** | **1074** | **316.3 MB** |

The register's `RELOCATED_NOT_EXCLUDED` rows are files that *are* present, at a different
path. They are listed so the arithmetic closes without a remainder. Every excluded path is
listed individually with category, publication status, bytes, SHA-256 and an access route;
zero rows are UNCLASSIFIED.

---

## 6. If you are a reviewer and need the withheld data

Contact the corresponding author. Access can be granted under a data-use agreement
consistent with the exchanges' terms, or the analysis can be re-run against the reviewer's own
licensed panel using the code in `scripts/`. The reported statistics can be checked without any
price data at all from `results/` and `data/processed/`, which is what the supervisor package
is designed for.

---

## 7. The MODE B restricted-input bundle (Docker workflow)

Sections 1–6 describe what the repository ships and withholds. This section describes the
**complement**: the exact set of files a researcher with authorised access must supply to
run full empirical reproduction inside the container. It is a contract, not a suggestion;
`research validate` checks it before anything is executed.

### 7.1 Where it goes

```text
PAKDD27-PTIT/
  local-data/                      <- git-ignored, bind-mounted READ-ONLY at /research/data/restricted
    BUNDLE.json                    <- manifest: every file, size and SHA-256
    release/                       <- frozen analysis workspace (data, config, evidence, inputs)
    repository/paper_outputs/      <- five upstream release directories
    historical/                    <- historical data-validity experiments tree
    e4_baseline/                   <- four sealed-E4 comparison files
    source_ontology/               <- one QC4 pair table
```

`./local-data` is listed in `.gitignore` and in `.dockerignore`. A build will refuse to
include it, and CI re-checks the built image for its content by SHA-256 rather than trusting
either file.

Produce the bundle on a machine that legitimately holds the data:

```bash
python scripts/export_restricted_bundle.py --repository /path/to/research/repo --out local-data
```

That script copies exactly the trees the frozen pipeline reads, hashes every byte, and
writes `BUNDLE.json`.

### 7.2 Required contents

| Role | Files | Bytes | What it is | Why it cannot be published |
|---|---:|---:|---|---|
| `release/` | 616 | 178 MB | the frozen analysis workspace: `config/`, `inputs/`, `evidence/` (manifests + captured documents), prior outputs | contains licensed price rows and third-party filings |
| `repository/paper_outputs/paper2_final_submission/` | 51 | 1.7 MB | frozen 107-disclosure registry the pipeline starts from | derived from licensed/vendor records |
| `repository/paper_outputs/paper2_primary_shock_recovery_a32b/` | — | 72 MB | enumerated disclosure population (25,657) and official capture index | vendor/third-party records |
| `repository/paper_outputs/paper2_rights_offering_price_integrity/` | — | 0.3 MB | rights-terms audit table | derived from licensed prices |
| `repository/paper_outputs/asean_event_recovery_v6_full_coverage/` | 628 | 236 MB | `FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet` plus official disclosure captures | **the licensed exchange price series itself** |
| `repository/paper_outputs/asean_event_recovery_v7_census_closure/` | — | 62 MB | census closure; the semantic policy V7 document | contains third-party titles/bodies |
| `historical/` | 155 | 6.9 MB | prior data-validity experiments, incl. `FINAL_CLOSEOUT_20261101T143506` | derived from the above |
| `e4_baseline/` | 4 | 1.3 MB | sealed-E4 comparison tables used by `final_analysis` and `build_failure_evidence` | derived from licensed prices |
| `source_ontology/` | 1 | 0.2 MB | `QC4_ALL_SAME_SECURITY_PAIRS.csv` | derived from vendor records |
| `human_release/` *(optional)* | 1855 | 197 MB | human-label integration tree; only the historical test suites read it | derived; enable with `--include-human-release` |

Total: ~3,380 files, ~576 MB.

### 7.3 Proof-carrying checksums

Two of these files are quoted by SHA-256 in §2 and are verified twice — once against
`BUNDLE.json` and once against the literal value published in this document:

| File | Bytes | SHA-256 |
|---|---:|---|
| `FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet` | 14,249,923 | `f357219c8483e2564f52c75c70d2dd6333b0a8550d217857e420227293c93848` |
| `E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet` | 14,398,748 | `841c5d7331b26d658f136b950a571e2139129e2ce882a855b9935deb45be9a93` |

If either differs, `research validate` fails with `FAIL` and refuses to run a pipeline on
unverified inputs.

### 7.4 What happens when the data is absent

Nothing is faked. Every MODE B command exits **3** (`BLOCKED_MISSING_DATA`) with a message
naming the missing role and pointing here. `research smoke-test` still works, because MODE A
needs no data at all — but it never reports empirical reproduction.

### 7.5 Rights

Supplying this bundle does not transfer redistribution rights. The container mounts it
read-only, the image never contains it, and the `results/` directory written by a run is the
only output. A researcher who runs MODE B locally is responsible for holding the
corresponding HOSE/IDX/SET/Bursa entitlements.
