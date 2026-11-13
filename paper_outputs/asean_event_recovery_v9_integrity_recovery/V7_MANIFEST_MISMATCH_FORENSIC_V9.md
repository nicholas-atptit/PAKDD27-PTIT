# V7 manifest mismatch forensic V9

Classification: **A. NON_ANALYTICAL_POST_SEAL_DRIFT**. The current file is one byte (`c`) and hashes to `2e7d2c03a9507ae265ecf5b5356885a53393a2029d241394997265a1a25aefc6`. The V7 finalizer deterministically reconstructs a 1,502-byte CRLF manuscript whose hash is exactly the sealed `684453236c8a7f78b44a38b92a7fd7aaba72fc31a238fccd09a1a73ccebaca97`; that copy is preserved under `forensics/` without modifying V7. The manuscript is generated after analytical outputs, is absent from the V7 deterministic replay input/output set, and is not read by V7 or V8 analytical code. Consequently the scientific lineage is intact while the original V7 seal remains invalid. The agent cannot attribute who or what replaced the file.

| artifact | expected_hash | observed_hash | file_type | analytical_input | analytical_output_only | referenced_by_code | referenced_by_manifest | downstream_dependencies | scientific_effect | release_integrity_effect |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| paper_outputs/asean_event_recovery_v7_census_closure/MANUSCRIPT_FINDINGS_V7.md | 684453236c8a7f78b44a38b92a7fd7aaba72fc31a238fccd09a1a73ccebaca97 | 2e7d2c03a9507ae265ecf5b5356885a53393a2029d241394997265a1a25aefc6 | MARKDOWN_MANUSCRIPT_SUMMARY | False | True | WRITE_ONLY_IN_V7_FINALIZER;INTEGRITY_DIAGNOSTIC_IN_V8 | True | V7_CANONICAL_REGISTRY=NO;V7_CENSUS_LEDGER=NO;V7_SEMANTIC_ADJUDICATION=NO;V7_GATES=NO;V8_STARTING_STATE=INTEGRITY_DIAGNOSTIC_ONLY;V8_REGISTRY=NO;V8_ACQUISITION=NO;V8_SEMANTICS=NO;V8_ELIGIBILITY=NO;V8_DETERMINISTIC_OUTPUTS=INTEGRITY_REPORT_ONLY | NONE;NO_ANALYTICAL_STAGE_READS_THIS FILE | ORIGINAL_V7_SEAL_INVALID;V8_LEGACY_CHAIN_INVALID;NEW_TRUST_ROOT_REQUIRED |

## Historical-copy search

| location | searched | result |
| --- | --- | --- |
| GIT_HISTORY | True | PATH_UNTRACKED;NO_COPY |
| BACKUP_AND_ARCHIVE_DIRECTORIES | True | NO_EXACT_FILE_COPY_FOUND |
| V7_DETERMINISTIC_REPLAY | True | MANUSCRIPT_NOT_IN_22_PRE_FINALIZER_REPLAY_OUTPUTS |
| V7_FINALIZER_SOURCE | True | EXACT_BYTES_RECONSTRUCTED_AND_HASH_VERIFIED:684453236c8a7f78b44a38b92a7fd7aaba72fc31a238fccd09a1a73ccebaca97 |
