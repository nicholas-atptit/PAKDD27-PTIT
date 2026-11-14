# PAKDD 2027 Submission Compliance

**Sources** (retrieved 1 Nov 2026; verbatim text copies in `evidence/official_pages/`):

- Author's Kit: https://www.pakdd2027.org/pages/calls/authors-kit
- Applied Data Science CFP: https://www.pakdd2027.org/pages/calls/applied
- Important Dates: https://www.pakdd2027.org/pages/dates
- Springer LNCS *Instructions for Authors* (PDF linked from https://link.springer.com/series/558/information-for-authors-and-editors; local copy `evidence/official_pages/springer_download/`)

**Document checked:** `GRAMMAR_CORRECTED_MANUSCRIPT.docx/.pdf`.

**Deadline:** submission is due "Friday, 20 November 2026", 23:59 AoE, on CMT. That is 19 days after this review.

## 1. Requirements checklist

| # | Requirement (official wording) | Status | Evidence / required action |
|---|---|---|---|
| 1 | "limited to 12 pages, including references" (ADS CFP); "no longer than 12 pages, including references, appendices, etc." (Kit) | **VIOLATION** | 28 A4 pages in a non-LNCS layout. See `PAKDD_12_PAGE_COMPRESSION_PLAN.md`. |
| 2 | "Each submitted paper must include an abstract up to 200 words." | **VIOLATION** | 369 words. |
| 3 | "Authors must use the Springer LNCS/LNAI manuscript submission guidelines and formatting template. Usage of other formats may lead to disqualification" | **VIOLATION** | Built with a pandoc A4 template (Times New Roman 11 pt, 2.54 cm margins), not the Springer Word or LaTeX template. Re-typeset in the official template from the Springer LNCS page. |
| 4 | Headings: "Only the first two levels of section headings should be numbered"; capitalized; "refrain from using '0'" (Springer) | **PARTIAL** | Two numbered levels ✓; title case applied in this pass ✓. The LNCS template format is "1 Introduction" (no period after the number), while the current text has "1." The unnumbered "Abstract", "Data and Reproducibility Statement", and "References" headings must follow the template. |
| 5 | "Equations should be numbered for reference … numbers enclosed in parentheses and set on the right margin" (Springer) | **VIOLATION** | 8 display equations, none numbered. They are editable OMML ✓ ("should not be pasted in as figures"). Number them in the template. |
| 6 | Citations: "The reference numbers are given in brackets… Multiple citation: [4-6, 9]" (Springer) | **VIOLATION (style)** | The text uses IEEE forms "\[1\]–\[4\]" and "\[5\], \[6\]". Change to "[1–4]" and "[5,6]". |
| 7 | Reference list format | **VIOLATION (style)** | The list is IEEE style. LaTeX users should use `splncs04` (Springer: "the bibliographic style MathPhySci for computer science" in the current instructions). Word users must follow the template's reference format. DOIs are "strongly encourage[d]" ✓ (present for 15 of 16 scholarly references; [2] has no valid DOI). |
| 8 | "All references cited in the text should be in the list of references and vice versa" (Springer) | **PASS** | All 26 cited; none uncited (previous audit `evidence/COMPLETENESS_CHECK.json`). |
| 9 | Tables and figures numbered consecutively; table captions above, figure captions below; cross-referred in the text (Springer) | **PARTIAL** | Captions are placed correctly ✓. Table numbering "1, 2, 3, **3B**, 4, 5, 6, 7A, 7B, **7C**" is not consecutive Arabic numbering; renumber. Figures 1–4 are consecutive ✓. **Cross-reference gap:** only Table 3B and Table 5 are cited in the running text. Tables 1, 2, 3, 4, 6, 7A, 7B, and 7C, and Figures 1–4, are never referred to ("Figures and Tables should be cross-referred in the text"). Add the references during restructuring (`work/` count, 1 Nov 2026). Springer: "Captions that do not constitute a full sentence, do not have a period." |
| 10 | Image resolution: "Line drawings are to have a resolution of at least 800 dpi (preferably 1200 dpi)"; vector preferred; no lettering below 6 pt | **VIOLATION** | Figures are raster PNGs (Figure 3 and 4 at 200 dpi; Figures 1 and 2 from the frozen release at similar resolution). Re-export as vector PDF or EPS and check font sizes at LNCS width. |
| 11 | "We do not support color in text, tables or in equations" | **PASS** (clean version) | Only the tracked-changes file uses colour. Figure colours must remain legible in greyscale (Springer Remark 1); Figure 3's pink band and the bar colours need checking. |
| 12 | "Keywords" format | **PARTIAL** | "Keywords—" (IEEE). LNCS uses "Keywords: a · b · c". |
| 13 | Double-blind: "Submissions must remove all details identifying the author(s) from the original manuscript." | **PASS (text)**, with caveats | No author names, affiliations, acknowledgements, funding, or self-citations in the text. DOCX `dc:creator` is empty. PDF Author metadata is empty. The Word comparison file had `lastModifiedBy` set to the local Windows user name; this was **removed** from `GRAMMAR_CORRECTED_HIGHLIGHTED.docx`. **Before submission:** (a) export the final PDF from the LNCS template and re-check its Author/Creator fields; (b) the Data and Reproducibility Statement must not contain repository paths, institution names, or non-anonymized links; (c) image descriptions and alt-text contain captions only, with no file paths or names. |
| 14 | "Authors should refer to their prior work in the third person and include all relevant citations." | **ACTION** | No self-citations appear. The sibling paper (P3) shares 49/107 primary IDs and 42/57 outcome IDs, and the APFM journal version of this paper exists. If these are under review or published, they likely must be cited (in the third person) or the overlap disclosed. See §3. |
| 15 | "All papers must be submitted electronically in PDF format only." | **PENDING** | A PDF exists, but only from the non-LNCS layout. |
| 16 | Submission-file metadata and file names | **PASS / ACTION** | File names contain no author names. The PDF Title field is empty; set it to the paper title if the CMT or the template expects it. |
| 17 | "The use of generative AI models must be explicitly disclosed and explained in the submission form." "…may only be employed for grammatical error correction." | **BLOCKER** | See §2. |
| 18 | Concurrent submission (Kit) | **UNVERIFIED BLOCKER** | See §3. |
| 19 | "The author list and order cannot be changed after the paper is submitted." Each author "must have made a substantial contribution… and must take full responsibility" | **ACTION** | Fix the author list before submission; enter it in CMT only, not in the anonymized PDF. |
| 20 | In-person presentation: "at least one author will complete the regular registration and attend the conference" (Wellington, 29 June – 2 July 2027) | **AUTHOR CONFIRMATION** | — |

## 2. Generative-AI policy concern (unresolved; for the authors to raise with the chairs)

**Exact wording** (Author's Kit, "Use of generative AI", retrieved 1 Nov 2026):

> "The use of generative AI models must be explicitly disclosed and explained in the submission form. Such tools do not qualify as authors and may only be employed for grammatical error correction. If generative AI is used at any stage of the paper-writing process, the authors assume full responsibility for all content, including checking for plagiarism and correctness of the entire submission."

The Applied Data Science CFP has no separate AI policy; it refers to the Author's Kit. Nothing in either page grants broader permission.

**Facts relevant to compliance** (from the repository and this conversation):

1. The manuscript's prose descends from programmatically generated text (`scripts/event_recovery/paper_split/p2_final_submission.py`, `manuscript_text()`) and from AI-assisted polishing passes recorded in earlier output folders.
2. On 1 Nov 2026 an AI system (Claude) performed a full scientific audit and **substantively rewrote and extended** the manuscript. It wrote new sections, tables, captions, and arguments (`CLAUDE_FULL_AUDIT_20261101T030101/MANUSCRIPT_CHANGELOG.md`). This goes well beyond grammatical correction.
3. The present pass (also Claude) was limited to grammatical and linguistic correction (`LANGUAGE_CORRECTION_LOG.md`).
4. Separately from writing, AI tools were used in the research pipeline itself (AI-assisted multilingual classification, §4.2). Whether the "paper-writing" restriction covers research tooling is not stated. That use must also be disclosed, since the methodology section already describes it.

**Consequence.** Submitting the current text, or the grammar-corrected version, would very likely conflict with "may only be employed for grammatical error correction". Disclosure alone does not cure this, because the rule restricts *use*, not only *reporting*.

**Required author actions:**

1. Write the submitted prose themselves. Results, numbers, and evidence may be reused.
2. Email the chairs before the deadline to describe the history accurately and ask whether the paper is eligible: Applied Data Science Track chairs at applied@pakdd2027.org (named on the CFP); the program chairs if directed.
3. Disclose all generative-AI use truthfully in the CMT form: research-pipeline use, earlier drafting and polishing, the substantive audit rewrite, and this grammar pass.

Do not conceal or minimize any of it.

## 3. Concurrent-submission and overlap risks (must be verified by the authors)

**Policy:**

> "PAKDD 2027 will not accept any paper that, at the time of submission, is under review for, has already been published in, or has already been accepted for publication in a journal or another venue with formally published proceedings. Authors are also required not to submit their papers to other venues with formal publication during the PAKDD 2027 review period."

**Repository evidence** (not verified externally):

- `THREE_PAPERS_SUBMISSION_READY_FINAL_2026/P4_APFM/` is a complete submission package of this paper for *Asia-Pacific Financial Markets*, a journal. The repository's readiness report marks it "BLOCKED_PENDING_REAL_EVIDENCE". **Whether it was ever submitted, and its current status, are unknown.** If it is under review, PAKDD submission is prohibited until it is withdrawn.
- The same report lists "ALL-JED" requests: "provide receipt/ID/current status" for related submitted versions. These records were not found. The authors must establish whether any version of this work is under review at the venue abbreviated "JED".
- The sibling paper P3 (*Data Science Journal* package) shares 42 of the 57 outcome event IDs with this paper. If P3 is under review or published, this overlap needs a decision: disclose and cite it, or confirm that the papers are sufficiently distinct.
- arXiv: "Papers on arXiv do not violate this rule as long as the submitted paper does not cite them." No arXiv version was found in the repository.

## 4. Items that cannot be cured by editing

- **Generative-AI eligibility** (§2).
- **Concurrent-submission status** (§3).
- **Track fit.** The CFP states "Merely applying an existing method to a real-world dataset is insufficient". See `PAKDD_TRACK_FIT_ASSESSMENT.md`.
