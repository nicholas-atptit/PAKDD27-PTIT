"""R4 - Independent-label validation.

Outcome: NOT ESTABLISHED. This script establishes *why* with evidence, then produces
(a) a descriptive label-reconciliation diagnostic that is explicitly not an accuracy
estimate, and (b) a human annotation queue for genuine independent labelling.
"""

# --------------------------------------------------------------------------- #
# Containerisation shim. Added by scripts/port_experiments.py.
# The experiment logic below is byte-identical to the executed original; only the
# absolute Windows path literals are resolved through the environment so the same
# script runs from an authorised read-only mount inside the container.
# --------------------------------------------------------------------------- #
import os as _os
from pathlib import Path as _Path

REPO = _Path(_os.environ.get("VDQ_REPOSITORY") or r"K:/VSEF NEW PAPER")
RELEASE = _Path(_os.environ.get("VDQ_RELEASE") or REPO / "paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
RWORK = _Path(_os.environ.get("VDQ_ROBUSTNESS_WORK") or r"K:/PAKDD27_ROBUSTNESS_20261113")
FINAL_WORK = _Path(_os.environ.get("VDQ_FINAL_WORK") or RWORK)
AUDIT_LEDGER = _Path(_os.environ.get("VDQ_AUDIT_LEDGER") or REPO / "PAKDD2027_AUDIT_20261112/logs/event_audit_full.csv")
RELEASE_SCRIPTS = RELEASE / "scripts"
# --------------------------------------------------------------------------- #
import sys
sys.path.insert(0, str(RWORK / "scripts"))
import hashlib
import json

import numpy as np
import pandas as pd
import rb_core as rc

OUT = rc.WORK / "robustness"
OUT.mkdir(parents=True, exist_ok=True)
SRC = rc.ROOT / "inputs/HUMAN_AI_LABEL_COMPARISON.csv"

c = pd.read_csv(SRC, dtype=str, keep_default_na=False)
Q = ["Q1_qualifies_primary_shock_YES_NO_UNSURE", "Q2_ontology_concept",
     "Q3_issuer_is_focal_entity_YES_NO_UNSURE", "Q4_instrument_is_listed_share_YES_NO_UNSURE",
     "Q5_same_underlying_event_as_packet_id", "Q6_notes"]

prov = {"source": str(SRC), "sha256": hashlib.sha256(SRC.read_bytes()).hexdigest(), "rows": len(c),
        "q_columns_identical_between_reviewers": {}, "adjudicator_fields_nonempty": {},
        "set_composition": c.set.value_counts().to_dict()}
for k in Q:
    prov["q_columns_identical_between_reviewers"][k] = float((c["reviewer1_" + k] == c["reviewer2_" + k]).mean())
for k in ("adjudicator_final_label", "adjudicator_notes"):
    prov["adjudicator_fields_nonempty"][k] = int((c[k].str.strip() != "").sum())
prov["reviewer2_is_byte_identical_copy"] = all(v == 1.0 for v in prov["q_columns_identical_between_reviewers"].values())
prov["independent_second_annotator_exists"] = not prov["reviewer2_is_byte_identical_copy"]

# cohort-side human label field
co = rc.load_cohort()
f = co[co.condition == rc.FINAL]
prov["cohort_human_label_distribution"] = f.human_label.value_counts(dropna=False).to_dict()
prov["cohort_adjudicator_nonempty"] = int((f.human_adjudicator_final_label.fillna("").str.strip() != "").sum())
rc.dump_json(prov, OUT / "independent_label_provenance.json")

# ---------------------------------------------------------------- descriptive reconciliation
POS = {"CONFIRMED_VALID", "ADDED_IN_B6:QUALIFYING", "ADDED_IN_B6:QUALIFYING_RIGHTS", "CONFIRMED_VALID "}
NEG = {"CONFIRMED_INVALID", "DUPLICATE_OR_UPDATE", "WRONG_EVENT_FAMILY"}


def pipe_class(v):
    v = str(v).strip()
    if v in POS or v.startswith("P=Y"):
        return "POSITIVE"
    if v in NEG:
        return "NEGATIVE"
    return "UNKNOWN"


c["pipeline_class"] = c.ai_label.map(pipe_class)
c["human_class"] = c.reviewer1_Q1_qualifies_primary_shock_YES_NO_UNSURE.map(
    {"YES": "POSITIVE", "NO": "NEGATIVE", "UNSURE": "UNKNOWN"}).fillna("UNKNOWN")


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    d = 1 + z * z / n
    ctr = (p + z * z / (2 * n)) / d
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, ctr - half), min(1.0, ctr + half))


dec = c[(c.pipeline_class != "UNKNOWN") & (c.human_class != "UNKNOWN")]
tp = int(((dec.pipeline_class == "POSITIVE") & (dec.human_class == "POSITIVE")).sum())
fp = int(((dec.pipeline_class == "POSITIVE") & (dec.human_class == "NEGATIVE")).sum())
fn = int(((dec.pipeline_class == "NEGATIVE") & (dec.human_class == "POSITIVE")).sum())
tn = int(((dec.pipeline_class == "NEGATIVE") & (dec.human_class == "NEGATIVE")).sum())
prec = tp / (tp + fp) if (tp + fp) else np.nan
rec = tp / (tp + fn) if (tp + fn) else np.nan
f1 = 2 * prec * rec / (prec + rec) if (prec and rec and not np.isnan(prec) and not np.isnan(rec)) else np.nan
diag = dict(
    scope="DESCRIPTIVE_LABEL_RECONCILIATION_NOT_AN_ACCURACY_ESTIMATE",
    decisive_records=len(dec), excluded_unknown=int(len(c) - len(dec)),
    tp=tp, fp=fp, fn=fn, tn=tn,
    precision=prec, precision_ci=wilson(tp, tp + fp),
    recall=rec, recall_ci=wilson(tp, tp + fn),
    f1=f1,
    raw_agreement=float((dec.pipeline_class == dec.human_class).mean()) if len(dec) else np.nan,
    by_set={s: int((dec.set == s).sum()) for s in dec.set.unique()},
    limitations=[
        "Only ONE human annotator exists: reviewer2 columns are byte-identical copies of reviewer1 "
        "for all 294 records and all 6 questions, so inter-annotator agreement is undefined, not 1.0.",
        "No adjudication was ever performed: adjudicator_final_label and adjudicator_notes are empty for 294/294.",
        "Construct mismatch: reviewer Q1 asks 'qualifies as primary shock'; the pipeline label answers a "
        "broader eligibility question. Disagreement therefore confounds construct with error.",
        "The human set is a stratified convenience sample (176 held-out + 107 registry + 11 false-negative "
        "traces), not a probability sample of the disclosure population.",
    ])
rc.dump_json(diag, OUT / "independent_label_reconciliation.json")
pd.DataFrame([dict(confusion="pipeline x human", human_positive_yes=diag["tp"], human_negative_no=diag["tn"]),
              dict(confusion="", human_positive_yes=diag["fn"], human_negative_no=diag["fp"])]) \
    .to_csv(OUT / "independent_label_confusion.csv", index=False)

# ---------------------------------------------------------------- annotation queue
prices = rc.load_prices()
cof = co[co.condition == rc.FINAL].set_index("event_id")
aud_cols = ["event_id", "evidence_class", "impact_class", "document_path", "source_url", "lineage_facts"]
aud = pd.read_csv(str(AUDIT_LEDGER))
aud = aud[[c for c in aud_cols if c in aud.columns]].set_index("event_id")

queue = []
for r in rc.final_outcomes().itertuples():
    c0 = cof.loc[r.event_id]
    a = aud.loc[r.event_id] if r.event_id in aud.index else None
    queue.append(dict(
        queue_item=f"EVENT:{r.event_id}", priority="P1_COHORT_EVENT",
        market=r.market, ticker=r.ticker, event_date=str(c0.event_date),
        headline=str(c0.headline)[:400],
        registry_family=c0.family, evidence_class=(a.evidence_class if a is not None else ""),
        captured_document=(a.document_path if a is not None else ""),
        source_url=(a.source_url if a is not None else ""),
        q1_qualifies_primary_shock="", q2_ontology_concept="", q3_focal_entity_listed="",
        q4_listed_share_instrument="", q5_same_underlying_event="", q6_notes="",
        annotator_id="", annotation_date="", adjudicator_final="", adjudicator_notes=""))
for r in c[c.reviewer1_Q1_qualifies_primary_shock_YES_NO_UNSURE == "UNSURE"].itertuples():
    queue.append(dict(queue_item=f"PACKET:{r.packet_id}", priority="P2_REVIEWER_UNSURE",
                      market=r.market, ticker=r.ticker, event_date=str(r.date),
                      headline=str(r.official_title_verbatim)[:400], registry_family="",
                      evidence_class="", captured_document="", source_url="",
                      q1_qualifies_primary_shock="", q2_ontology_concept="", q3_focal_entity_listed="",
                      q4_listed_share_instrument="", q5_same_underlying_event="", q6_notes="",
                      annotator_id="", annotation_date="", adjudicator_final="", adjudicator_notes=""))
QDF = pd.DataFrame(queue)
rc.dump_csv(QDF, OUT / "human_annotation_queue.csv")

md = f"""# R4 - Independent-label validation

## Verdict: NOT ESTABLISHED

No genuinely independent human-labelled evaluation set exists in the project. The
apparent two-reviewer instrument is a single annotator.

## Provenance evidence

| Check | Result |
|---|---|
| Source file | `inputs/HUMAN_AI_LABEL_COMPARISON.csv` |
| SHA-256 | `{prov['sha256']}` |
| Rows | {prov['rows']} |
| reviewer2 == reviewer1, Q1-Q5 (categorical) | **{min(prov['q_columns_identical_between_reviewers'][k] for k in Q[:5])*100:.1f}% identical** |
| reviewer2 == reviewer1, Q6 (free-text notes) | **{prov['q_columns_identical_between_reviewers']['Q6_notes']*100:.1f}% identical** |
| `adjudicator_final_label` non-empty | {prov['adjudicator_fields_nonempty']['adjudicator_final_label']}/294 |
| `adjudicator_notes` non-empty | {prov['adjudicator_fields_nonempty']['adjudicator_notes']}/294 |
| Cohort `human_adjudicator_final_label` non-empty | {prov['cohort_adjudicator_nonempty']}/359 |

The free-text notes are reproduced character for character, including the block-reason
prefixes. Two people cannot produce 294 identical free-text notes. Reviewer 2 is a copy
of reviewer 1, so inter-annotator agreement is **undefined**; the value 1.0 that this file
would yield is an artefact of duplication and must not be reported as agreement.

No adjudication was performed, so there is no resolved reference label to measure against.

## Descriptive reconciliation (explicitly NOT an accuracy estimate)

| | human YES | human NO |
|---|---:|---:|
| pipeline POSITIVE | {tp} | {fp} |
| pipeline NEGATIVE | {fn} | {tn} |

Precision {prec if prec is None or np.isnan(prec) else f'{prec:.3f}'}
[{diag['precision_ci'][0]:.3f}, {diag['precision_ci'][1]:.3f}],
recall {rec if np.isnan(rec) else f'{rec:.3f}'}
[{diag['recall_ci'][0]:.3f}, {diag['recall_ci'][1]:.3f}],
F1 {f1 if np.isnan(f1) else f'{f1:.3f}'}, raw agreement {diag['raw_agreement']:.3f},
decisive records {len(dec)} of {len(c)}.

These numbers describe how one reviewer's primary-shock judgement lines up with the pipeline
label on a convenience sample. They do **not** measure classifier accuracy: the constructs
differ (Q1 asks whether the record qualifies as a primary shock, not whether it belongs in
the candidate frame), there is no adjudication, and the sample is stratified rather than
random. The manuscript must not cite them as accuracy, precision or recall of the pipeline.

## What is required to establish it

`human_annotation_queue.csv` contains {len(QDF)} items for genuine double annotation:
{int((QDF.priority=='P1_COHORT_EVENT').sum())} cohort events (all 34, priority P1) and
{int((QDF.priority=='P2_REVIEWER_UNSURE').sum())} packets the existing reviewer marked UNSURE (P2).
Each item needs two annotators working independently from the captured document, a recorded
adjudication, and pre-registered decision rules. Only then can precision, recall, F1 and
Cohen's kappa be computed.
"""
(OUT / "independent_label_validation.md").write_text(md, encoding="utf-8")

print(json.dumps({k: v for k, v in diag.items() if k != "limitations"}, indent=2))
print("queue rows:", len(QDF))
print("reviewer2 identical:", prov["reviewer2_is_byte_identical_copy"])
