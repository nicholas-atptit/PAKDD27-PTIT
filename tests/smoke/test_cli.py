"""CLI contract: command surface, exit codes and fail-closed behaviour.

These checks run without any restricted data, exactly as public CI does.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]


def _run(args, data_root: str) -> subprocess.CompletedProcess:
    # Scratch dirs live in a temp dir: the image runs as a non-root user and must never
    # be asked to write inside /app.
    scratch = Path(tempfile.mkdtemp(prefix="pakdd27_cli_"))
    env = os.environ.copy()
    env.update({
        "PYTHONPATH": os.pathsep.join([str(REPO / "src"), str(REPO / "src" / "release")]),
        "PAKDD_DATA_ROOT": data_root,
        "PAKDD_OUT_ROOT": str(scratch / "outputs"),
        "PAKDD_WORK_ROOT": str(scratch / "work"),
        "PYTHONDONTWRITEBYTECODE": "1",
    })
    return subprocess.run([sys.executable, "-X", "utf8", "-m", "pakdd27.cli", *args],
                          capture_output=True, text=True, env=env, cwd=str(scratch), timeout=600)


def test_command_surface_is_declared():
    sys.path.insert(0, str(REPO / "src"))
    from pakdd27.cli import COMMANDS

    required = {"validate", "smoke-test", "reproduce-baseline", "reproduce-robustness",
                "reproduce-ablations", "reproduce", "verify"}
    assert required <= set(COMMANDS)


def test_help_succeeds_and_lists_every_command():
    r = _run(["help"], "/nonexistent/pakdd-bundle")
    assert r.returncode == 0
    for name in ("validate", "smoke-test", "reproduce", "verify"):
        assert name in r.stdout


def test_selfcheck_confirms_the_pins():
    r = _run(["selfcheck"], "/nonexistent/pakdd-bundle")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "pandas" in r.stdout and "ok" in r.stdout


@pytest.mark.parametrize("cmd", ["reproduce", "reproduce-baseline", "reproduce-robustness",
                                 "reproduce-ablations"])
def test_mode_b_refuses_to_run_without_authorised_data(cmd):
    r = _run([cmd], "/nonexistent/pakdd-bundle")
    assert r.returncode == 3, f"{cmd} returned {r.returncode}; missing data must exit 3"
    combined = r.stdout + r.stderr
    assert "BLOCKED_MISSING_DATA" in combined
    assert "DATA_AVAILABILITY.md" in combined


def test_validate_reports_blocked_not_success_without_data():
    r = _run(["validate"], "/nonexistent/pakdd-bundle")
    assert r.returncode == 3
    assert "BLOCKED_MISSING_DATA" in (r.stdout + r.stderr)


def test_unknown_command_is_usage_error():
    r = _run(["frobnicate"], "/nonexistent/pakdd-bundle")
    assert r.returncode in (0, 2)
    assert "unknown command" in (r.stdout + r.stderr)


def test_expected_results_schema_is_complete():
    payload = json.loads((REPO / "reproducibility" / "expected_results.json").read_text(encoding="utf-8"))
    required = {
        "experiment_id", "stage", "estimator", "expected_value", "tolerance",
        "status_expected", "output_path",
    }
    allowed = {"PASS", "FAIL", "BLOCKED_MISSING_DATA", "NOT_IDENTIFIED", "NOT_ESTABLISHED"}
    assert payload["experiments"], "the expected-results file must declare experiments"
    for e in payload["experiments"]:
        assert required <= set(e), f"{e.get('experiment_id')} is missing report fields"
        assert e["status_expected"] in allowed
        assert e["tolerance"]["kind"] in {"exact", "absolute", "relative", "sha256_identity"}
        if e["status_expected"] in {"NOT_IDENTIFIED", "NOT_ESTABLISHED"}:
            assert e["expected_value"] is None, (
                f"{e['experiment_id']} is {e['status_expected']} and must not carry a numeric value")


def test_no_experiment_is_silently_declared_pass_without_a_value():
    payload = json.loads((REPO / "reproducibility" / "expected_results.json").read_text(encoding="utf-8"))
    for e in payload["experiments"]:
        if e["status_expected"] == "PASS" and e["tolerance"]["kind"] in ("absolute", "relative"):
            assert e["expected_value"] is not None, (
                f"{e['experiment_id']} is declared PASS but carries no comparison value")


def test_paper_headline_numbers_are_represented():
    payload = json.loads((REPO / "reproducibility" / "expected_results.json").read_text(encoding="utf-8"))
    ids = {e["experiment_id"] for e in payload["experiments"]}
    for required in ("corpus.exchange_disclosure_frame", "corpus.reviewed_registry",
                     "final.outcome_records", "final.distinct_price_episodes",
                     "matched.source_linked_pairs", "main.mrl_median"):
        assert required in ids, f"{required} missing from expected results"
    values = {e["experiment_id"]: e["expected_value"] for e in payload["experiments"]}
    assert values["corpus.exchange_disclosure_frame"] == 25657
    assert values["corpus.reviewed_registry"] == 359
    assert values["final.outcome_records"] == 34
    assert values["final.distinct_price_episodes"] == 33
    assert values["matched.source_linked_pairs"] == 18
    assert abs(values["main.mrl_median"] - (-0.16995324409356288)) < 1e-15
