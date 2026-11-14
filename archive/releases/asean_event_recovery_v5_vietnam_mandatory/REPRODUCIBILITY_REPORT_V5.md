# Reproducibility Report V5

The nondeterministic VCI/Vnstock retrieval is isolated in `raw_acquisition/` with per-file hashes and an acquisition manifest. The deterministic runner never calls the network. It reads the frozen acquisition snapshot and sealed repository inputs, writes stable sorted artifacts, and uses a fixed timestamp.

Focused and full repository test summaries are recorded in `TEST_RESULTS_V5.json`. Deterministic output hashes are compared across repeated executions in `DETERMINISTIC_REPLAY_V5.json`. `manifest.json` records artifact and source hashes; `SHA256SUMS.txt` provides a flat checksum ledger.

OpenScience was required by repository policy when available for scientific retrieval, but no OpenScience tool was exposed. That unavailability is recorded in the input provenance audit.
