# Language Correction Log

**Baseline:** `CLAUDE_FULL_AUDIT_20261101T030101/MANUSCRIPT_REVISED_CLEAN.docx`, built from `MANUSCRIPT_REVISED_CLEAN.md` (SHA-256 `f36f6c99…b079`).

**Output:** `GRAMMAR_CORRECTED_MANUSCRIPT.docx/.pdf`. The tracked-changes record is `GRAMMAR_CORRECTED_HIGHLIGHTED.docx/.pdf`, a native Word comparison with 135 revisions attributed to "Language corrections".

**Scope:** grammar, articles, prepositions, punctuation, spelling consistency, number style, capitalization, and definition of abbreviations already in use. No claim, number, equation, citation, table value, or figure was changed.

**Method:** every correction is an exact-match replacement with an asserted occurrence count (`scripts/apply_language_corrections.py`). Every Word revision was matched to an entry below, and the comparison contains no formatting-only revisions.

**Totals:** 55 correction rules, 63 replacements.

**By category:** Capitalization 23; Article 9; Abbreviation 6; Punctuation 3; Spelling consistency 3; Idiom 2; Grammar 2; Article/idiom 1; Article/punctuation 1; Preposition 1; Spelling 1; Number style 1; Capitalization/article 1; Consistency 1.

## Corrections applied

| # | Section | Category | Original | Corrected | n | Rationale |
|---|---|---|---|---|---|---|
| 1 | Abstract; 9.5; 11 (x2); 13 | Article | 95% of reference | 95% of the reference | 5 | Countable noun 'reference' requires the definite article. |
| 2 | 1 (para 1) | Article | or remain below reference when observation ends | or remain below the reference when observation ends | 1 | Missing definite article. |
| 3 | 7.4 | Article | the price remains above reference, | the price remains above the reference, | 1 | Missing definite article. |
| 4 | Abstract | Article | and median full-path MRL of −17.60% | and a median full-path MRL of −17.60% | 1 | Missing indefinite article. |
| 5 | 3.4 | Article | but the cost is strong external-validity limitation | but the cost is a strong external-validity limitation | 1 | Missing indefinite article. |
| 6 | 4.3 | Article/idiom | The final audit records outcome N equal to zero | The final audit records an outcome N of zero | 1 | Missing article; 'records … equal to zero' is ungrammatical. |
| 7 | 5.3 | Article | rows labelled as rights events in final technical MAIN remain | rows labeled as rights events in the final technical MAIN cohort remain | 1 | Missing article and head noun; spelling harmonized (see below). |
| 8 | 7.2 | Article | It is not conventional running-peak maximum drawdown | It is not a conventional running-peak maximum drawdown | 1 | Missing indefinite article. |
| 9 | 8 | Article | It requires an audited canonical primary, valid point-in-time event and security, deterministic effective session, permitted price series… | It requires an audited canonical primary, a valid point-in-time event and security, a deterministic effective session, a permitted price … | 1 | Parallel list items lacked articles. |
| 10 | 11 | Article | without the market calendar and security’s actual observation pattern | without the market calendar and the security’s actual observation pattern | 1 | Missing definite article. |
| 11 | 13 | Article/punctuation | 1 June 2026 depending on market, | 1 June 2026, depending on the market, | 1 | Missing article; comma before participial phrase. |
| 12 | 2; 7.4 (x2) | Preposition | with observed duration at least | with observed duration of at least | 3 | 'duration at least H' lacks the preposition. |
| 13 | 3.3 | Punctuation | For this final recent design the periods are | For this final recent design, the periods are | 1 | Comma after introductory phrase. |
| 14 | 11 | Punctuation | For these paths "recovery" is a statement | For these paths, "recovery" is a statement | 1 | Comma after introductory phrase. |
| 15 | 10.2 | Punctuation | rather than a suspension of the issuer's shares; one of these ten is a re-posted duplicate of a VGI notice published three days earlier; … | rather than a suspension of the issuer's shares (one of these ten is a re-posted duplicate of a VGI notice published three days earlier);… | 1 | The duplicate note was punctuated as a separate item of the flag list, which made the list read as six categories; parentheses mark it as a sub-note of the warrant item. |
| 16 | 10.2 | Idiom | With that boundary, excluding the 18 flagged events | With that qualification, excluding the 18 flagged events | 1 | 'With that boundary' is unidiomatic; 'qualification' preserves the meaning. |
| 17 | 9 (intro) | Idiom | Percentages are rounded to two decimals in tables and prose. | Percentages are rounded to two decimal places in tables and prose. | 1 | 'two decimals' → 'two decimal places'. |
| 18 | 6.1 | Spelling | the market’s local timezone | the market’s local time zone | 1 | Standard English spelling; IANA identifiers left unchanged. |
| 19 | 4.1 | Grammar | 11 Indonesia, two Malaysia, 36 Thailand, and 58 Vietnam. | 11 from Indonesia, two from Malaysia, 36 from Thailand, and 58 from Vietnam. | 1 | Country nouns used as count modifiers. |
| 20 | 10.1 | Grammar | three Indonesia, one Malaysia, two Thailand, and 10 Vietnam. | three Indonesian, one Malaysian, two Thai, and 10 Vietnamese events. | 1 | Country nouns used as count modifiers. |
| 21 | 2 | Number style | and twelve securities contribute recurrent events | and 12 securities contribute recurrent events | 1 | Mixed numeral/word for counts in one sentence. |
| 22 | 1, 4.4 | Spelling consistency | rows labelled as rights events | rows labeled as rights events | 2 | Harmonized to American spelling used elsewhere ('labeled', 'canonicalization'). |
| 23 | 1 | Spelling consistency | adds a clearly labelled post-hoc | adds a clearly labeled post-hoc | 1 | As above. |
| 24 | 1, 11 | Spelling consistency | mislabelled | mislabeled | 2 | As above. |
| 25 | 1 (para 2) | Abbreviation | Point-in-time and survivorship concerns | Point-in-time (PIT) and survivorship concerns | 1 | 'PIT' used in Table 1 and Section 4 heading without definition. |
| 26 | 1 (para 7) | Abbreviation | because MRL is not truncated at recovery | because maximum reference-relative loss (MRL) is not truncated at recovery | 1 | First body use of MRL; abstract definitions do not carry into the body. |
| 27 | 2 | Abbreviation | the Kaplan–Meier product-limit estimator provides | the Kaplan–Meier (KM) product-limit estimator provides | 1 | 'KM' used in tables without definition. |
| 28 | 2 | Abbreviation | Restricted mean survival time supplies a complementary duration summary. | Restricted mean survival time (RMST) supplies a complementary duration summary. | 1 | 'RMST100' used without defining RMST. |
| 29 | Abstract | Abbreviation | (pointwise 95% CI, 79.28%–95.54%) | (pointwise 95% confidence interval, 79.28%–95.54%) | 1 | Abstract abbreviation spelled out on first use. |
| 30 | 9 (intro) | Abbreviation | approximate pointwise 95% confidence intervals (Section 7.7) | approximate pointwise 95% confidence intervals (CIs; Section 7.7) | 1 | 'CI' used from Table 5 onward without definition in the body. |
| 31 | 3.1 | Capitalization | ## 3.1 Event-entry window and market branches | ## 3.1 Event-Entry Window and Market Branches | 1 | Heading case harmonized (title case, as in first-level headings). |
| 32 | 3.2 | Capitalization | ## 3.2 Disclosure evidence sources | ## 3.2 Disclosure Evidence Sources | 1 | As above. |
| 33 | 3.3 | Capitalization | ## 3.3 Definition of a terminal security-period cell | ## 3.3 Definition of a Terminal Security-Period Cell | 1 | As above. |
| 34 | 3.4 | Capitalization | ## 3.4 Why Malaysia uses 10 securities and Vietnam 43 | ## 3.4 Why Malaysia Uses 10 Securities and Vietnam 43 | 1 | As above. |
| 35 | 4.1 | Capitalization | ## 4.1 Primary-shock definition and canonicalization | ## 4.1 Primary-Shock Definition and Canonicalization | 1 | As above. |
| 36 | 4.2 | Capitalization | ## 4.2 Multilingual semantic bridge | ## 4.2 Multilingual Semantic Bridge | 1 | As above. |
| 37 | 4.3 | Capitalization | ## 4.3 Outcome firewall | ## 4.3 Outcome Firewall | 1 | As above. |
| 38 | 4.4 | Capitalization | ## 4.4 Post-freeze audit of registry classification | ## 4.4 Post-Freeze Audit of Registry Classification | 1 | As above. |
| 39 | 5.1 | Capitalization | ## 5.1 Permitted price sources | ## 5.1 Permitted Price Sources | 1 | As above. |
| 40 | 5.2 | Capitalization | ## 5.2 Reference-price construction | ## 5.2 Reference-Price Construction | 1 | As above. |
| 41 | 5.3 | Capitalization | ## 5.3 Corporate-action screening | ## 5.3 Corporate-Action Screening | 1 | As above. |
| 42 | 5.4 | Capitalization | ## 5.4 Stale prices during suspension | ## 5.4 Stale Prices during Suspension | 1 | As above (prepositions lower case). |
| 43 | 6.1 | Capitalization | ## 6.1 Market-local session mapping | ## 6.1 Market-Local Session Mapping | 1 | As above. |
| 44 | 6.2 | Capitalization | ## 6.2 Next-primary ordering and contamination boundary | ## 6.2 Next-Primary Ordering and Contamination Boundary | 1 | As above. |
| 45 | 6.3 | Capitalization | ## 6.3 Administrative censoring rule | ## 6.3 Administrative Censoring Rule | 1 | As above. |
| 46 | 6.4 | Capitalization | ## 6.4 Event entry versus outcome follow-up | ## 6.4 Event Entry versus Outcome Follow-Up | 1 | As above. |
| 47 | 7.1 | Capitalization | ## 7.1 One path, four distinct questions | ## 7.1 One Path, Four Distinct Questions | 1 | As above. |
| 48 | 7.2 | Capitalization | ## 7.2 Resistance: maximum reference-relative loss | ## 7.2 Resistance: Maximum Reference-Relative Loss | 1 | As above. |
| 49 | 7.3 | Capitalization | ## 7.3 Deterioration: time to first bottom | ## 7.3 Deterioration: Time to First Bottom | 1 | As above. |
| 50 | 7.4 | Capitalization/article | ## 7.4 Recovery: first passage to reference | ## 7.4 Recovery: First Passage to the Reference | 1 | As above; article added. |
| 51 | 7.5 | Capitalization | ## 7.5 Restricted mean not-yet-recovered time | ## 7.5 Restricted Mean Not-Yet-Recovered Time | 1 | As above. |
| 52 | 7.6 | Capitalization | ## 7.6 Stability and relapse | ## 7.6 Stability and Relapse | 1 | As above. |
| 53 | 9.5 | Consistency | ## 9.5 Stability / Relapse | ## 9.5 Stability and Relapse | 1 | Slash replaced; heading now matches Section 7.6. |
| 54 | 10.1 | Capitalization | ## 10.1 Prespecified cohort sensitivities | ## 10.1 Prespecified Cohort Sensitivities | 1 | As above. |
| 55 | 10.2 | Capitalization | ## 10.2 Post-hoc audit sensitivity | ## 10.2 Post-Hoc Audit Sensitivity | 1 | As above. |

## Checked and deliberately not changed

- **"an RMST", "an RMST100":** correct; the abbreviation is read letter by letter.
- **Tense:** the Abstract uses the past tense ("An independent audit reproduced") and the Introduction the present ("reproduces"). This is an accepted convention; I left it.
- **Hyphenation:** attributive forms are hyphenated ("outcome-eligible MAIN events", "right-censored paths", "post-hoc audit sensitivity") and predicative forms are open ("are outcome eligible", "is right censored", "would be post hoc"). This is correct as it stands.
- **"requires that the permitted search space has been resolved":** the indicative is acceptable; I did not impose the American subjunctive.
- **Quotation marks:** straight quotes in the source are converted to typographic quotes by the build (pandoc smart punctuation), so no change is needed.
- **"data show", "the data … do not support":** plural usage is consistent.

## Wording that needs the authors to clarify

These are not grammar errors. Changing them would alter or choose meaning, which is outside grammatical correction under the PAKDD 2027 generative-AI policy, so they are left for the authors.

1. **Abstract, sentence 1, "corporate-disclosure events entered from 1 January 2024":** entered into what? The registry? Over what event-date window? Rephrase so that "entry" is defined.
2. **Abstract and §1, "technical MAIN rules", "STRICT", "MAIN paths":** MAIN and STRICT are cohort labels first defined in §8. Define them at first use or replace them with descriptive names.
3. **"Resistance" (for MRL) and "deterioration" (for time to first bottom), §7:** both carry directional connotations that do not match the definitions (MRL can be zero or positive; events are unsigned). Decide whether to keep these labels.
4. **"Primary shock":** "shock" connotes adverse news, but §4.1 states that the events are unsigned. The authors should decide whether the term, and the title word "Post-Shock", remain appropriate.
5. **Name of the bottom-timing estimand:** "median first-bottom time" (Abstract), "time to first bottom" (§7.3), and "time to the first full-path bottom" (§9.2) are used for the same quantity. Choose one.
6. **Names of the exploratory analysis:** "post-hoc audit sensitivity", "audit sensitivity", and "exploratory sensitivity" all refer to it, and "sensitivity" is used as a noun for "sensitivity analysis" throughout. Choose one form.
7. **Repository vocabulary in the scientific text:**
   - "Terminal" cells, "branch" (for market sample), "retained clock", and "frozen horizon field" (§2 ¶3, §7.4) are internal terms. They are understandable, but reviewers outside the project will find them opaque. In particular, "the frozen horizon field counts…" describes an output column rather than a statistical quantity.
   - "The frozen registry's own sign field" (§4.1) and "the frozen curve file" (§7.7) are file-level references in scientific prose.
8. **Undefined acronyms:** VCI, HOSE, IDX, SET, and SCB. SCB is a ticker. Define them or describe the sources in words.
9. **Overused "frozen":** the word occurs about 95 times. It is not a grammar error, but the repetition is conspicuous, and the authors should decide where it carries meaning.
10. **Formulaic constructions flagged by the review triggers:** each is grammatical but reads as defensive or mechanical.
    - §1 ¶4 "The scientifically relevant statement is precise:"
    - §4.2 ¶3 "The scientifically defensible claim is narrower:"
    - §4.3 ¶2 "The appropriate statement is therefore:"
    - §10.1 "This identity is a design fact, not an empirical robustness victory."
    - §1 ¶5 "The exclusions are scientific boundaries, not evidence that an event did not matter."
    - §10.1 "The manuscript does not treat model nonexecution as missing work"
    - Recommended actions are in `AUTHOR_REVISION_REQUIRED.md`.
