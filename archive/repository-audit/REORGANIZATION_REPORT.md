# Reorganization report — `K:\VSEF NEW PAPER`

Date 2026-11-13 · Branch `release/pit-v8.1.1-inference-label-patch` @ `8777bab` (unchanged) · Author: Claude (audit run)

## 1. Outcome in one paragraph

The audit and navigation layer was built; **no file or folder was moved, renamed, archived or deleted.** The brief asks to
reorganize "if safe" and to prefer the original structure when a move could break reproducibility. A reference scan showed
that nearly every candidate for relocation is cited by path inside frozen evidence (34 of 37 dated folders, 18 of 19 temp
directories), and the remaining few have their own reasons (released package, live writer, nested repos), so any move would
either strand records or require editing them. The repository's *useful* structure (the paper-centric core under `papers/`, `shared/`,
`src/`, `data/`) already exists and passes its own validator; the clutter is ~45 dated release folders, which are
frozen packages, not disorder to tidy. Added: a hashed inventory, a per-folder map, duplicate and reference reports,
rollback and unresolved-item records, and a short README section.

## 2. Initial state

| Metric | Value |
|---|---|
| Project root | `K:\VSEF NEW PAPER` (only match on `K:`; a git repo) |
| Files | 166,960 inventoried (+ `.git` 5,361, `.venv` 7,382 not enumerated) — 30.36 GB; whole tree incl. `.git`/`.venv` 37.2 GB |
| Top-level entries | 114 before → 115 after (only addition: `repository_audit/`) |
| Git | 198 tracked files (`research_data` 164, `reports` 13, `scripts` 12, `tests` 5, 4 root); everything else untracked; 2 release tags; `.gitignore` has ~90 uncommitted lines (pre-existing) |
| Case-insensitive path collisions | 0 |
| Python files | 15,751 parse OK, 0 syntax errors (315 empty) |

Problems found: ~45 dated packages at root with overlapping scopes; 18 pytest temp dirs; 20 loose root files; four conflicting
"Paper 2" labels; ~28k vendored-environment files nested inside evidence packages; 13.9 GB of byte-identical duplication;
1,247 paths ≥260 chars; a live writer inside one package (see `UNRESOLVED_ITEMS.md` §1).

| Category (rule-based) | Files | GB |
|---|---:|---:|
| TEMPORARY (incl. vendored envs, pycache, pytest temp) | 92,585 | 5.13 |
| EXPERIMENT (intermediate / evidence outputs) | 41,156 | 12.68 |
| ARCHIVE (`_RECOVERY`, `_DELETE_BLOCKED_BY_ACL`, `_REPO_CURATION`) | 11,217 | 5.44 |
| UNKNOWN (no rule matched) | 8,990 | 1.86 |
| CODE | 5,610 | 0.10 |
| SOURCE (`data/raw|ohlcv`, `external/`) | 4,353 | 3.48 |
| MANUSCRIPT | 2,004 | 1.45 |
| CANONICAL (Git-tracked + released P2 package + README/AGENTS) | 598 | 0.21 |
| CONFIG | 447 | 0.00 |

`RESULT` and `DUPLICATE` are intentionally unused as a category: a result is "validated" only by a human or a sealed release,
and duplicates keep their role category (see `dup_group` / `dup_count` columns).

## 3. Why nothing moved (evidence)

`REFERENCE_SCAN_DIRECTORIES.csv` (59,330 text files scanned, 138 >20 MB skipped):

| Candidate group | Outside files naming it | Decision |
|---|---|---|
| 34 of 37 dated release/audit/revision/research folders | 1 – 224 each, median 34 (e.g. `JOURNAL_REVISION_2026_R4` 224; `P2_P3_P4_FINAL_PRE_SUBMISSION_REPAIR_2026` 141; `PAKDD2027_AUDIT_20261112` 138). Only 3 have fewer than 5 (`NEW_RESEARCH_OPPORTUNITY_LAB_2026` 1, `reviewer_remediation_submission66` 2, `presentation_evidence` 4) | PIN |
| The other 3 of 37: `P2_JOURNAL_REVISION_20261109`, `PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112`, `pit-h5` | **0 outside referrers.** Pinned for different reasons: P2 is the released package and 19 of its own files embed its absolute path; PAKDD final has a live writer (§1 unresolved), 239 self-embedded absolute paths and a nested git repo; `pit-h5` has a nested git repo and a non-identical sibling | PIN (other reasons) |
| 19 `.pytest_tmp_*` / `audit_tmp_basetemp` | 18 are cited (3–4 referrers each: frozen file censuses, `P2_SEED_AND_HISTORY_RECOVERY.json`, PAKDD2027 validation notes); `.pytest_tmp_identity_gap_base` is an **empty directory** with no referrers | PIN (18); the empty one is harmless either way |
| 20 loose root files (`REFERENCE_SCAN_ROOT_FILES.csv`) | 18 referenced (1–108); 2 empty files unreferenced | PIN / flag |
| Tracked files (198) | change what tags `pit-five-market-v8.1*-final` describe | PIN |

Separately, ≥1,490 text files embed `K:\VSEF NEW PAPER\<folder>\…`. The rule applied: *a path recorded in frozen evidence or a script stays put.*
Rewriting those records would modify frozen evidence (safety rules 1, 6).

Considered and rejected: (a) grouping releases under `releases/<line>/` — HIGH risk, cosmetic; (b) isolating pytest temp under `archive/_temp_review/` — LOW value, cited by evidence; (c) NTFS junctions as a `releases/` alias view — non-destructive but duplicates what a map file provides and double-counts in file tools; (d) deduplicating the 13.9 GB — different provenance, space not scarce.
These are listed with their evidence in `MIGRATION_MANIFEST.csv` as `PROPOSED_BLOCKED` rows. If you accept the stale-path trade-off, (a) is the one worth doing, only after §1 of `UNRESOLVED_ITEMS.md` clears.

## 4. Changes made

| Type | Item |
|---|---|
| Created | `repository_audit/` with: `INVENTORY.csv`, `INVENTORY_SUMMARY.json`, `DUPLICATE_GROUPS.csv`, `REFERENCE_SCAN_DIRECTORIES.csv`, `REFERENCE_SCAN_ROOT_FILES.csv`, `REPOSITORY_MAP.md`, `REORGANIZATION_REPORT.md`, `ROLLBACK.md`, `UNRESOLVED_ITEMS.md`, `MIGRATION_MANIFEST.csv`, `tools/build_inventory.py`, `_superseded/` (earlier inventory outputs + pre-audit README) |
| Edited | `README.md`: appended a "Navigating the dated release folders" section and a pointer under "Maintenance records". Original preserved at `repository_audit/_superseded/README_pre_audit_20261113.md` (SHA-256 `f007eff6…b316`) |
| Moved / renamed / archived / deleted | **none** |
| References repaired | **none needed** (no path changed) |
| Git | nothing staged, committed, or reset |

## 5. Validation

| Check | Result |
|---|---|
| `scripts/validate_repository.py` (via `uv run --no-project`) | **PASS**: 5 papers, 0 errors |
| `ast.parse` over 15,751 `.py` files (excl. `.git`, `.venv`) | **PASS**: 0 syntax errors |
| Re-hash vs inventory: 300 `data/raw`, 150 `data/ohlcv`, 150 `external`, all 198 tracked, 300 `papers`, 300 `paper_outputs`, all 164 released-P2 files | **PASS**: 1,562 sampled, 0 mismatches. The 198 tracked and 164 P2 are complete, the rest random samples |
| `HEAD`, branch, tags, staged set | unchanged; only tracked diff is the pre-existing `.gitignore` |
| Top-level entry delta | 114 → 115 (`repository_audit/`) |
| Inventory completeness | 166,960 rows = files enumerated; 0 hash errors in the final pass |
| `tests/point_in_time` pytest suite | **NOT RUN** (pytest not installed in root `.venv`; inputs unchanged; see `UNRESOLVED_ITEMS.md` §10) |
| Notebook / pipeline smoke tests, model runs | **NOT RUN** (brief forbids expensive runs; no path changed) |
| Reproducibility | **Not claimed.** Only static checks and hash agreement were done |

Hash agreement shows the sampled files did not change *during this session*; it cannot show they match any earlier checksum.
The first inventory pass mid-run failed on 120 files that vanished (the live writer, §1 of unresolved); the final pass has 0 errors only because the incremental re-run read what existed then.

## 6. Self-audit (the ten questions)

1. **Files lost / overwritten / changed?** None by me. 1,562 sampled hashes match; tracked set verified complete; the only existing file I edited is `README.md` (backed up, hash recorded). A sweep for files modified since the session began found three other changes, all by another process: `stage_repo/` (new commits in the nested repo), root `.pytest_cache/v/cache/{lastfailed,nodeids}`, and one `.pyc` in `PAKDD2027_AUDIT_20261112/env`. I did not run pytest.
2. **Raw datasets preserved?** Yes: `data/raw`, `data/ohlcv`, `external/` were only read; samples re-hashed identical.
3. **Canonical results intact?** Yes for everything sampled and for the released P2 package and tracked files in full. `paper_outputs/*` frozen releases were sampled (300 of 17,844), not exhaustively re-hashed.
4. **Experiment-to-result mapping ambiguous?** It was ambiguous *before* (§ four "Paper 2" labels); nothing was relabelled and the ambiguity is now documented, not resolved.
5. **Paths repaired or documented?** No path changed, so no repair was needed. The hardcoded-path exposure is documented.
6. **Anything broken?** Not by this change. Pre-existing: the chunk of V8.1 tests was not run, so I cannot say it passes.
7. **Raw / code / experiments / results / manuscripts separated?** Largely already (core tree). Release packages mix evidence, code and manuscripts internally; that is untouched by design.
8. **Can the original structure be restored?** Trivially: it was never altered. `ROLLBACK.md` covers the README edit and the added directory.
9. **Easier to navigate?** Modestly: the map, inventory and README pointer help. The root still has 115 entries; I did not make it shorter, and I'm not claiming I did.
10. **Unsupported validation claims?** I tried not to make any: "validated" appears only next to the checks listed in §5. One earlier claim of mine (that `pit-h5` is a copy of the PIT benchmark repo) was checked and corrected: it is a superset.
