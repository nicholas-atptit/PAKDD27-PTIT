# V6 reproducibility report

- Acquisition and deterministic analysis are separated. Raw Yahoo, KBS, official-exchange, and challenge snapshots are frozen under `raw_acquisition/`.
- Deterministic analysis performs no network access.
- Two complete deterministic replays compared 25 tracked artifacts; all hashes were identical: **PASS**.
- Focused V6 suite: 32 tests, 0 failures/errors.
- Full repository suite: 411 tests, 0 failures/errors.
- Legacy immutability: 624 artifacts checked, 0 modified.
- Runtime: Python 3.13.5 on Windows-11-10.0.26200-SP0.
- The manifest artifact inventory is serialized in sorted-path order and the checksum ledger includes the final manifest.
