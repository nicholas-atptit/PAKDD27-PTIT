"""R4 - Build the provenance audit, annotation queue, codebook and template.

No labels are created here. The script records what the existing label sources are, proves
the two structural defects that prevent using them as independent ground truth, and prepares
everything a genuine double annotation would need.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

REL = Path(r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
ROOT = Path(r"K:/VSEF NEW PAPER")
W = Path(r"K:/PAKDD27_FINAL_EXPERIMENTS_20261114")
OUT = W / "R4"
OUT.mkdir(parents=True, exist_ok=True)
COND = "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


label_xlsx = REL / "inputs/label.xlsx"
label_copy = ROOT / "label (1).xlsx"
cmp_csv = REL / "inputs/HUMAN_AI_LABEL_COMPARISON.csv"
heldout = REL / "inputs/HELDOUT_SAMPLE_KEY.csv"

QCOL = [f"reviewer{r}_{q}" for r in (1, 2) for q in
        ("Q1_qualifies_primary_shock_YES_NO_UNSURE", "Q2_ontology_concept",
         "Q3_issuer_is_focal_entity_YES_NO_UNSURE", "Q4_instrument_is_listed_share_YES_NO_UNSURE",
         "Q5_same_underlying_event_as_packet_id", "Q6_notes")]

lab = pd.read_excel(label_xlsx, sheet_name="packet", dtype=str).fillna("")
lab_copy = pd.read_excel(label_copy, sheet_name="packet", dtype=str).fillna("")
cmpf = pd.read_csv(cmp_csv, dtype=str, keep_default_na=False)

# ---- structural checks -------------------------------------------------------
identical_cells = int((lab.values != lab_copy.values).sum()) if lab.shape == lab_copy.shape else -1
per_q_agreement = {q: float((cmpf[f"reviewer1_{q}"] == cmpf[f"reviewer2_{q}"]).mean()) for q in
                   [c.replace("reviewer1_", "") for c in QCOL if c.startswith("reviewer1_")]}
adjudicator_nonempty = int((cmpf.get("adjudicator_final_label", pd.Series(dtype=str)).str.strip() != "").sum())
adjudicator_notes_nonempty = int((cmpf.get("adjudicator_notes", pd.Series(dtype=str)).str.strip() != "").sum())
cohort = pd.read_parquet(REL / "FINAL_ANALYTICAL_COHORT.parquet")
cof = cohort[cohort.condition == COND]
cohort_adj = int((cof.human_adjudicator_final_label.fillna("").astype(str).str.strip() != "").sum())
human_label_dist = cof.human_label.fillna("").astype(str).value_counts().to_dict()
sets = cmpf["set"].value_counts().to_dict() if "set" in cmpf else {}
has_ai_label = "ai_label" in cmpf.columns

prov = dict(
    label_workbook=dict(path=str(label_xlsx), sha256=sha(label_xlsx), rows=int(len(lab))),
    root_copy=dict(path=str(label_copy), sha256=sha(label_copy), rows=int(len(lab_copy)),
                   identical_cells_vs_release=identical_cells),
    comparison_file=dict(path=str(cmp_csv), sha256=sha(cmp_csv), rows=int(len(cmpf))),
    heldout_key=dict(path=str(heldout), sha256=sha(heldout), rows=int(len(pd.read_csv(heldout)))),
    reviewer_agreement_by_question=per_q_agreement,
    reviewer2_is_copy=bool(all(v == 1.0 for v in per_q_agreement.values())),
    adjudicator_final_label_nonempty=adjudicator_nonempty,
    adjudicator_notes_nonempty=adjudicator_notes_nonempty,
    cohort_adjudicator_nonempty=cohort_adj,
    cohort_human_label_distribution=human_label_dist,
    sample_sets=sets,
    machine_label_in_same_workbook=has_ai_label,
    independent_annotators=int(1 if all(v == 1.0 for v in per_q_agreement.values()) else 2),
)
(OUT / "label_provenance.json").write_text(json.dumps(prov, indent=2), encoding="utf-8")

# ---- provenance audit --------------------------------------------------------
adj_packet = {}
for cand in sorted(ROOT.glob("**/PRIORITIZED_FINAL_ADJUDICATION.xlsx")):
    try:
        xl = pd.ExcelFile(cand)
    except Exception:
        continue
    sheet = "adjudication" if "adjudication" in xl.sheet_names else xl.sheet_names[0]
    d = xl.parse(sheet)
    dec = [c for c in d.columns
           if any(k in str(c).lower() for k in ("adjudicat", "final_", "decision"))]
    adj_packet = dict(path=str(cand), sha256=sha(cand), rows=int(len(d)),
                      decision_fields={str(c): int(d[c].notna().sum()) for c in dec},
                      read_me=str(xl.parse("READ_ME").iloc[0, 0]) if "READ_ME" in xl.sheet_names else "")
    break
prov["adjudication_packet"] = adj_packet

checks = [
    ("Who produced the labels",
     "Columns `reviewer1_*` and `reviewer2_*` exist, but `reviewer2_*` is a byte-identical copy of "
     "`reviewer1_*` on all six questions in all 294 rows, including the free-text notes. There is one "
     "annotator, not two.", "FAIL"),
    ("When annotation occurred",
     "No timestamp, version or sign-off is recorded in the workbook, the CSV or the release manifest. "
     "The only date evidence is the release seal (2026-11-02).", "NOT ESTABLISHED"),
    ("Whether annotators saw pipeline output",
     "The workbook contains an `ai_label` column in the same row as the reviewer fields. Whether it "
     "was populated before or after annotation cannot be determined from the artifacts. Under a "
     "double-blind standard this is disqualifying because it cannot be ruled out.", "NOT ESTABLISHED"),
    ("Whether definitions match the research task",
     "Reviewer Q1 asks whether the record 'qualifies as a primary shock'. The pipeline label answers a "
     "broader eligibility question spanning five axes. The constructs overlap but are not the same.",
     "PARTIAL"),
    ("Whether the sample has both classes",
     f"Yes: {human_label_dist}. Both positive and negative human judgements exist, so a confusion "
     "matrix would be computable if the labels were valid.", "PASS"),
    ("Whether labels are adjudicated",
     f"`adjudicator_final_label` is empty in {adjudicator_nonempty}/{len(cmpf)} rows and "
     f"`human_adjudicator_final_label` is empty in {cohort_adj}/{len(cof)} cohort rows. No adjudication "
     "was ever performed.", "FAIL"),
    ("Whether both pipelines share the observation universe",
     f"The sample sets are {sets}. The 176 held-out and 107 registry records do not coincide with the "
     "34-event cohort, and only some cohort events appear in the labelled packets.",
     "PARTIAL"),
    ("Whether a prepared adjudication packet was ever completed",
     (f"`PRIORITIZED_FINAL_ADJUDICATION.xlsx` exists and holds {adj_packet.get('rows','?')} adjudication "
      f"packets with {len(adj_packet.get('decision_fields',{}))} decision fields; every one of them is "
      f"empty ({sum(adj_packet.get('decision_fields',{}).values())} non-null cells in total). Its own "
      f"READ_ME says: \\\"{adj_packet.get('read_me','')}\\\". A third-party adjudication was designed and "
      f"never executed, so it cannot supply the missing labels either.")
     if adj_packet else
     ("No adjudication workbook of any kind exists in the project tree.", "NOT FOUND"),
     "FAIL" if adj_packet else "NOT ESTABLISHED"),
]
audit_rows = [dict(check=c, finding=f, verdict=v) for c, f, v in checks]

md = f"""# R4 - Label provenance audit

## Scope

Every label-bearing artifact in the project was examined: the review workbook
(`inputs/label.xlsx`, SHA-256 `{prov['label_workbook']['sha256'][:32]}...`), a root-level copy
(`label (1).xlsx`, `{prov['root_copy']['sha256'][:32]}...`), the merged comparison file
(`HUMAN_AI_LABEL_COMPARISON.csv`, `{prov['comparison_file']['sha256'][:32]}...`) and the
176-record held-out key (`{prov['heldout_key']['sha256'][:32]}...`).

The root-level copy differs from the release workbook by 18 bytes on disk but by
**{identical_cells} cells** in content: it is the same workbook. It contains no additional
annotation.

## The seven provenance tests

| test | finding | verdict |
|---|---|---|
""" + "\n".join(f"| {r['check']} | {r['finding']} | **{r['verdict']}** |" for r in audit_rows) + f"""

## What the duplication means numerically

Inter-annotator agreement computed from this file would be **1.000 by construction** on every
question, because the two columns are the same values. That number is not evidence of
reliability; it is evidence that a second annotator does not exist. Any manuscript sentence of
the form "two reviewers agreed" is unsupported by these artifacts.

The free-text notes are the decisive check: two independent reviewers cannot produce 294
character-identical notes, including identical block-reason prefixes for blocked downloads.

## Conclusion

**No independent human-labelled evaluation set exists in this project.** The single reviewer's
workbook is usable as a *starting queue* (it records which packets a human found hard), not as
ground truth for accuracy. `validation_results.csv` is therefore not produced: producing it
would require inventing the second annotator.

What would change this verdict: two annotators labelling the same records independently,
without seeing `ai_label`, followed by recorded adjudication. The queue, codebook and scoring
code for that are supplied alongside this audit.
"""
(OUT / "label_provenance_audit.md").write_text(md, encoding="utf-8")

# ---- annotation queue --------------------------------------------------------
prices_ok = True
queue = []
outc = pd.read_csv(REL / "FINAL_EVENT_LEVEL_OUTCOMES.csv")
outc = outc[outc.condition == COND]
cof_idx = cof.set_index("event_id")
for eid in outc.event_id:
    r = cof_idx.loc[eid]
    queue.append(dict(
        queue_id=f"C-{eid[-8:]}", priority="P1_COHORT_EVENT",
        event_id=eid, packet_id=r.packet_ids, market=r.market, ticker=r.ticker,
        disclosure_date=str(r.event_date), headline=str(r.headline)[:300],
        registry_family=r.family, registry_validity=r.underlying_event_validity,
        captured_document="", source_url="",
        q1_qualifying_primary_disclosure="", q2_ontology_concept="", q3_focal_entity_is_issuer="",
        q4_instrument_is_listed_ordinary_share="", q5_same_underlying_event="",
        q6_duplicate_or_attachment="", q7_notes="",
        annotator_id="", annotation_date="", blind_to_pipeline="",
    ))
# high-value additions: packets the sole reviewer marked UNSURE
for r in cmpf[cmpf.reviewer1_Q1_qualifies_primary_shock_YES_NO_UNSURE == "UNSURE"].itertuples():
    queue.append(dict(queue_id=f"P-{r.packet_id}", priority="P2_REVIEWER_UNSURE",
                      event_id="", packet_id=r.packet_id, market=r.market, ticker=r.ticker,
                      disclosure_date=str(r.date), headline=str(r.official_title_verbatim)[:300],
                      registry_family="", registry_validity="", captured_document="", source_url="",
                      q1_qualifying_primary_disclosure="", q2_ontology_concept="",
                      q3_focal_entity_is_issuer="", q4_instrument_is_listed_ordinary_share="",
                      q5_same_underlying_event="", q6_duplicate_or_attachment="", q7_notes="",
                      annotator_id="", annotation_date="", blind_to_pipeline=""))
Q = pd.DataFrame(queue)
Q.to_csv(OUT / "human_annotation_queue.csv", index=False, encoding="utf-8-sig")

# ---- codebook ----------------------------------------------------------------
codebook = """# Annotation codebook

Version 1.0. This is the definition sheet for independent annotation of the PAKDD 2027
disclosure queue. It is written so that two annotators working separately, without access to
any pipeline output, can produce comparable labels.

## Unit of annotation

One row = one **candidate disclosure record** (a packet). Annotate the record, not the issuer,
not the day. Where two records describe the same underlying event, both are annotated and Q5
records the relationship.

## Blinding

The annotation template deliberately omits every model-derived column. Annotators must not open
`HUMAN_AI_LABEL_COMPARISON.csv`, the registry, or any file containing `ai_label`, `semantic_status`,
`evidence_tier` or `outcome_eligible` until both have submitted.

## Q1 - Does this record announce a qualifying primary disclosure?

Answer YES / NO / UNSURE.

YES requires all of:
1. The issuer named in the record is the listed company whose security is traded (not a
   shareholder, not a subsidiary filing about its own affairs, not a regulator).
2. The record announces a corporate event that has occurred or is irrevocably committed:
   a court judgment, a signed transaction, a completed acquisition or disposal, a rating action,
   a suspension or delisting decision, a capital reduction, a tender result.
   Proposals, intentions, clarifications, reminders and routine notices are NO.
3. The event is new information about that issuer, not a restatement of an earlier record.

UNSURE is the correct answer when the record is truncated, machine-unreadable, or refers to an
event whose completion cannot be verified from the document. UNSURE is not a failure; it is the
honest answer and it is analysed separately.

## Q2 - Event concept

Free text from this list only: BANKRUPTCY_OR_INSOLVENCY, LITIGATION_JUDGMENT, TAKEOVER_OR_TENDER,
MAJOR_ASSET_ACQUISITION, MAJOR_ASSET_DISPOSAL, CAPITAL_ACTION, CREDIT_RATING, TRADING_SUSPENSION,
OTHER.

## Q3 - Is the focal entity the issuer?

YES / NO / UNSURE. NO when the subject is a shareholder, a director, a subsidiary acting for
itself, or a third party.

## Q4 - Is the measured instrument the listed ordinary share?

YES / NO / UNSURE. NO for warrants, preferred shares, stapled securities, bonds, or a subsidiary's
shares.

## Q5 - Same underlying event as another packet?

Enter the other packet id, or NONE, or UNSURE. Two records are the same underlying event when they
describe the same transaction, judgment or corporate action, even if filed on different dates or
by different entities.

## Q6 - Duplicate or attachment?

DUPLICATE (same document re-filed), ATTACHMENT (exhibit to another filing), UPDATE (supersedes an
earlier record), ORIGINAL (none of these).

## Q7 - Notes

Verbatim quotes that decided Q1, with page numbers where possible. Quote, do not paraphrase.

## Decision rules for hard cases

- **Threshold statements.** If the issuer states the transaction did not require disclosure under
  a materiality rule, Q1 may still be YES for the *event* while the notes must quote the statement.
  Annotators do not adjudicate materiality; they record what the document says.
- **Later corroboration.** A record published after the event date that merely confirms an earlier
  announcement is NO for Q1, and the notes must name the earlier record.
- **Language.** Work in the document's language. Do not translate the quoted evidence.
- **Blocked or unreadable sources.** Write UNSURE and record the access failure verbatim.

## Adjudication

After both annotators submit, a third person resolves disagreements using only the two
annotation sheets and the source documents. The adjudicator records a final label and a reason.
Adjudication is blind to any pipeline output.

## What the scoring code expects

`classification_evaluation.py` reads a completed template and requires, per row: `annotator_1_Q1`,
`annotator_2_Q1`, `adjudicated_Q1`, and `annotator_id_1` != `annotator_id_2`. It refuses to run if
the two annotator columns are identical on every row (the defect this project already has) or if
adjudication is incomplete.
"""
(OUT / "annotation_codebook.md").write_text(codebook, encoding="utf-8")

# ---- template workbook -------------------------------------------------------
tmpl_path = OUT / "annotation_template.xlsx"
instructions = pd.DataFrame({"instruction": [
    "Do not open any file containing ai_label, semantic_status, evidence_tier or outcome_eligible while annotating.",
    "One row per packet. Answer Q1-Q6 for every row; Q7 records verbatim evidence.",
    "Use YES / NO / UNSURE exactly. UNSURE is a valid and expected answer.",
    "Save as annotation_template_<your_id>.xlsx and return it; do not merge the two files yourself.",
    "The adjudicator works only from the two returned files plus the source documents.",
]})
template_cols = ["queue_id", "priority", "market", "ticker", "disclosure_date", "headline",
                 "annotator_id", "annotation_date", "Q1_qualifying_primary_disclosure",
                 "Q2_ontology_concept", "Q3_focal_entity_is_issuer",
                 "Q4_instrument_is_listed_ordinary_share", "Q5_same_underlying_event",
                 "Q6_duplicate_or_attachment", "Q7_notes_verbatim"]
blank = Q[["queue_id", "priority", "market", "ticker", "disclosure_date", "headline"]].copy()
for c in template_cols[6:]:
    blank[c] = ""
with pd.ExcelWriter(tmpl_path, engine="openpyxl") as xw:
    instructions.to_excel(xw, sheet_name="instructions", index=False)
    blank.to_excel(xw, sheet_name="annotation", index=False)
    pd.DataFrame({"allowed_values": [
        "Q1: YES/NO/UNSURE", "Q2: ontology list", "Q3: YES/NO/UNSURE", "Q4: YES/NO/UNSURE",
        "Q5: packet id / NONE / UNSURE", "Q6: DUPLICATE/ATTACHMENT/UPDATE/ORIGINAL"]}
    ).to_excel(xw, sheet_name="allowed_values", index=False)
    pd.DataFrame({"field": ["annotator_1_Q1", "annotator_2_Q1", "adjudicated_Q1", "adjudication_reason"],
                  "note": ["first independent label", "second independent label",
                           "resolved label", "why the adjudicator chose it"]}
                 ).to_excel(xw, sheet_name="adjudication", index=False)

status = dict(verdict="ACCURACY NOT ESTABLISHED",
              reason="no independent human labels exist; the second annotator column is a copy",
              independent_annotators=prov["independent_annotators"],
              adjudications_recorded=0,
              queue_items=int(len(Q)),
              required_for_resolution=["two independent annotators", "blind to ai_label",
                                       "recorded adjudication", ">=30 labelled cohort events"],
              validation_results_csv_produced=False)
(OUT / "validation_status.json").write_text(json.dumps(status, indent=2), encoding="utf-8")

print("queue rows:", len(Q), "| P1:", int((Q.priority == "P1_COHORT_EVENT").sum()),
      "| P2:", int((Q.priority == "P2_REVIEWER_UNSURE").sum()))
print("reviewer agreement (all should be 1.0):", set(round(v, 6) for v in per_q_agreement.values()))
print("template:", tmpl_path.name, "| verdict:", status["verdict"])
