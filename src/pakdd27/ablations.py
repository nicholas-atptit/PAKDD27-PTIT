"""MODE B — six quality-gate removal ablations, executed on the original pipeline.

Each gate is removed through the historical implementation's own `omit` switch, one
at a time, from an identical baseline context. Nothing is carried between runs.
"""
from __future__ import annotations

from pathlib import Path

from . import artifacts, paths, util, workspace


def _collect(fwork: Path) -> dict:
    found = {}
    for p in sorted(fwork.rglob("*")):
        if p.is_file() and p.suffix in (".csv", ".json", ".xlsx"):
            found[str(p.relative_to(fwork))] = {"bytes": p.stat().st_size, "sha256": util.sha256(p)}
    return found


def run(log: util.Log, force: bool = False) -> dict:
    work_root = paths.WORK_ROOT
    work = workspace.ensure(paths.role("release"), work_root, log, force=force)
    fwork = work_root / "final"
    fwork.mkdir(parents=True, exist_ok=True)
    env = workspace.env_for(work, work_root)
    results = []
    log(f"ablations: {len(artifacts.ABLATION_STEPS)} steps in {fwork}")
    for script, label in artifacts.ABLATION_STEPS:
        path = paths.SRC_ROOT / "experiments" / script
        log(f"  -> {label} ({script})")
        r = util.run_step(path, fwork, env, paths.LOG_ROOT / "ablations" / f"{script[:-3]}.log")
        r["experiment_id"] = label
        results.append(r)
        if r["returncode"] != 0:
            log(f"  !! {script} failed rc={r['returncode']} log={r['log']}")
            return {"status": "FAIL", "failed_step": script, "steps": results,
                    "workspace": str(work), "outputs": _collect(fwork)}
        log(f"     ok {r['seconds']}s")
    payload = {
        "status": "PASS",
        "at_utc": util.utc(),
        "workspace": str(work),
        "final_work": str(fwork),
        "steps": results,
        "outputs": _collect(fwork),
        "environment": util.environment_receipt(),
    }
    util.write_json(paths.OUT_ROOT / "ablations" / "ablations_run.json", payload)
    return payload
