"""Build source_artifacts_reaudit.xlsx: the 34-event evidence matrix plus the
ten verified image-only documents and their registry discrepancies.
"""
import csv
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

AUDIT = Path(r"K:\VSEF NEW PAPER\PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112")
P1 = Path(r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112")
OUT = AUDIT / "outputs" / "source_artifacts_reaudit.xlsx"

HDR = PatternFill("solid", fgColor="1F3864")
HDR_F = Font(color="FFFFFF", bold=True, size=9)
SMALL = Font(size=9)
GREEN = PatternFill("solid", fgColor="C6EFCE")
AMBER = PatternFill("solid", fgColor="FFEB9C")
RED = PatternFill("solid", fgColor="FFC7CE")

# Evidence class reassignment for the ten documents read in this audit
TEN = {
    "V9EVT-90d9a1f3e0fffeb4ab532096": ("TPIPL", "HA-0204", 1),
    "V9EVT-a03ba2e4a20f294ba32aa4e8": ("TPIPL", "HA-0010", 1),
    "V9EVT-5928ab7bdb9fd4c1aa8cfada": ("TPIPL", "HA-0044", 2),
    "V9EVT-770f8f78b970ccbd1b6f6fb6": ("TPIPL", "HA-0190", 2),
    "P2A32VN-dedcd74a9000afbb05573dc8": ("CII", "HA-0050", 12),
    "P2A32VN-c7fff9a64ecd0c7458bfac5c": ("HAG", "HA-0004", 4),
    "P2A32VN-6d8a9894f16cb4cf8d7ff665": ("KBC", "HA-0015", 6),
    "P2A32VN-e9ef6e19e3ceb8021385f011": ("DHG", "HA-0276", 5),
    "V9EVT-5ba2b7d57995be18d7a2e037": ("KBANK", "HA-0102", 2),
    "V9EVT-68f8e0b4d3b15a27615b699b": ("KBANK", "HA-0214", 1),
}
MISSING = {
    "P2A32VN-5379a84dc546a24c12677662", "P2A32VN-bb0ffbd67ddbf1349c31de17",
    "P2A32VN-ec576e7720abbb530c12c28a", "V9EVT-32d2d5a4f16fe977b69364a3",
    "V9EVT-de73de3e0186b47cd603b2c4", "V9EVT-e7e67abe63815e516bb9906e",
    "V9EVT-fbd93fa4885bf6c5e37fe5a8",
}


def sheet(wb, title, headers, rows, widths=None, freeze="A2"):
    ws = wb.create_sheet(title)
    ws.append(headers)
    for c in ws[1]:
        c.fill = HDR
        c.font = HDR_F
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for r in rows:
        ws.append(r)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = SMALL
            c.alignment = Alignment(wrap_text=True, vertical="top")
    for i, h in enumerate(headers, 1):
        ws.column_dimensions[get_column_letter(i)].width = (
            widths[i - 1] if widths and i - 1 < len(widths) else min(38, max(10, len(str(h)) + 2))
        )
    ws.freeze_panes = freeze
    return ws


def main():
    rows = list(csv.DictReader(open(P1 / "logs" / "event_audit_full.csv", encoding="utf-8-sig")))
    img = json.loads((AUDIT / "outputs" / "image_only_verification.json").read_text(encoding="utf-8"))
    by_ev = {d["event_id"]: d for d in img["documents"]}

    wb = Workbook()
    wb.remove(wb.active)

    # ---- Sheet 1: the 34-event evidence matrix ----
    hdr = ["event_id", "ticker", "market", "packet", "registry_event_date", "document_present",
           "sha256_match", "text_layer_usable", "evidence_class_final",
           "pages_read_this_audit", "identity_verification", "registry_discrepancies",
           "underlying_event_validity", "disclosure_role", "focal_entity", "instrument",
           "status", "registry_headline"]
    mrows = []
    for r in rows:
        ev = r["event_id"]
        if ev in TEN:
            cls = "SOURCE_RERENDERED_VERIFIED"
            pages = TEN[ev][2]
            ident = "VERIFIED — read page by page this audit"
        elif ev in MISSING:
            cls = "SOURCE_ARTIFACT_MISSING"
            pages = 0
            ident = "UNRESOLVED — no artifact to read"
        elif r["text_layer_usable"] == "True":
            cls = "SOURCE_SUPPORTED_READABLE" if r["evidence_tier"] else "RETAINED_COMPARABILITY"
            pages = 0
            ident = "TEXT_LAYER_READ_PRIOR_AUDIT"
        else:
            cls = "SOURCE_RERENDERED_VERIFIED_PRIOR"
            pages = 0
            ident = "RE-RENDERED_IN_PRIOR_AUDIT"
        d = by_ev.get(ev)
        disc = "; ".join(f'{c["class"]}: {c["registry_value"]} vs SOURCE {c["source_value"]}'
                         for c in d["contradictions"]) if d and d["contradictions"] else ""
        status = ("VERIFIED" if ev in TEN else
                  "UNRESOLVED" if ev in MISSING else "VERIFIED_PRIOR")
        mrows.append([ev, r["ticker"], r["market"], r["packet_ids"],
                      r["registry_event_date"], "yes" if r["document_path"] else "no",
                      r["document_sha256_match"], r["text_layer_usable"], cls,
                      pages, ident, disc, r["underlying_event_validity"],
                      r["disclosure_role"], r["focal_entity"], r["instrument"],
                      status, r["registry_headline"]])
    ws = sheet(wb, "34_event_matrix", hdr, mrows,
               widths=[34, 8, 8, 12, 14, 10, 10, 10, 34, 12, 40, 60, 14, 18, 26, 26, 14, 70])
    for row in ws.iter_rows(min_row=2):
        s = row[16].value
        row[16].fill = GREEN if s.startswith("VERIFIED") else (RED if s == "UNRESOLVED" else AMBER)

    # ---- Sheet 2: the ten documents read in this audit ----
    hdr2 = ["ticker", "event_id", "packet", "pages", "document_ref", "document_date",
            "court/decision identity", "amounts seen in source", "registry_amount_matches",
            "date_matches_registry", "impact/realization statement", "identity",
            "contradictions", "registry_headline"]
    r2 = []
    for d in img["documents"]:
        reg = next((r for r in rows if r["event_id"] == d["event_id"]), {})
        ident = (d.get("court_case") or d.get("transaction") or d.get("subject")
                 or d.get("authority") or "")
        amt = d.get("amounts_seen") or d.get("offer_terms") or d.get("ownership") or ""
        r2.append([d["ticker"], d["event_id"], d["packet"], d["pages"],
                   d.get("document_ref", ""), d.get("document_date", ""), ident, amt,
                   d.get("registry_amount_matches", ""), d.get("date_matches_registry", ""),
                   d.get("impact_statement") or d.get("stage") or "", d["identity"],
                   len(d["contradictions"]), reg.get("registry_headline", "")])
    ws2 = sheet(wb, "image_only_10_read", hdr2, r2,
                widths=[8, 34, 10, 7, 22, 14, 60, 60, 22, 12, 50, 10, 10, 60])
    for row in ws2.iter_rows(min_row=2):
        row[12].fill = GREEN if row[12].value == 0 else AMBER

    # ---- Sheet 3: discrepancies ----
    hdr3 = ["ticker", "packet", "field", "registry_value", "source_value", "class",
            "materiality", "verification_method", "affects_reported_statistic"]
    r3 = []
    for d in img["documents"]:
        for c in d["contradictions"]:
            r3.append([d["ticker"], d["packet"], c["field"], c["registry_value"],
                       c["source_value"], c["class"], c["materiality"], c["verification"],
                       "NO — computed from price panel only"])
    sheet(wb, "registry_discrepancies", hdr3, r3,
          widths=[8, 10, 30, 55, 55, 40, 40, 60, 26])

    # ---- Sheet 4: false positives withdrawn ----
    hdr4 = ["document", "apparent_contradiction", "resolution", "consequence_if_accepted"]
    r4 = [
        ["CII HA-0050",
         "Source appeared to show 54.55% -> 59.54% against registry 54.53% -> 59.52%",
         "Section IV reports BOTH bases: CII alone 54,618,432 = 54.53% -> 59,618,432 = 59.52%; "
         "CII + related persons 54,637,632 = 54.55% -> 59,637,632 = 59.54%. Registry uses the "
         "CII-alone basis consistently. Arithmetic re-checked: 54.5313% and 59.5233%.",
         "A false finding against an accurate registry entry"],
        ["DHG HA-0276",
         "Low-resolution read gave decision '220' or '920' dated 05/04/2024 against registry "
         "2207/QD-XPHC dated 03/12/2024",
         "600 dpi binarised crop resolved it unambiguously as 2207/QD-XPHC dated 03/12/2024, "
         "exactly as the registry states.",
         "A fabricated identity contradiction caused by OCR, not by the document"],
    ]
    sheet(wb, "false_positives_withdrawn", hdr4, r4, widths=[18, 55, 75, 45])

    # ---- Sheet 5: summary ----
    hdr5 = ["metric", "value", "note"]
    r5 = [
        ["Documents read this audit", 10, "all ten previously-unread image-only artifacts"],
        ["Pages read", 36, "every page of every available source"],
        ["SHA-256 verified before reading", "10/10", "bytes read are the bytes shipped"],
        ["Event identities established", "10/10", "against the document text, not metadata"],
        ["Identities contradicted", 0, ""],
        ["Registry discrepancies found", 4, "all in descriptive annotation fields"],
        ["Discrepancies affecting a reported statistic", 0, "no estimand input is affected"],
        ["False positives caught and withdrawn", 2, "CII ownership basis; DHG decision number"],
        ["Prior open manual-review items", 20, "before this audit"],
        ["Open manual-review items after", 10, "the ten image-only items are closed"],
        ["Events still without any artifact", 7, "unchanged — needs the original disclosures"],
        ["Strict source-confirmed outcomes", 2, "unchanged — reading does not promote"],
        ["Human-labelled validation set", "NOT ESTABLISHED", "classification accuracy unmeasurable"],
    ]
    sheet(wb, "summary", hdr5, r5, widths=[42, 22, 66])

    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    print("wrote", OUT)
    print("sheets:", wb.sheetnames)
    for s in wb.sheetnames:
        print(f"  {s}: {wb[s].max_row-1} data rows")


if __name__ == "__main__":
    main()
