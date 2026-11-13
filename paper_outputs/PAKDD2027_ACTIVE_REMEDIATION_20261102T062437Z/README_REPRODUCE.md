# E4 source-supported remediation

This is an additive private research release. It does not authorize public redistribution of third-party documents or provider records. Earlier releases and the genuine label workbook are preserved. Read `PAKDD_APPLIED_FINAL_EMPIRICAL_READINESS.md` for the separate scientific gates and `SEAL_VERIFICATION.json` for the exact checksum verdict.

Use Python 3.13 with the versions and task-local dependency paths in `ENVIRONMENT_MANIFEST.json`. The compatible Arrow vendor must be on the import path before pandas; `scripts/common.py` arranges this. Historical inputs named in `config/run_v1.json` and `evidence/ANALYSIS_INPUT_CHECKSUMS.csv` must remain available. `evidence/INITIAL_PRESERVATION_MANIFEST.csv` identifies protected source bytes. Seven pre-existing mismatches in an older historical manifest are disclosed separately and have not been repaired or described as pristine history.

To verify this release without regenerating it, run from this directory:

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
python -X utf8 scripts/seal_release.py --verify
```

To reproduce, first copy this entire workspace to a new, additive directory under the repository. Run the commands below from that copy. Regeneration changes receipt timestamps and invalidates the copied checksum; never regenerate inside the sealed original. Before sealing the new copy, omit its copied root `SHA256SUMS.txt` and `SEAL_VERIFICATION.json`. All nested manifests remain preserved.

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
python -X utf8 scripts/assemble_evidence.py
python -X utf8 scripts/run_e4.py
python -X utf8 scripts/evaluate_e4.py
python -X utf8 scripts/build_chronology.py
python -X utf8 scripts/verify_preservation.py
python -X utf8 scripts/run_validation.py
python -X utf8 scripts/reproduce_check.py
python -X utf8 scripts/verify_preservation.py
python -X utf8 scripts/audit_requirements.py
python -X utf8 scripts/report_e4.py
python -X utf8 scripts/seal_release.py
python -X utf8 scripts/seal_release.py --verify
```

`run_e4.py` executes seven E4 conditions and six gate ablations directly from the permitted panel. It independently summarizes saved historical event outcomes against preserved aggregates to tolerance `1e-12`; unchanged historical experiments are not rerun or overwritten. Security-cluster bootstrap uses fixed seeds and records nonidentified resamples. Available-prefix and complete-horizon MRL have separate names and support denominators. Unsupported KM/RMST tails remain absent; censoring assumptions are not established merely by computational identifiability.

`reproduce_check.py` actually reruns the E4 engine, evidence assembly, evaluations and chronology, comparing hashes of 31 deterministic scientific tables/path/curve/bootstrap artifacts. Dynamic receipt timestamps and final release-status prose are outside that repeatability comparison. The final checksum covers every release file recursively, including logs, vendors, rendered pages and nested legacy manifests; only the self-referential root manifest and verification receipt are excluded.

`run_validation.py` runs intact legacy and E4 suites in separate Python processes to avoid generic-module namespace collisions. Historical adapter tests that write receipts run in the additive `legacy_validation/source_reconciliation` fixture. That fixture is test evidence, not a new H4 release. Its initial copy manifest and protected-input verification distinguish it from the immutable authority.

`assemble_evidence.py` binds versioned factual annotations to content-addressed captures. Original PDFs can be rendered with `scripts/prepare_document_views.py`; visual observations and page references are recorded annotations, not regenerated human adjudication. Contextual originals, exact packet originals and the attributed distributor copy have distinct provenance. Missing legal names are explicitly marked.

Network reacquisition is optional for captured-byte reproduction. `scripts/acquire_public_sources.py` resumes the public-source queue, archives actual responses and stops blocked hosts. A wrapper is not authenticated as an original. `SOURCE_MISSING_RESIDUAL.csv`, `evidence/ISSUER_ROUTE_INSPECTION.csv` and `evidence/ADDITIONAL_ROUTE_LIMITATIONS.json` document actual casework and residual consequences.

The original 176-record probability sample is now development data; its inclusion probabilities and stratum weights remain fixed. The 66 nonprobability tracing candidates and 66 missing-source packet rows are different sets. Six additional primary public records are outside the original exchange-disclosure frame and receive no probability weights. The fresh 48-record draw preserves its original 25,305-record frame and seed. Genuine reference cells remain blank, so held-out accuracy is not estimable. Observed omitted events are not expanded to an event-population total without event-cluster inclusion probabilities.

Main E4 retains unresolved original underlying-event groups under an explicit proposed comparability policy. A later source-supported realized stage may replace an earlier proposal root within that retained group; it does not make unresolved materiality source-confirmed. Strict and explicit alternatives expose that choice. Completion-only changes captured commitment stages; it is not a wholly completion-authenticated cohort. Finite sensitivity configurations are not exhaustive mathematical bounds over unknown registries.

H4 remains a separate, unfilled human-adjudication route in the preserved source release. No final adjudicator decision is generated here. E4 completion does not assert a fully validated four-market registry, submission readiness, or redistribution rights.
