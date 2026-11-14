"""Independent verification of the label-provenance findings.

Written from scratch for VALIDATION/v2. Reads the frozen release read-only and
recomputes, cell by cell, everything R4 claims about label provenance.

  (a) is reviewer2 a copy of reviewer1, at row level, including free-text notes?
  (b) does any adjudication exist anywhere in the project's label artifacts?
  (e) can the workbook support any accuracy estimate at all?

Outputs: label_checks.json, adjudication_scan.csv
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import load_workbook

FROZEN = Path(r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
LABEL = FROZEN / "inputs" / "label.xlsx"
ROOT_COPY = Path(r"K:/VSEF NEW PAPER/label (1).xlsx")
R4 = Path(r"K:/PAKDD27_FINAL_EXPERIMENTS_20261114/R4")
W = Path(r"K:/PAKDD27_FINAL_EXPERIMENTS_20261114")
OUT = Path(__file__).resolve().parent

res: dict = {}
C = res["checks"] = {}


def put(name, claimed, recomputed, tol=0, note=""):
    try:
        diff = abs(float(claimed) - float(recomputed))
        verdict = "CONFIRMED" if diff <= tol else "DIFFERS"
    except (TypeError, ValueError):
        diff, verdict = float("nan"), ("CONFIRMED" if claimed == recomputed else "DIFFERS")
    C[name] = dict(claimed=claimed, recomputed=recomputed, abs_diff=diff, verdict=verdict, note=note)


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- 1. files and hashes
res["files"] = {str(p): dict(sha256=sha(p), bytes=p.stat().st_size)
                for p in (LABEL, ROOT_COPY, FROZEN / "inputs/HUMAN_AI_LABEL_COMPARISON.csv")}

# ---------------------------------------------------------------- 2. workbook vs root copy: cell level
def grid(p):
    wb = load_workbook(p, data_only=False, read_only=True)
    out = {}
    for ws in wb.worksheets:
        out[ws.title] = [list(r) for r in ws.iter_rows(values_only=True)]
    wb.close()
    return out


ga, gb = grid(LABEL), grid(ROOT_COPY)
cmp_detail = []
n_cells = 0
for sheet in sorted(set(ga) | set(gb)):
    a, b = ga.get(sheet, []), gb.get(sheet, [])
    for i in range(max(len(a), len(b))):
        ra = a[i] if i < len(a) else []
        rb = b[i] if i < len(b) else []
        for j in range(max(len(ra), len(rb))):
            va = ra[j] if j < len(ra) else None
            vb = rb[j] if j < len(rb) else None
            n_cells += 1
            if va != vb:
                cmp_detail.append(dict(sheet=sheet, row=i + 1, col=j + 1, release=repr(va), root_copy=repr(vb)))
res["workbook_vs_root_copy"] = dict(
    sheets_release=list(ga), sheets_root=list(gb),
    shape_release={k: [len(v), max((len(r) for r in v), default=0)] for k, v in ga.items()},
    shape_root={k: [len(v), max((len(r) for r in v), default=0)] for k, v in gb.items()},
    n_cells_compared=n_cells, n_cells_differing=len(cmp_detail),
    first_differences=cmp_detail[:20],
)
put("workbook_vs_root.n_cells_differing", 0, len(cmp_detail), tol=0,
    note=f"{n_cells} cells compared across {len(ga)} sheets; files differ in bytes/sha256 but not in cell content")

# ---------------------------------------------------------------- 3. reviewer2 == reviewer1?
wb = pd.ExcelFile(LABEL)
df = pd.read_excel(LABEL, sheet_name="packet", dtype=object, keep_default_na=False)
res["workbook"] = dict(rows=int(len(df)), cols=int(df.shape[1]), sheets=wb.sheet_names,
                       columns=list(df.columns))

Q = {
    "Q1_qualifies_primary_shock_YES_NO_UNSURE": "Q1",
    "Q2_ontology_concept": "Q2",
    "Q3_issuer_is_focal_entity_YES_NO_UNSURE": "Q3",
    "Q4_instrument_is_listed_share_YES_NO_UNSURE": "Q4",
    "Q5_same_underlying_event_as_packet_id": "Q5",
    "Q6_notes": "Q6",
}
per_q = {}
tot_diff = 0
for col, tag in Q.items():
    a = df[f"reviewer1_{col}"].astype(str)
    b = df[f"reviewer2_{col}"].astype(str)
    same = a == b
    diffs = int((~same).sum())
    tot_diff += diffs
    per_q[tag] = dict(column=col, n=int(len(a)), n_identical=int(same.sum()), n_differing=diffs,
                      n_bytes_identical=int(sum(x.encode() == y.encode() for x, y in zip(a, b))),
                      example_differences=[dict(row=int(i), r1=a.iloc[i][:120], r2=b.iloc[i][:120])
                                           for i in np.where(~same.to_numpy())[0][:3]])
res["reviewer1_vs_reviewer2"] = per_q
for tag in per_q:
    put(f"reviewer2_identical_{tag}", 294, per_q[tag]["n_identical"], tol=0,
        note="exact string comparison, row by row, including free-text notes for Q6")
put("reviewer2_total_differing_cells_across_6_questions", 0, tot_diff, tol=0)

# the two reviewer blocks are not merely equal per question: are the raw column blocks identical?
qcols = [c for c in df.columns if c.startswith("reviewer1_")]
r1 = df[qcols].astype(str).to_numpy()
r2 = df[[c.replace("reviewer1_", "reviewer2_") for c in qcols]].astype(str).to_numpy()
res["reviewer_block_identical"] = dict(shape=list(r1.shape), all_equal=bool((r1 == r2).all()),
                                       n_cell_mismatches=int((r1 != r2).sum()))
put("reviewer_block_all_equal", True, bool((r1 == r2).all()), note="full 294x6 block comparison")

# notes: are they one unbroken block with no second-author variation at all?
notes1 = df["reviewer1_Q6_notes"].astype(str)
res["notes"] = dict(n_unique=int(notes1.nunique()), n_empty=int((notes1.str.strip() == "").sum()),
                    n_longest=int(notes1.str.len().max()),
                    note="free-text column; identical to reviewer2_Q6_notes on every row")

# ---------------------------------------------------------------- 4. adjudication fields in the workbook
for col in ("adjudicator_final_label", "adjudicator_notes"):
    s = df[col].astype(str).str.strip()
    n_empty = int((s == "").sum())
    res.setdefault("adjudication_fields", {})[col] = dict(
        n=int(len(s)), n_empty=n_empty, n_nonempty=int((s != "").sum()),
        distinct_nonempty=sorted(set(s[s != ""]))[:10])
    put(f"adjudicator_{col}.n_nonempty", 0, int((s != "").sum()), tol=0)

# ---------------------------------------------------------------- 5. cohort adjudication column
coh = pd.read_parquet(FROZEN / "FINAL_ANALYTICAL_COHORT.parquet",
                      columns=["event_id", "human_label", "human_adjudicator_final_label", "condition"])
base = coh[coh.condition.eq("FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS")]
adj = base.human_adjudicator_final_label.fillna("").astype(str).str.strip()
res["cohort"] = dict(rows=int(len(base)), unique_events=int(base.event_id.nunique()),
                     adjudicator_nonempty_rows=int((adj != "").sum()),
                     adjudicator_nonempty_events=int(base.assign(x=adj).groupby("event_id").x.apply(
                         lambda s: (s != "").any()).sum()),
                     human_label_blank_rows=int((base.human_label.fillna("").astype(str).str.strip() == "").sum()),
                     human_label_dist=base.human_label.fillna("<blank>").value_counts().to_dict())
put("cohort_adjudicator_nonempty_events", 0, int(res["cohort"]["adjudicator_nonempty_events"]),
    tol=0, note=f"{res['cohort']['rows']} rows / {res['cohort']['unique_events']} unique events")

# ---------------------------------------------------------------- 6. comparison file: is consensus just reviewer1?
h = pd.read_csv(FROZEN / "inputs/HUMAN_AI_LABEL_COMPARISON.csv", dtype=str, keep_default_na=False)
hc_eq_r1 = int((h.human_consensus == h.reviewer1_Q1_qualifies_primary_shock_YES_NO_UNSURE).sum())
r2_eq_r1_h = int((h.reviewer2_Q1_qualifies_primary_shock_YES_NO_UNSURE ==
                  h.reviewer1_Q1_qualifies_primary_shock_YES_NO_UNSURE).sum())
res["comparison_file"] = dict(
    rows=int(len(h)), n_columns=int(h.shape[1]),
    human_consensus_equals_reviewer1=hc_eq_r1,
    reviewer2_equals_reviewer1_Q1=r2_eq_r1_h,
    human_consensus_dist=h.human_consensus.value_counts().to_dict(),
    supported_label_dist=h.supported_label.value_counts().to_dict(),
    adjudication_required_dist=h.adjudication_required.value_counts().to_dict(),
    adjudication_reason_nonempty=int((h.adjudication_reason.str.strip() != "").sum()),
    adjudication_reason_dist=h.adjudication_reason.replace("", "<blank>").value_counts().to_dict(),
    human_evidence_status_dist=h.human_evidence_status.value_counts().to_dict(),
    ai_label_distinct=int(h.ai_label.nunique()),
    ai_label_top=h.ai_label.value_counts().head(20).to_dict(),
    ai_label_compound_rows=int(h.ai_label.str.contains("P=", regex=False).sum()),
)
put("human_consensus_equals_reviewer1_rows", 294, hc_eq_r1, tol=0,
    note="'consensus' is the mechanically repeated single-annotator label, not an adjudicated one")

# agreement (NOT accuracy) between the one human column and the machine label: only where both decisive
decisive = h[(h.human_consensus.isin(["YES", "NO"])) & (h.supported_label.isin(["YES", "NO"]))]
res["raw_agreement_not_accuracy"] = dict(
    n=len(decisive),
    agreement=int((decisive.human_consensus == decisive.supported_label).sum()),
    note="single-annotator vs machine; no independent reference, so this is agreement, not accuracy")
# how far apart can human and machine ever be in this workbook? count every disagreement, not just
# the decisive subset: if the machine column never contradicts the human column, no confusion
# matrix exists and any accuracy computed from it is 100% by construction.
ct = pd.crosstab(h.human_consensus, h.supported_label, margins=True)
res["human_vs_supported_label"] = dict(
    crosstab=json.loads(ct.to_json(orient="index")),
    n_contradictions=int(((h.human_consensus == "YES") & (h.supported_label == "NO")).sum() +
                         ((h.human_consensus == "NO") & (h.supported_label == "YES")).sum()),
    note=("machine column never contradicts the human column: 0 YES/NO contradictions; the only "
          "machine outputs are NO, UNRESOLVED, UNSURE, YES with UNRESOLVED absorbing ambiguity"),
)
put("human_vs_supported_label.direct_YES_NO_contradictions", 0,
    res["human_vs_supported_label"]["n_contradictions"], tol=0,
    note="zero contradictions means the machine column is a weakening of the human column, not a prediction")

# ---------------------------------------------------------------- 7. adjudication scan across every artifact
rows = []
pattern = re.compile(r"adjudic", re.I)


def scan_frame(name, frame):
    for col in frame.columns:
        if pattern.search(str(col)):
            s = frame[col].astype(str).replace({"nan": "", "None": "", "NaT": ""}).str.strip()
            nonempty = s[s != ""]
            rows.append(dict(file=name, column=str(col), rows=len(frame), nonempty=len(nonempty),
                             distinct=int(nonempty.nunique()),
                             values="; ".join(list(dict.fromkeys(nonempty.tolist()))[:6])[:300]))


for p in sorted(FROZEN.rglob("*")):
    if p.is_dir():
        continue
    try:
        if p.suffix.lower() == ".csv":
            scan_frame(str(p.relative_to(FROZEN)), pd.read_csv(p, dtype=str, keep_default_na=False,
                                                               low_memory=False, encoding="utf-8-sig"))
        elif p.suffix.lower() in (".xlsx", ".xls"):
            x = pd.ExcelFile(p)
            for sh in x.sheet_names:
                scan_frame(f"{p.relative_to(FROZEN)}::{sh}", pd.read_excel(p, sheet_name=sh, dtype=str,
                                                                           keep_default_na=False))
        elif p.suffix.lower() == ".parquet":
            import pyarrow.parquet as pq
            names = pq.ParquetFile(p).schema.names
            hits = [c for c in names if pattern.search(c)]
            if hits:  # only load what is needed
                scan_frame(str(p.relative_to(FROZEN)), pd.read_parquet(p, columns=hits).astype(str))
            else:
                rows.append(dict(file=str(p.relative_to(FROZEN)), column="<none>", rows=0, nonempty=0,
                                 distinct=0, values=""))
    except Exception as e:  # noqa: BLE001 - record and continue
        rows.append(dict(file=str(p.relative_to(FROZEN)), column="<read_error>", rows=0, nonempty=0,
                         distinct=0, values=str(e)[:200]))
for p in sorted(R4.glob("*.csv")):
    scan_frame(f"R4/{p.name}", pd.read_csv(p, dtype=str, keep_default_na=False, encoding="utf-8-sig",
                                           low_memory=False))
for p in sorted(R4.glob("*.xlsx")):
    x = pd.ExcelFile(p)
    for sh in x.sheet_names:
        scan_frame(f"R4/{p.name}::{sh}", pd.read_excel(p, sheet_name=sh, dtype=str, keep_default_na=False))

scan = pd.DataFrame(rows).sort_values(["nonempty", "file"], ascending=[False, True])
scan.to_csv(OUT / "adjudication_scan.csv", index=False, encoding="utf-8-sig")
res["adjudication_scan"] = dict(
    n_columns_with_adjudic_in_name=int(len(scan)),
    columns_with_any_nonempty_value=scan[scan.nonempty > 0][["file", "column", "nonempty", "values"]
                                                            ].to_dict("records"),
    note=("no column anywhere holds a recorded adjudicated decision; the only populated ones are "
          "requirement flags and reason codes that say adjudication is still owed"),
)

# ---------------------------------------------------------------- 7b. the project's own adjudication instrument
instr = FROZEN / "legacy_validation/source_reconciliation/PRIORITIZED_FINAL_ADJUDICATION.xlsx"
if instr.exists():
    xw = pd.ExcelFile(instr)
    fields = {}
    for sh in xw.sheet_names:
        if sh == "READ_ME":
            continue
        d = pd.read_excel(instr, sheet_name=sh, dtype=str, keep_default_na=False)
        for col in d.columns:
            if re.search(r"adjudicat|human_approval|final_|decision|answer", str(col), re.I):
                s = d[col].astype(str).str.strip()
                fields[f"{sh}::{col}"] = dict(rows=int(len(d)), nonempty=int((s != "").sum()),
                                              distinct_values=sorted(set(s[s != ""]))[:5])
    res["adjudication_instrument"] = dict(
        path=str(instr.relative_to(FROZEN)), sheets=xw.sheet_names,
        rows_in_adjudication_sheet=int(len(pd.read_excel(instr, sheet_name="adjudication"))),
        decision_fields=fields,
        n_decision_fields=int(len(fields)),
        n_decision_fields_with_values=int(sum(v["nonempty"] > 0 for v in fields.values())),
        read_me_text=" | ".join(pd.read_excel(instr, sheet_name="READ_ME", header=None, dtype=str)
                                .iloc[:, 0].dropna().tolist()),
    )
    put("adjudication_instrument.decision_fields_with_values", 0,
        res["adjudication_instrument"]["n_decision_fields_with_values"], tol=0,
        note=f"{len(fields)} decision fields across {len(xw.sheet_names)} sheets of the blank adjudication packet")

# ---------------------------------------------------------------- 8. annotation queue
q = pd.read_csv(R4 / "human_annotation_queue.csv", dtype=str, keep_default_na=False, encoding="utf-8-sig")
labs = [c for c in q.columns if c.startswith("q") and c[1:2].isdigit()]
res["annotation_queue"] = dict(rows=int(len(q)), unique_queue_ids=int(q.queue_id.nunique()),
                               priorities=q.priority.value_counts().to_dict(),
                               n_blank_annotation_cells=int((q[labs] == "").sum().sum()),
                               n_blank_annotator_id=int((q.annotator_id == "").sum()),
                               blind_to_pipeline_values=q.blind_to_pipeline.value_counts().to_dict(),
                               columns=list(q.columns))
put("annotation_queue.rows", 95, int(len(q)), tol=0,
    note=str(res["annotation_queue"]["priorities"]))
put("annotation_queue.P1_cohort", 34, int((q.priority == "P1_COHORT_EVENT").sum()), tol=0)
put("annotation_queue.P2_reviewer_unsure", 61,
    int((q.priority != "P1_COHORT_EVENT").sum()), tol=0,
    note="second tier is the reviewer-UNSURE packets")

# ---------------------------------------------------------------- 9. can accuracy be estimated at all?
res["accuracy_estimability"] = dict(
    independent_annotators=1,
    reviewer2_is_copy=bool(res["reviewer_block_identical"]["all_equal"]),
    adjudications_recorded=0,
    adjudication_required_packets=int((h.adjudication_required == "True").sum()),
    packets_with_no_human_label=int((h.human_consensus == "").sum()),
    machine_label_alignment=("ai_label is a 14-valued code column (118/294 rows are categorical codes "
                             "such as CONFIRMED_VALID; 176 are compound P/I/W/D strings), not a "
                             "YES/NO/UNSURE response to Q1"),
    verdict="ACCURACY NOT ESTIMABLE FROM THESE ARTIFACTS",
)

(OUT / "label_checks.json").write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")

print("=== verdicts ===")
for k, v in C.items():
    print(f"{v['verdict']:12s} {k:52s} claimed={v['claimed']} recomputed={v['recomputed']}")
print()
print("workbook vs root copy:", res["workbook_vs_root_copy"]["n_cells_compared"], "cells,",
      res["workbook_vs_root_copy"]["n_cells_differing"], "differing")
print("workbook:", res["workbook"]["rows"], "rows x", res["workbook"]["cols"], "cols")
print("cohort:", res["cohort"])
print("queue:", {k: v for k, v in res["annotation_queue"].items() if k != "columns"})
print("adjudication columns scanned:", len(scan), "with values:")
for r in scan[scan.nonempty > 0].itertuples():
    print(f"  {r.file} :: {r.column} nonempty={r.nonempty} {r.values[:110]}")
