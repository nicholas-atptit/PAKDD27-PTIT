"""Classify each non-passing shipped test by first missing artefact.

Robust to pytest's variable-length underscore section headers: all non-passing
tests are taken from the short summary, and each one's log section is located by
matching its own name in a header line, then scanned for FileNotFoundError.
"""
import json
import re
import sys
from pathlib import Path

OUT = Path(sys.argv[1])
HARNESS = Path(sys.argv[2])
log = (OUT / "pytest_full.log").read_text(encoding="utf-8", errors="replace")
lines = log.splitlines()

LICENSED = {"E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet",
            "E4_PRICE_PATH_OBSERVATIONS.parquet",
            "B0_RECONSTRUCTED_PATHS.parquet"}
THIRD_PARTY = {"RECOVERED_DOCUMENT_REVIEW.csv", "SOURCE_TO_EVENT_LINEAGE.csv"}

counts = {}
for ln in lines:
    if re.search(r"\d+ passed", ln) and "==" in ln:
        for n, k in re.findall(r"(\d+) (passed|failed|errors?|skipped)", ln):
            counts["error" if k.startswith("error") else k] = int(n)
        break

nonpass = []
for ln in lines:
    m = re.match(r"^(FAILED|ERROR) (tests/[\w.]+::\w+)", ln.strip())
    if m:
        nonpass.append((m.group(1), m.group(2)))

hdr_idx = [i for i, ln in enumerate(lines)
           if re.fullmatch(r"_+ .*?_+", ln.strip()) and "test_" in ln]

records = []
for kind, nodeid in nonpass:
    name = nodeid.split("::")[-1]
    start = next((i for i in hdr_idx if name in lines[i]), None)
    if start is None:
        records.append(dict(test=name, nodeid=nodeid, status=kind.lower(),
                            artefact="", cause="UNPARSED", all_missing=[]))
        continue
    end = next((i for i in hdr_idx if i > start), len(lines))
    body = "\n".join(lines[start:end])
    miss = re.findall(r"No such file or directory: '([^']+)'", body)
    names = [p.replace("\\\\", "/").replace("\\", "/").rsplit("/", 1)[-1] for p in miss]
    first = next((c for c in names if c in LICENSED | THIRD_PARTY), None)
    if first is None and names:
        first = names[0]
    if first in LICENSED:
        cause = "LICENSED"
    elif first in THIRD_PARTY:
        cause = "THIRD_PARTY_MISSING"
    elif first:
        cause = "MISSING_UNREGISTERED"
    else:
        cause = "LOGIC_OR_EXPECTATION"
    records.append(dict(test=name, nodeid=nodeid, status=kind.lower(),
                        artefact=first or "", cause=cause,
                        all_missing=sorted(set(names))))

by = {}
for r in records:
    by.setdefault(r["cause"], []).append(r["test"])
out = dict(counts=counts, n_nonpass=len(records), records=records, by_cause=by)
print(json.dumps(out, indent=2))
(OUT / "test_causes.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
