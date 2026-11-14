# ASEAN Event Registry V3

This isolated release audits and adjudicates contemporaneous event evidence for the
five-market, 292-security strict PIT universe. It also audits price provenance and
corporate-action readiness. The number 292 is a security-universe count, never an
event target.

The release preserves all V0-V1.6 and recovery-v2 artifacts, keeps the original
V1.2 quarantine field, and adds a separate V3 status. It stores copyright-safe
metadata rather than article bodies. The deterministic runner is:

`python scripts/event_recovery/event_registry_v3/run_event_registry_v3.py`

Key result: 1,424 strict V3 events across
36 securities are supported by the frozen
official pilot evidence, but incomplete historical archive coverage prevents a full
292-security census. Raw price adjustment semantics and corporate actions are also
unresolved, so no recovery-price panel and no recovery analysis are produced.

| gate | value | mechanical_evidence |
| --- | --- | --- |
| EVENT_REGISTRY_PILOT_READY | PASS_WITH_WARNINGS | strict_events=1424; markets_with_events=5/5; full_archives=1/5 |
| EVENT_REGISTRY_READY | FALSE | full_universe_securities_searched=50/292; coverage_complete=False |
| RECOVERY_PRICE_LAYER_READY | FALSE | unresolved_large_jumps=65; semantics_resolved=False; action_registry_complete=False |
| RECOVERY_RESTART_ALLOWED | FALSE | Logical AND of EVENT_REGISTRY_READY and RECOVERY_PRICE_LAYER_READY |
