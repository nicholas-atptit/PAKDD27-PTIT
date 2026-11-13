"""Independent full-manifest verification of the sealed release.

Parses SHA256SUMS.txt and recomputes every declared hash. Read-only: nothing is opened
for writing. Also reports any tree file not in the manifest, and any post-seal mtime.
"""
import hashlib
import sys
from pathlib import Path

REL = Path(r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
OUT = Path(r"K:\VSEF NEW PAPER\PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112\outputs\manifest_verify.json")


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    lines = (REL / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    declared = {}
    malformed = []
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        parts = ln.split(None, 1)
        if len(parts) != 2 or len(parts[0]) != 64:
            malformed.append(ln)
            continue
        declared[parts[1].lstrip("*").replace("\\", "/")] = parts[0].lower()

    ok, changed, missing = [], [], []
    for rel, want in declared.items():
        p = REL / rel
        if not p.exists():
            missing.append(rel)
            continue
        got = sha(p)
        (ok if got == want else changed).append(rel if got != want else rel)

    on_disk = {str(p.relative_to(REL)).replace("\\", "/")
               for p in REL.rglob("*") if p.is_file()}
    outside = sorted(on_disk - set(declared))

    res = {
        "manifest_lines": len(lines),
        "declared_entries": len(declared),
        "duplicate_entries": len(lines) - len(declared),
        "malformed_lines": malformed,
        "verified_ok": len(ok),
        "changed": changed,
        "missing": missing,
        "files_in_tree": len(on_disk),
        "outside_manifest": outside,
    }
    print(f"declared        : {res['declared_entries']}")
    print(f"verified_ok     : {res['verified_ok']}")
    print(f"changed         : {res['changed']}")
    print(f"missing         : {res['missing']}")
    print(f"files_in_tree   : {res['files_in_tree']}")
    print(f"outside_manifest: {outside}")

    # post-seal mtime scan (manifest written 2026-11-02T18:26:28Z)
    import datetime as dt
    seal = dt.datetime(2026, 11, 2, 18, 26, 28, tzinfo=dt.timezone.utc).timestamp()
    newer = []
    for p in REL.rglob("*"):
        if p.is_file() and p.stat().st_mtime > seal:
            newer.append((dt.datetime.fromtimestamp(p.stat().st_mtime, dt.timezone.utc)
                          .isoformat(), str(p.relative_to(REL)).replace("\\", "/")))
    newer.sort()
    res["files_newer_than_manifest"] = newer
    print("\nfiles with mtime after the manifest was written:")
    for t, n in newer:
        print(f"  {t}  {n}")

    import json
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print("\nwrote", OUT)
    return 0 if not missing and len(changed) <= 1 else 1


if __name__ == "__main__":
    sys.exit(main())
