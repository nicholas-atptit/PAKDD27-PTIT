# Event Evidence Policy V3

The machine-readable policy was frozen at `2026-08-24T00:00:00+00:00` before V3
adjudication. It does not modify V1.6's two-independent-secondary-source experiment.

V3 separates article source tier from event validation status. A contemporaneous
official exchange/regulator/issuer disclosure can validate an event by itself when
entity, timestamp, semantics, provenance, taxonomy, and clustering all pass. Two
secondary sources validate only when their publication origins are genuinely
independent. A single secondary record is supported but not strict validated.

The original V1.2 `QUARANTINED` field remains immutable. V3 adds a separate status.
Validation is also separate from recovery admissibility: routine or dividend events
may be valid events while remaining excluded from any future recovery panel. Event
sign defaults to `NOT_ASSESSABLE`; neither sign nor materiality may use price outcomes.
