# Robustness summary

All results below were executed on the shipped panel and the shipped cohort. The frozen
34-event cohort is unchanged; these are sensitivity analyses, not revisions.

## R1 Leave-one-security-out (27 scenarios + BTS/SAB combinations)

Baseline: n=34, securities=27, median MRL=-0.1700, Recovery@20=0.9412, Recovery@40=0.9706, Recovery@100=NOT IDENTIFIED.

- Median MRL across the 27 omissions ranges from **-0.1781 to -0.1380** (baseline -0.1700). The sign and rough magnitude survive every single-security removal.
- The largest displacement comes from removing **BTS** (-0.1380, +3.19 pp) and the joint removal of BTS+SAB (-0.1000).
- **Recovery@100 is identified only when BTS is removed.** The non-identification of the
  full cohort is therefore driven by one security's censored episode, not by the cohort as a whole.
  This is a property of the data, and it means the 'not identified' status is fragile in the
  direction of *more* support, not less: one security supplies the entire tail.
- Cluster bootstrap (2000 resamples, seed 2026110301, securities as the resampling unit): baseline
  median-MRL 95% interval [-0.2104, -0.0601]. This is a percentile
  interval on a descriptive statistic, not a significance test.
- Event-weighted n=34 vs episode-weighted n=33: median MRL -0.1700 vs -0.1639. The TPIPL duplicate path
  moves the median by 0.6 pp and does not change any conclusion.

## R2 Boundary-policy sensitivity (four policies executed)

| policy | definition | deployable | N | median MRL | Rec@20 | paths changed | events losing support |
|---|---|---|---:|---:|---:|---:|---:|
| A: next active event | see `boundary_policy_analysis.md` | yes | 34 | -0.1700 | 0.9412 | 0 | 0 |
| B: next outcome-eligible | see `boundary_policy_analysis.md` | **no** | 34 | -0.1700 | 0.9412 | 0 | 0 |
| C: next any disclosure | see `boundary_policy_analysis.md` | yes | 33 | -0.0950 | 0.9354 | 14 | 1 |
| A0: historical frozen session | see `boundary_policy_analysis.md` | yes | 32 | -0.0975 | 0.9375 | 5 | 2 |

Key findings:

- **Policy B is identical to A on this cohort** (0/34 boundaries change). Every active
  candidate that is not outcome-eligible sits outside the interval between two eligible
  events of its security, so the restriction never binds. This is a property of the cohort,
  not a general equivalence.
- **Policy B is not deployable.** It requires knowing that a later event will produce an
  outcome, which is settled by prices observed after that later event. It is reported as a
  retrospective re-description only.
- **Policy A0 (historical frozen boundary) is the binding contrast**: N falls to 32, median MRL moves from -0.1700 to -0.0975 (+7.25 pp).
  This independently reproduces the `boundaries` ablation (N=32, median -0.0975), confirming
  that the gate and the policy are the same mechanism.
- **Policy C (any later disclosure truncates)** yields N=33, median -0.0950, with 14 changed paths. Skipping non-canonical duplicates is what
  makes the difference, so the canonicalization gate and the boundary rule are coupled.

## R3 Evidence-quality sensitivity

| scenario | N | securities | median MRL | mean MRL | Rec@20 | Rec@100 | censored |
|---|---:|---:|---:|---:|---:|---|---:|
| E0_ORIGINAL_34 | 34 | 27 | -0.1700 | -0.1658 | 0.9412 | NOT IDENTIFIED | 1 |
| E1_HISTORICAL_VALID_ONLY | 13 | 13 | -0.2104 | -0.2141 | 0.9231 | 1.0000 | 0 |
| E2_SOURCE_CONFIRMED_ONLY | 2 | 2 | -0.5039 | -0.5039 | 1.0000 | 1.0000 | 0 |
| E3_CONFIRMED_PLUS_SUPPORTED | 13 | 13 | -0.2104 | -0.2141 | 0.9231 | 1.0000 | 0 |
| E4_EXCLUDE_CONTRADICTED | 33 | 26 | -0.1639 | -0.1573 | 0.9394 | NOT IDENTIFIED | 1 |
| E4B_NO_FORMAL_CONTRADICTION | 34 | 27 | -0.1700 | -0.1658 | 0.9412 | NOT IDENTIFIED | 1 |
| E5_EXCLUDE_UNRESOLVED | 27 | 22 | -0.1000 | -0.1580 | 0.9259 | NOT IDENTIFIED | 1 |
| E6_EVENT_WEIGHTED | 34 | 27 | -0.1700 | -0.1658 | 0.9412 | NOT IDENTIFIED | 1 |
| E6_EPISODE_WEIGHTED | 33 | 27 | -0.1639 | -0.1649 | 0.9394 | NOT IDENTIFIED | 1 |

- The negative median MRL survives every evidence restriction; the smallest magnitude is -0.1000 when the seven artifact-missing events are dropped, still clearly negative.
- E1 (pipeline `underlying_event_validity` = VALID) and E3 (source-confirmed + source-supported)
  contain the **same 13 events** on this cohort. Two different definitions collapse to one
  population, so neither can be used as an independent replication of the other.
- E2 (strictly source-confirmed) has two events and two securities. It is reported to show what
  the strictest standard leaves standing, not as an estimate.
- No cohort event carries a formal CONTRADICTED label. E4 therefore excludes only SCC (the one
  source that contradicts its own disclosure framing), and E4B documents that the formal
  contradiction set is empty.

## R4 Independent labels

**NOT ESTABLISHED.** `reviewer2` is byte-identical to `reviewer1` for all 294 records and all six questions, including free-text notes; the adjudicator
fields are empty. There is one annotator and no adjudication, so inter-annotator agreement
and classification accuracy are undefined. The descriptive reconciliation
(precision 0.074, recall 1.000 on 86 decisive records) is a construct-mismatched convenience-sample
diagnostic and must not be cited as an accuracy estimate.

## What the robustness package changes

Nothing reverses the direction of the principal MRL result. Two things are materially
weakened: (i) the claim that the cohort's long-horizon non-identification is a property of the
design rather than of one security, and (ii) any reading of the four changed matched pairs as
four separately identified mechanisms.
