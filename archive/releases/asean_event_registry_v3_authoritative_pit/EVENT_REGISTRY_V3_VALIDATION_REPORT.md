# Event Registry V3 Validation Report

## Frozen invariants

- Strict universe: 292 securities, not an event quota.
- Unfiltered multi-arm union: 293 securities; EMI is outside strict PIT scope.
- V1.2 remains sealed with all original candidate statuses unchanged.
- Events are defined from contemporaneous evidence, never from later price paths.
- No recovery, drawdown, survival, relapse, or heterogeneity inference was run.

## Event validation

| status | events |
| --- | --- |
| VALIDATED_AUTHORITATIVE_PRIMARY | 1424 |
| QUARANTINED | 36 |

Strict validated events: 1,424; securities represented:
36; markets represented:
5/5. Entity-valid rate is
100.000%, timestamp-valid rate is
100.000%, duplicate V3 event IDs are
0, and future-leakage flags are
0.

## Timing and clustering

| timestamp_precision | timing_status | events |
| --- | --- | --- |
| DATE_ONLY | VALID | 361 |
| MINUTE | VALID | 572 |
| SECOND | VALID | 527 |

| record_role | records |
| --- | --- |
| INITIAL_EVENT | 1460 |
| FOLLOW_UP | 138 |
| DUPLICATE | 104 |
| EVENT_UPDATE | 24 |

## Source independence

Official primary evidence is self-validating only under the frozen Class A
requirements. Secondary records require origin-level independence. Same-origin
records are never counted as independent corroboration.

## Coverage limitation

| market | coverage_state | security_years |
| --- | --- | --- |
| Indonesia | COMPLETE | 17 |
| Indonesia | MANUAL_REQUIRED | 10 |
| Indonesia | NO_EVENT_FOUND_AFTER_COMPLETE_SEARCH | 1 |
| Indonesia | PARTIAL | 32 |
| Malaysia | COMPLETE | 60 |
| Philippines | COMPLETE | 10 |
| Philippines | MANUAL_REQUIRED | 10 |
| Philippines | NO_EVENT_FOUND_AFTER_COMPLETE_SEARCH | 2 |
| Philippines | PARTIAL | 38 |
| Thailand | COMPLETE | 37 |
| Thailand | MANUAL_REQUIRED | 10 |
| Thailand | NO_EVENT_FOUND_AFTER_COMPLETE_SEARCH | 13 |
| Vietnam | COMPLETE | 14 |
| Vietnam | PARTIAL | 46 |

The V3 pilot can assess the already frozen candidate evidence, but only
1/5 authoritative archives cover the full target
window in the sealed acquisition. Consequently the pilot is useful with warnings,
while the full-universe registry is not ready.

## Price validation

No price rewrite was performed. Duplicate price keys:
0; unresolved large jumps:
65; adjustment semantics resolved:
False.

## Gates

| gate | value | mechanical_evidence |
| --- | --- | --- |
| EVENT_REGISTRY_PILOT_READY | PASS_WITH_WARNINGS | strict_events=1424; markets_with_events=5/5; full_archives=1/5 |
| EVENT_REGISTRY_READY | FALSE | full_universe_securities_searched=50/292; coverage_complete=False |
| RECOVERY_PRICE_LAYER_READY | FALSE | unresolved_large_jumps=65; semantics_resolved=False; action_registry_complete=False |
| RECOVERY_RESTART_ALLOWED | FALSE | Logical AND of EVENT_REGISTRY_READY and RECOVERY_PRICE_LAYER_READY |
