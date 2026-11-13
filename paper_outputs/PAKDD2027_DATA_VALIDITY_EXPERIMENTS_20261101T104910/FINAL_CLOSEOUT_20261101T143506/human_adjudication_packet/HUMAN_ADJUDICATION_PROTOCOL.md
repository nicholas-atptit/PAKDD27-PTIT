# Human Adjudication Protocol: Primary-Shock Event Validation

**Purpose.** To produce the first human reference labels for this study. Until this protocol is completed, every semantic validity label in the project is AI-assisted and provisional.

## Files

| File | Use |
|---|---|
| `HUMAN_ADJUDICATION_PACKET_BLINDED.xlsx` | For reviewers (dropdowns), 294 rows |
| `HUMAN_ADJUDICATION_PACKET_BLINDED.csv` | Same packet as CSV, UTF-8 with BOM |
| `HUMAN_ADJUDICATION_KEY_SEALED_DO_NOT_SHARE_WITH_REVIEWERS.csv` | Maps `packet_id` to the record and to the AI label and evidence tier. **Give it only to the adjudicator, after both reviewers have finished.** |
| `../scripts/score_human_labels.py` | Computes inter-reviewer agreement and human-referenced QC metrics from the completed packet |

## Reviewers

- Two reviewers who read the relevant language: English, Indonesian or Malay, Thai titles in English, and Vietnamese.
- Neither may have seen price data, recovery results, or the AI labels.
- They work independently. A third person adjudicates disagreements.

## Rules

Based on the frozen ontology `asean_event_recovery_v7_census_closure/PRIMARY_SHOCK_SEMANTIC_POLICY_V7.yaml`.

**Q1 — qualifies as a primary shock.** Answer YES only if the record describes a **realized, issuer-level** event in one of these concepts:

- bankruptcy/insolvency (including PKPU)
- payment default
- formal trading suspension **of the issuer's shares**
- plant fire/explosion
- factory/mine shutdown
- formal merger/takeover
- regulatory sanction/penalty
- material litigation judgment
- major asset sale/acquisition
- rights offering
- capital reduction
- credit rating action
- material cyber breach
- major contract gain/termination

Answer NO for these routine items:

- ordinary dividends
- regular earnings
- routine AGM/EGM
- ordinary management appointments
- routine debt documentation
- administrative listing notices (including warrant expiry or delisting)
- minor shareholding notifications (including insider or related-party trades)
- periodic reporting

**A generic category label is not sufficient** (for example "Acquire of Important Contract" or "Report of Rating"). Use UNSURE when the record does not let you decide.

**Q2.** The ontology concept (dropdown), or `NONE_ROUTINE_OR_NOT_QUALIFYING`.

**Q3.** Is the issuer itself the focal entity (not a subsidiary, an insider, or a third party)?

**Q4.** Is the instrument the listed ordinary share (not a warrant, bond, or right)?

**Q5.** If this record reports on the same underlying event as another packet row (notice, offer document, regulator letter, result, clarification), enter that row's `packet_id`.

**Q6.** Free-text notes. Cite the source location you checked; the `source_location` column gives the exchange URL or record.

## Priorities

- **P1_REQUIRED (201 rows).**
  - All 176 held-out rejected disclosures. These are needed for unbiased precision, recall, and the false-exclusion estimate.
  - The 14 registry rows whose evidence tier is T3 or T4.
  - The 11 first disclosures of omitted events that were added in sensitivity condition B6.
- **P2_CONFIRM (38).** Registry rows where the AI judgment is supported by explicit source text but the mapping to the ontology needs interpretation.
- **P3_SPOT_CHECK (10).** A random 25% of registry rows whose judgment follows from an objective source attribute.
- **P4_OPTIONAL (45).**

Separately, `../outputs/UNRESOLVED_ADJUDICATION_QUEUE.csv` lists 66 unsampled candidates discovered while tracing false negatives. Review them only for registry completeness. They must **not** be mixed into the probability-sample metrics.

## After review

1. Run `score_human_labels.py` to obtain Cohen's kappa per question, adjudicated labels, and QC precision and recall against human labels.
2. Re-run `closeout_experiments.py` with the human labels replacing the AI reference labels.
3. Report AI-vs-human agreement, never AI labels, as validation.
