"""Read-only integrity verification of the frozen release (no writes inside it).

Re-implements the release's own manifest check without calling seal_release.py, which
writes SEAL_VERIFICATION.json back into the tree.
"""
import hashlib
from pathlib import Path

ROOT = Path(r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
MAN = ROOT / "SHA256SUMS.txt"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1048576), b""):
            h.update(b)
    return h.hexdigest()


missing, changed, ok = [], [], 0
n = 0
for line in MAN.read_text(encoding="utf-8-sig").splitlines():
    if not line.strip():
        continue
    digest, name = line.split(maxsplit=1)
    p = ROOT / name.lstrip("*").removeprefix("./")
    n += 1
    if not p.is_file():
        missing.append(name)
    elif sha(p) != digest:
        changed.append(name)
    else:
        ok += 1
print(f"manifest entries: {n}")
print(f"matching: {ok}")
print(f"missing: {len(missing)} {missing[:5]}")
print(f"changed: {len(changed)} {changed}")
