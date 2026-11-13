"""Human-adjudication packet (blinded), unresolved queue, and final detection metrics with source-reviewed labels."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

CO = Path(__file__).resolve().parents[1]
WS = CO.parent
OUT, PK = CO / "outputs", CO / "human_adjudication_packet"
sys.path.insert(0, str(WS))
from vdq import io, lexicon as lx, registry_qc as rq  # noqa: E402

SEED = 20261101
FAMILIES = ["BANKRUPTCY_OR_INSOLVENCY", "PAYMENT_DEFAULT", "FORMAL_TRADING_SUSPENSION", "PLANT_FIRE_OR_EXPLOSION", "FACTORY_OR_MINE_SHUTDOWN",
            "FORMAL_MERGER_OR_TAKEOVER", "REGULATORY_SANCTION_OR_PENALTY", "MATERIAL_LITIGATION_JUDGMENT", "MAJOR_ASSET_SALE_OR_ACQUISITION",
            "RIGHTS_OFFERING", "CAPITAL_REDUCTION", "CREDIT_RATING_ACTION", "MATERIAL_CYBER_BREACH", "MAJOR_CONTRACT_GAIN_OR_TERMINATION",
            "NONE_ROUTINE_OR_NOT_QUALIFYING"]


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return "NOT_ESTIMABLE"
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return f"[{max(0, c - h):.3f}, {min(1, c + h):.3f}]"


def main():
    ev = pd.read_csv(OUT / "SOURCE_EVIDENCE_INDEX.csv", dtype=str, keep_default_na=False)
    fn = pd.read_csv(OUT / "FALSE_NEGATIVE_LEDGER.csv", dtype=str, keep_default_na=False)
    pop = io.population().set_index("event_id_v9")
    rng = np.random.default_rng(SEED)

    # ---- packet rows: registry 107, held-out 176, and first disclosures of omitted events found by FN tracing
    rows = []
    for x in ev.itertuples():
        if x.set == "REGISTRY_107":
            pr = "P1_REQUIRED" if x.evidence_tier in ("T3_AI_JUDGMENT_CONTEXT_NEEDED", "T4_INSUFFICIENT_SOURCE") else (
                "P2_CONFIRM" if x.evidence_tier == "T2_SOURCE_TEXT_PLUS_ONTOLOGY" else ("P3_SPOT_CHECK" if rng.random() < 0.25 else "P4_OPTIONAL"))
        else:
            pr = "P1_REQUIRED"  # every held-out record must be labelled for unbiased precision/recall
        rows.append({"set": x.set, "record_id": x.record_id, "market": x.market, "ticker": x.ticker, "date": x.event_date,
                     "official_title_verbatim": x.official_title, "source_excerpt": (x.raw_summary or x.raw_attachments)[:400],
                     "source_location": x.raw_url or x.raw_source_file or "sealed Bursa headline only (raw record unavailable)", "priority": pr,
                     "ai_label": x.ai_judgment, "ai_family": x.ai_corrected_family, "evidence_tier": x.evidence_tier, "evidence_basis": x.evidence_basis})
    for x in fn[fn.added_to_B6_as_event_id != ""].drop_duplicates("added_to_B6_as_event_id").itertuples():
        r0 = pop.loc[x.added_to_B6_as_event_id]
        rows.append({"set": "FN_TRACED_FIRST_DISCLOSURE", "record_id": x.added_to_B6_as_event_id, "market": r0.market, "ticker": r0.ticker,
                     "date": r0.event_date, "official_title_verbatim": r0.headline_or_description, "source_excerpt": "",
                     "source_location": r0.source, "priority": "P1_REQUIRED", "ai_label": "ADDED_IN_B6:" + x.determination,
                     "ai_family": x.corrected_family, "evidence_tier": "T2_SOURCE_TEXT_PLUS_ONTOLOGY", "evidence_basis": x.rationale})
    allr = pd.DataFrame(rows)
    allr = allr.sample(frac=1, random_state=SEED).reset_index(drop=True)
    allr.insert(0, "packet_id", [f"HA-{i:04d}" for i in range(len(allr))])
    blind = allr[["packet_id", "market", "ticker", "date", "official_title_verbatim", "source_excerpt", "source_location", "priority"]].copy()
    for rv in ("reviewer1", "reviewer2"):
        for q in ("Q1_qualifies_primary_shock_YES_NO_UNSURE", "Q2_ontology_concept", "Q3_issuer_is_focal_entity_YES_NO_UNSURE",
                  "Q4_instrument_is_listed_share_YES_NO_UNSURE", "Q5_same_underlying_event_as_packet_id", "Q6_notes"):
            blind[f"{rv}_{q}"] = ""
    blind["adjudicator_final_label"] = ""
    blind["adjudicator_notes"] = ""
    PK.mkdir(exist_ok=True)
    blind.to_csv(PK / "HUMAN_ADJUDICATION_PACKET_BLINDED.csv", index=False, encoding="utf-8-sig")
    allr.to_csv(PK / "HUMAN_ADJUDICATION_KEY_SEALED_DO_NOT_SHARE_WITH_REVIEWERS.csv", index=False, encoding="utf-8-sig")
    try:
        from openpyxl import Workbook
        from openpyxl.worksheet.datavalidation import DataValidation
        wb = Workbook(); ws = wb.active; ws.title = "packet"
        ws.append(list(blind.columns))
        for r in blind.itertuples(index=False):
            ws.append(list(r))
        yn = DataValidation(type="list", formula1='"YES,NO,UNSURE"', allow_blank=True)
        fam = wb.create_sheet("families")
        for f in FAMILIES:
            fam.append([f])
        fv = DataValidation(type="list", formula1=f"=families!$A$1:$A${len(FAMILIES)}", allow_blank=True)
        ws.add_data_validation(yn); ws.add_data_validation(fv)
        cols = {c: i + 1 for i, c in enumerate(blind.columns)}
        from openpyxl.utils import get_column_letter as L
        for c, i in cols.items():
            rng_ = f"{L(i)}2:{L(i)}{len(blind) + 1}"
            if c.endswith("YES_NO_UNSURE"):
                yn.add(rng_)
            if c.endswith("Q2_ontology_concept"):
                fv.add(rng_)
        wb.save(PK / "HUMAN_ADJUDICATION_PACKET_BLINDED.xlsx")
    except ImportError:
        pass
    print("packet rows", len(blind), blind.priority.value_counts().to_dict(), allr.set.value_counts().to_dict())

    # ---- unresolved queue
    q = allr[allr.priority == "P1_REQUIRED"].copy()
    q["reason_human_required"] = np.where(q.set == "HELDOUT_176", "Held-out sample: required for unbiased human precision/recall",
                                          np.where(q.set == "FN_TRACED_FIRST_DISCLOSURE", "Event added in B6 on AI source-text judgment",
                                                   q.evidence_basis))
    disc = []
    for tic, rx, why in [("SCCC", r"Tender Offer for the Securities of Siam City Cement|Intention to Make a Tender Offer of Siam City Cement", "Tender offer FOR the issuer's own securities, discovered while tracing H088; not in the probability sample"),
                         ("ADVANC", r"revocation of the NBTC announcement", "Separate Supreme Administrative Court ruling discovered while tracing H024"),
                         ("REE", r"xử phạt", "Other administrative penalties discovered while tracing H169"),
                         ("NVL", r"275/23|280/23|Bản án phúc thẩm", "Other court/arbitration decisions discovered while tracing H148"),
                         ("WSKT", r"PKPU", "Further PKPU proceedings and reports (no permitted price series)")]:
        p_ = io.population()
        g = p_[(p_.ticker == tic) & p_.headline_or_description.str.contains(rx, regex=True) & ~p_.event_id_v9.isin(allr.record_id)]
        for r in g.itertuples():
            disc.append({"packet_id": "", "set": "UNSAMPLED_CANDIDATE_DISCOVERED_DURING_FN_TRACING", "record_id": r.event_id_v9, "market": r.market,
                         "ticker": r.ticker, "date": r.event_date, "official_title_verbatim": r.headline_or_description, "priority": "P1_REQUIRED",
                         "reason_human_required": why + " (not added to any cohort; outside the probability sample)"})
    queue = pd.concat([q, pd.DataFrame(disc)], ignore_index=True)
    queue.to_csv(OUT / "UNRESOLVED_ADJUDICATION_QUEUE.csv", index=False, encoding="utf-8-sig")
    print("queue", len(queue), queue.set.value_counts().to_dict())

    # ---- final detection metrics with source-reviewed held-out labels
    base = pd.read_csv(OUT / "QC_DETECTION_EFFECTIVENESS.csv")
    ho = pd.read_csv(OUT / "DISCLOSURE_CLASSIFICATION_EVALUATION.csv", dtype=str, keep_default_na=False)
    det = fn.set_index("eval_id").determination.to_dict()
    def rev(e, p):
        d = det.get(e)
        if d is None:
            return p
        return {"NOT_SUFFICIENT_GENERIC_CATEGORY_LABEL": "N", "REQUIRES_HUMAN_REVIEW": "U"}.get(d, "Y")
    ho["P_source_reviewed"] = [rev(e, p) for e, p in zip(ho.eval_id, ho.P_primary_under_ontology)]
    py, pu = ho.P_source_reviewed.eq("Y"), ho.P_source_reviewed.eq("U")
    conc = ho.det_any_concept.eq("True") & ho.det_routine_type.eq("")
    tp, fp, fn_, tn = int((conc & py).sum()), int((conc & ~py & ~pu).sum()), int((~conc & py).sum()), int((~conc & ~py & ~pu).sum())
    extra = pd.DataFrame([{"gate": "QC3 concept screen as missed-primary flag (source-reviewed labels)", "evaluation_set": "HELDOUT_176_STRATIFIED_REJECTED_DISCLOSURES",
                           "records_evaluated": len(ho), "abstained_or_review": int(pu.sum()), "detected": tp + fp, "TP": tp, "FP": fp, "FN": fn_, "TN": tn,
                           "precision": tp / (tp + fp), "precision_ci95": wilson(tp, tp + fp), "recall": tp / (tp + fn_), "recall_ci95": wilson(tp, tp + fn_),
                           "evidence_standard": "AI labels revised after source review of the 14 Y cases (H075->N generic label; H109->U)",
                           "note": "Original pipeline rejected all 176; 12 source-reviewed qualifying disclosures were rejected (1 is an update of a registered event)"}])
    tiers = ev.groupby(["set", "evidence_tier"]).size().unstack(fill_value=0)
    out = pd.concat([base, extra], ignore_index=True)
    out["result_status"] = np.where(out.gate.str.startswith(("QC7", "QC8")), "CONFIRMED_BY_INDEPENDENT_OFFICIAL_OR_MARKETWIDE_EVIDENCE",
                                    np.where(out.evaluation_set.str.startswith("REGISTRY"), "PROVISIONAL_AI_LABELS_IN_SAMPLE", "PROVISIONAL_AI_LABELS_HELD_OUT"))
    out.to_csv(OUT / "QC_DETECTION_EFFECTIVENESS_FINAL.csv", index=False)
    tiers.to_csv(OUT / "EVIDENCE_TIER_COMPOSITION.csv")
    print(tiers.to_string()); print(extra[["TP", "FP", "FN", "TN", "precision", "recall"]].to_string(index=False))


if __name__ == "__main__":
    main()
