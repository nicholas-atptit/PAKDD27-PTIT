# Manuscript change log

Original: `source_inventory/manuscript_source/PAKDD2027_LAB_FINAL_SOURCE/main.tex`
SHA-256 `d39bdb6e30e2318a418a152cec621317b55bd5466daa84d22027839b47800d74`
Revised: `manuscript_revision/main.tex`

The original is preserved byte-identical. No numerical result was altered; every number in
the revised text was re-verified against the sealed release in Phase 2 (59/59 checks,
`logs/phase4_reconciliation.csv`).

**Four substantive edits. All additions; one wording precision fix. No deletions of findings.**

---

## CH-01 — Added: evidence coverage of the final cohort

**Location:** Section `sec:data`, new paragraph after *Audit registry*.
**Type:** Addition. **Author approval required: yes** (new empirical disclosure).

**Rationale.** The manuscript stated "only two outcomes are strictly source-confirmed" but
did not say how many outcomes had no recoverable document at all. Phase 1 established that
7 of 34 have no artifact, and that 6 of those 7 appear in no exposure register. A reader
could not previously determine the evidence base from the paper.

**Original:** no equivalent statement.

**Added:**
> Of the 34 measured outcomes, 27 are linked to a captured document whose bytes we
> re-verified (27 of 27 SHA-256 matches). Twelve of those 27 are image-only scans… The other
> seven outcomes have no recoverable source document, and for six of the seven no acquisition
> attempt is recorded… so their underlying-event identity is unverified rather than
> contradicted… The registers are nested rather than additive: 53 packets carry an exposure
> classification and 66 lack originals, with the 53 a strict subset of the 66 and 13 further
> packets recorded as attempted without classification.

**Evidence.** `logs/event_audit_full.csv` (34 rows), `logs/f04_manifest_verify.json`,
`tables_and_figures/exposure_denominator_scope.csv`,
`logs/p2_input_integrity.json`. All counts verified in Phase 1 and re-verified in Phase 2.

---

## CH-02 — Corrected: the "53 missing packets" denominator

**Location:** Limitations, item four.
**Type:** Correction of a denominator statement. **Author approval required: yes.**

**Rationale.** The original read "53 source packets lacked original documents at the earlier
seal, of which 15 have quantified downstream exposure." Independent set analysis shows
`SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv` (53) is a **strict subset** of
`SOURCE_MISSING_RESIDUAL.csv` (66); intersection 53, residual-only 13, union 66. Presenting
53 as the total understates the missing-original population and omits the 13 attempted-but-
unclassified packets.

**Original:**
> …registry completeness is unknown; 53 source packets lacked original documents at the
> earlier seal, of which 15 have quantified downstream exposure.

**Revised:**
> …registry completeness is unknown; 66 source packets lacked original documents at the
> earlier seal, of which 53 carry a quantified exposure classification and 13 are recorded as
> attempted without one.

**Evidence.** `tables_and_figures/exposure_denominator_scope.csv`,
`logs/f03_membership.json`. Verified: `exposure=53, residual=66, intersection=53,
residual_only=13, union=66`.

---

## CH-03 — Added: strict-source-confirmation semantics and the SCC qualifier

**Location:** Limitations, item one.
**Type:** Addition clarifying a term. **Author approval required: yes** (interpretation).

**Rationale.** `strict_source_confirmed` is defined in code
(`e4_registry.py:96`, `STRICT_STAGES`) as *facts established by a primary source at a
completed-realization stage*. It is **not** a materiality threshold. One of the two strict
outcomes (SCC) is a completed subsidiary asset acquisition that the issuer disclosed as
*below its own disclosure threshold* measured on consolidated assets. Leaving the term
undefined let a reader infer a stronger claim than the evidence supports. Per instruction,
**no numerical materiality threshold is introduced** and **the historical label is unchanged**.

**Original:**
> …only two outcomes are strictly source-confirmed, too few for four-market inference.

**Revised:** the same sentence, followed by:
> Strict source confirmation means that a primary source establishes the record's facts at a
> completed-realization stage; it is a statement about the record, not a claim that the event
> cleared any materiality threshold. One of the two, a completed subsidiary asset
> acquisition, was disclosed by the issuer as falling below its own disclosure threshold
> measured against consolidated assets, so the underlying transaction is confirmed while its
> economic materiality to the listed parent remains an explicit interpretation.

**Evidence.** `FINAL_EVENT_REGISTRY.csv` rows for SMGR/SCC/GULF/THAI;
`scripts/e4_registry.py` lines 10–11, 96; captured SCC letter CSO S67-174 (SHA-256 verified).

---

## CH-04 — Added: TPIPL episode sensitivity and INTP contrast precision

**Location:** Results, a paragraph after the four-case itemize block; plus one clause inside the
INTP item; plus a sixth item in Limitations.
**Type:** Addition + wording precision. **Author approval required: yes.**

**Rationale.** Two same-day TPIPL Supreme Court judgments share a **bitwise identical**
82-observation price path (verified: identical dates, closes, reference 0.786757 and boundary;
max \|diff\| = 0.0). The cohort is 34 events but 33 distinct price-path episodes. Without
disclosure, a reader would treat one trading window as two independent observations.

**INTP precision fix.** The original said the change is `+9.85 pp` "on five identical dates"
while the full-path paired delta is `+12.67 pp`. Both are correct, but a reader could not tell
which estimand was meant when comparing across the four cases.

**Original INTP item:**
> …shortening the path from 31 to 5 observations; on five identical dates the change is
> $+9.85$\pp.

**Revised:**
> …shortening the path from 31 to 5 observations. On the five identical dates the change is
> $+9.85$\,pp; on the equal-clock prefix it is $+0.93$\,pp, because the two five-observation
> windows then cover different dates.

**Added paragraph:**
> TPIPL contributes two cohort events, Supreme Court judgment 1/2560 and judgments 4/2559 and
> 6/2559, both notified on 21 August 2025. They are distinct legal events with distinct source
> keys and both are retained, but they share one analysis episode and hence one price path: the
> series are identical in all 82 observations, so one window enters the distribution twice. The
> cohort is therefore 34 events but 33 price-path episodes. Reweighting to episodes changes no
> conclusion: median MRL −16.9953 → −16.3866% and Recovery@20 94.1176 → 93.9394%, with
> Recovery@100 and RMST100 unidentifiable either way.

Case numbers cross-checked against `FINAL_EVENT_REGISTRY.csv` `headline` and `source_event_key`
(`TPIPL_CASE_1_2560`, `TPIPL_CASES_4_AND_6_2559`).

**Evidence.** `four_cases_paper_table.csv`; `episode_level_sensitivity.md`;
`reproduced_outputs/episode_vs_event_stats.csv`; `logs/f02_episode_sensitivity_full.json`;
`audit_scripts/bootstrap_verbatim.py` (695/1,305 exact match).

---

## Fit constraint

The released manuscript compiled to **exactly 12 pages with no slack** (`README_COMPILE.md`:
"Expected result: 12 pages"). The four additions therefore had to be paid for by compressing
existing prose. Compressions were made only in the Introduction, Related Work, Methods, the
four-case items and the Discussion; **no finding, number, citation or caveat was removed**.
The episode figures are stated in one sentence rather than a second table because the
two-column table row (`tab:cohort` beside `tab:common`) has no room for a fourth column
without an overfull box.

Verified final state: **12 pages, 0 errors, 0 undefined citations, 0 overfull boxes, 25/25
citations matched to the bibliography, 11/11 `\ref` resolved, braces balanced.**

---

## Typography only

- `$-3.18$\pp{}` → `$-3.18$\,pp{}` and `$+12.53$\pp` → `$+12.53$\,pp` (thin-space before the
  `pp` unit for consistency with the other three cases). No meaning change.

---

## Verified as unchanged

Every other number, table, figure reference, claim and citation is untouched. Confirmed:

| Check | Result |
|---|---|
| Unresolved `\ref` | **none** (11 refs, 12 labels) |
| Citations | **25 used / 25 in bib**, no undeclared, no uncited |
| Environments | itemize 1/1, table 3/3, figure 2/2, tabularx 1/1, equation 3/3, minipage 2/2 |
| Brace balance | **0** |
| All printed values re-verified | **59/59** (`logs/phase4_reconciliation.csv`) |

---

## Claims deliberately NOT strengthened or added

- No causal claim. No performance, profitability or alpha claim.
- No population error rate. No four-market generalization.
- No claim that the 7 unverified events are *wrong* — only that their identity is unverified.
- No new citation introduced; no bibliographic metadata edited.
- No materiality threshold invented for SCC.
- No reclassification of any event.

---

## Author decisions outstanding

1. Whether CH-01 and CH-02 belong in the main text or move to an appendix (space).
2. Whether CH-04's sensitivity table should be a table rather than prose.
3. Whether the SCC qualifier (CH-03) should name the case explicitly (currently anonymous as
   "a completed subsidiary asset acquisition"). Naming it would be more transparent; leaving
   it anonymous avoids singling out one record. **Recommendation: name it**, since the
   registry already does.
