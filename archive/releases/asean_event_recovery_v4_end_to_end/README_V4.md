# ASEAN Event Recovery V4

This is the isolated, fail-closed V4 release. It preserves every sealed V0--V3 artifact, freezes a price-independent event ontology, constructs a documented adjusted-price proof of concept for 109 securities in Indonesia/Malaysia/Thailand, expands the acquisition ledger to all 1,752 security-years, integrates event and price eligibility, and stops before inference because the event registry remains incomplete.

Key result: `RECOVERY_PRICE_LAYER_READY = PARTIAL`, `EVENT_REGISTRY_READY = FALSE`, `RECOVERY_RESTART_ALLOWED = FALSE`, and `PAPER_EMPIRICAL_CORE_READY = FALSE`.

Run with:

```powershell
C:\Users\luong\.venv\Scripts\python.exe scripts\event_recovery\recovery_v4\run_recovery_v4.py
```

Recovery/survival outputs are deliberately absent. See `V4_FULL_RESULTS_REPORT.md` and `V4_READINESS_GATES.json`.
