"""Apply policy-permitted language corrections (grammar, articles, punctuation, spelling
consistency, capitalization, abbreviation definition) to the baseline manuscript text.

Baseline: CLAUDE_FULL_AUDIT_20261101T030101/MANUSCRIPT_REVISED_CLEAN.md (the exact source of
MANUSCRIPT_REVISED_CLEAN.docx). Every edit is an exact-match replacement with an expected
count; the script fails if any count differs, so nothing is changed silently.
"""
from __future__ import annotations

import csv
import hashlib
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
BASE_MD = WS.parent / "CLAUDE_FULL_AUDIT_20261101T030101" / "MANUSCRIPT_REVISED_CLEAN.md"

# (section, old, new, expected_count, category, note)
EDITS = [
    # Articles and determiners
    ("Abstract; 9.5; 11 (x2); 13", "95% of reference", "95% of the reference", 5, "Article", "Countable noun 'reference' requires the definite article."),
    ("1 (para 1)", "or remain below reference when observation ends", "or remain below the reference when observation ends", 1, "Article", "Missing definite article."),
    ("7.4", "the price remains above reference,", "the price remains above the reference,", 1, "Article", "Missing definite article."),
    ("Abstract", "and median full-path MRL of −17.60%", "and a median full-path MRL of −17.60%", 1, "Article", "Missing indefinite article."),
    ("3.4", "but the cost is strong external-validity limitation", "but the cost is a strong external-validity limitation", 1, "Article", "Missing indefinite article."),
    ("4.3", "The final audit records outcome N equal to zero", "The final audit records an outcome N of zero", 1, "Article/idiom", "Missing article; 'records … equal to zero' is ungrammatical."),
    ("5.3", "rows labelled as rights events in final technical MAIN remain", "rows labeled as rights events in the final technical MAIN cohort remain", 1, "Article", "Missing article and head noun; spelling harmonized (see below)."),
    ("7.2", "It is not conventional running-peak maximum drawdown", "It is not a conventional running-peak maximum drawdown", 1, "Article", "Missing indefinite article."),
    ("8", "It requires an audited canonical primary, valid point-in-time event and security, deterministic effective session, permitted price series, strictly pre-event reference within",
     "It requires an audited canonical primary, a valid point-in-time event and security, a deterministic effective session, a permitted price series, a strictly pre-event reference within", 1, "Article", "Parallel list items lacked articles."),
    ("11", "without the market calendar and security’s actual observation pattern", "without the market calendar and the security’s actual observation pattern", 1, "Article", "Missing definite article."),
    ("13", "1 June 2026 depending on market,", "1 June 2026, depending on the market,", 1, "Article/punctuation", "Missing article; comma before participial phrase."),
    # Prepositions
    ("2; 7.4 (x2)", "with observed duration at least", "with observed duration of at least", 3, "Preposition", "'duration at least H' lacks the preposition."),
    # Punctuation
    ("3.3", "For this final recent design the periods are", "For this final recent design, the periods are", 1, "Punctuation", "Comma after introductory phrase."),
    ("11", "For these paths \"recovery\" is a statement", "For these paths, \"recovery\" is a statement", 1, "Punctuation", "Comma after introductory phrase."),
    ("10.2", "rather than a suspension of the issuer's shares; one of these ten is a re-posted duplicate of a VGI notice published three days earlier; one Vietnamese event",
     "rather than a suspension of the issuer's shares (one of these ten is a re-posted duplicate of a VGI notice published three days earlier); one Vietnamese event", 1,
     "Punctuation", "The duplicate note was punctuated as a separate item of the flag list, which made the list read as six categories; parentheses mark it as a sub-note of the warrant item."),
    # Wording defects (idiom), meaning unchanged
    ("10.2", "With that boundary, excluding the 18 flagged events", "With that qualification, excluding the 18 flagged events", 1, "Idiom", "'With that boundary' is unidiomatic; 'qualification' preserves the meaning."),
    ("9 (intro)", "Percentages are rounded to two decimals in tables and prose.", "Percentages are rounded to two decimal places in tables and prose.", 1, "Idiom", "'two decimals' → 'two decimal places'."),
    ("6.1", "the market’s local timezone", "the market’s local time zone", 1, "Spelling", "Standard English spelling; IANA identifiers left unchanged."),
    # Country names used as adjectives
    ("4.1", "11 Indonesia, two Malaysia, 36 Thailand, and 58 Vietnam.", "11 from Indonesia, two from Malaysia, 36 from Thailand, and 58 from Vietnam.", 1, "Grammar", "Country nouns used as count modifiers."),
    ("10.1", "three Indonesia, one Malaysia, two Thailand, and 10 Vietnam.", "three Indonesian, one Malaysian, two Thai, and 10 Vietnamese events.", 1, "Grammar", "Country nouns used as count modifiers."),
    ("2", "and twelve securities contribute recurrent events", "and 12 securities contribute recurrent events", 1, "Number style", "Mixed numeral/word for counts in one sentence."),
    # Spelling consistency (manuscript otherwise uses American -ize and 'labeled')
    ("1, 4.4", "rows labelled as rights events", "rows labeled as rights events", 2, "Spelling consistency", "Harmonized to American spelling used elsewhere ('labeled', 'canonicalization')."),
    ("1", "adds a clearly labelled post-hoc", "adds a clearly labeled post-hoc", 1, "Spelling consistency", "As above."),
    ("1, 11", "mislabelled", "mislabeled", 2, "Spelling consistency", "As above."),
    # Abbreviations used before definition in the body
    ("1 (para 2)", "Point-in-time and survivorship concerns", "Point-in-time (PIT) and survivorship concerns", 1, "Abbreviation", "'PIT' used in Table 1 and Section 4 heading without definition."),
    ("1 (para 7)", "because MRL is not truncated at recovery", "because maximum reference-relative loss (MRL) is not truncated at recovery", 1, "Abbreviation", "First body use of MRL; abstract definitions do not carry into the body."),
    ("2", "the Kaplan–Meier product-limit estimator provides", "the Kaplan–Meier (KM) product-limit estimator provides", 1, "Abbreviation", "'KM' used in tables without definition."),
    ("2", "Restricted mean survival time supplies a complementary duration summary.", "Restricted mean survival time (RMST) supplies a complementary duration summary.", 1, "Abbreviation", "'RMST100' used without defining RMST."),
    ("Abstract", "(pointwise 95% CI, 79.28%–95.54%)", "(pointwise 95% confidence interval, 79.28%–95.54%)", 1, "Abbreviation", "Abstract abbreviation spelled out on first use."),
    ("9 (intro)", "approximate pointwise 95% confidence intervals (Section 7.7)", "approximate pointwise 95% confidence intervals (CIs; Section 7.7)", 1, "Abbreviation", "'CI' used from Table 5 onward without definition in the body."),
    # Heading capitalization (LNCS: title case; previously inconsistent between levels)
    ("3.1", "## 3.1 Event-entry window and market branches", "## 3.1 Event-Entry Window and Market Branches", 1, "Capitalization", "Heading case harmonized (title case, as in first-level headings)."),
    ("3.2", "## 3.2 Disclosure evidence sources", "## 3.2 Disclosure Evidence Sources", 1, "Capitalization", "As above."),
    ("3.3", "## 3.3 Definition of a terminal security-period cell", "## 3.3 Definition of a Terminal Security-Period Cell", 1, "Capitalization", "As above."),
    ("3.4", "## 3.4 Why Malaysia uses 10 securities and Vietnam 43", "## 3.4 Why Malaysia Uses 10 Securities and Vietnam 43", 1, "Capitalization", "As above."),
    ("4.1", "## 4.1 Primary-shock definition and canonicalization", "## 4.1 Primary-Shock Definition and Canonicalization", 1, "Capitalization", "As above."),
    ("4.2", "## 4.2 Multilingual semantic bridge", "## 4.2 Multilingual Semantic Bridge", 1, "Capitalization", "As above."),
    ("4.3", "## 4.3 Outcome firewall", "## 4.3 Outcome Firewall", 1, "Capitalization", "As above."),
    ("4.4", "## 4.4 Post-freeze audit of registry classification", "## 4.4 Post-Freeze Audit of Registry Classification", 1, "Capitalization", "As above."),
    ("5.1", "## 5.1 Permitted price sources", "## 5.1 Permitted Price Sources", 1, "Capitalization", "As above."),
    ("5.2", "## 5.2 Reference-price construction", "## 5.2 Reference-Price Construction", 1, "Capitalization", "As above."),
    ("5.3", "## 5.3 Corporate-action screening", "## 5.3 Corporate-Action Screening", 1, "Capitalization", "As above."),
    ("5.4", "## 5.4 Stale prices during suspension", "## 5.4 Stale Prices during Suspension", 1, "Capitalization", "As above (prepositions lower case)."),
    ("6.1", "## 6.1 Market-local session mapping", "## 6.1 Market-Local Session Mapping", 1, "Capitalization", "As above."),
    ("6.2", "## 6.2 Next-primary ordering and contamination boundary", "## 6.2 Next-Primary Ordering and Contamination Boundary", 1, "Capitalization", "As above."),
    ("6.3", "## 6.3 Administrative censoring rule", "## 6.3 Administrative Censoring Rule", 1, "Capitalization", "As above."),
    ("6.4", "## 6.4 Event entry versus outcome follow-up", "## 6.4 Event Entry versus Outcome Follow-Up", 1, "Capitalization", "As above."),
    ("7.1", "## 7.1 One path, four distinct questions", "## 7.1 One Path, Four Distinct Questions", 1, "Capitalization", "As above."),
    ("7.2", "## 7.2 Resistance: maximum reference-relative loss", "## 7.2 Resistance: Maximum Reference-Relative Loss", 1, "Capitalization", "As above."),
    ("7.3", "## 7.3 Deterioration: time to first bottom", "## 7.3 Deterioration: Time to First Bottom", 1, "Capitalization", "As above."),
    ("7.4", "## 7.4 Recovery: first passage to reference", "## 7.4 Recovery: First Passage to the Reference", 1, "Capitalization/article", "As above; article added."),
    ("7.5", "## 7.5 Restricted mean not-yet-recovered time", "## 7.5 Restricted Mean Not-Yet-Recovered Time", 1, "Capitalization", "As above."),
    ("7.6", "## 7.6 Stability and relapse", "## 7.6 Stability and Relapse", 1, "Capitalization", "As above."),
    ("9.5", "## 9.5 Stability / Relapse", "## 9.5 Stability and Relapse", 1, "Consistency", "Slash replaced; heading now matches Section 7.6."),
    ("10.1", "## 10.1 Prespecified cohort sensitivities", "## 10.1 Prespecified Cohort Sensitivities", 1, "Capitalization", "As above."),
    ("10.2", "## 10.2 Post-hoc audit sensitivity", "## 10.2 Post-Hoc Audit Sensitivity", 1, "Capitalization", "As above."),
]


def main() -> None:
    text = BASE_MD.read_text(encoding="utf-8")
    marked = text
    log = []
    for section, old, new, n, cat, note in EDITS:
        found = text.count(old)
        if found != n:
            raise SystemExit(f"Expected {n} occurrence(s), found {found}: {old[:70]!r}")
        text = text.replace(old, new)
        marked = marked.replace(old, new)
        log.append({"section": section, "category": cat, "original": old, "corrected": new, "occurrences": n, "rationale": note})
    out = WS / "work"
    out.mkdir(exist_ok=True)
    (out / "GRAMMAR_CORRECTED_MANUSCRIPT.md").write_text(text, encoding="utf-8")
    with open(out / "language_edits.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(log[0]))
        w.writeheader(); w.writerows(log)
    sha = lambda b: hashlib.sha256(b).hexdigest()
    print(f"baseline sha256 {sha(BASE_MD.read_bytes())}")
    print(f"edits={len(EDITS)} replacements={sum(e[3] for e in EDITS)} words_before={len(BASE_MD.read_text(encoding='utf-8').split())} words_after={len(text.split())}")


if __name__ == "__main__":
    main()
