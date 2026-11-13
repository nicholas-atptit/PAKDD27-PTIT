"""Build the definitive 34-event evidence matrix.

Merges three independently established sources:
  1. the image-only audit (10 documents read page by page by the parent),
  2. the missing-source investigation (7 documents recovered and hash-verified),
  3. the prior audit's classification for the remaining events.

The released historical classifications are preserved verbatim in `registry_*` columns;
this audit's verdicts go in `audit_*` columns. Nothing historical is mutated.
"""
import csv
import json
from pathlib import Path

AUDIT = Path(r"K:\VSEF NEW PAPER\PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112")
P1 = Path(r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112")
REL = Path(r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
OUT = AUDIT / "outputs" / "evidence_matrix_34_final.csv"

# Ten documents read page-by-page by the parent this audit
IMG10 = {
    "V9EVT-90d9a1f3e0fffeb4ab532096": ("HA-0204", 1),
    "V9EVT-a03ba2e4a20f294ba32aa4e8": ("HA-0010", 1),
    "V9EVT-5928ab7bdb9fd4c1aa8cfada": ("HA-0044", 2),
    "V9EVT-770f8f78b970ccbd1b6f6fb6": ("HA-0190", 2),
    "P2A32VN-dedcd74a9000afbb05573dc8": ("HA-0050", 12),
    "P2A32VN-c7fff9a64ecd0c7458bfac5c": ("HA-0004", 4),
    "P2A32VN-6d8a9894f16cb4cf8d7ff665": ("HA-0015", 6),
    "P2A32VN-e9ef6e19e3ceb8021385f011": ("HA-0276", 5),
    "V9EVT-5ba2b7d57995be18d7a2e037": ("HA-0102", 2),
    "V9EVT-68f8e0b4d3b15a27615b699b": ("HA-0214", 1),
}

# Seven recovered + verified from primary sources (hash-verified where stated)
SRC7 = {
    "P2A32VN-5379a84dc546a24c12677662": dict(
        packet="HA-0035", doc="CII 380/2024/CV-CII, 15/04/2024",
        auth="HASH_BYTE_IDENTICAL",
        verdict="REALISED_BOARD_DECISION_SUBSIDIARY_CAPITAL",
        contra="date (15/04 vs registry 16/04); focal entity is the 100% subsidiary, not the issuer",
        status="VERIFIED"),
    "P2A32VN-bb0ffbd67ddbf1349c31de17": dict(
        packet="HA-0257", doc="REE 258/CDL.2024 06/09/2024 + SSC 5480/UBCK-QLCB 27/08/2024",
        auth="HASH_BYTE_IDENTICAL",
        verdict="PROCEDURAL_RECEIPT_TARGET_ISSUER",
        contra="follow-up to HA-0285 (initial offer 05/09/2024); REE is target, Platinum Victory is offeror; a completeness receipt, not an approval",
        status="VERIFIED"),
    "P2A32VN-ec576e7720abbb530c12c28a": dict(
        packet="HA-0055", doc="CII 733/2024/CV-CII, 04/10/2024",
        auth="HASH_BYTE_IDENTICAL",
        verdict="RESULT_REPORT_OF_COMPLETED_TENDER",
        contra="MOST SERIOUS: 'Ket qua chao mua cong khai' = tender RESULTS; the shock was announced 14/08/2024 as HA-0050, already in the cohort; event dated to the outcome",
        status="VERIFIED"),
    "V9EVT-32d2d5a4f16fe977b69364a3": dict(
        packet="HA-0248", doc="IDX E0001/GG-30/III-25, published 2025-03-03",
        auth="EXACT_TIMESTAMP_MATCH",
        verdict="SUBSIDIARY_CAPITAL_REDUCTION_NO_STATED_IMPACT",
        contra="event date is 28/02/2025 not 03/03; 99.99% subsidiary; document asserts no operational/legal/financial impact",
        status="VERIFIED"),
    "V9EVT-de73de3e0186b47cd603b2c4": dict(
        packet="HA-0191", doc="IDX Peng-S-00020/BEI.PLP/06-2024, 19/06/2024",
        auth="RECOVERED_PRIMARY",
        verdict="FIRST_WRITTEN_WARNING_ZERO_FINE",
        contra="materiality: zero-fine SP1 first warning for a 3-day debt-report delay (7->10 June), issued jointly with PNMP; contradicts POTENTIALLY_MATERIAL",
        status="VERIFIED"),
    "V9EVT-e7e67abe63815e516bb9906e": dict(
        packet="HA-0234", doc="BJC CGD 003/2026, 02/02/2026",
        auth="RECOVERED_PRIMARY",
        verdict="FOLLOWUP_CLARIFICATION_DELEVERAGING",
        contra="follow-up referring to 17 Dec 2025 disclosure; deleveraging plan; explicitly preliminary estimates; not an initial M&A disclosure",
        status="VERIFIED"),
    "V9EVT-fbd93fa4885bf6c5e37fe5a8": dict(
        packet="HA-0091", doc="SET 12000/022/2024 + TRIS 168/2024, 30/09/2024",
        auth="RECOVERED_PRIMARY",
        verdict="RATING_AGENCY_ACTION_RELAYED_BY_ISSUER",
        contra="facts match; three instruments at two notches; no issuer decision - weakest primary-shock framing",
        status="VERIFIED"),
}

# Events verified in the prior audit (readable text layer or re-rendered there)
PRIOR_VERIFIED = {
    "PVD": "re-rendered and read in prior audit (tax penalty, matches)",
    "SAB": "re-rendered and read in prior audit (SABECO tender for SBB, matches)",
}


def main():
    rows = list(csv.DictReader(open(P1 / "logs" / "event_audit_full.csv", encoding="utf-8-sig")))
    img = json.loads((AUDIT / "outputs" / "image_only_verification.json").read_text(encoding="utf-8"))
    img_by = {d["event_id"]: d for d in img["documents"]}

    hdr = ["event_id", "ticker", "market", "packet", "registry_event_date",
           "registry_headline", "registry_disclosure_role", "registry_focal_entity",
           "registry_instrument", "registry_underlying_validity",
           "document_present", "document_authentication", "pages_read",
           "audit_evidence_class", "audit_verdict", "audit_contradiction",
           "verification_status", "prior_audit_class_preserved"]

    out = []
    for r in rows:
        ev = r["event_id"]
        d_img = img_by.get(ev)
        s7 = SRC7.get(ev)

        if d_img:
            auth = "SHA256_MATCH_DECLARED_LINEAGE"
            pages = IMG10[ev][1]
            ecls = "SOURCE_RERENDERED_VERIFIED"
            verdict = "IDENTITY_CONFIRMED_AGAINST_DOCUMENT"
            contra = "; ".join(f'{c["class"]}: {c["registry_value"]} vs {c["source_value"]}'
                               for c in d_img["contradictions"])
            status = "VERIFIED"
        elif s7:
            auth = s7["auth"]
            pages = 0
            ecls = "SOURCE_RECOVERED_VERIFIED"
            verdict = s7["verdict"]
            contra = s7["contra"]
            status = s7["status"]
        else:
            auth = "NOT_RECOVERED"
            pages = 0
            readable = r["text_layer_usable"] == "True"
            ecls = "SOURCE_SUPPORTED_READABLE" if readable else "RETAINED"
            verdict = ("READ_IN_PRIOR_AUDIT_TEXT_LAYER" if readable
                       else "RE_RENDERED_IN_PRIOR_AUDIT")
            contra = ""
            status = "VERIFIED_PRIOR_AUDIT"

        out.append([ev, r["ticker"], r["market"], r["packet_ids"], r["registry_event_date"],
                    r["registry_headline"], r["disclosure_role"], r["focal_entity"],
                    r["instrument"], r["underlying_event_validity"],
                    "yes" if r["document_path"] else "no", auth, pages, ecls,
                    verdict, contra, status, r["evidence_tier"]])

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(hdr)
        w.writerows(out)

    from collections import Counter
    print(f"wrote {OUT}  rows={len(out)}")
    print("\nverification_status:")
    for k, v in Counter(x[16] for x in out).most_common():
        print(f"  {k:20s} {v}")
    print("\naudit_evidence_class:")
    for k, v in Counter(x[13] for x in out).most_common():
        print(f"  {k:42s} {v}")
    print("\nevents with a documents-attested contradiction:",
          sum(1 for x in out if x[15]))


if __name__ == "__main__":
    main()
