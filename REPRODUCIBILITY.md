# Reproducibility — what runs from this repository, and what does not

Written by executing the repository, not by reading it. Every command below was run on
CPython 3.13.5 with the pinned environment; every number is measured.

**Verdict in one sentence:** all five headline statistics reproduce exactly from files in
this repository, 45 of 52 shipped tests pass without any manual repair, and the 7 that fail
fail *only* because they open the licensed price panel or a third-party PDF — both
deliberately withheld for licensing reasons. The full pipeline cannot be re-executed here,
and that limit is structural, not repairable.

Some detail matters more than the headline, so read §2 before quoting a pass count.

---

## 0. Which tree holds the pipeline

This repository carries the whole PAKDD corpus, not one release. The **runnable pipeline** is
the sealed release:

```
paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/
```

Everything below that refers to `tests/`, `scripts/`, `config/`, `inputs/`, `outputs/` is
relative to **that** directory. For example:

```bash
cd paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z
python -m pytest tests/ -q
```

The other release directories are historical generations kept for provenance and lineage. Some
(the three sibling suites named in §2.1) are inputs to the 135-test validation run and are now
**present in this repository** — so that suite is reproducible here in a way it was not when
only one release was published. See §2.1.

Absolute `K:\VSEF NEW PAPER` references inside the frozen code are redirected, not edited:

```bash
export PAKDD27_DATA_ROOT=/path/to/your/entitled/copy    # see scripts/pakdd_paths.py
```

---

## 1. Environment

`paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/environments/ENVIRONMENT_MANIFEST.json` is the release's own record.
`paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/environments/requirements-repo.txt` is a pip-installable pin set built from it.

| Component | Pin |
|---|---|
| CPython | 3.13.5 |
| pandas | 3.0.1 |
| numpy | 2.2.6 |
| scipy | 1.16.1 |
| pyarrow | 23.0.1 |
| matplotlib | 3.10.5 |
| pypdf | 6.14.2 |
| Pillow | 11.3.0 |
| pypdfium2 | 5.14.0 |
| requests | 2.32.4 |
| beautifulsoup4 | 4.13.5 |
| openpyxl | 3.1.5 |
| pytest | 9.0.2 |
| cryptography | 46.0.5 |

**`cryptography` is a real gap in the release.** It is absent from
`ENVIRONMENT_MANIFEST.json`, but the source-document reader cannot open 2 of the 95 PDFs
without it (they are AES-encrypted). A clean install from the manifest alone will fail on
those two documents. It is included in `paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/environments/requirements-repo.txt` and flagged here so nobody
has to rediscover it.

```bash
python3.13 -m venv .venv
. .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/environments/requirements-repo.txt
```

---

## 2. Test suite, measured

```bash
python -m pytest tests/ -q
```

```
45 passed, 5 failed, 2 errors
```

Run in an isolated copy, never in the repository or the sealed release. (This matters
— see §4.4.)

The 7 non-passing tests are exactly the licensing boundary:

| Missing input | n tests | Why it is absent |
|---|---:|---|
| `outputs/E4_PRICE_PATH_OBSERVATIONS.parquet` | 2 | derived per-observation closes from the licensed series |
| `outputs/B0_RECONSTRUCTED_PATHS.parquet` | 2 | same |
| `E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet` | 1 | licensed exchange price series |
| `evidence/documents/*.pdf` | 2 | third-party disclosure, not licensed for republication |

**Zero failures are logic errors or assertion failures on data that is present.** Every one
is a `FileNotFoundError` naming one of the four withheld paths. Verified by extracting the
missing path from each traceback.

The 45 that pass include the substantive statistical logic: `test_missing_pair_not_matching`,
`test_reciprocal_q5_and_transitivity`,
`test_proposals_and_petitions_never_qualify_as_realized`,
`test_completion_only_never_retains_uncompleted_signed_commitment`,
`test_km_ties_risk_sets_and_no_tail_extrapolation`,
`test_boundaries_strictly_later_and_rebuilt`,
`test_source_family_follows_actual_subject_not_generic_title`,
`test_ablation_universe_and_matched_denominators_are_explicit`,
`test_harmonized_family_display_preserves_counts_and_does_not_change_registry`.

### 2.1 The full 135-test validation run — now reproducible here

`scripts/run_validation.py` orchestrates four suites (52 + 19 + 31 + 33 = 135). It resolves the
three sibling suites through absolute paths pinned in `config/run_v1.json`:

```
paper_outputs/PAKDD2027_DATA_VALIDITY_EXPERIMENTS_20261101T104910/tests
paper_outputs/PAKDD2027_HUMAN_LABEL_INTEGRATION_20261102T094734/tests
paper_outputs/PAKDD2027_SOURCE_ONTOLOGY_RECONCILIATION_20261102T120436/tests
```

**All three trees are included in this repository**, so those 83 tests now run from a clone.
Measured:

| Suite | Tests | Pass | Fail/Error |
|---|---:|---:|---:|
| E4 | 52 | **45** | 5 failed + 2 errors |
| HISTORICAL | 19 | **19** | 0 |
| HUMAN_INTEGRATION | 31 | **31** | 0 |
| SOURCE_RECONCILIATION_COPY | 33 | **33** | 0 |
| **Total** | **135** | **128** | **7** |

`run_validation.py` exits non-zero because it asserts every suite returns 0, and the E4 suite
carries the seven licensed-data failures. That is the correct behaviour, not a defect: the
assertion is doing its job.

**This corrects an earlier claim.** In a prior single-release publication the same 83 tests were
reported as not reproducible, because the sibling trees were not published. With the full corpus
included, they are. The earlier statement was true of that repository; it is not true of this one.

## 3. The five headline numbers — all reproduce exactly

Recomputed from repository files only, no licensed input:

| Claim | Claimed | Recomputed | |
|---|---|---|---|
| Final cohort | 34 events / 27 securities / 4 markets | **34 / 27 / 4** | OK |
| Median MRL | −16.9953 % | **−16.9953 %** | OK |
| Mean MRL | −16.5791 % | **−16.5791 %** | OK |
| Q25 / Q75 | −25.1504 % / −2.7148 % | **−25.1504 % / −2.7148 %** | OK |
| Matched pairs | 18 pairs / 14 securities | **18 / 14** | OK |
| Ablation sizes | 56/38/34/34/34/32 | **56 / 38 / 34 / 34 / 34 / 32** | OK |
| Episodes vs events | 33 episodes / 34 event ids | **33 / 34** | OK |

MRL is stored as a **fraction**. Multiply by 100 to compare with the manuscript.

Five further checks also hold:

- `final_mrl − historical_mrl == paired_mrl_delta` for all 18 pairs (max residual 8.3e−17).
- Ablation `matched_records` and `mean_paired_mrl_delta` reproduce for all 6 conditions.
- `recovered_before + censored_before + at_risk_start == n` for all 16 horizon rows (1/2/5/10/20/40/60/100).
- `outcome_eligible == true` on exactly 34 of 359 registry rows.
- The 34→33 gap is one shared episode: `SEC-4b2f559ab8f407c2d5d0eba5|2025-08-22` carries
  two TPIPL event ids (`V9EVT-5928ab7bdb9fd4c1aa8cfada`, `V9EVT-770f8f78b970ccbd1b6f6fb6`).

### 3.1 Two filters that silently give wrong answers

This is the most common way to misread these artifacts, so it is stated bluntly.

`FINAL_EVENT_LEVEL_OUTCOMES.csv` has **418 rows, not 34** — it pools thirteen pipeline
conditions. You must filter:

```python
f = d[d.condition == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"]   # 34 rows
```

`MATCHED_EVENT_COMPARISON.csv` has **25 `MATCHED` rows, but only 18 are source-linked**. The
other 7 are same-record measurement diagnostics and are reported separately. Use exact
equality:

```python
src = mc[(mc.membership == "MATCHED") &
         (mc.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT")]     # 18 rows
```

`str.contains("SOURCE")` also matches `SAME_RECORD_MEASUREMENT_DIAGNOSTIC_NO_SOURCE_LINK` and
doubles your sample. `READY_FOR_SUPERVISOR/scripts_and_configs/reproduction_commands.md` §2 and §3 in
`READY_FOR_SUPERVISOR/scripts_and_configs/` run both correctly and print the expected values.

---

## 4. What cannot be executed, and why

### 4.1 Licensed market data — disclosed, not a defect

| File | Bytes | SHA-256 |
|---|---:|---|
| `E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet` | 14,398,748 | `841c5d7331b26d658f136b950a571e2139129e2ce882a855b9935deb45be9a93` |
| `outputs/E4_PRICE_PATH_OBSERVATIONS.parquet` | 313,059 | `89c72aeae5f767735ebc8c69b7c58edcde2121dbde4cd01fa4cfc62aeb837c15` |
| `outputs/B0_RECONSTRUCTED_PATHS.parquet` | 62,943 | `6ce4f17aa12375cccf4d7a2f740e9ef2f7ddec3efbe8a5924ceacacbae8edc3d` |

Upstream: `FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet` (14,249,923 B,
`f357219c8483e2564f52c75c70d2dd6333b0a8550d217857e420227293c93848`). To redo any
price-derived computation you need your own HOSE/IDX/SET/Bursa entitlement. See
`DATA_AVAILABILITY.md`.

### 4.2 Third-party disclosure bytes — disclosed

314 files: `evidence/documents/` (115), `evidence/text/` (115), `evidence/pages/` (19),
`evidence/acquisition/` (65). The manifest with hashes and original URLs ships, so each can
be re-fetched and verified without this repository redistributing it.

### 4.3 Modules that address earlier pipeline generations

`scripts/vdq/io.py` reads `paper2_final_submission`, `paper2_primary_shock_recovery_a32b`
and `asean_event_recovery_v6_full_coverage` — earlier generations, not redistributed. Its
`ROOT` is now overridable:

```bash
export PAKDD27_DATA_ROOT=/path/to/your/entitled/copy
```

Without that variable the module keeps the original author path and will not resolve on a
clone. It is a documented author-only path, not a silent failure.

### 4.4 Four artifacts are regenerable rather than frozen

Running the suite inside the repository mutates files: the report-enrichment path rewrites
`RECOVERED_DOCUMENT_REVIEW.csv` (appending 14 columns), and also
`E4_EVENT_LEVEL_IMPACT_ATTRIBUTION.csv`, `BASELINE_VS_E4_RESULTS.csv` and
`outputs/REPORT_BUILD_RECEIPT.json`. **Never run the pipeline inside the repository or the
sealed release.** Work on a copy. `audit/independent_review/scripts/verify_mirror.py` detects such drift and can
repair it from the sealed release.

---

## 5. Package integrity

```bash
cd READY_FOR_SUPERVISOR
python - <<'PY'
import hashlib
bad = n = 0
for line in open("SHA256SUMS.txt", encoding="utf-8"):
    h, rel = line.strip().split("  ", 1); n += 1
    if hashlib.sha256(open(rel, "rb").read()).hexdigest() != h:
        print("MISMATCH", rel); bad += 1
print(f"{n} files, {bad} problems")
PY
```

Expected: 49 files, 0 problems. Verified after a fresh clone.

**Why this required a fix.** An earlier revision used `* text=auto eol=lf`. Every hash here
is computed over bytes on disk, so a clone received different bytes and 24 of 49 entries
failed. `.gitattributes` now sets `* -text`: files are stored and checked out byte-for-byte.

### 5.1 File accounting reconciles exactly

`audit/independent_review/records/EXCLUSION_REGISTER.csv` is generated from the same
decision that produced this repository, and its invariant is asserted in code:

```
221 included + 853 registered-as-not-included = 1,074 sealed-release files   PASS
```

Every one of the 853 rows carries category, publication status, bytes, SHA-256 and an access
route. Zero rows are UNCLASSIFIED. The 4 `RELOCATED_NOT_EXCLUDED` rows are files that *are*
included, at a different path (`archival/release_manifests/`, `environments/`, `docs/`).

---

## 6. Running the suite safely

```bash
cp -r . /tmp/repro && cd /tmp/repro      # never in place
rm -rf .git
python -m pytest tests/ -q --basetemp=/tmp/_t
```

`tests/conftest.py` sets `sys.dont_write_bytecode = True`, so no `.pyc` is written. That does
**not** protect against the report-regeneration writes described in §4.4.

---

## 7. Summary of what a reviewer can establish

| Question | Answer |
|---|---|
| Can every reported statistic be checked? | **Yes** — all from `data/processed/` and the canonical CSVs |
| Does the test suite run without repair? | **Yes** — 45/52, remaining 7 blocked only by licensing |
| Can the pipeline be re-executed end to end? | **No** — needs an entitled price panel and the source PDFs |
| Are the 135 tests reproducible from here? | **No** — 83 of them belong to three sibling releases |
| Is the packaging byte-exact? | **Yes** — 49/49 supervisor hashes verify after a fresh clone |
| Does file accounting reconcile? | **Yes** — 221 + 853 = 1,074, asserted in code |
