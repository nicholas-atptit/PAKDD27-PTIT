# Final Editorial Verdict: PAKDD 2027 (Applied Data Science Track)

**Manuscript:** *Post-Shock Price Paths and Recovery in Four ASEAN Equity-Market Samples, January 2024–1 June 2026*

**Baseline:** `CLAUDE_FULL_AUDIT_20261101T030101/MANUSCRIPT_REVISED_CLEAN.docx` (unchanged).

**Review date:** 1 November 2026. The submission deadline is 20 November 2026, AoE.

## FINAL READINESS STATUS: **NOT SUBMISSION-READY**

Four independent blockers apply; any one alone prevents submission.

1. **Generative-AI policy.** The text is substantially AI-generated and AI-rewritten. PAKDD permits generative AI only "for grammatical error correction".
2. **Format.** The paper is 28 pages against a 12-page limit, the abstract is 369 words against 200, and the Springer LNCS template is not used.
3. **Unverified concurrent-submission status.** An APFM journal package of this paper exists, there are unknown "JED" submissions, and the sibling paper P3 shares 42/57 outcome IDs.
4. **Weak track fit.** There are no baselines, no practical outcomes, and the data-science components are not evaluated.

## 1. Grammar and language correction status: **DONE (within policy)**

- 55 correction rules / 63 replacements: articles, a preposition, punctuation, spelling consistency, number style, abbreviation definitions, and heading capitalization (`LANGUAGE_CORRECTION_LOG.md`).
- Invariance is verified (`work/INVARIANCE_CHECK.json`). All 8 equations, 83 citation markers, 67 table rows, and the reference list are identical. The only numeric-token change is "twelve" → "12".
- `GRAMMAR_CORRECTED_HIGHLIGHTED.docx` is a **native Word Track Changes** comparison: 135 revisions by "Language corrections", no formatting revisions. Every revision maps to a logged rule.
- Both PDFs have 28 pages and embedded fonts. The markup PDF shows the revisions inline.
- Ten wording issues need the authors to clarify meaning; changing them would exceed grammar correction (`LANGUAGE_CORRECTION_LOG.md`).

## 2. Remaining substantive writing defects (author action; not implemented)

- **Repetition.** Stale THAI prices are mentioned in 10 sections, sample asymmetry in 9, causal/trading disclaimers in 6, and dependence in 6. "Frozen" appears about 95 times.
- **Results ↔ Discussion ↔ Limitations restate one another.** There are 16 separate limitations.
- **Defensive and formulaic sentences**, for example "The scientifically relevant statement is precise:" and "This identity is a design fact…".
- **Release and audit engineering in the scientific text:** §4.3 ¶2, §7.7, captions of Figures 3–4, and the Data and Reproducibility Statement.
- **Unexecuted models (Cox/AFT)** are discussed in three places.
- **Registry wording overstates validity**, contradicting §4.4:
  - "the audited registry" (§8 ¶1);
  - "an audited canonical primary" (§8 ¶2);
  - "107 canonical primary shocks" (§4.1 ¶2);
  - "a later validated same-security primary shock" (§1 ¶6);
  - "All validated primaries" (§6.2 ¶1);
  - "an audited disclosure" (§2 ¶1).
- **Directional terms** ("Post-Shock", "Resistance", "Deterioration") for unsigned events.
- **Cross-references.** Only 2 of 10 tables and none of the 4 figures are cited in the text.

Plan: `AUTHOR_REVISION_REQUIRED.md`.

## 3. Scientific integrity blockers (from the previous audit; still open)

- The registry has not been human re-adjudicated. 18 of the 57 outcome events carry objective defects (stale prices, warrant-expiry notices, duplicate, family mislabel, unflagged rights issue). About 38 of the 41 rights-labeled rows are insider or related-party rights-trading notices.
- There is no trading-activity screen on the price panel.
- First-passage "recovery" is dominated by paths never observed below the reference (31/57).
- KM intervals ignore issuer dependence (33 securities; 12 with recurrent events).
- The 39-event analysis is exploratory and does not correct MAIN.

The current manuscript discloses all of these correctly. No discrepancy against the verified ledger was found in this pass; the outcome numbers are unchanged.

## 4. Venue-fit assessment: **WEAK FIT**

A descriptive financial event study using standard Kaplan–Meier/RMST methods on one dataset is at risk of the CFP's explicit exclusion: "Merely applying an existing method to a real-world dataset is insufficient." The paper has no baselines and no practical-outcome evidence, and the multilingual registry pipeline, its most data-science-relevant component, has no error measurement. A conditional fit would require reframing it as a measured failure analysis, with new human annotation, panel-wide stale-price prevalence, and baselines (`PAKDD_TRACK_FIT_ASSESSMENT.md` §3).

## 5. Formatting compliance: **FAIL**

Violations: page limit, abstract length, LNCS template, unnumbered equations, IEEE citation and reference style, non-consecutive table numbering (3B, 7A–7C), raster figures below the 800 dpi line-art requirement, and missing cross-references.

Passes: anonymity of the text and metadata (after scrubbing the Word user name from the comparison file), complete reference–citation correspondence, and caption placement.

See `PAKDD_SUBMISSION_COMPLIANCE.md`.

## 6. Human revision requirements (summary)

1. Decide the framing and track (or another venue).
2. Resolve AI-policy eligibility with the chairs, then write the paper in the authors' own words.
3. Confirm concurrent-submission status and overlap with P3 and the APFM package.
4. If staying with PAKDD ADS: do the new empirical work (classification error rates, stale-price prevalence, baselines, prespecified dependence-aware uncertainty).
5. Compress to 12 LNCS pages following `PAKDD_12_PAGE_COMPRESSION_PLAN.md`.
6. Re-typeset in the LNCS template, number the equations, convert citations and references, regenerate the figures as vector, renumber the tables, and add cross-references.
7. Re-run the anonymity checks on the final PDF and complete the CMT AI disclosure.

## 7. Eligibility and disclosure concerns

- **Generative AI:** disclosure is mandatory, and permitted use is grammar only. Prior substantive AI drafting must be disclosed and discussed with the chairs, never concealed.
- **Concurrent submission:** this is prohibited. Status is unverified (APFM, "JED").
- **Overlap with a sibling paper:** P3 shares 42/57 outcome events.
- **In-person attendance** is required.

## Deliverables

All in `K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_FINAL_EDITORIAL_REVIEW_20261101T034752\`:

| File | Content |
|---|---|
| `GRAMMAR_CORRECTED_MANUSCRIPT.docx` / `.pdf` | Grammar-corrected manuscript; not submission-ready |
| `GRAMMAR_CORRECTED_HIGHLIGHTED.docx` / `.pdf` | Native Track Changes against the baseline |
| `LANGUAGE_CORRECTION_LOG.md` | |
| `AUTHOR_REVISION_REQUIRED.md` | |
| `PAKDD_TRACK_FIT_ASSESSMENT.md` | |
| `PAKDD_12_PAGE_COMPRESSION_PLAN.md` | |
| `PAKDD_SUBMISSION_COMPLIANCE.md` | |
| `FINAL_EDITORIAL_VERDICT.md` | This file |
| `evidence/official_pages/` | Archived PAKDD and Springer pages |
| `scripts/` | Correction, build, and invariance scripts |
| `work/` | Corrected Markdown, edit table, theme matrix, invariance check |
