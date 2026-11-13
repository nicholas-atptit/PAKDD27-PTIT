# Reproducibility — what runs from this repository, and what does not

This document is the missing third-party reproducibility guide. It was written by
executing the repository, not by reading it.

**Verdict in one sentence:** every *reported headline number* is recomputable from the
files in this repository, but **none of the code runs as shipped** — the test suite
cannot even be collected — and 11 derived tables that the code and tests require are
absent without being listed in the exclusion register.

Read [`DATA_AVAILABILITY.md`](DATA_AVAILABILITY.md) for the licensing position on the
withheld market data and disclosure documents.

---

## 1. Environment

The only pin source that exists is `environments/ENVIRONMENT_MANIFEST.json`.
`configs/*.json` contain **no** package pins — they are analysis configuration, not
environment configuration. The README's `environments/requirements-repo.txt` **does
not exist**.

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

All 12 pins were verified installed at exactly these versions during this audit.

### Install steps

There is no requirements file, so build one:

```bash
python3.13 -m venv .venv
. .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install \
  "pandas==3.0.1" "numpy==2.2.6" "scipy==1.16.1" "pyarrow==23.0.1" \
  "matplotlib==3.10.5" "pypdf==6.14.2" "Pillow==11.3.0" "pypdfium2==5.14.0" \
  "requests==2.32.4" "beautifulsoup4==4.13.5" "openpyxl==3.1.5" "pytest==9.0.2"
```

Two warnings from the manifest:

- `vendor_paths` and `arrow_module` are **absolute `K:\` paths** into the author's sealed
  release. They are provenance records, not install instructions. A third party cannot
  use them. `pip install pyarrow==23.0.1` is the intended substitute.
- `src/common.py` unconditionally does
  `sys.path.insert(0, .../vendor313)` and `sys.path.insert(0, .../vendor)`. Because
  those paths do not exist here, this is a silent no-op — it does not raise, but it also
  does not do what the manifest's `import_order_fix` note describes.

---

## 2. What actually happens when you run the shipped commands

### 2.1 Tests — cannot be collected

```bash
python -m pytest tests/ -q
```

```
ERROR collecting tests/test_e4.py
  tests\test_e4.py:1: in <module>
      from common import *
E   ModuleNotFoundError: No module named 'common'

ERROR collecting tests/test_finalization.py
  tests\test_finalization.py:1: in <module>
      from common import *
E   ModuleNotFoundError: No module named 'common'

!!!!! Interrupted: 2 errors during collection !!!!!
2 errors in 0.28s
```

**Cause:** `tests/conftest.py` inserts `ROOT/'scripts'` on `sys.path`, but this repository
ships the code as `src/`. The tests were never re-pointed at the new directory name.

Fixing that alone is not enough. `src/common.py` line 7 executes at import time:

```python
CFG = json.loads((ROOT/'config/run_v1.json').read_text(encoding='utf-8'))
```

The repository ships `configs/` — plural. There is **no `config/` directory**. So the
next error is:

```
FileNotFoundError: [Errno 2] No such file or directory: '.../repo/config/run_v1.json'
```

`configs/` is a byte-identical copy of the sealed `config/` except for an added
`configs/policy/` subdirectory, so a reader can recover by copying it. The repository
does not tell them to.

### 2.2 `python src/run_validation.py`

```
Traceback (most recent call last):
  File ".../src/validation/run_validation.py", line 7, in <module>
    from common import *
ModuleNotFoundError: No module named 'common'
```

`run_validation.py` executes by path, so `src/` is not on `sys.path`. Even with
`PYTHONPATH=src` it then fails with the `config/run_v1.json` error above.

### 2.3 `python src/reproduce_check.py`

```
Traceback (most recent call last):
  File ".../src/validation/reproduce_check.py", line 2, in <module>
    from common import *
ModuleNotFoundError: No module named 'common'
```

With the import graph and `config/` repaired, the *next* blocker is structural rather
than data-related:

```
FileNotFoundError: [Errno 2] No such file or directory: '.../logs/repeat_initial_report.log'
```

`reproduce_check.py` and `run_validation.py` both open files under `logs/` for writing.
The repository ships no `logs/` directory and no code creates it. Create it yourself:

```bash
mkdir -p logs
```

### 2.4 `python src/run_e4.py`

Fails in `common.py` at the `config/` step. After every structural repair described in
§4 it proceeds to read `inputs/HUMAN_AI_LABEL_COMPARISON.csv`, then
`RECOVERED_DOCUMENT_REVIEW.csv` — the latter is **not in this repository**.

---

## 3. Test results, with the reason for every failure

The headline problem is that the shipped suite indexes the **sealed release's flat
directory layout** (`ROOT/'MATCHED_EVENT_COMPARISON.csv'`, `ROOT/'outputs/...'`,
`ROOT/'inputs/...'`, `ROOT/'config/...'`) while this repository redistributes the same
tables under semantic subdirectories (`results/final/`, `data/processed/`,
`data/final_cohort/`, `evidence/provenance/`, `configs/`). The tests were not adapted.

Four configurations were run. All in an isolated copy under a temp directory; the staged
repository was never written to.

| # | Configuration | Collected | Passed | Failed | Errors | Skipped |
|---|---|---:|---:|---:|---:|---:|
| 1 | As shipped (`pytest tests/ -q`) | 0 | 0 | 0 | **2** | 0 |
| 2 | `PYTHONPATH=src` | 0 | 0 | 0 | **2** | 0 |
| 3 | `PYTHONPATH=src` + `config/` materialised | 0 | 0 | 0 | **2** | 0 |
| 4 | Full layout repair (§4) | **52** | **38** | **12** | **2** | **0** |

Configurations 1–3 all abort during **collection**, so they report no test outcomes at
all — not "0 failed" but "nothing ran".

### 3.1 Configuration 3 error

```
ModuleNotFoundError: No module named 'e4_registry'
ModuleNotFoundError: No module named 'final_analysis'
```

The tests import **flat module names** (`from e4_registry import fact_decision`,
`from final_analysis import FINAL, B0`, `from vdq import estimands`). `src/` nests those
same modules inside subpackages (`src/event_registry/e4_registry.py`,
`src/statistical_analysis/final_analysis.py`) and ships **zero `__init__.py` files**.
`src/vdq_pkg_init.py` is a six-line docstring stub, not an importable `vdq` package.

### 3.2 Configuration 4 — the 14 non-passing tests, attributed

After repair, every remaining failure traces to a **missing input file**. **Zero**
failures are logic errors or assertion failures on present data.

| Cause | n | Tests | First missing artefact |
|---|---:|---|---|
| Licensed market data | 3 | `test_valid_reference_and_observation_clock` (error), `test_independent_event_outcome_reproduction` (error), `test_common_window_values_recomputed_from_observed_prices` | `outputs/E4_PRICE_PATH_OBSERVATIONS.parquet`, `outputs/B0_RECONSTRUCTED_PATHS.parquet` |
| Third-party document bytes | 4 | `test_source_document_bytes_and_mapping`, `test_all_original_recovered_documents_reviewed`, `test_report_regeneration_handles_existing_numeric_enrichment_columns`, `test_later_context_does_not_masquerade_as_exact_initial_source` | `RECOVERED_DOCUMENT_REVIEW.csv`, `SOURCE_TO_EVENT_LINEAGE.csv` |
| Unregistered omission | 7 | `test_probability_weights_and_nonprobability_separation`, `test_historical_baseline_consistency`, `test_all_b0_paths_are_reconstructed_without_editing_saved_outcomes`, `test_boolean_path_counts_partition_pairs_without_bitwise_object_error`, `test_missing_id_count_units_do_not_confuse_invalid_pairs_with_false_economic_matches`, `test_independent_human_reference_fields_stay_blank`, `test_claim_categories_and_all_referenced_artifacts_exist` | `E4_PROBABILITY_SAMPLE_REASSESSMENT_176.csv`, `HISTORICAL_BASELINE_CONSISTENCY.csv`, `HISTORICAL_PATH_RECONSTRUCTION_CHECK.csv`, `MATCHED_COMPARISON_SUMMARY.csv`, `E4_HISTORICAL_BLANK_ID_REPAIR.csv`, `E4_FRESH_INDEPENDENT_SAMPLE.csv`, `CLAIM_EVIDENCE_MATRIX.csv` |

The 38 that pass include substantive logic tests — `test_missing_pair_not_matching`,
`test_reciprocal_q5_and_transitivity`, `test_proposals_and_petitions_never_qualify_as_realized`,
`test_completion_only_never_retains_uncompleted_signed_commitment`,
`test_km_ties_risk_sets_and_no_tail_extrapolation`, `test_boundaries_strictly_later_and_rebuilt`,
`test_source_family_follows_actual_subject_not_generic_title`,
`test_ablation_universe_and_matched_denominators_are_explicit`,
`test_harmonized_family_display_preserves_counts_and_does_not_change_registry`,
`test_ablation_universe_and_matched_denominators_are_explicit`, and others. **The
research logic is sound and testable; the packaging is what is broken.**

### 3.3 `run_validation.py` across all four suites

`run_validation.py` orchestrates four suites. After repair, on this author machine:

```
{'suite': 'E4',                        'tests': 52, 'failures': 12, 'errors': 2}
{'suite': 'HISTORICAL',                'tests': 19, 'failures': 0,  'errors': 0}
{'suite': 'HUMAN_INTEGRATION',         'tests': 31, 'failures': 0,  'errors': 0}
{'suite': 'SOURCE_RECONCILIATION_COPY','tests': 33, 'failures': 0,  'errors': 0}
```

**Only the E4 suite belongs to this repository.** The other three are read from
`configs/run_v1.json`, which pins absolute paths into three *separate* releases:

```
K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_DATA_VALIDITY_EXPERIMENTS_20261101T104910\tests
K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_HUMAN_LABEL_INTEGRATION_20261102T094734\tests
K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_SOURCE_ONTOLOGY_RECONCILIATION_20261102T120436\tests
```

Those 83 passing tests are **not reproducible from this repository** — they passed only
because the author's sealed releases exist at those `K:` paths. On a fresh clone they
cannot resolve at all.

---

## 4. The exact repair that reaches 38/52

Performed in a throwaway copy. Reproduce it if you want to verify the tests yourself.

```bash
# 0. copy the repo somewhere writable
cp -r stage_repo /tmp/repro && cd /tmp/repro

# 1. common.py needs config/ (repo ships configs/)
cp -r configs config

# 2. rebuild the flat scripts/ tree the tests and 3 modules expect
mkdir -p scripts/vdq
cp src/common.py src/run_e4.py src/run_finalization.py scripts/
cp src/event_registry/*.py src/outcome_construction/*.py \
   src/statistical_analysis/*.py src/validation/*.py src/ingestion/*.py scripts/
cp src/canonicalization/{io,pipeline,price_qc}.py scripts/vdq/
cp src/eligibility/{lexicon,reference_labels,registry_qc}.py scripts/vdq/
cp src/statistical_analysis/estimands.py scripts/vdq/
cp src/vdq_pkg_init.py scripts/vdq/__init__.py

# 3. conftest already points at scripts/ -- leave it
# 4. logs/ is opened for write by reproduce_check.py and run_validation.py
mkdir -p logs

# 5. tests read the sealed FLAT layout; materialise it by basename from repo files
python scripts/repo_repro/build_flat_harness.py /tmp/repro /tmp/repro /tmp/repro/map.json

python -m pytest tests/ -q
```

Result: **38 passed, 12 failed, 2 errors.**

This is a substantial amount of work that no third party could be expected to
reverse-engineer. It is the single most important defect in the package.

---

## 5. What IS reproducible — the five reported numbers

All five were recomputed from repository files only. **All five match exactly.**

Inputs: `data/processed/final_cohort/FINAL_EVENT_LEVEL_OUTCOMES.csv`,
`data/processed/final_cohort/FINAL_EVENT_REGISTRY.csv`,
`data/processed/matched_events/MATCHED_EVENT_COMPARISON.csv`,
`data/processed/sensitivity/FINAL_QC_ABLATIONS.csv`,
`data/final/SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv`,
`results/sensitivity/ABLATION_MATCHED_PATH_DETAILS.csv`.

| Claim | Claimed | Recomputed | |
|---|---|---|---|
| (a) Final cohort | 34 events / 27 securities / 4 markets | **34 / 27 / 4** (Indonesia, Malaysia, Thailand, Vietnam) | ✅ |
| (b) Median MRL | −16.9953 % | **−16.9953 %** (`-0.16995324409356288`) | ✅ |
| (b) Mean MRL | −16.5791 % | **−16.5791 %** (`-0.16579051492937452`) | ✅ |
| (b) Q25 | −25.1504 % | **−25.1504 %** | ✅ |
| (b) Q75 | −2.7148 % | **−2.7148 %** | ✅ |
| (c) Matched pairs | 18 pairs / 14 securities | **18 / 14** (all `membership=MATCHED`, 18 distinct underlying events) | ✅ |
| (d) Ablation sizes | 56/38/34/34/34/32 | **56 / 38 / 34 / 34 / 34 / 32** | ✅ |
| (e) Episodes vs events | 33 episodes / 34 event ids | **33 / 34** | ✅ |

MRL values are stored as **fractions**, not percent — multiply by 100 to compare
against the manuscript.

The 34→33 gap is a single shared episode: `SEC-4b2f559ab8f407c2d5d0eba5|2025-08-22`
carries two TPIPL event ids (`V9EVT-5928ab7bdb9fd4c1aa8cfada`,
`V9EVT-770f8f78b970ccbd1b6f6fb6`) — the two TPIPL judgments sharing one price path,
exactly as the manuscript states.

Four further checks also passed:

- `final_mrl − historical_mrl == paired_mrl_delta` for all 18 pairs (max residual 8.3 × 10⁻¹⁷).
- Ablation `matched_records` and `mean_paired_mrl_delta` reproduce from
  `ABLATION_MATCHED_PATH_DETAILS.csv` for all 6 conditions.
- `recovered_before + censored_before + at_risk_start == n` for all 16 rows across
  horizons 1/2/5/10/20/40/60/100.
- `outcome_eligible=true` on exactly 34 of 359 registry rows; the 2
  `FINAL_STRICT_SOURCE_CONFIRMED` rows are both inside the main cohort.

To reproduce:

```bash
python scripts/repo_repro/recompute_five.py <repo-root>
python scripts/repo_repro/derived_checks.py  <repo-root>
```

---

## 6. Blockers, named

### 6.1 Licensed market data (disclosed)

Correctly withheld, correctly documented, with hashes and a rights-based acquisition route
in `DATA_AVAILABILITY.md`.

| File | Bytes | SHA-256 |
|---|---:|---|
| `E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet` | 14,398,748 | `841c5d7331b26d658f136b950a571e2139129e2ce882a855b9935deb45be9a93` |
| `outputs/E4_PRICE_PATH_OBSERVATIONS.parquet` | 313,059 | `89c72aeae5f767735ebc8c69b7c58edcde2121dbde4cd01fa4cfc62aeb837c15` |
| `outputs/B0_RECONSTRUCTED_PATHS.parquet` | 62,943 | `6ce4f17aa12375cccf4d7a2f740e9ef2f7ddec3efbe8a5924ceacacbae8edc3d` |

Upstream: `FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet` (14,249,923 bytes,
`f357219c8483e2564f52c75c70d2dd6333b0a8550d217857e420227293c93848`), plus a Yahoo SCB
overlay CSV at `V6/raw_acquisition/prices/yahoo_chart/Thailand/SEC-a6e2fb0f72c7ab6ba0a455e9.csv`.
Neither ships. **To reproduce price-derived results you need your own HOSE/IDX/SET/Bursa
entitlement.**

### 6.2 Third-party disclosure bytes (disclosed)

314 files: `evidence/documents/` (115), `evidence/text/` (115), `evidence/pages/` (19),
`evidence/acquisition/` (65). Manifest with hashes and URLs ships;
`DATA_AVAILABILITY.md` §3 documents verified retrieval patterns per exchange.

### 6.3 Derived tables absent *without disclosure* ⚠️

Eleven tables that the code and tests require are **in the sealed release but not in this
repository**, and **none of them appears in `EXCLUSION_REGISTER.csv`**. The register has
849 rows and covers exactly 458 duplicates + 314 third-party + 74 build + 3 licensed. These
eleven are silently dropped.

| File | Bytes in sealed release | Read by |
|---|---:|---|
| `RECOVERED_DOCUMENT_REVIEW.csv` | 173,441 | `e4_registry.py`, `build_chronology.py`, `report_e4.py`, `final_analysis.py`, `make_final_figures.py`, `evaluate_e4.py`, `audit_requirements.py`, `build_author_handoff.py` |
| `SOURCE_TO_EVENT_LINEAGE.csv` | 99,466 | `audit_final_completion.py`, `repeat_final.py` |
| `outputs/E4_PROBABILITY_SAMPLE_REASSESSMENT_176.csv` | 103,211 | `reproduce_check.py` |
| `outputs/E4_NONPROBABILITY_TRACING_REVIEW.csv` | 33,617 | `reproduce_check.py` |
| `outputs/E4_FRESH_INDEPENDENT_SAMPLE.csv` | 26,161 | `repeat_final.py` |
| `outputs/HISTORICAL_BASELINE_CONSISTENCY.csv` | 2,792 | `reproduce_check.py` |
| `outputs/HISTORICAL_PATH_RECONSTRUCTION_CHECK.csv` | 42,398 | `repeat_final.py` |
| `outputs/MATCHED_COMPARISON_SUMMARY.csv` | 582 | `repeat_final.py` |
| `outputs/CLAIM_EVIDENCE_MATRIX.csv` | 8,338 | `audit_final_completion.py` |
| `outputs/E4_UNDERLYING_EVENT_MATCHED_EFFECTS.csv` | 53,706 | `reproduce_check.py`, tests |
| `outputs/E4_HISTORICAL_BLANK_ID_REPAIR.csv` | 173,976 | `reproduce_check.py`, tests |

Note that `E4_UNDERLYING_EVENT_MATCHED_EFFECTS.csv` and `E4_FRESH_INDEPENDENT_SAMPLE.csv`
are **not** licensed price data and carry no obvious republication restriction — they are
derived aggregates. Their omission is not explained by the licensing rationale in
`DATA_AVAILABILITY.md`.

### 6.4 Structural blockers

| Missing | Needed by | Consequence |
|---|---|---|
| `config/` | `src/common.py` line 7 (at import time) | **Nothing imports at all** |
| `scripts/` | `tests/conftest.py`, `reproduce_check.py` L22, `repeat_final.py` L11, L24 | Tests uncollectable; orchestration broken |
| `src/**/__init__.py` | 23 of 32 modules use flat imports; 26 of 32 fail to import | Import graph unresolvable |
| `src/vdq/` | 7 `from vdq import ...` sites | `vdq` package does not exist |
| `logs/` | `reproduce_check.py`, `run_validation.py` | Write-mode open fails |
| `environments/requirements-repo.txt` | README quick-start | Documented install fails |
| `CITATION.cff`, `LICENSE`, `manifest/`, `REPRODUCIBILITY.md` (this file fills the last gap) | README | Broken links in the entry document |

Additionally `src/canonicalization/io.py` hardcodes:

```python
ROOT = Path(r"K:/VSEF NEW PAPER")
```

and derives `PANEL`, `REL`, `A32B`, `A32D`, `V6` from it. No clone at any other path can
execute the price-data layer, regardless of entitlements.

### 6.5 Documentation accounting does not reconcile

`DATA_AVAILABILITY.md` §5 gives 302 + 314 + 3 + 458 + 74 = **1151** files across its rows
but states a release total of **1074**. The exclusion register has **849** rows. The sealed
tree has **1073** files (1072 checksum lines). Three mutually inconsistent totals make the
provenance accounting unverifiable at the level of detail the document claims.

The README's `114-test` figure is likewise unobservable: this repository's `tests/` holds
52 tests, and no combination of the shipped suites yields 114 (52 + 19 + 31 + 33 = 135).

---

## 7. What a third party can and cannot do

### ✅ Can do, today, with no additional data

- Read and audit the complete analysis logic in `src/` — all 31 module counterparts are
  **byte-identical** to the sealed release's `scripts/`, and `src/vdq_pkg_init.py` is a
  byte-identical copy of `scripts/vdq/__init__.py` under a different name and location.
- Compile all 32 modules (`python -m compileall src` → 0 syntax errors).
- Verify all five headline numbers, plus five further checks (paired-delta identity,
  ablation denominators, survival risk-set partition, registry eligibility count,
  strict-source subset), from
  `data/` and `results/`.
- Verify the 2-of-34 strict-source-confirmation claim and the 34-vs-33 episode
  discrepancy.
- Inspect all 6 figures and their exact source CSVs in `results/figures/`.
- Read the human-review workbook `data/metadata/label.xlsx` (with `adjudicator` column
  empty, which is the H4 `NOT_ESTABLISHED` evidence).
- Read every exclusion decision in `audit/independent_review/records/EXCLUSION_REGISTER.csv`.

### ⚠️ Can do only after manual repair

- Run the test suite: 38 of 52 pass, but only after §4.
- Import any `src/` module.

### ❌ Cannot do without licensed data + the 11 omitted tables

- Run `run_e4.py`, `run_finalization.py`, `reproduce_check.py`, or `run_validation.py`
  to completion.
- Regenerate `E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet` or any price-path file.
- Re-derive any MRL from raw prices. The MRL values can be *checked* against stored
  outcomes, but not *recomputed* from prices.
- Reach 52/52 tests.

---

## 8. Prioritised fixes

1. **Rename `configs/` → `config/`, or change `src/common.py` line 7.** Nothing imports
   without this. One-line change.
2. **Point `tests/conftest.py` at `src/` and add `src/**/__init__.py`** (or flatten `src/`
   to match the flat imports). Without this the suite cannot be collected.
3. **Ship or remove `logs/` handling.** Add `mkdir(parents=True, exist_ok=True)` before the
   `open('w')` calls in `reproduce_check.py` and `run_validation.py`.
4. **Publish `environments/requirements-repo.txt`** with the 12 pins.
5. **Either ship the 11 omitted tables or add them to `EXCLUSION_REGISTER.csv`** with a
   stated reason. Silent omission is the worst option: it converts a licensing constraint
   into an apparent integrity problem.
6. **Make `src/canonicalization/io.py` relative**, or document it as an author-only module
   and gate it behind an env var.
7. **Reconcile the file accounting** in `DATA_AVAILABILITY.md` §5 and remove or correct the
   `114-test` claim.
8. **Ship `REPRODUCIBILITY.md`, `CITATION.cff`, `LICENSE`** — the README links all three.

---

## 9. How this was tested

Everything above was run in isolated copies under `%LOCALAPPDATA%\Temp\`
(`repo_repro_test`, `repo_repro_fix`, `repo_recon`, `harness`). **Neither the staged
repository nor the sealed release was written to.** Interpreter:
`K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/env/pakdd2027-repro/Scripts/python.exe`
(CPython 3.13.5). No packages were installed; no system Python was modified.

Harness scripts: `scripts/repo_repro/build_flat_harness.py`,
`recompute_five.py`, `derived_checks.py`, `classify_tests.py`, `emit_report.py`.
Machine-readable register: `outputs/repro_from_repo.json`.
