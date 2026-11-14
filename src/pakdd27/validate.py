"""Validate that authorised inputs, schemas, hashes and pins are correct.

`validate` is the gate in front of every reproduction command. It returns
BLOCKED_MISSING_DATA rather than pretending a run is possible.
"""
from __future__ import annotations

import importlib.metadata as md
import sys
from pathlib import Path

from . import paths, util

CHECKS: list[dict] = []


def _record(cid: str, ok: bool, detail: str, status: str | None = None) -> None:
    CHECKS.append({
        "check": cid,
        "status": status or ("PASS" if ok else "FAIL"),
        "detail": detail,
    })


def _roles() -> bool:
    ok = True
    missing = []
    for name in paths.REQUIRED_ROLES:
        p = paths.role(name)
        if not p.is_dir():
            ok = False
            missing.append(f"{name} ({p})")
    _record("roles.present", ok, "required roles present" if ok else f"missing: {', '.join(missing)}",
            "PASS" if ok else "BLOCKED_MISSING_DATA")
    return ok


def _manifest() -> tuple[bool, dict]:
    path = paths.manifest_path()
    if not path.is_file():
        _record("bundle.manifest", False, f"no BUNDLE.json at {path}", "BLOCKED_MISSING_DATA")
        return False, {}
    bundle = util.read_json(path)
    _record("bundle.manifest", True,
            f"{bundle.get('total_files')} files, {bundle.get('total_bytes', 0):,} bytes, roles={list(bundle.get('roles', {}))}")
    return True, bundle


def _hashes(bundle: dict, deep: bool) -> bool:
    """Re-hash the bundle. Deep mode covers every file; default covers critical inputs."""
    files = bundle.get("files") or []
    if not files:
        _record("bundle.hashes", False, "BUNDLE.json lists no files", "BLOCKED_MISSING_DATA")
        return False
    if not deep:
        files = [f for f in files if f["path"].split("/")[0] in ("release", "source_ontology")
                 or f["path"].endswith(("FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet",
                                        "AUDITED_A32B_PRIMARY_REGISTRY.csv",
                                        "P2_FINAL_PRIMARY_REGISTRY.csv",
                                        "QC4_ALL_SAME_SECURITY_PAIRS.csv",
                                        "FINAL_CLOSEOUT_20261101T143506/scripts/build_evidence_index.py"))]
    bad, nbytes = [], 0
    for f in files:
        p = paths.DATA_ROOT / f["path"]
        if not p.is_file():
            bad.append(f"{f['path']} (absent)")
            continue
        if p.stat().st_size != f["bytes"]:
            bad.append(f"{f['path']} (size {p.stat().st_size} != {f['bytes']})")
            continue
        if util.sha256(p) != f["sha256"]:
            bad.append(f"{f['path']} (sha256 mismatch)")
            continue
        nbytes += f["bytes"]
    ok = not bad
    _record("bundle.hashes", ok,
            f"{len(files)} files verified ({nbytes:,} bytes)" if ok else f"{len(bad)} mismatched: {bad[:5]}",
            "PASS" if ok else ("BLOCKED_MISSING_DATA" if any("absent" in b for b in bad) else "FAIL"))
    return ok


def _critical(bundle: dict) -> bool:
    """The three files the paper's data-availability statement quotes by hash."""
    expected = {
        "paper_outputs/asean_event_recovery_v6_full_coverage/FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet":
            "f357219c8483e2564f52c75c70d2dd6333b0a8550d217857e420227293c93848",
        "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet":
            "841c5d7331b26d658f136b950a571e2139129e2ce882a855b9935deb45be9a93",
    }
    look = {f["path"]: f for f in bundle.get("files", [])}
    bad = []
    for rel, digest in expected.items():
        entry = look.get(f"release/{rel}") if not rel.startswith("paper_outputs/") else look.get(f"repository/{rel}")
        if entry is None:
            bad.append(f"{rel} absent")
        elif entry["sha256"] != digest:
            bad.append(f"{rel} sha256 {entry['sha256']} != published {digest}")
    ok = not bad
    _record("bundle.published_hashes", ok,
            "matches DATA_AVAILABILITY.md for panel and corrected price panel" if ok else "; ".join(bad),
            "PASS" if ok else "FAIL")
    return ok


def _schema() -> bool:
    """Column-level check on the scientific entry points (not a byte check)."""
    import pandas as pd

    specs = [
        ("release/FINAL_EVENT_REGISTRY.csv", {"event_id"}),
        ("release/FINAL_EVENT_LEVEL_OUTCOMES.csv",
         {"event_id", "condition", "mrl_full", "recovered", "duration", "censor"}),
        ("release/FINAL_EVENT_TIMELINE.csv", {"event_id"}),
        ("release/config/historical_qc_params_v1_1.json", None),
        ("repository/paper_outputs/paper2_final_submission/P2_FINAL_PRIMARY_REGISTRY.csv", {"event_id"}),
        ("repository/paper_outputs/paper2_primary_shock_recovery_a32b/AUDITED_A32B_PRIMARY_REGISTRY.csv",
         {"event_id_v9", "security_id", "event_date", "headline_or_description"}),
    ]
    bad = []
    for rel, cols in specs:
        p = paths.DATA_ROOT / rel
        if not p.is_file():
            bad.append(f"{rel} absent")
            continue
        if cols is None:
            continue
        head = pd.read_csv(p, nrows=1)
        miss = cols - set(head.columns)
        if miss:
            bad.append(f"{rel} missing {sorted(miss)}")
    ok = not bad
    _record("schema.entry_points", ok, f"{len(specs)} entry points" if ok else "; ".join(bad))
    return ok


def _pins() -> bool:
    """Every direct pin from reproducibility/environments/requirements.in must be installed exactly."""
    lock = paths.APP_ROOT / "reproducibility" / "environments" / "requirements.in"
    if not lock.is_file():
        _record("pins.installed", False, "reproducibility/environments/requirements.in absent")
        return False
    want = {}
    for line in lock.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "==" not in line:
            continue
        name, ver = line.split("==")
        want[name.strip()] = ver.strip()
    bad = []
    for name, ver in sorted(want.items()):
        try:
            have = md.version(name)
        except md.PackageNotFoundError:
            bad.append(f"{name} not installed")
            continue
        if have != ver:
            bad.append(f"{name} {have} != {ver}")
    ok = not bad
    _record("pins.installed", ok, f"{len(want)} direct pins exact" if ok else "; ".join(bad))
    return ok


def _lock_hash() -> str:
    p = paths.APP_ROOT / "reproducibility" / "environments" / "requirements.lock"
    return util.sha256(p) if p.is_file() else ""


def run(deep: bool = False, log: util.Log | None = None) -> tuple[int, dict]:
    log = log or util.Log()
    CHECKS.clear()
    log("validate: roles")
    have_roles = _roles()
    bundle = {}
    have_manifest = have_bundle_ok = False
    if have_roles:
        log("validate: bundle manifest")
        have_manifest, bundle = _manifest()
        if have_manifest:
            log("validate: input hashes")
            have_bundle_ok = _hashes(bundle, deep=deep)
            _critical(bundle)
            log("validate: schema")
            _schema()
    log("validate: dependency pins")
    _pins()

    if not have_roles:
        log(f"BLOCKED_MISSING_DATA: authorised inputs absent under {paths.DATA_ROOT}")
        log("  MODE B cannot run. See DATA_AVAILABILITY.md; 'research smoke-test' needs no data.")

    receipt = {
        "receipt": "validate",
        "at_utc": util.utc(),
        "checks": CHECKS,
        "inputs_available": bool(have_roles and have_manifest and have_bundle_ok),
        "dependency_lock_sha256": _lock_hash(),
        "environment": util.environment_receipt(),
        "data_root": str(paths.DATA_ROOT),
        "deep": deep,
    }
    statuses = {c["status"] for c in CHECKS}
    if not receipt["inputs_available"]:
        code = util.EXIT_BLOCKED_MISSING_DATA
    elif "FAIL" in statuses:
        code = util.EXIT_VERIFY_FAILED
    else:
        code = util.EXIT_OK
    receipt["exit_code"] = code
    out = paths.LOG_ROOT / f"validate_{receipt['at_utc'].replace(':', '')}.json"
    util.write_json(out, receipt)
    receipt["receipt_path"] = str(out)
    for c in CHECKS:
        log(f"  [{c['status']:20s}] {c['check']}: {c['detail']}")
    log(f"validate exit={code} receipt={out}")
    return code, receipt
