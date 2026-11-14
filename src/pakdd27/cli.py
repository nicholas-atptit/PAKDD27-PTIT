"""`research` — the stable reproduction CLI.

    research validate            inputs, schema, hashes, pins            -> 0 / 2 / 3 / 4
    research smoke-test          MODE A functional test, no data        -> 0 / 4
    research reproduce-baseline  B0 -> Final, tables, figures           -> 0 / 3 / 5
    research reproduce-robustness R1..R4 + independent re-implementations -> 0 / 3 / 5
    research reproduce-ablations six gate removal experiments           -> 0 / 3 / 5
    research reproduce           all of the above, in dependency order  -> 0 / 3 / 5
    research verify              compare with published values          -> 0 / 3 / 4
    research report              print the acceptance summary

Exit codes are meaningful: 0 success, 2 usage, 3 blocked on missing authorised data,
4 verification failed, 5 pipeline error. A missing mandatory input never returns 0.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from . import paths, util

COMMANDS = {
    "validate": "Check mounts, schema, SHA-256, dependency pins and configuration.",
    "smoke-test": "MODE A: functional test on synthetic fixtures; no restricted data.",
    "reproduce-baseline": "MODE B: reproduce B0, Final, Tables 1-4 and Figures 1-2.",
    "reproduce-robustness": "MODE B: reproduce R1, R2, R3 (+ R4 status, independent R2/R3).",
    "reproduce-ablations": "MODE B: execute all six quality-gate removal experiments.",
    "reproduce": "MODE B: run every independently reproducible pipeline in order.",
    "verify": "Compare regenerated outputs with published values and tolerances.",
    "report": "Print the acceptance summary from the last run.",
    "selfcheck": "Verify the interpreter, pins and mounts without running science.",
    "help": "Show this message.",
}


def _usage() -> int:
    print("PAKDD27-PTIT reproducibility CLI\n")
    for name, desc in COMMANDS.items():
        print(f"  research {name:<22} {desc}")
    print("\nOptions: --deep (validate: hash every bundle file), --force (rebuild workspace)")
    return util.EXIT_OK


def _selfcheck() -> int:
    import importlib.metadata as md

    ok = True
    print(f"python      : {sys.version.split()[0]}")
    print(f"app root    : {paths.APP_ROOT}")
    print(f"data root   : {paths.DATA_ROOT} ({'present' if paths.DATA_ROOT.is_dir() else 'ABSENT'})")
    print(f"work root   : {paths.WORK_ROOT}")
    print(f"output root : {paths.OUT_ROOT}")
    for pkg, want in (("pandas", "3.0.1"), ("numpy", "2.2.6"), ("pyarrow", "23.0.1"),
                      ("scipy", "1.16.1"), ("matplotlib", "3.10.5"), ("pytest", "9.0.2")):
        try:
            got = md.version(pkg)
        except md.PackageNotFoundError:
            print(f"{pkg:<12}: MISSING")
            ok = False
            continue
        flag = "ok" if got == want else f"MISMATCH (want {want})"
        print(f"{pkg:<12}: {got} {flag}")
        ok = ok and got == want
    for mod in ("pakdd27", "vdq", "vdq.estimands", "vdq.pipeline", "vdq.price_qc"):
        try:
            __import__(mod)
            print(f"import {mod:<12}: ok")
        except Exception as exc:
            print(f"import {mod:<12}: FAILED ({exc!r})")
            ok = False

    # `common` and the measurement modules read config/run_v1.json from a workspace, so
    # the import is exercised against a throwaway workspace rather than skipped. This is
    # the same resolution path a real run takes.
    scratch = paths.WORK_ROOT / ".selfcheck"
    (scratch / "config").mkdir(parents=True, exist_ok=True)
    cfg = scratch / "config" / "run_v1.json"
    if not cfg.is_file():
        cfg.write_text('{"version":"SELFCHECK","repository":"/nonexistent",'
                       '"source_reconciliation":"/nonexistent","human_release":"/nonexistent",'
                       '"historical":"/nonexistent","human_workbook":"/nonexistent"}', encoding="utf-8")
    prior = os.environ.get("VDQ_WORKSPACE")
    os.environ["VDQ_WORKSPACE"] = str(scratch)
    try:
        for mod in ("common", "e4_measure", "e4_registry"):
            try:
                __import__(mod)
                print(f"import {mod:<12}: ok (workspace-configured)")
            except Exception as exc:
                print(f"import {mod:<12}: FAILED ({exc!r})")
                ok = False
    finally:
        if prior is None:
            os.environ.pop("VDQ_WORKSPACE", None)
        else:
            os.environ["VDQ_WORKSPACE"] = prior
    return util.EXIT_OK if ok else util.EXIT_VERIFY_FAILED


def _require_data(log: util.Log) -> int | None:
    """Every MODE B command passes through here."""
    missing = [n for n in paths.REQUIRED_ROLES if not paths.role(n).is_dir()]
    if missing:
        log(f"BLOCKED_MISSING_DATA: missing bundle roles {missing} under {paths.DATA_ROOT}")
        log("  MODE B requires authorised inputs. See DATA_AVAILABILITY.md; run "
            "'research smoke-test' for the data-free check.")
        return util.EXIT_BLOCKED_MISSING_DATA
    return None


def _report() -> int:
    import json

    lines = ["PAKDD27-PTIT acceptance summary", ""]
    for name, rel in (("validate", "logs"), ("baseline", "baseline/baseline_run.json"),
                      ("robustness", "robustness/robustness_run.json"),
                      ("ablations", "ablations/ablations_run.json"),
                      ("verification", "verification_report.json"),
                      ("smoke", "smoke_test.json")):
        p = paths.OUT_ROOT / rel
        if p.is_dir():
            files = sorted(p.glob("validate_*.json"))
            p = files[-1] if files else None
        if p and Path(p).is_file():
            try:
                d = json.loads(Path(p).read_text(encoding="utf-8"))
            except Exception:
                lines.append(f"{name:<13} unreadable: {p}")
                continue
            status = d.get("overall_status") or d.get("status") or d.get("exit_code")
            lines.append(f"{name:<13} {status}  ({p})")
        else:
            lines.append(f"{name:<13} NOT RUN")
    print("\n".join(lines))
    return util.EXIT_OK


def _prepare_roots() -> int | None:
    """Make the writable roots usable, or explain why they are not.

    A bind-mount source that does not exist on the host can be created as a *file* by some
    Docker backends. That shows up later as `FileExistsError: /research/outputs/logs`, which
    is useless to a researcher. This turns it into an actionable message.
    """
    for label, root in (("output", paths.OUT_ROOT), ("work", paths.WORK_ROOT)):
        try:
            if root.exists() and not root.is_dir():
                print(f"ERROR: {label} root {root} exists but is not a directory.\n"
                      f"       On Windows, Docker creates a missing bind-mount source as a file.\n"
                      f"       Delete it and create the directory before running:\n"
                      f"         rm {root} && mkdir -p {root}\n"
                      f"       or set PAKDD_{label.upper()}_DIR to an existing directory.",
                      file=sys.stderr)
                return util.EXIT_USAGE
            root.mkdir(parents=True, exist_ok=True)
        except PermissionError:
            uid = os.getuid() if hasattr(os, "getuid") else "?"  # noqa: B009 - absent on Windows
            print(f"ERROR: {label} root {root} is not writable by uid {uid}.\n"
                  f"       Mount it writable, or set PAKDD_{label.upper()}_DIR.", file=sys.stderr)
            return util.EXIT_USAGE
        except OSError as exc:
            print(f"ERROR: cannot use {label} root {root}: {exc}", file=sys.stderr)
            return util.EXIT_USAGE
    try:
        paths.LOG_ROOT.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print(f"ERROR: cannot create log directory {paths.LOG_ROOT}: {exc}", file=sys.stderr)
        return util.EXIT_USAGE
    return None


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("help", "-h", "--help"):
        return _usage()
    cmd, rest = argv[0], argv[1:]
    if cmd not in COMMANDS:
        print(f"unknown command: {cmd}", file=sys.stderr)
        return _usage() or util.EXIT_USAGE

    deep = "--deep" in rest
    force = "--force" in rest

    if cmd == "selfcheck":
        return _selfcheck()
    if cmd == "report":
        return _report()

    prepared = _prepare_roots()
    if prepared is not None:
        return prepared
    log = util.Log(paths.LOG_ROOT / f"{cmd}.log")
    if cmd == "validate":
        from . import validate as v
        code, _ = v.run(deep=deep, log=log)
        return code

    if cmd == "smoke-test":
        from . import smoke
        return smoke.run(log)["exit_code"]

    blocked = _require_data(log)
    if blocked is not None:
        return blocked

    if cmd in ("reproduce", "reproduce-baseline", "reproduce-robustness", "reproduce-ablations"):
        from . import ablations, baseline, robustness, validate as v

        code, receipt = v.run(deep=False, log=log)
        if code == util.EXIT_BLOCKED_MISSING_DATA:
            log("validate could not confirm the inputs; refusing to run")
            return util.EXIT_BLOCKED_MISSING_DATA
        if code != util.EXIT_OK:
            log("validate reported failures; refusing to run a pipeline on unverified inputs")
            return code

        plan = {
            "reproduce-baseline": ["baseline"],
            "reproduce-robustness": ["robustness"],
            "reproduce-ablations": ["ablations"],
            "reproduce": ["baseline", "robustness", "ablations"],
        }[cmd]

        for stage in plan:
            if stage == "baseline":
                res = baseline.run(log, force=force)
            elif stage == "robustness":
                res = robustness.run(log, force=False)
            else:
                res = ablations.run(log, force=False)
            if res["status"] != "PASS":
                log(f"{stage} FAILED at {res.get('failed_step')}")
                return util.EXIT_PIPELINE_FAILED

        if cmd == "reproduce":
            from . import verify as vf
            report = vf.run(log)
            if report.get("overall_status") != "PASS":
                log(f"verification status: {report.get('overall_status')}")
                return util.EXIT_VERIFY_FAILED
        return util.EXIT_OK

    if cmd == "verify":
        from . import verify as vf
        report = vf.run(log)
        return util.EXIT_OK if report.get("overall_status") == "PASS" else util.EXIT_VERIFY_FAILED

    return util.EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())
