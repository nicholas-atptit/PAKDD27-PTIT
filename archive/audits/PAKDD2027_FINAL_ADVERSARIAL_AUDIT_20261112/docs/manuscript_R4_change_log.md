# Manuscript change log — R4 parent-corrected revision

**File:** `manuscript_revision/main_R4_parent_corrected.tex` (+ compiled `.pdf`, 12 pages, 0 errors)
**Base:** `main_R3_adversarial.tex` (preserved untouched)
**Original:** the release's `PAKDD2027_LAB_FINAL_SOURCE/main.tex` (untouched)

**Rule applied throughout:** no verified historical datum is altered. Every change is either a
wording correction, a qualifier, or the disclosure of a condition under which a reported number
holds. Where a number changed, it is because the original figure was attributed to the wrong
estimand — and the original value is still reported.

Every change below is backed by an artifact and by a reproduction script in this package.

---

## 1. Structural correction: the reference channel is not independent

**Location:** §4 Experimental Design, new paragraph "Channels are not independent."
**Severity: high.** This is the largest interpretive change in the package.

*What was wrong.* The paper enumerates root selection, timing and reference as three independent
mechanisms, and grades MAPI as a "pure reference effect."

*Evidence.* Across **418 of 418** event arms the declared `reference_price` equals the
`analysis_close` of the last valid session strictly before the effective session — maximum
absolute deviation **2.8e-14**, i.e. float noise. Verified against the release's own price panel,
whose SHA-256 matches `evidence/ANALYSIS_INPUT_CHECKSUMS.csv`.

*Change.* Added a Methods paragraph stating that the reference is a deterministic function of the
timing decision, that only root selection and timing are independent degrees of freedom, and that
a "reference" change is always the timing change expressed in the level. Also discloses that
effective-session assignment depends on a market-specific cutoff, making near-cutoff events
sensitive to it.

*Why it matters.* Without this, a reader infers three mechanisms where the design supports two.

---

## 2. BTS — the truncating event was re-classified, not removed

**Location:** §6 Results, matched-events list, BTS item.
**Severity: high.**

*Original text:* "The B0 event truncating its path after two observations is no longer active…"

*What the artifact shows.* `V9EVT-f3b6a0c089b315460bfdbeb4` is present in
`FINAL_EVENT_REGISTRY.csv` with `underlying_event_validity = VALID`,
`realization_status = CONDITIONAL_COMPOUND_RESTRUCTURING_PROPOSAL`,
`outcome_eligible = False`. The record was never removed; the **boundary rule** changed from
next-event to next-outcome-eligible. Six cohort events skip intermediate registry records, so
boundary-skipping is normal rule operation.

*Revised text:* "The event that truncated the B0 path after two observations remains in the
registry as `VALID` with `outcome_eligible=False`; what changed is the boundary *rule*…"

---

## 3. BTS — horizon qualification on the −54.07 pp figure

**Location:** §6 Results, BTS item.
**Severity: high.**

*What was wrong.* "−54.07 pp is boundary-induced" was presented as the boundary defect's cost.

*Evidence.* Recomputed from the release's own path artifacts: Δ = **0.00 pp** at h=2, **−11.9617
pp** from h=20 through h=200, **−54.0670 pp** at h=381. **77.88%** of the delta exists only past
observation 200. MRL is a running minimum and is monotone non-increasing in window length by
construction, so a longer window can only show a deeper minimum.

*Revised text:* retains −54.07 pp and adds "but 77.9% of it accrues only past observation 200 …
at any shared horizon up to 200 observations the contrast is −11.96 pp."

---

## 4. SAB — "cannot be separated" replaced by the actual decomposition

**Location:** §6 Results, SAB item.
**Severity: high.**

*What was wrong.* The equal-clock prefix was described as isolating re-anchoring; and the release's
`NaN` boundary component was read as "the components cannot be separated."

*Evidence.* (a) The 33-observation prefix windows share **zero dates** and use **different
anchors** — it holds only length fixed and changes four things at once, so it isolates nothing.
(b) The `NaN` arises because `final_analysis.py:86` builds the counterfactual with the *final*
effective session *and* the *B0* boundary, giving n=0. Holding B0's policy instead: boundary
**−19.696970 pp**, anchor **+1.128051 pp** (final support) or **+1.413514 pp** (B0 support); these
sum to the −18.568919 pp total. The split is **order-dependent by 0.285463 pp**, so no *unique*
allocation exists.

*Revised text:* gives root dates and effective sessions separately, states that the prefix
isolates nothing, reports both channels, and flags the 0.29 pp order-dependence.

---

## 5. MAPI — "pure reference effect" withdrawn

**Location:** §6 Results, MAPI item.
**Severity: high.**

*What was wrong.* "on the same 14 calendar dates MRL rises by +12.53 pp: a pure reference effect."

*Evidence.* The +12.525035 pp figure is **verified exactly** — order-independent, zero
interaction, and it satisfies the closed-form identity
`1465.296143 × (1/1286.480347 − 1/1445.427612) = +12.525035 pp`. It is the strongest result in
the case set. But the label is redundant (§1) and the result is fragile: the root timestamp is
`2026-05-08T15:45:22+07:00` against a `16:00 Asia/Jakarta` cutoff, and **14 minutes 38 seconds
later the effect is exactly 0.000000 pp**.

*Revised text:* keeps +12.53 pp, explains it is the timing decision expressed in the level, and
discloses the 14-minute cutoff margin.

---

## 6. INTP — date basis, the +9.85/+9.55 split, and both roots unresolved

**Location:** §6 Results, INTP item.
**Severity: medium.**

*What was wrong.* Dates given as effective sessions; +9.85 pp presented as *the* anchor effect;
membership flagged unresolved only for the final root.

*Evidence.* (a) Root dates are 2026-04-14 → 2026-05-21; 15 April → 22 May are effective sessions.
(b) The five "identical dates" are the **final arm's own support** and **exclude the B0
argmin** (2026-05-20, −10.798119%), so the design restricts only the B0 arm and deletes the
observation that produced its result. On full B0 support the anchor effect is **+9.550721 pp**;
the two valid answers differ by **0.301601 pp**. (c) The **B0 root is also `UNRESOLVED`**, so the
root replacement swaps one unresolved record for another and the delta cannot be read as improved
measurement.

*Revised text:* gives both date bases, reports +9.85 pp as conditional on the final arm's five
dates alongside +9.55 pp on full B0 support, flags the 0.30 pp order-dependence, and notes the B0
root is also unresolved.

---

## 7. What was checked and found already correct

Recorded so a later reviewer does not re-raise them:

| Claim | Status |
|---|---|
| Abstract: reference/clock/corporate-action gates "alter neither membership nor the loss measure, **though the clock gate does lengthen two paths**" | **Already correct in R3.** The earlier flagged error ("alter neither" without qualification) is not present. Verified against `FINAL_QC_ABLATIONS.csv`: `FINAL_WITHOUT_PRICE_CLOCK` has `changed_matched_paths = 2`, `path_obs_total = 9215` vs 9205 |
| "The boundary component averages −3.18 pp … is one pair's −54.07 pp divided by 17, not seventeen mechanism instances" | **Already correct in R3** |
| TPIPL 34 events / 33 episodes with both medians and Recovery@20 reported | **Already correct in R3** |
| Recovery@100 and RMST100 unidentifiable, with bounds | **Already correct** |
| "not validated population error rates" framing | **Already correct** |

---

## 8. What this revision does NOT fix

These are scientific limitations, not wording, and cannot be resolved by editing:

1. **No human-labelled validation set.** Classification accuracy remains **NOT ESTABLISHED**.
2. **Five of seven recovered sources contradict their registry event design** (HA-0055 is a tender
   result report duplicating the HA-0050 transaction; HA-0234 is a follow-up referring back to
   17 Dec 2025; HA-0257 is a completeness receipt where REE is the target; HA-0191 is a zero-fine
   first written warning; HA-0035/HA-0248 concern subsidiary capital). These need author decisions
   about re-rooting or exclusion.
3. **The study unit remains undefined** — 34 events, 33 price-path episodes, and at least one row
   (HA-0190) bundles two civil cases into one record.
4. **Timestamp-cutoff sensitivity is disclosed but not quantified** across the cohort.
5. **Approximately 100 claims were not re-derived** beyond the 121 in the delegated audit and the
   eight parent-verified ones.

**Do not describe this manuscript as fully verified.**
