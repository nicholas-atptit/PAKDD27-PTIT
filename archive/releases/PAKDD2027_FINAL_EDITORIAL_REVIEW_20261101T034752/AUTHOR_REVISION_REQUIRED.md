# Author Revision Required

This is a paragraph-level editorial action plan for the human authors. Section numbers refer to `GRAMMAR_CORRECTED_MANUSCRIPT.docx`; "¶n" is the n-th paragraph of a section.

**Implemented vs. recommended.** Only the language corrections in `LANGUAGE_CORRECTION_LOG.md` have been implemented. Nothing in this file has been applied to the manuscript. Under the PAKDD 2027 Author's Kit, generative AI "may only be employed for grammatical error correction" (retrieved 1 Nov 2026). The restructuring, rewriting, and removal decisions below must therefore be made and executed by the authors.

Action codes: **RETAIN** · **CONDENSE** · **MERGE** · **MOVE→RS** (move to a short reproducibility/data statement) · **MOVE→SUPP** (supplementary material, if the chairs allow it; see compliance report) · **REMOVE?** (author-led removal candidate) · **RECONSIDER** (framing decision) · **AUTHOR-WRITE** (text must be written by the authors).

---

## 0. Authorship of the current text (blocking, read first)

The current prose was not written by the authors in the sense required by the PAKDD policy.

- The baseline manuscript descends from text generated programmatically (`scripts/event_recovery/paper_split/p2_final_submission.py`, function `manuscript_text()`) and polished in AI-assisted passes.
- The previous audit (`CLAUDE_FULL_AUDIT_20261101T030101`) was performed by an AI system (Claude). That audit wrote new substantive text, including:
  - §4.4, §5.4, and §10.2 in full;
  - the rewritten §7.7;
  - Tables 3B and 7C;
  - the new captions for Figures 3–4;
  - new paragraphs or sentences in the Abstract, §1, §2, §3, §6, §8, §9, §11, §12, §13, and the Data and Reproducibility Statement.
- Those additions are the yellow spans in `CLAUDE_FULL_AUDIT_20261101T030101/MANUSCRIPT_REVISED_HIGHLIGHTED.docx`.

**AUTHOR-WRITE (all sections).** The authors must produce the submitted text themselves. The audit's findings, numbers, and the evidence files can be used, because those are research results. The prose must be the authors' own. Raise the question with the chairs (see `PAKDD_SUBMISSION_COMPLIANCE.md` §5) before submitting, and disclose the AI involvement truthfully in the CMT form.

---

## 1. Unnecessary or misplaced narrative (§2.1 of the brief)

| Location (opening words) | Content type | Essential? | Action |
|---|---|---|---|
| Abstract, sentences 3 and 8 ("Before any post-event outcome statistic…"; "An independent audit reproduced…") | Firewall procedure; audit narrative | The firewall is a design feature worth one clause. The audit narrative is release logistics. | **CONDENSE** to one clause each. The abstract must fall from 369 to ≤200 words (compliance blocker). |
| §1 ¶4 ("The outcome firewall protects the ordering of decisions…") | Procedure and defensive wording | Partly. The idea that the cohort was fixed before outcomes is essential; the extended justification is not. | **CONDENSE** to 1–2 sentences; give the detail once in §4.3. |
| §1 ¶8 ("A further contribution is negative and methodological…") | Audit as contribution | Only if the paper is reframed as a data-quality/failure study (see track-fit assessment). | **RECONSIDER**, then **AUTHOR-WRITE**. |
| §1 ¶9 ("The remainder of the paper…"), sentence "Repository lineage and software-release history are kept outside…" | Meta-statement about the repository | No | **REMOVE?** |
| §2 ¶3, last two sentences ("In this discrete valid-observation clock, the frozen horizon field counts…") | Output-column semantics | Needed once, but in Methods | **MOVE** to §7.4 (already repeated there); delete from §2. |
| §3.2 ¶1 ("…evidence architecture actually frozen in the release…") | Release vocabulary | The sources are essential; the release wording is not. | **CONDENSE**. |
| §4.2 ¶2 ("The validation architecture includes independent paths and adversarial challenge roles…") | Pipeline description | A one-sentence summary is essential; the role mechanics are not. | **CONDENSE**; **MOVE→SUPP** for detail. |
| §4.3 ¶2, last three sentences ("The firewall is enforced by the pipeline's seal… Version-control history… The firewall also governs…") | Software chronology and provenance | Belongs to reproducibility, not the scientific argument. Do not delete the disclosure that chronology is internally attested. | **MOVE→RS**. |
| §5.1 ¶2 ("Provider semantics are not assumed interchangeable…") | Data-provider caveat | Yes (affects measurement) | **CONDENSE** (it repeats §12 "Ninth"). |
| §6.1 ¶1 ("These cutoffs are fixed inputs to the audited timing policy…") | Defensive clarification | Partly | **CONDENSE**. |
| §7.2 ¶3 ("This definition resolves a potentially consequential interpretation error. A loss scan that stopped at first recovery would contradict the frozen executable equation…") | Code–equation parity narrative | The content (MRL is not truncated at recovery) is essential and already in §7.2 ¶2. | **REMOVE?** this paragraph's code reference. |
| §7.7 ("An audit of the frozen curve file found that the routine collapses the interval…") | Software defect report | The interval definition and the independence caveat are essential. The bug history is reproducibility material. | **RETAIN** the definition and caveats; **MOVE→RS** the defect history. Must not be dropped entirely: it explains why the intervals differ from the frozen file. |
| §9.3 ¶3, last sentence ("…the frozen curve file reports a zero-width interval at observation 60…") | Software defect | As above | **MOVE→RS**. |
| §9.4 Figure 3 caption, last sentence ("The figure is regenerated… the earlier rendering showed an interval that vanished…") | Figure version history | No | **REMOVE?** from the caption; keep in RS. |
| §10.1 ¶4 ("The frozen rights-excluded sensitivity is identical to MAIN…") | Defensive explanation | No: an analysis identical by construction need not be reported. | **REMOVE?** |
| §10.1 ¶5 ("The model-adequacy audit records 12 securities… The manuscript does not treat model nonexecution as missing work…") | Description of what was not done | One sentence saying no regression models were fitted, and why, is useful. | **CONDENSE** to one sentence; drop the self-defence. |
| Data and Reproducibility Statement ¶1–2 | Release/audit inventory | Required in some form (the ADS CFP encourages reproducibility) | **CONDENSE** to a short anonymized statement; for double-blind, do not name repository paths or internal audit directories. |

## 2. Repetition map (§2.2 of the brief): where each point should live

Counts are from `work/section_theme_matrix.txt`.

| Recurring point | Current locations (mentions) | Principal home | Elsewhere |
|---|---|---|---|
| **Stale THAI prices** | Abstract (2), §1 (2), §2 (2), §5.4 (11 incl. §5), §8 (3), §9 (7), §10 (7), §11 (1), §12 (2), Data stmt (1) | §5.4 (data integrity) **and** the §10.2 sensitivity row | Abstract: one clause. Results: "(see §5.4)". Delete from §2 ¶2 last sentence, §11 ¶7 last sentence, §12 "Ninth" last sentence, and §12 "Twelfth". |
| **Unsigned events / "recovery ≠ repaired loss"** | §1 ¶7, §4.1 ¶1, §7.4 ¶2, §8 ¶6 + Table 3B, §9.3 ¶2, §11 ¶2, §12 "Fifteenth", §13 ¶2 | §7.4 (definition) and §11 ¶2 (interpretation) | §9.3 ¶2: keep the number (31/57). §1 ¶7, §12 "Fifteenth", §13: one clause or delete. |
| **First-observation recovery (31/57)** | Abstract, §6.1 ¶3, §7.4, §9.3 ¶2, §10.2 (19/39), §11 ¶2, §13 ¶2 | §9.3 ¶2 | §6.1 ¶3: merge into §7.4. §13: single clause. |
| **Asymmetric / observability-selected samples** | Abstract (4), §1 ¶3, ¶7, §3.1, §3.4 (both ¶), Fig. 1 caption, §8 ¶5, §9.6, Table 6 note, §11 ¶8, §12 First–Third, §13 ¶3 | §3.4 (once, fully) | §9.6: one sentence. §12: merge First–Third into one limitation. §11 ¶8: delete or shorten. Fig. 1 caption: delete the claim sentence. |
| **No causal / trading / alpha claims** | Abstract, §2 ¶1, §11 ¶11, §12 Thirteenth and Fourteenth, §13 ¶3 | §12 (one combined limitation) | Abstract: keep a short clause. Delete from §2 ¶1 (second sentence), §11 ¶11, and §13 ¶3. |
| **Within-security dependence (33 securities, 12 recurrent)** | §1 ¶6, §2 ¶5, §7.7, §10.1 ¶5, §11 ¶10, §12 "Eleventh" | §7.7 | Others: cross-reference. |
| **Firewall / pre-outcome selection** | Abstract, §1 ¶4, §4.3, §8, §11 ¶9, §13 ¶1 | §4.3 | §11 ¶9: keep only the new point (outcome blindness ≠ classification validity). |
| **Registry classification defects** | Abstract, §1 ¶8, §3.3 ¶2, §4.1, §4.2 ¶3, §4.4, §5.3, §6.2, §10.2, §11 ¶9, §12 Sixth and Tenth, §13 ¶3–4 | §4.4 (registry) and §10.2 (outcome cohort) | All others: a clause or a cross-reference. |
| **Rights-row exclusion** | §1 ¶5, §2 ¶6, §4.4, §5.3, §8, Table 2, §12 Sixth, §13 | §5.3 | — |
| **Cox/AFT not estimated** | §2 ¶5, §10.1 ¶5, §12 "Finally" | §10.1 (one sentence) | Delete §2 ¶5 sentences 4–5 and §12 "Finally". |

Section-pair overlaps flagged in the brief:

- **Introduction ↔ Related Literature.** §1 ¶2 and §2 ¶2 both motivate point-in-time integrity with [5], [6]. Keep in §2 and shorten §1 ¶2 to the problem statement.
- **Methodology ↔ Estimands.** §2 ¶3–4 explain KM risk sets and RMST, which §7.4–7.5 explain again. Keep the formal definitions in §7 and reduce §2 to citations and purpose.
- **Results ↔ Discussion.** §11 ¶1 repeats §9.3 ¶4 (recovery vs. MRL). §11 ¶3 repeats §7.2 and §9.3 ¶4. §11 ¶4 repeats §9.2. **MERGE** the interpretation into §11 and keep §9 to reporting.
- **Sensitivity ↔ Discussion.** §10.1 ¶2 (isolated shocks prove nothing about censoring) is repeated in §11 ¶6 and §12 "Eighth". Keep it once.
- **Discussion ↔ Limitations.**
  - §11 ¶7 (valid-observation clock) duplicates §12 "Twelfth".
  - §11 ¶8 (cross-sample rows) duplicates §12 First–Third.
  - §11 ¶10 (uncertainty) duplicates §12 "Eleventh".
  - §11 ¶11 (no causal effect) duplicates §12 Thirteenth–Fourteenth.
  - Keep each point in one place.
- **Limitations ↔ Conclusion.** §13 ¶3 restates four limitations. Replace it with one sentence pointing to §12.
- **§12 overall.** Sixteen numbered limitations. Group them into roughly 5 themes:
  1. sampling and representativeness;
  2. registry classification;
  3. price-data integrity;
  4. statistical dependence and censoring;
  5. scope (descriptive, non-causal, unsigned events).

## 3. Unsupported or misplaced material (§2.3 of the brief)

| # | Location | Issue | Action |
|---|---|---|---|
| U1 | §2 ¶5 sentences 4–5; §10.1 ¶5; §12 "Finally" | They discuss Cox and AFT models, which were **not used**. Under the brief, unexecuted models must not read as part of the method. | **CONDENSE** to "No regression model was fitted because…" once. |
| U2 | §2 ¶6–8 ([12]–[16]) | Rights-offer adverse selection [12], media sentiment [14], corpus linguistics [15], and agreement coefficients [16] support context, not the analysis. [14] and [12] are only tangential. | **RECONSIDER** whether each citation earns its space under a 12-page limit. |
| U3 | §1 ¶8, §13 ¶4 ("auditable empirical measurement architecture") | **Confuses a limitation with a contribution.** The audit shows the architecture admitted the errors. Presenting auditability as the main contribution is weakly supported unless the paper measures error rates (see track-fit). | **RECONSIDER**, then **AUTHOR-WRITE**. |
| U4 | §13 ¶4 last sentence ("Signed event definitions, trading-activity screens…") | A hypothetical extension. It is acceptable as one sentence of future work, but it must not imply that this was done. | **RETAIN** as future work, in the authors' words. |
| U5 | Data stmt ¶2 ("An independent re-implementation…reproduced every event-level field") | The verification is real, but naming the AI audit and internal artifacts conflicts with double-blind review and the AI policy. | **MOVE→RS**; the authors must state who performed the verification. |
| U6 | §4.2 ¶2–3 | "Adversarial challenge roles" and "negative controls" are asserted without numbers: no counts and no error rates. A reviewer cannot evaluate them. | Either **AUTHOR-WRITE** them with evidence from the repository, or **REMOVE?**. |
| U7 | §9.6 and Table 6 (market rows) | Market percentages invite cross-country comparison that the text forbids. Malaysia N = 1 and Thailand is 16/33 flagged. | **REMOVE?** Table 6, or **MOVE→SUPP**; keep at most one sentence. |
| U8 | Throughout | Repeated declarations of what the study does not claim (about 25 "does not / is not … claim" constructions). | Keep one scope statement (§1 or §12) and delete the others. |

## 4. Sentence-level rewrites the authors should make (beyond grammar)

| Location (opening words) | Problem | Suggested direction (authors to write) |
|---|---|---|
| Abstract (entire) | 369 words; 14 numbers; audit narrative | ≤200 words: problem, data, the three or four central numbers with their qualification, and the main lesson. |
| §1 ¶4 "The scientifically relevant statement is precise:" | Formulaic and defensive | State the firewall plainly once. |
| §4.2 ¶3 "The scientifically defensible claim is narrower:" | Formulaic | Merge into one plain sentence. |
| §4.3 ¶2 "The appropriate statement is therefore: **No post-event…**" | Bold restatement of the §1 ¶4 sentence | Keep one occurrence and remove the bold. |
| §10.1 ¶4 "This identity is a design fact, not an empirical robustness victory." | Rhetorical | Delete the paragraph (see U-list). |
| §1 ¶5 "The exclusions are scientific boundaries, not evidence that an event did not matter." | Defensive aphorism | Delete or merge. |
| Section titles: "Post-Shock", "Resistance", "Deterioration" | Directional language for unsigned events | See LANGUAGE_CORRECTION_LOG §"clarify" items 3–4. |
| Captions of Figures 2–4 | Contain interpretation and version history | LNCS captions should be descriptive; move interpretation to the text. |
| §8 ¶1 "The audited registry has 107…"; §8 ¶2 "an audited canonical primary"; §4.1 ¶2 "107 canonical primary shocks"; §1 ¶6 "A later validated same-security primary shock"; §6.2 ¶1 "All validated primaries"; §2 ¶1 "after an audited disclosure" | **Scientific consistency (Phase 5).** "Audited", "validated", and "canonical" imply verified identity. §4.4 states that the counts are pipeline counts, not validated events, and the SHB and VGI cases show canonicalization failures. | Replace with neutral terms (e.g., "frozen registry", "registry primary"). This changes meaning, so it is not applied in the grammar pass. |
| Abstract "Full follow-up records 53 recoveries" | "Recoveries" read alone suggests repaired losses, but 31 of the 53 are first-observation crossings | State the definition in the same sentence, or report the 31 alongside. |

## 5. What must be retained (do not cut to save space)

- The definitions of the four estimands (equations for MRL, T^min, T^R, KM, RMST) and the censoring rule $c_i(H)$.
- The point-in-time sampling rule and the Malaysian and Vietnamese selection caveat (once).
- The sample flow 107 → 104 → 57 with exclusion reasons, plus the statement that registry counts are pipeline counts, not validated counts.
- The disclosure of the 18 flagged outcome events, the stale THAI prices, and the exploratory status of the 39-event sensitivity analysis.
- The KM interval definition and its independence caveat.
- The pointer to restricted data and code availability.

## 6. Decisions only the authors can make

1. **Track and framing.** Should the paper stay a descriptive event study, or become a data-quality/failure analysis? See `PAKDD_TRACK_FIT_ASSESSMENT.md`. The second option needs new empirical work.
2. **Which analysis is primary.** Keep the frozen MAIN cohort with the defects disclosed, or re-adjudicate the registry and re-run under a new pre-registered freeze. A re-run would change the numbers and invalidate the current ledger.
3. **AI involvement.** How to handle the history of AI involvement with the chairs. No concealment.
4. **Concurrent submissions.** Resolve them (APFM journal package; "JED" records; sibling paper P3, which shares 42/57 outcome IDs) before any PAKDD submission.
