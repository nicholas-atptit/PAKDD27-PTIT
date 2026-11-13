# Results summary — PAKDD 2027 evidence audit

Scope, findings and status of the audit of `PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`.
Companion documents: `evidence_summary.md` (Phase 1 detail), `reproducibility_check.md`
(Phase 2), `case_study_analysis.md` (Phase 3), `limitations_and_claims.md` (claim status).

---

## 1. Scope of completed work

| Phase | Scope | Status |
|---|---|---|
| 1 — Event evidence audit | All 34 final-cohort events, no sampling; read-only | **COMPLETE** |
| 2 — Reproducibility | B0 and final pipelines in an exactly-pinned isolated environment; count, event-level, recovery/RMST and manuscript reconciliation | **COMPLETE** |
| 3 — Error propagation | Four changed matched cases (BTS, SAB, MAPI, INTP) | **COMPLETE** |
| 4 — Manuscript | Claims audit, four documented corrections, revised candidate + change log | **COMPLETE** |
| Final adversarial review | Independent challenge of the assembled package | **COMPLETE** (see `independent_review_findings.md`) |
| Packaging | ZIP with manifest and checksums | see `package_manifest.md` |

Author decisions F-01…F-04 were resolved before Phase 2 and are recorded in
`phase1_supervisor_decisions.md` and `phase2_issue_register.md`.

---

## 2. Phase 1 — event audit

| Category | Count | Note |
|---|---|---|
| Outcomes in the final cohort | **34** | matches the manuscript |
| Securities / markets | **27 / 4** | matches |
| Linked to a captured document | **27** | 27/27 SHA-256 re-verified |
| Of those, image-only scans | **12** | 2 re-rendered and confirmed (PVD, SAB); 10 unread |
| No recoverable document | **7** | `HA-0035`, `HA-0257`, `HA-0055`, `HA-0248`, `HA-0191`, `HA-0234`, `HA-0091` |
| … of which in no missing-source register | **6** | all except `HA-0191` (PTPP) |
| Strictly source-confirmed | **2** | per the code definition of `strict_source_confirmed` |
| Underlying validity UNRESOLVED / VALID | **21 / 13** | registry field, preserved |

Evidence-class partition (34): SOURCE_CONFIRMED 2, SOURCE_SUPPORTED_READABLE 10,
RERENDERED_VERIFIED 1 (+1 retained), RETAINED_READABLE 3, RETAINED_RERENDERED 1,
RETAINED_IMAGE_ONLY 10, SOURCE_ARTIFACT_MISSING 7.

**The seventh missing packet is `HA-0191` (PTPP)** — it was omitted from the six IDs supplied
in the author instructions. It is already represented in an existing register, which is why it
was not among the six unregistered cases.

## 3. Source-confirmed count

**2 of 34.** Strict source confirmation means a primary source establishes the record's facts
at a completed-realization stage — a statement about the record, not about economic
materiality. This is why the manuscript's SCC qualifier matters: SCC's transaction is
confirmed while its materiality to the listed parent remains an interpretation.

## 4. Unresolved events

**7 of 34** have unverified underlying-event identity (no artifact). **21 of 34** carry
`UNRESOLVED` underlying validity in the registry itself. These are different sets and are not
interchangeable.

## 5. Comparability-policy retention

The main cohort retains original underlying-event groups whose materiality is unresolved under
a versioned comparability policy. Counts are reported per category above; the categories
**overlap** and must not be summed.

## 6. B0 / final / matched reconciliation

| Quantity | Expected | Reproduced | Status |
|---|---:|---:|---|
| B0 canonical disclosures | 107 | 107 | **PASS** |
| B0 outcome events | 57 | 57 | **PASS** |
| B0 securities | 33 | 33 | **PASS** |
| Final active candidates | 46 | 46 | **PASS** |
| Final outcome events | 34 | 34 | **PASS** |
| Final securities | 27 | 27 | **PASS** |
| Matched source-linked pairs | 18 | 18 | **PASS** |
| Matched securities | 14 | 14 | **PASS** |

62 reconciliation checks: **62 PASS, 2 NOT IDENTIFIED, 0 FAIL**.

## 7. Reproducibility PASS/FAIL

| Check | Result |
|---|---|
| Pipeline execution | **PASS** — 1,064 files, 0 missing/unexpected/changed |
| Deterministic artifacts | **53/54 byte-identical**; the 54th differs only by 3 added columns + path prefix (0 data cells) |
| Test suite | **135/135** — the pipeline's own validation stage passed all four suites (52+19+31+33, `logs/pipeline_run_validation_ALLPASS_1206.log`); a later auditor re-run of the shipped `run_validation.py` hits a `tmp_path` `PermissionError` on this host, and the same file passes 33/33 with a writable basetemp |
| B0 metrics | **627/627** at 1e-12 |
| Event-level MRL | **34/34**, worst 9.45e-17 |
| Manuscript values | **59/59** present and recomputed |
| Sealed release integrity | **1,071/1,072** match; 1 changed (README); 0 changed by this audit |
| Look-ahead | **0/34** violations |

## 8. MRL and recovery verification

- Median MRL −14.7436% → −16.9953%; IQR and quantiles recomputed.
- Recovery@20/40/60 = 94.1176 / 97.0588 / 97.0588% — recomputed from the paths, matching.
- **Recovery@100 and RMST100 are NOT IDENTIFIED** in the final cohort (administrative
  censoring at duration 60, Ŝ(60) = 0.0294); bounds [97.06%, 100%] and [5.68, 6.85].
- Clustered bootstrap: 695 identified / 1,305 non-identified of 2,000 — replicated verbatim
  from the release's own estimator.

## 9. BTS / SAB / MAPI / INTP findings

| Case | Mechanism | Δ MRL | Isolated contrast |
|---|---|---:|---|
| BTS (TH) | Boundary propagation only: a retired truncating event moves the boundary to an acquisition 19 months later; path 2 → 381 obs | **−54.07 pp** | Boundary component identified |
| SAB (VN) | Root replacement + boundary: 3 disclosures collapse to 1; root 9 Sep → 25 Oct 2024; path 33 → 394 obs | **−18.57 pp** | Equal-clock prefix only **+0.86 pp** |
| MAPI (ID) | Re-anchoring: root moves 3 days earlier; reference 1445.43 → 1286.48 | **+12.53 pp** | Identical-calendar, pure reference effect |
| INTP (ID) | Re-anchoring + support loss: root 15 Apr → 22 May 2026; path 31 → 5 obs | **+12.67 pp** full path | Identical dates **+9.85 pp**; equal-clock prefix **+0.93 pp** |

The four changes are **not additive components**. Only the boundary effect is isolated by a
controlled contrast; the rest are descriptive associations. Three of the four changed paths
come from root replacement.

## 10. Manuscript inconsistencies found

Four, all corrected in `manuscript_revision/` with a tracked log:

1. **Denominator error** — "53 packets lacked originals" understates; 53 ⊂ 66 (13 unclassified).
2. **Undefined key term** — `strict_source_confirmed` was used but never defined; a reader
   could infer a materiality claim. Defined from code; SCC qualifier added; label unchanged.
3. **Ambiguous estimand** — INTP's +9.85 pp is the identical-calendar contrast; the full-path
   paired delta is +12.67 pp. Both now stated.
4. **Missing evidence disclosure** — no statement of how many outcomes had a document.

No other number, table, figure or claim required change.

## 11. Remaining blockers

1. Seven outcomes have no recoverable source artifact (identity unverified, not contradicted).
2. Ten image-only documents were not re-rendered (no page raster shipped).
3. No independent human label set → classification accuracy **NOT ESTABLISHED** (H4).
4. The original `README_REPRODUCE.md` bytes are unrecoverable.
5. The shipped `run_validation.py` exits non-zero on this host's temp-directory permissions.

None of these blocks reproducibility. All are disclosed.

## 12. Recommended scientific corrections

1. Keep the historical SCC label, add the scope qualifier — **done** (CH-03).
2. Present 34 events as primary and 33 episodes as sensitivity; never describe the duplicated
   path as two independent observations — **done** (CH-04).
3. Report the missing-original denominator as 66 with its 53/13 split — **done** (CH-02).
4. State evidence coverage explicitly — **done** (CH-01).
5. Do not report Recovery@100 or RMST100 as point estimates — already correct in the original.
6. Retain the "reproducible failure mechanisms and controls, not validated population error
   rates" framing — unchanged.

## 13. Submission readiness

**The evidence package is complete and internally verified; the study is not fully
source-confirmed.** All reported numbers reproduce; 7 of 34 outcome identities remain
unverified; independent classification accuracy is not established; and the release's own
seal no longer verifies on one documentation file (with the audit's own role in that
disclosed).

The manuscript is submittable **with** the revised Limitations and coverage footnote. It
should **not** be described as a validated registry, as source-confirmed for all 34 events, or
as establishing population error rates, causal effects, or four-market generalization.
