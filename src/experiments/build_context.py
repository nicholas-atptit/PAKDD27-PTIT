"""Build the reusable pipeline context (prices + registry) once, then dump to cache.

Uses the ORIGINAL project modules unchanged so that gate ablations are genuine
re-executions of the historical implementation, not a re-implementation.
"""

# --------------------------------------------------------------------------- #
# Containerisation shim. Added by scripts/port_experiments.py.
# The experiment logic below is byte-identical to the executed original; only the
# absolute Windows path literals are resolved through the environment so the same
# script runs from an authorised read-only mount inside the container.
# --------------------------------------------------------------------------- #
import os as _os
from pathlib import Path as _Path

REPO = _Path(_os.environ.get("VDQ_REPOSITORY") or r"K:/VSEF NEW PAPER")
RELEASE = _Path(_os.environ.get("VDQ_RELEASE") or REPO / "paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
RWORK = _Path(_os.environ.get("VDQ_ROBUSTNESS_WORK") or r"K:/PAKDD27_ROBUSTNESS_20261113")
FINAL_WORK = _Path(_os.environ.get("VDQ_FINAL_WORK") or RWORK)
AUDIT_LEDGER = _Path(_os.environ.get("VDQ_AUDIT_LEDGER") or REPO / "PAKDD2027_AUDIT_20261112/logs/event_audit_full.csv")
RELEASE_SCRIPTS = RELEASE / "scripts"
# --------------------------------------------------------------------------- #
from common import *
import time
from pathlib import Path

# FROZEN-RELEASE GUARD: build_registry() calls common.save() for four artifacts.
# Redirect those writes to a sandbox so the sealed release is never rewritten.
_SANDBOX = Path(str(RWORK / "logs/sandbox_writes"))


def _sandboxed_save(df, name, *a, **k):
    _SANDBOX.mkdir(parents=True, exist_ok=True)
    out = _SANDBOX / Path(str(name)).name
    df.to_csv(out, index=False, encoding="utf-8-sig")
    log(f"[guard] intercepted write of {name} -> {out}")


import common as _common
_common.save = _sandboxed_save
from vdq import io, price_qc, pipeline
from e4_registry import build_registry

OUT = Path(str(RWORK / "data"))
OUT.mkdir(parents=True, exist_ok=True)

t0 = time.time()
params = json.loads((ROOT / 'config/historical_qc_params_v1_1.json').read_text(encoding='utf-8'))
log(f'params loaded {time.time()-t0:.1f}s')
prices = price_qc.classify(io.panel(), params, price_qc.suspension_evidence(io.population()))
log(f'prices classified {len(prices)} rows {time.time()-t0:.1f}s')
prices.to_parquet(OUT / 'prices_classified.parquet', index=False)
ctx = pipeline.build_context(params, prices)
ev = build_registry(ctx)
log(f'registry built {len(ev)} records {time.time()-t0:.1f}s')
ev.to_parquet(OUT / 'registry.parquet', index=False)
write(OUT / 'context_meta.json', dict(
    at_utc=utc(), rows_prices=int(len(prices)), rows_registry=int(len(ev)),
    params=params,
    panel_sha=sha(ROOT / 'config/e4_policy_v1.json'),
    gates=list(pipeline.GATES),
    source_release=str(ROOT),
))
log('done')
