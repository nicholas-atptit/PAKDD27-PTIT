"""Mechanical verification pass over the 34-event cohort.
Read-only on the frozen release. Writes intermediate JSON/CSV to the audit dir.
"""
import csv
import hashlib
import json
import os
import re
import sys

import pandas as pd

REL = "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
AUDIT = "K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/logs/event_audit_full.csv"
OUT = "K:/PAKDD27_ROBUSTNESS_20261113/source_audit"
os.makedirs(OUT, exist_ok=True)


def sha256_file(fp):
    h = hashlib.sha256()
    with open(fp, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def norm(p):
    return p.replace(chr(92), "/")


def pdf_text(fp):
    from pypdf import PdfReader
    try:
        rd = PdfReader(fp)
        pages = []
        for pg in rd.pages:
            try:
                pages.append(pg.extract_text() or "")
            except Exception:
                pages.append("")
        return "\n".join(pages), len(rd.pages)
    except Exception as e:
        return "", -1 if "encrypt" in str(e).lower() else -2


def html_text(fp):
    raw = open(fp, "rb").read().decode("utf-8", "replace")
    raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    txt = re.sub(r"(?s)<[^>]+>", " ", raw)
    txt = re.sub(r"&nbsp;?", " ", txt)
    txt = re.sub(r"&amp;", "&", txt)
    txt = re.sub(r"[ \t\r\f\v]+", " ", txt)
    txt = re.sub(r"\n\s*\n+", "\n", txt)
    return txt


def main():
    outs = pd.read_csv(os.path.join(REL, "FINAL_EVENT_LEVEL_OUTCOMES.csv"), encoding="utf-8-sig")
    coh = outs[outs.condition == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"].copy()
    reg = pd.read_csv(os.path.join(REL, "FINAL_EVENT_REGISTRY.csv"), encoding="utf-8-sig")
    lin = pd.read_csv(os.path.join(REL, "SOURCE_TO_EVENT_LINEAGE.csv"), encoding="utf-8-sig")
    aud = pd.read_csv(AUDIT, encoding="utf-8-sig")
    resid = pd.read_csv(os.path.join(REL, "SOURCE_MISSING_RESIDUAL.csv"), encoding="utf-8-sig")
    rec = pd.read_csv(os.path.join(REL, "RECOVERED_DOCUMENT_REVIEW.csv"), encoding="utf-8-sig")
    idn = pd.read_csv(os.path.join(REL, "inputs/PRIOR_DOCUMENT_EVIDENCE_INVENTORY.csv"), encoding="utf-8-sig")
    print("cohort", len(coh), "registry", len(reg), "lineage", len(lin), "audit", len(aud))
    print("inventory cols", list(idn.columns)[:25], len(idn))

    rows = []
    for _, ev in coh.iterrows():
        eid = ev.event_id
        r = reg[reg.event_id == eid].iloc[0]
        au = aud[aud.event_id == eid]
        au = au.iloc[0] if len(au) else None
        ln = lin[lin.event_id == eid]
        ln = ln.iloc[0] if len(ln) else None
        rs = resid[resid.event_id == eid]
        rs = rs.iloc[0] if len(rs) else None

        # ---- resolve candidate document ----
        cand = []
        if ln is not None and isinstance(ln.document_path, str):
            cand.append(("LINEAGE", norm(ln.document_path), ln.document_sha256))
        if au is not None and isinstance(au.document_path, str):
            cand.append(("PRIOR_AUDIT", norm(au.document_path), au.document_sha256_declared))
        for col, tag in (("source_hash", "REG_source_hash"), ("underlying_source_hashes", "REG_underlying_hashes")):
            v = r.get(col)
            if isinstance(v, str) and v.strip() and v.lower() != "nan":
                for h in re.split(r"[;,|\s]+", v.strip()):
                    if re.fullmatch(r"[0-9a-f]{64}", h):
                        for ext in ("pdf", "html", "txt"):
                            p = "evidence/documents/%s.%s" % (h, ext)
                            cand.append((tag, p, h))

        seen = set()
        uniq = []
        for src, p, h in cand:
            if (p, h) not in seen:
                seen.add((p, h))
                uniq.append((src, p, h))

        checks = []
        for src, p, h in uniq:
            fp = os.path.join(REL, p)
            c = {"origin": src, "path": p, "declared": h, "exists": os.path.exists(fp)}
            if c["exists"]:
                c["bytes"] = os.path.getsize(fp)
                c["actual"] = sha256_file(fp)
                c["match"] = (c["actual"] == h) if isinstance(h, str) else None
                stem = os.path.basename(fp).rsplit(".", 1)[0]
                c["filename_is_hash"] = (stem == c["actual"])
                ext = p.rsplit(".", 1)[-1].lower()
                if ext == "pdf":
                    t, npg = pdf_text(fp)
                    c["pages"] = npg
                    c["text_chars"] = len(t.strip())
                    c["text_head"] = t.strip()[:400]
                elif ext in ("html", "htm"):
                    t = html_text(fp)
                    c["pages"] = None
                    c["text_chars"] = len(t.strip())
                    c["text_head"] = t.strip()[:400]
                else:
                    t = open(fp, "r", encoding="utf-8", errors="replace").read()
                    c["text_chars"] = len(t.strip())
                    c["text_head"] = t.strip()[:400]
                c["txt_sidecar"] = os.path.join(REL, "evidence", "text", stem + ".txt")
                c["txt_exists"] = os.path.exists(c["txt_sidecar"])
                if c["txt_exists"]:
                    c["txt_bytes"] = os.path.getsize(c["txt_sidecar"])
            checks.append(c)

        rows.append({
            "event_id": eid,
            "market": r.market, "ticker": r.ticker,
            "event_date": r.event_date,
            "family": r.family, "corrected_family": r.corrected_family,
            "evidence_tier": r.evidence_tier,
            "underlying_event_validity": r.underlying_event_validity,
            "disclosure_role": r.disclosure_role,
            "focal_entity": r.focal_entity,
            "instrument": r.event_instrument,
            "realization_status": r.realization_status,
            "materiality_status": r.materiality_status,
            "outcome_eligible": r.outcome_eligible,
            "reason_code": r.reason_code,
            "strict_source_confirmed": r.strict_source_confirmed,
            "source_qualifying_record": r.source_qualifying_record,
            "canonical_event_id": r.canonical_event_id,
            "analysis_episode_id": r.analysis_episode_id,
            "packet_ids": r.packet_ids,
            "reference_price": ev.reference_price,
            "reference_date": ev.reference_date,
            "censor": ev.censor,
            "mrl_full": ev.mrl_full,
            "rec_obs": ev.rec_obs,
            "observation_count": (au.observation_count if au is not None else None),
            "boundary": ev.boundary,
            "boundary_event_id": ev.boundary_event_id,
            "audit_evidence_class": (au.evidence_class if au is not None else None),
            "audit_impact_class": (au.impact_class if au is not None else None),
            "audit_text_layer_chars": (au.text_layer_chars if au is not None else None),
            "audit_text_layer_usable": (au.text_layer_usable if au is not None else None),
            "audit_sha_match": (au.document_sha256_match if au is not None else None),
            "audit_lineage_facts": (au.lineage_facts if au is not None else None),
            "audit_headline_overlap": (au.headline_overlap_ratio if au is not None else None),
            "residual_blocker": (rs.acquisition_blocker if rs is not None else None),
            "residual_status": (rs.e4_casework_status if rs is not None else None),
            "residual_missing": (rs.precise_missing_fact if rs is not None else None),
            "residual_attempt": (rs.prior_attempt_receipt if rs is not None else None),
            "candidates": checks,
        })

    with open(os.path.join(OUT, "_raw_checks.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=1, default=str)
    print("wrote", os.path.join(OUT, "_raw_checks.json"), len(rows))
    for x in rows:
        ok = [c for c in x["candidates"] if c.get("exists")]
        print(x["event_id"], x["ticker"], "cands", len(x["candidates"]), "existing", len(ok),
              [(c["text_chars"], c.get("match")) for c in ok])


if __name__ == "__main__":
    main()
