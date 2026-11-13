# Manifest control-file exclusion policy

Exclusion uses an EXACT filename whitelist only â€” no glob patterns, no directory-wide exclusions, no suffix-wide exclusions. The complete whitelist is:

- `DETERMINISTIC_REPLAY_P1.json` â€” Self-referential runtime verification artifact written after manifests; non-scientific control file. (scientific_content=FALSE, control_file=TRUE)
- `DETERMINISTIC_REPLAY_P2.json` â€” Self-referential runtime verification artifact written after manifests; non-scientific control file. (scientific_content=FALSE, control_file=TRUE)

Invariant: NO_SCIENTIFIC_ARTIFACT_CAN_BE_EXCLUDED_BY_CONTROL_POLICY=TRUE. Every output file of Paper 1 and Paper 2 must be in exactly one valid state: STATE A (scientific, manifested, not excluded) or STATE B (non-scientific control, unmanifested, exact whitelist match). No third state; no untracked files. The machine-verifiable audit lives in MANIFEST_CONTROL_FILE_EXCLUSION_AUDIT.csv.
