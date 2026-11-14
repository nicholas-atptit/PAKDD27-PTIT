"""Dump readable text of each cohort artifact + document-processing metadata."""
import json
import os
import re

import pandas as pd

REL = "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
OUT = "K:/PAKDD27_ROBUSTNESS_20261113/source_audit"
TXT = os.path.join(OUT, "texts")
os.makedirs(TXT, exist_ok=True)

rows = json.load(open(os.path.join(OUT, "_raw_checks.json"), encoding="utf-8"))


def pdf_text(fp):
    from pypdf import PdfReader
    rd = PdfReader(fp)
    out = []
    for i, pg in enumerate(rd.pages, 1):
        try:
            out.append("\n----- page %d -----\n" % i + (pg.extract_text() or ""))
        except Exception as e:
            out.append("\n----- page %d (extract failed: %s) -----\n" % (i, e))
    return "\n".join(out), len(rd.pages)


def html_text(fp):
    raw = open(fp, "rb").read().decode("utf-8", "replace")
    raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    t = re.sub(r"(?s)<[^>]+>", " ", raw)
    t = re.sub(r"&nbsp;?", " ", t)
    t = re.sub(r"[ \t]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n", t)


manifest = []
for r in rows:
    for c in r["candidates"]:
        if not c.get("exists"):
            continue
        fp = os.path.join(REL, c["path"])
        ext = c["path"].rsplit(".", 1)[-1].lower()
        if ext == "pdf":
            body, npg = pdf_text(fp)
        elif ext in ("html", "htm"):
            body, npg = html_text(fp), None
        else:
            body, npg = open(fp, encoding="utf-8", errors="replace").read(), None
        name = "%s__%s.txt" % (r["ticker"].replace("/", "_"), c["path"].split("/")[-1][:16])
        open(os.path.join(TXT, name), "w", encoding="utf-8").write(
            "EVENT %s | TICKER %s | ORIGIN %s | PATH %s | DECLARED %s\n"
            "ACTUAL %s | MATCH %s | BYTES %s | PAGES %s | TEXT_CHARS %d\n%s\n"
            % (r["event_id"], r["ticker"], c["origin"], c["path"], c["declared"],
               c.get("actual"), c.get("match"), c.get("bytes"), npg, len(body.strip()), body))
        manifest.append({"event_id": r["event_id"], "ticker": r["ticker"], "file": name,
                         "path": c["path"], "chars": len(body.strip()), "pages": npg})
pd.DataFrame(manifest).to_csv(os.path.join(OUT, "_text_manifest.csv"), index=False)
print(pd.DataFrame(manifest).to_string())

# processing index / render index for the image-only ones
for fn in ("DOCUMENT_PROCESSING_INDEX.csv", "DOCUMENT_PAGE_RENDER_INDEX.csv", "ACTIVE_DOCUMENT_MANIFEST.csv"):
    p = os.path.join(REL, "evidence", fn)
    d = pd.read_csv(p, encoding="utf-8-sig")
    print("\n==", fn, len(d), list(d.columns))
    print(d.head(3).to_string()[:1200])
