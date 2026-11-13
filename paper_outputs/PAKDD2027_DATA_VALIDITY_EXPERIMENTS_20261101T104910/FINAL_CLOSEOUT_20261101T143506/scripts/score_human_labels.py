"""Score a COMPLETED human adjudication packet. Not run in this closeout because no human labels exist yet.

Usage: python score_human_labels.py <completed_packet.csv|xlsx>
Outputs (next to the packet): HUMAN_AGREEMENT.json, HUMAN_REFERENCE_LABELS.csv, QC_METRICS_VS_HUMAN.csv
Refuses to run if reviewer columns are empty (no fabricated agreement).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PK = Path(__file__).resolve().parents[1] / "human_adjudication_packet"


def kappa(a: pd.Series, b: pd.Series) -> float:
    m = a.ne("") & b.ne("")
    a, b = a[m], b[m]
    if not len(a):
        return float("nan")
    cats = sorted(set(a) | set(b))
    po = (a == b).mean()
    pe = sum((a == c).mean() * (b == c).mean() for c in cats)
    return float((po - pe) / (1 - pe)) if pe < 1 else float("nan")


def main(path: str):
    f = Path(path)
    df = pd.read_excel(f, dtype=str).fillna("") if f.suffix == ".xlsx" else pd.read_csv(f, dtype=str, keep_default_na=False)
    q1a, q1b = "reviewer1_Q1_qualifies_primary_shock_YES_NO_UNSURE", "reviewer2_Q1_qualifies_primary_shock_YES_NO_UNSURE"
    if df[q1a].eq("").all() or df[q1b].eq("").all():
        sys.exit("Reviewer columns are empty: no human labels to score.")
    key = pd.read_csv(PK / "HUMAN_ADJUDICATION_KEY_SEALED_DO_NOT_SHARE_WITH_REVIEWERS.csv", dtype=str, keep_default_na=False)
    d = df.merge(key[["packet_id", "set", "record_id", "ai_label", "evidence_tier"]], on="packet_id")
    agree = {q: kappa(d[f"reviewer1_{q}"], d[f"reviewer2_{q}"]) for q in
             ("Q1_qualifies_primary_shock_YES_NO_UNSURE", "Q3_issuer_is_focal_entity_YES_NO_UNSURE", "Q4_instrument_is_listed_share_YES_NO_UNSURE")}
    d["human_label"] = np.where(d.adjudicator_final_label.ne(""), d.adjudicator_final_label,
                                np.where(d[q1a] == d[q1b], d[q1a], "UNRESOLVED_DISAGREEMENT"))
    d.to_csv(f.with_name("HUMAN_REFERENCE_LABELS.csv"), index=False)
    rows = []
    reg = d[d.set == "REGISTRY_107"]
    rule_invalid = reg.ai_label.isin(["CONFIRMED_INVALID", "INSUFFICIENT_EVIDENCE"])
    hum_invalid = reg.human_label.eq("NO")
    m = reg.human_label.isin(["YES", "NO"])
    for name, pred, truth, mask in (("QC2+QC3 invalidity vs human", rule_invalid, hum_invalid, m),):
        tp, fp = int((pred & truth & mask).sum()), int((pred & ~truth & mask).sum())
        fn, tn = int((~pred & truth & mask).sum()), int((~pred & ~truth & mask).sum())
        rows.append({"metric": name, "TP": tp, "FP": fp, "FN": fn, "TN": tn,
                     "precision": tp / (tp + fp) if tp + fp else np.nan, "recall": tp / (tp + fn) if tp + fn else np.nan})
    ho = d[d.set == "HELDOUT_176"]
    rows.append({"metric": "held-out rejected disclosures labelled YES by humans", "TP": int(ho.human_label.eq("YES").sum()),
                 "FP": "", "FN": "", "TN": int(ho.human_label.eq("NO").sum()), "precision": "", "recall": ""})
    pd.DataFrame(rows).to_csv(f.with_name("QC_METRICS_VS_HUMAN.csv"), index=False)
    Path(f.with_name("HUMAN_AGREEMENT.json")).write_text(json.dumps({"cohen_kappa": agree, "n_rows": len(d)}, indent=1))
    print(json.dumps(agree, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(PK / "HUMAN_ADJUDICATION_PACKET_BLINDED.csv"))
