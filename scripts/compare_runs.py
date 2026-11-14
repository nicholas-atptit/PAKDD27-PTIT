"""Compare two independent reproduction runs for determinism.

Two successful exit codes are not determinism. This compares, artefact by artefact:

  1. produced SHA-256 (byte level, within the same OS/container),
  2. every declared scientific quantity (reproduced_value),
  3. verification status per experiment.

Anything that differs is reported with both values, and the run is declared
non-deterministic for that item rather than averaged away.

Run:
  python scripts/compare_runs.py --a <run1/verification_report.json> \
                                 --b <run2/verification_report.json> \
                                 --out <comparison.json>
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    a = json.loads(Path(args.a).read_text(encoding="utf-8"))
    b = json.loads(Path(args.b).read_text(encoding="utf-8"))

    ea = {e["experiment_id"]: e for e in a["experiments"]}
    eb = {e["experiment_id"]: e for e in b["experiments"]}

    value_diffs, status_diffs = [], []
    for eid in sorted(set(ea) | set(eb)):
        x, y = ea.get(eid), eb.get(eid)
        if x is None or y is None:
            status_diffs.append({"experiment_id": eid, "a": "present" if x else "absent",
                                 "b": "present" if y else "absent"})
            continue
        if x["verification_status"] != y["verification_status"]:
            status_diffs.append({"experiment_id": eid, "a": x["verification_status"],
                                 "b": y["verification_status"]})
        if x["reproduced_value"] != y["reproduced_value"]:
            value_diffs.append({"experiment_id": eid, "a": x["reproduced_value"],
                                "b": y["reproduced_value"]})

    aa = {x["path"]: x["sha256"] for x in a["artifacts"]}
    ba = {x["path"]: x["sha256"] for x in b["artifacts"]}
    artefact_diffs = [{"path": p, "a": aa[p], "b": ba[p]}
                      for p in sorted(set(aa) | set(ba)) if aa.get(p) != ba.get(p)]

    payload = {
        "a": args.a, "b": args.b,
        "a_overall": a["overall_status"], "b_overall": b["overall_status"],
        "n_experiments": {"a": len(ea), "b": len(eb)},
        "n_artifacts": {"a": len(aa), "b": len(ba)},
        "value_differences": value_diffs,
        "status_differences": status_diffs,
        "artefact_byte_differences": artefact_diffs,
        "deterministic_values": not value_diffs and not status_diffs,
        "deterministic_bytes": not artefact_diffs,
        "verdict": ("DETERMINISTIC (values and bytes)" if not value_diffs and not status_diffs and not artefact_diffs
                    else "DETERMINISTIC (values; bytes differ)" if not value_diffs and not status_diffs
                    else "NON_DETERMINISTIC"),
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"experiments compared : {len(ea)} / {len(eb)}")
    print(f"artefacts compared   : {len(aa)} / {len(ba)}")
    print(f"value differences    : {len(value_diffs)}")
    print(f"status differences   : {len(status_diffs)}")
    print(f"byte differences     : {len(artefact_diffs)}")
    print(f"verdict              : {payload['verdict']}")


if __name__ == "__main__":
    main()
