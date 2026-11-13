# Research provenance

How this repository came to exist, what is canonical, and how the historical versions relate.

---

## 1. Canonical release

| | |
|---|---|
| **Canonical release directory** | `paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z` |
| **Files / size** | 1,074 files / 316.3 MB |
| **Seal** | `SHA256SUMS.txt`, written 2026-11-02T18:26:28Z |
| **Seal verification receipt** | `archival/release_manifests/SEAL_VERIFICATION.json` (original PASS: 2026-11-02T18:29:21Z over 1,072 files / 316,187,055 bytes) |
| **Present seal state** | **FAILS on exactly one file**, `README_REPRODUCE.md`, which was edited 26.475 minutes after the manifest was written (+92 bytes). 1,071 of 1,072 files still match. No data, script or configuration file differs. See §5. |

This directory is the authoritative scientific artifact. The manuscript's numbers derive from
it and nothing else.

---

## 2. Upstream sources the release was built from

The release records seven external path dependencies in `config/run_v1.json`. Of these, four
are prior pipeline stages that still exist on the research workstation but are **not** part of
this repository (they are intermediate builds, not independent evidence):

| Key | Role |
|---|---|
| `source_reconciliation` | `PAKDD2027_SOURCE_ONTOLOGY_RECONCILIATION_20261102T120436` — ontology reconciliation stage |
| `human_release` | `PAKDD2027_HUMAN_LABEL_INTEGRATION_20261102T094734` — human label integration stage |
| `historical` | `PAKDD2027_DATA_VALIDITY_EXPERIMENTS_20261101T104910` — data-validity experiments |
| `baseline_e4` | `PAKDD2027_ACTIVE_REMEDIATION_20261102T062437Z` — active remediation stage (B0 origin) |

Their **outputs** are carried forward inside the canonical release (`inputs/`, `data/`), so the
audit is reconstructible without them. Their internal working files were not published because
they are superseded intermediate states that would mislead a reader into treating a
pre-correction number as evidence.

The remaining dependencies are the licensed price panel and a human workbook — see
`DATA_AVAILABILITY.md`.

---

## 3. Historical version lineage

```
2026-11-01  DATA_VALIDITY_EXPERIMENTS      empirical groundwork
2026-11-02  ACTIVE_REMEDIATION             B0 pipeline established (57 outcomes / 33 securities)
2026-11-02  SOURCE_ONTOLOGY_RECONCILIATION semantics + canonicalization
2026-11-02  HUMAN_LABEL_INTEGRATION        human-informed registry input
2026-11-02  EMPIRICAL_FINAL      <-- CANONICAL RELEASE (final cohort: 34 / 27 / 4 markets)
2026-11-03  LAB_COMPETITION_FINAL          manuscript package (main.tex as first published form)
2026-11-12  AUDIT phase 1-4                evidence audit of the 34 outcomes
2026-11-12  FINAL ADVERSARIAL AUDIT        independent re-audit + R4 manuscript correction
```

Two manuscript revisions are preserved so a reviewer can see what changed and why:

| Path | What it is |
|---|---|
| `manuscript/original_release_source/` | `manuscript/main.tex` as shipped in the 2026-11-03 package |
| `manuscript/revisions/main_pre_audit.tex` | revision produced by the phase 1–4 audit |
| `manuscript/revisions/main_R3_adversarial.tex` | independent-audit revision (contains errors later corrected) |
| **`manuscript/main.tex` + `manuscript/paper.pdf`** | **R4 — final corrected manuscript, compiles to 12 pages, 0 errors** |

The change log for R4 is in `audit/independent_review/manuscript_R4_change_log.md`. It records
each correction with the artifact that contradicts the old text. No verified historical datum
was altered: where a number changed, the original figure was attributed to the wrong estimand
and **both** values are now stated.

---

## 4. What is preserved verbatim vs. what is organised

**Verbatim, byte-for-byte:**

- All source code (`scripts/`) — copied from the release's `scripts/`, with only the directory name
  changed so that `scripts/common.py`'s `ROOT = Path(__file__).resolve().parents[1]` still resolves to
  the repository root. Re-nesting the code would have broken imports.
- All configuration (`config/`) — including the absolute `K:\VSEF NEW PAPER\...` paths. Those
  are deliberately left in place as provenance; a path-migration layer is documented in
  `REPRODUCIBILITY.md`.
- Derived analytical tables and results — copied unmodified, with SHA-256 recorded in
  `audit/independent_review/records/REPOSITORY_SOURCE_INVENTORY.csv`.

**Organised (moved only, never modified):** the audit documents were filed into
`audit/phase1|phase2|phase3|independent_review/`. Content is unchanged; the original paths are
recorded in `audit/independent_review/records/REPOSITORY_SOURCE_INVENTORY.csv` alongside each file's hash.

---

## 5. Known provenance defects, disclosed

1. **Seal failure on one documentation file.** `README_REPRODUCE.md` was modified after sealing.
   Original bytes are **unrecoverable** (16 candidate copies were hashed; none match). The
   original hash and implied 6,094-byte size survive in `SHA256SUMS.txt`.
2. **The verification receipt was overwritten** by an earlier audit's `seal_release.py --verify`
   run. The original PASS receipt is preserved at
   `audit/phase2/` provenance records and the overwritten state is disclosed rather than
   "fixed", because restoring it would have concealed the event.
3. **The earlier audit's own reproduction workspace was mutated** at 2026-11-12 19:42:34 (three
   CSVs rewritten after its hash table was written). Its stored `53/54` comparison therefore
   does not describe the bytes on disk. This audit rebuilt the copy and re-ran instead. Recorded
   as issue REP-01b.
4. **Nine events carry a stale `reference_date` string** while their `reference_price` value is
   correct — a metadata defect that does not affect any computation.

---

## 6. Hash ledger

| Artifact | Where |
|---|---|
| Every included file (path, size, sha256) | `audit/independent_review/records/REPOSITORY_SOURCE_INVENTORY.csv` |
| Every excluded file (path, size, sha256 ≤5 MB, reason) | `audit/independent_review/records/EXCLUSION_REGISTER.csv` |
| Original release manifest (1,072 entries) | `archival/release_manifests/SHA256SUMS.txt` |
| Declared analysis inputs | `evidence/source_manifest/ANALYSIS_INPUT_CHECKSUMS.csv` |
| Third-party document hashes | `evidence/source_manifest/DOCUMENT_MANIFEST.csv` |
| Supervisor package | `READY_FOR_SUPERVISOR/SHA256SUMS.txt` |
