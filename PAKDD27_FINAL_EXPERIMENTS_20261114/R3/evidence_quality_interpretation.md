# R3 - Independent evidence-quality reproduction

## 1. Reproduction of the prior R3: passed without exception

99 comparable metric comparisons across 8 scenarios reproduce the prior R3 values
exactly (tolerance 1e-12); 5 comparisons are blank on both sides
(Recovery@100 is not identified) and are counted as such, not as matches. Failures: 0.

This is a genuine reimplementation, not a re-run: the estimator here rebuilds the
product-limit curve by cumulative products over sorted event times and integrates RMST by
rectangle widths computed with `np.diff`, whereas the prior run looped over risk sets. The
two code paths share no function.

| scenario | N | securities | median MRL | mean MRL | Recovery@20 | Recovery@100 | RMST20 |
|---|---:|---:|---:|---:|---:|---|---:|
| R_E0_FULL_34 | 34 | 27 | -0.169953 | -0.165791 | 0.9412 | NOT IDENTIFIED | 4.2941 |
| R_E1_HISTORICAL_VALID | 13 | 13 | -0.210365 | -0.214147 | 0.9231 | 1.0000 | 4.6154 |
| R_E2_STRICT_CONFIRMED | 2 | 2 | -0.503884 | -0.503884 | 1.0000 | 1.0000 | 1.5000 |
| R_E3_CONFIRMED_PLUS_SUPPORTED | 13 | 13 | -0.210365 | -0.214147 | 0.9231 | 1.0000 | 4.6154 |
| R_E4_EXCLUDE_CONTRADICTED | 33 | 26 | -0.163866 | -0.157310 | 0.9394 | NOT IDENTIFIED | 4.3939 |
| R_E5_EXCLUDE_UNRESOLVED | 27 | 22 | -0.100000 | -0.157969 | 0.9259 | NOT IDENTIFIED | 4.5556 |
| R_E6_EPISODE_WEIGHTED | 33 | 27 | -0.163866 | -0.164902 | 0.9394 | NOT IDENTIFIED | 4.0303 |

## 2. What the improved evidence instrument changes

The prior R3 used the Phase-1 audit, in which 12 documents were image-only and unread. The
later pass rendered and read 11 of them, so the same 34 events now carry a different evidence
classification. Applying it changes the populations, and it would be wrong to force agreement:

| scenario | instrument | N | securities | median MRL | Recovery@20 | Recovery@100 |
|---|---|---:|---:|---:|---:|---|
| N_E0_FULL_34 | FULL_RE_READ | 34 | 27 | -0.169953 | 0.9412 | NOT IDENTIFIED |
| N_E2_SOURCE_CONFIRMED | FULL_RE_READ | 16 | 14 | -0.138751 | 0.9375 | 1.0000 |
| N_E3_CONFIRMED_PLUS_PARTIAL | FULL_RE_READ | 24 | 20 | -0.088064 | 0.9583 | 1.0000 |
| N_E4_EXCLUDE_CONTRADICTED | FULL_RE_READ | 32 | 26 | -0.138020 | 0.9688 | 1.0000 |
| N_E5_EXCLUDE_UNRESOLVED | FULL_RE_READ | 26 | 21 | -0.097501 | 0.9231 | NOT IDENTIFIED |

Three consequences, none of which is a correction of the prior run:

1. **'Source confirmed' is not one construct.** The release's strict flag marks 2
   events whose facts rest on a primary document at a completed-realisation stage. The re-read
   confirms the underlying transaction for 16 events because it could
   finally read their documents. The second standard is about documents, the first about
   realisations; neither is a materiality screen, and the paper's 'two strictly source-confirmed'
   statement remains correct under its own definition.
2. **Evidence quality does not order the median monotonically.** Restricting to the
   16 events whose transaction the re-read establishes gives
   -0.138751, closer to zero than the full cohort's -0.169953,
   and excluding unresolved events gives -0.097501. But the strictest
   Phase-1 subset, the 13 pipeline-VALID events, gives
   -0.210365 - further from zero, not closer. The direction of the shift is not a
   function of how strict the evidence rule is; what every restriction has in common is that the
   events it removes are on average worse than the ones it keeps, so the median of what remains
   depends on which tail is cut. That is why the magnitude is reported as conditional and only the
   sign is claimed as robust.
3. **The two contradicted filings are not driving the headline.** Excluding both leaves
   -0.138020 (N=32), close to the full-cohort value, while the
   survival tail is materially affected because one of them is the only censored event.

## 3. Identification and small samples

- Recovery@100 is not identified in the full cohort, in E1, in both E4 variants and in E5; it is
  'identified' at 1.000 only in populations that delete the censored BTS episode. That is an
  artefact of deletion, not a recovery rate, and the table marks it accordingly.
- RMST20 is identified everywhere; RMST60 is identified but sits at the last event time;
  RMST100 is not identified anywhere and is reported as bounds only.
- The strict population (N=2) supports no interval and no horizon;
  its bootstrap is refused rather than computed.

## 4. Bootstrap (security clusters)

| scenario | clusters | median-MRL 95% interval | Recovery@20 interval | valid draws | refused |
|---|---:|---|---|---:|---:|
| R_E0_FULL_34 | 27 | [-0.2104, -0.0601] | [0.8571, 1.0000] | 2000 | 0 |
| R_E1_HISTORICAL_VALID | 13 | [-0.4457, -0.0503] | [0.7692, 1.0000] | 2000 | 0 |
| R_E3_CONFIRMED_PLUS_SUPPORTED | 13 | [-0.4457, -0.0503] | [0.7692, 1.0000] | 2000 | 0 |
| R_E5_EXCLUDE_UNRESOLVED | 22 | [-0.2159, -0.0363] | [0.8182, 1.0000] | 2000 | 0 |
| N_E0_FULL_34 | 27 | [-0.2104, -0.0601] | [0.8571, 1.0000] | 2000 | 0 |
| N_E2_SOURCE_CONFIRMED | 14 | [-0.2367, -0.0363] | [0.8000, 1.0000] | 2000 | 0 |
| N_E3_CONFIRMED_PLUS_PARTIAL | 20 | [-0.2104, -0.0193] | [0.8571, 1.0000] | 2000 | 0 |
| N_E4_EXCLUDE_CONTRADICTED | 26 | [-0.2236, -0.0571] | [0.8966, 1.0000] | 2000 | 0 |
| N_E5_EXCLUDE_UNRESOLVED | 21 | [-0.2104, -0.0241] | [0.8077, 1.0000] | 2000 | 0 |

Resampling unit is the security (seed 2026110301, 2000 replicates), so the two TPIPL
events that share a bitwise-identical 82-observation path always enter together; the duplicate
cannot inflate the apparent precision. Intervals are exploratory percentile intervals on
descriptive statistics, not significance tests.

## 5. The duplicate episode, quantified

Event weighting counts 34 events but 33 distinct price
episodes (1 event is a duplicate). Collapsing it moves the median from
-0.169953 to -0.163866 and Recovery@20 from
0.9412 to 0.9394. No conclusion depends on the difference, but the
cohort is not 34 independent observations and every interval above accounts for that by
clustering on the security.

## 6. Verdict

The prior R3 is reproducible from the event-level inputs with an independent implementation,
and its scenarios are internally consistent. Its *populations* are superseded by the improved
document reading, and that revision changes the magnitude of the headline loss while leaving
its sign intact. Both facts belong in the paper, side by side, and the reconciliation file
records every comparison rather than only the matches.
