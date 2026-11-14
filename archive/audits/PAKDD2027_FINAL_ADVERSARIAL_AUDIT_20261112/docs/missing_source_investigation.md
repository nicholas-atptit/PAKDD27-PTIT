# Missing-source investigation — the seven S1 events

**Audit:** PAKDD2027 final adversarial audit
**Retrieval date:** 2026-11-12
**Scope:** the seven events in `PAKDD2027_AUDIT_20261112/events_requiring_manual_review.md` §S1 — no source
artifact, `source_urls` null, no `SOURCE_TO_EVENT_LINEAGE` row.
**Outputs:** `outputs/sources/missing_source_investigation.json`, `outputs/sources/evidence_matrix_34.csv`,
captured primary documents in `outputs/sources/captured/`.

---

## Bottom line

**All seven were genuinely verified.** Every one now has a primary document that was downloaded, opened and
read. No event was closed on price movement, on a ticker appearing in a listing, or on a news aggregator
mention.

Three of the seven are **byte-identical (SHA-256) to `ATTACHMENT_SHA256` values the frozen P2/V9 registry
already declared** for those packets. The release recorded the hash of a document it never shipped. The files
existed in the authors' pipeline and were dropped from the seal.

But recovering the sources **contradicts the registry on event design for five of the seven**, and the
contradictions run in one direction: these filings are too late, too procedural, or too indirect to be the
primary shock the cohort claims.

| # | Ticker | Packet | Document recovered | Status | Contradiction |
|---|--------|--------|--------------------|--------|---------------|
| 1 | CII | HA-0035 | 380/2024/CV-CII, 15/04/2024 | VERIFIED | YES (date, focal entity) |
| 2 | REE | HA-0257 | 258/CĐL.2024, 06/09/2024 + SSC 5480/UBCK-QLCB | VERIFIED | YES (follow-up, role) |
| 3 | CII | HA-0055 | 733/2024/CV-CII, 04/10/2024 | VERIFIED | **YES — most serious** |
| 4 | GGRM | HA-0248 | IDX E0001/GG-30/III-25, 03/03/2025 | VERIFIED | YES (focal entity) |
| 5 | PTPP | HA-0191 | IDX Peng-S-00020/BEI.PLP/06-2024, 19/06/2024 | VERIFIED | YES (materiality) |
| 6 | BJC | HA-0234 | CGD 003/2026, 02/02/2026 | VERIFIED | **YES — follow-up, not M&A** |
| 7 | BCP | HA-0091 | SET 12000/022/2024 + TRIS 168/2024, 30/09/2024 | VERIFIED | PARTIAL (framing only) |

Count: **7 verified, 0 unresolved.** But **only 2 of 7** (CII HA-0035, PTPP HA-0191) survive with their
registry classification recognisably intact as an initial issuer-level event, and both still need date or
focal-entity corrections. Two earlier "blocked" conclusions are now obsolete — see §3.

---

## 1. Local evidence was exhausted first, and it was not empty

Before any public search I swept the sealed release, the wider repository, `_RECOVERY`, `data`,
`research_data`, `external` and `reviewer_remediation_submission66` for each packet ID, each event ID, and
distinctive headline strings.

Confirmed absent from `PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`:

- no row in `evidence/DOCUMENT_MANIFEST.csv` for any of the seven packet IDs (parsed all 86 rows; the packet
  set contains no `HA-0035/0257/0055/0248/0191/0234/0091`);
- no row in `SOURCE_TO_EVENT_LINEAGE.csv` (parsed all 117 rows; none of the seven event IDs appears);
- no file in `evidence/documents/` or `evidence/acquisition/`;
- no entry in `evidence/ADDITIONAL_PUBLIC_DISCLOSURE_INTAKE.csv` or `evidence/ISSUER_ROUTE_INSPECTION.csv`;
- of the seven, only HA-0191 has an exposure-register row (`SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv`).

**The one substantive local find** was in a *staging* copy of the registry outside the sealed release:

`_RECOVERY/staging/paper2_final_submission/P2_FINAL_PRIMARY_REGISTRY.csv`

For the three Vietnam packets this file carries `A32_SOURCE_RECORD_SHA256` **and** `ATTACHMENT_SHA256`
values. Those hashes are what allowed the recovered public files to be authenticated rather than merely
believed:

| Packet | Declared `ATTACHMENT_SHA256` | Recovered file | Match |
|---|---|---|---|
| HA-0035 | `a5ac5c2af9722b8c57f0482bb7af486a91eaded94a5cce8b315f150ceb026a77` | CII_HA-0035_hose_1579380.pdf | **identical** |
| HA-0257 | `ca7dd1a4152ad27b5bd307ff5e90ebd21f8c47d935d021dec36c236edf90fb62` | REE_HA-0257_stockbiz_1644197.pdf | **identical** |
| HA-0055 | `79dab5721023e3efbc738775faecffa1d564df1cd2e4fae32f6963f11f784e84` | CII_HA-0055_cafef_071024.pdf | **identical** |

None of those three files was present anywhere in the repository. The registry knew the documents existed,
recorded their hashes, and the seal omitted the bytes. That is a **sealing defect, not an evidence defect**.

---

## 2. Route findings — what actually works

Two prior conclusions in the release were wrong, and one was right but has since expired.

- **IDX is no longer blocked.** The release logs the PTPP sanction as
  `NOT_ATTEMPTED_HOST_ACCESS_BLOCK` on "HTTP 403 / Cloudflare". Both exact URLs recorded in
  `SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv` today return **HTTP 200** `application/pdf`. The documented
  block was a point-in-time WAF condition, not a permanent access control. The PTPP document had never been
  read by anyone in the pipeline.
- **HOSE's own JSON APIs are dead** — `api.hsx.vn/v1/...` and `www.hsx.vn/api/Listed/GetNews` both return
  **404**. Direct enumeration of `staticfile.hsx.vn` paths for 2024 filings also failed. But HOSE filings
  survive **verbatim** on the StockBiz HOSE mirror (`web.stockbiz.vn/Handlers/DownloadAttachedFile.ashx`),
  which is how two of the three Vietnam documents were recovered with hashes matching the registry.
- **IDX has a usable JSON API**:
  `https://www.idx.co.id/primary/ListedCompany/GetAnnouncement?kodeEmiten=<TICKER>&emitenType=s&indexFrom=0&pageSize=200`
  returns announcements with titles, timestamps and attachment arrays. This is the reliable route for IDX.
- **SET's JSON search APIs return HTTP 403 (Incapsula)**, but HTML `newsdetails?id=…&symbol=…` pages and the
  `weblink.set.or.th/dat/news/…` PDF paths are publicly fetchable. Discovery via HTML, retrieval via weblink.
- **trisrating.com returns HTTP 403** to direct fetch. The TRIS report was obtained from the issuer's IR
  mirror of the identical document, which is the correct primary-creator copy anyway.

---

## 3. Event-by-event

### 3.1 CII — `P2A32VN-5379a84dc546a24c12677662`, packet HA-0035 — **VERIFIED**

**Document:** CII extraordinary disclosure **No. 380/2024/CV-CII dated 15/04/2024**, titled *CÔNG BỐ THÔNG
TIN TRÊN CỔNG THÔNG TIN ĐIỆN TỬ*, disclosure-type box **"Bất thường"** (extraordinary) ticked, signed by
Tổng Giám Đốc **Lê Quốc Bình** with company seal. Page 1/1, image-only scan (Creator `VersaLink B7035`,
embedded date `D:20240415022744-07'00'`).

**Content:** on 15/04/2024 the CII Board issued **Resolution No. 81/NQ-HĐQT** (2022–2027 term) approving a
reduction of charter capital at **Công ty TNHH MTV Khu Bắc Thủ Thiêm** (100%-owned subsidiary) from
**VND 1,500 billion to VND 1,265 billion**; CII's ownership percentage in the subsidiary is unchanged.

**Sources read:** issuer page `cii.com.vn/thay-doi-von-dieu-le-tai-cong-ty-khu-bac-thu-thiem.html` (links the
original at `drive.google.com/file/d/19XYHAptpGnwGeKx8WD0zYWGshgaU3aw7`); the Drive PDF itself; and the
StockBiz HOSE-mirror copy `NewsID=1579380`. The Drive and StockBiz copies are **byte-identical**
(`a5ac5c2a…a77`) — two independent hosts, one byte stream — and that hash equals the registry's declared
`ATTACHMENT_SHA256`.

**Contradictions:** (1) **Date.** The registry uses 2024-04-16; the document is dated 15/04/2024 and
internally references 15/04/2024. 2024-04-16 is the HOSE dissemination timestamp (StockBiz: *"Nguồn tin:
HOSE | 16/04/2024 8:34:00 SA"*). The registry date is a publication date, not the event date. (2) **Focal
entity.** The capital reduction is at a subsidiary; **CII's own share capital is untouched**. The registry's
`focal_entity = ISSUER`, `instrument = SHARE` describes the discloser, not the entity whose capital moved.
(3) **Realization** is supported: *"đã ban hành Nghị Quyết số 81/NQ-HĐQT … thông qua việc giảm vốn điều
lệ"* establishes a realised board decision, not a proposal.

**Assessment:** the cleanest of the seven. A genuine initial extraordinary disclosure of a realised board
resolution. `disclosure_role = UNRESOLVED` is closable as `INITIAL_DISCLOSURE`; the date and focal-entity
fields need correction.

---

### 3.2 REE — `P2A32VN-bb0ffbd67ddbf1349c31de17`, packet HA-0257 — **VERIFIED**

**Document:** REE disclosure **No. 258/CĐL.2024 dated 06/09/2024**, signed by Phó Tổng Giám Đốc
**Nguyễn Ngọc Thái Bình**, digitally signed `6/9/2024 13:27:32`. Two pages: page 1 is the REE notice, page 2
is **the SSC letter itself**.

REE states it received on 05/09/2024 document **No. 5480/UBCK-QLCB dated 27/08/2024** from the State
Securities Commission *"về hồ sơ đăng ký chào mua công khai cổ phiếu REE của cổ đông Platinum Victory Pte.
Ltd."*

**What the SSC letter actually says** (read, page 2 — this was previously unknowable): it is a
**receipt/acknowledgement, not an approval and not a request for amendment**. UBCKNN confirms it received
Platinum Victory's tender-offer registration dossier **No. 04/2024/PVPL dated 09/8/2024**, notes it has
published on its website that the dossier is **complete**, records that Platinum Victory registered to buy
**4,000,000 REE shares**, reminds the offeror of Decree 155/2020/NĐ-CP obligations including result reporting,
and closes *"UBCKNN thông báo để Platinum Victory được biết và thực hiện"*. Signed by Vụ trưởng
**Khương Tiến Hùng**.

**Source:** `web.stockbiz.vn/News/2024/9/6/1644197/…` (HOSE-sourced), PDF via
`DownloadAttachedFile.ashx?NewsID=1644197`; SHA-256 `ca7dd1a4…fb62` = the registry's declared
`ATTACHMENT_SHA256`.

**Contradictions:** (1) **REE is the target, not the offeror.** Platinum Victory Pte. Ltd. (Singapore, UEN
201115401R) is the offeror. The registry's `focal_entity = ISSUER` and family `FORMAL_MERGER_OR_TAKEOVER`
treat REE as the event subject; REE is a passive target issuer making a receipt disclosure about a third
party's offer. (2) **Follow-up, not initial.** The initial offer disclosure was **05/09/2024** — packet
**HA-0285**, already in the release with URL
`staticfile.hsx.vn/Uploads/News/37c494f01ec1422c9c8e29864383feab/…`. I rendered and read that document: it
is Platinum Victory's offer disclosure for 4,000,000 REE shares at **VND 80,000/share**, replacing
disclosures dated 3 Jul, 17 Jul and 31 Jul 2024. This 06/09 filing is the *next day's* procedural notice,
superseded again on 2024-10-23 by the result report (HA-0009). (3) **Realization.** The document establishes
only that a dossier was accepted as complete — **not that any shares were acquired**. Nothing here realizes
a transaction. A receipt notice inside an already-public offer process, published one day after the offer
itself, is weak support for a primary shock.

---

### 3.3 CII — `P2A32VN-ec576e7720abbb530c12c28a`, packet HA-0055 — **VERIFIED, most serious contradiction**

**Document:** CII report **No. 733/2024/CV-CII dated 04/10/2024**, titled *"BÁO CÁO KẾT QUẢ ĐỢT CHÀO MUA
CÔNG KHAI — CỔ PHIẾU CÔNG TY CỔ PHẦN ĐẦU TƯ NĂM BẢY BẢY (NBB)"*, addressed to UBCKNN. 3 pages, scanned by
`Brother Scanner System ADS-2200` on 2024-10-04.

**Result figures read:** offered 5,000,000 NBB shares (4.99% of 100,159,795 outstanding); **5,520,334 shares
registered to sell by 34 investors**; **5,000,000 shares actually bought from 34 investors**; price
**VND 25,488/share**; offer closed **01/10/2024**; CII + related persons **54,637,632 shares (54.55%) before
→ 59,637,632 shares (59.54%) after**; funding VND 127,440,000,000.

**Source:** `cafef1.mediacdn.vn/download/071024/cii-bao-cao-ket-qua-dot-chao-mua-cong-khai-co-phieu-nbb-0.pdf`,
SHA-256 `79dab572…4e84` = the registry's declared `ATTACHMENT_SHA256`. A second, differently-scanned copy
from CII's own site (`cde0527c…f3dd`) corroborates.

**Contradiction — this is the one that matters.** The document is unambiguously a **result/outcome report**
of a *completed* tender, not an initial disclosure. The acquisition was announced on **14/08/2024** — packet
**HA-0050**, CII notice **No. 660/2024/CV-CII**, *"THÔNG BÁO CHÀO MUA CÔNG KHAI"*, which I also read from the
release renders: same 5,000,000 shares, same VND 25,488 price, offer window 19/08–01/10/2024. So:

- the causal shock precedes this filing by roughly **eight weeks**;
- this filing **reports the realised outcome** of that shock;
- dating the event 2024-10-07 and labelling it `INITIAL_DISCLOSURE` builds the event on the
  *outcome announcement*. That is a look-at-the-outcome problem, not merely a metadata slip.

Secondary points: the document is signed **04/10/2024**, not 07/10; the **traded instrument is NBB**, a
different listed issuer, with CII as acquirer — a CII-share reaction to CII buying NBB stock is an
acquirer-side reaction, not a target reacting to its own disclosure.

**Assessment:** realisation is now documented as **REALIZED** — but as a realised outcome announced after the
fact, which is the opposite of a forward-looking initial shock. If the cohort requires `INITIAL_DISCLOSURE`,
this event should be **re-rooted to HA-0050 (2024-08-14/15) or excluded**.

---

### 3.4 GGRM — `V9EVT-32d2d5a4f16fe977b69364a3`, packet HA-0248 — **VERIFIED**

**Document:** IDX announcement **No. E0001/GG-30/III-25, published 2025-03-03T15:34:24** — **the exact
timestamp the registry records**, so this is provably the same record. Two attachments: the IDX
material-information form, and the issuer's letter **"Keterbukaan Informasi Pengurangan Modal PT Surya Kerta
Agung"**, dated Jakarta **3 Maret 2025**, addressed to Kepala Eksekutif Pengawas Pasar Modal, OJK.

**Content read:** event date **28 Februari 2025**; GGRM holds **99.99%** and PT Surya Duta Investama
**0.01%** of PT Surya Kerta Agung ("SKA"); the shareholders resolved to reduce SKA's **authorised capital
from Rp 8,000,000,000,000 to Rp 300,000,000,000** and its **issued and paid-up capital from Rp
8,000,000,000,000 to Rp 109,144,000,000**. The headline matches the registry exactly — *"Capital Reduction of
PT Surya Kerta Agung"* is the official English title in the IDX form.

**Source:** IDX JSON API for GGRM (93 announcements), filtered to this one; both PDFs downloaded
(`9a6f4877…0e3c`, `cb4dfd49…024e`).

**Contradictions / qualifications:** (1) **Focal entity.** The reduction is at a **99.99%-held subsidiary**;
GGRM's own issued capital is unchanged. The affected instrument is the subsidiary's, which is unlisted. (2)
**Date.** The event date is 28/02/2025 (the shareholders' resolution); 2025-03-03 is the disclosure date. (3)
**Realization** is supportable — *"telah memutuskan untuk melakukan pengurangan modal"* is a realised
shareholder decision — but it is balance-sheet housekeeping at a subsidiary, and **the letter asserts no
operational, legal or financial impact**. The `POTENTIALLY_MATERIAL` / primary-shock classification is not
corroborated by anything in the document. (4) It is filed under the **catch-all** category *"Informasi atau
Fakta Material Lainnya"* — a disclosure obligation, not an exchange materiality determination.

---

### 3.5 PTPP — `V9EVT-de73de3e0186b47cd603b2c4`, packet HA-0191 — **VERIFIED**

This is the one case where the recorded blocker was **real**, and it has since **lifted**. Both exact URLs
in `SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv`, logged `NOT_ATTEMPTED_HOST_ACCESS_BLOCK` on "IDX 403 /
Cloudflare", today return **HTTP 200** `application/pdf`.

**Document:** IDX Exchange Announcement **No. Peng-S-00020/BEI.PLP/06-2024, dated 19 Juni 2024**, signed by
**Kukuh Wicaksono** (P.H. Kepala Divisi Peraturan dan Layanan Perusahaan Tercatat), Vera Floarida and Lidia
M. Panjaitan. Indonesian title *"PENGUMUMAN Sanksi Penyampaian Laporan Mengenai Kesiapan Dana Untuk
Pelunasan Efek"*; the bilingual attachment carries the exact English title in the registry, *"Sanction for
Other Than Late Filing of Financial Report"*.

**Substance — established for the first time:** the sanction is a **FIRST WRITTEN WARNING** (*Peringatan
Tertulis Pertama*), type **SP1**, **FINE AMOUNT Rp 0 (zero)**, imposed jointly on **PTPP and PT Permodalan
Nasional Madani (PNMP)** for late submission of the Debt Securities Repayment Fund Readiness Report
(*Laporan Kesiapan Dana*) under IDX Rule I-E point IV.2.11 and Rule I.A.6 point A.3. Series **PTPP03ACN1**
and **SMPTPP01ACN1** matured 2 July 2024, reporting deadline 7 June 2024, actually submitted **10 June 2024 —
three days late**.

**Contradictions:** (1) **Materiality.** The registry rated this `POTENTIALLY_MATERIAL` with MRL −0.2887. The
document establishes the **mildest available sanction**: a first written warning with a **zero rupiah fine**
for a **three-day administrative delay** in a debt-service-funding report, co-issued against an unrelated
issuer. Nothing in the document supports material impact. (2) **Subject mismatch inside the document.** The
IDX form header says the violation category is *"Keterlambatan Laporan Keuangan"* (late financial report) and
the English page repeats *"Late Filing of KI"*, but the body and the *"Other Information"* field make clear
the actual violation is late submission of the **debt repayment-fund-readiness report, not the financial
statements**. The registry headline inherits the misleading IDX form label. (3) **Entity scope.** The
sanction is joint (PTPP **and** PNMP), so it is not a PTPP-specific event. (4) **Date.** The announcement is
dated **19 Juni 2024**; the registry uses 2024-06-21, which is the IDX publication timestamp. (5)
**Realization** holds: *"Bursa mengenakan sanksi"* — the Exchange imposes it.

**Assessment:** the previously-unknowable sanction type and fine are now known, and they are **routine
administrative censure**. This event should not be carried as a materially-impactful regulatory shock.
Whether a zero-fine first warning for a three-day debt-report delay belongs in a primary-shock cohort at all
is now a judgement the document makes possible.

---

### 3.6 BJC — `V9EVT-e7e67abe63815e516bb9906e`, packet HA-0234 — **VERIFIED, follow-up confirmed**

**Document:** SET news id **100985300**, headline **verbatim as the registry**, *Date/Time 02 Feb 2026
20:12:00*, source BJC. The PDF is BJC letter **ref. CGD 003/2026 dated February 2, 2026**, subject
*"Clarifying additional information regarding the acquisition of all shares of TCC Land International
(Singapore) Pte. Ltd. (MM Mega Market Vietnam)"*, signed by directors **Thirasakdi Nathikanchanalab** and
**Thapanee Techajareonvikul**.

**The registry's own warning was right.** The document describes itself as a clarification and explicitly
refers back: *"…according to the information the company disclosed to the Stock Exchange on December 17,
2025"*. So **2026-02-02 is not the initial disclosure**. The root is **2025-12-17**, which is
`V9EVT-d042900187ec4565df4c963d` — the registry's own `previous_primary_event_id`. I retrieved and read that
too (SET id 100503100): *"The Resolutions of the BOD regarding the Acquisition of All Shares in TCC Land
International (SG) Pte. Ltd., Appointment of an IFA, the Determination of the Record Date … EGM No.1/2026"*.

**Worse for the classification than a mere follow-up:** the 2026-02-02 document contains **no new
transaction terms**. It discloses a **deleveraging plan** in response to investor questions about post-deal
leverage — indicative acquisition value **~THB 22,500m**, pro-forma **Net Debt/EBITDA ~8.2x**, plan to sell
**33 unutilised land parcels** (~THB 10,000m appraised), expected gain ~THB 3,000m, debt repayment capacity
~THB 8,000–9,000m, post-disposal leverage ~7x. It states the acquisition will close **only after** the land
disposals complete, and that *"the above figures and plans are preliminary estimates … and may change"*.

So as an event it is (a) a **follow-up**, (b) about **financing/deleveraging** rather than the acquisition
itself, and (c) **explicitly preliminary and conditional**. `INITIAL_DISCLOSURE` is wrong on the document's
own words, and `M_AND_A` is a poor family fit for a disclosure whose content is a funding plan.

---

### 3.7 BCP — `V9EVT-fbd93fa4885bf6c5e37fe5a8`, packet HA-0091 — **VERIFIED, framing caveat only**

**Two primary sources read.**

(a) **SET filing**, news id **91382400**, headline verbatim as the registry, *Date/Time 30 Sep 2024
12:30:00*, source BCP: letter **ref. 12000/022/2024 dated September 30, 2024**, signed by CFO **Phatpuree
Chinkulkitnivat** — *"on September 30, 2024, TRIS Rating Co., Ltd. ('TRIS') upgraded the Company's credit
rating from 'A' to 'A+' with a 'Stable' outlook"*, pointing to `trisrating.com/files/3017/2766/0685/BCP168-e.pdf`.

(b) **The rating creator's own release**: TRIS Rating report **No. 168/2024 dated 30 September 2024** —
*"TRIS Rating upgrades the company rating on Bangchak Corporation PLC (BCP) and the ratings on its
outstanding senior unsecured debentures to 'A+' from 'A'. TRIS Rating also upgrades the rating on BCP's
subordinated capital debentures to 'A-' from 'BBB+'. The rating outlook is 'stable'."* Rating history shows
the prior company rating "A" dated 31/08/23.

**Date, issuer, direction and outlook all match the registry.** No factual error, no fabrication.

Two framing points, not factual contradictions. (1) The upgrade covers **three instruments at two notches** —
company rating and senior unsecured A→A+, hybrid BBB+→A−. A single "A+" label conflates them, understating
the hybrid uplift. (2) **Event-design caveat, exactly as the audit file predicted**: this is a **rating
creator's action relayed by the issuer same-day**, not an issuer-initiated corporate event. There is no
issuer decision, no transaction, no forward-looking corporate commitment. The information content was
released by TRIS at 12:30 ICT. The "primary shock" framing is weakest here — consistent with the release's
own treatment of the SMGR/PEFINDO precedent as `OUTSIDE_ORIGINAL_EXCHANGE_DISCLOSURE_FRAME`.

---

## 4. What this means for the paper

1. **The S1 defect was a sealing defect, not an evidence defect.** The three Vietnam documents were in the
   pipeline with recorded hashes. Fixing the seal is a packaging task.
2. **Fixing the seal converts seven unknown events into five documented event-design problems.** The
   cohort's `disclosure_role` and event-date fields are wrong for HA-0055 (result not initial), HA-0234
   (clarification not initial, and not really M&A), HA-0257 (procedural receipt, target not offeror) and
   HA-0191 (routine zero-fine censure, mislabelled). HA-0035 and HA-0248 need focal-entity/date corrections
   because the affected capital is a subsidiary's.
3. **Two events carry the least defensible shock framing in the cohort:** HA-0055 (event dated to the
   *outcome* announcement of a shock eight weeks earlier) and HA-0091 (a rating agency's action, no issuer
   decision). Both should be re-rooted to the true initial event or excluded, with the choice disclosed.
4. **The PTPP `POTENTIALLY_MATERIAL` label cannot survive a zero-fine first warning for a three-day debt
   report delay.** Whatever the price path did, the document does not describe a material event.
5. **A reliability note on the release's own blocker log:** one recorded block (IDX 403) was transient and
   has expired; the other (HOSE API) is real but bypassable. Conclusions of "inaccessible" in the release
   should be re-tested before being carried forward as permanent.

---

## 5. Method notes and limits

- Every status in this report rests on a file that was downloaded and opened. Every hash is computed from
  bytes held locally in `outputs/sources/captured/`.
- Six of the seven documents are **image-only scans**. They were read by rendering to PNG
  (`pdftoppm`) and reading the page image; the transcriptions quoted above are what the page shows. Where a
  figure could not be read out of the document it is not asserted.
- **Secondary reporting was used only for corroboration, never as the source of record** — and in the event
  the primary filings were all obtained, so no finding depends on CafeF, StockBiz, Kontan, Bangkok Post or
  any other outlet. StockBiz is used as a *transport* for HOSE-originated filings, which is legitimate
  because the delivered bytes hash-match the exchange-era copies declared in the registry.
- **Not claimed:** I did not confirm that any of these documents was the *exact* record the sampling frame
  drew, beyond the three hash matches and the one exact-timestamp match (GGRM). For REE, CII-HA-0055, PTPP,
  BJC and BCP the recovered document matches the registry's headline, date and issuer, which is strong but
  not the same as byte-identity with the sampled artifact.
- **Open, not closed by this work:** the ten S2 image-only packets outside the S1 set. They have artifacts on
  disk whose hashes verify but whose content was not read here.
