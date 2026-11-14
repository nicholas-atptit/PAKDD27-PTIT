# Evidence-ready evaluation protocol, version 1.0.0

Status: executable planning calculations completed; no new sample drawn, labels generated or unchanged experiment rerun. This is a proposed prospective design requiring an author-approved protocol and frozen rule version before collection.

## Units, labels and targets

Preserve all 294 original packet decisions and notes for both reviewers, including every UNSURE. The historical 176-row rejected-disclosure probability sample is one fixed sample from 25,550 rejected disclosures in 12 market × detector strata. The 107 registry records and 11 traced first disclosures are different selection mechanisms; the 66 separately traced completeness candidates in the historical closeout are also nonprobability follow-up. None may be pooled unweighted as 294 independent event truths.

Collect distinct human fields for (1) underlying material-event qualification, (2) initial/update/duplicate/distinct-stage role, (3) focal legal entity and economic exposure, (4) mentioned instruments, (5) studied-equity scope/eligibility, and (6) canonical underlying event and information stage. Record a separate source-availability status and evidence basis. A source-inaccessible or genuinely unresolved record stays UNKNOWN/NOT_ASSESSABLE; it is neither an observed NO nor a verified zero miss.

Report four estimands separately: document-level routine/primary-information classification; document-level initial-primary recall; event-cluster detection/completeness; and event-stage canonicalization accuracy. Equity price-path coverage is a later technical estimand, not semantic accuracy. A follow-up can identify a qualifying event without being an omitted initial primary.

## Preserve the original sampling design

For each original rejected document i in stratum h, retain π_i=n_h/N_h and w_i=N_h/n_h from the sealed strata/key, with identities retained in [inputs](inputs/ORIGINAL_HELDOUT_SAMPLE_KEY.csv). For an adjudicated document outcome y_i, the stratified HT total is Σ_h (N_h/n_h)Σ_i y_i. Use the original SRS-without-replacement design/FPC, not a convenience-sample binomial error bar. Report decisive-source coverage and identification bounds in parallel: weighted affirmative findings versus affirmative plus unresolved findings. These are classification uncertainty bounds, not sampling confidence limits. Because original Q1 can conflate underlying qualification and disclosure role, do not relabel its NOs automatically to estimate missed underlying events.

Distinct-event totals cannot be inferred by treating disclosure rows or Q5 components as equal-probability event observations. If a fully enumerated event cluster g has k_gh disclosure records in stratum h, its inclusion probability under independent stratum SRS is π_g = 1 − Π_h [C(N_h−k_gh,n_h)/C(N_h,n_h)]. It requires complete cluster membership and stage definitions. If these are unavailable, event-level HT completeness is **NOT_IDENTIFIED**. Do not divide weighted missed disclosures by the average observed cluster size.

## Leakage boundary

The human labels, source conflicts and Q5 links have now been inspected for development. Any semantic, instrument or canonicalization rule revised using them makes the previous held-out set a development/reconciliation set for that revised rule. It may still describe the **unchanged frozen historical rule**, with unresolved labels and selection limits disclosed; it is not an untouched test of the revised system. This audit corrects pair construction but does not revise a QC rule or produce a new held-out performance result.

Before new evaluation: freeze ontology interpretation/amendment status, all rules/parameters/code, input population, grouping/unit protocol, sampling seed, success thresholds, estimands, weights and analysis code hashes. Independent reviewers receive source-only packets without prices, predictions, old labels, priorities based on realized outcomes or expected improvements. An independent custodian holds predictions and the key until labels and adjudications are locked. Author interpretation must precede the new labels. Any subsequent rule tuning requires another untouched test wave.

## Additional sample A: probability audit of the rejected remainder

The 176 originally selected documents leave 25,374 records. A concrete planning target is to rule out a missed-document rate of 1% or more **in each remainder stratum**, using one-sided familywise α=.05 and α_h=.05/12. For K_h=ceil(.01×remaining_N_h), choose the smallest fresh n_h such that P(X=0)=C(N_h−K_h,n_h)/C(N_h,n_h)≤α_h. The exact finite-population calculation uses [SciPy hypergeom](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.hypergeom.html), with a minimality regression check. It yields **3,488 additional rejected documents** under the current remainder frame:

| market | stratum | original_N_h | original_n_h | original_inclusion_probability | remaining_N_h | planned_new_document_n_h |
|---|---|---|---|---|---|---|
| Indonesia | C+ | 244 | 20 | 0.08196721311475409 | 224 | 188 |
| Indonesia | C- | 7473 | 12 | 0.0016057808109193096 | 7461 | 524 |
| Indonesia | R+ | 339 | 12 | 0.035398230088495575 | 327 | 243 |
| Malaysia | C+ | 39 | 20 | 0.5128205128205128 | 19 | 19 |
| Malaysia | C- | 5151 | 12 | 0.0023296447291788003 | 5139 | 512 |
| Malaysia | R+ | 53 | 12 | 0.22641509433962265 | 41 | 41 |
| Thailand | C+ | 318 | 20 | 0.06289308176100629 | 298 | 250 |
| Thailand | C- | 7387 | 12 | 0.001624475429809124 | 7375 | 524 |
| Thailand | R+ | 158 | 12 | 0.0759493670886076 | 146 | 137 |
| Vietnam | C+ | 179 | 20 | 0.11173184357541899 | 159 | 149 |
| Vietnam | C- | 3152 | 12 | 0.0038071065989847717 | 3140 | 492 |
| Vietnam | R+ | 1057 | 12 | 0.011352885525070956 | 1045 | 409 |

This is a demanding conditional **zero-decisive-hit** planning design, not evidence that 1% is met or a guaranteed confidence width. A positive finding requires exact hypergeometric inversion at the observed count; a nondecisive source requires retrieval or an unresolved upper bound, not replacement by a zero. Census strata are used where needed. A smaller affordable wave can be specified prospectively, but must report its weaker attainable bounds. Do not stop early after favorable zero counts or replace inaccessible rows with convenient documents.

Retain original π_i and the conditional new π_i=n_new/(N_h−n_old) separately. For the fixed finite frame, a future full total can be formed as the fully adjudicated old-sample subtotal plus a design-weighted estimate for its remainder; this is a conditional two-phase estimator. Do not average old and new weights or reassign the original sample a retrospective probability. If all observations can be treated as one genuinely nonadaptive SRS, that is a separate justified design claim, not a default here. If frame eligibility or strata change, regenerate the plan with exact revised N and retain the previous version.

Some new document records may belong to already seen events. They can inform this document-completeness audit, but those events cannot count as untouched event-level classification test units.

## Additional sample B: independent event/stage classification test

Construct and hash an authoritative cluster frame before algorithm scoring and gold labels, using source case/transaction identifiers and a predeclared broad process/stage grouping protocol. Group all disclosures of the same process, aliases and related stages so no group leaks across development and test. Use the broadest credible shared process/security group for split assignment; evaluate finer information stages within it. Do not silently discard post-label overlap discoveries: pause, reconstruct the frame/inclusion probabilities and redraw before unsealing predictions.

Draw **400 fresh process/event clusters initially, with a minimum of 300**, consistent with the frozen QA scale, stratifying by market, event category, automatic/manual status, ambiguity and year where cell sizes permit. Use a prespecified allocation (at least 100 per market for the initial 400; census small cells and redistribute before drawing). No group from the existing 294 packets, their traced disclosure chains or rule-development materials may enter this untouched test. Within selected clusters, read enough documents to establish earliest qualifying disclosure, separate material stages and focal security. Retain cluster selection probabilities N_h/n_h and document the within-cluster selection or census. The current audit does not pretend that this new cluster frame or its exact π_g already exists.

Weighted document confusion totals use the appropriate document design. Weighted event confusion totals use cluster inclusion probabilities. Pairwise canonicalization reports both SAME and explicitly adjudicated DISTINCT relations plus UNKNOWN, along with cluster-level exact partition recovery and split/merge rates. Resample or otherwise estimate uncertainty at the sampled process/issuer cluster under the actual design; unordered pairs sharing an event are not independent trials. Report market/family cells with insufficient denominator as not estimable.

The initial 400 does not guarantee enough rare positives. For a separate simple independent gold-positive event sample with every event detected, **29 positives** give a one-sided exact 95% lower recall bound above 90%; **42 positives per market** are needed for the analogous four-market Bonferroni claim if every one is detected. With errors, invert the binomial/design-appropriate interval and increase the sample according to a prespecified rule; 29/42 are optimistic all-correct planning cases, not passing evidence. A worst-case simple independent class proportion needs approximately **97 units per relevant class** for a 95% half-width near .10 before design effects. Exact small-count interval construction is described by [NIST](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm).

The original 400-cluster wave may be enriched prospectively with rare-class strata only if the full stratum counts and selection probabilities are retained. Alternatively, an independently compiled official positive-event census/sample can measure conditional sensitivity within that explicitly bounded frame, after freezing rules; it cannot establish national completeness or be mixed into prevalence-weighted metrics. Never pad positives with later updates of one event. If independent positive counts or frame coverage are inadequate, recall/completeness stays **NOT_IDENTIFIED**, even if all inspected documents agree.

## Acceptance and reporting

Retain frozen targets (overall agreement ≥.90, primary precision ≥.90, false-primary rate ≤.05, each-market agreement ≥.85) as historical targets; their original YAML reviewers were encoded rules, so do not equate those checks to two independent human reviewers. State whether new criteria concern point estimates or prespecified confidence bounds. Withhold a PASS claim where the denominator, source coverage or interval is inadequate. Report source access by market, decisive coverage, unresolved weighted mass, cluster coverage, held-out provenance, rule version and all hard failures. Unresolved ambiguity promoted to primary, use of prices, or systematic category errors remain failures under the frozen policy.

No additional draw is executed in this release. [Sample plan](outputs/INDEPENDENT_REJECTED_SAMPLE_PLAN.csv), [summary](outputs/INDEPENDENT_SAMPLE_PLAN_SUMMARY.json) and `scripts/plan_independent_sample.py` are reproducible planning artifacts, not observations.
