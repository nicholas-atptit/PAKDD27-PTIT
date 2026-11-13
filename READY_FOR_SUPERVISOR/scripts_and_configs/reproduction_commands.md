# Reproduction commands

Everything below is what was actually executed for the audit of this release. Commands that
**cannot** run from this repository alone are marked **[BLOCKED]** with the reason.

Environment: CPython **3.13.5**, pandas **3.0.1**, numpy **2.2.6**, scipy **1.16.1**,
pyarrow **23.0.1**, pytest **9.0.2**, matplotlib **3.10.5**, openpyxl **3.1.5**,
pypdf **6.14.2**, pypdfium2 **5.14.0**, Pillow **11.3.0**, requests **2.32.4**,
beautifulsoup4 **4.13.5**, cryptography **46.0.5**.

The declared environment did **not** list `cryptography`, but the pipeline cannot start without
it: 2 of the 95 source PDFs are AES-encrypted and `pypdf` requires it. The repository's own
`requirements-v8.1-lock.txt` pins `cryptography==46.0.5`, which is what was used. This is a
documentation gap in the release, not a code defect.

---

## 0. Setup

```bash
python -m venv .venv && . .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r environments/requirements-repo.txt
```

## 1. Tests

```bash
python -m pytest tests/ -q --basetemp=./_t

# The shipped runner (runs four suites in sequence): expect 52+19+31+33 = 135
python src/validation/run_validation.py
```

**Known host issue.** On Windows, `run_validation.py` can fail with
`PermissionError: [WinError 5] Access is denied` on
`%LOCALAPPDATA%\Temp\pytest-of-<user>`. This is raised while *creating* pytest's `tmp_path`
fixture, before any test body runs — it is a filesystem ACL on the host temp directory, not a
test failure. Re-running the same suite with a writable `--basetemp` gives 33/33. Verified by
deliberately reproducing the ACL condition.

## 2. Recompute the headline statistics from derived data (no licensed input needed)

`FINAL_EVENT_LEVEL_OUTCOMES.csv` is **not** a 34-row file — it pools every pipeline condition
(418 rows across 13 conditions). You must filter to the final cohort or you will get the wrong
numbers. This is the single most common way to misread this artifact.

```bash
python - <<'PY'
import pandas as pd
d = pd.read_csv("FINAL_EVENT_LEVEL_OUTCOMES.csv"   # repository root, as in the sealed release)
print(d.condition.value_counts())                       # 13 conditions, 418 rows total

f = d[d.condition == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"]
print("events     :", f.event_id.nunique())             # 34
print("securities :", f.security_id.nunique())          # 27
print("markets    :", f.market.nunique(), sorted(f.market.unique()))
print("episodes   :", f.analysis_episode_id.nunique())  # 33  <- one less than events
m = f.mrl_full
print("median MRL : %.4f%%" % (100*m.median()))
print("mean   MRL : %.4f%%" % (100*m.mean()))
print("Q25 / Q75  : %.4f%% / %.4f%%" % (100*m.quantile(.25), 100*m.quantile(.75)))
PY
```

Expected: 34 events, 27 securities, 4 markets, **33 episodes**, median **−16.9953 %**,
mean **−16.5791 %**, Q25 **−25.1504 %**, Q75 **−2.7148 %**. All verified.

## 3. Recompute the matched comparison

`MATCHED_EVENT_COMPARISON.csv` contains 25 `MATCHED` rows, but only **18** are source-linked.
The other 7 are same-record diagnostics and must never be pooled with them (the paper reports
them separately).

**Careful:** filtering with `str.contains("SOURCE")` also catches
`SAME_RECORD_MEASUREMENT_DIAGNOSTIC_NO_SOURCE_LINK` and silently doubles your sample. Use
exact equality.

```bash
python - <<'PY'
import pandas as pd
mc = pd.read_csv("MATCHED_EVENT_COMPARISON.csv"   # repository root)
src = mc[(mc.membership == "MATCHED") &
         (mc.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT")]
print("pairs      :", len(src))                 # 18
print("securities :", src.security_id.nunique()) # 14
d = src.paired_mrl_delta
print("mean   delta : %.4f pp" % (100*d.mean()))   # -2.6356
print("median delta : %.4f pp" % (100*d.median())) # 0.0000
print("unchanged paths:", int(src.paths_unchanged.sum()), "/", len(src))  # 14 / 18
PY
```

Expected: 18 pairs, 14 securities, mean **−2.6356 pp**, median **0**, **14 of 18** paths
unchanged (4 change: BTS, SAB, MAPI, INTP).

**Gotcha 2:** `FINAL_EVENT_LEVEL_OUTCOMES.csv` has no `mrl_delta` column; the matched file's
delta column is `paired_mrl_delta`, and its values are fractions, not percentage points.

## 4. Recomputation of every event-level MRL from the price paths — **[BLOCKED]**

```bash
# Requires outputs/E4_PRICE_PATH_OBSERVATIONS.parquet, which is NOT in this repository
# because it contains the licensed exchange price series. See DATA_AVAILABILITY.md.
python src/outcome_construction/e4_measure.py
```

If you hold a licensed panel whose SHA-256 is
`f357219c8483e2564f52c75c70d2dd6333b0a8550d217857e420227293c93848`, place it at the path named
in `configs/run_v1.json` and the command above reproduces every MRL to ≤ 9.45e-17.

## 5. Full pipeline re-run — **[BLOCKED]**

```bash
# Requires the price panel, the third-party source PDFs, and the upstream stage directories.
python src/run_finalization.py
python src/run_finalization.py --finish-existing
```

`configs/run_v1.json` pins seven absolute external paths. When the release was built, all seven
existed. In this repository, four of the seven upstream stages are intentionally absent (they
are superseded intermediate builds) and two inputs are licence-restricted.

**Path-migration layer.** `src/common.py` computes `ROOT = Path(__file__).resolve().parents[1]`,
which resolves to the repository root because `src/` occupies the position the release's
`scripts/` directory occupied. Only **one** key in `configs/run_v1.json` needs substituting
(`workspace`) to redirect writes into a working copy. All internal paths then follow
automatically. This is documented so a future maintainer does not re-nest the code and silently
break it.

**Never run the pipeline inside the sealed release.** `scripts/reproduce_check.py` and
`scripts/seal_release.py` write into the tree they are given. The audit ran everything against a
path-substituted copy for exactly this reason.

## 6. Artifact byte-identity comparison

```bash
python src/validation/reproduce_check.py
python src/validation/repeat_final.py
```

Against a fresh full run, the release's own declared deterministic set (58 files) gives
**57 byte-identical + 1 path-only**. The 83-file union of all three declaration sites gives
**82 + 1 path-only**. The single non-identity is `RECOVERED_DOCUMENT_REVIEW.csv`, which encodes
its own absolute workspace path; after normalising each side's prefix it has **0 differing
cells out of 4,600**.

## 7. What was verified without any re-execution

| Check | Method | Result |
|---|---|---|
| 34 event-level MRLs | recomputed from stored paths | max diff **9.45e-17** |
| 627 B0 metrics | recomputed from stored paths | max diff **9.71e-17** |
| 27 source document hashes | re-SHA256'd | **27/27 match** |
| Look-ahead | `reference_date < effective_session` | **0 violations / 34** |
| Release manifest | 1,072 recomputed hashes | **1,071/1,072**, 1 documentation file |
| Recovery/RMST identification | re-derived KM + bounds | final @100 **not identified**; B0 @100 identified |
| 1,305/2,000 bootstrap draws | release loop replicated verbatim, seed 2026110301 | **exact** |
