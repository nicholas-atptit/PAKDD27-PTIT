# PAKDD 2027 Applied Data Science Track: Empirical Contribution Assessment

**Basis.** The ADS CFP criteria (retrieved 1 Nov 2026; verbatim copy in `../PAKDD2027_FINAL_EDITORIAL_REVIEW_20261101T034752/evidence/official_pages/pages_calls_applied.txt`) and the experiments executed in this workspace. The CFP asks for "carefully investigated failures, supported explanations of their causes, and guidance useful beyond the specific application" and states that "Merely applying an existing method to a real-world dataset is insufficient."

| # | Claim | Supporting experiment | Verified numerical evidence | Artifact | Scope of generalization | Remaining limitation | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | A real-world multilingual event-data reliability problem was investigated | Registry adjudication; root-cause analysis | 49/107 frozen primaries are routine notices under the frozen ontology (38 insider rights trades, 10 warrant notices, 1 debt resolution). 12 are duplicates or updates. 2 have the wrong family. Root causes are located in the frozen lexicon (accent-optional regex; subject-agnostic concept match). | `EVENT_ADJUDICATION_LEDGER.csv`, `QC_RESIDUAL_FAILURES.md` | Four ASEAN exchange disclosure feeds, 2024–2026 | AI-assisted adjudication; one dataset | **SUPPORTED** |
| 2 | A reproducible data-quality remediation pipeline was implemented | All | 10 versioned gates; 18/18 tests pass; B0 reproduces the frozen release with 0 event-level mismatches; runs are deterministic; outputs byte-identical across the v1.1.1 fix | `vdq/`, `tests/`, `logs/`, `SHA256SUMS.txt` | Code is general; the lexicon is specific to these markets and languages | No lockfile; the original generator cannot be re-run (missing `a3`) | **SUPPORTED** |
| 3 | The controls detected independently evidenced defects | Experiment A | **Price:** 27/32 flagged runs confirmed by official disclosures or market-wide patterns, 0 contradicted; 5 THAI references invalid, confirmed by the SET resumption notice. **Semantic:** in-sample 49/49 (AI reference). **Held-out:** debt detector P = 0.89, R = 0.96; insider detector P = R = 0.38. | `QC_DETECTION_EFFECTIVENESS.csv`, `PRICE_FLAG_RUN_EVIDENCE.csv` | Price evidence is independent. Semantic evidence is AI-labelled, partly in-sample. | No human labels; one detector fails out of sample | **PARTIALLY_SUPPORTED** |
| 4 | The controls reduced confirmed measurement-invalid records without unacceptable false exclusions | Experiments A and C | Reference-confirmed defects in the outcome cohort fell from 28 to 1 (B0 → B5). Price negative controls: 0/35,083 traded-unchanged rows and 0/3,512 isolated zero-volume rows rejected; 99.59% of rows retained. One semantic FP (TPIPL distinct cases merged as a joint shock). | `QC_ABLATION_RESULTS.csv`, `PRICE_NEGATIVE_CONTROLS.json` | This cohort | The gates do not repair the registry's **false exclusions**: about 590 (SE 431) of 25,550 rejected disclosures may qualify. "Unacceptable" thresholds were not prespecified, so no pass/fail judgment is made. | **PARTIALLY_SUPPORTED** |
| 5 | The corrections altered downstream financial event-path measurements | Experiment B | N 57 → 33; median MRL −14.74% → −19.51% (−4.77 pp); Rec@100 91.79% → 93.94% (+2.15 pp); relapse 22.92% → 28.57%; RMST100 becomes unsupported. 31/57 original paths changed; 3 events newly eligible. 2 retained paths extended by about 400 observations after spurious boundaries were removed. | `BASELINE_VS_CORRECTED_RESULTS.csv`, `EVENT_LEVEL_CHANGE_ATTRIBUTION.csv` | This study's estimands | Changes are mostly composition. The exploratory cluster bootstrap intervals overlap heavily, and no significance test was run. | **SUPPORTED** (as measurement changes; not as statistically established differences) |
| 6 | The failure modes give transferable lessons | Residual-failure analysis | Five mechanisms, each shown with evidence: (i) diacritic-insensitive matching collides with proper names; (ii) concept matching without subject or instrument resolution admits insider and derivative notices; (iii) uncanonicalized update chains create spurious censoring boundaries that **shorten unrelated paths**; (iv) blanket "safe" price flags hide provider-carried and suspended prices, which mechanically create zero-loss "recoveries"; (v) detectors built on one language do not transfer (insider detector P = 0.38 out of sample). | `QC_RESIDUAL_FAILURES.md` | Plausibly any disclosure-event pipeline with multilingual text and vendor prices | Shown on one dataset; transfer asserted, not tested | **PARTIALLY_SUPPORTED** |

## Overall

The experiments turn the paper from a descriptive event study into a candidate **failure-analysis and data-validity** contribution. They supply real defect counts, root causes, a tested remediation pipeline, an independent-evidence evaluation for price controls, and quantified downstream propagation.

They do **not** yet meet the evidence standard the CFP describes for "soundness … appropriate baselines, validation procedures":

- semantic validity rests on AI-assisted labels with no human adjudication;
- recall of the original registry is poorly estimated, and its false exclusions are not repaired;
- the corrected cohort is small, and its estimate changes are not statistically distinguished.

**Assessment: CONDITIONAL.** A credible ADS submission requires:

1. Human adjudication (two annotators plus agreement) of the 107 registry rows, the 8-row review queue, and a probability sample of the rejected population.
2. A re-run of Experiments A and B with those labels.
3. A prespecified evaluation protocol for any further rule changes.

Under the PAKDD AI policy, the paper text itself must be written by the authors (see the prior editorial review).
