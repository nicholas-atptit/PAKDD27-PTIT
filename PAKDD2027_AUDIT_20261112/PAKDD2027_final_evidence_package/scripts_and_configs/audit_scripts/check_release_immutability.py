"""Post-execution immutability check: sealed release vs pre-build baseline."""
import json
import os

AUD = r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112"
import hashlib

REL = r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


base = json.load(open(os.path.join(AUD, "logs", "release_baseline_prebuild.json")))

now = {}
for root, dirs, files in os.walk(REL):
    dirs[:] = [d for d in dirs if d != "__pycache__"]
    for f in files:
        fp = os.path.join(root, f)
        rp = os.path.relpath(fp, REL).replace("\\", "/")
        now[rp] = {"sha256": sha(fp), "bytes": os.path.getsize(fp)}

added = sorted(set(now) - set(base))
removed = sorted(set(base) - set(now))
changed = sorted(k for k in set(base) & set(now) if base[k].get("sha256") != now[k]["sha256"])

print("=== POST-EXECUTION IMMUTABILITY: SEALED RELEASE ===")
print("files at baseline :", len(base))
print("files now         :", len(now))
print("ADDED             :", len(added), added[:10])
print("REMOVED           :", len(removed), removed[:10])
print("CHANGED           :", len(changed), changed[:10])
print()
if not added and not removed and not changed:
    print("RESULT: PASS - the sealed release is byte-identical to the pre-build baseline.")
else:
    print("RESULT: DIFFERENCES DETECTED")

json.dump({"baseline_files": len(base), "now_files": len(now),
           "added": added, "removed": removed, "changed": changed,
           "pass": not (added or removed or changed)},
          open(os.path.join(AUD, "logs", "release_immutability_check.json"), "w"), indent=2)
