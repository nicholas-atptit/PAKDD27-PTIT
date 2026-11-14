# Limitations and claims register

Status vocabulary: **SUPPORTED** (reproduced from data, direction and magnitude stable),
**CONDITIONAL** (direction stable, magnitude sensitive to a defensible choice),
**NOT IDENTIFIED** (the design cannot separate the candidate explanations),
**NOT ESTABLISHED** (no valid instrument exists), **WITHDRAWN** (the evidence does not support it).

| # | claim | status | basis and consequence |
|---|---|---|---|
| 1 | Correction moves the median MRL from -14.74% to -17.00% | SUPPORTED | recomputed to 1e-16 from the panel |
| 2 | The loss is negative for the corrected cohort | SUPPORTED | negative in all 27 leave-one-security-out scenarios and all 7 evidence-quality scenarios |
| 3 | The magnitude of the loss is a stable parameter of the phenomenon | CONDITIONAL | historical boundary policy gives -9.75%, excluding artifact-missing events gives -10.00%; the 17.00% figure is one defensible measurement |
| 4 | No single security drives the result | SUPPORTED for the median / **NOT SUPPORTED for identification** | median moves only within [-17.81%, -13.80%], but Recovery@100 becomes identified when BTS alone is removed |
| 5 | Recovery@100 and RMST100 are unidentifiable | SUPPORTED | S(t_max)=0.0294 at the largest observed time, which is a censoring; bounds only |
| 6 | The non-identification is a design property | WITHDRAWN | it is a property of one security's censored follow-up |
| 7 | Six gate ablations behave as reported | SUPPORTED | all six re-executed; archive reconciled on every archived field |
| 8 | The reference, clock and corporate-action gates are dispensable | NOT SUPPORTED as stated | they are non-binding on *this* cohort for structural reasons; the clock gate does extend two paths and would matter with stale or suspended prices |
| 9 | Root replacement, re-anchoring, boundary propagation and observation support are four separate effects | WITHDRAWN | 4 changed pairs, 4 co-moving factors; only BTS isolates one channel |
| 10 | The boundary rule is the single largest measurement decision | SUPPORTED | A0 moves the median by +7.25 pp, the same magnitude as removing the boundary gate |
| 11 | The 34 events are 34 independent observations | WITHDRAWN | 33 price episodes; one TPIPL pair is bitwise identical |
| 12 | The pipeline's classification accuracy is known | NOT ESTABLISHED | one annotator, no adjudication, reviewer2 duplicated |
| 13 | Population error rates can be inferred | NOT SUPPORTED | verified counterexamples in stated denominators only |
| 14 | The alternative boundary policy is deployable in real time | NOT DEPLOYABLE | it requires later-event outcome eligibility |
| 15 | The manuscript's 18 matched pairs and -2.64 pp mean are correct | SUPPORTED | rebuilt to 1e-12; 14 unchanged paths, 4 changed |

## Standing limitations carried forward

1. Two of 34 outcomes are strictly source-confirmed; seven have no recoverable document; twelve are
   image-only scans of which eleven were read here and one is illegible.
2. Two filings state the transaction did not require disclosure; one of them is the only censored
   event, so the survival tail rests on contested evidence.
3. No independent human labels exist; an annotation queue is supplied but not executed.
4. The cohort is small, clustered and retrospective; all intervals are exploratory, and with 34
   events the median is fixed by two order statistics.
5. Recovery is first return to the anchor, not durable recovery: 26 of 34 events fall further after
   being coded recovered.
6. Censoring is treated as independent, which truncation at a later event may violate.
7. Vendor price data cannot be redistributed; the price panel stays local.
