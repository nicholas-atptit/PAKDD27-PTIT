# P2-A3.1 Vietnam semantic-ingestion integrity protocol

This is pre-outcome QA of all 16,143 newly acquired HOSE disclosure records. It does not revise ontology, semantic rules, event definitions, recovery definitions, census thresholds, eligibility methodology, or scientific history. Price and recovery information are forbidden inputs.

The audit tests population coverage, record/document linkage, semantic-input construction, language support, schema parity, positive controls, multiclass controls, and deterministic replay. Missingness is explicit and every NOT_ASSESSABLE row receives one mutually exclusive reason code under the YAML precedence.

The only permitted technical repair is to preserve the captured source category and decode/strip the already captured HOSE summary HTML into the existing V7 headline input. The V7 `classify` function is imported unchanged. There is no translation, new Vietnamese keyword rule, threshold change, document OCR, price use, cherry-picking, or semantic promotion.

If technical parity or language coverage fails, the zero-primary count is reported only as a pipeline output and is not interpreted as population absence. Vietnam remains 338/372 and all 34 unresolved census cells remain unresolved unless new external evidence is obtained.
