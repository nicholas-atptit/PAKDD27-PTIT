"""Item 7b: exact overlap arithmetic for the deterministic-artifact sets, plus the
canonical-disclosure definition probe.

Writes outputs/repro/item7b_sets.json
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

REL = Path(r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
OUT = Path(r"K:/VSEF NEW PAPER/PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/outputs/repro")


def parse_list(src: str, var: str) -> list[str]:
    m = re.search(rf"{var}\s*=\s*\[(.*?)\]", src, re.S)
    return [x.replace("\\", "/") for x in re.findall(r"'([^']+)'", m.group(1))] if m else []


def main() -> int:
    rc = (REL / "scripts/reproduce_check.py").read_text(encoding="utf-8-sig")
    rf = (REL / "scripts/repeat_final.py").read_text(encoding="utf-8-sig")
    A = set(parse_list(rc, "ARTIFACTS"))
    B = set(parse_list(rf, "ARTIFACTS"))
    fig = pd.read_csv(REL / "figures/FIGURE_MANIFEST.csv")
    C = {str(x).replace("\\", "/") for x in set(fig.path) | set(fig.data_path)}
    U = A | B | C

    reg = pd.read_csv(REL / "FINAL_EVENT_REGISTRY.csv", dtype=str, keep_default_na=False)
    truth = lambda s: str(s).strip().lower() in ("true", "1")  # noqa: E731
    base = reg[reg.original_registry_member.map(truth)]
    b0 = pd.read_csv(REL / "inputs/HUMAN_INFORMED_EVENT_LEVEL_OUTCOMES.csv")
    b0 = b0[b0.condition == "B0_ORIGINAL_FROZEN"]

    res = {
        "A_reproduce_check": len(A),
        "B_repeat_final": len(B),
        "C_figure_manifest_paths": len(C),
        "A_and_B": len(A & B),
        "A_and_C": len(A & C),
        "B_and_C": len(B & C),
        "all_three": len(A & B & C),
        "union": len(U),
        "A_not_B": len(A - B),
        "B_not_A": len(B - A),
        "C_rows_in_manifest": len(fig),
        "figure_formats": sorted(fig.format.unique()) if "format" in fig else None,
        "canonical_107": {
            "original_registry_member_true": int(len(base)),
            "distinct_securities": int(base.security_id.nunique()),
            "self_canonical_within_107": int((base.canonical_event_id == base.event_id).sum()),
            "distinct_canonical_event_id_within_107": int(base.canonical_event_id.nunique()),
            "b0_events": int(len(b0)),
            "b0_events_inside_the_107": int(b0.event_id.isin(base.event_id).sum()),
            "registry_distinct_canonical_event_id_all359": int(reg.canonical_event_id.nunique()),
            "registry_self_canonical_all359": int((reg.canonical_event_id == reg.event_id).sum()),
        },
    }
    (OUT / "item7b_sets.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
