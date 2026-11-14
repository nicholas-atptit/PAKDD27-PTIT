# Phase 2/3/4 issue register

Master register of every finding raised across all phases. Severity is about consequence for
the manuscript, not effort to fix.

Status values: `OPEN` (author decision), `CLOSED` (verified and resolved), `DISCLOSED`
(documented, no action needed), `CARRIED` (unresolvable from available evidence).

---

## Material findings

### ISS-01 — Seven outcomes have no recoverable source artifact
**Severity: high. Status: CARRIED (documentation action available).**
Phase: 1. Confirmed Phase 2.

7 of 34 cohort events (`HA-0035`, `HA-0257`, `HA-0055`, `HA-0248`, `HA-0191`, `HA-0234`,
`HA-0091`) have no captured document. Six of those seven appear in **no** exposure register.
Their measurements are arithmetically correct; their *identity* is unverified.

Consequence: at most 27 of 34 outcomes (79.4%) rest on a document that exists in the
release. Only 2 are strictly source-confirmed.
Action: exception register created (`tables_and_figures/exposure_exception_register.csv`);
limitations text must state the correct accounting (see ISS-02).

### ISS-02 — "53 missing packets" understates the accounting
**Severity: medium. Status: CLOSED (scope explained).**
Phase: 1–2. `SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv` = 53; `SOURCE_MISSING_RESIDUAL.csv`
= 66; **53 ⊂ 66** (intersection 53, residual-only 13, union 66). Adding 6 to 53 would be
wrong twice over. Six cohort packets are in neither register.
Action: `tables_and_figures/exposure_denominator_scope.csv` defines each denominator.

### ISS-03 — SCC strict-confirmation and its source's threshold statement
**Severity: medium. Status: CLOSED (label retained; qualifier recommended).**
Phase: 1, revised after full-document read.

`V9EVT-4970a229a04857c62fc91253` is `strict_source_confirmed = True`. Its source contains a
completed subsidiary acquisition (SCGP +44.48% of Fajar, USD 652.42m, 55.24% → 99.72%)
**and** a statement that disclosure was not required at 1.75% of **SCC's** consolidated
assets (10.94% of SCGP's).

Field semantics established from code (`e4_registry.py:96`):
`if s in STRICT_STAGES: strict=True`. `STRICT_STAGES = {REALIZED_REHABILITATION_TERMINATION_ORDER,
REALIZED_ISSUER_CREDIT_RATING_UPGRADE, COMPLETED_MAJOR_SUBSIDIARY_ASSET_ACQUISITION}`.

So `strict_source_confirmed` means **the record's facts are established by a primary source at
a completed-realization stage**. It is **not** a materiality threshold and does not encode
"above the exchange disclosure line". The label is **correct under its own definition**, and
the registry already discloses the tension in `unresolved_dependencies`.
Action: manuscript qualifier added (see `manuscript_revision/`). **Label unchanged.**

### ISS-04 — TPIPL: 34 events, 33 price-path episodes
**Severity: medium. Status: OPEN (author decision on presentation).**
Phase: 1–2. Two same-day Supreme Court judgments share a **bitwise identical** 82-observation
path. Median MRL −16.9953% → −16.3866% at episode level; full statistic set in
`episode_level_sensitivity.md`.
The security-cluster bootstrap already co-samples both rows, so **inference is unaffected**;
the issue is descriptive double-counting.
Action: sensitivity documented; primary unit unchanged pending author decision.

### ISS-05 — Release seal fails on one documentation file
**Severity: low. Status: DISCLOSED.**
Phase: 1, 2. `README_REPRODUCE.md` edited 23.6 min after sealing (+92 bytes). Independent
recomputation: **1,071/1,072 match, 0 missing, 0 unexpected**. Whole-tree diff across Phase 2:
0 changes. No data, script or config affected.
**Additionally:** this audit's `seal_release.py --verify` overwrote `SEAL_VERIFICATION.json`
(that script writes into the tree). Original content preserved in
`logs/SEAL_VERIFICATION_original_captured_phase1.json`. Not restored, by instruction.
Action: `seal_provenance_incident.md`.

### ISS-06 — Declared environment omits `cryptography`
**Severity: low. Status: CLOSED (documented).**
Phase: 2. The pipeline cannot start without it: 2 of 95 source PDFs are encrypted and `pypdf`
needs AES. `ENVIRONMENT_MANIFEST.json` does not list it; the repository's own
`requirements-v8.1-lock.txt` pins `cryptography==46.0.5`, which was used.
The two encrypted PDFs are **not** cohort events, so no reported outcome depends on them.
Action: report as a documentation gap; recommend adding to the manifest.

### ISS-07 — Insufficient declared interpreter in the working venv
**Severity: low. Status: CLOSED.**
Phase: 2 preparation. Repo venv had pandas 3.1.0 vs declared 3.0.1. Rebuilt
`env/pakdd2027-repro` on the **exact declared interpreter** (CPython 3.13.5 at
`C:\Python\python.exe`) with all 12 declared pins verified by import. Phase 1 conclusions
re-derived in the pinned env: identical to 9.45e-17.

---

## Cleared — investigated and NOT defects

| ID | Apparent issue | Resolution |
|---|---|---|
| CLR-01 | AADI "no material effect" language | JORC mining boilerplate in a Yancoal release, not a statement about AADI's event |
| CLR-02 | INTP headline keyword mismatch | Document is Indonesian; correct phrasing (*"penarikan kembali … pengurangan modal"*) confirms the registry |
| CLR-03 | LPB headline overlap 0.00 | OCR diacritic corruption; content confirms resolution 857/2024 |
| CLR-04 | Bootstrap 1,267 vs published 1,305 | **My** reimplementation differed. Release's own loop replicated **verbatim** → 695/1,305 exact match |
| CLR-05 | BTS paired delta appeared missing | BTS has two pairs; the unchanged one has delta 0.0. Changed pair = −54.067 pp ✓ |
| CLR-06 | INTP +9.85 vs +12.67 | +9.85 is the identical-calendar contrast and the manuscript says "on five identical dates" ✓ |
| CLR-07 | `RECOVERED_DOCUMENT_REVIEW.csv` differed wildly | Mid-write artifact — the file is written by two scripts. After the finalize stage it has 40 columns and differs only by path (0 cells after normalisation) |
| CLR-08 | `PermissionError` failing a test suite | Host `%TEMP%` permission; re-run with writable basetemp → 33/33 pass |
| CLR-09 | `repeat_*.log` files looked newly created by me | Authors' originals dated 2026-11-03, inside the manifest, hashes unchanged |

---

## Verification ledger

| What | Result | Evidence |
|---|---|---|
| Pipeline reproduction | **PASS** | `status: PASS, pass_check: True`, 1,064 files, 0 changed |
| Tests | **135/135** | 52+19+31+33 |
| Deterministic artifacts byte-identical | **53/54** | the 54th is path-only (`prove_path_only_diff.py`, 0 cells) |
| Count reconciliation | **62 PASS / 2 NOT IDENTIFIED / 0 FAIL** | `logs/phase2_reconciliation.csv` |
| Manuscript values | **59/59 present and verified** | `logs/phase4_reconciliation.csv` |
| Event-level MRL recomputation (34 events) | max diff **9.45e-17** | Phase 2 |
| B0 reconstruction (627 metrics) | max diff **9.71e-17** | Phase 2 |
| Input integrity | **14/14 byte-intact** | `logs/p2_input_integrity.json` |
| Sealed release immutability | **1,073 files, 0 changed** | `logs/release_immutability_check.json` |
| Source document hashes | **27/27 match** | Phase 1 |
| Prior-bootstrap figure | **verified verbatim** | 695/1,305 exact |
| Look-ahead violations | **0/34** | Phase 1 |

---

## Unresolved and explicitly not claimed

1. **Identity of the 7 artifact-missing events.** Measurements correct; event identity
   unverified. Requires the original disclosures.
2. **Content of 10 image-only documents.** Page rasters not shipped; 2 of 12 were re-rendered
   and verified (PVD, SAB), 10 remain unread.
3. **Population error rates.** The failure-mode counts are verified counterexamples, not
   population estimates. No claim to the contrary is supported.
4. **Human adjudication (H4).** `NOT_ESTABLISHED`; adjudicator fields unfilled. Not attempted.
5. **Independent semantic accuracy.** No independent reference label set exists.
6. **Original README bytes.** Unrecoverable (ISS-05).
7. **Cross-market or causal generalization.** Not supported by a 34-event retrospective cohort.

---

## Routine items resolved without escalation

- Path substitution for the reproduction copy (one config key).
- Missing `cryptography` (added at the repo's own pinned version).
- pytest temp-directory permission (writable basetemp).
- Three manuscript-check selector errors in my own scripts.
- Mid-write artifact comparison.
- Extra `repeat_*.log` files (pre-existing).
