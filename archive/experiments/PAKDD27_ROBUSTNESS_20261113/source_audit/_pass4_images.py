"""Pass 4: verify render-index paths; extract embedded page images from image-only PDFs so the
scanned pages can be read visually; report txt sidecar status."""
import json
import os
import re

import pandas as pd

REL = "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
OUT = "K:/PAKDD27_ROBUSTNESS_20261113/source_audit"
IMG = os.path.join(OUT, "_page_images")
os.makedirs(IMG, exist_ok=True)

idx = pd.read_csv(os.path.join(REL, "evidence/DOCUMENT_PAGE_RENDER_INDEX.csv"), encoding="utf-8-sig")
missing = [p for p in idx.page_image if not os.path.exists(os.path.join(REL, str(p).replace(chr(92), "/")))]
print("render index rows:", len(idx), "page images present on disk:", len(idx) - len(missing), "missing:", len(missing))
print("example missing:", missing[:2])

p2 = {x["event_id"]: x for x in json.load(open(os.path.join(OUT, "_pass2.json"), encoding="utf-8"))}
targets = [x for x in p2.values() if x.get("usable") is False]
print("\nimage-only / non-usable:", len(targets))

for t in targets:
    art = t["artifact"]
    sha = art.split("/")[-1].rsplit(".", 1)[0]
    txt = os.path.join(REL, "evidence", "text", sha + ".txt")
    print("%-6s %-16s sidecar=%s size=%s" % (t["ticker"], sha[:16], os.path.exists(txt),
                                             os.path.getsize(txt) if os.path.exists(txt) else "-"))

# extract embedded images
from pypdf import PdfReader
for t in targets:
    art = t["artifact"]
    sha = art.split("/")[-1].rsplit(".", 1)[0]
    fp = os.path.join(REL, art)
    rd = PdfReader(fp)
    got = 0
    for pi, pg in enumerate(rd.pages, 1):
        try:
            imgs = list(pg.images)
        except Exception as e:
            print("  image iter failed", sha[:8], pi, e)
            imgs = []
        for im in imgs:
            try:
                ext = os.path.splitext(im.name)[1] or ".png"
                outp = os.path.join(IMG, "%s_p%02d_%d%s" % (sha[:12], pi, got, ext))
                with open(outp, "wb") as f:
                    f.write(im.data)
                got += 1
            except Exception as e:
                print("  write failed", e)
    print("EXTRACT %-6s %s pages=%d images=%d" % (t["ticker"], sha[:12], len(rd.pages), got))

print(sorted(os.listdir(IMG))[:12])
print("n extracted files:", len(os.listdir(IMG)))
