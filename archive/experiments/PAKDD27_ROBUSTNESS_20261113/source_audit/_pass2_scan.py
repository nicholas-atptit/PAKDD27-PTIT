"""Pass 2: quantify usable text, extract document dates, run contradiction keyword scan."""
import json
import os
import re

import pandas as pd

REL = "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
OUT = "K:/PAKDD27_ROBUSTNESS_20261113/source_audit"

rows = json.load(open(os.path.join(OUT, "_raw_checks.json"), encoding="utf-8"))


def pdf_text_pages(fp):
    from pypdf import PdfReader
    rd = PdfReader(fp)
    return [(pg.extract_text() or "") for pg in rd.pages]


def html_text(fp):
    raw = open(fp, "rb").read().decode("utf-8", "replace")
    raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    t = re.sub(r"(?s)<[^>]+>", " ", raw)
    return re.sub(r"[ \t\r]+", " ", t)


# contradiction / non-qualification markers (EN + Thai + VN + ID)
PATTERNS = [
    (r"not\s+(?:be\s+)?required", "EN_NOT_REQUIRED"),
    (r"(?:does|did|shall)\s+not\s+(?:fall|constitute|qualify)", "EN_NOT_FALL"),
    (r"not\s+(?:fall|falls?)\s+under", "EN_NOT_FALL_UNDER"),
    (r"does\s+not\s+fall\s+under\s+the\s+disclosure", "EN_NOT_UNDER_DISCLOSURE_RULE"),
    (r"below\s+the\s+(?:disclosure\s+)?threshold", "EN_BELOW_THRESHOLD"),
    (r"no\s+(?:obligation|requirement)\s+to\s+(?:disclose|notify)", "EN_NO_OBLIGATION"),
    (r"not\s+(?:a\s+)?(?:material|qualifying)\s+", "EN_NOT_MATERIAL"),
    (r"ไม่\s*เข้าข่าย", "TH_NOT_QUALIFYING"),
    (r"ไม่\s*ต้อง\s*(?:เปิดเผย|รายงาน)", "TH_NOT_REQUIRED"),
    (r"không\s+thuộc\s+đối\s+tượng", "VN_NOT_SUBJECT"),
    (r"không\s+phải\s+công\s+bố", "VN_NOT_DISCLOSED"),
    (r"tidak\s+wajib\s+(?:dilaporkan|disampaikan)", "ID_NOT_REQUIRED"),
    (r"di\s+bawah\s+ambang", "ID_BELOW_THRESHOLD"),
    (r"no\s+material\s+impact", "EN_NO_MATERIAL_IMPACT"),
    (r"tidak\s+berdampak\s+material", "ID_NO_MATERIAL_IMPACT"),
    (r"not\s+a\s+connected\s+transaction", "EN_NOT_CONNECTED"),
]

rec = pd.read_csv(os.path.join(REL, "RECOVERED_DOCUMENT_REVIEW.csv"), encoding="utf-8-sig")
resid = pd.read_csv(os.path.join(REL, "SOURCE_MISSING_RESIDUAL.csv"), encoding="utf-8-sig")
lin = pd.read_csv(os.path.join(REL, "SOURCE_TO_EVENT_LINEAGE.csv"), encoding="utf-8-sig")

out = []
for r in rows:
    best = None
    for c in r["candidates"]:
        if not c.get("exists"):
            continue
        # prefer the lineage / prior-audit document
        if best is None or c["origin"] in ("LINEAGE", "PRIOR_AUDIT"):
            if best is None or best["origin"] not in ("LINEAGE", "PRIOR_AUDIT"):
                best = c
    if best is None:
        out.append({"event_id": r["event_id"], "ticker": r["ticker"], "artifact": "NONE"})
        continue
    fp = os.path.join(REL, best["path"])
    ext = best["path"].rsplit(".", 1)[-1].lower()
    if ext == "pdf":
        pages = pdf_text_pages(fp)
    else:
        pages = [html_text(fp)]
    full = "\n".join(pages)
    nonws = re.sub(r"\s+", "", full)
    hits = []
    for pat, tag in PATTERNS:
        for m in re.finditer(pat, full, re.I):
            s = max(0, m.start() - 260)
            e = min(len(full), m.end() + 260)
            hits.append({"tag": tag, "match": m.group(0),
                         "ctx": re.sub(r"\s+", " ", full[s:e]).strip()})
    # date extraction
    dates = re.findall(r"\b(\d{1,2})\s+(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{4})\b", full)
    dates_iso = re.findall(r"\b(20\d{2})-(\d{2})-(\d{2})\b", full)
    lr = lin[lin.event_id == r["event_id"]]
    out.append({
        "event_id": r["event_id"], "ticker": r["ticker"],
        "artifact": best["path"], "origin": best["origin"],
        "pages": len(pages), "chars_total": len(full.strip()), "chars_nonws": len(nonws),
        "usable": len(nonws) >= 400,
        "kw_hits": hits,
        "n_hits": len(hits),
        "dates_en": sorted({"%s %s %s" % d for d in dates})[:6],
        "dates_iso": sorted({"-".join(d) for d in dates_iso})[:6],
        "lineage_pub_date": (lr.source_publication_date.iloc[0] if len(lr) else None),
        "lineage_pages": (lr.pages.iloc[0] if len(lr) else None),
        "lineage_facts": (lr.facts.iloc[0] if len(lr) else None),
    })

with open(os.path.join(OUT, "_pass2.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1, default=str)

for x in out:
    if x.get("artifact") == "NONE":
        print("NO-ARTIFACT", x["event_id"], x["ticker"])
        continue
    print("%-30s %-6s nonws=%-7d usable=%-5s hits=%-2d pages=%s  dates=%s" %
          (x["event_id"], x["ticker"], x["chars_nonws"], x["usable"], x["n_hits"],
           x["pages"], x["dates_en"][:3]))
print()
for x in out:
    for h in x.get("kw_hits", []):
        print("[%s] %s %s :: %s" % (h["tag"], x["ticker"], x["event_id"], h["ctx"][:300]))
