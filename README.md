<div align="center">
<img src="docs/assets/research-title.svg" width="100%" alt="When Financial Event Data Fail: Auditing Disclosure Reliability and Downstream Measurement Integrity in ASEAN Equity Markets">

<br>

**Anonymous manuscript** · author list provisional and not asserted<br>
**unpublished, under internal audit** · no venue claim · no DOI

<br>

*How construction errors in a four-market ASEAN event registry reach the published
measurements —*<br>
*and which controls change them.*

<br>

<a href="manuscript/paper.pdf">Paper</a> &nbsp;·&nbsp;
<a href="manuscript/supplementary.pdf">Supplementary</a> &nbsp;·&nbsp;
<a href="#results">Results</a> &nbsp;·&nbsp;
<a href="#reproducibility-status">Reproducibility</a> &nbsp;·&nbsp;
<a href="#reproduce">Reproduce</a> &nbsp;·&nbsp;
<a href="DATA_AVAILABILITY.md">Data</a> &nbsp;·&nbsp;
<a href="#citation">Citation</a> &nbsp;·&nbsp;
<a href="docs/">Docs</a>

</div>

---

## Overview

Event studies and event-driven financial models do not observe events; they observe a
**registry** that states which events happened, to which security, and when the market could
first react. In emerging markets that registry is assembled from exchange feeds published in
different languages, with different archives, timestamp precision and filing conventions. One
takeover produces a proposal, an approval, a tender notice, a result notice and a
clarification — and a notice filed under an issuer's code may concern a shareholder's trade, a
warrant, or a subsidiary rather than the ordinary share whose price is measured.

Construction errors do not stay in the registry. They change which price paths are measured,
where each starts, which pre-event price anchors it, when it is truncated by the next event, and
whether a survival estimator still has observations at the reported horizon. A pipeline can be
perfectly deterministic and still measure the wrong thing: reproducibility guarantees identical
outputs from identical inputs, not that the inputs encode the intended events.

This repository audits one such registry — a **four-market ASEAN primary-shock registry**
(Indonesia, Malaysia, Thailand, Vietnam; January 2024 – June 2026) — and traces source-verified
construction failures through canonicalisation, observation eligibility and censoring into the
measurements a financial study reports.

**The contribution is reproducible failure mechanisms and controls, not validated population
error rates.** Eleven failure mechanisms are documented, nine established from captured sources
and two under explicit assumptions. Five record axes that the original pipeline conflated are
separated and given measurement gates. Four contrasts — full cohort, matched events, common
support, gate removal — show where corrections change membership, chronology, paths, censoring
and survival support, and where they do not.

| Scope | Value |
|---|---|
| Markets | Indonesia (IDX), Malaysia (Bursa), Thailand (SET), Vietnam (HOSE) |
| Event window | 1 January 2024 – 1 June 2026; frozen price panel ends 29 May / 1 June 2026 |
| Captured disclosures | 25,657 official disclosures; 196-security study universe, 187 with at least one disclosure |
| Reviewed registry | 359 records against 115 captured source artefacts |
| Original cohort (B0) | 57 outcome events on 33 securities |
| Final cohort | **34 outcome events on 27 securities**, 33 distinct price-path episodes |
| Source-linked matches | 18 pairs on 14 securities; 7 further unsourced pairs reported separately |

<br>

<img src="docs/assets/cohort-flow.svg" width="100%" alt="Cohort flow: 25,657 captured disclosures, 107 canonical primary shocks, 57 original outcomes on 33 securities, 46 active candidates, 34 final outcomes on 27 securities">

<details>
<summary><strong>Abstract</strong> — verbatim from the manuscript</summary>

<br>

> Event studies and event-driven financial models depend on registries that turn heterogeneous
> corporate disclosures into dated events, yet construction errors are rarely traced to the
> outcomes they distort. We audit a four-market ASEAN registry (Indonesia, Malaysia, Thailand,
> Vietnam; January 2024–June 2026) whose original pipeline produced 57 post-event price paths.
> Using captured exchange sources, we separate five record axes (underlying-event validity,
> disclosure role, focal entity, instrument, outcome eligibility) and document source-supported
> failures in event semantics, instrument identity, realization stage, canonicalization,
> identifier evaluation, trading clocks, reference prices and survival tails. Correction reduces
> the cohort to 34 events on 27 securities; the median maximum reference-relative loss is
> −17.00 % in the corrected cohort against −14.74 % in the original, a composition contrast
> rather than a paired effect, since the 18 matched events show a median paired change of zero.
> Of 18 source-linked matched events, 14 paths are unchanged; four changes, driven by root
> replacement and next-event boundaries, give a mean paired difference of −2.64 pp (median 0),
> while complete common windows of 40–100 observations show none. Six gate-removal ablations
> show that semantic, canonical and boundary controls alter membership and paths, whereas
> reference, clock and corporate-action gates alter neither membership nor the loss measure,
> though the clock gate does lengthen two paths. Leave-one-security-out over all 27 securities
> never moves the median across zero, though its exact value is fixed by two order statistics;
> the historical boundary policy attenuates it to −9.8 % and excluding the seven events without
> a recoverable source gives −10.0 %. Recovery@100 and RMST100 become unidentifiable, and
> Recovery@100 becomes identified again once one censored security is removed — a security
> whose own filing states that the transaction did not require disclosure under the
> material-transaction rule. The contribution is reproducible failure mechanisms and controls,
> not validated population error rates.

</details>

---

## Research highlights

**1. The failures are enumerated, sourced and unit-specific.** Eleven mechanisms — semantic
misclassification, subject/issuer confusion, instrument confusion, unrealised disclosures, stage
splitting, blank-identifier matching, stale price clocks, stale anchors, cached boundaries,
unvalidated corporate actions and survival tails — each with its own counting unit and
denominator. Counts are verified counterexamples, not population error rates, and are not
additive because the denominators differ.

**2. One label per disclosure is the structural defect.** The audit registry stores five
separate axes: underlying-event validity, disclosure role, focal entity, instrument and outcome
eligibility. A record can then be *a valid event about a warrant* — ineligible for a share-price
outcome — or *a follow-up to a valid event*, which is part of an event rather than its start.
Eleven of the 57 original outcomes rested on warrant or rights notices.

**3. Reproducibility is not validity.** The original pipeline was rebuilt independently and
matched 627 saved metrics within 10⁻¹² while containing the failures tabulated in the
manuscript. Determinism was never the problem; semantics were.

**4. The estimand decides the answer.** Across the 18 source-linked pairs, complete common
horizons of 40, 60 and 100 observations show **zero** difference for every supported pair, the
equal-clock prefix shows +0.80 pp, the identical-calendar intersection +1.32 pp, and the full
retained path −2.64 pp (median 0). Four pairs change, each through a traceable mechanism: root
replacement, re-anchoring, boundary propagation.

**5. Identification is reported, not manufactured.** After correction the longest duration is
administratively censored at 60 with Ŝ(60) = 0.0294, so Recovery@100 and RMST(100) are bounded
but **not identified**. The release reports the bounds [97.06 %, 100 %] and [5.68, 6.85] and
carries no point value for either. A carried-forward Kaplan–Meier number would have no data
behind it.

---

## Methodology

<img src="docs/assets/methodology-overview.svg" width="100%" alt="Six-stage methodology: evidence capture and integrity; a five-axis audit registry; six removable quality gates; estimands on a clock-valid price path; an identification check before reporting; independent verification">

Every box corresponds to a section of the manuscript or of `REPRODUCIBILITY.md`; nothing is
inferred from the code alone. The frozen pipeline is **executed, not re-implemented**: five
documented portability changes in `src/release/` and eleven mechanically ported files in
`src/experiments/` replace absolute roots, each recorded with source and output SHA-256 in
[`src/experiments/PORT_MANIFEST.json`](src/experiments/PORT_MANIFEST.json). No estimator,
threshold, cohort definition or expected value was touched.

Formal detail — the effective-session rule, anchor admissibility, the MRL / recovery / RMST
definitions, the identification criterion and the six gates — is in
**[docs/methodology.md](docs/methodology.md)**; the long form is manuscript Sections 3–5.

---

## Results

Correction removes 23 net outcome events and six securities. Median maximum reference-relative
loss (MRL) moves from −14.74 % to −17.00 %, but this is a **composition contrast, not a paired
effect**: the 18 matched events show a median paired change of zero.

| Full-cohort contrast | B0 original | Final |
|---|---:|---:|
| Events / securities / recurring securities | 57 / 33 / 12 | **34 / 27 / 4** |
| Valid pre-event references | 51 / 57 | 34 / 34 |
| Median MRL (%) | −14.7436 | **−16.9953** |
| MRL quartiles Q25, Q75 (%) | −30.76, −1.60 | −25.15, −2.71 |
| Recovery@20 (KM, %) | 89.0526 | 94.1176 |
| Recovery@40 / @60 (KM, %) | 89.0526 / 91.7895 | 97.0588 / 97.0588 |
| Recovery@100 (KM, %) | 91.7895 | **NOT_IDENTIFIED** |
| RMST(100), observations | 12.6954 | **NOT_IDENTIFIED** |
| Relapse | 11 / 48 | 7 / 31 |
| Censored: next event / administrative | 3 / 1 | 0 / 1 |

Full-cohort rows are descriptive; the composition differs between the two columns. Bold marks the
quantities that change or lose identification.

**Paired MRL differences** (percentage points, 18 source-linked pairs). Each estimand has its
own supported subset — the choice of estimand matters more than the summary:

| Estimand | Pairs | Mean | Median |
|---|---:|---:|---:|
| Complete common horizon h = 20 | 15 | +0.06 | 0 |
| Complete common horizon h = 40 / 60 / 100 | 12 / 12 / 10 | 0 | 0 |
| Equal valid-clock prefix | 18 | +0.80 | 0 |
| Identical-calendar intersection | 17 | +1.32 | 0 |
| Full retained path | 18 | **−2.64** | 0 |

**One-gate-removal contrasts** against the final cohort (N = 34). Paired Δ is the mean over
records present in both runs; a positive value means a less negative MRL without the gate.
Effects interact and are not additive.

| Removed gate | N | Added | Removed | Δ paths | Paired Δ (pp) | Rec@20 Δ (pp) |
|---|---:|---:|---:|---:|---:|---:|
| Semantic | 56 | 25 | 3 | 1 | +1.74 | −5.23 |
| Canonical | 38 | 5 | 1 | 3 | +0.87 | −2.01 |
| Boundaries | 32 | 0 | 2 | 3 | +2.36 | −0.37 |
| Price clock | 34 | 0 | 0 | 2 | 0 | 0 |
| Reference | 34 | 0 | 0 | 0 | 0 | 0 |
| Corporate action | 34 | 0 | 0 | 0 | 0 | 0 |

The three zero rows do **not** show that those gates are unnecessary: removing them admits no
event, because no candidate reaches them once the upstream gates have acted. Removing the price
clock still lengthens two matched paths, and with the corporate-action gate off seven excluded
Thai candidates acquire a 202-session path while remaining excluded for other reasons.

**Sensitivity.** Leave-one-security-out over all 27 securities produces only five distinct median
values (−17.81, −17.60, −17.00, −16.39, −13.80 %) and never crosses zero; with n = 33 the median
is an order statistic, so the range is a parity artefact rather than a sequence of independent
perturbations. The historical boundary policy (A0) reduces the cohort to 32 events and moves the
median to −9.75 %; policy C changes 14 paths and gives −9.50 %. Boundary construction therefore
accounts for about 7 pp of the 17 pp headline loss — and that 7 pp is not independent
corroboration of the ablation, because A0 and the boundary-gate removal are the same experiment
described twice. The executed sensitivity grid — 27 omissions, four boundary policies and nine
evidence populations — produces only ten distinct cohort medians, so the number of scenarios
overstates the independent variation examined. Every restriction leaves the median MRL clearly
negative: **the sign survives, the magnitude does not.**

Full tables, per-event decompositions and the source of every number are in
**[docs/results.md](docs/results.md)**; the manuscript passages are Sections 6–8.

---

## Reproducibility status

Measured on 2026-11-14 from the committed tree against the published artefacts, then repeated by
two independent fresh clones. Every row is backed by a tracked file named in the
[evidence trail](#evidence-trail).

| Dimension | Status | Evidence |
|---|---|---|
| Environment | **PASS** — digest-pinned base image, 36 hash-locked packages, `pip check` clean at build time | `Dockerfile`, `reproducibility/environments/requirements.lock` |
| Input integrity | **PASS** — 3,380 files / 576,468,168 bytes re-hashed; panel and corrected panel match the published SHA-256 | `reproducibility/verification_report.json` |
| Execution | **PASS** — baseline (7 steps), robustness (8 stages), ablations (2 stages) all exit 0 | `reproducibility/verification_report.json` |
| Numerical agreement | **PASS** — verifier tally over the 136 declared quantities: 129 PASS, 4 `NOT_IDENTIFIED`, 3 `NOT_ESTABLISHED`, **0 FAIL** | `reproducibility/expected_results.json`, `reproducibility/verification_report.md` |
| Scientific non-results | 4 `NOT_IDENTIFIED` and 1 `NOT_ESTABLISHED` carry **no value**; the other 2 `NOT_ESTABLISHED` rows are counts (1 annotator, 95 queue items) that reproduce exactly | `reproducibility/verification_report.md` |
| Robustness / ablations | **PASS** — 27-security leave-one-out, four boundary policies, seven evidence populations, R4 status, independent R2/R3 re-implementations, six gate removals | `results/robustness/`, `results/ablations/` |
| Artefact agreement | **PASS (content)** — 0 scientific differences: 8 byte-identical, 36 identical after normalisation, 2 provenance-only, 12 figure binaries | `reproducibility/artefact_content_diff.json` |
| Independent fresh clone | **PASS ×2** — two clean clones, cold builds, isolated output and work directories, all stages exit 0 in both | `reproducibility/fresh_clone_acceptance.md` |
| Determinism | **PASS** — 136/136 quantities and 58/58 artefact SHA-256 identical between the two runs | `reproducibility/fresh_clone_acceptance.md`, `scripts/compare_runs.py` |

<br>

<img src="docs/assets/verification-ledger.svg" width="100%" alt="Verification ledger: of 136 declared quantities 129 pass within tolerance, 4 are not identified and 3 are not established, none fails; of 58 artefacts 8 are byte-identical, 36 match after normalisation, 2 differ only in provenance columns and 12 are figure binaries differing in producer metadata">

<br>

**What PASS means, and what it does not.** It means an independent researcher, given the same
authorised inputs, gets the published numbers: the software and the frozen pipeline agree with
the record. Two of the `NOT_ESTABLISHED` rows are bookkeeping, not disagreement: the annotator
count (1) and the annotation-queue length (95) reproduce exactly, and the verifier marks them
`NOT_ESTABLISHED` because the question they belong to has no admissible label set. It does **not** mean the paper's substantive claims are correct. Classification
accuracy against independent human labels is `NOT_ESTABLISHED` — there is one annotator and the
second column is a byte-identical copy — and day-100 recovery is not identified because the risk
set is exhausted by censoring. Those are properties of the evidence, not of the software, and no
amount of reproduction repairs them.

**Byte identity is not claimed across operating systems.** The published release was produced on
Windows; the reproduction runs on Linux. CSV line endings (CRLF → LF), platform path separators
inside recorded values, and figure producer strings all differ, and each difference is measured
and classified in `reproducibility/artefact_content_diff.json`. Content identity is claimed; byte
identity is claimed only within a platform.

---

## Reproduce

Requirements: Docker 24+ with the compose plugin, Linux containers, ~4 GB free disk, ~2 GB RAM.

```bash
git clone https://github.com/nicholas-atptit/PAKDD27-PTIT.git
cd PAKDD27-PTIT

docker compose build
docker compose run --rm research validate       # roles, SHA-256 of every input, schema, pins
docker compose run --rm research smoke-test     # 47 checks; no restricted data needed
docker compose run --rm research reproduce      # baseline → robustness → ablations → verify
docker compose run --rm research report         # acceptance summary of the last run
```

The same arguments work in PowerShell; only quoting differs. `docker compose run` propagates the
container exit code, so `$LASTEXITCODE` and `$?` are meaningful:

| Code | Meaning |
|---|---|
| 0 | success |
| 2 | usage error — unknown command or bad argument |
| 3 | `BLOCKED_MISSING_DATA` — authorised inputs absent; **never** success |
| 4 | verification failed, or validation found a defect |
| 5 | a pipeline step returned non-zero |

### Full empirical reproduction needs authorised data

The licensed price series and third-party disclosure documents are **not in this repository and
cannot be**. Supply them as a read-only bundle:

```bash
python scripts/export_restricted_bundle.py --repository /path/to/research/repo --out local-data
docker compose run --rm research validate --deep
docker compose run --rm research reproduce
```

`local-data/` is git-ignored, excluded from the build context and mounted read-only. Without it
every MODE B command exits **3** and says so. The exact file list, sizes and SHA-256 are in
[`DATA_AVAILABILITY.md`](DATA_AVAILABILITY.md) §7. **This is not one-click public reproducibility,
and it is not presented as such.**

### Command reference

| Command | Does | Data | Exit |
|---|---|---|---|
| `validate` | roles, SHA-256 of every input, schema, pins | needed | 0 / 3 / 4 |
| `smoke-test` | MODE A functional test on synthetic fixtures | **no** | 0 / 4 |
| `reproduce-baseline` | B0 → final cohort, tables, six figures | needed | 0 / 3 / 5 |
| `reproduce-robustness` | R1 leave-one-out, R2 boundary, R3 evidence, R4 status, independent R2/R3 | needed | 0 / 3 / 5 |
| `reproduce-ablations` | the six gate-removal experiments | needed | 0 / 3 / 5 |
| `reproduce` | all of the above, then `verify` | needed | 0 / 3 / 4 / 5 |
| `verify` | compare against published values at declared tolerances | needed | 0 / 3 / 4 |
| `report` | acceptance summary from the last run | — | 0 |
| `selfcheck` | pins and imports only | **no** | 0 / 4 |

Regenerated tables, figures and the verification report are written under
`reproducibility/runs/`, which is git-ignored so a run can never be mistaken for the published
record; the published reference copies they are compared against live in `results/`.

`--deep` re-hashes every bundle file; `--force` rebuilds the workspace copy. The smoke test
validates the **software**, not the paper: 47 checks on synthetic fixtures through the real frozen
functions — MRL, first-passage recovery and relapse, Kaplan–Meier ties and Greenwood sums, RMST
integration, identifiability (an unidentified Ŝ(h) stays `NaN`, never 0), canonicalisation, stale
and discontinuous row classification, boundary rules, market cut-off timing, end-to-end censoring,
gate removal changing results, in-process determinism, and Linux path portability.

---

## Repository layout

```text
PAKDD27-PTIT/
├── README.md  REPRODUCIBILITY.md  DATA_AVAILABILITY.md  SOURCE_PROVENANCE.md
├── LICENSE  CITATION.cff  Dockerfile  compose.yaml  .env.example
├── docs/                          landing-page figures, methodology, results, limitations, migration map
├── src/
│   ├── pakdd27/                   reproduction control plane (CLI, validate, verify, smoke)
│   ├── release/                   the frozen pipeline, executed not re-implemented
│   └── experiments/               executed R1–R4 and the six-gate ablations (+ PORT_MANIFEST.json)
├── scripts/                       bundle export, porting, expected results, run comparison
├── configs/                       frozen policy and analysis configuration
├── data/
│   ├── public/audit/              released event-audit and evidence ledgers
│   ├── manifests/                 restricted-input contract: paths, roles, SHA-256
│   └── sample/                    why there are no sample files: fixtures are generated in memory
├── results/                       published reference outputs, by analysis family
├── reproducibility/
│   ├── docker/                    entrypoint installed as the `research` CLI
│   ├── environments/              requirements.in and the 36-package hash-locked lock
│   ├── expected_results.json      the 136 declared quantities and 58 artefacts
│   ├── verification_report.*      every experiment: expected, reproduced, difference, status
│   ├── artefact_content_diff.json why each artefact's bytes differ, classified
│   ├── fresh_clone_acceptance.md  two independent clean-clone runs
│   └── runs/                      per-run logs, git-ignored by policy
├── tests/smoke/                   47 checks against the frozen measurement layer
├── manuscript/                    paper.pdf, supplementary.pdf, LaTeX source and figures
└── archive/                       frozen research packages, preserved and indexed
    ├── releases/                  the 19 published release directories
    ├── experiments/               robustness (2026-11-13) and final experiments (2026-11-14)
    ├── audits/                    the audit and the adversarial re-audit
    ├── publication-audit/         publication gate: inclusion register, integrity report
    ├── repository-audit/          inventory, migration manifest, repository map, rollback
    └── supervisor/                the supervisor hand-off package
```

`archive/` holds the **frozen research packages** — the 19 published releases, the executed
robustness and ablation runs, the two audits, the publication and repository governance records,
and the supervisor hand-off. Their contents are byte-identical to what was published; only their
location in this tree changed. The containerisation work is additive and none of them was
modified. See [`archive/README.md`](archive/README.md) for the index and
[`docs/path-migration.md`](docs/path-migration.md) for the old → new path map, including every
historical reference that was deliberately left as written.

---

## Documentation

| Document | Contents |
|---|---|
| [docs/](docs/README.md) | documentation index, and how each page is sourced |
| [docs/methodology.md](docs/methodology.md) | effective sessions, anchors, estimands, identification, the six gates |
| [docs/results.md](docs/results.md) | failure mechanisms, cohort contrasts, paired and common-support estimands, ablations, sensitivity |
| [docs/limitations.md](docs/limitations.md) | the stated limitations, with the manuscript passage behind each |
| [docs/path-migration.md](docs/path-migration.md) | the old → new path map for the 2026-11 reorganisation, and every record left as written |
| [REPRODUCIBILITY.md](REPRODUCIBILITY.md) | environment pins, Linux porting, verification semantics, exit codes, determinism, resources |
| [DATA_AVAILABILITY.md](DATA_AVAILABILITY.md) | what is included, what is withheld, exact hashes, how a party with rights supplies it |
| [SOURCE_PROVENANCE.md](SOURCE_PROVENANCE.md) | where this repository came from and what was reclassified |
| [results/README.md](results/README.md) | which artefacts are published reference outputs and which are regenerated |

---

## Evidence trail

Every file below is tracked and renders on GitHub. Per-step run logs and per-run JSON records
live under `reproducibility/runs/`, which is git-ignored by policy: a regenerated run must never
be mistaken for the published record, so only consolidated, reviewed evidence is committed.

| File | Contents |
|---|---|
| `reproducibility/verification_report.json` | every experiment: expected, reproduced, difference, tolerance, status |
| `reproducibility/verification_report.md` | the same, human-readable, with each non-PASS item named |
| `reproducibility/expected_results.json` | the 136 declared quantities and 58 artefacts, with tolerances and seeds |
| `reproducibility/artefact_content_diff.json` | why each artefact's bytes differ, classified |
| `reproducibility/fresh_clone_acceptance.md` | two independent clean-clone runs, their isolation and their comparison |
| `reproducibility/validation_rules.yaml` | the rules `validate` enforces |
| `reproducibility/archive/` | the superseded manual reproduction record, preserved verbatim |
| `results/baseline/`, `results/robustness/`, `results/ablations/` | published reference outputs |
| `src/experiments/PORT_MANIFEST.json` | every path literal replaced during Linux porting |
| `manuscript/source/main.tex` | the manuscript source; the authority for every number quoted above |

---

## Limitations

1. **Data are licensed.** Full reproduction requires authorised access; see
   [`DATA_AVAILABILITY.md`](DATA_AVAILABILITY.md).
2. **Day-100 recovery is not identified.** Only a bound is defensible, and the cohort's single
   censored security is a filing that states its own transaction did not require disclosure.
3. **Classification accuracy is not established.** One annotator; the second column is a copy;
   no adjudication is recorded.
4. **Two of 34 outcomes are strictly source-confirmed**, and one of those was disclosed by the
   issuer as below its own materiality threshold. The main cohort retains unresolved
   underlying-event groups.
5. **The headline magnitude is choice-dependent.** The historical boundary policy and the
   exclusion of events without a recoverable source each attenuate the median by about 7 pp; with
   34 events the median is the mean of two adjacent order statistics.
6. **Five of the 34 events never trade below their anchor**, so "34 failures" is not a valid
   denominator: 29 events have a negative maximum loss.
7. **Cross-OS byte identity does not hold.** Content identity does.
8. **The sealed release's `ENVIRONMENT_MANIFEST.json` was incomplete** — it omits `cryptography`
   and `pycryptodome`, without which document parsing aborts. Recorded in `REPRODUCIBILITY.md` §2,
   not silently repaired.
9. **The estimand is the median event, not the median firm.** One row per security gives −13.62 %.
10. **All contrasts are descriptive.** No causal market effect is claimed.

The full statement, with the manuscript passage behind each item, is in
**[docs/limitations.md](docs/limitations.md)** and manuscript Section 9.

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

The **manuscript** is anonymised and its author list is provisional, so no individual authorship
is asserted by this page. The repository account and [`CITATION.cff`](CITATION.cff) are not
anonymised: `CITATION.cff` names a single maintainer identity for the software record, which is a
citation handle rather than an authorship claim. Its `title` field also still carries the earlier
subtitle *An Event-Data Validity Audit of a Four-Market ASEAN Primary-Shock Registry*; the title
above is the one on the manuscript, and `manuscript/source/main.tex` is authoritative. Both
discrepancies are flagged rather than silently rewritten.

---

## License

Code: **MIT** ([`LICENSE`](LICENSE)). The MIT grant covers `src/`, `tests/`, `scripts/`,
`configs/`, the derived analytical outputs under `results/`, and the four documentation figures
under `docs/assets/`, which were drawn for this package and contain no third-party material. It
does **not** extend to licensed market price data or third-party corporate disclosure documents
(neither is distributed here), or to the manuscript and its figures, which remain all rights
reserved while unpublished.

Contact: open an issue on this repository. No author email is published.
