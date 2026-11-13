# Final manuscript claims audit

**Audit date:** 2026-11-12  
**Manuscript audited:** the revised candidate under `manuscript_revision/` (main.tex lineage) and the R3 adversarial revision  
**Method:** every consequential numerical claim traced to an artifact in the sealed release. No prior '59/59 verified' claim was accepted on trust; the audit was re-derived.

---

## 1. Headline

**121 claims checked.**

| Status | n |
|---|---:|
| VERIFIED | 115 |
| WRONG | 1 |
| AMBIGUOUS | 4 |
| UNTRACEABLE | 1 |

The arithmetic holds: every cohort size, MRL statistic, recovery value, RMST bound, matched-pair figure, ablation row and failure-mode count recomputes from the artifacts. What fails is **wording**, in eight specific places, and one of those eight is a factual error that contradicts the manuscript's own table.

**This manuscript must not be described as fully verified.** The numerical layer is verified; the interpretive layer is not, and two independent limitations (no human-labelled validation set; five recovered sources that contradict their event design) cannot be fixed by editing prose.

---

## 2. Claims that fail, with the artifact that contradicts them

### PARENT-01 — Abstract: 'whereas reference, clock and corporate-action gates alter neither'

**Severity: high**

*Artifact:* `FINAL_QC_ABLATIONS.csv`  
*What the artifact shows:* FINAL_WITHOUT_PRICE_CLOCK: changed_matched_paths = 2, path_obs_total = 9215 vs baseline 9205. I verified this myself from the artifact.  
*Why the claim fails:* The clock ablation DOES alter paths - two matched paths lengthen. 'Alter neither' holds only for membership and the MRL measures, not for paths. The manuscript's own Table 4 row and its Results sentence at l.256 ('Removing the price-clock gate still lengthens two matched paths') contradict the Abstract.  
*Minimal correction:* Restore the earlier, correct wording: 'leave its membership and loss measures unchanged'.

### PARENT-02 — Results (BTS): 'That event ... is no longer active'

**Severity: high**

*Artifact:* `FINAL_EVENT_REGISTRY.csv`  
*What the artifact shows:* V9EVT-f3b6a0c089b315460bfdbeb4 is present with underlying_event_validity = VALID, realization_status = CONDITIONAL_COMPOUND_RESTRUCTURING_PROPOSAL, outcome_eligible = False. Verified independently.  
*Why the claim fails:* The record was re-classified, not removed. What changed is the boundary RULE (next-event -> next-outcome-eligible).  
*Minimal correction:* 'the boundary rule changed from next-event to next-outcome-eligible; the 2024-08-02 record remains in the registry as VALID with outcome_eligible=False'.

### PARENT-03 — Results (SAB, INTP): case dates given as '9 September -> 25 October 2024' and '15 April to 22 May 2026'

**Severity: high**

*Artifact:* `FINAL_EVENT_REGISTRY.csv (event timestamps) + FINAL_EVENT_LEVEL_OUTCOMES.csv`  
*What the artifact shows:* Those are EFFECTIVE SESSIONS. Root event dates are 2024-09-06 -> 2024-10-24 (SAB) and 2026-04-14 -> 2026-05-21 (INTP).  
*Why the claim fails:* Conflates the session clock with the event date, which is exactly the distinction the paper's own methodology section relies on.  
*Minimal correction:* Use root event dates, or label the values explicitly as effective sessions.

### PARENT-04 — Results (BTS): '(-54.07 pp) is boundary-induced' as the mechanism magnitude

**Severity: high**

*Artifact:* `recomputed from outputs/E4_PRICE_PATH_OBSERVATIONS.parquet + B0 paths`  
*What the artifact shows:* Verified: d = 0.00 pp at h=2, -11.9617 pp from h=20 to h=200, -54.0670 pp at h=381. 77.88% of the delta exists only past observation 200.  
*Why the claim fails:* MRL is a running minimum and is monotone non-increasing in window length by construction. Quoting the full-path value as the boundary defect's cost is a horizon artefact.  
*Minimal correction:* Report -54.07 pp at full path alongside about -11.96 pp at any shared horizon, and state that 77.9% accrues past observation 200.

### PARENT-05 — Results (SAB): 'the components cannot be separated here'

**Severity: medium**

*Artifact:* `recomputed counterfactuals`  
*What the artifact shows:* Boundary -19.696970 pp + anchor +1.128051 pp = -18.568919 pp total. Separation IS possible; the split is order-dependent by 0.285463 pp.  
*Why the claim fails:* The release's NaN arises because its counterfactual pairs the FINAL effective session with the B0 boundary (n=0). That is a construction artefact.  
*Minimal correction:* Report boundary -19.70 pp and anchor +1.13 pp with the 0.29 pp order-dependence flagged.

### PARENT-06 — Mechanism taxonomy: root / timing / reference as three channels; MAPI a 'pure reference effect'

**Severity: high**

*Artifact:* `price panel, hash-verified; outputs/f1_reference_check.json`  
*What the artifact shows:* 418/418 event arms have reference_price exactly equal to the prior session's analysis_close (max |diff| 2.8e-14). The anchor is a deterministic function of the timing decision.  
*Why the claim fails:* There are at most TWO independent channels, not three. 'Pure reference effect' is a restatement of 'the root moved'.  
*Minimal correction:* State in Methods that reference_price = prior-session close by construction, and recast the MAPI result as the timing decision expressed in the level. Also disclose that a 14m38s margin against the 16:00 cutoff flips it to 0.00 pp.

### PARENT-07 — Results: 'The boundary component averages -3.18 pp over the 17 pairs where it is defined'

**Severity: medium**

*Artifact:* `FINAL_QC_ABLATIONS.csv / contrast recomputation`  
*What the artifact shows:* 16 of the 17 boundary components are exact zeros by construction (CF_EQUALS_FINAL).  
*Why the claim fails:* This is one number divided by seventeen zeros, not a distribution over boundary effects.  
*Minimal correction:* 'is -54.07 pp in one pair and exactly zero in the other 16 by construction'.

### PARENT-08 — Results (INTP): 'On the five identical dates the change is +9.85 pp'

**Severity: medium**

*Artifact:* `recomputed; outputs/parent_spotcheck.json`  
*What the artifact shows:* The five dates are the FINAL arm's own support and exclude the B0 argmin (2026-05-20). On full B0 support the anchor effect is +9.550721 pp.  
*Why the claim fails:* The design restricts only the B0 arm and deletes the observation that produced its result; the two valid answers differ by 0.301601 pp (order-dependent).  
*Minimal correction:* Report +9.55 pp on full B0 support, or label +9.85 pp explicitly as 'conditional on the final arm's five dates'. Note the B0 root is also UNRESOLVED.

---

## 3. Claims flagged by the delegated audit

| ID | Location | Status | Note |
|---|---|---|---|
| MF-009 | Abstract | **WRONG** | The clock ablation DOES alter paths (two matched paths lengthen; path_obs_total 9215 vs 9205). The manuscript's own Table 4 row and the Results sentence at l.256 ('Removing the price-clock gate still lengthens two matche |
| MF-014 | Data (Sources) | **AMBIGUOUS** | '196' and '59/10/84/43' are each correct as the study universe, but the clause attaches 'completely enumerated disclosures' to all 196. Nine Thai names have no enumerated disclosure. Recommend 'a 196-security study unive |
| MF-023 | Data (Audit registry) | **AMBIGUOUS** | The four numbers are correct for events but are attached to '27 securities'. Recomputed securities split is 8/2/9/8. Recommend re-attaching the parenthetical to outcomes or replacing with the securities split. |
| MF-035 | Taxonomy | **AMBIGUOUS** | 'Eleven' is right. 'Source-supported' is loose for the two assumption-based rows, and the boundary count 2/18 is a counterfactual decomposition rather than a source fact. Recommend 'eleven documented failure mechanisms'  |
| MF-107 | Discussion (transferability) | **UNTRACEABLE** | 'apply to any pipeline' is a transferability claim the evidence cannot carry. The following clause ('conditional claim about mechanisms') partly hedges it, but the modal verb is unqualified. Recommend 'can arise in' rath |
| MF-116 | Conclusion | **AMBIGUOUS** | 'should therefore' converts a descriptive case study into a prescriptive rule. Defensible as design guidance but reads as an inferential recommendation. Recommend 'On this evidence, pipelines that ... are well advised to |

---

## 4. What is verified and should not be re-litigated

Confirmed by recomputation, so these need no further work:

- 34 outcome events on 27 securities across 4 markets; B0 at 57 events / 33 securities.
- Median MRL -16.9953%, mean -16.5791%, Q25 -25.1504%, Q75 -2.7148% (34 events).
- Recovery@20/40/60 = 94.1176 / 97.0588 / 97.0588%, risk sets 2 / 1 / 1.
- Recovery@100 and RMST100 correctly NOT IDENTIFIED, bounds [97.06%, 100%] and [5.68, 6.85].
- B0 Recovery@100 = 91.7895% and RMST100 = 12.6954, both identified.
- 18 matched pairs on 14 securities; mean -2.6356 pp, median 0, 14 clusters.
- Ablation cohorts 56/38/34/34/34/32; sensitivity 46/33/32/30/13.
- 1,305 of 2,000 clustered bootstrap draws nonidentified at h=100 (695 identified).
- 53 packets with an exposure classification are a strict subset of the 66 lacking originals (intersection 53, residual-only 13).
- Zero look-ahead violations; zero paths starting before the effective session.

---

## 5. What the manuscript may not say

| Prohibited | Why |
|---|---|
| Any accuracy, precision, recall or error-rate figure presented as validated | No human-labelled reference set exists; H4 is NOT_ESTABLISHED |
| That the cohort is 34 independent primary shocks | HA-0055 is a result report of the HA-0050 transaction; two TPIPL rows share one path and one row bundles two cases |
| That reference and timing are independent mechanisms | reference_price = prior-session close, 418/418 |
| That the four case components are additive | only boundary (BTS/SAB) and anchor (MAPI) are isolable; INTP is order-dependent |
| That '-54.07 pp' is the cost of the boundary defect | 77.88% accrues past observation 200 under a running-minimum estimand |
| That the paper generalises beyond the four audited markets | 2 of 34 strictly source-confirmed; no population estimate |

---

## 6. Reproduction

```bash
PY=PAKDD2027_AUDIT_20261112/env/pakdd2027-repro/Scripts/python.exe
$PY PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/scripts/parent_spotcheck2.py
$PY PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/scripts/verify_f1_v2.py
```

Full claim list: `outputs/manuscript/claims_audit_final.csv` (121 rows).