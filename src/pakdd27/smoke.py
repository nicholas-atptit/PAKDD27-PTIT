"""MODE A — public smoke test.

Validates that the environment, the gate logic and the estimators execute correctly
on synthetic fixtures. It must never be read as reproduction of the published
empirical results: no restricted input is touched and no published number is asserted.

The checks themselves live in `tests/smoke/` so the same code runs under pytest in CI
and under `research smoke-test` in the container.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from . import paths, util

SMOKE_DIR = paths.APP_ROOT / "tests" / "smoke"


def run(log: util.Log) -> dict:
    if not SMOKE_DIR.is_dir():
        return {"status": "FAIL", "detail": f"smoke suite missing at {SMOKE_DIR}", "exit_code": util.EXIT_VERIFY_FAILED}
    env = os.environ.copy()
    env.update({
        "PYTHONPATH": os.pathsep.join([str(paths.SRC_ROOT), str(paths.SRC_ROOT / "release"),
                                       str(paths.APP_ROOT)]),
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONHASHSEED": "0",
        "MPLBACKEND": "Agg",
        "TZ": "UTC",
    })
    out = paths.OUT_ROOT / "smoke_test.log"
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-X", "utf8", "-m", "pytest", str(SMOKE_DIR), "-v", "--tb=short",
           "-p", "no:cacheprovider"]
    log(f"smoke-test: {' '.join(cmd)}")
    with out.open("w", encoding="utf-8") as fh:
        proc = subprocess.run(cmd, env=env, cwd=str(paths.APP_ROOT), stdout=fh, stderr=subprocess.STDOUT)
    text = out.read_text(encoding="utf-8", errors="replace")
    passed = text.count(" PASSED")
    failed = text.count(" FAILED") + text.count(" ERROR")
    summary = [ln for ln in text.splitlines() if ln.strip().startswith("=") and ("passed" in ln or "failed" in ln or "error" in ln)]
    payload = {
        "status": "PASS" if proc.returncode == 0 else "FAIL",
        "at_utc": util.utc(),
        "scope": "MODE_A_PUBLIC_SMOKE_TEST",
        "is_empirical_reproduction": False,
        "statement": ("Validates estimators, gate logic and output generation on synthetic "
                      "fixtures. It does not reproduce any published empirical result."),
        "checks_passed": passed,
        "checks_failed": failed,
        "pytest_returncode": proc.returncode,
        "summary": summary[-1].strip() if summary else "",
        "log": str(out),
        "environment": util.environment_receipt(),
    }
    util.write_json(paths.OUT_ROOT / "smoke_test.json", payload)
    log(f"smoke-test: {payload['status']} ({passed} passed, {failed} failed)")
    payload["exit_code"] = util.EXIT_OK if proc.returncode == 0 else util.EXIT_VERIFY_FAILED
    return payload
