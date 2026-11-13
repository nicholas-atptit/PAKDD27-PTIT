"""Restore every publishable path that path-blind deduplication dropped.

The first pass deduplicated by SHA-256 only, keeping the first path and skipping later copies.
That is correct for minimising bytes and wrong for a reproducible repository: a test opens
``<release>/FINAL_EVENT_REGISTRY.csv``, and if the identical bytes were kept under a different
release's path, the file is *missing* at the path the code reads. Four such files were dropped
from the sealed release, turning a 45/52 suite into 38/52.

Deduplication here is therefore **path-aware**: a file is only skipped when the same relative
path already exists with identical bytes. Same path + same bytes = true duplicate.
Different path + same bytes = a required copy.
"""
import csv
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(r"K:\VSEF NEW PAPER")
CLS = ROOT / "PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112" / "outputs" / "pakdd_corpus_classification.json"
DEST = Path(r"K:\PAKDD27_GITHUB_PUBLICATION")
MANIFEST = DEST / "audit" / "publication" / "SOURCE_MANIFEST.csv"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    cls = json.loads(CLS.read_text(encoding="utf-8"))
    rows = [r for r in cls["files"] if r["category"] == "PUBLISHABLE"]

    # every distinct (path, sha) pair must exist in the destination
    wanted = {}
    for r in rows:
        wanted[r["path"]] = r

    restored, already, mismatch = [], 0, []
    for rel, r in wanted.items():
        src = ROOT / rel
        dst = DEST / rel
        if not src.exists():
            mismatch.append((rel, "source vanished"))
            continue
        if dst.exists() and dst.stat().st_size == r["bytes"] and sha(dst) == r["sha256"]:
            already += 1
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        if dst.stat().st_size != r["bytes"] or sha(dst) != r["sha256"]:
            mismatch.append((rel, "post-copy hash mismatch"))
        else:
            restored.append(rel)

    # rewrite the source manifest over what is actually present now
    present = []
    for rel in sorted(wanted):
        dst = DEST / rel
        if dst.is_file():
            present.append({"repo_path": rel, "bytes": dst.stat().st_size,
                            "sha256": sha(dst), "source_release": wanted[rel]["tree"]})
    with MANIFEST.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["repo_path", "bytes", "sha256", "source_release"])
        w.writeheader()
        w.writerows(present)

    print(f"publishable paths wanted : {len(wanted)}")
    print(f"already correct          : {already}")
    print(f"restored                 : {len(restored)}")
    print(f"problems                 : {len(mismatch)}")
    for m in mismatch[:10]:
        print("   ", m)
    print(f"manifest rows            : {len(present)}")
    tot = sum(p["bytes"] for p in present)
    print(f"publishable bytes        : {tot/1e6:.1f} MB")

    integrity = DEST / "audit" / "publication" / "INTEGRITY_REPORT.json"
    integrity.write_text(json.dumps({
        "publishable_paths": len(wanted),
        "manifest_rows": len(present),
        "restored_after_path_blind_dedupe": len(restored),
        "problems": mismatch,
        "policy": "deduplicate only when the SAME relative path exists with identical bytes",
    }, indent=2), encoding="utf-8")
    print(f"wrote {integrity.relative_to(DEST)}")
    return 0 if not mismatch else 1


if __name__ == "__main__":
    raise SystemExit(main())
