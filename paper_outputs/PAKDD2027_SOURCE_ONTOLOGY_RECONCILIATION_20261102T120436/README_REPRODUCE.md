# Source/ontology reconciliation SOURCE-ONTOLOGY-1.0.0

Run from this versioned workspace. All scripts write only here; original sources/releases are read-only inputs. No manuscript, classification-rule or historical experiment changes are made. No third-party decisions are supplied by these scripts.

Existing captured evidence is sufficient for offline reconstruction:

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
python -B scripts/build_evidence.py
python -B scripts/audit_source_timestamps.py
python -B scripts/hash_local_documents.py
python -B scripts/validate_graph.py
python -B scripts/assemble_adjudication.py
python -B scripts/plan_independent_sample.py
python -B scripts/extract_inspection_images.py
python -B scripts/verify_inputs.py
python -B scripts/rebuild_h4_when_ready.py
# The preceding command must currently return 2: expected NOT_AVAILABLE.
python -B -m pytest tests -q -p no:cacheprovider --junitxml=logs/reconciliation_tests.xml
python -B scripts/write_reports.py
python -B scripts/verify_artifacts.py
python -B scripts/seal_release.py
```

For a separate **new audit version** only, prepare_sources.py reconstructs locator queues from preserved metadata/indexes and config/additional_public_sources.csv. acquire_sources.py uses direct public HTTPS GET, verified official domains and no challenge bypass; it resumes exact-URL receipts rather than refetching known URLs. The archived ACQUISITION_MANIFEST.jsonl remains the immutable acquisition history. Original HTML document admissions require exact date/entity markers in config/verified_html_documents.csv; portal pages and failed requests remain receipts. Browsed discovery is documented in evidence/WEB_DISCOVERY_LOG.md.

Do not run assembly over a completed human workbook: it intentionally recreates the blank release template. Export supplied completed workbooks to a unique intake using export_completed_workbook.py; follow H4_RERUN_READINESS.md. A future --execute flag remains gated on genuine final decisions and author evidence. An amendment needs a separately versioned scientific protocol rather than editing the frozen policy.

SHA256SUMS.txt seals all release files except itself and its verification receipt. source_v1.0.0.zip contains scripts/config/tests/contracts for the blank preparation state; source manifests enumerate their exact hashes. The final verification receipt records the count and mismatches without self-reference. Run this reconstruction only in an additive derivative workspace if preserving the published seal.

The new task-specific tests are independent of the historical experiment suite. The initial priority test failure is retained: it exposed omitted ablation-condition dependencies and was corrected in assembly. No test was disabled or weakened. The future empirical H4 estimator branch remains unexecuted; synthetic fixtures test schema rejection only and are never exported as human evidence.
