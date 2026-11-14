# Path migration

This document records the reorganisation that moved the historical research packages out of the
repository root and into `archive/`, and the `docker/` and `environments/` directories into
`reproducibility/`. It exists so that a path in a frozen record, a log, or an older issue can still
be resolved, and so that anyone auditing the move can see exactly what was and was not rewritten.

- Before: commit `c254ec0b6ab803ec65de430ce6ec2e31613eb5c2` (branch `publication/clean`)
- After: the commit that adds this file
- Nature of the change: `git mv` only. No file inside a moved package was edited. Git records each
  move as a rename with an unchanged blob, so `git log --follow <new-path>` recovers the full
  history of any file, and `git show <before>:<old-path>` returns the original bytes.

## 1. Directory mapping

| Before | After |
|---|---|
| `paper_outputs/asean_event_recovery_v4_end_to_end/` | `archive/releases/asean_event_recovery_v4_end_to_end/` |
| `paper_outputs/asean_event_recovery_v5_vietnam_mandatory/` | `archive/releases/asean_event_recovery_v5_vietnam_mandatory/` |
| `paper_outputs/asean_event_recovery_v6_full_coverage/` | `archive/releases/asean_event_recovery_v6_full_coverage/` |
| `paper_outputs/asean_event_recovery_v7_census_closure/` | `archive/releases/asean_event_recovery_v7_census_closure/` |
| `paper_outputs/asean_event_recovery_v8_final_evidence/` | `archive/releases/asean_event_recovery_v8_final_evidence/` |
| `paper_outputs/asean_event_recovery_v9_integrity_recovery/` | `archive/releases/asean_event_recovery_v9_integrity_recovery/` |
| `paper_outputs/asean_event_registry_v3_authoritative_pit/` | `archive/releases/asean_event_registry_v3_authoritative_pit/` |
| `paper_outputs/PAKDD2027_ACTIVE_REMEDIATION_20261102T062437Z/` | `archive/releases/PAKDD2027_ACTIVE_REMEDIATION_20261102T062437Z/` |
| `paper_outputs/PAKDD2027_DATA_VALIDITY_EXPERIMENTS_20261101T104910/` | `archive/releases/PAKDD2027_DATA_VALIDITY_EXPERIMENTS_20261101T104910/` |
| `paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/` | `archive/releases/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/` |
| `paper_outputs/PAKDD2027_FINAL_EDITORIAL_REVIEW_20261101T034752/` | `archive/releases/PAKDD2027_FINAL_EDITORIAL_REVIEW_20261101T034752/` |
| `paper_outputs/PAKDD2027_HUMAN_LABEL_INTEGRATION_20261102T094734/` | `archive/releases/PAKDD2027_HUMAN_LABEL_INTEGRATION_20261102T094734/` |
| `paper_outputs/PAKDD2027_SOURCE_ONTOLOGY_RECONCILIATION_20261102T120436/` | `archive/releases/PAKDD2027_SOURCE_ONTOLOGY_RECONCILIATION_20261102T120436/` |
| `paper_outputs/paper2_final_submission/` | `archive/releases/paper2_final_submission/` |
| `paper_outputs/paper2_primary_shock_recovery/` | `archive/releases/paper2_primary_shock_recovery/` |
| `paper_outputs/paper2_primary_shock_recovery_a31/` | `archive/releases/paper2_primary_shock_recovery_a31/` |
| `paper_outputs/paper2_primary_shock_recovery_a32/` | `archive/releases/paper2_primary_shock_recovery_a32/` |
| `paper_outputs/paper2_primary_shock_recovery_manuscript/` | `archive/releases/paper2_primary_shock_recovery_manuscript/` |
| `paper_outputs/paper2_zero_known_defect_preoutcome/` | `archive/releases/paper2_zero_known_defect_preoutcome/` |
| `PAKDD27_ROBUSTNESS_20261113/` | `archive/experiments/PAKDD27_ROBUSTNESS_20261113/` |
| `PAKDD27_FINAL_EXPERIMENTS_20261114/` | `archive/experiments/PAKDD27_FINAL_EXPERIMENTS_20261114/` |
| `PAKDD2027_AUDIT_20261112/` | `archive/audits/PAKDD2027_AUDIT_20261112/` |
| `PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/` | `archive/audits/PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/` |
| `audit/` | `archive/publication-audit/` |
| `repository_audit/` | `archive/repository-audit/` |
| `READY_FOR_SUPERVISOR/` | `archive/supervisor/` |
| `docker/` | `reproducibility/docker/` |
| `environments/` | `reproducibility/environments/` |

Everything else keeps its path: `src/`, `tests/`, `scripts/`, `configs/`, `data/`, `results/`,
`docs/`, `manuscript/`, `reproducibility/*.json`, and the root documents.

## 2. References that were updated

Only *live* references were changed — code that runs, configuration that is read, and current
documentation.

| File | Change |
|---|---|
| `Dockerfile` | dependency and entrypoint copy sources follow `reproducibility/environments/` and `reproducibility/docker/`; the in-image paths stay `/app/reproducibility/…` |
| `.dockerignore` | `archive/` excluded from the build context; lockfile negations re-pointed |
| `src/pakdd27/paths.py` | adds `ARCHIVE_ROBUSTNESS` and `ARCHIVE_FINAL_EXPERIMENTS`, the single definition of where the archived experiment packages live |
| `src/pakdd27/expected.py` | seven repo-relative reads now resolve through those constants |
| `src/pakdd27/verify.py` | the symlink farm mirrors the same layout, so regenerated data is found by the same code that read the published data |
| `src/pakdd27/validate.py` | `requirements.in` / `requirements.lock` read from `reproducibility/environments/` |
| `scripts/port_experiments.py` | source files resolved from either the upstream tree or `archive/experiments/`, `archive/releases/` |
| `scripts/export_restricted_bundle.py` | accepts `paper_outputs/` (upstream tree) or `archive/releases/` (this tree) as the release source |
| `README.md`, `REPRODUCIBILITY.md`, `DATA_AVAILABILITY.md`, `SOURCE_PROVENANCE.md`, `docs/*.md`, `results/README.md`, `configs/README.md` | paths and the repository tree updated |

## 3. What was deliberately *not* rewritten

These files are records of what was true at the time they were written. Rewriting their text would
have made them agree with the new tree while falsifying what they recorded, so they keep their
original bytes and their original path strings.

| Record | Why it keeps the old path |
|---|---|
| `reproducibility/verification_report.json`, `verification_report.md` | the verification output of a specific run; it records the paths that run used |
| `reproducibility/artefact_content_diff.json` | the classification of byte differences against the published release, captured at that release's location |
| `reproducibility/fresh_clone_acceptance.md` | the two clean-clone runs, with their clone directories and commit under test |
| `src/experiments/PORT_MANIFEST.json` | the porting record: source path → published file → SHA-256, produced when each script was ported |
| `src/experiments/*.py` shim defaults | the `K:/VSEF NEW PAPER/…` fallbacks are the *upstream* absolute paths, used only on a host run without environment variables; inside the container `VDQ_*` always wins |
| `manuscript/source/*`, `manuscript/*.pdf` | the typeset paper and its figures |
| everything under `archive/` | the frozen packages themselves |

## 4. Paths that look like they moved but did not

The restricted-input bundle has its **own** internal layout, and `src/pakdd27/validate.py` and
`DATA_AVAILABILITY.md` §7 name paths inside it. Those strings (`release/…`,
`repository/paper_outputs/…`) describe the bundle, which is produced by
`scripts/export_restricted_bundle.py` and mounted read-only at run time. The bundle layout is part
of the input contract and was left unchanged; only the *source* the export script reads from can
now be either location.

## 5. Verifying the move

```bash
# every move is a rename with an unchanged blob (and no edits inside the archive)
python scripts/check_relocation.py --before c254ec0 --after HEAD --fail-on archive/

# a file's history survives the move
git log --follow --oneline archive/experiments/PAKDD27_ROBUSTNESS_20261113/robustness/loso_summary.json | tail -3

# the original bytes, at the original path, in the commit before the move
git show c254ec0:paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/QC_FAILURE_MODE_EVIDENCE.csv | sha256sum

# the same bytes at the new path
sha256sum archive/releases/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/QC_FAILURE_MODE_EVIDENCE.csv
```

`scripts/check_relocation.py` performs the first check for every moved file: it prints the
moved / edited / added / removed tally, lists any finding, and fails if a file inside `archive/`
shows an edit. Against this reorganisation it reports 5,604 moved, 0 removed, and no edit inside
the archive.
