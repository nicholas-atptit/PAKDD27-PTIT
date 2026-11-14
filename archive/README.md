# `archive/` — frozen research packages

Everything in this directory was produced before, and independently of, the reproducibility
package. It is kept because the paper's claims are traceable through it, not because the code
needs it. **Contents are byte-identical to what was published**; only the location in the Git
tree changed.

The **containerised pipeline never reads this directory**. It reads the authorised bundle mounted
read-only at `/research/data/restricted`, and the verifier resolves the robustness and ablation
inputs against a symlink farm built from the regenerated outputs. `archive/` is also excluded from
the Docker build context (see `.dockerignore`), so it cannot enter an image layer.

The one reader is the host-side maintenance script `scripts/build_expected_results.py`, which
rebuilds `reproducibility/expected_results.json` from the published copies — an operation run by
the maintainer, not by a reproduction.

| Directory | What it holds | Why it is here |
|---|---|---|
| `releases/` | The 19 published release directories: the empirical final release, the seven `asean_event_recovery_*` builds, the `paper2_*` package lineage, and the intermediate PAKDD2027 remediation, integration, reconciliation and editorial-review packages | Every number in the paper traces to one of these manifests |
| `experiments/` | `PAKDD27_ROBUSTNESS_20261113` (R1–R4) and `PAKDD27_FINAL_EXPERIMENTS_20261114` (ablations, independent R2/R3) | The executed robustness and ablation runs, with their logs and per-event outputs |
| `audits/` | `PAKDD2027_AUDIT_20261112` and `PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112` | The audit and the adversarial re-audit that the manuscript's failure table depends on |
| `publication-audit/` | `publication/` (inclusion register, integrity report, source manifest, pre-release corrections) and `independent_review/` | The publication gate: what was included, excluded, and why |
| `repository-audit/` | Inventory, duplicate groups, migration manifest, repository map, rollback record, unresolved items | The record of how this repository was assembled from the upstream research tree |
| `supervisor/` | The supervisor hand-off package (case study, controlled contrast, event review) | Submission-stage material, kept out of the active tree |

## What is *not* here

- `reproducibility/` — the expected values, verification report, content diff and fresh-clone
  acceptance record describe the **current** package and are maintained, not archived.
- `results/` — the published reference outputs a reader should inspect first. `archive/releases/`
  is their provenance, `results/` is the copy intended for reading.

## Reading a historical path

Paths inside these packages sometimes mention the layout they had before this repository was
reorganised (`paper_outputs/…`, `PAKDD27_ROBUSTNESS_20261113/…`, `audit/…`). Those strings are
part of the frozen record and were **not** rewritten. The old → new mapping, and the exact list of
records left as written, is in [`../docs/path-migration.md`](../docs/path-migration.md).

To read a file as it stood before the reorganisation, resolve it against the commit named in that
document rather than editing history.
