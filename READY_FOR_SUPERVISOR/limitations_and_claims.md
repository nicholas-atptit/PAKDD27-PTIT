# Limitations and claims

What this audit established, what it did not, and what the manuscript may not say.

Vocabulary used throughout: **VERIFIED** (directly supported by audited artifacts and/or
reproduced results), **CONDITIONAL** (valid only under a stated assumption), **UNRESOLVED**
(insufficient evidence), **CONTRADICTED** (inconsistent with verified evidence), **NOT
IDENTIFIED** (estimand has no data support), **NOT VERIFIABLE** (a dependency is missing).

---

## 1. What was verified

| Claim | Status | Evidence |
|---|---|---|
| The historical pipeline reproduces from its own inputs | **VERIFIED** | `status PASS`, 1,064 files, 0 missing/unexpected/changed (`logs/run1_finalization.log`) |
| Deterministic artifacts are byte-identical | **VERIFIED** | 53/54; the 54th differs only by 3 added columns and a workspace path prefix; 0 data cells differ (`audit_scripts/prove_path_only_diff.py`) |
| The declared test suite passes | **VERIFIED (with a caveat)** | All four suites passed in the pipeline run (52+19+31+33 = 135, `logs/pipeline_run_validation_ALLPASS_1206.log`). A later auditor re-run of the shipped `run_validation.py` fails at `tmp_path` setup on this host's `%TEMP%`; the same tests pass 33/33 with a writable basetemp (`validation_environment_note.md`) |
| All 34 event-level MRLs | **VERIFIED** | recomputed independently; worst \|diff\| 9.45e-17 |
| All 627 B0 metrics | **VERIFIED** | worst \|diff\| 9.71e-17 |
| Cohort sizes 34 events / 27 securities / 4 markets | **VERIFIED** | from `FINAL_EVENT_LEVEL_OUTCOMES.csv`, `condition = FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS` |
| B0 57 events / 33 securities, 107 canonical disclosures, 46 active candidates | **VERIFIED** | B0 artifacts and `FINAL_SCOPE_CLOSEOUT.csv` |
| Matched comparison 18 pairs / 14 securities | **VERIFIED** | `MATCHED_EVENT_COMPARISON.csv` |
| 59 printed manuscript values | **VERIFIED** | `logs/phase4_reconciliation.csv`; re-checked against the revised text in `logs/phase4_reconciliation_revised.json` |
| No look-ahead | **VERIFIED** | `reference_date < effective_session` for all 34 |
| The sealed release's empirical content is unchanged by this audit | **VERIFIED** | whole-tree diff before/after the pipeline run: 1,073 files, 0 changed |
| TPIPL is one price path reported twice | **VERIFIED** | 82/82 observations, identical dates, closes, reference (0.786757) and boundary; max diff **0.0** |

**Reproducibility ≠ validity.** The 53/54 byte-identical result and the passing test suite
establish that the pipeline is deterministic and self-consistent. They establish nothing
about whether the measured events are the intended events, whether the estimates are
unbiased, or whether the conclusions generalize.

---

## 2. What remains conditional

| Claim | Condition it depends on |
|---|---|
| "34 measured outcomes" | The retained comparability policy, not an independent endorsement of all 34 underlying events. |
| The episode-level sensitivity figures (median MRL −16.3866%, Recovery@20 93.9394%) | That collapsing one duplicated price path is the correct weighting for the intended estimand. Reported as sensitivity only; the event-level figures remain primary. |
| Recovery@20/40/60 as identified estimates | Independent censoring, which truncation at a later event may violate. |
| Any statement about "materiality" | The registry's `materiality_status`, which is `UNDETERMINED_*` for most retained records. No materiality threshold is asserted. |
| The `strict_source_confirmed` label | Its code definition: facts established by a primary source at a completed-realization stage (`e4_registry.py:96`, `STRICT_STAGES`). It is **not** a materiality claim. |
| SCC's inclusion | The `MAJOR_ASSET_SALE_OR_ACQUISITION` acceptance rule, which has **no** percentage threshold. The issuer disclosed the transaction as below its own disclosure threshold measured on consolidated assets. |

---

## 3. What remains unresolved

1. **Identity of 7 outcomes.** `HA-0035`, `HA-0257`, `HA-0055`, `HA-0248`, `HA-0191`,
   `HA-0234`, `HA-0091` have no recoverable source artifact. Six appear in no exposure or
   residual register. Their paths are computed correctly from the release's own inputs, but
   the audit cannot certify that they are the events they are labelled as.
2. **Content of 10 image-only documents.** Of the 27 events with a captured document, 12 are
   image-only. Two (PVD, SAB) were re-rendered and matched. Ten were not re-rendered because
   the release ships no page raster for them.
3. **Completeness of the source-missing inventory.** `SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv`
   has 53 rows and `SOURCE_MISSING_RESIDUAL.csv` has 66; the 53 are a strict subset
   (intersection 53, residual-only 13, union 66). The six cohort packets are in neither
   register. Why the 13 residual-only packets were never exposed was **not** established.
4. **The original `README_REPRODUCE.md` bytes.** Only its hash and size are recorded; the file
   was overwritten before this audit. See `seal_provenance_incident.md`.
5. **Human adjudication (H4).** `NOT_ESTABLISHED`; adjudicator fields are unfilled. Not
   attempted in this audit.
6. **Independent semantic accuracy.** No independent reference label set exists, so the
   registry's classification accuracy cannot be measured — only its internal consistency.

---

## 4. What is not identified

- **Recovery@100 and RMST100 for the final cohort.** The last duration (60) is
  administratively censored with Ŝ(60) = 0.0294, so both are bounded but not identified:
  Recovery@100 ∈ [97.06%, 100%], RMST100 ∈ [5.68, 6.85]. Reporting a point estimate would be
  reporting a number with no data behind it.
- **1,305 of 2,000 clustered bootstrap resamples** do not identify Recovery@100 (replicated
  verbatim from the release's own `estimands.py`; 695 identified).
- **Presentation support.** The final cohort has 2, 1 and 1 events at risk at 20, 40 and 60
  observations, below the pre-specified floor of max(10, ⌈0.2N⌉). No horizon in the final
  cohort meets the presentation-support rule, which is why MRL is the primary outcome.

---

## 5. What cannot legitimately be concluded

- **No causal claim.** All contrasts are descriptive. Removing a gate or changing a root does
  not identify a causal effect on prices, and no such claim is made.
- **No population error rate.** The failure counts in Table 1 are verified counterexamples
  within stated denominators, not estimates of how often these failures occur in general.
- **No profitability, performance or alpha claim.** Nothing here evaluates a strategy.
- **No four-market generalization.** Two outcomes are strictly source-confirmed — too few for
  inference across four markets, let alone beyond them.
- **No claim that the 7 unverified events are wrong.** Their identity is *unverified*, which
  is a different statement from contradiction.
- **No claim that the 10 unread image-only documents agree with the registry.** Two of twelve
  were verified; ten were not.
- **No claim that the release is "fully intact" or "seal verified".** The documented verify
  command fails on one documentation file. The accurate statement is in
  `seal_provenance_incident.md` §7.
- **No additive decomposition of the four-case MRL changes.** Root replacement, re-anchoring,
  boundary propagation and observation-support changes are dependent. Only the boundary
  component is isolated by a controlled contrast (mean −3.18 pp over 17 pairs, all BTS).

---

## 6. Manuscript claims requiring correction

| ID | Original | Problem | Action taken |
|---|---|---|---|
| CH-02 | "53 source packets lacked original documents … of which 15 have quantified downstream exposure" | 53 is a **strict subset** of 66; presenting it as the total understates the missing-original population and omits 13 attempted-but-unclassified packets | Revised to 66 (53 classified + 13 unclassified) |
| CH-03 | "only two outcomes are strictly source-confirmed" (undefined term) | A reader could infer a materiality claim the evidence does not support | Term defined from code; SCC qualifier added; **label unchanged** |
| CH-04 | INTP "on five identical dates the change is +9.85 pp" | Correct but ambiguous — the full-path paired delta is +12.67 pp | Both estimands now stated, with the equal-clock value (+0.93 pp) |
| CH-01 | No statement of evidence coverage | A reader could not determine the evidence base from the paper | Coverage footnote added (27/34 documented, 7 not, nested registers) |

No numerical result was altered. `manuscript_revision/manuscript_change_log.md` records each
change with its original text, revised text, reason and supporting artifact.

---

## 7. Additional artifacts a reviewer would need

1. The seven missing disclosure packets, to convert UNRESOLVED identity into a verdict.
2. Page rasters for the 10 unread image-only documents.
3. The appends explaining why the 13 residual-only packets were never exposed.
4. The original `README_REPRODUCE.md` bytes (unrecoverable from this release).
5. A held-out, genuinely human-adjudicated label sample.
6. The encryption key or a decrypted copy for the 2 encrypted source PDFs — **not** cohort
   events, so no reported outcome depends on them.

---

## 8. Submission readiness

**Not submission-ready as a fully verified evidence package.** The manuscript's numbers are
verified and reproducible, and four claims have been corrected. What remains unresolved is
evidence coverage (7/34 events without artifacts) and independent classification accuracy
(no human benchmark). Those are properties of the underlying study, not of this audit, and
they are disclosed in the revised Limitations rather than papered over.

The manuscript is **submittable** with the revised Limitations and the coverage footnote,
provided the authors accept that the paper's contribution is a set of reproducible failure
mechanisms and controls — not validated population error rates — which is what the revised
text now says.
