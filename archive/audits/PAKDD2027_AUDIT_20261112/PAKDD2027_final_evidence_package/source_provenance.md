# Source provenance — Phase 1

Provenance chain for every audited value, with hash evidence. All paths absolute.
All hashes computed by this audit, not copied from a release manifest.

---

## 1. Authoritative release

```
K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z
```

Declared identity: `EMPIRICAL_FINAL_1.0.0`, frozen `2026-11-02T16:57:17.645354+00:00`
(`config/final_analysis_v1.json`).

Selected as authoritative because it is the only directory in the repository that
simultaneously satisfies all four manuscript reconciliation targets
(B0 57/33, final 34/27, matched 18/14, strict 2) and carries its own checksum manifest
plus a dated seal receipt. Sibling directories were checked and excluded:

| Directory | Why not authoritative |
|---|---|
| `PAKDD2027_ACTIVE_REMEDIATION_20261102T062437Z` | Pre-final E4 baseline (35 outcomes), superseded by this release |
| `PAKDD2027_DATA_VALIDITY_EXPERIMENTS_20261101T104910` | Earlier experiment batch; source of the frozen `P2_*` inputs, not final outcomes |
| `PAKDD2027_SOURCE_ONTOLOGY_RECONCILIATION_20261102T120436` | One step upstream (registry reconciliation), no final cohort |
| `PAKDD2027_HUMAN_LABEL_INTEGRATION_20261102T094734` | Human-label integration; H4 objectives unmet, not an outcome release |
| `paper_outputs/paper2_final_submission` | B0 parent (57 outcomes) — correct as the B0 source, not as the final cohort |

There is **no competing candidate for "final"**. This is not a case of arbitrarily picking
one of several plausible versions.

## 2. Cohort derivation chain

```
official exchange disclosure frame            25,657 disclosures
        │  (vdq/io.population())
        ▼
selected five-axis review registry              359 disclosures
        │  FINAL_EVENT_REGISTRY.csv  (five axes, unresolved preserved)
        ▼
working active canonical candidates              46 event IDs
        │  FINAL_EVENT_TIMELINE.csv, active == True and group_role == CANONICAL
        ▼
outcome-eligible after measurement gates         34 events  ← PHASE 1 SCOPE
        │  FINAL_EVENT_LEVEL_OUTCOMES.csv, condition == FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS
        ▼
of which strictly source-confirmed                2 events
```

Every arrow above was re-derived in this audit from the named artifact; the counts match
`figures/figure1_pipeline_data.csv` exactly.

## 3. Per-event provenance fields

For each of the 34 events the following chain is recorded in
`logs/event_audit_full.csv` and surfaced in the workbook sheets:

| Link | Field(s) | Source |
|---|---|---|
| Event identity | `event_id`, `security_id`, `market`, `ticker` | `FINAL_EVENT_LEVEL_OUTCOMES.csv` |
| Registry classification | 5 axes + `reason_code`, `strict_source_confirmed` | `FINAL_EVENT_REGISTRY.csv` |
| Disclosure root | `registry_event_date`, `registry_headline`, `registry_source` | `FINAL_EVENT_REGISTRY.csv` |
| Captured artifact | `document_path`, `document_sha256`, `source_url`, `captured_at_utc` | `SOURCE_TO_EVENT_LINEAGE.csv` |
| Artifact bytes | `document_sha256_actual`, `document_bytes`, `document_sha256_match` | **recomputed this audit** |
| Readability | `text_layer_chars`, `text_layer_usable`, `page_images_on_disk` | `evidence/text/`, `evidence/pages/` |
| Source reading | `lineage_facts`, `lineage_pages`, `source_identity_check` | `SOURCE_TO_EVENT_LINEAGE.csv` |
| Pipeline stage | `source_stage`, `implemented_role` | `SOURCE_TO_EVENT_LINEAGE.csv` |
| Measurement | `reference_price`, `observation_count`, `mrl_full`, `t_bottom`, `censor` | `FINAL_EVENT_LEVEL_OUTCOMES.csv` |
| Measurement re-derivation | `recomputed_*`, `recompute_*_abs_diff` | `outputs/E4_PRICE_PATH_OBSERVATIONS.parquet` + `scripts/vdq/estimands.py` |

## 4. Hash ledger

Full ledger with sizes: `source_inventory.csv` (27 rows).

| Artifact | SHA-256 (computed this audit) |
|---|---|
| `FINAL_EVENT_LEVEL_OUTCOMES.csv` | `src_inventory.csv` row `final_cohort_outcomes` |
| `FINAL_EVENT_REGISTRY.csv` | row `final_event_registry` |
| `SOURCE_TO_EVENT_LINEAGE.csv` | row `source_to_event_lineage` |
| `MATCHED_EVENT_COMPARISON.csv` | row `matched_event_comparison` |
| `outputs/E4_PRICE_PATH_OBSERVATIONS.parquet` | row `price_path_observations` |
| `outputs/B0_RECONSTRUCTED_PATHS.parquet` | row `b0_reconstructed_paths` |
| `SHA256SUMS.txt` | row `release_checksums` |
| `main.tex` | row `manuscript_tex` |

Per-document hashes for all 27 captured source PDFs are in the workbook
`source_evidence` sheet, columns `document_sha256_declared` and `document_sha256_actual`,
both populated, with `document_sha256_match == True` for all 27.

## 5. Release-level seal state

| Item | Value |
|---|---|
| Manifest | `SHA256SUMS.txt`, 1,072 file entries |
| Manifest SHA-256 | `b443586ee44d8b394a35191454520ebd521ee9e6f71daabdc5a423c9b82028de` |
| Original seal receipt | `SEAL_VERIFICATION.json`, 2026-11-02T18:29:21Z, status **PASS**, 1,072 files, 316,187,055 bytes |
| Present-day re-verify | **FAIL** — `changed: ['README_REPRODUCE.md']` |
| Cause | README modified 2026-11-03 01:52, 26 min after sealing at 01:26 |
| Data artifacts affected | **none** (verified: all 21 authoritative artifacts hash as sealed) |

This defect is pre-existing and already disclosed by the authors in
`FINAL_VERIFICATION_RECEIPT.md`. It is **not** repaired by this audit; re-sealing is a
write to the release and requires author approval.

## 6. Manuscript provenance

| Item | Path / value |
|---|---|
| Editable source | `paper_outputs/PAKDD2027_LAB_COMPETITION_FINAL_20261103T001632Z/PAKDD2027_LAB_FINAL_SOURCE.zip` → `PAKDD2027_LAB_FINAL_SOURCE/main.tex` (260 lines) |
| Extraction target | `PAKDD2027_AUDIT_20261112/source_inventory/manuscript_source/` |
| Blind PDF | `…/PAKDD2027_LAB_FINAL_BLIND.pdf` (12 pages) |
| Blind DOCX | `…/PAKDD2027_LAB_FINAL_BLIND.docx` |
| Verification receipt | `…/FINAL_VERIFICATION_RECEIPT.md` |
| Authors' own reconciler | `…/verification/reconcile.py` (69 checks) |
| Reconciliation output | `…/verification/RECONCILIATION.csv` (70 lines incl. header) |
| Independent rerun | `logs/independent_reconcile/RECONCILIATION_RERUN.csv` — **69/69 pass** |

Important note carried from the receipt: the manuscript is a **labor-competition
manuscript prepared to PAKDD 2027 ADS formatting standards**, and the receipt itself states
*"This is not a PAKDD submission"* and *"must not be submitted to PAKDD as is"* because the
real PAKDD author kit restricts generative-AI use. Any further work in Phases 2–4 must
treat that constraint as live.

## 7. What is deliberately not in this package

- Original datasets and provider price panels: not copied. Referenced by path and hash;
  the release's own `evidence/ANALYSIS_INPUT_CHECKSUMS.csv` records their identities.
- The 1,072-file release: not copied or modified.
- Any re-sealing, re-running or rewriting of the release.
- Any manuscript edit. Phase 4 has not started.

## 8. Reproduction of this audit

```bash
cd "K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112"
PYTHONDONTWRITEBYTECODE=1 uv run --project "K:/VSEF NEW PAPER" --with openpyxl \
  python -X utf8 audit_scripts/build_phase1.py

# manuscript reconciliation, independent rerun
PYTHONDONTWRITEBYTECODE=1 "K:/VSEF NEW PAPER/.venv/Scripts/python.exe" -X utf8 \
  source_inventory/manuscript_source/PAKDD2027_LAB_FINAL_SOURCE/verification/reconcile.py \
  "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z" \
  source_inventory/manuscript_source/PAKDD2027_LAB_FINAL_SOURCE/main.tex \
  logs/independent_reconcile/RECONCILIATION_RERUN.csv

# release seal state (expected to report FAIL on README_REPRODUCE.md)
cd "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
PYTHONDONTWRITEBYTECODE=1 "K:/VSEF NEW PAPER/.venv/Scripts/python.exe" -X utf8 \
  scripts/seal_release.py --verify
```

`build_phase1.py` is read-only with respect to the release: it opens files for reading,
never for writing, and its only outputs are under `PAKDD2027_AUDIT_20261112/`.
