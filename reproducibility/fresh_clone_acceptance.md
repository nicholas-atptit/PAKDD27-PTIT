# Fresh-clone acceptance record

Two independent reproductions from a clean clone, outside the author's research tree, on
2026-11-14. This is the test that decides whether the package is usable by an outside
researcher, so it is recorded verbatim rather than summarised into a tick.

- Commit under test: `83ed3b358c80db87e0ecf0302ee849acbb2984c4` (branch `publication/clean`)
- Clone source: the local repository, `git clone --branch publication/clean`
- Host: Windows 11, Docker Desktop 4.99, Linux containers, x86_64
- Restricted bundle: mounted read-only from an authorised location outside both clones
  (`PAKDD_DATA_DIR`), never copied into either working tree

## Isolation

| Property | Run A | Run B |
|---|---|---|
| Clone directory | `C:/Users/luong/acc_clean/acc-a` | `C:/Users/luong/acc_clean/acc-b` |
| Working tree state at start | 0 modified files | 0 modified files |
| Build cache | `--no-cache` (cold) | `--no-cache` (cold) |
| Compose project | `clna` | `clnb` |
| Output directory | `acc-a/reproducibility/runs` | `acc-b/reproducibility/runs` |
| Work directory | `acc-a/local-work` | `acc-b/local-work` |
| Prior outputs / caches reachable | none | none |
| Environment variables inherited | none beyond the three mount paths | same |

Neither run could read the other's outputs, the author's `local-work`, or any
`reproduced/` tree. The two runs were **sequential**: run B started only after run A had
exited, so no build, container or directory was ever shared.

### A first attempt that was invalidated, and why

An earlier version of this test launched two loops over the same `run1` / `run2` paths, and
one of them failed with `rm: cannot remove 'C:/Users/luong/acceptance/run1': Device or
resource busy`. Two processes had therefore touched one directory. The numbers looked
identical, but identical numbers from a shared directory are not evidence of independence,
so the whole attempt was discarded and re-run from scratch at distinct paths with no
concurrency. Only the clean run above is reported. This is recorded because the earlier
result was briefly treated as conclusive, which it was not.

## Results

| Step | Run A | Run B |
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
git clone --branch publication/clean https://github.com/nicholas-atptit/PAKDD27-PTIT.git acc-a
cd acc-a
PAKDD_DATA_DIR=/path/to/authorised/bundle docker compose build --no-cache
PAKDD_DATA_DIR=/path/to/authorised/bundle docker compose run --rm research validate --deep
PAKDD_DATA_DIR=/path/to/authorised/bundle docker compose run --rm research reproduce
```

Then repeat in a second directory and compare with:

```bash
python scripts/compare_runs.py \
  --a acc-a/reproducibility/runs/verification_report.json \
  --b acc-b/reproducibility/runs/verification_report.json \
  --out comparison.json
```
