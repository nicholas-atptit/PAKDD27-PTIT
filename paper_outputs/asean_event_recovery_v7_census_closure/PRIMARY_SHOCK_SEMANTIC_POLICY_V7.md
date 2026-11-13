# V7 primary-shock semantic policy

Frozen on 2026-08-24 before V7 semantic adjudication.

A primary shock must be a contemporaneously documented, firm-specific event whose official title or metadata unambiguously identifies a material change in operating risk, financing risk, control, assets, legal/regulatory exposure, or expected cash flows. Price paths, returns, drawdowns, recovery, and statistical significance are forbidden classification inputs.

Automation may assign `HIGH_CONFIDENCE_PRIMARY_SHOCK` only for explicit concepts listed in the YAML policy, such as default, bankruptcy, formal suspension, plant fire/shutdown, formal merger, sanction, material judgment, major asset transaction, rights issue, capital reduction, rating action, material cyber breach, or major contract gain/termination. A generic category label is insufficient.

Ordinary dividends, routine earnings without a disclosed shock, meeting notices, ordinary appointments, routine financing documentation, administrative notices, minor ownership filings, and periodic reports fail as primary shocks. Context-dependent records enter `REQUIRES_SEMANTIC_REVIEW`; if authoritative context cannot resolve them, they finish `NOT_ASSESSABLE` and fail closed.

QA uses a deterministic, price-independent stratified sample of at least 300 candidates and two independently encoded reviewers. Thresholds and hard failures are specified in the YAML policy.
