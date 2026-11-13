# PAKDD 2027: 12-Page Compression Plan (Author-Led)

**Limit.** "Submissions are double-blind and limited to 12 pages, including references" (Applied Data Science CFP). "Research Track: no longer than 12 pages, including references, appendices, etc." (Author's Kit). The template is Springer LNCS/LNAI. Both sources were retrieved 1 Nov 2026.

**Current size.** 28 A4 pages in an 11-pt single-column non-LNCS layout. That is about 12,240 words: roughly 11,300 in the body, 370 in the abstract, and 575 in 26 references. There are 10 tables, 4 figures, and 8 display equations (see `work/section_theme_matrix.txt`).

**Policy constraint.** This is a plan only. Under the PAKDD generative-AI rule ("may only be employed for grammatical error correction"), the authors must do the cutting and rewriting themselves. Do not reach the limit by shrinking fonts, changing margins, squeezing figures, or deleting required references.

## 1. Page budget (LNCS, 10-pt)

| Item | Assumption | Pages |
|---|---|---|
| Title block, abstract (≤200 words), keywords | LNCS front matter | 0.6 |
| References | ~16–18 entries in splncs04 style with DOIs (see §4) | 1.0–1.2 |
| 2 figures | ~0.4 page each at LNCS text width | 0.8 |
| 3 compact tables | ~0.3 page each | 0.9 |
| Display equations | 6 numbered equations | 0.4 |
| **Running text** | ≈ 8.1–8.3 pages × ~470 words per page | **≈ 3,800–3,900 words** |

The body must therefore shrink from about 11,300 to about 3,900 words, a reduction of roughly 65%. Expect to verify the result in the actual LNCS template; the words-per-page figure is an estimate.

## 2. Recommended structure

This structure is built only from existing content. Section titles are suggestions, and the text must be written by the authors.

| New section | Draws from (current §) | Target words | Must contain | Space saved | Information lost |
|---|---|---|---|---|---|
| **1 Introduction** | §1 ¶1–3, ¶6–8 | 450 | Problem (path questions beyond fixed windows), data challenge (uneven multilingual archives, PIT), contributions stated without overclaiming, one-sentence scope (descriptive, unsigned events) | ~500 | Defensive firewall prose; roadmap paragraph |
| **2 Related Work** | §2 (condensed) | 300 | Event studies [1–4]; PIT/survivorship/data screening [5,6,8]; KM/RMST [9,10]; recurrent events [7] | ~575 | Text-analysis and annotation literature paragraphs ([13]–[16]) reduced to one sentence or dropped (author decision) |
| **3 Data and Event Registry** | §3.1–3.4, §4.1–4.3, Table 1, Table 2, Table 3 | 750 | Entry window; four branches with the Malaysian/Vietnamese selection caveat (once); terminal-cell rule; primary-shock ontology (unsigned); multilingual mapping (one paragraph); firewall (two sentences); **one merged table** (sample flow by market: registry → technical → outcome, with exclusion reasons) | ~1,050 | Table 1 detail (moved into text); validation-role mechanics; release vocabulary |
| **4 Measurement Design** | §5.1–5.3, §6.1–6.4, §7.1–7.7 | 900 | Price sources (two sentences); reference price (Eq. 1); session mapping rule (one paragraph, counts in a sentence); next-shock and administrative censoring (Eq. 2); MRL, T^min, T^R, KM, RMST, relapse (Eqs. 3–6); interval definition with the independence caveat | ~1,700 | Long justifications of conventions; repeated "observation 1" explanations; detailed staleness discussion |
| **5 Data-Integrity Findings** | §4.4, §5.3 (TOWR), §5.4, §10.2 ¶1 | 450 | Rights-row misclassification (counts by issuer); 18 flagged outcome events by flag type; stale THAI prices; why the pipeline let them through. The data-science lesson belongs here. | ~350 | Narrative detail; per-row examples beyond one or two |
| **6 Results** | §9.1–9.6, §10.1–10.2, Tables 4–7C, Figs. 2–4 | 750 | **One results table**: MAIN, STRICT, isolated, and post-hoc sensitivity rows × {N, Rec@20 (CI), Rec@100 (CI), median full MRL, RMST100, relapse}. Figure 3 (KM). Horizon MRL medians and bottom timing in text; 31/57 first-observation recoveries; market rows in one sentence | ~2,150 | Table 4 (into text), Table 6 (markets; to supplement or dropped), Tables 7A/7B/7C merged, Figure 4 (duplicates the table), Figure 2 (optional; see §3) |
| **7 Discussion and Limitations** | §11, §12 | 700 | Four themes: (i) recovery is not repair of a loss for unsigned events; (ii) MRL vs. first passage vs. relapse; (iii) outcome blindness is not semantic validity, with the pipeline lessons; (iv) limitations grouped as sampling, registry, price integrity, dependence/censoring, and non-causal scope | ~2,000 | Sixteen-item limitations list; restatements of earlier sections |
| **8 Conclusion** | §13 | 150 | Main findings with qualification; next steps | ~260 | Restated limitations |
| **Data/code availability** | Data and Reproducibility Statement | 80 | Anonymized availability statement; restricted vendor data | ~160 | Audit inventory |

Estimated running text: about 4,500 words. The authors will need a further 10–15% cut once the text is in the LNCS template; Section 6 and Section 7 have the most slack.

## 3. Tables and figures

| Item | Overlap | Recommendation |
|---|---|---|
| Table 1 (scope) | Duplicates Figure 1 and §3.1 text | **Merge** into the sample-flow table, or reduce to a sentence |
| Table 2 (flow) and Table 3 (cohorts by market) | Same counts at two granularities | **Merge** into one table |
| Table 3B (family and sign composition) | Supports the "unsigned" argument | One sentence with the key counts (19 M&A/takeover; 11 NEGATIVE); full table → supplement |
| Table 4 (horizon MRL) | Five numbers | **Into text** |
| Table 5 (KM by horizon, CI) | Core result | **Retain** or merge into the results table; keep risk-set counts for H=60 and 100 because they matter for interpretation |
| Table 6 (markets) | Invites forbidden comparisons; N=1 and fragile Thailand row | **Remove** or supplement (author decision) |
| Tables 7A/7B/7C | Same rows split across three tables | **Merge into one** |
| Figure 1 (universe bars) | Duplicates Table 1 | **Remove** |
| Figure 2 (MRL box plots by market) | Market comparison; Malaysia N=1 | **Remove**, or replace with a pooled MRL distribution (that would be a new figure, authored by the authors) |
| Figure 3 (KM with CI, sensitivity overlay) | Core | **Retain**. Re-export as vector (PDF/EPS): Springer asks line drawings to have "a resolution of at least 800 dpi (preferably 1200 dpi)", and the current PNGs are raster |
| Figure 4 (Recovery@100 bars) | Duplicates the merged results table | **Remove** |

## 4. References

There are 26 now. A plausible minimum is 16–18.

- **Keep:** [1]–[11]. These cover methods and data integrity.
- **Keep or shorten:** [12]–[16]. [14] in particular is tangential.
- **Web references [17]–[26]:** these ten exchange and vendor pages could become two or three references, or footnotes, subject to LNCS practice.
- **Self-citation:** none is present. If the authors cite their own sibling paper or dataset, it must be in the third person (Author's Kit), and the arXiv rule applies.

## 5. Essential content that must not be cut

Cutting any of these would harm defensibility or reproducibility:

- The equations for the reference price, $c_i(H)$, MRL, $T^R$, KM, and RMST.
- The 107 → 104 → 57 flow and the exclusion reasons.
- The Malaysian and Vietnamese selection caveat.
- The 18 flagged events and the exploratory status of the 39-event analysis.
- The stale-price disclosure.
- The CI definition and its independence caveat.
- The 33-issuer / 12-recurrent dependence fact.
- The statement that registry counts are pipeline counts, not validated counts.

## 6. Supplementary material

The Author's Kit states "Supplementary material is not accepted" **only for the Survey Track**. For the other tracks the page limit includes "appendices, etc.". The Applied call encourages authors to "make data and code publicly available". **Ask the chairs** (applied@pakdd2027.org) whether an anonymized external supplement (repository or OSF link) is acceptable before relying on it.

## 7. Order of work

1. Decide the framing first (track-fit §3). A failure-analysis reframing changes the allocation: Section 5 grows and Section 6 shrinks.
2. Move to the LNCS template early and measure pages, rather than relying on word estimates.
