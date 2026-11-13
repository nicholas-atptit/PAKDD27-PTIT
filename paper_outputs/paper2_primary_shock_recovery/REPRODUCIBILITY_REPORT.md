# Paper 2 reproducibility report

Parent trust root TRUST_ROOT_V9 sha256 `59502339ea90d856a795ab82028d02a234fbd0ada944bb973bd141ae9a403fba` (unchanged; sidecar match True). Frozen at 2026-08-25T00:00:00+00:00.

- Protocol A1 frozen strictly before any recovery outcome exists (recovery_outcomes_previously_computed=FALSE; future_outcome_information_used_in_protocol_revision=FALSE).
- All builds read sealed upstream artifacts only; timestamps are constants; downstream processing replays byte-identically twice (see DETERMINISTIC_REPLAY_P2.json).
- Manifest hashes every artifact; SHA256SUMS.txt covers manifest.json plus all artifacts.
- No V0-V8 file is modified; no V10 exists; Paper 1 is a separate sibling release.

## Control-file exclusion policy

Manifests use an EXACT filename whitelist for non-scientific runtime verification artifacts (DETERMINISTIC_REPLAY_P1.json, DETERMINISTIC_REPLAY_P2.json). Every other Paper-1/Paper-2 output file is manifested and checksummed; the STATE-A/STATE-B audit (MANIFEST_CONTROL_FILE_EXCLUSION_AUDIT.csv) verifies zero invalid states and zero untracked files on every build.
