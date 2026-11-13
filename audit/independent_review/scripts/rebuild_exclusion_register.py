"""Regenerate EXCLUSION_REGISTER.csv from the mirror decision, so accounting reconciles exactly.

Previously the register was written by hand and listed 849 rows while the mirror actually skipped
853. Four files fell into a gap: three were re-homed rather than dropped (SHA256SUMS.txt,
SEAL_VERIFICATION.json, ENVIRONMENT_MANIFEST.json) and one was a stray .pyc. A register that
does not sum to the release total makes the provenance claim unverifiable, so it is now derived
from the same single decision that produced the mirror.

Invariant enforced here:
    included_from_release + excluded_from_release == files_in_sealed_release
"""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(r"K:\VSEF NEW PAPER")
REL = ROOT / "paper_outputs" / "PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
AUDIT = ROOT / "PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112"
STAGE = AUDIT / "stage_repo"
MIRROR = AUDIT / "outputs" / "mirror_report.json"
OUT = STAGE / "audit" / "independent_review" / "records" / "EXCLUSION_REGISTER.csv"

# category, retention, publication status, access route
CATEGORY = {
    "licensed exchange price series, 297,736 security-days": (
        "LICENSED_COMMERCIAL_DATA", "not_redistributable",
        "Obtain under HOSE/IDX/SET/Bursa market-data entitlement; verify SHA-256."),
    "per-observation adjusted closes derived from the licensed series": (
        "DERIVED_FROM_LICENSED_DATA", "not_redistributable",
        "Recompute from an entitled copy of the upstream panel; verify SHA-256."),
    "third-party disclosure documents (not licensed for republication)": (
        "THIRD_PARTY_DOCUMENT", "not_redistributable",
        "Re-fetch from the exchange using the URL in DOCUMENT_MANIFEST.csv; verify SHA-256."),
    "extracted text of third-party documents": (
        "THIRD_PARTY_DERIVED_TEXT", "not_redistributable",
        "Re-extract from the source document; verify the source SHA-256 first."),
    "captured exchange/issuer pages and attachments (third-party)": (
        "THIRD_PARTY_CAPTURE", "not_redistributable",
        "Re-capture from the exchange news page; URLs are in the acquisition manifest."),
    "rendered page images of third-party documents": (
        "THIRD_PARTY_DERIVED_IMAGE", "not_redistributable",
        "Re-render from the source PDF; verify the source SHA-256 first."),
    "byte-identical duplicate of evidence/inputs/outputs (131.5 MB)": (
        "REDUNDANT_DUPLICATE", "not_required",
        "None needed: every file has a byte-identical retained twin at its canonical path."),
    "vendored binary wheel (pdfium.dll); reinstalled from pinned env": (
        "REDUNDANT_BINARY", "not_required",
        "pip install pypdfium2==5.14.0"),
    "python cache": ("BUILD_ARTEFACT", "not_required", "Regenerated on import."),
    "kept under environments/ instead": (
        "RELOCATED_NOT_EXCLUDED", "included", "See environments/ENVIRONMENT_MANIFEST.json"),
    "kept under docs/README_REPRODUCE_ORIGINAL.md instead": (
        "RELOCATED_NOT_EXCLUDED", "included", "See docs/README_REPRODUCE_ORIGINAL.md"),
    "release-root seal receipt; archived copy kept under archival/": (
        "RELOCATED_NOT_EXCLUDED", "included", "See archival/release_manifests/SEAL_VERIFICATION.json"),
    "release-root manifest; archived copy kept under archival/release_manifests/": (
        "RELOCATED_NOT_EXCLUDED", "included", "See archival/release_manifests/SHA256SUMS.txt"),
    "owned by audit/supervisor build": (
        "RELOCATED_NOT_EXCLUDED", "included", "Written by the audit build, not copied."),
}


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    rep = json.loads(MIRROR.read_text(encoding="utf-8"))
    skipped = {s["path"]: s["reason"] for s in rep["skipped"]}
    copied = {c["path"] for c in rep["copied"]}

    total_release = len(skipped) + len(copied)
    actual_release = sum(1 for p in REL.rglob("*") if p.is_file())
    assert total_release == actual_release, f"{total_release} != {actual_release}"

    rows = []
    for p in sorted(REL.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(REL).as_posix()
        if rel in copied:
            continue
        reason = skipped.get(rel, "UNCLASSIFIED")
        cat, status, route = CATEGORY.get(reason, ("UNCLASSIFIED", "unresolved", "Investigate."))
        rows.append({
            "src_path": rel,
            "category": cat,
            "publication_status": status,
            "bytes": p.stat().st_size,
            "sha256": sha(p),
            "reason": reason,
            "access_route": route,
            "retained_twin": "yes" if cat == "REDUNDANT_DUPLICATE" else "",
        })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["src_path", "category", "publication_status", "bytes",
                                           "sha256", "reason", "access_route", "retained_twin"])
        w.writeheader()
        w.writerows(rows)

    print(f"sealed release files      : {actual_release}")
    print(f"included in repository    : {len(copied)}")
    print(f"registered as not included: {len(rows)}")
    print(f"SUM CHECK                 : {len(copied) + len(rows)} == {actual_release} -> "
          f"{'PASS' if len(copied) + len(rows) == actual_release else 'FAIL'}")
    print("\nby category:")
    for c, n in Counter(r["category"] for r in rows).most_common():
        print(f"  {n:5d}  {c}")
    unclassified = [r["src_path"] for r in rows if r["category"] == "UNCLASSIFIED"]
    print(f"\nUNCLASSIFIED: {len(unclassified)}")
    for u in unclassified[:10]:
        print("  ", u, "|", skipped.get(u))
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()
