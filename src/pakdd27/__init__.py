"""PAKDD 2027 event-data validity audit — reproduction control plane.

This package is the *only* new code shipped for reproducibility. It does not
compute any scientific result: it resolves mounts, validates inputs, orchestrates
the frozen pipeline, and compares regenerated artefacts with the published ones.

Frozen research code lives in `src/release/` (pipeline) and `src/experiments/`
(robustness and ablations); both are executed, never re-implemented here.
"""

__version__ = "1.0.0"
