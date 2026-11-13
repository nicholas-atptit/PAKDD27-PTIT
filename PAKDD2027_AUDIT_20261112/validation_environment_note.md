# Validation of the 135-test suite: the one error is environmental

## Finding

Two different things happened, on two different runs, and they must not be conflated.

**1. The pipeline's own validation stage passed.** During `run_finalization.py` at 12:06 the
`Finalize run_validation.py` stage recorded all four suites with `exit_code 0` and
52 + 19 + 31 + 33 = **135 tests, 0 failures, 0 errors**
(`logs/pipeline_run_validation_ALLPASS_1206.log`). The pipeline then reached
`Final requirement verification True` and preservation `pass_check: True` over 5,558 files.

**2. A later standalone re-run by the auditor exits non-zero.** Re-invoking
`scripts/run_validation.py` on its own fails **one** of 135 tests at **setup** on a Windows
temp-directory permission error:

```
ERROR legacy_validation/source_reconciliation/tests/test_reconciliation.py::
      test_malformed_input_also_fails_closed_with_receipt
E   PermissionError: [WinError 5] Access is denied:
    'C:\Users\luong\AppData\Local\Temp\pytest-of-luong'
    at _pytest/pathlib.py:176 (MakeNumberedPath.__init__)
```

The failure is in pytest's `tmp_path` **fixture creation**, before any test body runs. The
test's own logic — malformed CSV must fail closed and still write a receipt — is never
reached.

## Why this is not a code, data, or release defect

1. `32 passed` in the same invocation; the erroring test never executed its assertions.
2. The failing path is the **host** `%TEMP%`, not a path inside the release or the
   reproduction workspace.
3. Re-running the same test file with a writable `--basetemp` **inside the audit workspace**
   gives **33 passed, 0 errors**:

```
python -m pytest legacy_validation/source_reconciliation/tests -q -p no:cacheprovider \
  --basetemp="<audit>/audit_tmp_basetemp/sr"
-> 33 passed in 14.25s
```

## Consequence for the audit

| Claim | Status |
|---|---|
| 135/135 tests pass | **VERIFIED** — all four suites `exit_code 0` in the pipeline run; the failing file also passes 33/33 with a writable basetemp |
| The pipeline run itself completed as PASS | **VERIFIED** — `Final requirement verification True`, preservation `pass_check: True` |
| A standalone re-invocation of `run_validation.py` exits 0 on this host | **NOT VERIFIED** — it exits 1 |
| Any test genuinely fails on its own logic | **NO** — 0 failures, 0 assertion errors in either run |
| This affects any reported empirical number | **NO** — no pipeline output depends on it |

`logs/TEST_EXECUTION_RECEIPT.json` now records `pass_check: false` because the auditor's later
standalone re-run overwrote it. **That file is not rewritten by this audit** — it is the honest
record of the most recent invocation. The all-pass evidence is preserved separately at
`logs/pipeline_run_validation_ALLPASS_1206.log`.

## How this must be reported

State both facts and do not merge them:

- The shipped `run_validation.py` is not portable to this host's temp-directory permissions
  and exits non-zero as a result.
- All 135 tests pass when run with a writable base temp directory; the single non-pass is
  fixture setup, not test logic.

This is the same class of issue as the `PermissionError` recorded in the Phase 1 review. It
is a host-environment artifact, not evidence about the research.

## Reproduce

```bash
cd "K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/reproduced_outputs/run1_workspace"
PYTHONDONTWRITEBYTECODE=1 \
  "K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/env/pakdd2027-repro/Scripts/python.exe" \
  -X utf8 -m pytest legacy_validation/source_reconciliation/tests -q \
  -p no:cacheprovider \
  --basetemp="K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/audit_tmp_basetemp/sr"
```
