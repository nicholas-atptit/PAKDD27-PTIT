# Paper 2 semantic QA report

Primary branch: canonical V9 PRIMARY_SHOCK classification (80 events; deterministic, PIT-safe, price-free, cluster-controlled). Robustness branch: strict A1 aggregation reconstructed from individual votes of four separately configured blinded AI-review passes (never human): {'PRIMARY_SHOCK': 25, 'SECONDARY_EVENT': 275, 'ROUTINE_EVENT': 212, 'NOT_ASSESSABLE': 88}.

Aggregation rules: 4/4 CONSENSUS (408 rows); 3/4 MAJORITY (188 rows); 2-1-1 and 2-2 fail closed to NOT_ASSESSABLE (4 rows). No tie rule was frozen, so none is applied post hoc.

Known defect retained as a methodological finding: the supplied aggregate equals Reviewer A on every row and declares 29 primaries although only 25 satisfy the 3-of-4 rule; independent reconstruction identified aggregation inconsistencies that would otherwise have overstated semantic consensus and primary-event counts. Source-declared fields are preserved as provenance and never used as labels.

Approved wording: "Four separately configured blinded AI-review passes were retained at the individual-vote level and independently re-aggregated using prespecified fail-closed rules."
