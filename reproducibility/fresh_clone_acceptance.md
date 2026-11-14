# Fresh-clone acceptance record

Two independent reproductions from a clean clone, outside the author's research tree, on
2026-11-14. This is the test that decides whether the package is usable by an outside
researcher, so it is recorded verbatim rather than summarised into a tick.

- Commit under test: `aa8edb1ac1b647877c50f4f93c71eabb18d2821b` (branch `publication/clean`)
- Clone source: the local repository, `git clone --branch publication/clean`
- Host: Windows 11, Docker Desktop 4.99, Linux containers, x86_64
- Restricted bundle: mounted read-only from an authorised location outside both clones
  (`PAKDD_DATA_DIR`), never copied into either working tree

## Isolation

| Property | Run 1 | Run 2 |
|---|---|---|
| Clone directory | `C:/Users/luong/acceptance/run1` | `C:/Users/luong/acceptance/run2` |
| Working tree state at start | 0 modified files | 0 modified files |
| Build cache | `--no-cache` (cold) | `--no-cache` (cold) |
| Compose project | `acc1` | `acc2` |
| Output directory | `run1/reproducibility/runs` | `run2/reproducibility/runs` |
| Work directory | `run1/local-work` | `run2/local-work` |
| Prior outputs / caches reachable | none | none |
| Environment variables inherited | none beyond the three mount paths | same |

Neither run could read the other's outputs, the author's `local-work`, or any
`reproduced/` tree.

## Results

| Step | Run 1 | Run 2 |
|---|---|---|
| `docker compose build --no-cache` | exit 0 | exit 0 |
| `validate --deep` | exit 0 — 3,380 files / 576,468,168 bytes re-hashed | exit 0 — same |
| `reproduce` (baseline → robustness → ablations → verify) | exit 0 | exit 0 |
| `report` | baseline PASS, robustness PASS, ablations PASS, verification PASS | same |
| `verify` tally | PASS 137, NOT_IDENTIFIED 4, NOT_ESTABLISHED 3, byte-differs 50 | identical |

## Determinism

`scripts/compare_runs.py` compares the two verification reports:

```
experiments compared : 136 / 136
artefacts compared   : 58 / 58
value differences    : 0
status differences   : 0
byte differences     : 0
verdict              : DETERMINISTIC (values and bytes)
```

So determinism here is established by content: every declared quantity and every artefact
SHA-256 is identical between two independent runs. It is **not** inferred from two
successful exit codes, which would only show that the software ran twice.

Note the distinction between this and *cross-platform* comparison. Within the Linux
container the artefacts are byte-identical between runs. Against the original Windows
release they are not, for the three measured reasons in `REPRODUCIBILITY.md` §5 (CRLF line
endings, path separators inside values, figure producer metadata). Both statements are
true at once and are kept separate.

## Defects this test found

Neither run would have succeeded without fixing these, and no amount of in-tree testing
would have exposed them:

1. **`configs/` did not exist in a clean clone.** It had been created locally but never
   tracked, so `COPY configs/ /app/configs/` failed with
   `failed to compute cache key: "/configs": not found`. Fixed by populating `configs/` with
   the frozen analysis configuration (commit `4f235c7`).
2. **`reproducibility/runs/` did not exist in a clean clone**, and Docker on Windows creates
   a missing bind-mount source as a *file*, so the container died with
   `FileExistsError: [Errno 17] File exists: '/research/outputs/logs'`. Fixed by keeping the
   directory in Git (`.gitkeep`) and by making the CLI check that the roots are real,
   writable directories and exit 2 with an actionable message rather than raising
   (commit `aa8edb1`).

## Reproducing this acceptance test

```bash
git clone --branch publication/clean https://github.com/nicholas-atptit/PAKDD27-PTIT.git run1
cd run1
PAKDD_DATA_DIR=/path/to/authorised/bundle docker compose build --no-cache
PAKDD_DATA_DIR=/path/to/authorised/bundle docker compose run --rm research validate --deep
PAKDD_DATA_DIR=/path/to/authorised/bundle docker compose run --rm research reproduce
```

Then repeat in a second directory and compare with:

```bash
python scripts/compare_runs.py \
  --a run1/reproducibility/runs/verification_report.json \
  --b run2/reproducibility/runs/verification_report.json \
  --out comparison.json
```
