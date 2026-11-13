# Final Scientific Acceptance Report: Data-Validity Closeout

**Study.** *Post-Shock Price Paths and Recovery in Four ASEAN Equity-Market Samples* (frozen release `paper_outputs/paper2_final_submission`; SHA-256 50/50 intact).

**Closeout directory.** `FINAL_CLOSEOUT_20261101T143506/`.

**Code.** `vdq` ruleset VDQ-QC-1.2.0. Semantic, canonicalization and price rules are unchanged since 1.1.1. Version 1.2.0 changes only how KM/RMST identifiability is reported.

**Source of numbers.** Every number below is taken from `FINAL_CORRECTED_RESULTS.md` or `FINAL_EVIDENCE_LEDGER.csv`. Both are generated from `outputs/*.csv` by `scripts/reconcile.py`. That script ran 77 cross-artifact consistency checks (all passed, `logs/RECONCILIATION_CHECKS.csv`) and verified every decimal in this report against the ledger (`logs/REPORT_NUMBER_VERIFICATION.csv`, 0 mismatches).

> **No human validation has occurred.** No human label exists anywhere in the repository. All semantic judgments in this report are AI-assisted (Claude). Where a judgment can be checked against a quoted official source by any reader, it is marked *source-verifiable*. That is not the same as human-validated.

## 1. Independent event validation

**Source documents actually available** (`outputs/SOURCE_EVIDENCE_INDEX.csv`):

| Market | Source |
|---|---|
| Indonesia | IDX records: announcement metadata and attachment filenames. The PDFs are not stored. |
| Thailand | SET records: headline and news URL. The detail pages are behind bot protection. |
| Vietnam | HOSE official security-disclosure API captures: title and summary body, with record hash (A32 provenance). |
| Malaysia | None. The V6 Bursa pull returned HTTP 403; only a sealed headline exists. |

105 of 107 registry rows and 132 of 176 held-out rows were linked to a raw official record.

**Evidence tiers** (rules in `scripts/build_evidence_index.py`):

| Set | T1 objective source attribute | T2 source text + ontology interpretation | T3 AI judgment, context needed | T4 insufficient source |
|---|---|---|---|---|
| Registry (107) | 55 | 38 | 12 | 2 |
| Held-out rejected disclosures (176) | 45 | 73 | 24 | 34 |

What each tier means for the registry:

- **T1 (source-verifiable).** All 49 registry invalidations are T1:
  - 38 notices whose official text names an insider or related party as the transacting subject;
  - 10 warrant notices, each corroborated by the warrant's own expiry-lifecycle records in the SET feed (for example "6 August 2025 is the last trading day of VGI-W4"; "Report on the results of the Exercise …");
  - 1 NVL board resolution whose official title and summary state approval of borrowings.

  Six duplicate links are T1 (identical text or an identical named target).
- **T2/T3/T4 (AI judgment).** These cover:
  - the 38 confirmations that a valid event qualifies;
  - the 2 family corrections (TOWR rights, and BTS 2024-08-02 as a compound announcement);
  - 6 process-based duplicate links (rules C2/C5/C6);
  - all review cases;
  - the 2 Malaysian rows.

**The eight registry review cases** were checked against the available documents. None can be closed without a human:

| Case | Available evidence | Status |
|---|---|---|
| THAI 2025-07-23 | Same-feed SET record shows a trading *resumption* (from 4 Aug 2025), not a suspension | Human: does resumption qualify under the ontology? |
| TU 2024-01-26 | Title states "Affirmation" | Human: is an affirmation a rating action? |
| INTP 2026-04-14, GGRM 2025-03-03 | IDX "Laporan Informasi dan Fakta Material"; PDFs not stored | Human, with the PDF |
| CII 2024-04-16 | HOSE summary only restates the title | Human: focal entity |
| MAPI 2026-05-08 | Plan-stage title | Human: realization |
| BTS 2024-08-02 | Title explicitly lists a rights offering among the items | Human: governing concept |
| 6742 (YTLPOWR) pair | No raw Bursa record | Human, with the Bursa document |

**Deliverables:**

- `human_adjudication_packet/`: a blinded packet of 294 rows with no AI labels. Of these, 201 are P1 (required): all 176 held-out rows, the T3/T4 registry rows, and 11 first disclosures added in B6.
- A sealed key, the reviewer protocol, and `scripts/score_human_labels.py`. The scorer refuses to run on an empty packet.
- `outputs/UNRESOLVED_ADJUDICATION_QUEUE.csv`: 267 rows, including 66 unsampled candidates discovered while tracing false negatives. These are kept out of the probability-sample metrics.

## 2. False-negative correction (`outputs/FALSE_NEGATIVE_LEDGER.csv`)

The 14 held-out rejected disclosures that had been labelled qualifying were re-examined against their source records:

| Determination | Records |
|---|---|
| Qualifying, distinct omitted event | WSKT ×4 (PKPU insolvency cases 390, 391, 116, 117), ADVANC (Supreme Administrative Court order), SCCC (Lanna tender offer), HCM (securities-regulator penalty), NVL (court refuses to annul arbitral award 55/23), REE (customs penalty) |
| Qualifying rights event | EA, SHB |
| Update of a registered event | BTS (amendment to the Rabbit Holdings tender offer, part of BTS 2024-08-02) |
| Not sufficient under the frozen ontology | PGAS (generic IDX label "Acquire of Important Contract"; `generic_category_label_is_sufficient: false`) |
| Requires human review | MISC 3816 (contract materiality; no raw source) |

Of the 11 qualifying disclosures, 8 are the *initial* disclosure of an omitted event; the other 3 are updates of omitted events. For example, SCCC's tender result follows its 23 Aug 2024 intention notice.

**Impact on the corrected cohort (B6 = B5 plus the source-supported omitted events).**

- 5 new outcome events: ADVANC, SCCC, HCM, NVL, REE.
- REE's earlier canonical path is shortened by the new next-primary boundary; its MRL is unchanged.
- WSKT has no permitted price series. EA and SHB are rights events and therefore outcome-ineligible.
- B6 adds only *sampled* omissions. Tracing them surfaced 66 further unsampled candidates (for example the tender offer *for* SCCC, another ADVANC court ruling, other REE and NVL penalties and decisions). **B6 is a sensitivity analysis, not a corrected universe.**

**Weighted estimate** (stratified Horvitz–Thompson with finite-population correction over 12 strata; strata detail in `FINAL_CORRECTED_RESULTS.md`):

| Estimand | HT estimate | SE | Normal 95% | Per-stratum Clopper–Pearson envelope |
|---|---|---|---|---|
| Earlier figure (AI label Y) | 589.6 | 430.6 | — | [60.5, 7517.6] |
| Qualifying rejected disclosures after source review | 148.2 | 38.7 | [72.3, 224.1] | [42.5, 6885.4] |
| Disclosures of omitted events | 132.3 | 36.5 | [60.7, 203.9] | [34.5, 6867.1] |
| Initial disclosures of omitted events (≈ omitted distinct events) | 92.0 | 30.8 | [31.7, 152.3] | [17.2, 6818.2] |
| Upper bound (all uncertain labels counted as qualifying) | 1548.9 | — | — | — |

How to read these numbers:

- The earlier ≈590 was driven by one Malaysian record with stratum weight 429.25. That record now requires human review.
- The normal SE is computed from observed variance only. In the 9 zero-hit strata (24,809 records, each sampled at n = 12) it contributes zero variance, while each such stratum's 95% Clopper–Pearson upper limit is 0.265.
- **Conclusion:** the sample establishes that omissions exist, at roughly 92 distinct events in concept-flagged strata. It **cannot bound** omissions in the unflagged population.

## 3. Survival-estimator verification (`outputs/SURVIVAL_*`)

KM risk sets were recomputed independently for all 16 conditions and match. The last observed time t_max and the survival at t_max decide identifiability:

- **B0 and the original-data conditions.** t_max = 233 is a recovery and survival reaches 0. Recovery@100 and RMST100 (12.70) are identified.
- **B5, B5-strict, B6, B6P, and every B5 ablation with corrected boundaries.** t_max = 60 is a *censoring* (BTS, administrative end) with survival above zero; for B5, S(60) is 6.06%. The risk set is **exhausted by censoring, not by survival reaching zero**, so S(t) for t > 60 is not identified. Consequences:
  - B5 Recovery@100 is **not identifiable**; it lies in [93.94%, 100.00%]. The previously reported "93.94% [82.38%, 98.92%]" was a carry-forward of S(60) and is withdrawn.
  - B5 RMST100 is not identifiable; it lies in [7.73, 10.15].
  - The earlier explanation for the missing RMST100 ("no path still at risk at 100") is replaced by this one.
  - Recovery@60 is identified: 93.94% [82.38%, 98.92%].
- **Finding about the frozen manuscript.** Its published Thailand Recovery@100 of 93.47% is likewise not identifiable: the Thai sample's last time is a censoring at 60 with S = 6.53%. The Indonesia and Vietnam rows are identified.
- **Fix (VDQ-QC-1.2.0).** Recovery at H and RMST are reported only when H ≤ t_max or survival has reached zero. Otherwise the output is NaN with explicit bounds, and the carry-forward value is retained in an audit column. A test covers both regimes.

## 4. Final robustness reconciliation (`FINAL_CORRECTED_RESULTS.md`)

| Condition | Evidence status | N | Rec@60 [95% CI] | Rec@100 | Median MRL | RMST100 | Relapse |
|---|---|---|---|---|---|---|---|
| B0 original (reproduced exactly) | Confirmed | 57 | 91.79% [82.00%, 97.38%] | 91.79% | −14.74% | 12.70 | 11/48 (22.92%) |
| B3 price corrections only | Confirmed by official / market-wide evidence | 51 | 90.82% [80.07%, 97.09%] | 90.82% | −18.01% | 14.07 | 12/43 (27.91%) |
| **B5C source-verifiable corrections only** | Source-verifiable, not human | **37** | **91.89% [80.43%, 97.91%]** | **91.89%** | **−18.25%** | **12.24** | **9/32 (28.12%)** |
| B5 integrated | Provisional (AI) | 33 | 93.94% [82.38%, 98.92%] | not identifiable | −19.51% | not identifiable | 8/28 (28.57%) |
| B6 = B5 + sampled omissions | Provisional, incomplete | 38 | 94.74% [84.47%, 99.05%] | not identifiable | −18.13% | not identifiable | 9/33 (27.27%) |

**What holds across all corrected variants** (B3, B5C, B5, B5-strict, B6):

- Median MRL is deeper than in B0, from −18.01% to −21.12% versus −14.74%.
- Relapse is higher, from 25.00% to 29.41% versus 22.92%.
- Recovery@60 stays within 90.82%–94.87%.
- The exploratory security-cluster bootstrap overlaps heavily: B0 Rec@100 [83.39, 100.0], B5 Rec@60 [83.33, 100.0]. No significance test was run.

**Detection metrics** are unchanged by the closeout (`outputs/QC_DETECTION_EFFECTIVENESS_FINAL.csv`):

- **Confirmed by independent evidence (price gates):**
  - QC7: 27 of 32 flagged runs confirmed, 5 unverified, 0 contradicted.
  - QC8: 5 of 5 invalid references confirmed by official disclosures.
- **Provisional (AI labels):**
  - Registry semantic invalidity: 49/49, in-sample.
  - Held-out insider detector: precision 8/21 [0.208, 0.591], recall 8/21.
  - Held-out debt detector: 24/27 [0.719, 0.961].
  - Missed-primary concept screen with source-reviewed labels: recall 12/12, precision 12/58 [0.123, 0.328].

**Ablations** were recomputed (`outputs/QC_ABLATION_RESULTS.csv`). The defect counts in the cohort fall from 11/10/1/6 (invalid/duplicate/rights/stale) in B0 to 0/1/0/0 in B5. Price-clock and reference gates remain mutually redundant.

## 5. Acceptance gates (closeout)

| Gate | Verdict | Basis |
|---|---|---|
| A. Baseline reproducibility | PASS | Event-level reproduction; 77/77 reconciliation checks |
| B. Event semantics | **PASS_WITH_LIMITATIONS** | 49/49 invalidations and 6 duplicate links source-verifiable (T1). Every other semantic judgment is AI-only. No human labels. |
| C. Price integrity | PASS_WITH_LIMITATIONS | Confirmed corrections; 5 runs unverified, none touching a path |
| D. Timeline and censoring | PASS | Invariant tests; risk sets recomputed |
| E. Independent evaluation | **FAIL for semantic claims / PASS for price claims** | Semantic references are AI labels by the rule author. Price references are official disclosures and market-wide data. |
| F. Downstream recomputation | PASS | All tables generated from the corrected data |
| G. Attribution of changes | PASS_WITH_LIMITATIONS | Interactions labelled |
| H. Reproducibility | PASS_WITH_LIMITATIONS | 19/19 tests; no lockfile; upstream acquisition not re-run |
| I. Interpretation | PASS | Non-identifiable quantities withdrawn; no significance, causal or representativeness claims |
| Survival-estimator validity | PASS after fix | Identifiability enforced; prior carry-forward values withdrawn |
| Registry completeness | **FAIL** | About 92 omitted distinct events in flagged strata; the unflagged population is not bounded |

## 6. Is the evidence sufficient for a defensible PAKDD Applied Data Science paper?

**Not yet.**

The work supports a failure-analysis paper on multilingual financial event-data reliability, which matches the CFP's "negative results and failure analysis" topic. It provides:

- reproducible evidence of systematic defects with code-level root causes (diacritic-folding collision; subject-agnostic rights matching; warrant/share confusion; uncanonicalized update chains that shorten other events' paths; a vacuous price-validity flag; stale suspended prices);
- price-quality corrections confirmed by independent evidence;
- a source-verifiable correction subset (B5C) that changes downstream estimates: median MRL −14.74% → −18.25% and relapse 22.92% → 28.12%;
- a demonstrated estimator-identifiability error, which also affects the frozen paper's Thailand row.

Three things are missing for the CFP's soundness and validation criteria:

1. **Human ground truth.** Semantic validity (Gate E) rests on labels produced by the same AI agent that wrote the rules. The packet is ready, but not one human label exists.
2. **Registry completeness.** False exclusions are demonstrated, and they change outcomes (B6 adds 5 events and shortens 1 path), but the unflagged population cannot be bounded with the current sample.
3. **Statistical resolution.** Corrected cohorts are small (37 or fewer events from 25 securities), and the changes are within overlapping exploratory intervals.

**Minimum to reach a defensible submission:**

1. Complete the P1 human adjudication: two reviewers, kappa reported.
2. Draw a larger probability sample of the unflagged strata. For example, about 60 per C− stratum would bring each stratum's upper limit from 0.265 to 0.060.
3. Re-run the closeout scripts with the human labels.
4. Report B5C-type source-verifiable results as primary, and AI-judgment results only as sensitivity analyses.

The authors must write the paper text themselves (PAKDD generative-AI policy; see the editorial review).
