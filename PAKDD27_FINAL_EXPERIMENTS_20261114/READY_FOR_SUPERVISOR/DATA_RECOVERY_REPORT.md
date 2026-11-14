# Data recovery report

Manifest rows: 23; recovered: 22; not recovered: 1.

## Authority

The historical source of truth is the sealed release
`paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`, whose own `SHA256SUMS.txt` covers
1,072 files. Its price panel is the licensed vendor series with project QC flags applied; the
upstream snapshot it was built from is also present and is recorded in the manifest for lineage,
but the flag table is what every computation in this study reads. No newer or differently
adjusted series was substituted.

## Blocks

- None of the required experiments is blocked by a missing input. The panel, the registry, the
  outcome cohort, the configuration and the estimator code are all present and hash-verified.
- Two inputs named in the brief could not be found anywhere on the machine:
  `quality/HERMES_CONTINUATION_TASKS.md` (no `quality/` directory exists under the research root)
  and the archives `PAKDD2027_FINAL_EVIDENCE_PACKAGE_R6.zip` and
  `PAKDD2027_ROBUSTNESS_INCREMENTAL_VERIFIED.zip`. The prior verified package exists under
  `K:/PAKDD27_ROBUSTNESS_20261113/READY_FOR_SUPERVISOR/PAKDD2027_final_evidence_package.zip`
  and is used as the reconciliation baseline instead.
