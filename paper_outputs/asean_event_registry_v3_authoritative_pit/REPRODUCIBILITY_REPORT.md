# Reproducibility Report

Pipeline version: `ASEAN_EVENT_REGISTRY_V3_3.0.0`  
Frozen execution timestamp: `2026-08-24T00:00:00+00:00`  
Python: `3.13.5`  
Platform: `Windows-11-10.0.26200-SP0`

The runner consumes only frozen local snapshots. Official web routes were verified
outside the deterministic adjudication boundary, and no live response is required to
replay the release. All inputs and outputs are SHA-256 inventoried in `manifest.json`
and `SHA256SUMS.txt`.

Deterministic downstream replay: **PASS**.  
Legacy artifacts modified: **0**.  
Recovery analysis executed: **NO**.

Package versions: `{"PyYAML": "6.0.3", "numpy": "2.2.6", "pandas": "2.3.3", "pyarrow": "23.0.1", "pytest": "9.0.3"}`.
