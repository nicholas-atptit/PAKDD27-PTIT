"""Build READY_FOR_SUPERVISOR integrity artefacts.

1. PAKDD2027_final_evidence_package.zip  -- built from the folder's contents, excluding itself
   and excluding SHA256SUMS.txt (which is generated afterwards so that it covers the zip).
2. SHA256SUMS.txt -- hash of every file in the folder, including the zip.

Re-run safe: deletes and rebuilds both artefacts each time.
"""
import hashlib
import zipfile
from pathlib import Path

SUP = Path(r"K:\VSEF NEW PAPER\PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112\stage_repo\READY_FOR_SUPERVISOR")
ZIP_NAME = "PAKDD2027_final_evidence_package.zip"
MANIFEST = "SHA256SUMS.txt"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    zpath = SUP / ZIP_NAME
    mpath = SUP / MANIFEST
    for p in (zpath, mpath):
        if p.exists():
            p.unlink()

    members = [p for p in sorted(SUP.rglob("*"))
               if p.is_file() and p.name not in (ZIP_NAME, MANIFEST)]

    # deterministic archive: sorted names, fixed timestamp, no OS-specific metadata
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p in members:
            arc = p.relative_to(SUP).as_posix()
            zi = zipfile.ZipInfo(arc, date_time=(2026, 11, 12, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, p.read_bytes())

    # manifest covers every file present now, including the zip
    entries = []
    for p in sorted(SUP.rglob("*")):
        if p.is_file():
            entries.append((p.relative_to(SUP).as_posix(), sha(p), p.stat().st_size))
    with mpath.open("w", encoding="utf-8", newline="\n") as fh:
        for rel, h, _ in entries:
            fh.write(f"{h}  {rel}\n")

    print(f"zip      : {ZIP_NAME}  {zpath.stat().st_size/1e6:.2f} MB  ({len(members)} members)")
    print(f"manifest : {MANIFEST}  ({len(entries)} entries)")

    # verify the zip by reading it back
    bad = 0
    with zipfile.ZipFile(zpath) as z:
        names = z.namelist()
        if len(names) != len(members):
            print(f"  ENTRY COUNT MISMATCH: {len(names)} vs {len(members)}")
            bad += 1
        for p in members:
            arc = p.relative_to(SUP).as_posix()
            if arc not in names:
                print(f"  MISSING: {arc}")
                bad += 1
                continue
            if hashlib.sha256(z.read(arc)).hexdigest() != sha(p):
                print(f"  HASH MISMATCH: {arc}")
                bad += 1
    print(f"zip verify : {'PASS' if bad == 0 else f'FAIL ({bad})'}")

    # required-file check per the supervisor specification
    required = [
        "README_FIRST.md", "PAPER_FINAL.pdf", "final_34_events_audit.xlsx",
        "evidence_summary.md", "events_requiring_manual_review.md", "results_summary.md",
        "reproducibility_check.md", "paper_results_verified.xlsx", "event_error_propagation.csv",
        "case_study_analysis.md", "limitations_and_claims.md", "evidence_manifest.csv",
        MANIFEST, ZIP_NAME,
    ]
    print("\nrequired supervisor items:")
    missing = []
    for r in required:
        ok = (SUP / r).exists()
        print(f"  {'OK  ' if ok else 'MISS'} {r}")
        if not ok:
            missing.append(r)
    for n in range(1, 5):
        for f in (f"tables_and_figures/Table_{n}.csv",
                  f"tables_and_figures/Table_{n}_caption.txt"):
            if not (SUP / f).exists():
                missing.append(f)
    for n in range(1, 3):
        for f in (f"tables_and_figures/Figure_{n}.pdf",
                  f"tables_and_figures/Figure_{n}.png",
                  f"tables_and_figures/Figure_{n}_caption.txt"):
            if not (SUP / f).exists():
                missing.append(f)
    print(f"\nmissing: {sorted(set(missing)) if missing else 'none'}")
    return 0 if not bad and not missing else 1


if __name__ == "__main__":
    raise SystemExit(main())
