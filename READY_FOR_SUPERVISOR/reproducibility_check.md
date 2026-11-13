# Phase 2 — Reproducibility and consistency audit

Executed 2026-11-12. Authorised under section H of the author instructions.

| Item | Value |
|---|---|
| Release audited (read-only) | `paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z` |
| Reproduction copy | `reproduced_outputs/run1_workspace` (additive, config path-substituted) |
| Environment | `env/pakdd2027-repro` — CPython **3.13.5**, pandas **3.0.1**, numpy **2.2.6**, pyarrow **23.0.1**, scipy 1.16.1, pytest 9.0.2, matplotlib 3.10.5, openpyxl 3.1.5, pypdf 6.14.2, Pillow 11.3.0, requests 2.32.4, bs4 4.13.5, pypdfium2 5.14.0, **+cryptography 46.0.5** |
| Pipeline command | `scripts/run_finalization.py` — 7 `Execute` stages then `Finalize` stages; all reached completion |
| Result | **PASS** — `Final requirement verification True`; 1,064 files, 0 missing/unexpected/changed; preservation `pass_check: True` over 5,558 files |
| Tests | **135 / 135 pass** — 52 E4 + 19 historical + 31 human-integration + 33 source-reconciliation, all four suites `exit_code 0` in the pipeline run (`logs/pipeline_run_validation_ALLPASS_1206.log`) |
| Repeatability | `repeat_final.py` — `Final fresh repeat pass=True` (deterministic re-run) |

> **Caveat on the stored receipt.** `logs/TEST_EXECUTION_RECEIPT.json` in the reproduction
> copy currently records `pass_check: false`, and the shipped `run_validation.py` now exits 1
> when invoked on this host. That state was produced by a **later standalone re-run of
> `run_validation.py` by the auditor**, not by the pipeline. The pipeline's own validation stage
> at 12:06 recorded all four suites passing (52/19/31/33 = 135, zero failures, zero errors).
> The later failure is a `PermissionError` creating pytest's `tmp_path` under this host's
> `%TEMP%` — it occurs at fixture setup, before any test body runs. Re-running the same test
> file with a writable `--basetemp` gives **33 passed, 0 errors**. See
> `validation_environment_note.md`. Neither the receipt nor the log has been rewritten.

---

## 1. Executive verdict

The pipeline reproduces. **53 of 54 declared deterministic artifacts are byte-identical** to
the sealed release; the 54th differs only by an absolute-path string, and every scientific
field in it is provably identical. All 17 headline counts, all cohort sizes, all MRL /
recovery / RMST statistics and all identifiability flags reconcile. Of 64 reconciliation
checks, **62 PASS and 2 are correctly NOT IDENTIFIED** (the two estimates the release
itself declares unidentifiable). All **59** manuscript printed values are present and
verified.

No discrepancy of any scientific consequence was found.

---

## 2. Execution safety (section B compliance)

Before execution, every script was audited for write side effects:

| Hazard | Found | Handling |
|---|---|---|
| `run_finalization.py`, `repeat_final.py`, `reproduce_check.py`, `seal_release.py`, `run_validation.py` write into `ROOT` | yes | executed only inside the copy |
| `ROOT` derived from script location (`Path(__file__).resolve().parents[1]`) | yes | copying the tree redirects all writes automatically |
| `config/run_v1.json` hardcodes `workspace` | yes | **one** key substituted to the copy path; all other 10 keys unchanged |
| external inputs (`source_reconciliation`, `human_release`, `historical`, `baseline_e4`, `label.xlsx`) | — | left at original read-only paths, **not** copied or modified |
| `SHA256SUMS.txt` / `SEAL_VERIFICATION.json` | — | removed from the copy only, per `README_REPRODUCE.md` |

**Post-execution immutability verification** (`logs/release_immutability_check.json`):
baseline 1,073 files vs. final 1,073 files — **0 added, 0 removed, 0 changed**. The sealed
release is byte-identical to its pre-execution state. The audit did not write into it.

---

## 3. Blocking issues encountered and resolved

### 3.1 Missing `cryptography` — a real gap in the declared environment

The pipeline failed at the first stage: `assemble_evidence.py` reads 95 PDFs, **2 of which
are encrypted** (`ab3530d4…`, `dc0868d4…`). `pypdf` needs `cryptography>=3.1` for AES and
raises `DependencyError`.

`ENVIRONMENT_MANIFEST.json` does **not** list `cryptography`. The repository's own
`requirements-v8.1-lock.txt` pins `cryptography==46.0.5`. That exact version was installed.

**Finding (documentation):** the declared environment manifest is incomplete — it omits a
package without which the pipeline cannot run on its own inputs. Not a data or code defect;
a reproducibility-documentation defect. The two encrypted PDFs do **not** belong to any of
the 34 cohort events (they are upstream review-registry records), so this does not affect
any reported outcome.

### 3.2 `PermissionError` on the system temp directory

`run_validation.py` failed with `PermissionError: [WinError 5] Access is denied:
C:\Users\luong\AppData\Local\Temp\pytest-of-luong` on the `SOURCE_RECONCILIATION_COPY`
suite. Re-running that suite with a writable `--basetemp` gave **33/33 pass**.

**Finding (environment):** a host-permissions artefact, not a code or data defect. Total
tests 52+19+31+33 = **135**, matching the declared count.

### 3.3 Transient artifact: mid-write `RECOVERED_DOCUMENT_REVIEW.csv`

`RECOVERED_DOCUMENT_REVIEW.csv` is written by **two** scripts — `assemble_evidence.py`
(constant label) and `report_e4.py` (implemented consequence). Comparing before the
finalize stage completed showed 43 columns and different values; after completion it is
40 columns and differs only by path. **My earlier intermediate read was not a defect in the
release.** Recorded because the first comparison looked alarming and was wrong.

---

## 4. Artifact byte-identity

`logs/run1_artifact_bytes.csv`, 54 artifacts.

| Status | n | Detail |
|---|---:|---|
| **IDENTICAL** | **53** | includes every cohort, matched, common-support, ablation, survival and parquet artifact |
| DIFFERS | 1 | `RECOVERED_DOCUMENT_REVIEW.csv` — path-only |

### The one differing artifact, proven benign

`audit_scripts/prove_path_only_diff.py`: 115 rows × 40 columns, **0 differing cells** after
normalising each side's own workspace prefix. The 29 differences are the absolute
`original_path` column, which encodes the workspace location by design. All scientific
fields — `classification_change_assessment`, `implemented_underlying_validities`,
`implemented_disclosure_roles`, `implemented_reason_codes`, hashes, tiers — are identical.

Full-byte identity is therefore unachievable for this file in any copied workspace, and its
non-identity is not evidence of any defect.

---

## 5. Count reconciliation

| Quantity | Reported | Reproduced | Diff | Status |
|---|---:|---:|---:|---|
| B0 outcome events | 57 | 57 | 0 | PASS |
| B0 securities | 33 | 33 | 0 | PASS |
| B0 recurrent securities | 12 | 12 | 0 | PASS |
| Final outcome events | 34 | 34 | 0 | PASS |
| Final securities | 27 | 27 | 0 | PASS |
| Active candidate events | 46 | 46 | 0 | PASS |
| Review registry records | 359 | 359 | 0 | PASS |
| Registry validity 203/116/40 | 203/116/40 | 203/116/40 | 0 | PASS |
| Source-linked pairs | 18 | 18 | 0 | PASS |
| Pair securities | 14 | 14 | 0 | PASS |
| Same-record diagnostics | 7 | 7 | 0 | PASS |
| Strict outcomes | 2 | 2 | 0 | PASS |
| Sensitivity cohorts (46/33/32/30/13) | as declared | identical | 0 | PASS |
| Ablation cohorts (56/38/34/34/34/32) | as declared | identical | 0 | PASS |

`107 canonical disclosures` (B0) is stated in the manuscript; the release records the
original-registry denominator as **107** in `QC_FAILURE_MODE_EVIDENCE.csv` (`SEMANTIC`,
`INSTRUMENT`, `REALIZATION`, `CANONICAL`, `CORPORATE_ACTION` rows all use 107 as the
original-registry denominator). Verified. `BASELINE_VS_FINAL.csv` itself carries no
"canonical disclosure" row, so the count is verified through the failure-mode denominators
rather than a dedicated artifact. Noted as the weaker of the two verification routes.

---

## 6. Metric reconciliation — 64 checks

`logs/phase2_reconciliation.csv`. **62 PASS, 2 NOT IDENTIFIED.**

| Group | Checks | Result |
|---|---:|---|
| Cohort sizes and composition | 14 | PASS |
| B0 statistics (median, mean, quartiles, recovery, RMST, risk sets, relapse, path obs) | 26 | PASS |
| Final statistics (same set) | 26 | PASS |
| Identifiability flags @20/40/60/100 | 8 | PASS |
| Final `Recovery@100` | 1 | **NOT IDENTIFIED** — correct |
| Final `RMST100` | 1 | **NOT IDENTIFIED** — correct |

The two NOT IDENTIFIED rows are **not failures**. The final cohort's last duration (60) is a
censoring with `S(60) = 0.0294 > 0`, so `Recovery@100` and `RMST100` have no identified
point estimate; the release reports bounds `[97.06%, 100%]` and `[5.68, 6.85]`. Treating
those as observed results would be an error; the release does not.

---

## 7. Recovery / RMST verification

Estimator validated against the release before any counterfactual use — it reproduces all
four published `km_rec_h`, all four risk-set counts and all four identifiability flags to
< 1e-12.

| Horizon | B0 recovery | Final recovery | Final at risk | Identified (final) |
|---|---:|---:|---:|---|
| 20 | 89.0526% | 94.1176% | 2 | yes |
| 40 | 89.0526% | 97.0588% | 1 | yes |
| 60 | 91.7895% | 97.0588% | 1 | yes |
| 100 | 91.7895% | — not identified | 0 | **no** |

B0 RMST100 = 12.6954 (identified, survival reaches zero). Final RMST100 not identified;
bounds `[5.6765, 6.8529]`. B0 RMST20 = 5.1418, final RMST20 = 4.2941 (both identified,
secondary).

### The 1,305 bootstrap figure — verified by verbatim replication

My independent reimplementation produced **1,267** nonidentified draws at h=100 against the
published **1,305**, i.e. 38 short. Rather than accept either number, the release's own loop
(`final_analysis.py:146-150`) was executed **verbatim** with seed `2026110301` and 2,000 reps:

```
VERBATIM h=20 : identified=2000 nonidentified=0
VERBATIM h=100: identified=695  nonidentified=1305
PUBLISHED h=100: identified=695 nonidentified=1305
```

**Exact match.** The published value is correct; my 1,267 was an artefact of my own
estimator/loop differences. This is recorded explicitly because an unverified 38-draw gap
would otherwise have become a false finding.

---

## 8. Manuscript reconciliation — 59 checks, all pass

`logs/phase4_reconciliation.csv`. Every printed string is present in `main.tex` **and**
verified against an artifact: cohort table, MRL medians and IQRs, all four Recovery values,
RMST20, RMST100 bounds, all 18-pair statistics, the four changed-pair deltas, the six
common-support estimands, the six ablation rows, and all eleven failure-mode
counts/denominators.

Three checks initially flagged and all three were **check-construction errors, not
manuscript defects** (`audit_scripts/resolve_flagged_checks.py`):

| Flag | Cause | Resolution |
|---|---|---|
| `0.9412` not found | manuscript prints `94.1176` (percent, in the table) | corrected selector |
| BTS delta mismatch | BTS has **two** matched pairs; the unchanged one has delta 0.0 | selected the changed pair → −54.067 pp ✓ |
| INTP `+9.85` mismatched full-path delta (+12.669) | `+9.85` is the **identical-calendar** contrast and the text says "on five identical dates" | verified against `IDENTICAL_CALENDAR_INTERSECTION` = +9.8523 ✓ |

---

## 9. Reproducibility classification

| Class | Count | Meaning |
|---|---:|---|
| **PASS** (exact) | 53 artifacts, 62 metrics, 59 manuscript values | reproduced to the declared tolerance |
| **PASS** (tolerant) | 0 | no floating-point drift beyond 1e-12 encountered |
| **NOT IDENTIFIED** | 2 | Release@100, RMST100 — correctly unidentifiable |
| **NOT APPLICABLE** | 1 artifact | `RECOVERED_DOCUMENT_REVIEW.csv` path column |
| **FAIL** | **0** | — |
| **NOT VERIFIABLE** | 0 | — |

---

## 10. What reproduction does *not* establish

Arithmetic reproducibility is not scientific validity. This phase establishes that the
release computes what it says it computes, deterministically, from intact inputs. It does
**not** establish that:

- the 34 events are the right events — 7 still have no recoverable source artifact (Phase 1),
  and only 2 are strictly source-confirmed;
- the comparability-policy retention of 21 unresolved-validity events is scientifically
  correct;
- the 18 source-linked pairs represent anything beyond the working cohort;
- the MRL is an unbiased estimator of anything population-level.

Those remain open and are carried into `limitations_and_claims.md` and
`phase2_issue_register.md`.

---

## 11. Commands

```bash
# environment
uv venv --python C:/Python/python.exe env/pakdd2027-repro
uv pip install --python env/pakdd2027-repro/Scripts/python.exe \
  pandas==3.0.1 numpy==2.2.6 scipy==1.16.1 pyarrow==23.0.1 pytest==9.0.2 \
  matplotlib==3.10.5 openpyxl==3.1.5 pypdf==6.14.2 Pillow==11.3.0 \
  requests==2.32.4 beautifulsoup4==4.13.5 pypdfium2==5.14.0 cryptography==46.0.5

# reproduction (in the additive copy)
cd reproduced_outputs/run1_workspace
PYTHONDONTWRITEBYTECODE=1 ../../env/pakdd2027-repro/Scripts/python.exe -X utf8 \
  scripts/run_finalization.py
PYTHONDONTWRITEBYTECODE=1 ../../env/pakdd2027-repro/Scripts/python.exe -X utf8 \
  scripts/run_finalization.py --finish-existing

# audit checks
env/pakdd2027-repro/Scripts/python.exe -X utf8 audit_scripts/compare_artifacts.py
env/pakdd2027-repro/Scripts/python.exe -X utf8 audit_scripts/reconcile_phase2.py
env/pakdd2027-repro/Scripts/python.exe -X utf8 audit_scripts/phase4_reconcile_v2.py
env/pakdd2027-repro/Scripts/python.exe -X utf8 audit_scripts/check_release_immutability.py
```
