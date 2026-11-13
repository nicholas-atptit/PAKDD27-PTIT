# PAKDD 2027 Applied Data Science Track: Fit Assessment

**Source.** https://www.pakdd2027.org/pages/calls/applied, retrieved 1 Nov 2026. A verbatim text copy is in `evidence/official_pages/pages_calls_applied.txt`.

**Verdict: WEAK FIT in the current form.** A CONDITIONAL FIT is achievable only through author-led reframing **and** new empirical work (Section 3). Polishing the existing text cannot change this verdict.

## 1. Official criteria and what the manuscript shows

| CFP criterion (quoted from the call) | Evidence in the manuscript | Assessment |
|---|---|---|
| "Relevance and significance of the real-world problem, including clearly described domain goals, data characteristics, operational constraints and consequences for the intended users or stakeholders." | §1 and §3 describe a measurement problem: post-disclosure price paths in four ASEAN markets, uneven archives, multilingual disclosures. No intended user, decision, or operational setting is named. §11 and §12 explicitly exclude trading, investment, and causal use. | **Partly met.** The data characteristics (heterogeneity, coverage gaps, multilingual text, stale prices) are well documented. The domain goal and the stakeholder consequence are absent. |
| "Soundness, clarity and transparency of the methodology and evaluation, including appropriate baselines, validation procedures, limitations, and sufficient detail…for reproducibility." | §5–§7 give exact definitions, and the outcome numbers reproduce exactly (previous audit, level-1). **No baseline exists.** No comparison is made against a standard event-study window (CAR), a simple keyword registry, an unscreened price panel, or any alternative recovery definition. The validation of the registry (§4.2) is asserted without error rates, and the audit found classification errors (§4.4, §10.2). | **Partly met.** Measurement is transparent and reproducible. The baselines the CFP explicitly requires are missing. Registry validity is unmeasured. |
| "Evidence for practical outcomes, clearly labelled as observed in operation, observed in a pilot or estimated from realistic evaluation…" | None. There is no deployment, pilot, or decision-relevant outcome. The paper disclaims practical use. | **Not met.** |
| "Value and transferability of lessons for practitioners…including carefully investigated failures, supported explanations of their causes, and guidance useful beyond the specific application." | §4.4, §5.4, and §10.2 report concrete failures with causes: Vietnamese "quyền mua" (share-purchase rights) mapped to rights offerings; warrant-expiry notices coded as share suspensions; stale closes during suspension passed a "safe for recovery" flag; first-passage recovery inflated by unsigned events. These are genuinely instructive. However, they appear as disclosures and limitations, not as an investigated failure analysis: there are no prevalence estimates and no generalization beyond these cases. | **Partly met.** This is the strongest potential angle, but it is under-developed. |
| "Contribution to future research through evidence identifying limitations in existing problem formulations, algorithms, models and evaluation methods…" | §11 argues that first-passage recovery and loss depth must be separated, and that outcome-blind pipelines do not guarantee semantic validity. The evidence is one dataset with 57 paths. | **Weakly met.** |
| "Papers using established methods must make a substantive applied contribution, for example, through non-trivial adaptation or integration, evaluation under realistic operational constraints, or new insight into when and why an approach succeeds or fails in practice." / "Merely applying an existing method to a real-world dataset is insufficient." | The statistical core is standard Kaplan–Meier and RMST applied to one real dataset. Possibly non-trivial elements: the PIT terminal-cell sampling, the multilingual registry, and the valid-observation clock. Their performance is not evaluated. | **At risk of the explicit exclusion.** |
| "Strong submissions will demonstrate all three: substantial practical relevance, sound methodology and evaluation, and lessons that researchers and/or practitioners working on comparable problems can use." | Practical relevance: weak. Methodology: sound for the measurement, without baselines. Lessons: present but anecdotal. | **One of three, partially two.** |

## 2. Components the brief asked about

| Component | Present? | Is it a knowledge-discovery contribution as written? |
|---|---|---|
| **Event extraction and PIT census** (§3) | Yes: 588 terminal cells; terminal/unresolved logic | It is a sampling *procedure*. The paper reports no recall, no coverage relative to an external benchmark, and no cost of the observability filter (Malaysia keeps 10 of 43 securities). |
| **Multilingual classification** (§4.1–4.2) | Yes, AI-assisted and fail-closed | **Not evaluated.** There is no precision or recall and no human sample. The audit found defects in 18 of the 57 outcome events, and found that roughly 38 of the 41 rights-labeled registry rows were insider or related-party rights-trading notices or duplicates rather than issuer-level offerings. All of these rows belong to the 107-row registry. Presented as-is, it is a liability, not a contribution. |
| **Canonicalization** (§4.1) | Yes | Shown to fail (SHB has 11 rows on one session; VGI is duplicated). There is no evaluation. |
| **Price integrity** (§5) | Yes | The rights fail-closed rule is sensible. The stale-price screen was missing. A *failure lesson* is possible if prevalence is quantified. |
| **Survival-based outcome measurement** (§7, §9) | Yes; correct and reproducible | Standard methods. The insight that first passage is dominated by never-below paths is useful but specific to unsigned event sets. |

## 3. What would be required for a CONDITIONAL FIT (author decisions; not performed)

These require **new empirical work**. None was done here, and none may be written by generative AI under the policy.

1. **Reframe as a failure analysis** of an automated multilingual disclosure-event pipeline. The research question would become: where and why does it fail, and how much do the failures move downstream estimates? The current descriptive results would become the *downstream evaluation*.
2. **Measure classification error.** Human-annotate the 107 registry rows (or a documented sample) by at least two annotators, report agreement [16], and report precision by event family and by language.
3. **Quantify the stale-price problem** across the whole panel (zero-volume and constant-close runs) rather than one security, and show the effect of a screen.
4. **Add baselines**: a conventional event-study window (CAR or BHAR), an unscreened versus screened panel, and possibly a naive keyword registry versus the ontology registry. Report the effect of each on recovery and loss estimates.
5. **Use signed events** for a recovery estimand that means recovery from loss, or report recovery conditional on an observed initial loss. The latter must be *prespecified* before it is run.
6. **Account for issuer dependence** (cluster-level resampling, for example), prespecified.
7. **State transferable lessons** in terms that apply to other disclosure-event pipelines, supported by the measured error rates.

If the authors do not undertake this work, the honest options are:

- (a) submit to a finance or econometrics outlet where a descriptive event study is in scope; or
- (b) submit to PAKDD knowing the paper is a **weak fit** and likely to be judged as "applying an existing method to a real-world dataset".

The Research Track is not appropriate either: its call targets new methods, algorithms, or theory, and the manuscript has none.

## 4. Bottom line

The manuscript is a careful descriptive financial event study with honestly disclosed data-integrity failures. As written, it does not establish practical outcomes or baselines, and it does not evaluate the data-science components it relies on. **WEAK FIT.** The evidence on failures could support an Applied Data Science paper, but only after the authors redesign the paper around measured error rates and baselines.
