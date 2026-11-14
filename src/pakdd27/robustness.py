"""MODE B — robustness reproduction: R1 leave-one-security-out, R2 boundary policy,
R3 evidence quality, R4 independent-label status, plus the independent
re-implementations of R2 and R3.

The ported scripts are the executed originals (see src/experiments/PORT_MANIFEST.json).
"""
from __future__ import annotations

from pathlib import Path

from . import artifacts, paths, util, workspace


def _collect(rwork: Path) -> dict:
    found = {}
    for sub in ("robustness", "ablations", "data", "logs"):
        d = rwork / sub
        if not d.is_dir():
            continue
        for p in sorted(d.rglob("*")):
            if p.is_file() and p.suffix in (".csv", ".json", ".md", ".xlsx"):
                found[str(p.relative_to(rwork))] = {
                    "bytes": p.stat().st_size,
                    "sha256": util.sha256(p),
                }
    return found


def run(log: util.Log, force: bool = False) -> dict:
    work_root = paths.WORK_ROOT
    work = workspace.ensure(paths.role("release"), work_root, log, force=force)
    rwork = work_root / "robustness"
    rwork.mkdir(parents=True, exist_ok=True)
    env = workspace.env_for(work, work_root)
    results = []
    log(f"robustness: {len(artifacts.ROBUSTNESS_STEPS)} steps in {rwork}")
    for script, label in artifacts.ROBUSTNESS_STEPS:
        path = paths.SRC_ROOT / "experiments" / script
        log(f"  -> {label} ({script})")
        r = util.run_step(path, rwork, env, paths.LOG_ROOT / "robustness" / f"{script[:-3]}.log")
        r["experiment_id"] = label
        results.append(r)
        if r["returncode"] != 0:
            log(f"  !! {script} failed rc={r['returncode']} log={r['log']}")
            return {"status": "FAIL", "failed_step": script, "steps": results,
                    "workspace": str(work), "outputs": _collect(rwork)}
        log(f"     ok {r['seconds']}s")
    payload = {
        "status": "PASS",
        "at_utc": util.utc(),
        "workspace": str(work),
        "robustness_work": str(rwork),
        "steps": results,
        "outputs": _collect(rwork),
        "environment": util.environment_receipt(),
    }
    util.write_json(paths.OUT_ROOT / "robustness" / "robustness_run.json", payload)
    return payload
