# V7 overlapping-shock policy

Frozen on 2026-08-24 before any V7 recovery outcome is inspected.

The primary sample contains `ISOLATED_PRIMARY_SHOCK` events: no later semantically validated primary shock for the same security may occur before the earlier of first recovery and 100 observed trading sessions. The main alternative censors follow-up at the next primary shock. Additional robustness specifications retain all events with security-clustered inference and exclude overlaps within 20 or 40 sessions. Event identity and overlap adjudication never use price outcomes.
