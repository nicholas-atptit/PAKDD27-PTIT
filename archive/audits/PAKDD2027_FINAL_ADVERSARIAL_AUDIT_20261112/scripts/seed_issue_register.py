"""Seed the final scientific issue register from verified findings.

The subagent outputs are merged in later by merge_issue_register.py, so this script
only writes issues the parent audit established directly.
"""
import json
from pathlib import Path

AUDIT = Path(r"K:\VSEF NEW PAPER\PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112")

ISSUES = [
    {
        "id": "SAI-01",
        "title": "Ten image-only source documents were never read",
        "original_problem": "12 of the 27 captured cohort documents carried no usable text layer; "
                            "page rasters were not shipped in the release. The prior audit re-rendered "
                            "and read 2 (PVD, SAB) and left 10 unread.",
        "investigation": "Rendered every page of all 10 remaining PDFs with pypdfium2 at 190 dpi "
                         "(36 pages), recomputed SHA-256 for each before reading, and read each page "
                         "visually. Re-rendered ambiguous handwritten fields at 600-800 dpi and binarised.",
        "evidence": "renders/ (36 PNG pages); outputs/image_only_verification.json; "
                    "outputs/unread_10_manifest.csv; scripts/render_unread_10.py",
        "verified_finding": "All 10 documents exist, hash to their declared lineage value (10/10), and "
                            "support the registry's event identity, date, focal entity and instrument "
                            "assignment (10/10). Four registry annotation errors found (see SAI-04..07).",
        "resolution": "CLOSED. All ten events upgraded to SOURCE_RERENDERED_VERIFIED.",
        "scientific_consequence": "The 'ten unread image-only documents' limitation is retired. No reported "
                                  "statistic changes. The strict-source-confirmed count remains 2, because "
                                  "reading a document does not promote an announcement or authorisation "
                                  "stage to a completed realisation.",
        "manuscript_section": "Limitations (unread-document count); coverage footnote unchanged",
        "final_status": "VERIFIED",
    },
    {
        "id": "SAI-02",
        "title": "Seven outcomes have no recoverable source artifact",
        "original_problem": "7 of 34 outcomes (HA-0035, HA-0257, HA-0055, HA-0248, HA-0191, HA-0234, "
                            "HA-0091) have no captured document, no lineage row, and six appear in no "
                            "exposure register.",
        "investigation": "Delegated to an independent source-investigation agent which searched local "
                         "archives and authoritative public sources. See missing_source_investigation.md.",
        "evidence": "docs/missing_source_investigation.md; outputs/sources/missing_source_investigation.json",
        "verified_finding": "PENDING MERGE — see the source investigation deliverable.",
        "resolution": "OPEN pending merge",
        "scientific_consequence": "Unchanged unless a document is found: event identity unverified, measurements correct.",
        "manuscript_section": "Limitations; coverage footnote",
        "final_status": "UNRESOLVED",
    },
    {
        "id": "SAI-03",
        "title": "TPIPL aggregates two distinct cases into one event record, and two rows share one price path",
        "original_problem": "Two TPIPL events (HA-0044, HA-0190) share one analysis_episode_id and a "
                            "bitwise-identical 82-observation path, so 34 events correspond to 33 episodes.",
        "investigation": "Read both source letters page by page. HA-0044 covers ONE civil case "
                         "(Sor Wor. 1/2560, Judgment 1830/2568). HA-0190 covers TWO civil cases "
                         "(Sor Wor. 4/2559 and 6/2559, Judgments 1329-1330/2568) in a single notification.",
        "evidence": "renders/TPIPL_HA-0044_*.png, renders/TPIPL_HA-0190_*.png; "
                    "docs/image_only_verification.md",
        "verified_finding": "Both are genuine, distinct filings. But the cohort's event record is not a "
                            "consistent unit of analysis: one row = one case, the other row = two cases, "
                            "and both rows share one trading path. This is a sharper statement of the "
                            "study-unit problem than 'one path counted twice'.",
        "resolution": "NEW FINDING. Strengthens ISS-04 / F-02. Requires the authors to define the unit.",
        "scientific_consequence": "The 34-event count overstates the number of independent primary shocks "
                                  "by at least one and understates the case-level count by one. Descriptive "
                                  "only: the security-cluster bootstrap co-samples both rows, so the "
                                  "published uncertainty statement is not invalidated.",
        "manuscript_section": "Cohort description; study-unit limitation",
        "final_status": "VERIFIED",
    },
    {
        "id": "SAI-04",
        "title": "Registry records a transposed mineral-value figure for TPIPL HA-0010",
        "original_problem": "Not previously identified.",
        "investigation": "Read TPIPL letter Thor Hor 016/2568 (26 Jun 2025) at 190 dpi, then re-read the "
                         "amount clause.",
        "evidence": "renders/TPIPL_HA-0010_V9EVT_p01.png",
        "verified_finding": "The registry's lineage_facts state 'mineral value THB62,289,900'. The letter "
                            "states 'Baht 62,289,990' and spells it out in words. The two final digits are "
                            "transposed in the registry.",
        "resolution": "DOCUMENTED. Annotation-only; not corrected here to avoid modifying historical records.",
        "scientific_consequence": "None for any reported statistic — the MRL is computed from the price "
                                  "panel, and no estimand uses this figure.",
        "manuscript_section": "None (registry annotation, not cited in the paper)",
        "final_status": "VERIFIED",
    },
    {
        "id": "SAI-05",
        "title": "Registry misstates the HAG tax decision date",
        "original_problem": "Not previously identified.",
        "investigation": "Read the HAG disclosure cover (33/24/CBTT-HAGL) and the attached decision "
                         "3495/QD-XPHC-KG across 4 pages, including a 600 dpi binarised header crop.",
        "evidence": "renders/HAG_HA-0004_*.png; renders_xs/HAG_p2_dateline_bin.png",
        "verified_finding": "The registry states the decision is dated 23 December 2024. The decision is "
                            "dated 25 December 2024; the company received it 28 Dec and disclosed 29 Dec. "
                            "All three monetary amounts (159,049,196 / 721,995,983 / 92,845,018) match exactly.",
        "resolution": "DOCUMENTED. Date annotation error only.",
        "scientific_consequence": "None — the effective session derives from the disclosure date, not the "
                                  "decision date.",
        "manuscript_section": "None",
        "final_status": "VERIFIED",
    },
    {
        "id": "SAI-06",
        "title": "Registry conflates KBC's loss-reduction amount with its post-adjustment balance",
        "original_problem": "Not previously identified.",
        "investigation": "Read the KBC disclosure 2012.1/2024/KBC-CK and decision 4763/QD-XPHC (6 pages), "
                         "specifically the remedial-measures clauses.",
        "evidence": "renders/KBC_HA-0015_*.png",
        "verified_finding": "The registry records 'carried loss reduction VND319,920,107,171'. The source "
                            "states the loss REDUCTION is VND2,819,534,882 and that VND319,920,107,171 is "
                            "the REMAINING carried-forward 2022 loss after adjustment. The five other "
                            "amounts all match.",
        "resolution": "DOCUMENTED. Field-semantics error; understates the adjustment by two orders of magnitude.",
        "scientific_consequence": "None for reported statistics. Material to any reader who uses the registry "
                                  "to size the tax adjustment.",
        "manuscript_section": "None",
        "final_status": "VERIFIED",
    },
    {
        "id": "SAI-07",
        "title": "Registry provision-scope count for TPIPL HA-0204",
        "original_problem": "Not previously identified.",
        "investigation": "Read TPIPL letter Thor Hor 027/2568 (22 Dec 2025).",
        "evidence": "renders/TPIPL_HA-0204_V9EVT_p01.png",
        "verified_finding": "Registry says provisions covered 'three disputes'; the letter says FIVE cases "
                            "(including the reported one), ~47.9m tons, ~THB 479m.",
        "resolution": "DOCUMENTED. Descriptive count error.",
        "scientific_consequence": "None.",
        "manuscript_section": "None",
        "final_status": "VERIFIED",
    },
    {
        "id": "SAI-08",
        "title": "Two false positives were caught and withdrawn before publication",
        "original_problem": "During this audit, two apparent registry contradictions emerged.",
        "investigation": "CII ownership percentages appeared to differ (source 54.55/59.54 vs registry "
                         "54.53/59.52). DHG decision number read as '220'/'920' dated 05/04/2024 at low "
                         "resolution against registry 2207 dated 03/12/2024.",
        "evidence": "renders_xs/CII_p8_sect.png, renders/CII_HA-0050_P2A32VN_p07.png; "
                    "renders_xs/DHG_p3_sz_600.png, renders_xs/DHG_p3_date_600.png",
        "verified_finding": "Both were audit artefacts, not registry errors. CII Section IV reports both the "
                            "CII-alone basis (54.53% -> 59.52%, which the registry uses, arithmetic confirmed "
                            "as 54.5313%/59.5233%) and the CII-plus-related-persons basis (54.55% -> 59.54%). "
                            "DHG resolves to 2207/QD-XPHC dated 03/12/2024 at 600 dpi, matching the registry.",
        "resolution": "CLOSED — withdrawn. The registry is correct in both cases.",
        "scientific_consequence": "None. Recorded because publishing either would have been a fabricated finding.",
        "manuscript_section": "None",
        "final_status": "RESOLVED",
    },
]


def main():
    (AUDIT / "outputs").mkdir(parents=True, exist_ok=True)
    p = AUDIT / "outputs" / "issue_register_seed.json"
    p.write_text(json.dumps(ISSUES, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {p} with {len(ISSUES)} issues")
    from collections import Counter
    print(Counter(i["final_status"] for i in ISSUES))


if __name__ == "__main__":
    main()
