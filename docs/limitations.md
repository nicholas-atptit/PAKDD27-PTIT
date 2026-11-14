# Limitations

The limitations are not a formality here; several of them decide what the paper is allowed to
claim. This page restates them with the manuscript passage behind each, so that a reader can check
the source rather than take this page's word for it. The full text is manuscript Section 9
(`manuscript/source/main.tex`, `sec:discussion`, "Discussion, Practical Implications and
Limitations"); where this page and the manuscript differ, the manuscript wins.

## 1. Data are licensed, so reproduction is not public

The price panel and the corporate-disclosure documents are not distributable. Full empirical
reproduction requires authorised access, supplied as a read-only bundle; without it every
data-bearing command exits **3** and says so. This is **not** one-click public reproducibility and
is never presented as such. See [`../DATA_AVAILABILITY.md`](../DATA_AVAILABILITY.md) for the exact
file list, sizes and SHA-256.

## 2. Day-100 recovery is not identified, and what identifies it is contested

After correction the last observed duration is an administrative censoring at 60 with
Ŝ(60) = 0.0294, so Recovery@100 and RMST(100) are bounded but not identified; the release carries
bounds, never a point value. Recovery@100 becomes identified only when one censored security is
removed — and that security's own filing states the transaction did not require disclosure under
the material-transaction rule. Both the long-horizon non-identification **and its disappearance**
rest on contested evidence.

The resampling distribution of Recovery@100 is degenerate: all 695 identifying draws equal 1.0 by
construction, so no interval is reported. Recovery@40 and Recovery@60 are the same estimate, since
every recovery occurs by observation 27.

## 3. Classification accuracy is not established

There is one annotator and no adjudication. The apparent second-annotator columns are identical to
the first for all 294 records across all six questions, including free-text notes, and the
adjudicator fields are empty. Inter-annotator agreement and classification accuracy are therefore
undefined. The fresh 48-record sample has no genuine human labels and the 176-record probability
sample was used during development, so neither is a held-out test. A 95-item annotation queue is
produced for genuine independent labelling; that work is not done.

## 4. Strict source confirmation covers two of 34 outcomes

"Strict source confirmation" means a primary source establishes the record's facts at a
completed-realization stage — not that the event cleared any materiality threshold. One of the two
is a completed subsidiary asset acquisition that the issuer itself disclosed as below its own
threshold on consolidated assets: the transaction is confirmed, while its materiality to the
parent remains an interpretation. Two outcomes are too few for four-market inference.

The main cohort also retains original underlying-event groups whose materiality is unresolved
under a versioned comparability policy, and 203 of the 359 review records have unresolved
underlying validity.

## 5. Evidence coverage is incomplete, and the cohort is not 34 independent observations

Seven outcomes have no recoverable document, six of them with no missing-source register entry.
Of the 27 outcomes linked to a document whose bytes were re-verified by SHA-256, twelve are
image-only scans: eleven were rendered to page images and read visually in the robustness pass and
one remains illegible. The reading is machine-assisted, not human-adjudicated — byte identity
establishes the artefact, not agreement with the registry. Separately, one security contributes two
events sharing an identical price path, so the cohort is 34 events but 33 price-path episodes.

## 6. The headline magnitude is choice-dependent

The 34-event median is the mean of two adjacent order statistics, so its exact value is fixed by
two observations and should not be reported to four significant figures as though it were
estimated. The historical boundary policy and the exclusion of events for which no source is
recoverable each attenuate the median by about 7 pp. Read the 34-event figure as **one defensible
measurement of a negative loss, not a stable parameter**.

Similarly, the estimand is the median event, not the median firm: one row per security gives
−13.62 %. And the executed sensitivity grid produces only ten distinct medians, so the
number of scenarios overstates the independent variation examined.

## 7. "34 failures" is the wrong denominator

Five of the 34 events never trade below their anchor; their MRL is positive and their recovery is
recorded at the first observation. Twenty-nine events have a negative maximum loss. Any statement
of the form "34 of 34 events fell" is not supported by the data.

## 8. Boundary construction is one mechanism, not independent corroboration

The historical boundary policy A0 and the boundary-gate removal drop the same two events and return
the same point estimate, and A0 also shortens one window from 381 observations to 2. They are the
same experiment described twice, measuring a different outcome as well as a different boundary
convention. The "about 7 pp" contribution of boundary construction must not be counted twice.

## 9. Two corrections are retrospective, not point-in-time

Two of the corrections use information that was not available at the moment the truncation or
timing decision would have had to be taken. Boundary policy B — the next outcome-eligible event —
is exactly this case, and is the reason it is reported as **not deployable**: for each of the
seven candidates the rule would truncate on, eligibility is settled between one and 91 days after
that candidate's own session.

## 10. The sample is small and clustered, and all contrasts are descriptive

Intervals are exploratory (security-cluster bootstrap, 2,000 resamples, fixed seed) and approximate
with 14–33 clusters; no significance test is reported and no causal market effect is claimed. KM
estimates assume independent censoring, which truncation at a later event may violate. Among the
four changed matched pairs, only one isolates a single mechanism. Disclosure-level weights do not
identify the number of distinct omitted events, so registry completeness is unknown.

## What reproduction cannot repair

Reproduction shows that an independent researcher, given the same authorised inputs, gets the same
numbers. It does not show that the numbers answer the intended question. Every limitation above is
a property of the evidence, the cohort definition or the estimand — not of the software. See
[`../REPRODUCIBILITY.md`](../REPRODUCIBILITY.md) §9 for the list of things the package deliberately
does not claim.
