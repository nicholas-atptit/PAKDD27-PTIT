# Paper 2 source-of-truth hierarchy

Evidence priority is executable or row-level evidence, then frozen protocol, then generated summaries, then manuscript prose. Immutable parent artifacts are verified but never rewritten.

| scientific_object | authority | status_boundary |
| --- | --- | --- |
| PIT universe and event census | P2_A3_MAXIMUM_FEASIBLE_CENSUS_SNAPSHOT.csv | Current pre-outcome census; incomplete in ID and MY |
| Semantic ontology | PRIMARY_SHOCK_SEMANTIC_POLICY_V7.yaml and semantic_validate_v7.py | Frozen V7 definitions; no outcome fields |
| Audited primary registry | AUDITED_A32B_PRIMARY_REGISTRY.csv | 249 current audited events; not the future final registry |
| Vietnam adjudication | P2_A32B_PRIMARY_ADJUDICATION.csv | Exclusive 169/155/6 disposition |
| Current event order | P2_A32C_EVENT_ORDER_AND_CENSOR_PLAN.csv | Provisional until final census rebuild |
| Permitted prices | FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet plus A3 SCB overlay | Documented adjusted or normalized sources; no outcomes |
| Price eligibility | P2_A32C_TECHNICAL_ELIGIBILITY_AUDIT.csv | Row-level current technical predicates |
| Effective event session | P2_EFFECTIVE_SESSION_POLICY_A2.md and a2.map_effective_session | Deterministic market-local mapping |
| Reference price | P2_REFERENCE_PRICE_POLICY_A2.md and a2.SecuritySeries.reference | Strictly pre-event; market-calendar staleness |
| Overlap and next-shock censoring | P2_OVERLAP_POLICY_A2.md and A3.2c current censor plan | Boundary is provisional before final census |
| Current MAIN cohort | Independent conjunction over P2_A32C_TECHNICAL_ELIGIBILITY_AUDIT.csv | 232 current technical events |
| Current STRICT cohort | Independent strict conjunction over the same audit | 60 evidence-sensitivity events |
| Resistance | recovery_math.drawdown_path and max_drawdown | Maximum reference-relative loss, not peak-to-trough MDD |
| Deterioration | recovery_math.deterioration | First tied minimum; one-based valid post-event session |
| Recovery | recovery_math.first_recovery_session | First one-based valid post-event session at or above reference |
| Stability/relapse | recovery_math.relapse_indicator | Single-session strict breach after recovery; unrecovered excluded |
| Authorization | P2_PROTOCOL_A2_FROZEN.md plus current census reconstruction | FALSE until all global and final-lineage gates pass |

## Parent integrity

| path | manifest_sha256 | artifacts_checked | status |
| --- | --- | --- | --- |
| paper_outputs/paper2_primary_shock_recovery | 98068b768c7c0e93b9dee87a482b8d9def0c175e811a9bed1c911e6b7e1b4843 | 91 | PASS |
| paper_outputs/paper2_primary_shock_recovery_a3 | 5ab65dd4a215eb6c821deba85a40811576fcc2ea8e17abdbf3db2ede0cf1ac1d | 45 | PASS |
| paper_outputs/paper2_primary_shock_recovery_a31 | b8bd9095cf9bf861fd4391f0489e112ead0ef99cb1e3a372de09acfa11b4f73b | 41 | PASS |
| paper_outputs/paper2_primary_shock_recovery_a32 | 58ca6a5257068a123a779d217acd3131cf2b3c267db514ff0f87bd4266455a8d | 35 | PASS |
| paper_outputs/paper2_primary_shock_recovery_a32b | f14888346850e40b0235fe2291fa84f036bbd1bbc44c70c271121f1caf65edf1 | 30 | PASS |
| paper_outputs/paper2_primary_shock_recovery_a32c | 161fbe0498829d0dfe94d1f3e18cfed528e93f8295da51e4d5d1d62dbb02002e | 12 | PASS |

## Conflict resolution

The A3.2c gate file uses several `FINAL_*` labels even though A2 states that ordering and censor plans are interim until the census is complete. The data rows remain authoritative for the current pre-outcome state; the `FINAL_*` status wording is not carried into this release. The frozen A2 future-final-census contract controls the status interpretation.
