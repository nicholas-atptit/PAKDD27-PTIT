"""Phase 5 scientific consistency gate: verify every mandated reconciliation target.

Each target is recomputed from a named artifact, not read from a summary. A target that cannot
be reproduced from an artifact is reported as NOT_FOUND rather than asserted -- the point of the
gate is to fail loudly if the numbers and the data ever diverge.

Run against the repository root (fresh clone or working copy). Usage:
    python verify_phase5_gate.py [repo_root] [--json out.json]
"""
import json
import sys
from pathlib import Path

import pandas as pd

FINAL = "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"
INCLUDE_POSSIBLE = "FINAL_UNRESOLVED_SENSITIVITY_INCLUDE_POSSIBLE"


def ok(got, want, label, notes=""):
    good = got == want
    return {"target": label, "expected": want, "actual": got,
            "status": "PASS" if good else "FAIL", "notes": notes}


def main(root: Path):
    res = []

    # ---- B0 layer -------------------------------------------------------
    bvf = pd.read_csv(root / "BASELINE_VS_FINAL.csv")
    b0 = bvf[bvf.condition == "B0_ORIGINAL_FROZEN"].iloc[0]
    res.append(ok(int(b0.n), 57, "B0 outcome events", "BASELINE_VS_FINAL.csv row B0_ORIGINAL_FROZEN"))
    res.append(ok(int(b0.securities), 33, "B0 securities", "same row"))

    reg = pd.read_csv(root / "FINAL_EVENT_REGISTRY.csv")
    res.append(ok(int(reg.original_registry_member.sum()), 107,
                  "B0 canonical disclosures",
                  "FINAL_EVENT_REGISTRY.csv original_registry_member == True"))

    # ---- final layer ----------------------------------------------------
    d = pd.read_csv(root / "FINAL_EVENT_LEVEL_OUTCOMES.csv")
    fin = d[d.condition == FINAL]
    ip = d[d.condition == INCLUDE_POSSIBLE]
    res.append(ok(int(fin.event_id.nunique()), 34, "Final outcome records", "condition == " + FINAL))
    res.append(ok(int(fin.security_id.nunique()), 27, "Final securities", "same condition"))
    res.append(ok(int(ip.event_id.nunique()), 46, "Final candidate events",
                  "condition == " + INCLUDE_POSSIBLE))
    res.append(ok(int(ip.security_id.nunique()), 34, "Candidate-event securities",
                  "same condition (not the 27 of the main cohort)"))
    res.append(ok(bool(set(fin.event_id) <= set(ip.event_id)), True,
                  "Main cohort is a subset of the candidate set",
                  "12 candidate events are excluded from the main cohort"))

    # ---- matched layer --------------------------------------------------
    mc = pd.read_csv(root / "MATCHED_EVENT_COMPARISON.csv")
    src = mc[(mc.membership == "MATCHED") &
             (mc.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT")]
    res.append(ok(len(src), 18, "Source-linked matched pairs", "MATCHED + SOURCE_LINKED_UNDERLYING_EVENT"))
    res.append(ok(int(src.security_id.nunique()), 14, "Matched securities", "same filter"))

    # ---- unit definition ------------------------------------------------
    res.append(ok(int(fin.event_id.nunique()), 34, "Distinct event IDs", "final cohort"))
    res.append(ok(int(fin.analysis_episode_id.nunique()), 33, "Distinct price episodes",
                  "one shared TPIPL episode"))

    # ---- labels preserved / confirmation separated ----------------------
    lab = pd.read_csv(root / "EVENT_CLASSIFICATION_RECONCILIATION.csv")
    res.append(ok(int(lab.human_label.notna().sum()), 286,
                  "Historical human labels preserved",
                  "225 NO + 57 UNSURE + 4 YES; 73 blank by design"))
    res.append(ok(int(reg.strict_source_confirmed.sum()), 4,
                  "strict_source_confirmed flag count (registry)",
                  "4 flags; the outcome cohort's strict subset is 2"))
    res.append(ok(int((lab.human_adjudicator_final_label.notna()).sum()), 0,
                  "Human adjudication is absent",
                  "H4 NOT_ESTABLISHED: no adjudicated accuracy set exists"))

    # ---- estimands present ---------------------------------------------
    surv = pd.read_csv(root / "SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv")
    res.append(ok(sorted(surv.horizon.unique().tolist()),
                  [1, 2, 5, 10, 20, 40, 60, 100],
                  "Recovery/at-risk horizon grid present", "SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv"))

    abl = pd.read_csv(root / "FINAL_QC_ABLATIONS.csv")
    res.append(ok(sorted(abl.n.tolist()), [32, 34, 34, 34, 38, 56],
                  "Ablation sizes", "six one-gate-removal conditions"))

    # ---- report ---------------------------------------------------------
    rolled = [r for r in res if r["status"] == "FAIL"]
    print(f"{'STATUS':6} {'TARGET':46} {'EXPECTED':>10} {'ACTUAL':>10}")
    print("-" * 78)
    for r in res:
        print(f"{r['status']:6} {r['target'][:46]:46} {str(r['expected'])[:10]:>10} "
              f"{str(r['actual'])[:10]:>10}")
    print("-" * 78)
    print(f"{len(res)-len(rolled)}/{len(res)} targets reconcile")

    if "--json" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--json") + 1])
        out.write_text(json.dumps({"targets": res, "failed": rolled}, indent=2), encoding="utf-8")
        print(f"wrote {out}")

    return 0 if not rolled else 1


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else Path.cwd()
    sys.exit(main(root))
