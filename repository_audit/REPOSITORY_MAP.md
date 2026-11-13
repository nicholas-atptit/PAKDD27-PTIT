# Repository map — `K:\VSEF NEW PAPER`

Generated 2026-11-13 by the reorganization audit. **No file was moved, renamed, or deleted.**
Sizes are from the read-only survey of 2026-11-13 (`.git` 6.5 GB and `.venv` 0.33 GB included
only where stated). "Self-description" is quoted or paraphrased from the folder's own
README/report; it is **not** a claim that the folder is the authoritative version of anything.

**Why nothing moved:** a reference scan of 59,330 text files found that 34 of the 37 dated
folders are named by 1–224 outside files (median 34), and many releases embed hardcoded
`K:\VSEF NEW PAPER\<folder>\…` paths (up to 239 files in one). Moving a `PIN` folder strands those
frozen records; rewriting them would edit frozen evidence. The other three
(`P2_JOURNAL_REVISION_20261109`, `PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112`, `pit-h5`) have no outside referrers and
are pinned for other reasons (released package; live writer; nested repos) - see
`REORGANIZATION_REPORT.md` §3.

## A. Active paper-centric core (established by the earlier refactor; keep as is)

| Path | Size | Role | Git |
|---|---:|---|---|
| `papers/paper_01…paper_05` | 1.1 GB | five paper modules (`config/ data/ manuscript/ notebooks/ outputs/ src/ supplementary/`) | untracked |
| `shared/`, `src/` | <1 MB | importable libraries (`pyproject` packages: `papers*`, `shared*`) | untracked |
| `scripts/` | 8 MB | entry points: `validate_repository.py`, `run_paper.py`, `export_manuscripts.py`, event-recovery and PIT pipelines | 12 tracked |
| `tests/` | 0.4 MB | 5 tracked tests | tracked |
| `data/` | 3.6 GB | shared immutable data: `raw/` `ohlcv/` `lakehouse/` `processed/` `quality/` `manifests/` | untracked — **protected, never touched** |
| `external/` | 277 MB | third-party snapshots kept verbatim | untracked — protected |
| `research_data/` | 687 MB | study result stores (`point_in_time/`, `model_decay/`, `shared/`) | 164 tracked — release evidence |
| `research/` | 864 MB | exploratory workspaces `a1–a3, b1, c2`, `uncertainty_asset_pricing_*` | untracked |
| `reports/` | 1.4 MB | PIT data-execution status reports | 13 tracked |
| `config/`, `configs/` | 1 MB | event-recovery, benchmark-universe, symbol-mapping, tuning configs | untracked |
| `docs/` | 8 MB | schemas, protocols, `REFACTOR_*`, `file_migration_manifest.csv` (the earlier migration record) | untracked |
| `paper_outputs/` | 2.9 GB | per-run evidence releases (see §C-3) | untracked — `PIN` |
| `paper/` | 2.4 MB | manuscript-synthesis package: *"From Apparent Signal to Independent Validation: …Predictive Uncertainty in ASEAN Equity Ranking"* | untracked |
| `financial_ml_transferability/`, `eodhd_asean_downloader/`, `apps/` | 2.8 GB / 0.3 MB / 3 MB | self-contained sub-projects with own README | untracked; the first contains a nested git mirror |

## B. Tracked release surface (frozen by tags `pit-five-market-v8.1-final`, `pit-five-market-v8.1.1-final`)

Only 198 files are tracked: `research_data/` (164), `reports/` (13), `scripts/` (12),
`tests/` (5), and `.gitattributes`, `.gitignore`, `REPRODUCE_PIT_V8_1.md`,
`requirements-v8.1-lock.txt`. `git archive pit-five-market-v8.1.1-final` reproduces the release.
Relocating any of these would change what the tags describe → `PIN`. Note `.gitignore` carries
~90 **uncommitted** added lines; they are untouched.

## C. Dated release / audit / revision packages (all `PIN`)

### C-1. P1 line (transferability; "Stage-A h20 Transfer Loss" / FINEC evidence lineage)
| Folder | Self-description |
|---|---|
| `JOURNAL_REVISION_2026` | P1 mock peer review (simulated, not real reviews) |
| `JOURNAL_REVISION_2026_R2`, `_R3` | R3: journal-fit check index, pages checked 2026-10-19 |
| `JOURNAL_REVISION_2026_R4` | R4 execution report 2026-10-19 |
| `JOURNAL_REVISION_2026_R4_REVALIDATION_2026-10-20` (3.3 GB) | R4 final-closeout revalidation |
| `JOURNAL_REVISION_2026_R5` | additive P1/P3 remediation; "does not submit manuscripts or modify source data" |
| `JOURNAL_REVISION_2026_R6` | P3 human-validation prep; **states no real human validation ran** |
| `JOURNAL_REVISION_2026_R7` | P1 six-direction source-lineage reconciliation of Stage-A h20 Transfer Loss |
| `P1_INDEPENDENT_CODEX_FINAL_AUDIT_2026` | audit: aggregates reproduce; Stage-A coefficient-bootstrap defect found |
| `P1_FULL_LENGTH_JOURNAL_RECOVERY_FINAL_2026` | restores full-length article after over-compression |
| `P1_SUBSTANTIVE_DESK_REJECTION_RECOVERY_2026`, `P1_JOF_SUBMISSION_CLOSEOUT` | desk-rejection recovery; JOF closeout/receipt protocol |

### C-2. P2/P3/P4 line (October 2026 pre-submission series, 24 Oct)
`P2_P3_P4_SCIENTIFIC_REMEDIATION_FINAL_2026` → `…INTEGRITY_REPAIR_FINAL_2026` →
`…INDEPENDENT_CODEX_FINAL_AUDIT_2026` → `…FINAL_PRE_SUBMISSION_REPAIR_2026` (2.3 GB; "three
verified candidate ZIPs; none labelled submission-ready") → `…FINAL_SUBMISSION_RELEASE_2026`
("SCIENTIFICALLY_DEFENSIBLE_ADMINISTRATION_PENDING") → `…SUBMISSION_ADMIN_CLOSEOUT_2026`.
Parallel/related: `THREE_JOURNAL_PAPERS_FINALIZATION_2026`,
`THREE_PAPERS_PUBLICATION_OPTIMIZATION_FINAL_2026`, `THREE_PAPERS_SUBMISSION_READY_FINAL_2026`,
`CLAUDE_FOUR_PAPER_PUBLICATION_FINAL_2026`. The order above is by the names and dates the
packages state, not a verified supersession chain.

### C-3. Single-paper packages
| Folder | Self-description |
|---|---|
| `P2_JOURNAL_REVISION_20261109` | **Predictive Uncertainty (ASEAN CQR width), J. Forecasting.** Released 2026-11-11, verdict B (conditional). Submission subfolder `FINAL_SUBMISSION_JOURNAL_OF_FORECASTING/`; rebuild scripts `scripts/ds_*.py` |
| `paper2_minor_revision_final` / `_v2` / `_v3` | **IEEE-format manuscript, four reviewer comments.** `_v2` states it is *superseded by the V2 exact audit*; `_v3` calls its report "Current" and points to `FINAL_SCIENTIFIC_AUDIT.md` |
| `PIT_BENCHMARK_PUBLICATION_20261026`, `pit-h5` | *Do Current-Constituent Universes Distort Equity Forecasting Evidence? A Point-in-Time Benchmark Across Five ASEAN Markets* — each holds a nested git repo and both READMEs carry this title; whether `pit-h5` is a copy of `PIT_BENCHMARK_PUBLICATION_20261026/repository` has **not** been verified (see UNRESOLVED) |
| `PIT_DATA_RECOVERY_20261101` | publication audit 2026-10-26 + data-recovery workspace; holds `private/` |
| `PAKDD2027_AUDIT_20261112` | PAKDD 2027 Phase-1 evidence audit; "Phase 2 not authorised" |
| `PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112` | PAKDD 2027 final independent-review package (2026-11-12); holds `stage_repo/.git` |
| `reviewer_remediation_submission66` (3.3 GB) | Submission 66 audit, "remediation delivered with scientific blockers", 2026-11-11 |
| `presentation_evidence` | 5 files, no README; presumably SEDBM2026 presentation evidence (unverified) |
| `NEW_RESEARCH_OPPORTUNITY_LAB_2026` | 29 files, no README; purpose not determined |
| `paper_outputs/*` | e.g. `paper2_final_submission` (frozen **P4 post-shock** evidence), `PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`, `PAKDD2027_LAB_COMPETITION_FINAL_20261103T001632Z`, `asean_event_recovery_v6…v9`, `CLAUDE_FULL_AUDIT_20261101T030101` |

> **Numbering hazard.** At least four incompatible "Paper 2" labels coexist: `papers/paper_02_forecasting_model_risk`
> (README scheme); `P2` = predictive-uncertainty (P-series); `paper2_minor_revision_*` = IEEE
> manuscript; `paper_outputs/paper2_final_submission` = the P4 post-shock paper. Never infer that
> two things are the same paper from a shared number. Listed in `UNRESOLVED_ITEMS.md`.

## D. Recovery / quarantine (`ARCHIVE`, `PIN`)
| Folder | Contents |
|---|---|
| `_RECOVERY` (4.7 GB) | `RECOVERY_REPORT.md`: ledger of 55,354 rows; four canonical release directories lost in the 2026-09-29 sweep were restored (subfolders `regenerated/`, `evidence/`, `staging/`, `second_cleanup/`) |
| `_DELETE_BLOCKED_BY_ACL` (683 MB) | items an earlier cleanup could not delete (ACL); includes `.release_clean_copy_v8_1` |
| `_REPO_CURATION` | curation outputs of the earlier cleanup |

## E. Temporary / regenerable (isolated by classification only, **not moved**)
`.pytest_tmp_*` (18 dirs, ~0.2–0.5 MB each), `audit_tmp_basetemp`, `.pytest_cache`: gitignored pytest
base-temp output. They are **cited** in `THREE_PAPERS_*/evidence/*CENSUS*.json`,
`P2_SEED_AND_HISTORY_RECOVERY.json`, and the PAKDD2027 validation notes, so they stay. Safe to
delete only by the user, after deciding those records need not resolve.
`.venv/` (root) was created by an earlier plain `uv run`; see UNRESOLVED.

## F. Loose root files (all but two are referenced elsewhere — see UNRESOLVED_ITEMS §4)
Manuscripts/inputs: `Information-Safe_ML_…REVISED.docx`, `[CIECI2026_UEB]…(1).docx`, `paper 6 +7.md`,
`label (1).xlsx`, `RECALL_*_V9.csv` ×2, `SEDBM2026_ID12_CODEX_INPUT_BUNDLE.zip`,
`PAPER2_MINOR_REVISION_SUBMISSION{,_V2,_V3}.zip` (+ `.sha256.txt` sidecars).
Records: `REPOSITORY_CLEANUP_REPORT.md`, `POST_RECOVERY_CLEANUP_REPORT.md`,
`SOURCE_CONTROL_POST_RECOVERY_AUDIT.md`, `refactor.md`, `REPRODUCE_PIT_V8_1.md`.
Build helper: `prepare_paper2_v3.py`. **Empty (0-byte)**: `ds_build_manuscript.py`, `ds_build_si.py`.
