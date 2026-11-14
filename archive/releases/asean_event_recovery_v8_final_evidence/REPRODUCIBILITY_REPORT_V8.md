# V8 reproducibility report

Deterministic replay: **PASS**. Two clean derivative builds compared 59 artifacts with 0 hash mismatches.

Focused tests: 36 run, 0 substantive failures. Full repository: 462 run, 0 substantive failures.

Legacy audit: 3131 files checked, 0 modified during V8, 1 pre-existing manifest mismatch. Because the pre-existing V7 mismatch remains, V8 is reproducible but cannot be declared a valid sealed release.
