# README FIRST — supervisor review package

**Prepared:** 2026-11-12
**Manuscript:** *When Financial Event Data Fail: An Event-Data Validity Audit of a
Four-Market ASEAN Primary-Shock Registry*
**Format note:** the paper uses PAKDD/LNCS style for typesetting only. **It is not intended for
submission to the PAKDD conference.**

---

## 1. What the research is, in one paragraph

An event study needs a registry that converts heterogeneous corporate disclosures into dated
events. This project audits such a registry across four ASEAN markets (Indonesia, Malaysia,
Thailand, Vietnam; January 2024 – June 2026) and traces construction errors through to the
measured price outcomes they distort. The contribution is a set of **reproducible failure
mechanisms and controls**. It is **not** a validated population error rate, and the paper says
so explicitly.

## 2. What was audited

A sealed research release (`PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`, 1,074 files,
316.3 MB, checksum-manifested) containing:

- the original **B0** pipeline (57 outcomes / 33 securities) and the corrected **final**
  pipeline (34 outcomes / 27 securities);
- 359 review-registry disclosure records, of which 107 are canonical primary-shock disclosures;
- 18 source-linked matched B0↔final event pairs on 14 securities;
- the captured source documents underlying the cohort.

Audit work — every event checked, no sampling:

| Phase | What it did |
|---|---|
| 1 | Read the source artifact for **all 34 outcomes**; recomputed every MRL, observation count and `t_bottom` from the price paths |
| 2 | Re-ran **both pipelines** in an exactly-pinned environment; reconciled 62 metric checks and 59 manuscript values |
| 3 | Decomposed the four changed matched cases (BTS, SAB, MAPI, INTP) |
| 4 | Audited the manuscript claim by claim |
| Final | An **independent adversarial pass** that re-derived everything and challenged the earlier phases' own conclusions |

---

## 3. Why the final cohort contains 34 records

The cohort is not "all events found". It is the set of **outcome-eligible** events after
applying the release's eligibility and comparability policy, starting from 107 canonical
disclosures:

```
107 canonical primary-shock disclosures
  -> 57 measured B0 outcome events on 33 securities     (original pipeline)
  -> 46 active candidate events after correction
  -> 34 outcome records on 27 securities across 4 markets  (final cohort)
```

34 is the count of **event records** that survived correction and remained measurable.
It is not a count of independent economic shocks — see §7, item 1.

---

## 4. How many events are historically source-confirmed

**Two of 34** are strictly source-confirmed (`strict_source_confirmed == TRUE`): SMGR and SCC.

"Strictly source-confirmed" is defined in code (`e4_registry.py:96`, `STRICT_STAGES`) as *the
record's facts are established by a primary source at a completed-realisation stage*. It is
**not** a materiality test and does not mean "above the disclosure threshold".

One of the two carries a caveat worth your attention: **SCC**'s own filing states the
transaction fell **below the issuer's disclosure threshold**, while the registry classifies it
as a qualifying material change. The registry already flags this in
`unresolved_dependencies`. I recommend retaining the label and keeping the qualifying sentence
now in the manuscript. The label is defensible under its own definition; the manuscript should
not imply more.

---

## 5. How many historically remain unresolved

**21 of 34** carry `underlying_event_validity = UNRESOLVED` in the registry itself. That is a
different set from the seven below and the two must not be conflated.

**Seven** had no recoverable source artifact at the start of this audit:
`HA-0035`, `HA-0257`, `HA-0055`, `HA-0248`, `HA-0191`, `HA-0234`, `HA-0091`.

---

## 6. What source documents were subsequently recovered

**All seven were recovered and verified.** This is new evidence; it does **not** retroactively
change any historical label, and I have not altered the registry.

Three are **byte-identical to SHA-256 values the release itself had declared** — the pipeline
downloaded and hashed them, then omitted the bytes from the sealed package. That is a packaging
defect, not an evidence defect. I re-downloaded two of them from their original HOSE URLs and
confirmed the hashes match.

Recovering them changed the *interpretation* of five, which you should weigh:

| Event | What the document actually is |
|---|---|
| **HA-0055** (CII) | A tender **RESULT** report — "Kết quả chào mua công khai". The same transaction was announced 8 weeks earlier as **HA-0050, which is already in the cohort**. Possible duplicate underlying event. |
| **HA-0234** (BJC) | A **clarification** referring back to 17 Dec 2025, about a **deleveraging plan**, explicitly "preliminary estimates". Not an initial M&A disclosure. |
| **HA-0257** (REE) | A **receipt** confirming an SSC tender dossier was complete. REE is the **target**; the offeror is Platinum Victory. |
| **HA-0191** (PTPP) | A **first written warning, zero rupiah fine**, for a 3-day delay in a debt repayment-fund report. Does not support "potentially material". |
| **HA-0035 / HA-0248** | Capital reductions at **subsidiaries** (100% / 99.99%); the issuer's own capital is untouched. |
| **HA-0091** (BCP) | Accurate — a TRIS upgrade A → A+. But it is a rating agency's action relayed by the issuer, with no issuer decision. |

Ten further documents that were image-only scans, and therefore previously unread, were also
rendered and read page by page (36 pages). All ten confirmed their registry identity. Four
minor registry annotation errors were found (a transposed amount, a wrong decision date, a
conflated loss figure, a provision count) — none affects a reported statistic.

---

## 7. How comparability-policy retention is treated

The registry retains events whose materiality or realisation is unresolved under a **versioned
comparability policy**, rather than dropping them. Consequences, stated plainly:

1. **The 34 records are not 34 independent shocks.** Two TPIPL judgments share one
   bitwise-identical price path, so there are **33 price-path episodes**. One of those two rows
   additionally bundles **two** civil cases into a single record, so the event record is not a
   consistent unit of analysis. Reweighting to 33 episodes moves the median MRL from
   −16.9953 % to −16.3866 %; no conclusion changes.
2. **Selection is not independent of outcome.** Retention decisions were made knowing the
   outcomes. The paper therefore reports no significance test and no population error rate.
3. **The mechanism taxonomy has two independent channels, not three.** I verified that the
   reference anchor equals the prior session's close on **418 of 418** event arms, so
   "re-anchoring" is the timing decision expressed in the level rather than a separate
   mechanism.
4. **Two of the four controlled contrasts are not uniquely identified.** SAB and INTP splits are
   order-dependent (0.29 pp and 0.30 pp); only MAPI's +12.53 pp is order-independent. MAPI's
   result, however, turns on a **14-minute** margin against the 16:00 Jakarta cutoff.
5. **Three of four full-path deltas are horizon artifacts.** For BTS, 77.9 % of the −54.07 pp
   accrues only past observation 200, because MRL is a running minimum. At any shared horizon
   the contrast is ≈ −11.96 pp.
6. **No human-labelled validation set exists.** Classification accuracy is
   **NOT ESTABLISHED**. The failure-mode counts are verified counterexamples, not
   precision/recall.

---

## 8. Issues that require your decision

These are scientific judgements, not clerical fixes. I have not made them for you.

| # | Issue | My recommendation |
|---|---|---|
| **D1** | **HA-0055 duplicates HA-0050.** If both are retained, the cohort counts one underlying transaction twice. | Re-root HA-0055 to HA-0050's date, or exclude HA-0055, and disclose the choice. |
| **D2** | **The study unit is undefined** — 34 events, 33 price episodes, and HA-0190 bundles two cases. | Keep 34 as primary, report 33-episode sensitivity (already in the manuscript), and add the granularity caveat. |
| **D3** | **HA-0191 (zero-fine warning) is labelled potentially material.** Its own document contradicts the label. | Downgrade, or justify retention explicitly. |
| **D4** | **SCC is one of only two "strictly confirmed" outcomes** yet says it was below the disclosure threshold. | Retain the label; keep the qualifying sentence. |
| **D5** | **No human-labelled validation set.** Accuracy cannot be claimed. | Accept the limitation as written; do not report accuracy. |
| **D6** | **Timestamp-cutoff sensitivity is unquantified** across the cohort. | Disclose; a full sensitivity analysis would require re-running the timing rule. |

None of D1–D6 changes a reported arithmetic result. All six change how strongly a result may be
read.

---

## 9. Where each deliverable is

| Deliverable | Path | What it answers |
|---|---|---|
| **Final paper (PDF)** | `PAPER_FINAL.pdf` | The manuscript, R4, 12 pages, compiles with 0 errors |
| **34-event audit workbook** | `final_34_events_audit.xlsx` | 6 sheets: all 34 events, source evidence, eligibility review, status, follow-ups, field definitions |
| **Evidence summary** | `evidence_summary.md` | Full Phase 1 findings, every count and verdict |
| **Manual review list** | `events_requiring_manual_review.md` | The 20 outstanding items with the exact action each needs (now superseded — see the issue register) |
| **Results summary** | `results_summary.md` | Scope and status of all completed phases |
| **Reproducibility** | `reproducibility_check.md` | Phase 2: what reproduces, what does not, and why |
| **Verified results workbook** | `paper_results_verified.xlsx` | Each manuscript number against its artifact |
| **Error propagation** | `event_error_propagation.csv` | The four cases, 4 rows × 46 columns |
| **Case studies** | `case_study_analysis.md` | BTS / SAB / MAPI / INTP decomposition |
| **Limitations and claims** | `limitations_and_claims.md` | What may and may not be said |
| **Tables and figures** | `tables_and_figures/` | Table 1–4 (CSV, with captions) and Figure 1–2 (PDF/PNG) |
| **Reproduction inputs** | `scripts_and_configs/` | Configs, environment pins, exact commands |
| **Evidence manifest** | `evidence_manifest.csv` | Third-party document hashes for independent retrieval |
| **Integrity** | `SHA256SUMS.txt` | Hash of every file in this folder |
| **Full audit register** | `final_scientific_issue_register.md` | All 24 issues with evidence and status |
| **Image-only verification** | `image_only_verification.md` | The 10 documents read page by page |
| **Missing-source investigation** | `missing_source_investigation.md` | The 7 recovered documents |
| **Contrast review** | `controlled_contrast_independent_review.md` | Independent re-derivation of the four cases |
| **Change log** | `manuscript_change_log.md` | Every manuscript edit, with its reason and artifact |

---

## 10. How to review this independently

You can check Phase 1 **without** trusting any later phase:

1. Open `final_34_events_audit.xlsx` → sheet `all_34_events`. Every row is one outcome with its
   MRL, observation count, evidence tier and registry classification.
2. Open `evidence_summary.md` §2–§4. Every count in the paper is derived there.
3. Spot-check any event against `final_cohort/` in the repository, which holds the registry and
   event-level outcomes.
4. `paper_results_verified.xlsx` maps each printed number to the artifact column it came from.

You do **not** need to read the audit archives to accept Phase 1. They are included for
completeness, not as required reading.

---

## 11. Honest bottom line

**The arithmetic is verified. The evidence coverage is now complete. The interpretation is
materially narrower than the first draft claimed.**

Every reported statistic recomputes from the released artifacts (worst deviation 9.45e-17);
the pipelines reproduce; 135/135 tests pass; all 34 outcomes now have a document that was read.
But two outcomes are strictly source-confirmed, none of the seven recovered sources rescued a
weak classification, no human validation set exists, and four of the mechanism claims are
weaker than the earlier text implied.

The manuscript has been corrected accordingly (R4). **It should not be described as fully
verified**, and I would not present the four case studies as clean causal decompositions — three
of the four are either order-dependent or dominated by a horizon artifact.
