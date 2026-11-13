    # Final empirical failure-analysis package

    Authoritative entry points are `PAKDD_AUTHOR_RESULTS_HANDOFF.md`, `PAKDD_EMPIRICAL_CLAIM_EVIDENCE_MATRIX.md` and `FINAL_SCIENTIFIC_CLOSEOUT.md`. They supply structured empirical evidence and definitions, not substantive manuscript sections. The scope is financial event-data failure mechanisms and measurement propagation; it does not certify a perfect four-market registry.

    `FINAL_EVENT_REGISTRY.csv` retains all reviewed candidate disclosures and five separate axes. `FINAL_EVENT_TIMELINE.csv` is the principal working timeline. `FINAL_ANALYTICAL_COHORT.parquet` and `FINAL_EVENT_LEVEL_OUTCOMES.csv` contain explicitly named main, strict, sensitivity and ablation conditions; filter `FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS` for the principal cohort. `SOURCE_TO_EVENT_LINEAGE.csv` distinguishes captured originals, later contextual publications and the attributed distributor copy. `FINAL_CORRECTION_LEDGER.csv` preserves changes relative to immutable sealed E4.

    Main membership includes explicitly unresolved original underlying-event groups. Source-linked pair identity does not certify their materiality. `MATCHED_EVENT_COMPARISON.csv` separates source-linked underlying-event pairs, unsourced same-record measurement diagnostics and unmatched composition. `COMMON_SUPPORT_ANALYSIS.csv` preserves separate equal-clock, identical-date and complete-horizon estimands with their actual support. `FINAL_QC_ABLATIONS.csv` includes interactions and matched denominators. Population classification accuracy, registry completeness and H4 remain unestablished.

    The fixed recovery support criterion was recorded in `config/final_analysis_v1.json` before final outcome execution. No prespecified20/40/60/100 common horizon meets it. MRL and measurement propagation are therefore primary. Mathematical KM/RMST identification is retained separately from risk-set precision; shorter RMST20 is secondary. Security-cluster bootstrap diagnostics count nonidentified survival draws and do not assert unconditional coverage or statistical significance.

    Six figures are exported as PNG, PDF and SVG in `figures`, each with exact CSV data, deterministic metadata and checksums in `FIGURE_MANIFEST.csv`. `VISUAL_QA.json` records inspection of the generated layouts. The display-family crosswalk is a shared presentation mapping, not an event-classification amendment.

    All work is additive. The original E4 authority remains at the path in `config/run_v1.json`. `evidence/SEALED_E4_RECONCILIATION.json` verifies its114-test,31-artifact,2567-protected-file and2991-sealed-file targets using actual bytes. `evidence/INITIAL_PRESERVATION_MANIFEST.csv` extends protection to all sealed E4 files plus historical inputs. Seven pre-existing mismatches in an older historical manifest are disclosed rather than silently repaired.

    This is a private local reproducibility package. It does not grant redistribution rights to provider records or third-party documents. The permitted price panel and historical inputs remain at the repository paths recorded in `evidence/ANALYSIS_INPUT_CHECKSUMS.csv` and the preservation manifest. Captured source originals/context are included under `evidence`; inaccessible packet originals are not fabricated. The53 initially missing originals have explicit downstream exposure in `SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv`. New public source requests, including failed routes, are archived in `evidence/acquisition/REQUESTS.jsonl`.

    Use the Python3.13 environment and package versions in `ENVIRONMENT_MANIFEST.json`. `scripts/common.py` adds the compatible task-local Arrow vendor before importing pandas; no library safety patch is disabled. Set the bytecode flag before importing historical modules.

    Verify this sealed release without regeneration:

    ```powershell
    $env:PYTHONDONTWRITEBYTECODE='1'
    python -X utf8 scripts/seal_release.py --verify
    ```

    For full reproduction, copy the workspace to a new additive directory under the repository, omit only the copied root `SHA256SUMS.txt` and `SEAL_VERIFICATION.json`, and run from the new directory:

    ```powershell
    $env:PYTHONDONTWRITEBYTECODE='1'
    python -X utf8 scripts/run_finalization.py
    python -X utf8 scripts/seal_release.py --verify
    ```

    Do not redirect the finalization command's output to a file inside the release while sealing; a covered log cannot remain open for writes during checksum generation. Per-step logs are already captured and closed before sealing. `run_finalization.py` executes source assembly, all13 engine conditions, evaluations, chronology, paired/common-support analysis, failure evidence and figures; runs the intact isolated legacy plus extended final tests; executes a fresh full repeat; checks every required artifact; and seals the package. Tests that intentionally write historical-adapter receipts run only in an additive `legacy_validation` copy. Engine-only generated reports are archived in `outputs/engine_diagnostics` and are not the author-facing authority.

    `outputs/FINAL_REPEATABILITY_ARTIFACTS.csv` compares deterministic final tables, paths, estimators, cluster diagnostics and all figure formats byte for byte within this workspace. Dynamic receipt timestamps and final status prose are excluded from that repeatability comparison, but covered by the final checksum. Moving to another directory can change provenance paths; numerical reconstruction invariants use tolerance1e-12. The root checksum covers all release files recursively, including vendors, source bytes, logs and nested historical manifests. Only its own self-reference and its verification receipt are excluded.

    Network reacquisition is optional for reproducing captured-byte results. It uses ordinary official public routes, archives responses and stops blocked hosts. No challenge, registration or access-control bypass is used. Later MAPI17June2026 and YTL18June2024 sources are retrospective corroboration; their publication dates are not backdated to earlier official metadata timestamps. No live point-in-time detection or independent semantic accuracy is implied.
