# Reproducibility Report V4

Version: `ASEAN_EVENT_RECOVERY_V4_4.0.0`  
Frozen execution timestamp: `2026-08-24T00:00:00+00:00`  
Python: `3.13.5`  
Platform: `Windows-11-10.0.26200-SP0`

All inputs are frozen repository snapshots with hashes in `V4_INPUT_PROVENANCE_AUDIT.csv`. Acquisition and deterministic analysis are separated; V4 performed no live/nondeterministic acquisition. The semantic-review snapshot and both policy YAML files are frozen configuration inputs. Random seeds are not applicable because no stochastic model or inference ran.

Core hash match to the prior pipeline run: **True**. Details are in `DETERMINISTIC_REPLAY_V4.json`. Final byte-level confirmation can be obtained by rerunning once more and comparing `manifest.json`.

Package versions: `{"PyYAML": "6.0.3", "lifelines": "NOT_INSTALLED", "numpy": "2.2.6", "pandas": "2.3.3", "pyarrow": "23.0.1", "pytest": "9.0.3", "scipy": "1.17.1", "statsmodels": "0.14.6"}`.
