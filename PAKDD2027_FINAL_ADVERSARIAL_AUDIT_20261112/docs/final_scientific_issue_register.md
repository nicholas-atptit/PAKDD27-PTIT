# Final scientific issue register

**Audit:** PAKDD 2027 final remediation and independent adversarial audit
**Date:** 2026-11-12
**Release audited:** `paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z` (read-only throughout)
**Prior audit:** `PAKDD2027_AUDIT_20261112/` (reused, and independently challenged)

Status vocabulary, applied strictly:

| Status | Meaning |
|---|---|
| **VERIFIED** | The finding is established by evidence and stands |
| **RESOLVED** | The apparent problem was investigated and closed, including false alarms |
| **UNRESOLVED** | Cannot be settled from available evidence |
| **NOT IDENTIFIED** | The estimand has no data support |
| **NOT VERIFIABLE** | A dependency is missing |

---

## 0. The one-paragraph summary

The arithmetic is sound and the archives are intact: every reported statistic recomputes, the
price panel and all declared inputs hash correctly, and the pipeline reproduces. **What does not
survive is a cluster of interpretive claims.** The paper's mechanism taxonomy has two
independent channels, not three. Two of its four "controlled contrasts" are not identified, and
the one flagship "exact additive decomposition" certifies an algebraic identity. Three of the
four full-path deltas are substantially artefacts of unequal window length under a running-minimum
estimand. And the seven previously "missing" sources were not missing at all — they were hashed
and then dropped from the seal, and five of them contradict their registry event design when read.

**This package does not declare the manuscript fully verified.** Five issues remain UNRESOLVED,
including the absence of any human-labelled validation set.

| | n |
|---|---:|
| Issues recorded | **24** |
| VERIFIED | 15 |
| RESOLVED (incl. 2 withdrawn false alarms) | 5 |
| UNRESOLVED | **4** |
| Of high severity | 8 |

---

## 1. Source evidence

### SRC-01 — Seven outcomes had no source artifact: all seven recovered, five misclassified
**Status: VERIFIED. Severity: high.**

*Original problem.* Seven of 34 outcomes (`HA-0035`, `HA-0257`, `HA-0055`, `HA-0248`, `HA-0191`,
`HA-0234`, `HA-0091`) had no captured document, no lineage row, and six appeared in no exposure
register. Prior status: 7 UNRESOLVED.

*Investigation.* Located the release's own acquisition registry
(`P2_A32_ATTACHMENT_TEXT_EXTRACTION_AUDIT.csv`, 17,549 rows), which records `attachment_sha256`,
`raw_attachment_filename` and `raw_attachment_url` for every HOSE attachment ever enumerated.
Re-downloaded two documents from their **original HOSE URLs** and hashed the bytes. Read every
recovered document, using real text layers where present.

*Evidence inspected.*
```
a5ac5c2af9722b8c57f0482bb7af486a91eaded94a5cce8b315f150ceb026a77  HA-0035  HTTP 200, 384,091 bytes
79dab5721023e3efbc738775faecffa1d564df1cd2e4fae32f6963f11f784e84  HA-0055  HTTP 200, 3,433,505 bytes
```
Both match the registry's declared hash exactly, while `attachment_local_path` points at a file
that no longer exists.

*Verified finding.* All seven recovered. **Three are byte-identical to hashes the release itself
declared** — the release hashed documents it never shipped. Five contradict the registry:

| Packet | What the document actually is | Contradiction |
|---|---|---|
| HA-0055 | `III. Kết quả chào mua công khai` — tender **RESULTS** | 5,520,334 registered / 5,000,000 bought; the shock was announced 14/08/2024 as **HA-0050, already in the cohort** |
| HA-0234 | Clarification referring back to **17 Dec 2025**; deleveraging plan | explicitly "preliminary estimates … may change"; not an initial M&A disclosure |
| HA-0257 | REE notice enclosing SSC 5480/UBCK-QLCB | a **completeness receipt**, not an approval; REE is the **target**, Platinum Victory the offeror; follow-up to HA-0285 |
| HA-0191 | `Peringatan Tertulis Pertama` — **first written warning, zero fine** | 3-day delay (7→10 June), joint with PNMP, debt-report only; contradicts `POTENTIALLY_MATERIAL` |
| HA-0035 / HA-0248 | Subsidiary capital reductions (100% / 99.99%) | event date wrong; `focal_entity = ISSUER` describes the discloser, not the entity whose capital moved |

*Resolution.* Source recovery **CLOSED**. Classification consequences handed to the authors.

*Scientific consequence.* The S1 defect was a **sealing defect, not an evidence defect**. But
recovery converts seven unknowns into five documented event-design errors. If HA-0055 duplicates
HA-0050, the cohort contains a duplicate underlying transaction and the 34-event count overstates
independent primary shocks by at least two.

*Affected manuscript sections.* Limitations (evidence coverage); cohort description; case narratives.

---

### SRC-02 — Ten image-only documents were never read: all ten now read
**Status: VERIFIED. Severity: medium.**

*Original problem.* 12 of 27 captured documents had no usable text layer and no shipped page
rasters; the prior audit read 2 (PVD, SAB) and left 10 unread.

*Investigation.* Rendered every page of all 10 PDFs — **36 pages** — at 190 dpi with
`pypdfium2`, recomputed SHA-256 before reading, then read each page visually. Ambiguous
handwritten fields were re-rendered at 600–800 dpi and binarised.

*Evidence inspected.* `renders/` (36 PNG pages); `outputs/image_only_verification.json`.

*Verified finding.* 10/10 exist, 10/10 hash to their declared lineage value, 10/10 confirm the
registry's event identity, date, focal entity and instrument. Four registry annotation errors:
the TPIPL HA-0010 amount is transposed (`62,289,900` vs source `62,289,990`); the HAG decision is
dated **25** not 23 December; the KBC loss field conflates the VND 2.8bn reduction with the
VND 320bn remaining balance; the TPIPL HA-0204 provision count is 5 cases, not 3.

*Resolution.* **CLOSED.** All ten upgraded to `SOURCE_RERENDERED_VERIFIED`. Open manual-review
items fall from 20 to 10 and then to zero.

*Scientific consequence.* Retires the "ten unread documents" limitation. **No reported statistic
moves** — all four discrepancies are descriptive annotations and every estimand is computed from
the price panel. The strict-confirmed count stays at 2, because reading a document does not
promote an announcement or authorisation stage to a completed realisation.

*Affected manuscript sections.* Limitations (unread-document count 10 → 0).

---

### SRC-03 — Two apparent registry contradictions were audit artefacts and were withdrawn
**Status: RESOLVED. Severity: none.**

*Original problem.* CII ownership appeared to differ (source 54.55/59.54 vs registry 54.53/59.52);
DHG's decision number read as "220"/"920" dated 05/04/2024 against registry 2207 dated 03/12/2024.

*Investigation.* CII: read Section IV, page 7 of 12. DHG: re-rendered the header at 600 dpi and
binarised it.

*Verified finding.* **Both were my error, not the registry's.** CII reports **both** bases: CII
alone 54,618,432 = **54.53%** → 59,618,432 = **59.52%** (arithmetic verified: 54.5313%, 59.5233%),
and CII plus related persons 54,637,632 = 54.55% → 59,637,632 = 59.54%. The registry uses the
CII-alone basis consistently. DHG resolves unambiguously to **2207/QĐ-XPHC dated 03/12/2024**,
exactly as the registry states.

*Resolution.* **Withdrawn.** The registry is correct in both cases.

*Consequence.* None. Recorded because publishing either would have been a fabricated finding
against an accurate registry — and because the low-resolution DHG misread is precisely the error
class this audit exists to avoid.

---

## 2. Controlled contrasts

### CTR-01 — The BTS "exact additive decomposition" is an algebraic identity
**Status: VERIFIED. Severity: medium.**

*Original problem.* The prior audit called BTS "a genuine isolated contrast, not an additive
decomposition of dependent parts", citing a residual of 6.9e-15 pp as validation.

*Investigation.* Independent re-implementation; element-wise equality of the counterfactual
against both arms; construction of a genuine B0-policy counterfactual.

*Verified finding.* `CF_EQUALS_B0 = True` (exact array equality), so `other = counter − B0 ≡ 0`
and `boundary = final − counter = final − B0 = total`. The split is one term wearing two labels;
`total = (final−c) + (c−B0)` closes for **any** `c`. Cohort-wide, **16 of the 17** boundary
components are exact zeros for this reason, so "averages −3.18 pp over 17 pairs" is
−54.067/17 — one number divided by seventeen zeros, not a distribution.

*Resolution.* The validation argument is **withdrawn**. The boundary channel *is* identified, but
by a counterfactual the prior audit never ran: holding B0's policy, effective session and
reference fixed, and changing only the boundary, reproduces −54.066993 pp exactly.

*Consequence.* The mechanism stands; the proof does not.

---

### CTR-02 — "Re-anchoring" is not an independent mechanism
**Status: VERIFIED. Severity: high.**

*Original problem.* The paper treats root / timing / reference as three independent channels and
grades MAPI as a "pure reference effect".

*Investigation.* Tested `reference_price` against the prior session's `analysis_close` on the
release's own hash-verified price panel (sha256 checked against
`evidence/ANALYSIS_INPUT_CHECKSUMS.csv`), across every event arm.

*Verified finding.* **418 of 418 event arms** have `reference_price` exactly equal to the close
of the last session strictly before the effective session — maximum absolute deviation
**2.8e-14**, i.e. float noise. The anchor is a deterministic function of the timing decision.
There are at most **two** independent channels, not three, and every "pure reference effect"
statement reduces to "the root moved".

*Resolution.* Withdrawn as an independent mechanism; retained as a restatement of timing.

*Consequence.* The paper's mechanism taxonomy overstates its degrees of freedom by one. No number
changes; the interpretation does.

*Affected manuscript sections.* Methods; all four case narratives; Discussion.

---

### CTR-03 — SAB's "components cannot be separated" is false
**Status: VERIFIED. Severity: medium.**

*Original problem.* Prior audit: SAB's boundary component is "undefined" and the components
"cannot be separated here".

*Investigation.* Traced the NaN to `final_analysis.py:86`: the release builds the counterfactual
with the **final** effective session (2024-10-25) *and* the B0 boundary (2024-10-25), giving
`date > 2024-10-25 AND date < 2024-10-25` → **n = 0**, so `len(counter) == 0` is tested and
returns NaN. That is a construction artefact, not a property of the data.

*Verified finding.* With B0's policy and B0's effective session held fixed and only the boundary
removed: boundary channel **−19.696970 pp**; anchor channel **+1.128051 pp** (final support) or
**+1.413514 pp** (B0 support); they sum to the −18.568919 pp total. **Separation is possible.**
What is true is that the split is **order-dependent by 0.285463 pp**, so no *unique* allocation
exists — a weaker and different statement.

*Consequence.* Strengthens the evidence: SAB is now decomposed, not merely described.

---

### CTR-04 — INTP's +9.85 pp contrast deletes the B0 arm's own minimum
**Status: VERIFIED. Severity: medium.**

*Original problem.* The manuscript says INTP "on five identical dates the change is +9.85 pp",
presented as isolating re-anchoring.

*Verified finding.* The five "identical dates" are the **final arm's own five dates**. The design
restricts the B0 arm by ×6.2 while leaving the final arm untouched, and **deletes the B0 argmin**
(2026-05-20, −10.798119%). The contrast therefore measures the anchor change *conditional on
deleting the observation that produced the B0 result*. Applying the new anchor to the full B0
support gives **+9.550721 pp**, not +9.852322 pp; the two differ by **0.301601 pp** (order-dependent).

*Grading inconsistency.* The prior audit grades INTP "directly verified" while grading SAB's
structurally identical split "not separable" — even though INTP is *more* order-dependent
(0.301601 vs 0.285463 pp). The correct grade for **both** joint splits is **NOT IDENTIFIED**.

---

### CTR-05 — MAPI survives as the only fully identified contrast, but is knife-edge
**Status: VERIFIED. Severity: high.**

*Verified finding.* `+12.525035 pp` reproduces exactly, is order-independent, has zero
interaction, and satisfies the closed-form identity
`1465.296143 × (1/1286.480347 − 1/1445.427612) = +12.525035 pp`. It is the strongest result in
the set. **But** the root timestamp is `2026-05-08T15:45:22+07:00` against a `16:00 Asia/Jakarta`
cutoff: **14 minutes 38 seconds later** and the effective session becomes 2026-05-11 and the
effect becomes **exactly 0.000000 pp**. No cutoff sensitivity is reported anywhere.

*Consequence.* One timestamp margin decides an entire published effect. Under the correct
labelling it is "the effective session moved across the cutoff", not an anchor effect.

---

### CTR-06 — MRL horizon-dependence is a confound presented as mechanism magnitude
**Status: VERIFIED. Severity: high.**

*Verified finding.* Independently confirmed for BTS:

| Horizon | Δ vs B0 (pp) |
|---|---:|
| 2 | 0.00 |
| 20 | −11.961729 |
| 100 | −11.961729 |
| 200 | −11.961729 |
| 381 (full) | −54.066993 |

**77.88% of the delta exists only past observation 200.** MRL is a running minimum and is
monotone non-increasing in window length **by construction**. Only MAPI's delta is
horizon-invariant.

*Consequence.* "−54.07 pp" as the consequence of a boundary defect is a horizon artefact presented
as an attribution. On any shared horizon the BTS contrast is ≈ **−11.96 pp**.

---

### CTR-07 — The BTS truncating event was re-classified, not removed
**Status: VERIFIED. Severity: medium.**

*Verified finding.* `V9EVT-f3b6a0c089b315460bfdbeb4` is present in
`FINAL_EVENT_REGISTRY.csv` with `underlying_event_validity = VALID`,
`realization_status = CONDITIONAL_COMPOUND_RESTRUCTURING_PROPOSAL`, `outcome_eligible = False`.
What changed is the **boundary rule** (next-event → next-outcome-eligible), not the record. Six
cohort events skip intermediate registry records, so boundary-skipping is normal rule operation.

*Consequence.* The manuscript sentence "that event … is no longer active" is **factually wrong
about registry state**. The engineering lesson (never cache a boundary under a superseded rule)
survives; the stated mechanism does not.

---

## 3. Reproducibility

### REP-01 — "53/54 byte-identical" is right for the wrong list
**Status: RESOLVED. Severity: low.**

The science reproduces. Against the release's **own** declared sets — `reproduce_check.py` (31),
`repeat_final.py` (34), `figures/FIGURE_MANIFEST.csv` (24), union **83** — the correct figures are
**57/58** and **82/83**, with the single non-identity in both cases being one path-only CSV. The
prior 54-item list omits 31 declared artifacts and includes 2 the release never declares
deterministic. "3 added columns" describes a transient post-test state, not the artifact: a clean
run gives 40 columns on both sides with **0 differing cells of 4,600**.

### REP-01b — The prior audit's own reproduction copy is mutated; its stored hash table no longer describes its bytes
**Status: VERIFIED (hazard to re-verification). Severity: low-medium.**

*Finding.* Three CSVs inside `PAKDD2027_AUDIT_20261112/reproduced_outputs/run1_workspace` —
`RECOVERED_DOCUMENT_REVIEW.csv`, `BASELINE_VS_E4_RESULTS.csv` and
`E4_EVENT_LEVEL_IMPACT_ATTRIBUTION.csv` — were all rewritten at **2026-11-12 19:42:34** by a later
`report_e4.py` execution, *after* that audit produced its `logs/run1_artifact_bytes.csv`. So the
prior package's stored 53/54 hash table describes bytes that are no longer on disk.

*Why it matters.* Anyone re-verifying the prior audit from its own workspace will see spurious
failures that have nothing to do with the release. This audit therefore built a **fresh**
path-substituted copy and re-ran the pipeline from zero rather than reusing that workspace.

*Resolution.* Not a defect in the release, and not a defect in the prior audit's conclusions — its
two other CSVs are genuinely byte-identical when checked against a clean run. It is a defect in the
**reusability** of its workspace. Do not re-verify from that copy; rebuild it.

---

### REP-02 — 135/135 PASS verified; the standalone failure was a host ACL
**Status: RESOLVED. Severity: none.** Confirmed 135/135 with 0 failures and 0 errors from two
independent sources (the pipeline log and the four JUnit XMLs shipped inside the release) and
reproduced in a fresh full run. The standalone failure was a `PermissionError` creating pytest's
`tmp_path` under the host `%TEMP%`, raised at fixture setup before any test body. The shipped
runner now exits 0 with 135/135. **ENVIRONMENT FAILURE**, now cleared.

### REP-03 — Release seal fails on one documentation file
**Status: VERIFIED. Severity: low.** Independently recomputed all 1,072 declared hashes twice:
**1,071/1,072 match**, the only changed file is `README_REPRODUCE.md`, 0 missing, and
`files_in_tree` = 1,074 = 1,072 manifested + 2 documented self-referential exclusions. The
`covered_bytes` delta is exactly **+92**, equal to the README's size delta. The overwritten receipt
differs from the preserved original in exactly the 5 fields a re-verification must change, and its
`covered_bytes` reconciles **to the byte** — a fabricated receipt would not. Original README bytes
are unrecoverable (16 candidates scanned, 0 match). **Do not re-seal**; cite the preserved
original as the historical PASS.

### REP-04 — The prior audit's RMST sensitivity figures were wrong
**Status: VERIFIED. Severity: medium.** The prior `episode_level_sensitivity.md` reported
RMST@20/40/60 as 3.8235 / 4.6029 / 5.1912 (34 events). Those are **not** the release's estimand.
The release reports **4.2941 / 5.0882 / 5.6765**, which a step-integral RMST reproduces exactly.
The prior script used `np.trapezoid` over an integer grid, integrating a step function as if
piecewise linear.

### REP-05 — Recovery/RMST identification correct; 1,305 draws exact
**Status: VERIFIED. Severity: none.** Final cohort: `t_max=60` is a **censoring** (the BTS event)
with `S(60)=0.0294>0` and risk set 1, so `S(100)` is not identified; bounds `[97.06%,100%]` and
`[5.68,6.85]` are correct. B0: `t_max=233` is an **event** with `S=0`, so all horizons including
100 are identified (0.9179, RMST 12.6954). Bootstrap replicated verbatim: FINAL h=100 = 695/1,305,
B0 h=100 = 1812/188 — both exact.

### REP-06 — TPIPL: paths bitwise identical; full statistic set recomputed
**Status: VERIFIED. Severity: medium.** Exactly one identical-path group cohort-wide: 82/82
observations, dates identical, closes bitwise equal (max diff 0.0), same reference
0.7867567539215088, same boundary 2025-12-23. Median MRL −16.9953% → −16.3866%; Recovery@20
94.1176% → 93.9394%; observations 9,205 → 9,123; relapse 7/31 → 6/30. Descriptive double-counting
only — the security-cluster bootstrap co-samples both rows, so the published uncertainty statement
is not invalidated.

### REP-07 — All denominators reconcile exactly
**Status: VERIFIED. Severity: none.** 34 / 27 / 46 / 359 / 203-116-40 / 57 / 33 / 107 / 18 on 14 /
7 / 2 all exact; 53 ⊂ 66 verified (intersection 53, residual-only 13, union 66); sensitivity
46/33/32/30/13 and ablations 56/38/34/34/34/32 all exact. *Nuance:* at `event_id` level the same
registers give intersection 51 and union 64, so the nesting claim is correct as a **packet**
statement and would be off by two as an *event* statement. The manuscript's footnote is
packet-worded and therefore correct.

---

## 4. Scientific validity

### SCI-01 — No human-labelled validation set: accuracy is NOT ESTABLISHED
**Status: UNRESOLVED. Severity: high.**
H4 is `NOT_ESTABLISHED` and the adjudicator fields are unfilled; `config/run_v1.json` itself
records `H4_available: false`. No independent reference label set exists, so classification
accuracy cannot be measured — only internal consistency. The paper may report verified
counterexamples and mechanisms, but **must not report accuracy, precision, recall or error rates
as if validated.**

### SCI-02 — Event-design errors in the recovered sources
**Status: UNRESOLVED. Severity: high.** See SRC-01. Five of seven recovered documents contradict
their registry event design. If HA-0055 duplicates HA-0050, the cohort contains a duplicate
underlying transaction. The "primary shock" construct is weaker than claimed for at least four
events. Requires author decisions on re-rooting or exclusion, with disclosure.

### SCI-03 — 34 events, 33 episodes, and heterogeneous granularity
**Status: UNRESOLVED. Severity: medium.** Verified from the source letters: **HA-0044 covers ONE
civil case** (Sor Wor 1/2560, Judgment 1830/2568) while **HA-0190 covers TWO** (Sor Wor 4/2559 and
6/2559, Judgments 1329–1330/2568) in one notification. So the event record is not a consistent
unit of analysis — one row is one case, the other is two — *and* both share one trading path. This
is sharper than "one path counted twice". The authors must define the study unit.

### SCI-04 — SCC strict-source-confirmation: label defensible under its own definition
**Status: RESOLVED. Severity: medium.** `strict_source_confirmed` means "facts established by a
primary source at a completed-realization stage" (`e4_registry.py:96`, `STRICT_STAGES`). It is
**not** a materiality threshold, and the release's policy contains no percentage-of-assets test,
so no rule demotes the record. The label is correct under its own definition and the registry
already discloses the tension. The remaining defect is that the field is never defined in prose —
a reader of "only two outcomes are strictly source-confirmed" may infer a materiality claim the
evidence does not support. **Resolved by one qualifying sentence.**

### SCI-05 — Timestamp-cutoff fragility is unquantified
**Status: UNRESOLVED. Severity: high.** MAPI's +12.5250 pp depends on a 14m38s margin against the
16:00 cutoff; past it the effect is exactly 0. INTP's final root is `DATE_ONLY`, so its
+1-session shift is a precision rule, not evidence about when the market learned of the event. No
sensitivity to the cutoff is reported anywhere.

---

## 5. Manuscript

### MAN-01 — Corrections applied in R4; residual limits remain
**Status: RESOLVED (wording) with UNRESOLVED scientific limits. Severity: high.**

Six corrections were applied in a NEW revision, `manuscript_revision/main_R4_parent_corrected.tex`,
compiled clean at **12 pages, 0 errors**, with the base R3 and the original `main.tex` both
preserved untouched. No verified historical datum was altered. Rendered-PDF text was checked to
confirm each correction is present and each withdrawn phrase is gone.

| # | Location | Correction |
|---:|---|---|
| 1 | Methods | New paragraph: reference = prior-session close by construction (418/418 arms, max dev 2.8e-14), so only root and timing are independent channels; discloses cutoff sensitivity |
| 2 | BTS | "no longer active" → the record remains `VALID` with `outcome_eligible=False`; the boundary *rule* changed |
| 3 | BTS | −54.07 pp now carries the horizon qualification: 77.9% accrues past observation 200; ≈ −11.96 pp at any shared horizon |
| 4 | SAB | "cannot be separated" removed; boundary −19.70 pp and anchor +1.13/+1.41 pp reported with 0.29 pp order-dependence |
| 5 | MAPI | "pure reference effect" withdrawn; +12.53 pp retained and the 14-minute cutoff margin disclosed |
| 6 | INTP | root-date basis given; +9.85 pp labelled conditional on the final arm's five dates vs +9.55 pp on full B0 support; B0 root also `UNRESOLVED` |

Also verified as **already correct** in R3 and therefore not changed: the Abstract's gate
sentence ("alter neither membership nor the loss measure, though the clock gate does lengthen two
paths"), the "−54.07 divided by 17, not seventeen mechanism instances" sentence, and the TPIPL
34/33 reporting. The earlier "WRONG" flag on the Abstract was against an older draft.

**Residual, not fixable by wording:** no human-labelled validation set (SCI-01); five
misclassified recovered sources (SCI-02); undefined study unit (SCI-03); unquantified cutoff
sensitivity (SCI-05). See `manuscript_R4_change_log.md` §8.

Verified-false or mislabelled items addressed:

| # | Location | Problem |
|---:|---|---|
| 1 | BTS narrative | "That event … is no longer active" — false about registry state |
| 2 | SAB, INTP narratives | dates given are effective sessions, not root event dates |
| 3 | SAB narrative | "the components cannot be separated" — false |
| 4 | MAPI narrative | "pure reference effect" — redundant label; anchor = f(timing) |
| 5 | BTS narrative | "−54.07 pp" needs horizon qualification (≈ −11.96 pp at any shared horizon) |
| 6 | Results | "averages −3.18 pp over 17 pairs" — one value ÷ 17 zeros |
| 7 | INTP narrative | +9.85 pp — +9.55 pp on full B0 support; label the conditioning |

No verified historical data is altered. See `manuscript_claims_final_audit.md`.

---

## 6. What could not be established

1. **Classification accuracy.** No human-labelled reference set exists.
2. **The original `README_REPRODUCE.md` bytes.** Hash and size recorded; unrecoverable.
3. **Whether the recovered file is the exact artifact the sampling frame drew**, except for the
   three hash matches and GGRM's exact timestamp. For REE, PTPP, BJC and BCP the match is on
   headline, date and issuer — strong, but weaker than byte-identity.
4. **Whether the HA-0055 result report and the HA-0050 offer are the same underlying
   transaction.** They share instrument, price, size and window; the identity conclusion requires
   the authors' event register, not the audit's.
5. **The correct study unit** (34 events, 33 episodes, or case-level). An author decision.
6. **The exact ACL state** at the time of the earlier standalone validation failure.

---

## 7. Bottom line

**Maximum defensible evidence coverage has been reached; the manuscript is not fully verified.**

Evidence coverage improved substantially: all 34 events now have a document that was read, all 10
previously unread image-only scans are closed, and all 7 "missing" sources were recovered and
hash-authenticated. Reproducibility is confirmed (57/58 or 82/83 on the release's own sets,
135/135 tests, 1,071/1,072 manifest).

Against that, five issues remain UNRESOLVED, and four of them are interpretive rather than
clerical: no human-labelled validation set; misclassified event design in recovered sources; an
undefined study unit; and unquantified timestamp-cutoff fragility. Two more findings downgrade
published interpretation: the mechanism taxonomy has two channels, not three, and three of four
full-path deltas are horizon artefacts.

**Do not describe this manuscript as fully verified.** The honest description is: arithmetic
verified, archives intact, evidence coverage complete, interpretation substantially narrower than
currently drafted.
