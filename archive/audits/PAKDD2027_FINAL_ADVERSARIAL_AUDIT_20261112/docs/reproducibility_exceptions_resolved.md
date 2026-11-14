# Reproducibility exceptions — independent resolution

Executed 2026-11-12 against the sealed release
`paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z` (read-only throughout).

Interpreter: `PAKDD2027_AUDIT_20261112/env/pakdd2027-repro/Scripts/python.exe`
(CPython 3.13.5, pandas 3.0.1, numpy 2.2.6, pyarrow 23.0.1, scipy 1.16.1).

Every number below was recomputed from release artifacts. No prior-audit figure was
accepted without an independent derivation. Scripts live in
`scripts/repro/`; raw outputs in `outputs/repro/`.

| # | Exception | Status |
|---|---|---|
| 1 | 53/54 byte-identical / the 54th / is 54 the complete set | **RESOLVED** (2 documentation discrepancies) |
| 2 | 135/135 PASS vs standalone validation failure | **VERIFIED** + **ENVIRONMENT FAILURE** |
| 3 | Overwritten `SEAL_VERIFICATION.json` | **RESOLVED** |
| 4 | README seal-integrity incident | **RESOLVED**; original bytes **NOT IDENTIFIED** |
| 5 | TPIPL 34-event vs 33-episode | **RESOLVED** (prior RMST rows wrong) |
| 6 | Recovery / RMST identification, 1,305 bootstrap draws | **VERIFIED** |
| 7 | All unresolved denominators | **VERIFIED** (1 nuance) |

---

## Method

I did not reuse the prior audit's reproduction workspace. It is no longer a faithful
copy: `RECOVERED_DOCUMENT_REVIEW.csv`, `BASELINE_VS_E4_RESULTS.csv` and
`E4_EVENT_LEVEL_IMPACT_ATTRIBUTION.csv` inside
`PAKDD2027_AUDIT_20261112/reproduced_outputs/run1_workspace` were all rewritten at
`2026-11-12 19:42:34` local time by a later `report_e4.py` execution, so the stored
`logs/run1_artifact_bytes.csv` hash table describes bytes that are no longer on disk.
I built a fresh copy instead (`scripts/repro/item1_prepare_fresh_copy.py`) and ran the
release's own `scripts/run_finalization.py` end to end from it:

```
copied_files_after_removal=1072   removed=['SHA256SUMS.txt','SEAL_VERIFICATION.json']
1 config key substituted: workspace -> outputs/repro/fresh_ws
run_finalization.py  EXIT=0   status PASS  covered_files 1079  covered_bytes 316190475
```

That single run supplies the comparison basis for items 1, 2 and 6.

---

## 1. The "53/54 byte-identical" claim

### (a) Is the 54th really path-only? — **Yes.**

Against my fresh run, `RECOVERED_DOCUMENT_REVIEW.csv` is **115 rows × 40 columns on both
sides**, with an identical column list and identical column order. Raw byte difference is
29 cells, all in `original_path`. After normalising each side's own workspace prefix:
**0 differing cells out of 4,600 compared.** Columns that differ: none.

The release's value in `classification_change_assessment` is a single constant
(`SOURCE_FEATURES_RECONCILED_BY_EXECUTABLE_E4_RULES`) on all 115 rows, on both sides.
The claim is exactly right — for a clean pipeline run.

### (b) Is "3 added columns" accurate? — **No.**

A clean pipeline run produces 40 columns on both sides, not 43. The 43-column variant,
with `implemented_underlying_validities`, `implemented_disclosure_roles` and
`implemented_reason_codes` added and `classification_change_assessment` overwritten with
115 per-row strings, is produced only by the enrichment block in
`scripts/report_e4.py:70-78`.

That block runs during the pipeline, but `scripts/repeat_final.py` deliberately
re-executes `assemble_evidence.py` as a "checkpoint" first, which restores the versioned
40-column schema before the deterministic hash is taken. A standalone
`scripts/run_validation.py` re-run **also** executes `report_e4.main()` (via
`tests/test_e4.py::test_report_regeneration_handles_existing_numeric_enrichment_columns`)
and leaves the 43-column version behind. The prior audit's copy has 43 columns and
`sha256 b604aa3e…`, which is that post-test state, not the pipeline's output state.

So "3 added columns" correctly describes the prior audit's copy, and does **not** describe
the release or a clean reproduction. It is a tolerable description of a transient, but it
was presented as if it were the artifact's property.

### (c) Is 54 the complete deterministic set? — **No.**

The release declares deterministic artifacts in three independent places:

| Declaration site | Count |
|---|---:|
| `scripts/reproduce_check.py` `ARTIFACTS` | 31 |
| `scripts/repeat_final.py` `ARTIFACTS` | 34 |
| `figures/FIGURE_MANIFEST.csv` `path` + `data_path` | 24 |
| **Union** | **83** |

Intersections: A∩B = 6, A∩C = 0, B∩C = 0, all three = 0. The union is 83, not 54.

Composition of the prior 54-item list:
- 52 of its members are inside the 83-item union.
- It **omits 31** union members: 25 figure-tree files (`figures/FIGURE_MANIFEST.csv`, the
  18 figure files — 6 figures × PDF/PNG/SVG — and the 6 figure `_data.csv` files), plus 6
  non-figure data artifacts (`outputs/B0_RECONSTRUCTED_PATHS.parquet`,
  `FAILURE_CASE_LEDGER.csv`, `HEADLINE_ESTIMAND_DECISION.json`,
  `ABLATION_MATCHED_PATH_DETAILS.csv`,
  `CONDITIONAL_MISSING_SOURCE_BOUNDARY_EXPOSURE.csv`, `FAMILY_DISPLAY_CROSSWALK.csv`).
- It **includes 2** the release never declares deterministic:
  `FINAL_SCOPE_CLOSEOUT.csv`, `outputs/FINAL_COMPLETION_AUDIT.csv`.

Byte-identity against my fresh run:

| Set | Size | Identical | Path-only | Failures |
|---|---:|---:|---:|---:|
| Release-declared `repeat_final`+figures (the manuscript's own "58") | 58 | **57** | 1 | 0 |
| Full union of all three declarations | 83 | **82** | 1 | 0 |
| Prior audit's list | 54 | 53 | 1 | 0 |

The manuscript states "a full repeat reproduces 58 deterministic artifacts byte for byte"
(`main.tex:135`). My run gives **57 of 58 byte-identical plus 1 path-only**, and
`outputs/FINAL_REPEATABILITY.json` inside both the release and my fresh run reports
`artifacts: 58`. So the release's own count of 58 is correct and the prior audit's 54 is
neither the release's set nor a superset of it.

**Conclusion.** The science reproduces. The `53/54` headline is arithmetically right for a
list that is not the release's list; the correct statement is **57/58** on the release's own
declared set, or **82/83** on the union, with the single non-identity in both cases being
one path-only CSV.

---

## 2. 135/135 in the pipeline versus a standalone validation failure

### The log does contain 135 passing tests and zero failures

`logs/pipeline_run_validation_ALLPASS_1206.log` holds four suite records, all
`exit_code 0`:

| Suite | tests | failures | errors | skipped | exit |
|---|---:|---:|---:|---:|---:|
| E4 | 52 | 0 | 0 | 0 | 0 |
| HISTORICAL | 19 | 0 | 0 | 0 | 0 |
| HUMAN_INTEGRATION | 31 | 0 | 0 | 0 | 0 |
| SOURCE_RECONCILIATION_COPY | 33 | 0 | 0 | 0 | 0 |
| **Total** | **135** | **0** | **0** | **0** | — |

Corroborated independently: parsing the four `logs/pytest_*_isolated.xml` JUnit files that
ship **inside the sealed release** yields the same 135 / 0 / 0.

My own fresh full pipeline reproduced this exactly — `52+19+31+33 = 135`, `pass_check: true`,
all four `exit_code 0`.

### The later failure is fixture setup, and it no longer reproduces

The failing invocation's pytest log ends:

```
ERROR ...test_reconciliation.py::test_malformed_input_also_fails_closed_with_receipt
E   PermissionError: [WinError 5] Access is denied:
    'C:\Users\luong\AppData\Local\Temp\pytest-of-luong'
      at _pytest/pathlib.py:176  find_prefixed -> os.scandir(root)
32 passed, 1 error in 9.81s
```

`tmp_path` is requested in the test signature; the error is raised while **creating** the
fixture, before the body runs. That is environmental by construction.

Three checks establish the cause and its current status:

1. **Writable basetemp** → the same suite gives **33 passed, 0 errors** in 21.87 s, exit 0.
2. **The shipped `scripts/run_validation.py`, re-run unmodified** in my fresh workspace →
   **exit 0, 135/135**. The failure is not currently reproducible.
3. **Deliberate reproduction of the mechanism.** I created a `--basetemp` whose ACL grants
   only `SYSTEM` and `Administrators` (inheritance removed, so the invoking user has no
   rights) and ran a one-line `tmp_path` test:

   ```
   ERROR test_tp2.py::test_uses_tmp_path - PermissionError: [WinError 5] Access is denied
   1 warning, 1 error in 0.10s   EXIT 1
   ```

   That is the identical error at the identical stage. `icacls` on the real offending
   directory confirms the same shape: only `NT AUTHORITY\SYSTEM` and
   `BUILTIN\Administrators` with `OWNER RIGHTS` — no listing right for the group that
   includes the invoking account.

**Conclusion.** 135/135 is **VERIFIED**. The standalone failure is an **ENVIRONMENT
FAILURE** caused by a host temp-directory ACL, not a test failure, and it has since cleared.

---

## 3. The overwritten verification receipt

The current `SEAL_VERIFICATION.json` and the Phase-1-captured original differ in exactly
**5 of 15 fields**:

| Field | Original | Current |
|---|---|---|
| `verified_at_utc` | 2026-11-02T18:29:21.387450+00:00 | 2026-11-12T11:25:48.969824+00:00 |
| `status` | `PASS` | `FAIL` |
| `pass_check` | `true` | `false` |
| `covered_bytes` | 316,187,055 | 316,187,147 |
| `changed` | `[]` | `["README_REPRODUCE.md"]` |

The other ten fields are identical, including `manifest_sha256`
(`b443586ee44d8b394a35191454520ebd521ee9e6f71daabdc5a423c9b82028de`), `covered_files: 1072`,
`missing: []`, `unexpected: []`, the `exclusions`, and all four embedded receipt hashes.

Those five are precisely the fields a re-verification over the current tree must change.
`covered_bytes` equals my own independent byte sum of the tree excluding manifest and
receipt — **316,187,147, difference 0** — and exceeds the original by exactly +92 bytes,
the README's growth. A fabricated receipt would not reconcile to the byte.

### Independent full manifest check, without `seal_release.py`

`scripts/repro/item3_4_manifest_verify.py` parses `SHA256SUMS.txt` and recomputes all
1,072 declared SHA-256 values directly. Nothing in the release is opened for writing.

```
declared_entries : 1072      manifest_line_count : 1072
duplicate_entries: []        malformed_lines     : []
verified_ok      : 1071
missing          : 0
changed          : 1   [README_REPRODUCE.md]   (extension .md)
files_in_tree    : 1074
outside_manifest : ['SEAL_VERIFICATION.json', 'SHA256SUMS.txt']   <- the 2 documented exclusions
declared_but_absent: 0
elapsed          : 46.4 s
```

1,074 = 1,072 manifested + 2 self-referential. That is exactly the structure the release
documents. **No empirical artifact, script or configuration differs.**

### Self-disclosure

While running the shipped suite to answer item 2, I executed pytest with the sealed release
as CWD and its legacy test copy as target, which caused one bytecode file to be written
into the release:
`legacy_validation/source_reconciliation/tests/__pycache__/test_reconciliation.cpython-313-pytest-9.0.2.pyc`.
My manifest check caught it (`files_in_tree: 1075`). I deleted it and re-verified:
back to **1,074** files, 1,071/1,072 matching, 2 documented non-manifest entries. No
manifested file was written, replaced or removed at any point.

---

## 4. The original seal-integrity incident

### Declared vs actual

| | |
|---|---|
| Declared in `SHA256SUMS.txt` | `e2d1f624d3d4e8ee1f931f5460435ae2a369608df878dc21971701cc805d7f48` |
| Actual on disk | `906485d2c428558b2c876e75cb9b1dd9cfa73e94111eb4d9ddaae9d595658193` |

Mismatch confirmed. Size now 6,186 bytes.

### The +92-byte arithmetic closes exactly

```
original covered_bytes : 316,187,055
current covered_bytes  : 316,187,147
delta                  : +92
README size now        : 6,186
implied original size  : 6,094        (6,186 - 92)
```

The `covered_bytes` delta equals the README size delta exactly. Nothing else moved.

### Mtime evidence — with a correction to the elapsed time

| Event | UTC |
|---|---|
| `SHA256SUMS.txt` written | 2026-11-02T18:26:28.911865Z |
| Original PASS receipt | 2026-11-02T18:29:21.387450Z |
| `README_REPRODUCE.md` modified | 2026-11-02T18:52:57.413658Z |

The README was modified **26.475 minutes** after the manifest and **23.6 minutes** after
the receipt. The prior audit's "23.6 min after sealing" is measured from the receipt
timestamp, not from the manifest the README actually violates — both are defensible
readings of "sealed", but the manifest is the artifact carrying the hash, so 26.475 min is
the precise gap between the README and the record it breaks.

### Did any DATA / script / config file also differ? — **No**

Two independent lines:
1. The manifest recomputation reports exactly one changed path, and its extension is `.md`.
2. An mtime scan for files newer than the manifest returns exactly three: the README, the
   audit's own `SEAL_VERIFICATION.json`, and
   `legacy_validation/source_reconciliation/outputs/H4_CONTRACT_VALIDATION.json` — whose
   `sha256 cea1cff5…` still equals its manifest entry, i.e. **mtime touched, bytes
   unchanged** (a copy/move artefact, not a content change).

### What is recoverable, and what is not

**Recoverable / attestable:**
- the original README's SHA-256 and its implied 6,094-byte size;
- that a PASS receipt existed over 1,072 files / 316,187,055 bytes at
  2026-11-02T18:29:21Z with empty `missing`/`unexpected`/`changed`;
- the manifest hash is unchanged, and 1,071 of 1,072 files still match it;
- that no data, script or configuration file was affected.

**Not recoverable / not verifiable:**
- **The original README bytes.** I scanned 16 README-family files across the release, its
  legacy copy, the prior audit package and this workspace for the hash `e2d1f624…`.
  **Zero matches.** Only the modified 6,186-byte version survives. Original bytes are
  unrecoverable from this release.
- That the README edit was the *only* post-seal change before the audit's re-verification.
- That the receipt file was never touched between 2026-11-02 and 2026-11-12.

---

## 5. TPIPL: 34 events versus 33 episodes

### The paths are bitwise identical

Pairwise scan of all 34 cohort events found **exactly one** identical-path group:

| | Event A | Event B |
|---|---|---|
| `event_id` | `V9EVT-5928ab7bdb9fd4c1aa8cfada` | `V9EVT-770f8f78b970ccbd1b6f6fb6` |
| packet | HA-0044 | HA-0190 |
| `source_event_key` | `TPIPL_CASE_1_2560` | `TPIPL_CASES_4_AND_6_2559` |
| `analysis_episode_id` | `SEC-4b2f559ab8f407c2d5d0eba5\|2025-08-22` | *same* |

Verified element-wise over `outputs/E4_PRICE_PATH_OBSERVATIONS.parquet`:

```
n_obs_a = 82                     n_obs_b = 82
dates_all_equal            True   (all 82 calendar dates)
closes_bitwise_equal      True   np.array_equal -> True,  max|diff| = 0.0
reference_equal           True   0.7867567539215088 (both)
validity_classes_equal    True
effective_session_equal   True   2025-08-22
boundary_equal            True   2025-12-23
window                    2025-08-25 .. 2025-12-22
t_bottom 64 / 64    rec_obs 13 / 13    mrl_full -0.1951219235024608 (both)    c_full 82 / 82
```

Not merely "similar" — bitwise identical in closes, and identical in reference, validity
class, session, boundary and all derived outcomes. The two events are genuinely distinct
legal events (different case numbers, different packets) that share one trading window.

### Full statistic set, recomputed independently

Estimator written from first principles (`scripts/repro/item5_6_stats.py`), not importing
the release's `scripts/vdq/estimands.py`.

| Statistic | 34 events | 33 episodes | Δ |
|---|---:|---:|---:|
| N | 34 | 33 | −1 |
| Securities | 27 | 27 | 0 |
| Recurrent securities | 4 | 4 | 0 |
| Recovered | 33 | 32 | −1 |
| Censored (administrative) | 1 | 1 | 0 |
| **Median MRL** | −16.9953% | −16.3866% | +0.6087 pp |
| Mean MRL | −16.5791% | −16.4902% | +0.0889 pp |
| Q25 | −25.1504% | −25.3623% | −0.2119 pp |
| Q75 | −2.7148% | −2.4096% | +0.3052 pp |
| Min / Max | −56.2116% / +13.8996% | same | 0 |
| **Path observations total** | 9,205 | 9,123 | −82 |
| Path observations median | 345 | 347 | +2 |
| Relapse n / den | 7 / 31 | 6 / 30 | −1 / −1 |
| KM t_max | 60 | 60 | 0 |
| KM S(t_max) | 0.029412 | 0.030303 | +0.000891 |
| KM n at risk at t_max | 1 | 1 | 0 |
| Survival reaches zero | no | no | — |
| **Recovery@20** | 94.1176% | 93.9394% | −0.1782 pp |
| Recovery@40 | 97.0588% | 96.9697% | −0.0891 pp |
| Recovery@60 | 97.0588% | 96.9697% | −0.0891 pp |
| Recovery@100 | not identified | not identified | — |
| Risk set @20/40/60/100 | 2 / 1 / 1 / 0 | 2 / 1 / 1 / 0 | 0 |
| RMST@20 | **4.2941** | **4.0303** | −0.2638 |
| RMST@40 | **5.0882** | **4.8485** | −0.2397 |
| RMST@60 | **5.6765** | **5.4545** | −0.2220 |
| RMST@100 | not identified | not identified | — |

### One real error in the prior sensitivity document

The prior `episode_level_sensitivity.md` reports RMST@20/40/60 as
**3.8235 / 4.6029 / 5.1912** (34 events) and **3.5606 / 4.3636 / 4.9697** (33 episodes).
Those are *not* the release's estimand. The release's own
`SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv` reports **4.2941 / 5.0882 / 5.6765**, which my
step-integral RMST reproduces exactly.

I traced the prior figures to their script. `audit_scripts/episode_sensitivity.py:49-60`
computes RMST by `np.trapezoid` over an integer grid `arange(0, h+1)`, which integrates the
survival step function as if it were piecewise linear. Substituting that method reproduces
the prior document's numbers to 4 dp exactly (3.8235 / 4.6029 / 5.1912). So the discrepancy
is in the prior audit's sensitivity script, not in the release. **Correct values: 4.2941 /
5.0882 / 5.6765 at 34 events, 4.0303 / 4.8485 / 5.4545 at 33.**

Every other figure in that document is confirmed, including the headline
−16.9953% → −16.3866%.

---

## 6. Recovery and RMST identification

### Final cohort — @100 is not identified

```
t_max = 60.0      t_max_type = CENSORING      S(t_max) = 0.02941176...      n_risk_at_t_max = 1
survival_reaches_zero = False      risk_set_exhausted_by = CENSORING_WITH_POSITIVE_SURVIVAL
```

The last observed duration is 60 and it is a **censoring** — the single censored event is
`V9EVT-5f45fa1a661f2469d4dee7c3` (BTS), `duration = 60`, `censor = ADMINISTRATIVE_END`.
With `S(60) = 0.0294 > 0` and a risk set of 1, the risk set is exhausted by censoring, not
by events. Because 100 > 60 and S is still positive, `S(100)` is not identified, so:

- **Recovery@100 not identified** — bounds **[0.970588, 1.0]** = [97.06%, 100%]
- **RMST100 not identified** — bounds **[5.6764705882352935, 6.852941176470587]** = [5.68, 6.85]

The prior audit's quoted figures are correct to their stated precision. Note the lower
Recovery bound is 97.06%, not 97.0588% rounded to 97.06 — consistent.

Identified horizons are 20/40/60 (risk sets 2/1/1), values 0.9411765 / 0.9705882 /
0.9705882.

### B0 — the counterparts ARE identified

```
t_max = 233.0     t_max_type = EVENT     S(t_max) = 0.0     survival_reaches_zero = True
```

B0's survival curve reaches zero at t=233 with an event, so every horizon including 100 is
identified:

| Horizon | Recovery | RMST | Identified | Risk set |
|---|---:|---:|---|---:|
| 20 | 0.8905263 | 5.1417544 | True | 6 |
| 40 | 0.8905263 | 7.3312281 | True | 4 |
| 60 | 0.9178947 | 9.4112281 | True | 3 |
| 100 | **0.9178947** | **12.6954386** | **True** | 2 |

This is the correct asymmetry: B0's long-horizon recovery and RMST are estimable; the
final cohort's are not. The contrast is a genuine loss of identification, not an artefact.

### The 1,305 / 2,000 claim — exact under verbatim replication

I re-executed the release's own construction (`final_analysis.py:146-150` logic):
security-cluster resampling with replacement, `np.random.default_rng(2026110301)`,
2,000 reps, 27 clusters.

| Cohort | Horizon | Identified | Nonidentified | Release file |
|---|---:|---:|---:|---|
| FINAL | 20 | 2,000 | 0 | 2,000 / 0 ✓ |
| FINAL | 100 | **695** | **1,305** | **695 / 1,305 ✓ exact** |
| B0 | 20 | 2,000 | 0 | 2,000 / 0 ✓ |
| B0 | 100 | 1,812 | 188 | 1,812 / 188 ✓ exact |

Both cohorts match exactly, which confirms I reproduced the *loop* and not merely a
numerically similar one. The published 1,305 is correct.

---

## 7. Unresolved denominators and missingness classifications

All figures recomputed from artifacts (`scripts/repro/item7_denominators.py`).

### Core cohort and registry

| Quantity | Claimed | Computed | Source | Status |
|---|---:|---:|---|---|
| Final events | 34 | **34** (34 unique ids) | `FINAL_EVENT_LEVEL_OUTCOMES.csv` | ✓ |
| Final securities | 27 | **27** | same | ✓ |
| Active candidates | 46 | **46** | `FINAL_UNRESOLVED_SENSITIVITY_INCLUDE_POSSIBLE` | ✓ |
| Registry records | 359 | **359** (359 unique ids) | `FINAL_EVENT_REGISTRY.csv` | ✓ |
| Validity split | 203/116/40 | **203 / 116 / 40** (= 359) | `underlying_event_validity` | ✓ |
| B0 events | 57 | **57** | `inputs/HUMAN_INFORMED_EVENT_LEVEL_OUTCOMES.csv` | ✓ |
| B0 securities | 33 | **33** (12 recurrent) | same | ✓ |
| Canonical disclosures | 107 | **107** | `original_registry_member == True` | ✓ |
| Strict-confirmed | 2 | **2** (2 securities) | `FINAL_STRICT_SOURCE_CONFIRMED` | ✓ |

The **107** resolves cleanly: `original_registry_member == True` gives exactly 107 records
on 40 securities, and **all 57 B0 events fall inside those 107** — so the manuscript's
"107 canonical primary-shock disclosures and 57 measured outcome events on 33 securities"
is internally consistent. The same 107 appears as the `SEMANTIC` / `INSTRUMENT` /
`REALIZATION` / `CANONICAL` / `CORPORATE_ACTION` denominators in
`QC_FAILURE_MODE_EVIDENCE.csv`, giving two independent routes to the number.

### Matched pairs

| Quantity | Claimed | Computed |
|---|---:|---:|
| Source-linked pairs | 18 | **18** |
| Pair securities | 14 | **14** |
| Same-record diagnostics | 7 | **7** (all `MATCHED`) |
| MATCHED total | — | 25 (= 18 + 7), plus 29 REMOVED and 9 ADDED → 63 rows |

### Missingness registers — nesting verified

| Register | Rows | Distinct packet ids |
|---|---:|---:|
| `SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv` | **53** | 53 |
| `SOURCE_MISSING_RESIDUAL.csv` | **66** | 66 |

Packet-level set arithmetic:

```
intersection 53    exposure-only 0    residual-only 13    union 66
53 is a strict subset of 66 : True
```

The claimed "53 ⊂ 66 (intersection 53, residual-only 13, union 66)" is **exactly right**.

**Nuance worth recording:** at `event_id` level the same registers give
intersection **51**, exposure-only 0, residual-only 13, **union 64** — because 53 packets
map onto only 51 distinct events. The nesting statement is therefore correct **as a packet
statement** and would be off by two if read as an event statement. The manuscript's
footnote ("53 packets carry an exposure classification and 66 lack originals") is packet-worded
and correct.

### Sensitivity cohorts

| Condition | n |
|---|---:|
| `INCLUDE_POSSIBLE` | **46** |
| `SEQUENTIAL_SAME_SESSION` | **33** |
| `COMPLETION_ONLY` | **32** |
| `BROAD_LITIGATION_PROCESS` | **30** |
| `EXCLUDE_UNRESOLVED` | **13** |

Matches 46/33/32/30/13 exactly.

### Ablation cohorts

| Gate removed | n |
|---|---:|
| `WITHOUT_SEMANTIC` | **56** |
| `WITHOUT_CANONICAL` | **38** |
| `WITHOUT_PRICE_CLOCK` | **34** |
| `WITHOUT_REFERENCE` | **34** |
| `WITHOUT_CORP_ACTION` | **34** |
| `WITHOUT_BOUNDARIES` | **32** |

Matches 56/38/34/34/34/32 exactly, cross-checked against the `n` column of
`FINAL_QC_ABLATIONS.csv`, which returns exactly `{56, 38, 34, 34, 34, 32}` over 6 rows.

---

## What could not be established

1. **The original `README_REPRODUCE.md` bytes.** Hash and size are recorded; 16 candidate
   copies scanned; none match `e2d1f624…`. Unrecoverable from this release.
2. **That the README edit was the only pre-audit post-seal change.** It is the only one
   detectable now; no intermediate access record exists.
3. **The provenance of the earlier standalone `run_validation.py` failure.** I can name its
   cause (host temp ACL) and demonstrate the mechanism, and it no longer reproduces — but
   the exact ACL state at the time of that run is not recorded anywhere I can read.
4. **Whether the prior audit's mutated copy explains any of its other reported numbers.**
   Three of its CSVs were rewritten after its own hash table was produced; I did not attempt
   to audit the prior audit beyond the seven items.

---

## Scripts

| Script | Purpose |
|---|---|
| `scripts/repro/item1_prepare_fresh_copy.py` | build path-substituted fresh copy |
| `scripts/repro/item1_artifact_set.py` | whole-tree compare, re-derive declared sets |
| `scripts/repro/item1b_cell_diff.py` | cell-level normalised diff of differing artifacts |
| `scripts/repro/item1c_declared_sets.py` | release's own declared deterministic sets |
| `scripts/repro/item1d_fresh_compare.py` | fresh-run vs release, declared set + tree |
| `scripts/repro/item1e_complete_set.py` | 83-item union coverage test |
| `scripts/repro/item3_4_manifest_verify.py` | independent 1,072-entry manifest check |
| `scripts/repro/item3_4_receipt.py` | receipt field diff + README forensics |
| `scripts/repro/item3b_mutation_timeline.py` | post-seal mtime scan + byte reconciliation |
| `scripts/repro/item5_6_stats.py` | independent KM/RMST + episode sensitivity + bootstrap |
| `scripts/repro/item7_denominators.py` | all denominator enumeration |
| `scripts/repro/item7b_sets.py` | set arithmetic + canonical-107 probe |
