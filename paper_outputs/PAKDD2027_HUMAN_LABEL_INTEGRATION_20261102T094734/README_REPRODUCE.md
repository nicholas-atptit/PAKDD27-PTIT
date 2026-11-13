# Exact local reproduction

From PowerShell in `K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_HUMAN_LABEL_INTEGRATION_20261102T094734` (Python 3.13):

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONPATH=(Join-Path (Get-Location) 'vendor313')
python -X utf8 scripts/integrate.py
python -X utf8 -m pytest historical_source/tests/test_vdq.py tests/test_human_integration.py -q -p no:cacheprovider --junitxml=logs/pytest_junit.xml
python -X utf8 scripts/reconcile_and_report.py
python -X utf8 scripts/seal_release.py
```

The workspace includes the required Python 3.13 pyarrow 23.0.1 distribution in vendor313; vendor contains a separate Python 3.12 build downloaded during runtime diagnosis. Only the matching distribution is used. Global packages are recorded in logs/pip_freeze.txt. Input paths remain local and rights-bounded; this is not a public release. The preserved historical source code and tests read the same original frozen inputs. Missing original local sources must be restored with matching hashes; no substitute dataset is permitted.

Runtime records: logs/execution_rerun_04.log (final integration), logs/pytest_summary.txt, logs/INDEPENDENT_RECONCILIATION_CHECKS.csv. Failed earlier startup/dependency attempts and the fixed test-harness index error remain visible. The scientific engine was not changed; the new scripts audit labels, build conditional contexts and preserve source-supported inactive-update identities. No Git history or repository cleanup was performed.

