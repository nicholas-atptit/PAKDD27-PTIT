# `data/sample/` — why there are no sample files

MODE A needs fixtures, but shipping them as static files would let them drift away from the
code they exercise. They are generated deterministically in memory instead:

- `tests/smoke/conftest.py` builds a synthetic three-security panel and a synthetic event
  registry, with a deliberate zero-volume carry-forward run, a post-run discontinuity, a
  second primary shock, and a never-recovering path.
- The tests then run the **real** frozen functions (`price_qc.classify`,
  `registry_qc.canonicalize`, `e4_measure.measure`, `vdq.estimands`) against them.

This means a fixture cannot go stale: if the gate logic changes, the tests change with it,
and any implementation that stops honouring the published semantics fails immediately.

The public evidence ledgers live in `data/public/audit/`; the restricted bundle contract is
in `data/manifests/restricted_inputs.json` and `DATA_AVAILABILITY.md` §7.
