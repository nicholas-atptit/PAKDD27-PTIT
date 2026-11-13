"""Build the 34-event evidence ledger (CSV) and the multi-sheet workbook.

All per-event judgements below are grounded in the artefacts actually opened in this audit
(see source_audit/texts/ and source_audit/_page_images/). Historical labels are carried
unchanged from the frozen release and the prior audit ledger.
"""
import hashlib
import json
import os

import pandas as pd

REL = "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
AUD = "K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/logs/event_audit_full.csv"
OUT = "K:/PAKDD27_ROBUSTNESS_20261113/source_audit"
READY = "K:/PAKDD27_ROBUSTNESS_20261113/READY_FOR_SUPERVISOR"

# ---------------------------------------------------------------- per-event findings
# cls: SOURCE_CONFIRMED / PARTIALLY_VERIFIED / UNRESOLVED / CONTRADICTED
F = {
 "E4PUB-20d651ea865d964efb2b": dict(
   cls="SOURCE_CONFIRMED", prov="RATING_AGENCY_PUBLICATION",
   doc_date="2024-08-14", rel="same_day",
   basis="PEFINDO 'Rating Summary' 14 Aug 2024 (2 pp): 'PEFINDO has raised the ratings for PT Semen Indonesia (Persero) Tbk (SMGR) to idAAA with stable outlook from idAA+/Positive'; SR Bond I/II raised to idAAA; Rating Period August 12 2024 - August 1 2025. Registry headline reproduced verbatim in substance.",
   contra="", review="NO"),
 "E4PUB-d2a30a19c17dfd9345b9": dict(
   cls="PARTIALLY_VERIFIED", prov="ISSUER_CORPORATE_WEBSITE_NEWS",
   doc_date="2026-05-21", rel="same_day",
   basis="Issuer IR news page (HTML, 21 Mei 2026) reports RUPST plus RUPSLB on the same day approving 'penarikan kembali sebagian saham hasil pembelian kembali pada 2021 dan 2022 melalui mekanisme pengurangan modal sebanyak 84,5 juta lembar saham'. Confirms shareholder authorisation only; no ministerial/registration completion. Same page also reports a separate buyback plan of up to Rp750bn (22 May 2026-21 May 2027), which is a different action.",
   contra="", review="YES",
   reason="Artifact confirms authorisation, not the capital-reduction implementation; it is an IR web page (not an exchange filing); registry materiality_status explicitly UNDETERMINED_TREASURY_CANCELLATION_ECONOMIC_EFFECT."),
 "P2A32VN-11251fc8a89b44f4c23b7950": dict(
   cls="SOURCE_CONFIRMED", prov="HOSE_EXCHANGE_FILING",
   doc_date="2024-01-18", rel="same_day",
   basis="Read from the scanned PDF (no text layer). PVD extraordinary disclosure 18/01/2024 to SSC/HOSE: received Decision 2156/QD-XPHC dated 29/12/2023 on administrative tax violations from the Large Enterprise Tax Department. Page 2 of the decision (PDF p.3) was also read: sanctioned entity 'Tong Cong ty Co phan Khoan va Dich vu Khoan Dau khi', tax code 0302495126; fine VND 691,470,708 + shortfall tax VND 3,122,053,392 + late-payment VND 370,215,718 = VND 4,183,739,818, which reproduces the lineage figure exactly.",
   contra="", review="NO"),
 "P2A32VN-5379a84dc546a24c12677662": dict(
   cls="UNRESOLVED", prov="NONE",
   doc_date="", rel="no_document",
   basis="No artifact. Packet HA-0035 has no row in SOURCE_MISSING_RESIDUAL.csv and no bytes anywhere in the release. Registry reason_code = SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY; headline is a capital reduction at a wholly-owned subsidiary (Khu Bac Thu Thiem).",
   contra="", review="YES",
   reason="No document captured. Row is retained by the release only as a baseline; nothing to verify."),
 "P2A32VN-6d8a9894f16cb4cf8d7ff665": dict(
   cls="UNRESOLVED", prov="HOSE_EXCHANGE_FILING",
   doc_date="", rel="unknown",
   basis="Artifact present and hash-verified (b2471fa..., 462,706 bytes, 6 pp) but carries no text layer. Visual inspection of the embedded page images shows p.1 with only the KINHBAC letterhead, a stamp and a signature and no legible body text; p.2 is a blank page with a partial red seal. Content is IMAGE_ONLY_NOT_READ.",
   contra="", review="YES",
   reason="Scan is blank/faint; neither a text layer nor a legible rendered page. Cannot confirm or contradict the tax-penalty event."),
 "P2A32VN-718062e887e0688a62af52d6": dict(
   cls="PARTIALLY_VERIFIED", prov="HOSE_EXCHANGE_FILING",
   doc_date="2024-03-26", rel="same_day",
   basis="Text is OCR-derived (mojibake, e.g. 'LPBankeNGAN HANG'), 3 pp. Content: Board resolution dated 25/3/2024 approving the exercise of share-purchase rights offered to existing shareholders of LPBank Securities (LPBS) - 20,009,000 shares at VND 10,000, total VND 200,090,000,000, window 25/3/2024-08/4/2024; published on the bank website 26/03/2024.",
   contra="", review="YES",
   reason="Event confirmed but all numerals come from degraded OCR (document numbers read as 'Q59'/'g'51'); amounts cannot be relied on without re-OCR or visual re-reading."),
 "P2A32VN-a775f9347001b3244a121e76": dict(
   cls="SOURCE_CONFIRMED", prov="HOSE_EXCHANGE_FILING",
   doc_date="2024-10-23", rel="document_dated_day_before_filing",
   basis="Read from scanned PDF (18 pp). SABECO notice No. 802/TB-BSG dated 23/10/2024: public tender offer ('chao mua cong khai') for shares of Saigon Binh Tay Beer Group JSC; tenderer Saigon Beer-Alcohol-Beverage Corporation, charter capital VND 12,825,623,720,000. Matches registry headline 'Thong bao chao mua cong khai co phieu SBB'.",
   contra="", review="NO"),
 "P2A32VN-bb0ffbd67ddbf1349c31de17": dict(
   cls="UNRESOLVED", prov="NONE",
   doc_date="", rel="no_document",
   basis="No artifact (packet HA-0257; no residual row, no bytes). Registry reason_code = SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY. NOTE: this event is NOT the REE tender offer - its headline is 'REE: Thong bao cong van cua UBCKNN ve ho so dang ky chao mua cong khai co phieu REE' (the regulator's letter on the tender-offer registration dossier). The actual tender-offer event (P2A32VN-8a9873be..., 2024-09-05) is in the registry but is not in this cohort, and bb0ffbd is recorded as that event's censoring boundary.",
   contra="", review="YES",
   reason="No document, and the registry headline does not describe an issuer M&A disclosure at all: it is a regulator acknowledgement of a filing dossier. Any claim that this row is a qualifying primary M&A disclosure is unsupported by the release's own metadata."),
 "P2A32VN-c7fff9a64ecd0c7458bfac5c": dict(
   cls="SOURCE_CONFIRMED", prov="HOSE_EXCHANGE_FILING",
   doc_date="2024-12-29", rel="document_dated_day_before_filing",
   basis="Read from scanned PDF (4 pp). HAGL extraordinary disclosure No. 33/24/CBTT-HAGL dated 29/12/2024: on 28/12/2024 the company received tax administrative penalty Decision 3495/QD-XPHC-KG dated 23/12/2024 from the Gia Lai Provincial Tax Department; published on the company website 29/12/2024. No amount is stated in the cover letter (attached decision not in the captured pages).",
   contra="", review="YES",
   reason="Event confirmed but the penalty amount is absent from the captured pages, so materiality is not assessable from the artifact."),
 "P2A32VN-dedcd74a9000afbb05573dc8": dict(
   cls="SOURCE_CONFIRMED", prov="HOSE_EXCHANGE_FILING",
   doc_date="2024-08-14", rel="document_dated_day_before_filing",
   basis="Read from scanned PDF (12 pp). CII notice No. 660/2024/CV-CII dated 14/08/2024: public tender offer for 5,000,000 NBB shares at VND 25,488/share, registration 19/08/2024-01/10/2024; CII expects to hold 59,618,432 NBB shares = 59.52% afterwards. Matches registry headline.",
   contra="", review="YES",
   reason="Event confirmed. Flag: registry focal/role is ISSUER_AS_ACQUIRER while the offer takes CII from ~54.5% to 59.52% - an incremental increase by an existing controller, which the registry itself leaves UNRESOLVED (materiality_status UNDETERMINED_EXISTING_CONTROL)."),
 "P2A32VN-e9ef6e19e3ceb8021385f011": dict(
   cls="SOURCE_CONFIRMED", prov="HOSE_EXCHANGE_FILING",
   doc_date="2024-12-04", rel="same_day",
   basis="Read from scanned PDF (5 pp). DHG extraordinary disclosure No. 139/TTB-DHG-FN dated 04/12/2024: Decision 2207/QD-XPHC dated 03/12/2024 of the Can Tho Tax Department; total VAT + PIT + penalties payable VND 434,855,798; described as a declaration omission relating to dependent deductions; company states it has complied.",
   contra="", review="YES",
   reason="Event confirmed and quantified, but the amount (VND 434.9m) is small in absolute terms and the release carries no issuer-size denominator, so the qualifying-materiality premise is neither supported nor refuted by the artifact."),
 "P2A32VN-ec576e7720abbb530c12c28a": dict(
   cls="UNRESOLVED", prov="NONE",
   doc_date="", rel="no_document",
   basis="No artifact (packet HA-0055; no residual row, no bytes). Registry reason_code = SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY. Headline is 'CII: Bao cao ket qua dot chao mua cong khai co phieu NBB' - a tender-offer RESULT report, i.e. an outcome notice, and it is simultaneously the censoring boundary of P2A32VN-dedcd74a.",
   contra="", review="YES",
   reason="No document. Also note the row is an outcome/result disclosure, not an initial disclosure, and is used as the boundary for another cohort event."),
 "V9EVT-1d40c7e2a94d1b2abd92f188": dict(
   cls="SOURCE_CONFIRMED", prov="ISSUER_PRESS_RELEASE",
   doc_date="2024-12-11", rel="same_day",
   basis="5-page press release, Jakarta 11 December 2024: 'XL Axiata and Smartfren Announce IDR104 Trillion (~US$6.5 Billion) Strategic Merger'; parties have 'entered into a definitive agreement for a proposed merger'; combined pre-synergy EV IDR104tn; pro-forma revenue >IDR45.4tn. Confirms announcement of a conditional agreement, consistent with realization_status DEFINITIVE_CONDITIONAL_MERGER_AGREEMENT.",
   contra="", review="YES",
   reason="Channel is an issuer press release, not an IDX filing; document confirms signing of an agreement, not completion or control transfer."),
 "V9EVT-2e5880f79de81076c0067186": dict(
   cls="SOURCE_CONFIRMED", prov="BURSA_EXCHANGE_ANNOUNCEMENT",
   doc_date="2025-12-05", rel="same_day",
   basis="Bursa announcement (HTML) dated 5 December 2025, ref GA1-05122025-00050: Court of Appeal allowed GKL's appeals in part, costs RM150,000; award to SSPC reduced from USD330,169,830.68 to USD200,000,000; interim stay granted; leave to appeal to Federal Court open. Matches registry headline and focal entity (wholly-owned subsidiary with parent legal exposure).",
   contra="", review="NO"),
 "V9EVT-32d2d5a4f16fe977b69364a3": dict(
   cls="UNRESOLVED", prov="NONE",
   doc_date="", rel="no_document",
   basis="No artifact (packet HA-0248; no residual row, no bytes). Registry reason_code = SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY. Headline 'Capital Reduction of PT Surya Kerta Agung' (a subsidiary), family CAPITAL_ACTION.",
   contra="", review="YES",
   reason="No document captured; nothing to verify about the subsidiary capital reduction or its materiality to GGRM."),
 "V9EVT-46585ac5f8048fa431c1cd59": dict(
   cls="SOURCE_CONFIRMED", prov="OJK_REGULATOR_FILING",
   doc_date="2024-06-26", rel="same_day",
   basis="2-page OJK material-fact report dated Jakarta 26 June 2024 under POJK 31/POJK.04/2015: ransomware (Brain Cipher) attack on the National Data Centre (PDNS) cloud service; TelkomGroup part of the Telkom-Lintasarta-Sigma-neutraDC partnership appointed PDNS provider; 239 tenants affected as of 26 June 2024; crisis centre opened 20 June 2024.",
   contra="", review="YES",
   reason="Event confirmed. Flag: the incident is a government data-centre outage in which the issuer is one consortium partner; the artifact contains no issuer-specific financial or contractual effect, so 'qualifying material change for TLKM' remains an interpretation."),
 "V9EVT-4970a229a04857c62fc91253": dict(
   cls="CONTRADICTED", prov="SET_EXCHANGE_FILING",
   doc_date="2024-08-30", rel="same_day",
   basis="2-page SET filing CSO S67-174 dated 30 August 2024: SCGP (SCC subsidiary) completed acquisition of an additional 44.48% of PT Fajar Surya Wisesa for USD652.42m, taking its stake from 55.24% to 99.72%. The underlying transaction is therefore confirmed.",
   contra="'This transaction is equal to 1.75% of total assets stated in SCC consolidated financial statements as of June 30, 2024, and when combined with those in the past six months prior to the date of this transaction, the total size is 1.78%. Thus, the disclosure of this transaction is not required pursuant to disclosure rule for the acquisition and disposition of assets.' (p.1)  AND  'This transaction is equal to 10.94% of total assets stated in SCGP consolidated financial statements as of June 30, 2024 ... the total size is 12.51%. Thus, the investment disclosure is not required under the disclosure rule for the acquisition and disposition of assets.' (p.2)",
   review="YES",
   reason="The document retrieved is authentic and confirms the transaction, but states in its own text that disclosure was NOT required under the asset-acquisition rule. The registry label SOURCE_CONFIRMED / reason_code SOURCE_SUPPORTS_QUALIFYING_MATERIAL_CHANGE is therefore in direct tension with the artifact."),
 "V9EVT-5928ab7bdb9fd4c1aa8cfada": dict(
   cls="SOURCE_CONFIRMED", prov="SET_EXCHANGE_FILING",
   doc_date="2025-08-21", rel="same_day",
   basis="Read from scanned PDF (2 pp). TPIPL ref. Thor Hor 021/2568 dated 21 August 2025: on 19 August 2025 the Civil Court read Supreme Court Judgment 1830/2568 in Civil Case Sor Wor. 1/2560 (Red 6/2562), upholding the Appeal Court: backfill 1,220,559.82 t of industrial shale or pay THB 305,139,955, plus 7.5% interest; royalty claim dismissed; THB 40,000 attorney fee.",
   contra="", review="NO"),
 "V9EVT-5ba2b7d57995be18d7a2e037": dict(
   cls="SOURCE_CONFIRMED", prov="SET_EXCHANGE_FILING",
   doc_date="2024-12-02", rel="same_day",
   basis="Read from scanned PDF (2 pp). KBank ref. ST. 0018/2024 dated 2 December 2024: KIV (wholly owned) to acquire 50.16% of T2P Holdings; BoT approval for inclusion of T2P Holdings companies in the KASIKORNBANK FINANCIAL CONGLOMERATE; registered capital and objectives of T2PH, T2P and Lendnovate listed.",
   contra="", review="NO"),
 "V9EVT-5f45fa1a661f2469d4dee7c3": dict(
   cls="CONTRADICTED", prov="SET_EXCHANGE_FILING",
   doc_date="2026-02-27", rel="same_day",
   basis="1-page SET filing BTS 15033/2026 dated 27 February 2026: acquisition of 100% of Westbridge Company Limited for approximately THB 160,000,000 (1,600,000 shares, par THB 100), funded from working capital; Westbridge becomes a subsidiary. Underlying transaction confirmed.",
   contra="'In addition, after considering the transaction size, the transaction does not fall under the disclosure requirement of the Notification of the Capital Market Supervisory Board No. TorJor. 20/2551 Re: Rules on Entering into Material Transactions Deemed as Acquisition or Disposal of Assets (as amended) and the Notification of the Board of Governors of the Stock Exchange of Thailand ... B.E. 2547 (2004) (as amended).'",
   review="YES",
   reason="Artifact states the transaction does not fall under the material-transaction disclosure requirement. Also the only censored row in the cohort (ADMINISTRATIVE_END, rec_obs NaN) and the smallest transaction (THB 160m)."),
 "V9EVT-68f8e0b4d3b15a27615b699b": dict(
   cls="SOURCE_CONFIRMED", prov="SET_EXCHANGE_FILING",
   doc_date="2025-10-15", rel="same_day",
   basis="Read from scanned PDF (1 p). KBank ref. ST. 0024/2025 dated 15 October 2025: share subscription agreement to become major shareholder of Atome (Thailand) Co. Ltd, indirect 50%+1 share via KIV; BoT approval for conglomerate inclusion granted 15 May 2025; registered capital THB 21,250,100.",
   contra="", review="NO"),
 "V9EVT-6b5ffe73631f8f8b80185727": dict(
   cls="PARTIALLY_VERIFIED", prov="SET_EXCHANGE_FILING",
   doc_date="2025-11-07", rel="award_predates_disclosure_by_233_days",
   basis="1-page SET filing dated 7 November 2025: on 19 March 2025 the wholly-owned subsidiaries received a 'final and binding arbitral award' from SIAC ordering Al Samrya to pay USD 21,719,543 (THB 706m) + THB 45,069 + costs >USD 3m (THB 98m), 7% compound interest; Al Samrya has not paid; enforcement and criminal proceedings commenced in Qatar.",
   contra="", review="YES",
   reason="The artifact confirms the disclosure but shows the award it reports was received on 19 March 2025, i.e. 233 days before the 7 November 2025 event date. The registry labels the row INITIAL_DISCLOSURE; the artifact instead reads as a later enforcement update, so the 'initial disclosure of the award' characterisation is not supported."),
 "V9EVT-7101069da25c378455757116": dict(
   cls="PARTIALLY_VERIFIED", prov="KSEI_DEPOSITORY_LETTER",
   doc_date="2026-06-17", rel="disclosure_40_days_after_event",
   basis="6-page KSEI letter KSEI-15295/JKU/0626 dated 17 June 2026: on 8 May 2026 the New Controller completed acquisition of 8,466,000,000 MAPI shares (51%) from PT Satya Mulia Gema Gemilang; mandatory tender offer for up to 8,134,000,000 shares (49%) at Rp1,550, aggregate up to Rp12,607,700,000,000.",
   contra="", review="YES",
   reason="The artifact is dated 40 days after the 8 May 2026 event date, so it cannot be the event-date primary disclosure; it is a downstream depository notice about the resulting MTO. Registry headline is also a generic category string, not a disclosure headline."),
 "V9EVT-770f8f78b970ccbd1b6f6fb6": dict(
   cls="SOURCE_CONFIRMED", prov="SET_EXCHANGE_FILING",
   doc_date="2025-08-21", rel="same_day",
   basis="Read from scanned PDF (2 pp). TPIPL ref. Thor Hor 022/2568 dated 21 August 2025: Supreme Court Judgment 1329-1330/2025 read 19 August 2025 in Civil Cases Sor Wor. 4/2559 (Red 7/2562) and 6/2559 (Red 8/2562): backfill 31,522,374.26 t or pay THB 3,782,684,911.20; and 2,447,906.76 t or THB 293,748,811.20, plus 7.5% interest.",
   contra="", review="YES",
   reason="Confirmed, but this row and V9EVT-5928ab share the same ticker, disclosure date, reference price (0.786757), MRL (-0.195122) and rec_obs (13): they are two separate judgments disclosed the same day, so the cohort has 33 distinct security-days, not 34."),
 "V9EVT-90d9a1f3e0fffeb4ab532096": dict(
   cls="PARTIALLY_VERIFIED", prov="SET_EXCHANGE_FILING",
   doc_date="2025-12-22", rel="same_day",
   basis="Read from scanned PDF (1 p). TPIPL ref. Thor Hor 027/2568 dated 22 December 2025: Supreme Court Judgment 3711/2568 read 17 December 2025 in Civil Case Sor Wor. 5/2559: backfill 12,484,023.50 t or pay THB 1,498,082,820 plus interest; royalty claim dismissed; THB 100,000 attorney fee. States provisions for five mining cases already booked (approx. THB 479m) in reviewed Q3 2025 statements.",
   contra="'The above matter has no impact on the Company's normal operations or financial position.'",
   review="YES",
   reason="Event confirmed, but the artifact asserts no impact on operations or financial position and discloses that the loss was already provisioned in Q3 2025 - before the event date. The qualifying-material-change and new-information premises are contradicted by the document's own text."),
 "V9EVT-a03ba2e4a20f294ba32aa4e8": dict(
   cls="PARTIALLY_VERIFIED", prov="SET_EXCHANGE_FILING",
   doc_date="2025-06-26", rel="same_day",
   basis="Read from scanned PDF (1 p). TPIPL ref. Thor Hor 016/2568 dated 26 June 2025: Supreme Court Judgment 1328/2568 read 24 June 2025 in Civil Black Case Sor Wor. 2/2561 (Red 1/2563): return 249,159.96 t of shale or pay THB 62,289,990 plus 7.5% interest; royalty and cost claims dismissed.",
   contra="'The above matter has no material impact on the Company's normal operations or financial position.'",
   review="YES",
   reason="Event confirmed; the issuer's own text denies material impact and the amount (THB 62.3m) is the smallest of the four TPIPL judgments."),
 "V9EVT-b81fda8544c592c07e63c798": dict(
   cls="PARTIALLY_VERIFIED", prov="COUNTERPARTY_HKEX_ASX_ANNOUNCEMENT",
   doc_date="2026-04-14", rel="same_day",
   basis="83-page Yancoal Australia Ltd market release dated 14 April 2026: binding SPA to acquire 100% of Kestrel Coal Group for up to US$2.4bn (US$1.85bn upfront); p.~? states 'ACL is a subsidiary of PT Adaro Andalan Indonesia Tbk, a publicly listed company in the Indonesian Stock Exchange (IDX)'; ACL holds 47.99% of the Target Group. Confirms the disposal by AADI's controlled subsidiary.",
   contra="", review="YES",
   reason="The only artifact is the buyer's announcement. It identifies AADI and confirms the transaction, but no IDX/issuer filing by AADI itself is in evidence, so the 'primary disclosure by the issuer on 14 April 2026' is unverified."),
 "V9EVT-c2aab3049732943a8cb84951": dict(
   cls="SOURCE_CONFIRMED", prov="SET_EXCHANGE_FILING",
   doc_date="2024-07-26", rel="same_day",
   basis="1-page SET filing BTS 151011/2024 dated 26 July 2024: Supreme Administrative Court judgment read 26 July 2024 ordering BMA and Krung Thep Thanakom to pay BTSC the Green Line Extension 1 and 2 operation and maintenance debts plus MLR-based interest from filing until payment; other aspects per the first-instance judgment.",
   contra="", review="NO"),
 "V9EVT-de73de3e0186b47cd603b2c4": dict(
   cls="UNRESOLVED", prov="NONE",
   doc_date="", rel="no_document",
   basis="No artifact. Residual row HA-0191 records blocker NOT_ATTEMPTED_HOST_ACCESS_BLOCK and status PUBLIC_ISSUER_OR_ALTERNATE_ROUTE_ATTEMPTED_NO_EXACT_ORIGINAL. Headline 'Sanction for Other Than Late Filing of Financial Report' - an IDX listing sanction against the issuer.",
   contra="", review="YES",
   reason="No document. Headline also describes an exchange sanction on the issuer for report filing, which is a compliance action rather than an issuer-initiated primary disclosure."),
 "V9EVT-e7e67abe63815e516bb9906e": dict(
   cls="UNRESOLVED", prov="NONE",
   doc_date="", rel="no_document",
   basis="No artifact (packet HA-0234; no residual row, no bytes). Registry reason_code = SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY. Headline 'Clarifying additional information regarding the acquisition of all shares of TCC Land International (Singapore) Pte. Ltd. (MM Mega Market Vietnam)' - a clarification of an earlier disclosure.",
   contra="", review="YES",
   reason="No document. Headline is a clarification/amendment, not an initial disclosure, so the INITIAL_DISCLOSURE role is unverified."),
 "V9EVT-ed701d352ab41905dfae7b57": dict(
   cls="SOURCE_CONFIRMED", prov="SET_EXCHANGE_FILING",
   doc_date="2024-07-12", rel="same_day",
   basis="1-page SET filing AIS-CP 010/2024 dated 12 July 2024: on 12 July 2024 the Supreme Administrative Court dismissed NT's appeal; the dispute (NT claim of THB 16,252m plus 1.25%/month interest) is concluded and AIS is not obligated to pay the additional revenue share. Recites the 11 Feb 2020 award and 20 Dec 2023 Central Administrative Court judgment.",
   contra="", review="NO"),
 "V9EVT-f097980312c34e16a7a31076": dict(
   cls="PARTIALLY_VERIFIED", prov="OFFEROR_STATUTORY_OFFER_DOCUMENT",
   doc_date="2024-06-10", rel="disclosure_13_to_17_days_after_event",
   basis="57-page unconditional mandatory take-over offer document by SIPP Power Sdn Bhd for all remaining Ranhill Utilities Berhad shares not held by the offeror, YTL Power International Berhad (ultimate offeror) and PACs, at RM0.995 per share, first closing 9 July 2024; SC no-further-comments letter recited. Document dates run 10-14 June 2024.",
   contra="", review="YES",
   reason="The artifact is the statutory offer document dated ~10-14 June 2024, i.e. 13-17 days after the 28 May 2024 event date; the 28 May announcement itself is not in evidence."),
 "V9EVT-f7825629829a76e07e209594": dict(
   cls="SOURCE_CONFIRMED", prov="SET_EXCHANGE_FILING",
   doc_date="2024-08-23", rel="same_day",
   basis="17-page SET filing SCCC No. 30/2024 dated 23 August 2024: Board Meeting No. 199 resolved to be joint offeror with Sunrise Equity for tender offers for up to 288,825,699 LANNA shares (55.01%) at THB 16.50 (max THB 4,765.62m) and up to 691,138,100 TAE shares (69.11%) at THB 0.84 (max THB 580.56m); includes the information memorandum.",
   contra="", review="NO"),
 "V9EVT-fbd93fa4885bf6c5e37fe5a8": dict(
   cls="UNRESOLVED", prov="NONE",
   doc_date="", rel="no_document",
   basis="No artifact (packet HA-0091; no residual row, no bytes). Registry reason_code = SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY. Headline 'The Credit Rating Upgrade to A+ with Stable Outlook by TRIS Rating' - a rating action, reported by the issuer.",
   contra="", review="YES",
   reason="No document. For a rating-action event the missing artifact is precisely the document that would establish the action, so nothing can be verified."),
}

rows = json.load(open(os.path.join(OUT, "_raw_checks.json"), encoding="utf-8"))
aud = pd.read_csv(AUD, encoding="utf-8-sig")
reg = pd.read_csv(os.path.join(REL, "FINAL_EVENT_REGISTRY.csv"), encoding="utf-8-sig")

led = []
for r in rows:
    eid = r["event_id"]
    f = F[eid]
    rg = reg[reg.event_id == eid].iloc[0]
    au = aud[aud.event_id == eid]
    au = au.iloc[0] if len(au) else None

    doc = None
    for c in r["candidates"]:
        if c.get("exists") and c["origin"] in ("LINEAGE", "PRIOR_AUDIT"):
            doc = c
            break
    if doc is None:
        for c in r["candidates"]:
            if c.get("exists"):
                doc = c
                break

    if doc is None:
        present, path, dec, act, match, fname, tchars, tstat = (
            False, "", "", "", "", "", None, "NO_ARTIFACT")
    else:
        present = True
        path = doc["path"]
        dec = doc["declared"]
        act = doc.get("actual", "")
        match = doc.get("match")
        fname = doc.get("filename_is_hash")
        tchars = doc.get("text_chars")
        tstat = "TEXT_LAYER" if (doc.get("text_chars") or 0) > 400 else "IMAGE_ONLY"

    method = {
        "SOURCE_CONFIRMED": "READ", "CONTRADICTED": "READ", "PARTIALLY_VERIFIED": "READ",
        "UNRESOLVED": "NOT_READ",
    }[f["cls"]]
    if tstat == "IMAGE_ONLY" and f["cls"] != "UNRESOLVED":
        method = "VISUAL_READ_OF_RENDERED_SCAN"
    elif tstat == "IMAGE_ONLY" and f["cls"] == "UNRESOLVED" and present:
        method = "VISUAL_ATTEMPT_ILLEGIBLE"

    led.append({
        "event_id": eid,
        "market": r["market"],
        "ticker": r["ticker"],
        "disclosure_date": r["event_date"],
        "canonical_root": r["canonical_event_id"],
        "family": r["family"],
        "focal_entity": r["focal_entity"],
        "instrument": r["instrument"],
        "disclosure_role": r["disclosure_role"],
        "underlying_event_validity_historical": r["underlying_event_validity"],
        "realization_status": r["realization_status"],
        "materiality_status": r["materiality_status"],
        "outcome_eligible": r["outcome_eligible"],
        "evidence_classification": f["cls"],
        "historical_evidence_tier_registry": r["evidence_tier"],
        "historical_evidence_class_prior_audit": (au.evidence_class if au is not None else None),
        "historical_impact_class_prior_audit": (au.impact_class if au is not None else None),
        "reference_price": r["reference_price"],
        "observation_count": (au.observation_count if au is not None else None),
        "mrl_full": r["mrl_full"],
        "rec_obs": r["rec_obs"],
        "censoring_status": (r["censor"] if pd.notna(r["censor"]) else "NOT_CENSORED"),
        "artifact_present": present,
        "artifact_path": path,
        "artifact_sha256_declared": dec,
        "artifact_sha256_actual": act,
        "sha256_match": match,
        "filename_equals_content_hash": fname,
        "text_layer_chars": tchars,
        "text_layer_status": tstat,
        "read_method": method,
        "document_provenance": f["prov"],
        "document_publication_date": f["doc_date"],
        "document_vs_event_date": f["rel"],
        "contradicting_statement": f["contra"],
        "evidence_basis": f["basis"],
        "manual_review_required": f["review"],
        "manual_review_reason": f.get("reason", ""),
    })

L = pd.DataFrame(led)
L.to_csv(os.path.join(OUT, "event_evidence_ledger.csv"), index=False)
print("ledger rows:", len(L))
print(L.evidence_classification.value_counts().to_dict())
print(L.groupby(["evidence_classification", "text_layer_status"]).size())
print(L.groupby(["evidence_classification", "artifact_present"]).size())
print("sha mismatches:", int((L.sha256_match == False).sum()), "| filename!=hash:", int((L.filename_equals_content_hash == False).sum()))
print("manual review:", int((L.manual_review_required == "YES").sum()))

# ---------------------------------------------------------------- workbook
den = pd.DataFrame([
    ("cohort_definition", "FINAL_EVENT_LEVEL_OUTCOMES.condition == FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS", 34),
    ("event_rows", "distinct event_id", int(L.event_id.nunique())),
    ("distinct_ticker_effective_session_pairs", "V9EVT-5928ab and V9EVT-770f share ticker/date/price/MRL", 33),
    ("markets", "Thailand 14, Vietnam 10, Indonesia 8, Malaysia 2", 4),
    ("distinct_tickers", "", int(L.ticker.nunique())),
    ("outcome_eligible_true", "registry outcome_eligible", int((L.outcome_eligible.astype(str).str.lower() == "true").sum())),
    ("censored_rows", "censor not null (BTS 2026-02-27 ADMINISTRATIVE_END)", int((L.censoring_status != "NOT_CENSORED").sum())),
    ("rows_with_rec_obs_missing", "", int(L.rec_obs.isna().sum())),
    ("artifact_present", "file exists on disk", int(L.artifact_present.sum())),
    ("artifact_absent", "", int((~L.artifact_present).sum())),
    ("sha256_verified", "content hash == declared hash AND == filename", int((L.sha256_match == True).sum())),
    ("sha256_failed", "", int((L.sha256_match == False).sum())),
    ("text_layer_readable", "non-whitespace text layer > 400 chars", int((L.text_layer_status == "TEXT_LAYER").sum())),
    ("image_only_no_text_layer", "0 non-whitespace chars from pypdf", int((L.text_layer_status == "IMAGE_ONLY").sum())),
    ("image_only_read_visually", "page images extracted from the PDF and read", int((L.read_method == "VISUAL_READ_OF_RENDERED_SCAN").sum())),
    ("image_only_still_unread", "", int((L.read_method == "VISUAL_ATTEMPT_ILLEGIBLE").sum())),
    ("events_with_readable_evidence_total", "text layer + visual read", int((L.text_layer_status == "TEXT_LAYER").sum() + (L.read_method == "VISUAL_READ_OF_RENDERED_SCAN").sum())),
    ("classification_SOURCE_CONFIRMED", "", int((L.evidence_classification == "SOURCE_CONFIRMED").sum())),
    ("classification_PARTIALLY_VERIFIED", "", int((L.evidence_classification == "PARTIALLY_VERIFIED").sum())),
    ("classification_UNRESOLVED", "", int((L.evidence_classification == "UNRESOLVED").sum())),
    ("classification_CONTRADICTED", "", int((L.evidence_classification == "CONTRADICTED").sum())),
    ("evidence_tier_registry_SOURCE_CONFIRMED", "release label, not this audit", int((L.historical_evidence_tier_registry == "SOURCE_CONFIRMED").sum())),
    ("evidence_tier_registry_SOURCE_SUPPORTED_INTERPRETATION", "", int((L.historical_evidence_tier_registry == "SOURCE_SUPPORTED_INTERPRETATION").sum())),
    ("evidence_tier_registry_UNRESOLVED", "", int((L.historical_evidence_tier_registry == "UNRESOLVED").sum())),
    ("prior_audit_text_layer_usable_true", "third-party claim re-verified", int((aud.text_layer_usable == True).sum())),
    ("prior_audit_text_layer_usable_false", "", int((aud.text_layer_usable == False).sum())),
    ("doc_published_same_day_as_event", "", int((L.document_vs_event_date == "same_day").sum())),
    ("doc_published_AFTER_event", "", int(L.document_vs_event_date.str.startswith("disclosure_").sum())),
    ("mrl_full_negative", "a negative full-horizon MRL", int((L.mrl_full < 0).sum())),
    ("mrl_full_positive", "rows whose own MRL is positive, i.e. not a failure on that metric", int((L.mrl_full > 0).sum())),
    ("rec_obs_equals_1", "single recovery observation", int((L.rec_obs == 1).sum())),
    ("reason_code_SOURCE_SUPPORTS_QUALIFYING_MATERIAL_CHANGE", "release label", 13),
    ("reason_code_SOURCE_FACTS_ESTABLISHED_MATERIALITY_OR_REALIZATION_UNRESOLVED", "release label", 14),
    ("reason_code_SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY", "release label = the seven no-artifact rows", 7),
    ("manual_review_flagged", "", int((L.manual_review_required == "YES").sum())),
], columns=["measure", "note", "value"])

evid = pd.DataFrame([
    ("TEXT_LAYER", "Born-digital or OCR'd text extracted by pypdf, non-whitespace > 400 chars", int((L.text_layer_status == "TEXT_LAYER").sum())),
    ("IMAGE_ONLY_READ_VISUALLY", "No text layer; page images extracted and read in this audit", int((L.read_method == "VISUAL_READ_OF_RENDERED_SCAN").sum())),
    ("IMAGE_ONLY_NOT_READ", "No text layer and rendered pages illegible/blank (KBC)", int((L.read_method == "VISUAL_ATTEMPT_ILLEGIBLE").sum())),
    ("NO_ARTIFACT", "No file in the release for this event", int((~L.artifact_present).sum())),
], columns=["evidence_status", "definition", "events"])

miss = L[~L.artifact_present][["event_id", "ticker", "market", "disclosure_date", "family",
                               "underlying_event_validity_historical", "reference_price",
                               "mrl_full", "rec_obs", "evidence_classification",
                               "manual_review_reason"]].copy()
miss.insert(0, "issue", "NO_ARTIFACT")
k = L[L.read_method == "VISUAL_ATTEMPT_ILLEGIBLE"][["event_id", "ticker", "market", "disclosure_date",
                                                    "family", "underlying_event_validity_historical",
                                                    "reference_price", "mrl_full", "rec_obs",
                                                    "evidence_classification", "manual_review_reason"]].copy()
k.insert(0, "issue", "IMAGE_ONLY_NOT_READ")
missing_artifacts = pd.concat([miss, k], ignore_index=True)

contra = L[L.evidence_classification.isin(["CONTRADICTED", "PARTIALLY_VERIFIED"]) &
           (L.contradicting_statement != "")][["event_id", "ticker", "market", "disclosure_date",
                                               "evidence_classification", "historical_evidence_tier_registry",
                                               "contradicting_statement", "manual_review_reason"]].copy()

with pd.ExcelWriter(os.path.join(READY, "final_34_events_audit.xlsx"), engine="openpyxl") as xl:
    L.to_excel(xl, sheet_name="event_ledger", index=False)
    evid.to_excel(xl, sheet_name="evidence_classes", index=False)
    missing_artifacts.to_excel(xl, sheet_name="missing_artifacts", index=False)
    contra.to_excel(xl, sheet_name="contradictions", index=False)
    den.to_excel(xl, sheet_name="denominators", index=False)
print("workbook written; contradiction rows:", len(contra))
