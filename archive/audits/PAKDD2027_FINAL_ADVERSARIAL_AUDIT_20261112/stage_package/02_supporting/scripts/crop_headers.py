"""Header-crop driver for the ambiguous Vietnamese decision headers.

Uses the raw article text layer as the authoritative source where available, and
produces binarised crops for manual verification of handwritten numbers.
"""
from pathlib import Path

from PIL import Image, ImageOps
import pypdfium2 as pdfium

REL = Path(r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z\evidence\documents")
OUT = Path(r"K:\VSEF NEW PAPER\PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112\renders_xs")

JOBS = [
    ("HAG", "6759c1ce8ca26591004d74b7eb08a6071cdbc99f4876d3cd81078cc0e8f9f4f9.pdf", 1,
     (0.04, 0.050, 0.62, 0.085), "HAG_p2_dateline_bin.png"),
    ("HAG", "6759c1ce8ca26591004d74b7eb08a6071cdbc99f4876d3cd81078cc0e8f9f4f9.pdf", 1,
     (0.04, 0.070, 0.62, 0.105), "HAG_p2_sz_bin.png"),
    ("KBANK102", "708cd19e3b830210f58059c5b510b7a575cd94049c031bba773fb0bd1a47d1d7.pdf", 1,
     (0.0, 0.0, 1.0, 0.55), "KBANK102_p2_top.png"),
]


def run():
    for tag, fname, idx, box, outname in JOBS:
        src = REL / fname
        d = pdfium.PdfDocument(str(src))
        im = d[idx].render(scale=800 / 72).to_pil().convert("L")
        w, h = im.size
        x0, y0, x1, y1 = box
        c = im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))
        c = ImageOps.autocontrast(c)
        c = c.point(lambda p: 0 if p < 150 else 255)
        c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
        p = OUT / outname
        c.save(p)
        print(f"{tag}: {p.name} page_size={im.size} crop={c.size} pages={len(d)}")
        d.close()


if __name__ == "__main__":
    run()
