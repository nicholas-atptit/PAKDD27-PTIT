# V8 data and methods manuscript working draft

## Title

Evidence-constrained construction of a point-in-time corporate-disclosure registry across four ASEAN large-cap equity universes

## Abstract

We construct a point-in-time disclosure registry for 248 securities across Indonesia, Malaysia, Thailand, and Vietnam over 2021–2026. The price layer supports 226 securities, but the event denominator is terminal for only 771 of 1,488 security-year cells (51.8%). We audit a V7 attrition defect that conflated row-level technical eligibility with dataset-level census authorization, preserving 44 technically eligible primary events while correctly authorizing zero recovery observations. Official full-document review resolves seven observed Vietnam semantic targets as routine or secondary events; it does not establish that Vietnam experienced no primary shocks because 258 Vietnam cells remain nonterminal. A dual recall audit also fails its frozen sensitivity thresholds. We therefore fail closed and do not estimate drawdown, recovery, survival, relapse, heterogeneity, or predictive models.

## 1. Introduction

Event-recovery studies are vulnerable to incomplete disclosure archives, outcome-driven event discovery, duplicate update chains, contaminated price histories, and conditioning on eventual recovery. This release treats those threats as explicit authorization gates rather than narrative caveats.

## 2. Data and PIT universe

The strict universe contains 59 Indonesian, 43 Malaysian, 84 Thai, and 62 Vietnamese securities. It is not narrowed in V8. The target period remains 2021–2026.

## 3. Event census construction

The registry contains 39,496 validated disclosure clusters. Disclosure validity is distinct from primary-shock validity. Terminal evidence exists for 771 cells; 717 require public manual, paid, issuer, or exchange acquisition. Failed access is never interpreted as zero events.

## 4. Semantic and clustering validation

The frozen evidence hierarchy prioritizes official full documents. Only 7 mandatory semantic targets gained new official full-document evidence in V8. All were Vietnam records and none became a primary shock. The remaining unbounded ambiguity prevents semantic authorization. All 30 high-density clustering-review cells were explicitly adjudicated, with no unresolved primary cluster.

## 5. Recall validation

The open challenge selects 400 cells, but only 100 possess frozen independent multi-route captures. Its one-sided 95% exact upper bound on the primary-miss probability is 0.0295. Positive-control known-event rediscovery is 0.0000. These fail the prespecified publication thresholds.

## 6. Price integrity and eligibility

The sealed price layer remains 226/248 ready. Targeted review identifies 4 price-unresolved securities containing a metadata-level primary shock; none receives a lower-standard patch. V8 separates 44 technically eligible observations from 0 authorized observations.

## 7. Recovery framework

Future authorized analysis will operationalize Resistance as maximum drawdown, Deterioration as time to bottom, Recovery as right-censored time to regain the pre-event reference price, and Stability as post-recovery relapse.

## 8. Results

Recovery results are not assessable. `RECOVERY_RESTART_ALLOWED_V8 = FALSE`. No KM, RMST, log-rank, Cox, AFT, competing-risk, relapse, or robustness output is fabricated.

## 9. Limitations

Material archive gaps remain concentrated in early years and in Indonesia, Malaysia, and Vietnam. Full documents remain unavailable for most ambiguous title candidates. The strengthened recall challenge lacks adequate evaluable retrieval and positive-control sensitivity. No two-human-reviewer semantic exercise was available. The sealed V7 manifest also has a pre-existing mismatch in `MANUSCRIPT_FINDINGS_V7.md`, making final V8 sealing invalid even though V8 does not mutate that file.

## 10. Conclusion

V8 strengthens the evidence architecture and records exact remaining acquisition requirements, but the empirical recovery core is not authorized. The scientifically defensible contribution is methodological and data-audit oriented rather than an estimate of post-shock recovery.
