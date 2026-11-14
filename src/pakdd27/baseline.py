"""MODE B — baseline reproduction: B0 -> Final cohort, Tables 1-4, Figures 1-2.

Runs the frozen pipeline in a copied workspace. No result is written by this module;
every number comes out of `src/release/`.
"""
from __future__ import annotations

from pathlib import Path

from . import artifacts, paths, util, workspace


def _hash_artifacts(work: Path) -> dict:
    out = {}
    for rel in artifacts.DETERMINISTIC + artifacts.RESTRICTED_DERIVED:
        p = work / rel
        out[rel] = {
            "present": p.is_file(),
            "bytes": p.stat().st_size if p.is_file() else None,
            "sha256": util.sha256(p) if p.is_file() else None,
        }
    return out


def run(log: util.Log, force: bool = False, only: list[str] | None = None) -> dict:
    work_root = paths.WORK_ROOT
    work = workspace.ensure(paths.role("release"), work_root, log, force=force)
    env = workspace.env_for(work, work_root)
    steps = [s for s in artifacts.STEPS if not only or s in only]
    results = []
    log(f"baseline: {len(steps)} steps in {work}")
    for step in steps:
        log(f"  -> {step}")
        r = util.run_step(work / "scripts" / step, work, env,
                          paths.LOG_ROOT / "baseline" / f"{step[:-3]}.log")
        results.append(r)
        if r["returncode"] != 0:
            log(f"  !! {step} failed rc={r['returncode']} log={r['log']}")
            return {"status": "FAIL", "failed_step": step, "steps": results,
                    "workspace": str(work), "artifacts": _hash_artifacts(work)}
        log(f"     ok {r['seconds']}s")
    payload = {
        "status": "PASS",
        "at_utc": util.utc(),
        "workspace": str(work),
        "steps": results,
        "artifacts": _hash_artifacts(work),
        "environment": util.environment_receipt(),
    }
    util.write_json(paths.OUT_ROOT / "baseline" / "baseline_run.json", payload)
    return payload
