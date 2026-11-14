"""Crop a normalised region of a rendered PDF page and save an enhanced PNG.

Binarise + upscale so handwritten/typewritten digits are legible for manual reading.
"""
import sys
from pathlib import Path

import pypdfium2 as pdfium
from PIL import Image, ImageOps

def crop(src, page_idx, box, out, scale=800):
    d = pdfium.PdfDocument(src)
    im = d[page_idx].render(scale=scale / 72).to_pil().convert("L")
    w, h = im.size
    x0, y0, x1, y1 = box
    c = im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))
    c = ImageOps.autocontrast(c)
    c = c.point(lambda p: 0 if p < 150 else 255)
    c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
    c.save(out)
    print(f"{out}  src_size={im.size}  crop={c.size}")


if __name__ == "__main__":
    src, idx, x0, y0, x1, y1, out = sys.argv[1:8]
    crop(src, int(idx), (float(x0), float(y0), float(x1), float(y1)), out)
