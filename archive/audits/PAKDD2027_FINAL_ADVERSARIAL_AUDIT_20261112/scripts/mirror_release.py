"""Mirror the sealed release into the repo, minus the licensed and third-party material.

This replaces the earlier hand-listed approach, which kept missing permitted derived files and
therefore left the shipped test suite partially unable to run.

The rule is simple and auditable: copy EVERY file from the release except
  * the three licensed price-series parquets,
  * the four third-party document trees,
  * the legacy_validation duplicate,
  * the vendored binaries,
  * Python bytecode / caches.
Everything else is permitted research output and is preserved at its original relative path,
which is what the code and tests expect.
"""
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(r"K:\VSEF NEW PAPER")
REL = ROOT / "paper_outputs" / "PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
STAGE = ROOT / "PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112" / "stage_repo"
REPORT = ROOT / "PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112" / "outputs" / "mirror_report.json"

EXCLUDE_DIRS = {
    "evidence/documents": "third-party disclosure documents (not licensed for republication)",
    "evidence/acquisition": "captured exchange/issuer pages and attachments (third-party)",
    "evidence/text": "extracted text of third-party documents",
    "evidence/pages": "rendered page images of third-party documents",
    "legacy_validation": "byte-identical duplicate of evidence/inputs/outputs (131.5 MB)",
    "vendor": "vendored binary wheel (pdfium.dll); reinstalled from pinned env",
}
EXCLUDE_FILES = {
    "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet":
        "licensed exchange price series, 297,736 security-days",
    "outputs/E4_PRICE_PATH_OBSERVATIONS.parquet":
        "per-observation adjusted closes derived from the licensed series",
    "outputs/B0_RECONSTRUCTED_PATHS.parquet":
        "per-observation adjusted closes derived from the licensed series",
    "SHA256SUMS.txt": "release-root manifest; archived copy kept under archival/release_manifests/",
    "SEAL_VERIFICATION.json": "release-root seal receipt; archived copy kept under archival/",
    "ENVIRONMENT_MANIFEST.json": "kept under environments/ instead",
    "README_REPRODUCE.md": "kept under docs/README_REPRODUCE_ORIGINAL.md instead",
}

# These top-level dirs are owned by the audit/supervisor build, not the mirror.
PROTECT_PREFIXES = ("manuscript/", "audit/", "READY_FOR_SUPERVISOR/", "docs/",
                    "archival/", "evidence/source_manifest/", "evidence/provenance/",
                    "environments/")


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    copied, skipped = [], []
    for src in sorted(REL.rglob("*")):
        if not src.is_file():
            continue
        rel = src.relative_to(REL).as_posix()
        if "__pycache__" in rel or rel.endswith(".pyc"):
            skipped.append({"path": rel, "reason": "python cache"})
            continue
        if rel in EXCLUDE_FILES:
            skipped.append({"path": rel, "reason": EXCLUDE_FILES[rel]})
            continue
        hit = next((d for d in EXCLUDE_DIRS if rel == d or rel.startswith(d + "/")), None)
        if hit:
            skipped.append({"path": rel, "reason": EXCLUDE_DIRS[hit]})
            continue
        if any(rel.startswith(p) for p in PROTECT_PREFIXES):
            skipped.append({"path": rel, "reason": "owned by audit/supervisor build"})
            continue
        dst = STAGE / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        copied.append({"path": rel, "bytes": dst.stat().st_size, "sha256": sha(dst)})

    report = {
        "release": str(REL),
        "copied_files": len(copied),
        "copied_bytes": sum(c["bytes"] for c in copied),
        "skipped_files": len(skipped),
        "skipped_reasons": {},
        "copied": copied,
        "skipped": skipped,
    }
    from collections import Counter
    for r, n in Counter(s["reason"] for s in skipped).most_common():
        report["skipped_reasons"][r] = n

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"copied  {len(copied):5d} files  {report['copied_bytes']/1e6:8.2f} MB")
    print(f"skipped {len(skipped):5d} files")
    for r, n in report["skipped_reasons"].items():
        print(f"  {n:5d}  {r}")
    print(f"\nwrote {REPORT}")


if __name__ == "__main__":
    main()
