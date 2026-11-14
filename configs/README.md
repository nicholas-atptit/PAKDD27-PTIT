# `configs/` — frozen analysis configuration

Read-only copies of the configuration that defines every gate, threshold and estimand. They
are here so a reviewer can read the analysis policy without unpacking the licensed bundle.

| File | Defines |
|---|---|
| `historical_qc_params_v1_1.json` | VDQ-QC-1.1.0 parameters: stale-run threshold, discontinuity return, suspension evidence window, reference staleness ceiling, canonicalisation windows (C1–C6), horizons 20/40/60/100, relapse window and threshold, market cut-offs, bootstrap seed |
| `final_analysis_v1.json` | the pre-specified support rule, primary estimand, common-support definition, cluster bootstrap configuration |
| `e4_policy_v1.json` | engine policy: fresh-evaluation sample size and seed, trace rules, scope |
| `PRIMARY_SHOCK_SEMANTIC_POLICY_V7.yaml` | the V7 semantic policy that the registry was built against |

These are byte-identical to the files inside
`archive/releases/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/config/`. The pipeline reads its
own copy from the mounted release; nothing here is edited between runs, and the SHA-256 of
two of them (`final_analysis_v1.json`, `historical_qc_params_v1_1.json`) is recorded in
`data/manifests/restricted_inputs.json` so a change would be detected.
