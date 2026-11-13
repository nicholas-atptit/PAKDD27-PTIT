# R3 - Evidence-quality sensitivity

Scenarios are sensitivity populations. The 34-event main cohort is unchanged and the historical
labels are preserved; nothing here is a silent revision of eligibility.

| scenario | n | sec | median MRL | mean MRL | Rec@20 | Rec@60 | Rec@100 | RMST20 | RMST100 | censored |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| E0_ORIGINAL_34 | 34 | 27 | -0.169953 | -0.165791 | 0.941176 | 0.970588 | NOT IDENTIFIED | 4.294118 | NOT IDENTIFIED | 1 |
| E1_HISTORICAL_VALID_ONLY | 13 | 13 | -0.210365 | -0.214147 | 0.923077 | 1.000000 | 1.000000 | 4.615385 | 5.153846 | 0 |
| E2_SOURCE_CONFIRMED_ONLY | 2 | 2 | -0.503884 | -0.503884 | 1.000000 | 1.000000 | 1.000000 | 1.500000 | 1.500000 | 0 |
| E3_CONFIRMED_PLUS_SUPPORTED | 13 | 13 | -0.210365 | -0.214147 | 0.923077 | 1.000000 | 1.000000 | 4.615385 | 5.153846 | 0 |
| E4_EXCLUDE_CONTRADICTED | 33 | 26 | -0.163866 | -0.157310 | 0.939394 | 0.969697 | NOT IDENTIFIED | 4.393939 | NOT IDENTIFIED | 1 |
| E4B_NO_FORMAL_CONTRADICTION | 34 | 27 | -0.169953 | -0.165791 | 0.941176 | 0.970588 | NOT IDENTIFIED | 4.294118 | NOT IDENTIFIED | 1 |
| E5_EXCLUDE_UNRESOLVED | 27 | 22 | -0.100000 | -0.157969 | 0.925926 | 0.962963 | NOT IDENTIFIED | 4.555556 | NOT IDENTIFIED | 1 |
| E6_EVENT_WEIGHTED | 34 | 27 | -0.169953 | -0.165791 | 0.941176 | 0.970588 | NOT IDENTIFIED | 4.294118 | NOT IDENTIFIED | 1 |
| E6_EPISODE_WEIGHTED | 33 | 27 | -0.163866 | -0.164902 | 0.939394 | 0.969697 | NOT IDENTIFIED | 4.030303 | NOT IDENTIFIED | 1 |

## Membership rule per scenario

- **E0_ORIGINAL_34** (34 events, 27 securities): Full original 34-event cohort (reference).
- **E1_HISTORICAL_VALID_ONLY** (13 events, 13 securities): Pipeline axis underlying_event_validity == VALID.
- **E2_SOURCE_CONFIRMED_ONLY** (2 events, 2 securities): Independent audit: strictly source-confirmed only.
- **E3_CONFIRMED_PLUS_SUPPORTED** (13 events, 13 securities): Source-confirmed + source-supported interpretation.
- **E4_EXCLUDE_CONTRADICTED** (33 events, 26 securities): Excludes the only source-contradicted design (SCC, audit F-01).
- **E4B_NO_FORMAL_CONTRADICTION** (34 events, 27 securities): No event carries a formal CONTRADICTED class; identical to E0 by construction.
- **E5_EXCLUDE_UNRESOLVED** (27 events, 22 securities): Excludes events with no recoverable source artifact.
- **E6_EVENT_WEIGHTED** (34 events, 27 securities): Full cohort, event-weighted (duplicate paths counted per event).
- **E6_EPISODE_WEIGHTED** (33 events, 27 securities): Full cohort, episode-weighted (identical paths collapsed).

## Interpretation

- Median MRL is -0.1700 in the full cohort and ranges -0.5039 to -0.1000 across scenarios, i.e. the negative direction of the principal MRL finding survives every evidence-quality restriction.
- Recovery@100 remains NOT IDENTIFIED in every scenario that retains BTS's censored episode; the
  restriction to source-confirmed events (E2, n=2) has no inferential content at all and is reported
  only to show what the strictest evidential standard leaves standing.
- E1 (historical VALID, n=13) and E3 (source-confirmed + source-supported, n=13) are different
  populations that happen to share a size; they are not interchangeable, and neither is a gold standard.
- E4 excludes SCC on the basis of audit finding F-01 (its own source states the transaction was below
  the disclosure threshold). No cohort event carries a formal CONTRADICTED label, so E4B is identical
  to E0 by construction and is reported to make that fact explicit rather than implied.
- CII and REE are SOURCE_ARTIFACT_MISSING: no artifact exists, so a contradiction cannot be
  established in either direction. They are UNRESOLVED, not contradicted, and are retained in E0.
