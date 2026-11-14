# Reproducibility

This repository is a **reproduction system for one specific paper**, not a reusable
template. It exists so that an independent researcher can re-derive the published numbers
from the published code and the authorised inputs.

- Paper: *When Financial Event Data Fail: Auditing Disclosure Reliability and Downstream
  Measurement Integrity in ASEAN Equity Markets* (`manuscript/paper.pdf`)
- Manuscript status: **unpublished; typeset in the PAKDD/LNCS class. This is not a claim
  of PAKDD submission or acceptance.**
- Code: branch `publication/clean`, image `pakdd27-ptit-repro:1.0.0`

---

## 1. What "reproduce" means here

Three different things are commonly called reproducibility. They are kept strictly apart.

| Level | Question | Command | Needs restricted data |
|---|---|---|---|
| **MODE A** Functional | Do the environment, gate logic, estimators and output generation execute correctly? | `research smoke-test` | No |
| **MODE B** Empirical | Do the paper's numbers follow from the paper's inputs? | `research reproduce` | **Yes** |
| **Byte identity** | Are the regenerated artefacts identical to the published ones? | inside `research verify` | Yes |

MODE A passing is **not** evidence that the paper reproduces — only that the software is
intact. Nothing in this repository conflates the two.

---

## 2. Environment pinning

| Component | Pin | Why this exact value |
|---|---|---|
| Base image | `python:3.13.5-slim-bookworm@sha256:4c2cf9917bd1cbacc5e9b07320025bdb7cdf2df7b0ceaccb55e9dd7e30987419` | A tag can move; the digest cannot. |
| Python | 3.13.5 | The interpreter recorded in `ENVIRONMENT_MANIFEST.json`. |
| pandas | 3.0.1 | Estimate output, dtype promotion and rolling behaviour are only guaranteed at this pin. |
| numpy | 2.2.6 | Array semantics used by the path reconstruction. |
| pyarrow | 23.0.1 | Parquet round-trip of the analytical cohort. |
| scipy | 1.16.1 | Distribution functions used by the intervals. |
| matplotlib | 3.10.5 | Figure geometry and the six-format export. |
| pytest | 9.0.2 | The shipped suite's assertions. |

The full transitive set is `reproducibility/environments/requirements.lock`, generated with
`uv pip compile --generate-hashes` and installed with
`pip install --no-deps --require-hashes --only-binary=:all:`. No compiler runs inside the
image, so a wheel can never be silently rebuilt from source.

`environment_lock_hash` in every verification record is the SHA-256 of that lockfile.

### An undeclared dependency, found during containerisation

`ENVIRONMENT_MANIFEST.json` lists 12 packages. The declared interpreter
(`C:\Python\python.exe`) also carries **`cryptography 45.0.7`** and
**`pycryptodome 4.4.0`**, undeclared. `pypdf` needs `cryptography` for the AES handler used
by several encrypted disclosure PDFs, so on a clean Linux environment `assemble_evidence`
aborts with `DependencyError: cryptography>=3.1 is required for AES algorithm`.

Both are pinned in `reproducibility/environments/requirements.in` at the versions observed in the declared
interpreter. For the record: the later independent audit environment
(`archive/audits/PAKDD2027_AUDIT_20261112/env/pakdd2027-repro`) carries `cryptography 46.0.5`, and the AES
handler behaves identically across that range; 45.0.7 is pinned here because it is the
version in the interpreter the release manifest names.

The original manifest was incomplete. That is recorded, not papered over.

### Runtime environment variables

`PYTHONHASHSEED=0` (stable iteration order for report row order),
`PYTHONDONTWRITEBYTECODE=1` (the frozen release asserts no `.pyc` inside the sealed tree),
`TZ=UTC`, `LANG`/`LC_ALL=C.UTF-8`, `MPLBACKEND=Agg`, `MPLCONFIGDIR` under the home
directory.

---

## 3. What was changed to run on Linux, and what was not

The frozen research code is **executed, not re-implemented**. Five portability changes
were necessary; each is marked in the source and none touches an estimator or a threshold.

| Change | File | Reason | Scientific effect |
|---|---|---|---|
| Roots resolved from `VDQ_*` environment variables with `config/run_v1.json` as fallback | `src/release/common.py` | the release hard-codes `K:\...` absolute paths | none: same directories, same contents |
| `_PortablePath.__truediv__` normalises Windows separators in **data-recorded** relative paths (`evidence\acquisition\x.pdf`) | `src/release/common.py` | on Linux `\` is a filename character, so `ROOT / record['path']` fails | none: recorded strings keep their bytes, only the join is normalised |
| Repository root from `VDQ_REPOSITORY` | `src/release/vdq/io.py` | one hard-coded absolute path | none |
| `E4 = BASELINE_E4` (env-driven) | `src/release/final_analysis.py` | the sealed E4 comparison tree lives elsewhere on the mount | none: the same four files, hash-verified |
| Vendored-`pyarrow` inserts made conditional on the directory existing | `src/release/common.py` | the Windows run prepended a task-local Arrow build; the container uses the pinned wheel | none: the same pyarrow version either way |

The robustness and ablation scripts in `src/experiments/` are the executed originals with
five absolute roots replaced by environment-resolved variables. That transformation is
mechanically applied and recorded file by file, with source and output SHA-256, in
`src/experiments/PORT_MANIFEST.json`; regenerate it with `scripts/port_experiments.py`.

**Never changed:** cohort membership, canonicalisation rules and thresholds, gate
semantics, MRL/KM/RMST definitions, censoring rules, the bootstrap seed (2026110301) and
replicate count (2000), the identification rule for `S(h)`, or any expected value.

---

## 4. Running a reproduction

```bash
git clone https://github.com/nicholas-atptit/PAKDD27-PTIT.git
cd PAKDD27-PTIT

docker compose build
docker compose run --rm research validate      # roles, hashes, schema, pins
docker compose run --rm research smoke-test    # MODE A — no restricted data
docker compose run --rm research reproduce     # MODE B — needs ./local-data
```

`reproduce` runs, in dependency order:

1. **baseline** — `assemble_evidence` → `run_e4` → `evaluate_e4` → `build_chronology` →
   `final_analysis` → `build_failure_evidence` → `make_final_figures`
2. **robustness** — `build_context` → `verify_baseline` (a gate) → `r1_loso` → `r2_boundary`
   → `r3_evidence` → `r4_labels` → `independent_r2` → `independent_r3`
3. **ablations** — `ablations` (six gates through the implementation's own `omit` switch) →
   `ablations_gate_table`
4. **verify** — comparison against `reproducibility/expected_results.json`

Each stage runs in a **copy** of the frozen release under `/research/work`; the mounted
bundle is never written to. This copy-then-run step is the release's own documented
reproduction procedure.

### Ordering constraint

`reproduce-robustness` reads the final analytical cohort. Run standalone it reads the
*frozen* cohort from the mount; run inside `reproduce` it reads the *regenerated* one.
Both are legitimate and they answer different questions — "does the robustness layer
reproduce from published inputs" versus "does the whole chain reproduce end to end". The
verification record states which was used.

---

## 5. Verification semantics

`reproducibility/expected_results.json` declares 136 quantities across the corpus,
baseline, final cohort, matched comparison, main estimands, the six gate ablations, R1–R4
and the artefact set. Each carries:

```
experiment_id  stage  estimator  expected_value  tolerance  status_expected  output_path
```

Tolerances are chosen per quantity, not globally:

| kind | used for |
|---|---|
| `exact` | counts, cohort sizes, pair counts, identifiability verdicts |
| `absolute 1e-12` | every numeric estimand and every bootstrap endpoint |
| `sha256_identity` | the declared deterministic artefacts |

The verifier does **not** re-implement any estimator. Both the expected-value builder and
the verifier call `pakdd27.expected.build_payload`, so a verifier bug cannot mask a failed
reproduction: the same extraction runs on the published workspace and on the regenerated
one.

| status | meaning |
|---|---|
| `PASS` | reproduced within the declared tolerance |
| `FAIL` | reproduced outside tolerance |
| `BLOCKED_MISSING_DATA` | a required authorised input is absent |
| `NOT_IDENTIFIED` | the estimand is not mathematically identified; **no value is carried** |
| `NOT_ESTABLISHED` | no admissible data exist (R4 label accuracy); **no value is carried** |

`Recovery@100` for the final cohort and `RMST100` are `NOT_IDENTIFIED`: the risk set is
exhausted by censoring while `S(t) > 0`. The release reports bounds, and so does the
verifier. Classification accuracy against independent human labels is `NOT_ESTABLISHED`:
the second annotator column is a copy, so there is one annotator, not two.

### Byte identity versus numerical identity

The release's own repeatability check showed byte-identical outputs *within one directory*.
Across directories, provenance columns embed absolute paths, so byte identity is not
guaranteed even when every number is identical. `verify` therefore reports artefact SHA-256
comparison as a separate informational check and derives `PASS`/`FAIL` from the numerical
quantities. Any artefact whose bytes differ is listed by name in
`reproducibility/verification_report.md`; none is silently ignored.

---

## 6. Exit codes

| code | meaning |
|---|---|
| 0 | success |
| 2 | usage error |
| 3 | `BLOCKED_MISSING_DATA` — authorised inputs absent; **never** success |
| 4 | verification failed, or validation found a defect |
| 5 | a pipeline step returned non-zero |

`docker compose run` propagates these. CI asserts that every MODE B command returns 3 —
and never 0 — on a machine without the bundle.

---

## 7. Determinism

- No unseeded randomness in the estimators. The cluster bootstrap uses
  `numpy.random.default_rng(2026110301)` with 2000 security-cluster resamples; the
  fresh-evaluation draw uses seed 2026110204; the registry draw uses 20261101. All three
  are recorded in `expected_results.json`.
- `PYTHONHASHSEED=0` and `PYTHONDONTWRITEBYTECODE=1` are set in the image.
- `tests/smoke/test_measure.py::test_measure_is_deterministic` asserts in-process
  bit-reproducibility of the measurement layer.
- Legitimate nondeterminism: receipt timestamps and the absolute paths recorded inside
  provenance columns. Both are excluded from the numerical comparison, and named in the
  report whenever they cause a byte difference.

---

## 8. Resources

Measured on the reference run (Docker Desktop 4.99, Linux containers, x86_64):

| quantity | value |
|---|---|
| image size | ~0.96 GB uncompressed |
| bundle (read-only mount) | ~576 MB |
| workspace copy per run | ~178 MB |
| peak memory, baseline | under 1.5 GB |
| CPU | one core suffices; the pipeline is single-threaded apart from numpy |
| `compose.yaml` limits | 4 CPU / 6 GB, advisory |
| GPU | not used |

---

## 9. Deliberately not claimed

- **Not one-click public reproduction.** The price panel and the disclosure documents are
  licensed and are not in this repository. `DATA_AVAILABILITY.md` states exactly what is
  withheld, its SHA-256, and how a party with rights can supply it.
- **No population error rates, no semantic accuracy, no causal market effects.** The paper
  makes the same disclaimers.
- **No claim that the scarcity of strict source confirmation** (2 of 34) is a defect that
  reproduction could repair.

---

## 10. Historical record

Before this Docker system existed, reproduction was manual: a pinned CPython 3.13
environment, the release directory executed in place, and a documented list of rows that
fail *only* because a licensed file is withheld. That record is preserved verbatim at
`reproducibility/archive/REPRODUCIBILITY_manual_20261113.md`. It documents the licensing
boundary (52 shipped tests: 45 pass, 7 fail on missing licensed inputs) and the
`cryptography` gap independently. Its statement that the full pipeline *cannot* be
re-executed is superseded by the container workflow above, which supplies the licensed
inputs through a read-only mount instead of requiring them to be absent.
