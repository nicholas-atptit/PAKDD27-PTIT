"""Pass 3: registry headlines, headline-overlap recomputation, doc-date extraction (incl. US format),
page-render availability, and per-event historical labels."""
import json
import os
import re

import pandas as pd

REL = "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
OUT = "K:/PAKDD27_ROBUSTNESS_20261113/source_audit"

rows = json.load(open(os.path.join(OUT, "_raw_checks.json"), encoding="utf-8"))
reg = pd.read_csv(os.path.join(REL, "FINAL_EVENT_REGISTRY.csv"), encoding="utf-8-sig")
p2 = {x["event_id"]: x for x in json.load(open(os.path.join(OUT, "_pass2.json"), encoding="utf-8"))}
idx = pd.read_csv(os.path.join(REL, "evidence/DOCUMENT_PAGE_RENDER_INDEX.csv"), encoding="utf-8-sig")
proc = pd.read_csv(os.path.join(REL, "evidence/DOCUMENT_PROCESSING_INDEX.csv"), encoding="utf-8-sig")

MON = "January|February|March|April|May|June|July|August|September|October|November|December"
STOP = set("the a an of in on for to and or with by at from as is are was were be this that its".split())

res = []
for r in rows:
    eid = r["event_id"]
    rg = reg[reg.event_id == eid].iloc[0]
    head = str(rg.headline)
    p = p2.get(eid, {})
    toks = [t for t in re.findall(r"[A-Za-z0-9']+", head.lower()) if t not in STOP and len(t) > 2]
    ov = None
    dates = []
    pages_on_disk = None
    art = p.get("artifact")
    if art and art != "NONE":
        fp = os.path.join(REL, art)
        ext = art.rsplit(".", 1)[-1].lower()
        if ext == "pdf":
            from pypdf import PdfReader
            body = "\n".join((pg.extract_text() or "") for pg in PdfReader(fp).pages)
        else:
            raw = open(fp, "rb").read().decode("utf-8", "replace")
            raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
            body = re.sub(r"(?s)<[^>]+>", " ", raw)
        low = re.sub(r"\s+", " ", body).lower()
        found = [t for t in toks if t in low]
        ov = round(len(found) / len(toks), 3) if toks else None
        d1 = re.findall(r"\b(\d{1,2})\s+(%s),?\s+(\d{4})\b" % MON, body)
        d2 = re.findall(r"\b(%s)\s+(\d{1,2}),?\s+(\d{4})\b" % MON, body)
        dates = sorted({"%-d %s %s" % (int(a), b, c) for a, b, c in d1} |
                       {"%s %s %s" % (a, b, c) for a, b, c in d2})
        sha = art.split("/")[-1].rsplit(".", 1)[0]
        sub = idx[idx.document_id == sha]
        pr = proc[proc.document_id == sha]
        pages_on_disk = int(len(sub))
        res.append({
            "event_id": eid, "ticker": r["ticker"], "headline": head,
            "headline_overlap_recomputed": ov, "headline_tokens_not_found": [t for t in toks if t not in low],
            "audit_overlap": r["audit_headline_overlap"],
            "doc_dates": dates[:8],
            "event_date": r["event_date"],
            "render_pages_indexed": pages_on_disk,
            "render_pages_with_no_embedded_text": int((sub.embedded_text_usable == False).sum()) if len(sub) else None,
            "processing_text_chars": (int(pr.text_characters.iloc[0]) if len(pr) else None),
            "processing_pages_requiring_visual": (pr.pages_requiring_visual_review.iloc[0] if len(pr) else None),
        })
    else:
        res.append({"event_id": eid, "ticker": r["ticker"], "headline": head,
                    "headline_overlap_recomputed": None, "doc_dates": [], "event_date": r["event_date"]})

d = pd.DataFrame(res)
d.to_csv(os.path.join(OUT, "_pass3.csv"), index=False)
pd.set_option("display.width", 250)
pd.set_option("display.max_colwidth", 45)
print(d[["ticker", "event_date", "doc_dates", "headline_overlap_recomputed", "audit_overlap", "render_pages_indexed"]].to_string())
print()
for x in res:
    if x.get("headline_tokens_not_found"):
        print(x["ticker"], "| NOT FOUND:", x["headline_tokens_not_found"])
        print("   HEADLINE:", x["headline"][:200])
