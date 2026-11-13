# Census-gap reconciliation report

Two DIFFERENT quantities are reported and must never be conflated:

- **OVERALL_ONLY_GAP**: ceil(target_share * 1488) minus current overall terminal cells â€” the arithmetic shortfall of the pooled denominator.
- **JOINT_PER_MARKET_GAP**: the sum of the four independent per-market ceiling gaps â€” the operational minimum number of correctly TARGETED cell closures needed to satisfy the four-market census condition simultaneously.

## 80% reconciliation

- Overall: ceil(0.80 * 1488) = 1191; current 771; OVERALL_ONLY_GAP_TO_80 = **420**.
- Indonesia: ceil(0.80 * 354) = 284; current 177; gap 107
- Malaysia: ceil(0.80 * 258) = 207; current 60; gap 147
- Thailand: ceil(0.80 * 504) = 404; current 420; gap 0
- Vietnam: ceil(0.80 * 372) = 298; current 114; gap 184
- JOINT_PER_MARKET_GAP_TO_80 = **438** correctly targeted closures (not merely 420 arbitrary closures).

## All targets (integer ceiling arithmetic recomputed directly)

| target_pct | overall_target | overall_current | overall_only_gap | ID_gap | MY_gap | TH_gap | VN_gap | joint_per_market_gap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 80% | 1191 | 771 | 420 | 107 | 147 | 0 | 184 | 438 |
| 85% | 1265 | 771 | 494 | 124 | 160 | 9 | 203 | 496 |
| 90% | 1340 | 771 | 569 | 142 | 173 | 34 | 221 | 570 |
| 95% | 1414 | 771 | 643 | 160 | 186 | 59 | 240 | 645 |
| 98% | 1459 | 771 | 688 | 170 | 193 | 74 | 251 | 688 |
| 100% | 1488 | 771 | 717 | 177 | 198 | 84 | 258 | 717 |

All values are computed by integer ceiling arithmetic from live artifacts and cross-checked against an INDEPENDENT oracle that reads only denominators and current terminal counts (never the generated gap artifacts). Oracle-verified pairs (overall-only / joint-per-market): 80%: 420/438; 85%: 494/496; 90%: 569/570; 95%: 643/645; 98%: 688/688; 100%: 717/717. The pre-fix regression pairs 351/497, 569/631, 643/683, and 688/713 are rejected and are not emitted by any census-gap table.
