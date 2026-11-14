"""Small shared helpers: hashing, logging, subprocess execution, receipts."""
from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_BLOCKED_MISSING_DATA = 3
EXIT_VERIFY_FAILED = 4
EXIT_PIPELINE_FAILED = 5


def utc() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def tree_bytes(root: Path) -> int:
    return sum(p.stat().st_size for p in root.rglob("*") if p.is_file())


class Log:
    """Console + file logger. Never swallows a failure."""

    def __init__(self, path: Path | None = None):
        self.path = path
        if path:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("", encoding="utf-8")

    def __call__(self, msg: str) -> None:
        line = f"{utc()} {msg}"
        print(line, flush=True)
        if self.path:
            with self.path.open("a", encoding="utf-8") as f:
                f.write(line + "\n")


def environment_receipt() -> dict:
    import numpy
    import pandas
    import pyarrow

    return {
        "python": sys.version.split()[0],
        "python_executable": sys.executable,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "pandas": pandas.__version__,
        "numpy": numpy.__version__,
        "pyarrow": pyarrow.__version__,
        "cpu_count": os.cpu_count(),
    }


def run_step(script: Path, cwd: Path, env: dict, log_path: Path, timeout: int | None = None) -> dict:
    """Execute one frozen pipeline script in a clean subprocess and capture its log."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    started = time.time()
    cmd = [sys.executable, "-X", "utf8", str(script)]
    with log_path.open("w", encoding="utf-8") as fh:
        proc = subprocess.run(cmd, cwd=str(cwd), env=env, stdout=fh, stderr=subprocess.STDOUT, timeout=timeout)
    return {
        "script": script.name,
        "returncode": proc.returncode,
        "seconds": round(time.time() - started, 1),
        "log": str(log_path),
        "command": cmd,
    }


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False, default=str), encoding="utf-8")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def fail(msg: str, code: int) -> int:
    print(f"ERROR: {msg}", file=sys.stderr, flush=True)
    return code
