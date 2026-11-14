# When Financial Event Data Fail — reproducibility package

Auditing disclosure reliability and downstream measurement integrity in four ASEAN equity
markets. This repository contains the research code, the published results, the manuscript,
and a Dockerised system that reproduces the paper's numbers from the paper's inputs.

```bash
git clone https://github.com/nicholas-atptit/PAKDD27-PTIT.git
cd PAKDD27-PTIT
docker compose build
docker compose run --rm research smoke-test   # no data needed
docker compose run --rm research reproduce     # needs authorised data, see below
```

---

## Paper

**When Financial Event Data Fail: Auditing Disclosure Reliability and Downstream
Measurement Integrity in ASEAN Equity Markets**

- Manuscript: [`manuscript/paper.pdf`](manuscript/paper.pdf) · source in [`manuscript/source/`](manuscript/source/)
- Supplementary: [`manuscript/supplementary.pdf`](manuscript/supplementary.pdf)
- Authors: **anonymous in the manuscript**. The author list is provisional and is not
  asserted here; `CITATION.cff` mirrors the anonymised manuscript.
- Status: **unpublished, under internal audit.** Typeset in the PAKDD/LNCS class for
  formatting only. This repository makes **no claim of PAKDD submission or acceptance**,
  and carries no DOI.

### Abstract

> Event studies and event-driven financial models depend on registries that turn
> heterogeneous corporate disclosures into dated events, yet construction errors are rarely
> traced to the outcomes they distort. We audit a four-market ASEAN registry (Indonesia,
> Malaysia, Thailand, Vietnam; January 2024–June 2026) whose original pipeline produced 57
> post-event price paths. Using captured exchange sources, we separate five record axes and
> document source-supported failures in event semantics, instrument identity, realization
> stage, canonicalization, identifier evaluation, trading clocks, reference prices and
> survival tails. Correction reduces the cohort to 34 events on 27 securities; the median
> maximum reference-relative loss is −17.00 % against −14.74 % in the original, a
> composition contrast rather than a paired effect, since the 18 matched events show a
> median paired change of zero. […] Recovery@100 and RMST100 become unidentifiable.

### Contributions

1. **Failure characterisation** — eleven mechanisms, nine established from captured sources
   and two under explicit assumptions, each with its own unit and denominator.
2. **Quality-control architecture** — five record axes the original pipeline conflated, plus
   measurement gates for anchors, trading clocks, corporate actions and boundaries.
3. **Downstream measurement integrity** — four contrasts (full cohort, matched events,
   common support, gate removal) showing how corrections change membership, chronology,
   paths, censoring and survival support.

The contribution is **reproducible failure mechanisms and controls, not validated population
error rates.**

---

## Reproducibility status

Measured on 2026-11-14 from the committed tree, not asserted from memory. Every row is
backed by a file listed under [Evidence](#evidence).

| Dimension | Status | Evidence |
|---|---|---|
| Environment reproducibility | **PASS** — image builds from a digest-pinned base; 36 hash-locked packages; `pip check` clean; lock recompiles byte-identically | `environments/requirements.lock` (sha256 `337039bb…`), `docker/README.md` |
| Input integrity | **PASS** — 3,380 files / 576,468,168 bytes re-hashed; panel and corrected-panel match the published SHA-256 | `reproducibility/runs/logs/validate_*.json` |
| Execution reproducibility | **PASS** — baseline (7 steps), robustness (8 steps), ablations (2 steps) all exit 0 | `reproducibility/runs/{baseline,robustness,ablations}/*_run.json` |
| Numerical agreement | **PASS** — 129 of 136 declared quantities within tolerance; **0 FAIL**; 4 `NOT_IDENTIFIED`; 3 `NOT_ESTABLISHED` | `reproducibility/expected_results.json`, `reproducibility/runs/verification_report.json` |
| Robustness reproduction | **PASS** — 27-security leave-one-out, boundary policy, evidence quality, R4 status, plus the independent R2/R3 re-implementations | `reproducibility/runs/robustness/robustness_run.json` |
| Ablation reproduction | **PASS** — all six gate removals reproduce membership, MRL and Recovery@20 changes | `reproducibility/runs/ablations/ablations_run.json` |
| Artefact agreement | **PASS (content)** — 8 byte-identical, 36 identical after line-ending/separator normalisation, 2 provenance-only, 12 figure binaries differ; **0 scientific differences** | `reproducibility/runs/artefact_content_diff.json` |
| Independent fresh-clone reproduction | **PASS ×2** — two clean clones, cold builds, isolated output and work directories; all five stages exit 0 in both | `reproducibility/fresh_clone_acceptance.md` |
| Determinism | **PASS (values and bytes)** — 136/136 quantities and 58/58 artefact SHA-256 identical between the two independent runs; 0 differences | `reproducibility/fresh_clone_acceptance.md`, `scripts/compare_runs.py` |
| Unresolved scientific discrepancies | **none found**, but two estimands remain non-identifiable by construction | §Expected results |

**What PASS means and does not mean.** It means an independent researcher, given the same
authorised inputs, gets the published numbers. It does **not** mean the paper's substantive
claims are correct: classification accuracy against independent human labels remains
`NOT_ESTABLISHED` (there is one annotator and the second column is a byte-identical copy),
and day-100 recovery is not identified. Those are properties of the evidence, not of the
software, and no amount of reproduction repairs them.

### A note on byte identity

The published release was produced on Windows. Reproduced artefacts differ from it in
exactly three ways, each measured and each non-scientific:

| Cause | Effect | Evidence |
|---|---|---|
| CSV line endings (CRLF → LF) | every CSV differs by one byte per row; identical after normalisation | measured: 227,976 → 227,557 bytes, delta 419 = 419 CRLF pairs; files then byte-identical |
| Platform path separators inside values (`evidence\documents\x.pdf` → `evidence/documents/x.pdf`) | same recorded value, different separator | `artefact_content_diff.json` |
| Figure binaries (PNG/PDF/SVG) | producer strings and font metrics differ | 12 artefacts classified `BINARY_NO_CONTENT_MODEL`; their `*_data.csv` sources are content-identical |

Byte identity across operating systems is therefore **not** claimed. Content identity is.

---

## Repository structure

```text
PAKDD27-PTIT/
├── README.md  REPRODUCIBILITY.md  DATA_AVAILABILITY.md  LICENSE  CITATION.cff
├── Dockerfile  compose.yaml  .dockerignore  .env.example
├── docker/entrypoint.sh          # installed as `research`
├── src/
│   ├── pakdd27/                  # reproduction control plane (CLI, validate, verify)
│   ├── release/                  # frozen pipeline, 5 documented portability changes
│   └── experiments/              # executed R1–R4 + six-gate ablations (+ PORT_MANIFEST.json)
├── scripts/                      # bundle export, porting, expected-results, content diff
├── configs/  environments/  tests/
├── data/{public,manifests,sample}/
├── results/{baseline,robustness,ablations}/   # published reference outputs
├── manuscript/{paper.pdf,supplementary.pdf,source/}
├── reproducibility/{expected_results.json,validation_rules.yaml,verification_report.md}
├── paper_outputs/                # the published research releases (unchanged)
├── PAKDD2027_*/  PAKDD27_*/      # audit, adversarial review, experiments, robustness
└── .github/workflows/{reproducibility,full-reproduction}.yml
```

`paper_outputs/`, `PAKDD2027_AUDIT_*`, `PAKDD2027_FINAL_ADVERSARIAL_AUDIT_*`,
`PAKDD27_ROBUSTNESS_*`, `PAKDD27_FINAL_EXPERIMENTS_*` and `READY_FOR_SUPERVISOR/` are frozen
research assets. They were **not** modified; the Docker work is additive.

---

## Quick start

Requirements: Docker 24+ with the compose plugin, ~4 GB free disk, 2 GB RAM.

### Unix-like terminals

```bash
git clone https://github.com/nicholas-atptit/PAKDD27-PTIT.git
cd PAKDD27-PTIT
docker compose build
docker compose run --rm research validate
docker compose run --rm research smoke-test
docker compose run --rm research reproduce
```

### Windows PowerShell

```powershell
git clone https://github.com/nicholas-atptit/PAKDD27-PTIT.git
Set-Location PAKDD27-PTIT
docker compose build
docker compose run --rm research validate
docker compose run --rm research smoke-test
docker compose run --rm research reproduce
```

Same arguments in both shells; only quoting differs. `docker compose run` propagates the
container exit code, so `$LASTEXITCODE` / `$?` is meaningful: **3 means the authorised data
is absent**, 4 means verification failed.

### Command reference

| Command | Does | Data | Exit |
|---|---|---|---|
| `validate` | roles, SHA-256 of every input, schema, pins | needed | 0 / 3 / 4 |
| `smoke-test` | MODE A functional test on synthetic fixtures | **no** | 0 / 4 |
| `reproduce-baseline` | B0 → Final, tables, six figures | needed | 0 / 3 / 5 |
| `reproduce-robustness` | R1 leave-one-out, R2 boundary, R3 evidence, R4 status, independent R2/R3 | needed | 0 / 3 / 5 |
| `reproduce-ablations` | six quality-gate removals | needed | 0 / 3 / 5 |
| `reproduce` | all of the above, then `verify` | needed | 0 / 3 / 4 / 5 |
| `verify` | compare with published values at declared tolerances | needed | 0 / 3 / 4 |
| `report` | print the acceptance summary | — | 0 |
| `selfcheck` | pins and imports only | **no** | 0 / 4 |

`--deep` re-hashes every bundle file; `--force` rebuilds the workspace copy.

---

## Public smoke test (MODE A)

```bash
docker compose run --rm research smoke-test
```

47 checks on synthetic fixtures through the **real** frozen code: MRL / first-passage
recovery / relapse, Kaplan–Meier ties and Greenwood sums, RMST integration, identifiability
(an unidentified `S(h)` stays `NaN`, never 0), QC4 canonicalisation C1/C4/C5, QC7 stale-run
and QC6 discontinuity classification, QC9 boundaries, market cut-off timing, end-to-end
censoring (`NEXT_PRIMARY_SHOCK`, `PRICE_DISCONTINUITY`, `ADMINISTRATIVE_END`), MRL
recomputable from retained paths at 1e-12, gate removal changing results, in-process
determinism, and Linux path portability.

**This is not reproduction of the published results.** It validates the software.

---

## Full empirical reproduction (MODE B)

The licensed price series and third-party disclosure documents are **not** in this
repository and cannot be. Supply them as a read-only bundle:

```bash
python scripts/export_restricted_bundle.py --repository /path/to/research/repo --out local-data
docker compose run --rm research validate --deep
docker compose run --rm research reproduce
```

`local-data/` is git-ignored, excluded from the build context, and mounted read-only.
Without it every MODE B command exits **3** and says so. See
[`DATA_AVAILABILITY.md` §7](DATA_AVAILABILITY.md) for the exact file list, sizes, SHA-256
and how a party with rights obtains each item.

---

## Expected results

Reference values live in [`reproducibility/expected_results.json`](reproducibility/expected_results.json)
(136 quantities, 58 artefacts). The headline set:

| Quantity | Expected | Tolerance | Status |
|---|---:|---|---|
| Exchange disclosure frame | 25,657 | exact | PASS |
| Reviewed registry | 359 | exact | PASS |
| B0 outcome records / securities | 57 / 33 | exact | PASS |
| Final candidates | 46 | exact | PASS |
| Final outcome records / securities | **34 / 27** | exact | PASS |
| Distinct price-path episodes | **33** | exact | PASS |
| Source-linked matched pairs / securities | 18 / 14 | exact | PASS |
| Median MRL (final cohort) | −0.169953244093563 (−17.00 %) | 1e-12 | PASS |
| KM Recovery@20 | 0.9411764705882353 | 1e-12 | PASS |
| KM Recovery@40 / @60 | 0.9705882352941176 | 1e-12 | PASS |
| KM Recovery@100 | — | — | **NOT_IDENTIFIED** |
| RMST(100) | — | — | **NOT_IDENTIFIED** |
| Bootstrap recovery@100 CI | — | — | **NOT_IDENTIFIED** (1,305 of 2,000 draws unidentified) |
| R4 classification accuracy | — | — | **NOT_ESTABLISHED** |
| R4 independent annotators / queue | 1 / 95 | exact | PASS (status `NOT_ESTABLISHED`) |

The four `NOT_IDENTIFIED` entries carry **no value**. The risk set is exhausted by censoring
while `S(t) > 0`, so day-100 recovery has only a bound, `[1−S(t_max), 1]`. The release
reports the bound; so does the verifier. Filling those cells with a point estimate would be
a fabrication, and nothing in this system does that.

---

## Tables, figures and reproducibility mapping

| Paper item | Artefact | Generating script | Input | Command |
|---|---|---|---|---|
| Table 1 — failure mechanisms | `QC_FAILURE_MODE_EVIDENCE.csv` | `run_e4.py`, `evaluate_e4.py`, `build_failure_evidence.py` | frozen registry + captured sources | `reproduce-baseline` |
| Table 2 — full-cohort contrasts | `BASELINE_VS_FINAL.csv` | `final_analysis.py` | B0 + final cohort | `reproduce-baseline` |
| Table 3 — paired MRL by estimand | `MATCHED_EVENT_COMPARISON.csv`, `COMMON_SUPPORT_ANALYSIS.csv` | `final_analysis.py` | 18 source-linked pairs | `reproduce-baseline` |
| Table 4 — one-gate-removal contrasts | `FINAL_QC_ABLATIONS.csv` | `final_analysis.py` | 13 engine conditions | `reproduce-baseline` |
| Figure 1 — paired MRL change | `figures/figure4_matched_impact.{png,pdf,svg}` | `make_final_figures.py` | `figure4_matched_impact_data.csv` | `reproduce-baseline` |
| Figure 2 — Kaplan–Meier recovery | `figures/figure6_recovery_support.{png,pdf,svg}` | `make_final_figures.py` | `figure6_recovery_support_data.csv` | `reproduce-baseline` |
| Figures 1–6 (pipeline, taxonomy, composition, matched, ablations, support) | `figures/FIGURE_MANIFEST.csv` | `make_final_figures.py` | per-figure `*_data.csv` | `reproduce-baseline` |
| R1 leave-one-security-out | `robustness/loso_summary.json`, `loso_security_results.csv` | `r1_loso.py` | final cohort + panel | `reproduce-robustness` |
| R2 boundary policy | `robustness/boundary_policy_cohort_stats.csv` | `r2_boundary.py`, `independent_r2.py` | cohort + panel | `reproduce-robustness` |
| R3 evidence quality | `robustness/evidence_quality_scenarios.csv` | `r3_evidence.py`, `independent_r3.py` | audit ledger | `reproduce-robustness` |
| R4 independent labels | `robustness/independent_label_provenance.json` | `r4_labels.py` | review workbook | `reproduce-robustness` |
| Six gate ablations | `ABLATIONS/gate_summary.csv`, `gate_event_changes.csv`, `gate_mrl_differences.csv` | `ablations.py`, `ablations_gate_table.py` | registry + panel | `reproduce-ablations` |

---

## Robustness experiments

- **R1 leave-one-security-out** — all 27 securities; the median never crosses zero, but its
  exact value is fixed by two order statistics. The historical boundary policy attenuates it
  to −9.8 %; excluding the seven events without a recoverable source gives −10.0 %.
- **R2 boundary policy** — next-event (A) vs next-outcome-eligible (B), everything else held
  fixed; both policies and the supplementary C/A0 are reported separately.
- **R3 evidence quality** — E0–E6 sensitivity populations. These are sensitivity scenarios,
  not revised cohorts; the original 34-event cohort is preserved.
- **R4 independent labels** — `ACCURACY NOT ESTABLISHED`. The second annotator column is a
  byte-identical copy of the first, and no adjudication is recorded. A 95-item annotation
  queue is produced for genuine independent labelling.

## Ablations

Six gates removed one at a time through the implementation's own `omit` switch, from an
identical baseline context. Semantic, canonical and boundary controls change membership and
paths; the reference, clock and corporate-action gates change neither membership nor the
loss measure, though the clock gate lengthens two paths. Effects interact and are not
additive — the paper says so, and the produced table shows it.

---

## Known limitations

1. **Data are licensed.** Full reproduction requires authorised access; this is not
   one-click public reproducibility and is not presented as such.
2. **Day-100 recovery is not identified.** Only a bound is defensible; see above.
3. **Classification accuracy is not established.** One annotator, and the second column is
   a copy.
4. **Two of 34 outcomes are strictly source-confirmed.** The rest rest on working
   interpretations. Reproduction does not change that.
5. **Cross-OS byte identity does not hold** (line endings, path separators, figure producer
   strings). Content identity does.
6. **The original `ENVIRONMENT_MANIFEST.json` is incomplete** — it omits `cryptography` and
   `pycryptodome`, without which document parsing aborts. Recorded in
   [`REPRODUCIBILITY.md` §2](REPRODUCIBILITY.md), not silently repaired in place.

---

## Citation

This work is unpublished. Cite the repository, not a venue:

```bibtex
@software{pakdd27ptit2026,
  title  = {When Financial Event Data Fail: Auditing Disclosure Reliability and
            Downstream Measurement Integrity in ASEAN Equity Markets},
  author = {{PAKDD27-PTIT project}},
  year   = {2026},
  note   = {Unpublished manuscript and reproducibility package},
  url    = {https://github.com/nicholas-atptit/PAKDD27-PTIT}
}
```

See [`CITATION.cff`](CITATION.cff). Author identity is not asserted; the manuscript is
anonymised.

## License and contact

Code: **MIT** ([`LICENSE`](LICENSE)). Manuscript and figures: all rights reserved by the
authors. Data: not redistributed — see [`DATA_AVAILABILITY.md`](DATA_AVAILABILITY.md).
Contact: open an issue on this repository. No author email is published.

---

## Evidence

| File | Contents |
|---|---|
| `reproducibility/runs/verification_report.json` | every experiment: expected, reproduced, difference, tolerance, status |
| `reproducibility/runs/verification_report.md` | human-readable version |
| `reproducibility/runs/artefact_content_diff.json` | why each artefact's bytes differ, classified |
| `reproducibility/runs/logs/validate_*.json` | input hash receipts |
| `reproducibility/runs/{baseline,robustness,ablations}/*_run.json` | per-step timing, exit codes, artefact hashes |
| `reproducibility/runs/smoke_full.stdout.txt` | 47-check MODE A log |
| `reproducibility/fresh_clone_acceptance.md` | two independent clean-clone runs and their comparison |
| `src/experiments/PORT_MANIFEST.json` | every path literal replaced during Linux porting |

Prior manual documentation is preserved in `reproducibility/archive/`.
