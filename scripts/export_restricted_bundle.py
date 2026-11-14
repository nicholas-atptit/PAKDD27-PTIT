"""Assemble the authorised restricted-data bundle for MODE B reproduction.

This script runs on a machine that legitimately holds the source data. It copies
exactly the trees the frozen pipeline reads, hashes every byte, and writes

    <out>/BUNDLE.json                       machine-readable contract
    data/manifests/restricted_inputs.json   committed manifest (no host paths)

Nothing here is ever committed to Git: the bundle contains licensed exchange
prices and third-party disclosure documents.

Run:
  python scripts/export_restricted_bundle.py \
      --repository "K:/VSEF NEW PAPER" \
      --out local-data \
      [--include-human-release]
"""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

RELEASE = "PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
V6 = "asean_event_recovery_v6_full_coverage"
REPO_DIRS = [
    "paper2_final_submission",
    "paper2_primary_shock_recovery_a32b",
    "paper2_rights_offering_price_integrity",
    V6,
    "asean_event_recovery_v7_census_closure",
]
HISTORICAL = "PAKDD2027_DATA_VALIDITY_EXPERIMENTS_20261101T104910"
SOURCE_ONTOLOGY = "PAKDD2027_SOURCE_ONTOLOGY_RECONCILIATION_20261102T120436"
HUMAN_RELEASE = "PAKDD2027_HUMAN_LABEL_INTEGRATION_20261102T094734"

# `final_analysis.py` and `build_failure_evidence.py` compare the corrected release
# against the immutable sealed E4 baseline. Only these four files are read, so the
# bundle carries the subset rather than the 536 MB tree.
E4_BASELINE_FILES = [
    "E4_EVENT_LEVEL_OUTCOMES.csv",
    "E4_CORRECTED_EVENT_TIMELINE.csv",
    "E4_CORRECTED_EVENT_REGISTRY.csv",
    "SOURCE_MISSING_RESIDUAL.csv",
]

# Files inside the release that are duplicates of evidence/ and are not read by the
# scientific pipeline. Excluded to keep the bundle small; nothing unique is dropped.
RELEASE_EXCLUDE = ("legacy_validation", "audit_tmp_basetemp")

# Proof-carrying files: their SHA-256 is quoted in DATA_AVAILABILITY.md and in the
# published exclusion register.
CRITICAL = [
    ("repository", f"paper_outputs/{V6}/FOUR_MARKET_RECOVERY_PRICE_PANEL_V6.parquet"),
    ("release", "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet"),
    ("release", "FINAL_ANALYTICAL_COHORT.parquet"),
    ("release", "FINAL_EVENT_REGISTRY.csv"),
    ("release", "FINAL_EVENT_LEVEL_OUTCOMES.csv"),
    ("release", "E4_CORRECTED_EVENT_REGISTRY.csv"),
    ("release", "inputs/label.xlsx"),
    ("release", "inputs/HUMAN_AI_LABEL_COMPARISON.csv"),
    ("release", "config/historical_qc_params_v1_1.json"),
    ("release", "config/final_analysis_v1.json"),
    ("release", "config/e4_policy_v1.json"),
    ("repository", "paper_outputs/paper2_final_submission/P2_FINAL_PRIMARY_REGISTRY.csv"),
    ("repository", "paper_outputs/paper2_primary_shock_recovery_a32b/AUDITED_A32B_PRIMARY_REGISTRY.csv"),
    ("e4_baseline", "E4_EVENT_LEVEL_OUTCOMES.csv"),
    ("historical", "FINAL_CLOSEOUT_20261101T143506/scripts/build_evidence_index.py"),
]


def sha256(path: Path, chunk: int = 1 << 20) -> str:
    import hashlib

    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def copy_tree(src: Path, dst: Path, exclude=()) -> int:
    n = 0
    for p in sorted(src.rglob("*")):
        rel = p.relative_to(src)
        if any(part in exclude for part in rel.parts):
            continue
        target = dst / rel
        if p.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, target)
            n += 1
    return n


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repository", required=True)
    ap.add_argument("--out", default="local-data")
    ap.add_argument("--manifest", default="data/manifests/restricted_inputs.json")
    ap.add_argument("--include-human-release", action="store_true")
    ap.add_argument("--skip-copy", action="store_true", help="Re-hash an existing bundle only")
    args = ap.parse_args()

    repo = Path(args.repository)
    out = Path(args.out)
    # The upstream research tree keeps its releases in `paper_outputs/`; this
    # repository keeps the same releases under `archive/releases/`. Either source is
    # accepted, and the bundle's internal layout is unchanged either way.
    po = repo / "paper_outputs"
    if not po.is_dir():
        po = repo / "archive" / "releases"

    if not args.skip_copy:
        print(f"[1/5] release -> {out/'release'}")
        copy_tree(po / RELEASE, out / "release", exclude=RELEASE_EXCLUDE)
        print(f"[2/5] repository subset -> {out/'repository'}")
        for d in REPO_DIRS:
            print(f"      {d}")
            copy_tree(po / d, out / "repository" / "paper_outputs" / d)
        print(f"[3/5] historical -> {out/'historical'}")
        copy_tree(po / HISTORICAL, out / "historical")
        print(f"[4/5] source ontology subset -> {out/'source_ontology'}")
        src_qc4 = po / SOURCE_ONTOLOGY / "outputs" / "QC4_ALL_SAME_SECURITY_PAIRS.csv"
        dst_qc4 = out / "source_ontology" / "outputs" / src_qc4.name
        dst_qc4.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_qc4, dst_qc4)
        print(f"[5/5] sealed E4 baseline subset -> {out/'e4_baseline'}")
        e4_src = po / "PAKDD2027_ACTIVE_REMEDIATION_20261102T062437Z"
        for name in E4_BASELINE_FILES:
            (out / "e4_baseline").mkdir(parents=True, exist_ok=True)
            shutil.copy2(e4_src / name, out / "e4_baseline" / name)
        if args.include_human_release:
            print("      human_release (optional)")
            copy_tree(po / HUMAN_RELEASE, out / "human_release")

    print("hashing bundle ...")
    files = []
    total = 0
    for p in sorted(out.rglob("*")):
        if not p.is_file() or p.name == "BUNDLE.json":
            continue
        st = p.stat()
        total += st.st_size
        files.append({
            "path": p.relative_to(out).as_posix(),
            "bytes": st.st_size,
            "sha256": sha256(p),
        })

    roles = {}
    for role in ("release", "repository", "source_ontology", "historical", "e4_baseline", "human_release"):
        d = out / role
        roles[role] = {
            "present": d.is_dir(),
            "files": sum(1 for f in files if f["path"].startswith(role + "/")),
            "bytes": sum(f["bytes"] for f in files if f["path"].startswith(role + "/")),
        }

    bundle = {
        "bundle_version": "1.0.0",
        "purpose": "Authorised restricted inputs for PAKDD27-PTIT MODE B reproduction.",
        "redistribution": "NOT redistributable. Licensed exchange prices and third-party disclosure documents.",
        "generated_utc": None,
        "roles": roles,
        "total_files": len(files),
        "total_bytes": total,
        "files": files,
    }
    from datetime import datetime, timezone
    bundle["generated_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")

    (out / "BUNDLE.json").write_text(json.dumps(bundle, indent=2), encoding="utf-8")

    look = {f["path"]: f for f in files}
    critical = []
    for role, rel in CRITICAL:
        key = f"{role}/{rel}" if role != "repository" else f"repository/{rel}"
        entry = look.get(key)
        critical.append({
            "role": role, "path": rel,
            "present": entry is not None,
            "bytes": entry["bytes"] if entry else None,
            "sha256": entry["sha256"] if entry else None,
        })

    published = {
        "bundle_version": "1.0.0",
        "note": "Committed manifest. Contains no data bytes, only identity of the files a MODE B run requires.",
        "roles": roles,
        "total_files": len(files),
        "total_bytes": total,
        "critical_inputs": critical,
    }
    mp = Path(args.manifest)
    mp.parent.mkdir(parents=True, exist_ok=True)
    mp.write_text(json.dumps(published, indent=2), encoding="utf-8")

    print(f"\nbundle files : {len(files)}")
    print(f"bundle bytes : {total:,}")
    for role, info in roles.items():
        print(f"  {role:16s} files={info['files']:5d} bytes={info['bytes']:>13,} present={info['present']}")
    print("\ncritical inputs:")
    for c in critical:
        print(f"  {'OK ' if c['present'] else 'MISS'} {c['role']}/{c['path']} {c['sha256'] or ''}")


if __name__ == "__main__":
    main()
