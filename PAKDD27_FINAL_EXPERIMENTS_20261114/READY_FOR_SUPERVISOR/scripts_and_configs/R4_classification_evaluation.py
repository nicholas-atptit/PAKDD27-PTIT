"""R4 - Scoring code for independently annotated disclosure records.

Refuses to score unless the annotations are genuinely independent and adjudicated. This is the
point: the project's existing workbook fails both conditions, and a scorer that silently
produced precision and recall from it would manufacture a result.

Usage
  python classification_evaluation.py --labels completed.xlsx --queue human_annotation_queue.csv
                                     --decisions pipeline_decisions.csv --out validation_results.csv
  python classification_evaluation.py --selftest     # proves the code runs, on synthetic arrays

A completed label file must contain, per row: queue_id, annotator_id_1, annotator_id_2,
annotator_1_Q1, annotator_2_Q1, adjudicated_Q1.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

VALID = {"YES", "NO", "UNSURE"}


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def cohen_kappa(a, b):
    a, b = np.asarray(a), np.asarray(b)
    labels = sorted(set(a) | set(b))
    n = len(a)
    if n == 0:
        return np.nan
    po = float((a == b).mean())
    pe = float(sum((a == l).mean() * (b == l).mean() for l in labels))
    return float((po - pe) / (1 - pe)) if pe < 1 else np.nan


def metrics(labels, decisions):
    """Binary metrics treating only YES as positive; UNSURE excluded from the decisive set."""
    df = pd.DataFrame({"label": labels, "decision": decisions})
    df = df[df.label.isin(["YES", "NO"]) & df.decision.isin(["YES", "NO"])]
    tp = int(((df.label == "YES") & (df.decision == "YES")).sum())
    fp = int(((df.label == "NO") & (df.decision == "YES")).sum())
    fn = int(((df.label == "YES") & (df.decision == "NO")).sum())
    tn = int(((df.label == "NO") & (df.decision == "NO")).sum())
    prec = tp / (tp + fp) if tp + fp else np.nan
    rec = tp / (tp + fn) if tp + fn else np.nan
    f1 = 2 * prec * rec / (prec + rec) if prec == prec and rec == rec and (prec + rec) else np.nan
    return dict(n_decisive=len(df), tp=tp, fp=fp, fn=fn, tn=tn,
                precision=prec, precision_ci=wilson(tp, tp + fp),
                recall=rec, recall_ci=wilson(tp, tp + fn),
                f1=f1, accuracy=float((df.label == df.decision).mean()) if len(df) else np.nan,
                accuracy_ci=wilson(int((df.label == df.decision).sum()), len(df)))


def validate(frame):
    problems = []
    for c in ("queue_id", "annotator_id_1", "annotator_id_2", "annotator_1_Q1",
              "annotator_2_Q1", "adjudicated_Q1"):
        if c not in frame.columns:
            problems.append(f"missing column {c}")
    if problems:
        return problems
    if (frame.annotator_id_1 == frame.annotator_id_2).any():
        problems.append("the two annotator columns carry the same annotator id on at least one row")
    same = (frame.annotator_1_Q1.astype(str).str.upper() == frame.annotator_2_Q1.astype(str).str.upper())
    if len(frame) and same.all():
        problems.append("annotator_1_Q1 and annotator_2_Q1 are identical on every row "
                        "(this is the defect present in the project's existing workbook)")
    bad = set(frame.annotator_1_Q1.str.upper()) | set(frame.annotator_2_Q1.str.upper())
    if not bad <= VALID:
        problems.append(f"invalid values outside {sorted(VALID)}: {sorted(bad - VALID)}")
    if (frame.adjudicated_Q1.astype(str).str.strip() == "").any():
        problems.append("adjudication is incomplete")
    return problems


def selftest(out: Path):
    """Synthetic check that the arithmetic executes. NOT research evidence."""
    rng = np.random.default_rng(0)
    n = 60
    truth = rng.choice(["YES", "NO"], n, p=[0.4, 0.6])
    a1 = np.where(rng.random(n) < 0.8, truth, rng.choice(["YES", "NO", "UNSURE"], n))
    a2 = np.where(rng.random(n) < 0.75, truth, rng.choice(["YES", "NO", "UNSURE"], n))
    decision = np.where(rng.random(n) < 0.7, truth, rng.choice(["YES", "NO"], n))
    m = metrics(a1, decision)
    res = dict(mode="SYNTHETIC_SELFTEST_NOT_RESEARCH_EVIDENCE", rows=n,
               kappa=cohen_kappa(a1, a2), metrics=m,
               note="random numbers; proves only that the scorer runs end to end")
    out.write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
    print(json.dumps(res, indent=2, default=str))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--labels")
    ap.add_argument("--queue")
    ap.add_argument("--decisions")
    ap.add_argument("--out", default="validation_results.csv")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    here = Path(__file__).resolve().parent

    if a.selftest:
        selftest(here / "classification_selftest.json")
        return

    if not (a.labels and a.queue and a.decisions):
        raise SystemExit("need --labels, --queue and --decisions (or --selftest)")

    labs = pd.read_excel(a.labels, sheet_name="annotation", dtype=str).fillna("")
    problems = validate(labs)
    if problems:
        print("REFUSING TO SCORE. The annotation file is not valid ground truth:")
        for p in problems:
            print(" -", p)
        raise SystemExit(2)

    q = pd.read_csv(a.queue, dtype=str).fillna("")
    dec = pd.read_csv(a.decisions, dtype=str).fillna("")
    df = labs.merge(q, on="queue_id", how="left").merge(dec, on="queue_id", how="left")

    out_rows = []
    kappa = cohen_kappa(df.annotator_1_Q1.str.upper(), df.annotator_2_Q1.str.upper())
    for pipe, col in (("B0", "b0_decision"), ("FINAL", "final_decision")):
        if col not in df.columns:
            continue
        m = metrics(df.adjudicated_Q1.str.upper(), df[col].str.upper())
        out_rows.append(dict(pipeline=pipe, **{k: (v[0] if isinstance(v, tuple) else v) for k, v in m.items()},
                             precision_ci_lo=m["precision_ci"][0], precision_ci_hi=m["precision_ci"][1],
                             recall_ci_lo=m["recall_ci"][0], recall_ci_hi=m["recall_ci"][1],
                             kappa_between_annotators=kappa))
    pd.DataFrame(out_rows).to_csv(a.out, index=False)
    print(f"scored {len(df)} rows -> {a.out}")


if __name__ == "__main__":
    main()
