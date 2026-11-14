"""MODE B — statistical verification against the published results.

Comparison never recomputes an estimator independently of the pipeline: it extracts
the *same* quantities from the regenerated workspace with the same code the expected
values were built from (`pakdd27.expected.build_payload`). A verifier with its own
estimator could agree with the paper while the pipeline is broken.

Statuses are never upgraded. A quantity that is not identified, or not established,
stays that way in the report.
"""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

from . import artifacts, paths, util

SEED_POLICY = 2026110301
ESTIMATOR_BY_STAGE = {
    "corpus": "count of enumerated disclosures",
    "baseline": "exact count / median",
    "final": "exact count",
    "matched": "exact count",
    "main": "MRL, Kaplan-Meier first-passage recovery, RMST, cluster bootstrap",
    "ablations": "median MRL and KM recovery under gate removal",
    "robustness-R1": "leave-one-security-out re-estimation",
    "robustness-R2": "boundary-policy re-estimation",
    "robustness-R3": "evidence-quality re-estimation",
    "robustness-R4": "classification accuracy against independent human labels",
}


def _git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True,
                              timeout=10).stdout.strip() or "unknown"
    except Exception:
        return os.environ.get("PAKDD_CODE_COMMIT", "unknown")


def _image_digest() -> str:
    return os.environ.get("PAKDD_IMAGE_DIGEST", "/research/.image-digest" if Path("/research/.image-digest").is_file() else "unrecorded")


def _link_farm(work: Path, root: Path) -> Path:
    """Present regenerated robustness/ablation outputs under the publication layout."""
    farm = root / "repo_farm"
    rob = work.parent / "robustness"
    fin = work.parent / "final"

    def link(src: Path, dst: Path) -> None:
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.exists() or dst.is_symlink():
            dst.unlink()
        os.symlink(src, dst)

    # The farm mirrors the repository's publication layout, so `expected.build_payload`
    # resolves the same relative paths against regenerated data and against the archive.
    rb, finl = paths.ARCHIVE_ROBUSTNESS, paths.ARCHIVE_FINAL_EXPERIMENTS
    pairs = [
        (rob / "robustness/loso_summary.json", f"{rb}/robustness/loso_summary.json"),
        (rob / "robustness/boundary_policy_cohort_stats.csv", f"{rb}/robustness/boundary_policy_cohort_stats.csv"),
        (rob / "robustness/evidence_quality_scenarios.csv", f"{rb}/robustness/evidence_quality_scenarios.csv"),
        (fin / "ABLATIONS/gate_summary.csv", f"{finl}/ABLATIONS/gate_summary.csv"),
        # `06_R4_labels.py` writes into the robustness work tree, not into the final one.
        (rob / "robustness/independent_label_provenance.json",
         f"{rb}/robustness/independent_label_provenance.json"),
        (rob / "robustness/human_annotation_queue.csv",
         f"{rb}/robustness/human_annotation_queue.csv"),
        (fin / "R4/validation_status.json", f"{finl}/R4/validation_status.json"),
    ]
    for src, rel in pairs:
        if src.is_file():
            link(src, farm / rel)
    return farm


def _cmp(expected: dict, reproduced) -> tuple[str, float | None]:
    tol = expected.get("tolerance") or {}
    kind = tol.get("kind")
    exp = expected.get("expected_value")
    if kind == "exact":
        if isinstance(exp, (int, float)) and isinstance(reproduced, (int, float)) \
                and not isinstance(exp, bool):
            try:
                return ("PASS" if abs(float(exp) - float(reproduced)) < 1e-12 else "FAIL"), None
            except (TypeError, ValueError):
                pass
        return ("PASS" if exp == reproduced else "FAIL"), None
    if kind == "absolute":
        if exp is None or reproduced is None:
            return ("PASS" if exp is reproduced else "FAIL"), None
        try:
            diff = abs(float(exp) - float(reproduced))
        except (TypeError, ValueError):
            return "FAIL", None
        return ("PASS" if diff <= float(tol.get("value", 0)) else "FAIL"), diff
    if kind == "relative":
        if exp is None or reproduced is None:
            return ("PASS" if exp is reproduced else "FAIL"), None
        denom = max(abs(float(exp)), 1e-300)
        rel = abs(float(exp) - float(reproduced)) / denom
        return ("PASS" if rel <= float(tol.get("value", 0)) else "FAIL"), rel
    return ("PASS" if exp == reproduced else "FAIL"), None


def run(log: util.Log, expected_path: Path | None = None) -> dict:
    from .expected import build_payload

    exp_path = expected_path or paths.expected_path()
    expected = util.read_json(exp_path)
    work = paths.WORK_ROOT / "release"
    if not work.is_dir():
        return {"status": "BLOCKED_MISSING_DATA", "detail": f"no regenerated workspace at {work}"}

    log("verify: extracting reproduced quantities from the regenerated workspace")
    farm = _link_farm(work, paths.WORK_ROOT)
    try:
        reproduced = build_payload(work, farm)
    except Exception as exc:  # a missing artefact is a blocked run, not a pass
        import traceback
        tb = traceback.format_exc()
        log(f"  extraction failed: {exc!r}")
        for line in tb.strip().splitlines()[-6:]:
            log(f"  | {line}")
        util.write_json(paths.OUT_ROOT / "verification_extraction_error.json",
                        {"status": "BLOCKED_MISSING_DATA", "error": repr(exc), "traceback": tb})
        return {"status": "BLOCKED_MISSING_DATA",
                "detail": f"could not extract reproduced values: {exc!r}", "traceback": tb}

    rep_by_id = {e["experiment_id"]: e for e in reproduced["experiments"]}
    records = []
    for e in expected["experiments"]:
        eid = e["experiment_id"]
        r = rep_by_id.get(eid)
        has_restricted_output = (paths.DATA_ROOT / "release" / "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet").is_file() or \
            (work / "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet").is_file()
        if r is None:
            status, reproduced_value, diff = "BLOCKED_MISSING_DATA", None, None
        elif e.get("status_expected") in ("NOT_IDENTIFIED", "NOT_ESTABLISHED"):
            status = e["status_expected"]
            reproduced_value, diff = r.get("expected_value"), None
        else:
            status, diff = _cmp(e, r.get("expected_value"))
            reproduced_value = r.get("expected_value")
        records.append({
            "experiment_id": eid,
            "stage": e.get("stage"),
            "input_manifest_sha256": _input_manifest_sha(),
            "code_commit": _git_commit(),
            "docker_image_digest": _image_digest(),
            "environment_lock_hash": _lock_hash(),
            "random_seed": SEED_POLICY if e.get("stage") in ("main", "robustness-R1", "robustness-R2",
                                                             "robustness-R3") else None,
            "estimator": e.get("estimator") or ESTIMATOR_BY_STAGE.get(e.get("stage"), ""),
            "expected_value": e.get("expected_value"),
            "reproduced_value": reproduced_value,
            "absolute_difference": diff,
            "numerical_tolerance": (e.get("tolerance") or {}).get("value")
                                   if (e.get("tolerance") or {}).get("kind") in ("absolute", "relative")
                                   else (e.get("tolerance") or {}).get("kind"),
            "verification_status": status,
            "output_path": str(work / str(e.get("output_path", ""))),
            "declared_status": e.get("status_expected"),
            "note": e.get("note", ""),
        })
        # R4 can only be NOT_ESTABLISHED once the R4 output actually exists: a stage that
        # has not run is BLOCKED_MISSING_DATA, never a scientific verdict.
        if e.get("stage") == "robustness-R4" and r is not None:
            records[-1]["verification_status"] = "NOT_ESTABLISHED"

    log("verify: artefact identity")
    art_records = []
    for rel, info in (expected.get("artifacts") or {}).items():
        # The published manifest records figure paths with Windows separators. Resolve
        # them portably, exactly as the pipeline itself does, rather than reporting a
        # present artefact as missing.
        rel = rel.replace("\\", "/")
        p = work / rel
        if not p.is_file():
            art_records.append({"path": rel, "status": "BLOCKED_MISSING_DATA", "sha256": None})
            continue
        got = util.sha256(p)
        art_records.append({
            "path": rel,
            "status": "PASS" if got == info.get("sha256_published_run") else "DIFFERS_FROM_PUBLISHED_BYTES",
            "sha256": got,
            "sha256_published": info.get("sha256_published_run"),
        })

    tally: dict[str, int] = {}
    for r in records + art_records:
        s = r.get("verification_status") or r.get("status")
        tally[s] = tally.get(s, 0) + 1

    scientific = [r for r in records]
    failed = [r for r in scientific if r["verification_status"] == "FAIL"]
    blocked = [r for r in scientific if r["verification_status"] == "BLOCKED_MISSING_DATA"]
    if failed:
        overall = "FAIL"
    elif blocked:
        overall = "BLOCKED_MISSING_DATA"
    else:
        overall = "PASS"

    payload = {
        "report": "verification",
        "at_utc": util.utc(),
        "overall_status": overall,
        "expected_results_sha256": util.sha256(exp_path),
        "workspace": str(work),
        "environment": util.environment_receipt(),
        "tally": tally,
        "experiments": records,
        "artifacts": art_records,
        "discrepancy_report": [
            {"experiment_id": r["experiment_id"], "expected": r["expected_value"],
             "reproduced": r["reproduced_value"], "difference": r["absolute_difference"],
             "tolerance": r["numerical_tolerance"], "output_path": r["output_path"]}
            for r in failed
        ],
    }
    out = paths.OUT_ROOT / "verification_report.json"
    util.write_json(out, payload)
    _write_markdown(payload, paths.OUT_ROOT / "verification_report.md")
    log(f"verify: {tally} -> {overall}")
    log(f"verify: report {out}")
    return payload


def _input_manifest_sha() -> str:
    m = paths.manifest_path()
    if m.is_file():
        return util.sha256(m)
    pub = paths.APP_ROOT / "data" / "manifests" / "restricted_inputs.json"
    return util.sha256(pub) if pub.is_file() else ""


def _lock_hash() -> str:
    p = paths.APP_ROOT / "environments" / "requirements.lock"
    return util.sha256(p) if p.is_file() else ""


def _write_markdown(payload: dict, path: Path) -> None:
    lines = [
        "# Verification report",
        "",
        f"- generated: {payload['at_utc']}",
        f"- overall status: **{payload['overall_status']}**",
        f"- expected results sha256: `{payload['expected_results_sha256']}`",
        f"- workspace: `{payload['workspace']}`",
        "",
        "## Status tally",
        "",
        "| status | count |",
        "|---|---:|",
    ]
    for k, v in sorted(payload["tally"].items()):
        lines.append(f"| {k} | {v} |")
    lines += ["", "## Non-PASS experiments", "", "| experiment | expected | reproduced | difference | tolerance |",
              "|---|---|---|---|---|"]
    shown = 0
    for r in payload["experiments"]:
        if r["verification_status"] == "PASS":
            continue
        shown += 1
        lines.append(f"| {r['experiment_id']} | {r['expected_value']} | {r['reproduced_value']} | "
                     f"{r['absolute_difference']} | {r['numerical_tolerance']} |")
    if not shown:
        lines.append("| (none) | | | | |")
    lines += ["", "## Artefacts whose bytes differ from the published run", ""]
    diff = [a for a in payload["artifacts"] if a["status"] != "PASS"]
    if diff:
        for a in diff:
            lines.append(f"- `{a['path']}` — {a['status']}")
    else:
        lines.append("None: every declared deterministic artefact is byte-identical to the published run.")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
