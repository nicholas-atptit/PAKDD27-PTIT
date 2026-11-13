"""Render every page of the ten image-only cohort documents to PNG for direct reading.

Read-only on the release. Writes only into PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/renders.
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

import pypdfium2 as pdfium

AUDIT = Path(r"K:\VSEF NEW PAPER\PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112")
P1 = Path(r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112")
REL = Path(r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
SRC = AUDIT / "outputs" / "unread_10_manifest.csv"

TEN = [
    ("CII", "P2A32VN-dedcd74a9000afbb05573dc8", "HA-0050"),
    ("TPIPL", "V9EVT-90d9a1f3e0fffeb4ab532096", "HA-0204"),
    ("TPIPL", "V9EVT-770f8f78b970ccbd1b6f6fb6", "HA-0190"),
    ("HAG", "P2A32VN-c7fff9a64ecd0c7458bfac5c", "HA-0004"),
    ("KBANK", "V9EVT-5ba2b7d57995be18d7a2e037", "HA-0102"),
    ("KBANK", "V9EVT-68f8e0b4d3b15a27615b699b", "HA-0214"),
    ("TPIPL", "V9EVT-a03ba2e4a20f294ba32aa4e8", "HA-0010"),
    ("KBC", "P2A32VN-6d8a9894f16cb4cf8d7ff665", "HA-0015"),
    ("TPIPL", "V9EVT-5928ab7bdb9fd4c1aa8cfada", "HA-0044"),
    ("DHG", "P2A32VN-e9ef6e19e3ceb8021385f011", "HA-0276"),
]

DPI = 190


def load_audit_rows():
    rows = list(csv.DictReader(open(P1 / "logs" / "event_audit_full.csv", encoding="utf-8-sig")))
    return {r["event_id"]: r for r in rows}


def main():
    rows = load_audit_rows()
    out = AUDIT / "renders"
    out.mkdir(parents=True, exist_ok=True)
    manifest = []
    for ticker, eid, packet in TEN:
        r = rows[eid]
        d = Path(r["document_path"])
        doc = d if d.is_absolute() else (REL / d)
        if not doc.exists():
            print(f"MISSING {ticker} {eid} {doc}")
            continue
        h = hashlib.sha256(doc.read_bytes()).hexdigest()
        tag = f"{ticker}_{packet}_{eid.split('-')[0]}"
        pdf = pdfium.PdfDocument(str(doc))
        n = len(pdf)
        rec = {
            "ticker": ticker,
            "event_id": eid,
            "packet": packet,
            "document_path": str(doc),
            "document_sha256_recomputed": h,
            "document_sha256_declared": r["document_sha256_declared"],
            "sha_match": h == r["document_sha256_declared"],
            "n_pages": n,
            "registry_pages_claimed": r["lineage_pages"],
            "rendered": [],
        }
        for i in range(n):
            page = pdf[i]
            pil = page.render(scale=DPI / 72).to_pil()
            p = out / f"{tag}_p{i+1:02d}.png"
            pil.save(p, optimize=True)
            rec["rendered"].append(str(p))
        pdf.close()
        manifest.append(rec)
        print(f"{ticker:6s} {packet} {eid[:14]} pages={n} sha_ok={rec['sha_match']}")
    with open(SRC, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["ticker", "event_id", "packet", "document_path",
                                          "document_sha256_recomputed", "document_sha256_declared",
                                          "sha_match", "n_pages", "registry_pages_claimed",
                                          "rendered"])
        w.writeheader()
        for m in manifest:
            m2 = dict(m)
            m2["rendered"] = ";".join(m["rendered"])
            w.writerow(m2)
    print(f"\nrendered {sum(len(m['rendered']) for m in manifest)} pages -> {out}")


if __name__ == "__main__":
    main()
