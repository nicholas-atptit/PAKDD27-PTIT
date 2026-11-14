# Unresolved items — decisions and risks that need a human

Written 2026-11-13. Nothing here was acted on. Ordered by how much it should change what you do next.

## 1. A live writer is modifying `PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/stage_repo` — URGENT before any move

- **Evidence.** Two inventory passes ~90 s apart differed by 236 added and 120 removed files, *all* under
  `PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/stage_repo/` (`data/ results/ src/ configs/` vanished;
  `outputs/ logs/ scripts/ figures/` appeared). `stage_repo/.git/refs/remotes/origin/main` had mtime
  07:44:25, seconds before it was checked. Nothing else in the tree changed.
- **What it is doing.** `stage_repo/.git/logs/HEAD` shows new commits in that nested repo, the latest at 07:56:48 (local):
  *"Publish the sealed run's execution logs"*, *"Regenerate inventory after the gitignore change"*,
  *"Add the Phase 5 consistency gate and the Vietnamese handover report"*. A pytest run also updated the **root**
  `.pytest_cache/v/cache/{lastfailed,nodeids}` (07:33) and a `.pyc` in `PAKDD2027_AUDIT_20261112/env/pakdd2027-repro` (07:26).
  I never ran pytest, so none of those writes are mine. `lastfailed` lists failing tests in the PAKDD stage repo and
  one under `PIT_BENCHMARK_PUBLICATION_20261026/private/replay/…test_v6_and_locked_v4_artifacts_remain_immutable`.
- **Who.** Not confirmed. `codex` processes (started 2026-11-12 21:15) and several `python` processes were running, and
  `AGENTS.md` names Codex the primary agent here, but I did not attribute the writes to any process. Ask whoever is
  running the PAKDD2027 audit before moving anything near `PAKDD2027_*`.
- **Consequence.** The inventory rows for that package are a snapshot of a moving target. Do not move, hash-seal, or
  checksum that package until the writer finishes. Re-run `tools/build_inventory.py` afterwards (it reuses
  unchanged hashes, so it is fast).

## 2. Four incompatible "Paper 2" (and P-number) labels

| Label | Means |
|---|---|
| `papers/paper_02_forecasting_model_risk` | README scheme: forecasting reliability / model-selection risk |
| `P2`, `P2_JOURNAL_REVISION_20261109` | Predictive Uncertainty (ASEAN CQR width), Journal of Forecasting |
| `paper2_minor_revision_final{,_v2,_v3}`, `PAPER2_MINOR_REVISION_SUBMISSION*.zip` | IEEE-format manuscript with four reviewer comments |
| `paper_outputs/paper2_final_submission` | frozen evidence for the **P4** post-shock paper |

Names overlap; the papers do not. No file was relabelled. A rename map would be a scientific-labelling decision, so it is yours.

## 3. Which package is authoritative is not decidable from the files

No package was declared canonical on recency. Documentary evidence supports only:
`P2_JOURNAL_REVISION_20261109/FINAL_SUBMISSION_JOURNAL_OF_FORECASTING` (released 2026-11-11, verdict B) and the
198 Git-tracked files (tags `pit-five-market-v8.1-final`, `…v8.1.1-final`). Conflicts inside the files themselves:
- `paper2_minor_revision_final_v2` calls its own report *"Superseded by the V2 exact audit"*; `…_v3` calls its report *"Current"*.
- The `P2_P3_P4_*` series says candidate ZIPs are *"none labeled submission-ready"* (FINAL_PRE_SUBMISSION_REPAIR) and *"SCIENTIFICALLY_DEFENSIBLE_ADMINISTRATION_PENDING"* (FINAL_SUBMISSION_RELEASE).
- P4 evidence (`paper_outputs/paper2_final_submission`): per the 2026-11-01 audit, 18 of 57 events carry objective defects; open blockers.

## 4. Loose root files and two empty scripts

- 18 of 20 untracked root files are named in other text files (1–108 referrers each; see `REFERENCE_SCAN_ROOT_FILES.csv`), some as recorded inputs → not moved.
- `ds_build_manuscript.py` and `ds_build_si.py` are **0 bytes**, created 2026-11-11; no scanned text file names them. Likely failed writes; not verified. Keep or delete is your call.
- `PAPER2_MINOR_REVISION_SUBMISSION{,_V2,_V3}.zip` each have a `.sha256.txt` sidecar. Their digests were not re-verified here.

## 5. Duplication: 13.89 GB redundant (84,707 files in 41,291 groups) — not deduplicated

Byte-identical copies with different provenance were preserved by rule. 12.12 GB spans folders; 1.77 GB is within one folder; 12.58 GB involves at least one non-vendored copy.
Largest shared content (`DUPLICATE_GROUPS.csv` has every group):

| GB | Pair |
|---:|---|
| 2.71 | `JOURNAL_REVISION_2026_R4_REVALIDATION_2026-10-20` ↔ `financial_ml_transferability` (the revalidation `replay/` holds a copy) |
| 0.65 | `P2_P3_P4_FINAL_PRE_SUBMISSION_REPAIR_2026` ↔ `reviewer_remediation_submission66` |
| 0.63 | `_RECOVERY` ↔ `paper_outputs` (expected: restored copies) |
| 0.36 | `PIT_DATA_RECOVERY_20261101` ↔ `research_data` |
| 0.31 | `PAKDD2027_AUDIT_20261112` ↔ `paper_outputs` |

`pit-h5` vs `PIT_BENCHMARK_PUBLICATION_20261026/repository`: 154 shared paths, all byte-identical; `pit-h5` also has 452 files the other lacks (`reproduced/h5/…`), the other has 28 `pit-h5` lacks (e.g. `reproduced/figures/*`, a `.pyc`; list not exhaustively reviewed). Related siblings, not copies.
**Space is not a constraint** (K: has 255 GB free), so deduplication is optional. If wanted, do it by hard link or a `DUPLICATE_OF` pointer, never by deleting a provenance copy.

## 6. Hardcoded absolute paths: relocation of the whole project would break frozen records

At least 1,490 text files (top 25 folders only; 138 files >20 MB were not scanned) contain `K:\VSEF NEW PAPER\…`. Moving the
project to another path or drive, or moving any dated folder, leaves those records pointing at nothing. This is why §3 of the report concluded "do not move".

## 7. Windows path-length fragility

1,247 inventoried paths are ≥260 characters (longest 291). Python 3.12 read them all, but Explorer, older zip tools, robocopy without `/256`, or Office can fail on them. They are concentrated in the vendored `site-packages` trees and the LibreOffice extraction.

## 8. Classification limits

`INVENTORY.csv` categories come from path/extension rules, not from reading 167k files. 8,990 files (1.86 GB) remain `UNKNOWN`, mostly C headers, `.pyi/.pyx`, `.response` caches and extensionless files that look vendored but matched no rule.
`TEMPORARY` includes ~92k vendored-environment files (5.13 GB). These are regenerable **only if a lockfile exists**; several were the exact environments used for a reproduction run, so they may be evidence. Do not bulk-delete on this label.
`.pytest_tmp_*` and `audit_tmp_basetemp` are `TEMPORARY` but are **cited** in frozen census / validation records.

## 9. Pre-existing conditions found, not caused or changed

- `.gitignore` is tracked and has ~90 uncommitted added lines. Untouched. Nothing committed.
- Root `.venv/` and `uv.lock` (dated 2026-11-03/09) come from an earlier plain `uv run` (see project memory). Still present; still your decision.
- `_DELETE_BLOCKED_BY_ACL/` (683 MB) is still undeletable by the sandbox account; `HOMEMATEPC\luong` has FullControl on it.
- 6 nested git repositories are inventoried as folders but their `.git` internals are not enumerated (list in `INVENTORY_SUMMARY.json`).
- The 2026-09-29 cleanup incident (490 canonical files deleted) is recorded as remediated by `_RECOVERY/RECOVERY_REPORT.md` (55,354-row ledger). I read that claim; I did **not** independently re-verify the restoration.

## 10. Not executed

- The tracked pytest suite (`tests/point_in_time`) was **not run**: pytest is not installed in the root `.venv`, and nothing in its inputs changed (`repository_audit/` is outside every `WORKSPACE_ROOTS` entry and has no `v8_1` names). A run would add dependency installs for no signal about this work.
- No pipeline stage, notebook or model was run, per the brief.
