"""Assemble a writable analysis workspace from the authorised read-only bundle.

The frozen release is never modified. `reproduce` copies it, overlays the published
code from this image, and runs there, which is the release's own documented
reproduction procedure ("copy the workspace to a new additive directory").
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path

from . import paths, util

CODE_DIRS = ("release", "experiments")


def _overlay_code(dest_scripts: Path) -> list[str]:
    """Copy the published code over the copied release so the reviewed bytes execute."""
    written = []
    src_release = paths.SRC_ROOT / "release"
    dest_scripts.mkdir(parents=True, exist_ok=True)
    for item in sorted(src_release.iterdir()):
        if item.name == "vdq":
            continue
        if item.suffix == ".py":
            shutil.copy2(item, dest_scripts / item.name)
            written.append(f"scripts/{item.name}")
    vdq_dest = dest_scripts / "vdq"
    if vdq_dest.exists():
        shutil.rmtree(vdq_dest)
    shutil.copytree(src_release / "vdq", vdq_dest, ignore=shutil.ignore_patterns("__pycache__"))
    written.extend(f"scripts/vdq/{p.name}" for p in sorted((src_release / 'vdq').glob('*.py')))
    return written


def _stage_code(work: Path, work_root: Path) -> list[str]:
    """Overlay the published code onto a workspace. Cheap, and always re-applied.

    Re-applying matters: a workspace is expensive to recreate (178 MB) but code changes
    between runs, and a stale copy would silently execute the wrong bytes.
    """
    written = _overlay_code(work / "scripts")
    # The executed experiment scripts import `rb_core` from their own directory and
    # expect it at <robustness work>/scripts. Stage the published copy there so the
    # import resolves to reviewed bytes rather than whatever is on the host.
    for name in ("robustness", "final"):
        scripts = work_root / name / "scripts"
        scripts.mkdir(parents=True, exist_ok=True)
        for item in sorted((paths.SRC_ROOT / "experiments").glob("*.py")):
            shutil.copy2(item, scripts / item.name)
    # The R3 scripts read an evidence ledger that is already published in this
    # repository, so it belongs in the image rather than in the restricted bundle.
    ledger_dir = work_root / "robustness" / "source_audit"
    ledger_dir.mkdir(parents=True, exist_ok=True)
    src_ledger = paths.public_evidence_ledger()
    if src_ledger.is_file():
        shutil.copy2(src_ledger, ledger_dir / "event_evidence_ledger.csv")
    return written


def ensure(release_source: Path, work_root: Path, log: util.Log, force: bool = False) -> Path:
    """Create (or reuse) `<work_root>/release` and return it."""
    work = work_root / "release"
    marker = work / ".workspace.json"
    if force and work.exists():
        log(f"removing previous workspace {work}")
        shutil.rmtree(work)
    if marker.exists() and not force:
        meta = util.read_json(marker)
        if meta.get("source") == str(release_source):
            log(f"reusing workspace {work}")
            _stage_code(work, work_root)
            return work
        log("workspace source changed; rebuilding")
        shutil.rmtree(work)

    if not release_source.is_dir():
        raise FileNotFoundError(f"release bundle missing at {release_source}")

    log(f"copying frozen release {release_source} -> {work}")
    work_root.mkdir(parents=True, exist_ok=True)
    if work.exists():
        shutil.rmtree(work)
    shutil.copytree(release_source, work, ignore=shutil.ignore_patterns("__pycache__", ".git"))

    # A sealed release carries its own root checksum; drop it so the regenerated
    # release can be re-sealed by the caller without a self-referential failure.
    for name in ("SHA256SUMS.txt", "SEAL_VERIFICATION.json"):
        p = work / name
        if p.exists():
            p.unlink()

    written = _stage_code(work, work_root)
    util.write_json(marker, {
        "source": str(release_source),
        "created_utc": util.utc(),
        "overlaid_code_files": written,
        "code_source": "image (src/release)",
    })
    return work


def env_for(work: Path, work_root: Path, extra: dict | None = None) -> dict:
    """Environment for frozen scripts and ported experiments."""
    env = os.environ.copy()
    env.update({
        "VDQ_WORKSPACE": str(work),
        "VDQ_RELEASE": str(work),
        "VDQ_REPOSITORY": str(paths.role("repository")),
        "VDQ_SOURCE_ONTOLOGY": str(paths.role("source_ontology")),
        "VDQ_HUMAN_RELEASE": str(paths.role("human_release")),
        "VDQ_HISTORICAL": str(paths.role("historical")),
        "VDQ_BASELINE_E4": str(paths.role("e4_baseline")),
        "VDQ_HUMAN_WORKBOOK": str(work / "inputs" / "label.xlsx"),
        "VDQ_ROBUSTNESS_WORK": str(work_root / "robustness"),
        "VDQ_FINAL_WORK": str(work_root / "final"),
        "VDQ_AUDIT_LEDGER": str(paths.public_audit_ledger()),
        "PYTHONPATH": os.pathsep.join([str(work / "scripts"), str(paths.SRC_ROOT),
                                       str(paths.SRC_ROOT / "experiments")]),
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONHASHSEED": "0",
        "MPLBACKEND": "Agg",
        "MPLCONFIGDIR": str(work_root / ".mplconfig"),
        "TZ": "UTC",
    })
    if extra:
        env.update({k: str(v) for k, v in extra.items()})
    return env
