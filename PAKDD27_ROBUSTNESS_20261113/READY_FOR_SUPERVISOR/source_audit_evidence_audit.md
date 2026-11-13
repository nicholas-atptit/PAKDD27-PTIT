# Source-document evidence audit — 34-event `FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS` cohort

**Audit date:** 2026-11-13
**Target:** frozen release `K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`
**Cohort:** `FINAL_EVENT_LEVEL_OUTCOMES.condition == FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS` (34 rows, 34 distinct `event_id`)
**Access:** read-only. Nothing under `K:/VSEF NEW PAPER` was written. All outputs are under `K:/PAKDD27_ROBUSTNESS_20261113/`.
**Machine-readable companion:** `event_evidence_ledger.csv` (34 rows × 38 columns), `_raw_checks.json`, `_pass2.json`, `_pass3.csv`, `texts/` (verbatim extracted text), `_page_images/` (page images extracted from the scanned PDFs).

---

## 1. Verdict in one paragraph

Every one of the 27 documents that the release claims to have captured **does exist on disk and is byte-identical to its declared SHA-256** (27/27; the content hash also equals the file name, so the store is self-verifying). But document possession is not event verification: **7 events have no artifact at all**, **12 documents have no text layer**, and of those 12 I was able to read **11 by extracting the embedded page images and reading them visually** — one (KBC) is a blank/faint scan that cannot be read. Against the four questions asked: (a) 27/34 documents present; (b) 27/27 hashes match; (c) 15 have a machine-readable text layer and 11 more are legible only as page images; (d) **two documents explicitly state that the transaction did not require disclosure** (SCC, BTS 2026-02-27), and two TPIPL filings carry the issuer's own statement that the judgment has no material impact on its financial position. Final classification: **16 SOURCE_CONFIRMED, 8 PARTIALLY_VERIFIED, 8 UNRESOLVED, 2 CONTRADICTED.** No historical label was altered; both the release's label and the prior audit's label are carried in the ledger.

---

## 2. Method (so the claims above can be checked)

1. **Cohort construction.** Filtered `FINAL_EVENT_LEVEL_OUTCOMES.csv` on the stated condition; joined `FINAL_EVENT_REGISTRY.csv` on `event_id` for market, ticker, date, family, focal entity, instrument, disclosure role, underlying-event validity, realization and materiality status, canonical root, packet ids.
2. **Document resolution.** Three independent pointers were resolved per event: `SOURCE_TO_EVENT_LINEAGE.document_path`/`document_sha256`, the prior audit ledger's `document_path`/`document_sha256_declared`, and `FINAL_EVENT_REGISTRY.source_hash` + `underlying_source_hashes`. Paths were resolved relative to the release root; every existing candidate was hashed with SHA-256 and compared to (i) the declared hash and (ii) the file-name stem.
3. **Text layer.** `pypdf` 6.14.2 (pinned interpreter `…/env/pakdd2027-repro/Scripts/python.exe`) page-by-page `extract_text()`; HTML captures rendered to text by tag stripping. A document was called `TEXT_LAYER` only if the non-whitespace character count exceeded 400 — the image-only files return 0 non-whitespace characters (only newlines and page markers), which is why the earlier ledger's "0 chars" and my raw `len()` differ slightly.
4. **Reading image-only scans.** For the 12 PDFs with no text layer I extracted the embedded page images with `pypdf` (`page.images`) and read them visually. This is the decisive methodological difference from the prior audit, which recorded these as image-only and never read them.
5. **Contradiction scan.** Whole-text regex sweep for non-qualification markers in English, Thai, Vietnamese and Indonesian (`not required`, `does not fall under the disclosure requirement`, `below the threshold`, `ไม่เข้าข่าย`, `không thuộc đối tượng`, `tidak wajib dilaporkan`, …), every hit read in context. Four hits were substantive; the others were false positives (a website registration notice in the 6742 offer document; a drill-hole materiality exclusion in the Yancoal announcement; SCCC's statement that a *shareholders' meeting* was not required).
6. **Date reconciliation.** Document date extracted from the artifact and compared with the registry `event_date` / `effective_session`.
7. **Cross-checks.** Prior-audit claims (`document_sha256_match`, `text_layer_chars`, `text_layer_usable`, `observation_count`, `evidence_class`, `impact_class`, `headline_overlap_ratio`) re-computed or re-tested rather than trusted.

---

## 3. What is verifiable, measured

| Check | Result |
|---|---|
| Cohort rows | 34 (34 distinct `event_id`) |
| Distinct ticker × effective-session pairs | **33** — `V9EVT-5928ab…` and `V9EVT-770f8f…` (both TPIPL, 2025-08-21) share reference price 0.786757, `mrl_full` −0.195122 and `rec_obs` 13 |
| Markets | Thailand 14, Vietnam 10, Indonesia 8, Malaysia 2 |
| Documents present on disk | **27 / 34** |
| Documents absent | **7 / 34** |
| SHA-256 == declared hash | **27 / 27** |
| SHA-256 == file-name stem (store self-consistency) | **27 / 27** |
| Machine-readable text layer | **15 / 34** |
| Image-only (no text layer) | **12 / 34** |
| …of which read visually in this audit | **11** |
| …of which still unread (illegible scan) | **1** (KBC) |
| Events with *any* readable evidence | **26 / 34** (15 text + 11 visual) |
| Document dated **after** the event date | **2** (MAPI +40 d, 6742 +13…17 d) |
| Document dated the day **before** filing | 3 (CII 2024-08-15, SAB 2024-10-24, HAG 2024-12-30 — normal letter/filing offset) |
| Rows censored | **1** (`V9EVT-5f45fa…` BTS 2026-02-27, `ADMINISTRATIVE_END`, `rec_obs` missing) |
| Rows with positive `mrl_full` (i.e. not a loss) | **5** (INTP +1.87 %, LPB +0.32 %, CII 2024-08-15 +4.23 %, KBANK 2025-10-15 +0.59 %, MAPI +13.90 % — all with `rec_obs` = 1) |
| Release's own `reason_code` split | 13 `SOURCE_SUPPORTS_QUALIFYING_MATERIAL_CHANGE`, 14 `SOURCE_FACTS_ESTABLISHED_…_UNRESOLVED`, **7 `SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY`** |
| Release's own `evidence_tier` split | 2 `SOURCE_CONFIRMED`, 11 `SOURCE_SUPPORTED_INTERPRETATION`, **21 `UNRESOLVED`** |

### 3.1 The "10 image-only scans" figure is not reproducible

The brief refers to "the 10 image-only scans that were never read". **The count is 12, not 10** — 12 distinct content hashes return zero non-whitespace characters: PVD `0044533…`, KBC `b2471fa…`, SAB `0efb04a…`, HAG `6759c1c…`, CII `3b5aeb8…`, DHG `f388052…`, TPIPL `bbf5644…`, TPIPL `5dbf9ab…`, TPIPL `4429343…`, TPIPL `accdb73…`, KBANK `708cd19…`, KBANK `91ec6cd…`. No file in the release supports the number 10; the prior audit's own ledger shows 12 rows with `text_layer_chars == 0`. The 12 + 7 missing = 19 unreadable events, which reconciles exactly with that ledger's 15 `text_layer_usable == True`.

### 3.2 Prior-audit claims re-verified

* `document_sha256_match = True` for all 27 — **confirmed** independently.
* `document_sha256_actual` is not an independent measurement in that ledger: it is identical to the declared hash *and* to the file name, so the "match" is guaranteed by construction once the file exists. The check that carries information is the one done here — recomputing SHA-256 from the bytes.
* `text_layer_usable = False` for 12 events — **confirmed**, though my extraction returns 18–384 whitespace-only characters for 11 of them, so "0 chars" understates slightly; the substantive conclusion is unchanged.
* `evidence_class` `SOURCE_ARTIFACT_MISSING` for 7 events — **confirmed**; those are exactly the 7 rows whose registry `reason_code` is `SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY`.
* `headline_overlap_ratio` is not a usable identity test on this cohort: it is 0.000 for every Vietnamese, Indonesian and Thai scan (the registry headline is Vietnamese/Thai, the artifact text is absent or OCR-mangled), and 0.167 for INTP where the match is semantic but cross-language. It should not be read as evidence of mismatch anywhere in this cohort.

---

## 4. Per-event result

Legend — **SC** SOURCE_CONFIRMED · **PV** PARTIALLY_VERIFIED · **UN** UNRESOLVED · **CON** CONTRADICTED.
Full evidence strings, quotes and provenance are in `event_evidence_ledger.csv`.

| # | Ticker / market | Date | Historical label (release / prior audit) | This audit | Evidence actually read |
|---|---|---|---|---|---|
| 1 | SMGR / ID | 2024-08-14 | SOURCE_CONFIRMED / SOURCE_CONFIRMED | **SC** | PEFINDO rating summary, 14 Aug 2024: SMGR raised to idAAA/Stable from idAA+/Positive; SR Bond I & II to idAAA. Third-party rating publication, not an issuer exchange filing. |
| 2 | INTP / ID | 2026-05-21 | UNRESOLVED / retained-comparability | **PV** | Issuer IR page 21 May 2026: RUPSLB approved cancellation of 84.5 m treasury shares via capital reduction; also a *separate* Rp750 bn buyback plan. Authorisation only, no completion. |
| 3 | PVD / VN | 2024-01-18 | UNRESOLVED / image-only | **SC** | Scan read. Extraordinary disclosure 18/01/2024 re Decision 2156/QĐ-XPHC (29/12/2023). Decision p.2 read: fine VND 691,470,708 + tax VND 3,122,053,392 + late interest VND 370,215,718 = **VND 4,183,739,818** (reproduces the lineage figure exactly). |
| 4 | CII / VN | 2024-04-16 | UNRESOLVED / artifact-missing | **UN** | No artifact. Capital reduction at a wholly-owned subsidiary (Khu Bắc Thủ Thiêm). |
| 5 | KBC / VN | 2024-12-20 | UNRESOLVED / image-only | **UN** | File present and hash-verified, but the scan is blank/faint: p.1 letterhead + stamp only, p.2 blank **IMAGE_ONLY_NOT_READ**. |
| 6 | LPB / VN | 2024-03-26 | UNRESOLVED / readable | **PV** | OCR text, 3 pp: board resolution 25/3/2024 on LPBS share-purchase rights (20,009,000 shares @ VND 10,000 = VND 200,090,000,000). Numerals are OCR-degraded. |
| 7 | SAB / VN | 2024-10-24 | SSI / readable | **SC** | Scan read. SABECO notice 802/TB-BSG dated 23/10/2024: public tender offer for Saigon Binh Tây Beer Group shares. |
| 8 | REE / VN | 2024-09-06 | UNRESOLVED / artifact-missing | **UN** | No artifact — **and the headline is a regulator's letter about a tender dossier, not an M&A disclosure** (see §5.3). |
| 9 | HAG / VN | 2024-12-30 | UNRESOLVED / image-only | **SC** | Scan read. HAGL 33/24/CBTT-HAGL dated 29/12/2024: tax penalty Decision 3495/QĐ-XPHC-KG (23/12/2024) received 28/12/2024. No amount on the captured pages. |
| 10 | CII / VN | 2024-08-15 | UNRESOLVED / image-only | **SC** | Scan read. Notice 660/2024/CV-CII dated 14/08/2024: tender offer for 5,000,000 NBB @ VND 25,488; post-offer stake 59.52 %. |
| 11 | DHG / VN | 2024-12-04 | UNRESOLVED / image-only | **SC** | Scan read. Decision 2207/QĐ-XPHC (03/12/2024): VND 434,855,798 payable (VAT + PIT + penalties). |
| 12 | CII / VN | 2024-10-07 | UNRESOLVED / artifact-missing | **UN** | No artifact. Headline is a tender-offer **result** report (outcome notice) and is also CII's censoring boundary. |
| 13 | EXCL / ID | 2024-12-11 | SSI / readable | **SC** | 5-page issuer press release, Jakarta 11 Dec 2024: XL Axiata + Smartfren definitive merger agreement, IDR 104 tn EV. Not an IDX filing; conditional agreement. |
| 14 | 3816 MISC / MY | 2025-12-05 | SSI / readable | **SC** | Bursa announcement GA1-05122025-00050: Court of Appeal allowed GKL's appeals in part; award reduced USD 330,169,830.68 → USD 200,000,000; stay granted. |
| 15 | GGRM / ID | 2025-03-03 | UNRESOLVED / artifact-missing | **UN** | No artifact. Capital reduction of subsidiary PT Surya Kerta Agung. |
| 16 | TLKM / ID | 2024-06-26 | SSI / readable | **SC** | OJK material-fact report 26 June 2024 (POJK 31/2015): Brain Cipher ransomware on PDNS; TelkomGroup a consortium partner; 239 tenants affected. No issuer-specific financial effect. |
| 17 | **SCC / TH** | 2024-08-30 | **SOURCE_CONFIRMED** / SOURCE_CONFIRMED | **CON** | SET filing CSO S67-174 confirms the 44.48 % Fajar purchase (USD 652.42 m, 55.24 % → 99.72 %) **and states disclosure was not required** — see §5.1. |
| 18 | TPIPL / TH | 2025-08-21 | UNRESOLVED / image-only | **SC** | Scan read. Ref. Thor Hor 021/2568: Supreme Court judgment 1830/2568 (Case Sor Wor. 1/2560), backfill 1,220,559.82 t or pay THB 305,139,955. |
| 19 | KBANK / TH | 2024-12-02 | UNRESOLVED / image-only | **SC** | Scan read. Ref. ST. 0018/2024: KIV acquires 50.16 % of T2P Holdings; BoT conglomerate approval. |
| 20 | **BTS / TH** | 2026-02-27 | UNRESOLVED / image-only | **CON** | Ref. BTS 15033/2026 confirms the THB 160 m Westbridge acquisition **and states the transaction does not fall under the material-transaction disclosure requirement** — see §5.2. |
| 21 | KBANK / TH | 2025-10-15 | UNRESOLVED / image-only | **SC** | Scan read. Ref. ST. 0024/2025: share subscription to hold 50 %+1 of Atome (Thailand) via KIV. |
| 22 | MINT / TH | 2025-11-07 | SSI / readable | **PV** | Filing dated 7 Nov 2025 reports a **final award received 19 March 2025** (USD 21.72 m + THB 45,069 + costs) and non-payment; the award predates the event by 233 days. |
| 23 | MAPI / ID | 2026-05-08 | SSI / readable | **PV** | KSEI letter **dated 17 June 2026** (40 days after the event): 51 % acquired 8 May 2026 from PT Satya Mulia Gema Gemilang; MTO at Rp 1,550. |
| 24 | TPIPL / TH | 2025-08-21 | UNRESOLVED / image-only | **SC** | Scan read. Ref. Thor Hor 022/2568: judgments 1329-1330/2025; THB 3,782,684,911.20 and THB 293,748,811.20 alternatives. |
| 25 | TPIPL / TH | 2025-12-22 | UNRESOLVED / image-only | **PV** | Scan read. Judgment 3711/2568 read 17 Dec 2025, THB 1,498,082,820; **"no impact on the Company's normal operations or financial position"**; THB 479 m already provisioned in Q3 2025. |
| 26 | TPIPL / TH | 2025-06-26 | UNRESOLVED / image-only | **PV** | Scan read. Judgment 1328/2568 read 24 June 2025, THB 62,289,990; **"no material impact on the Company's normal operations or financial position"**. |
| 27 | AADI / ID | 2026-04-14 | SSI / readable | **PV** | Yancoal market release, 14 Apr 2026: SPA for 100 % of Kestrel Coal Group, up to US$2.4 bn; states "ACL is a subsidiary of PT Adaro Andalan Indonesia Tbk". Counterparty document only. |
| 28 | BTS / TH | 2024-07-26 | SSI / readable | **SC** | Ref. BTS 151011/2024: Supreme Administrative Court judgment ordering BMA/KTTC to pay the Green Line Extension 1–2 service debts plus MLR interest. |
| 29 | PTPP / ID | 2024-06-21 | UNRESOLVED / artifact-missing | **UN** | No artifact; residual row records `NOT_ATTEMPTED_HOST_ACCESS_BLOCK`. Headline is an IDX sanction on the issuer for report filing. |
| 30 | BJC / TH | 2026-02-02 | UNRESOLVED / artifact-missing | **UN** | No artifact. Headline is a *clarification* of an earlier MM Mega Market acquisition disclosure. |
| 31 | ADVANC / TH | 2024-07-12 | SSI / readable | **SC** | Ref. AIS-CP 010/2024: Supreme Administrative Court dismissed NT's appeal; THB 16,252 m claim concluded in AIS's favour. |
| 32 | 6742 YTL Power / MY | 2024-05-28 | SSI / readable | **PV** | Statutory offer document (57 pp) for the Ranhill MTO at RM 0.995, dated 10–14 June 2024 — 13–17 days after the event. |
| 33 | SCCC / TH | 2024-08-23 | SSI / readable | **SC** | Ref. SCCC No. 30/2024: board resolution to co-offer for LANNA (55.01 % @ THB 16.50) and TAE (69.11 % @ THB 0.84). |
| 34 | BCP / TH | 2024-09-30 | UNRESOLVED / artifact-missing | **UN** | No artifact. Headline is a TRIS rating upgrade to A+/Stable. |

---

## 5. The special-attention cases

### 5.1 SCC — CONTRADICTED as a qualifying primary disclosure (document retrieved ✓, transaction confirmed ✓)

`evidence/documents/cadfecd60441e77a04b7b290290cfedda7fe78c64c26284945821671322eb3a0.pdf`, 2 pp, 3,192 chars, hash verified. Page 1 (SCC letter CSO S67-174, 30 August 2024):

> "This transaction is equal to 1.75% of total assets stated in SCC consolidated financial statements as of June 30, 2024, and when combined with those in the past six months prior to the date of this transaction, the total size is 1.78%. **Thus, the disclosure of this transaction is not required pursuant to disclosure rule for the acquisition and disposition of assets.** This transaction is not a connected transaction."

Page 2 (SCGP letter CSO-SCGPS67-047, same date) repeats the formula at subsidiary level: 10.94 %, 12.51 % combined, "**the investment disclosure is not required** under the disclosure rule for the acquisition and disposition of assets."

So the file that the prior audit certified as `SOURCE_CONFIRMED` / `NO_IDENTIFIED_IMPACT` and the registry labels `strict_source_confirmed = True`, `source_qualifying_record = True`, `reason_code = SOURCE_SUPPORTS_QUALIFYING_MATERIAL_CHANGE` is a **voluntary notification whose subject matter the issuer itself declares non-disclosable**. What the document does establish without doubt is the underlying event: SCGP completed the purchase of an additional 44.48 % of PT Fajar Surya Wisesa for USD 652.42 m, moving from 55.24 % to 99.72 %. That part is solid; the "qualifying primary disclosure" premise is not. Anything in the paper that treats SCC as a sourced, qualifying material-change event needs rewording, not the other way round.

### 5.2 BTS 2026-02-27 — CONTRADICTED (same pattern, different issuer)

`evidence/documents/46d1385a77bd7189a4fd29657caef2c65b3e152e9cb12427d0db4e39a1c0e03d.pdf`, 1 p, hash verified:

> "…after considering the transaction size, **the transaction does not fall under the disclosure requirement** of the Notification of the Capital Market Supervisory Board No. TorJor. 20/2551 Re: Rules on Entering into Material Transactions Deemed as Acquisition or Disposal of Assets (as amended)…"

The acquisition itself (100 % of Westbridge Co. Ltd for THB 160,000,000) is confirmed. This row is also the cohort's **only censored observation** (`ADMINISTRATIVE_END`, `rec_obs` missing) and the smallest transaction value in the cohort — three independent reasons it should not carry the same weight as the rest.

### 5.3 CII — three rows, three different problems; no single "CII contradiction" exists

* `P2A32VN-dedcd74a…` (2024-08-15) — artifact present, read visually, and it is a genuine HOSE tender-offer filing: 5,000,000 NBB shares at VND 25,488, taking CII to 59.52 %. **No contradiction.** Caveat: this is an incremental purchase by an existing controller (≈54.5 % → 59.52 %), which is why the registry itself records `materiality_status = UNDETERMINED_EXISTING_CONTROL`.
* `P2A32VN-5379a84d…` (2024-04-16) and `P2A32VN-ec576e77…` (2024-10-07) — **no artifact**. The 10-07 row's headline is a tender-offer *result* report and it doubles as the censoring boundary of the 08-15 row.
* Therefore the prior "CII source contradiction" cannot be substantiated from this release: for one CII row the document supports the event, for the other two there is no document to contradict anything. What *is* documented is a structural problem — an outcome notice and an initial disclosure of the same tender are both counted as separate cohort events.

### 5.4 REE — UNRESOLVED, and the row is probably not the event it is labelled as

No artifact (packet HA-0257, no residual row, no bytes anywhere). More importantly, the registry headline for `P2A32VN-bb0ffbd…` is *"REE: Thông báo công văn của UBCKNN về hồ sơ đăng ký chào mua công khai cổ phiếu REE"* — the State Securities Commission's letter **about the registration dossier** for a tender offer. The actual Platinum Victory tender-offer disclosure is a **different** event, `P2A32VN-8a9873be…` (2024-09-05, packet HA-0285, document `032ff05a…` — which *does* exist in the release), and `bb0ffbd` is recorded as that event's censoring boundary. So the cohort's REE row is:
* labelled `FORMAL_MERGER_OR_TAKEOVER` on the strength of a regulator's administrative letter,
* measured from 2024-09-06 (session 2024-09-09), one day after the real tender announcement, and
* unsupported by any recovered document.

This is the most likely origin of the "REE contradiction" in earlier audits, and it is a labelling problem rather than a document-text contradiction.

### 5.5 The seven events with no recoverable artifact

| Packet | Event | Ticker | Headline (registry) | Registry reason_code |
|---|---|---|---|---|
| HA-0035 | `P2A32VN-5379a84d…` | CII | Capital reduction at a wholly-owned subsidiary | `SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY` |
| HA-0257 | `P2A32VN-bb0ffbd…` | REE | SSC letter on tender-offer dossier | `SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY` |
| HA-0055 | `P2A32VN-ec576e77…` | CII | Tender-offer result report | `SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY` |
| HA-0248 | `V9EVT-32d2d5a4…` | GGRM | Capital reduction of PT Surya Kerta Agung | `SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY` |
| HA-0191 | `V9EVT-de73de3e…` | PTPP | IDX sanction for report filing | `SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY` |
| HA-0234 | `V9EVT-e7e67abe…` | BJC | Clarification re MM Mega Market acquisition | `SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY` |
| HA-0091 | `V9EVT-fbd93fa4…` | BCP | TRIS rating upgrade to A+ | `SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY` |

(The brief lists "HA-055"; the release uses **HA-0055**.) All seven are internally flagged by the release as retained-only baselines; only PTPP has a residual record explaining *why* (host access blocked, exact original never obtained). For the other six there is no acquisition attempt on file at all. Three of the seven headlines describe documents that are not issuer-initiated material disclosures even in principle: a regulator's letter (REE), a listing sanction *against* the issuer (PTPP), and a clarification of an earlier disclosure (BJC).

### 5.6 The twelve image-only documents

Prior status: `text_layer_usable = False`, never read. Status now:

| Document | Ticker | Read? | Result |
|---|---|---|---|
| `0044533…` PVD | PVD | ✔ visual | Tax-penalty disclosure; decision page with VND 4,183,739,818 read too |
| `0efb04a…` SAB | SAB | ✔ visual | SBB tender-offer notice, 23/10/2024 |
| `6759c1c…` HAG | HAG | ✔ visual | Tax-penalty disclosure 29/12/2024 |
| `3b5aeb8…` CII | CII | ✔ visual | NBB tender offer, 14/08/2024 |
| `f388052…` DHG | DHG | ✔ visual | Tax penalty VND 434,855,798 |
| `bbf5644…`, `5dbf9ab…`, `4429343…`, `accdb73…` TPIPL | TPIPL | ✔ visual | Four SET filings on four Supreme Court judgments |
| `708cd19…`, `91ec6cd…` KBANK | KBANK | ✔ visual | T2P Holdings (2024-12-02) and Atome (2025-10-15) acquisitions |
| `b2471fa…` KBC | KBC | ✘ | **IMAGE_ONLY_NOT_READ** — p.1 letterhead/stamp only, p.2 blank |

### 5.7 MINT, MAPI, 6742 — document retrieved, but not the event-date disclosure

These three are the cases where "document retrieved" and "underlying event confirmed" diverge even though both are true. MINT's filing reports an award **received 19 March 2025** and disclosed 7 November 2025 (233 days). MAPI's KSEI letter is **dated 17 June 2026**, 40 days after the 8 May 2026 completion it reports, and is a depository communication rather than the issuer's disclosure. 6742's artifact is the **statutory offer document** dated 10–14 June 2024, so the 28 May 2024 announcement that the row is dated to is not in evidence. In all three the return window starts on the event date but the readable evidence post-dates it.

---

## 6. Release-integrity observations relevant to this audit

1. `SEAL_VERIFICATION.json` in the release records **`status: FAIL`** with `changed: ["README_REPRODUCE.md"]`. My own recomputation of all 1,072 manifest entries agrees: **1,071 byte-identical, 0 missing, 1 changed** (`README_REPRODUCE.md`, commentary only, +92 bytes, already logged as ISS-05 in the Phase-1 audit). No data, code or evidence file differs from the manifest. A sibling workstream's `release_integrity_note.md` documents that two registry CSVs were transiently rewritten by a pipeline re-run during this work and restored from the publication repository; the current bytes hash to the manifest, which my check independently confirms. Everything in this report was measured on those bytes.
2. **`evidence/DOCUMENT_PAGE_RENDER_INDEX.csv` indexes 958 page images that are not in the release.** All 958 paths (`evidence/pages/<sha>/page_00N.jpg`) are absent; `evidence/pages/` contains only 19 `CONTACT_SCANNED_*.jpg` sheets, and `SHA256SUMS.txt` lists only those 19. The index file itself is manifest-covered, so the release describes page renders it does not ship. Anyone relying on "all_pages_rendered = True" as evidence of visual coverage would be relying on a phantom index. The three contact sheets I inspected are thumbnails (8 per sheet) of *other* packets (HA-0023, HA-0028-era material), not of this cohort.
3. `evidence/text/<sha>.txt` sidecars exist for all 12 image-only documents but contain 16–365 bytes of whitespace and page markers — i.e. the absence of a text layer is faithfully recorded, not hidden.
4. The release's own registry assigns `evidence_tier = UNRESOLVED` to **21 of the 34** rows in this condition, and `reason_code = SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY` to 7. A condition named `FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS` therefore holds 7 rows with no source and 21 with an unresolved evidence tier by the release's own accounting. That is a labelling problem at the condition level, not a discovery of new bad rows.

---

## 7. What this audit does not establish

* **No OCR.** Reading image-only scans visually is reliable for identity, dates, subject and headline figures, and I quote verbatim; it is not a substitute for OCR on long numerical tables. LPB's OCR-derived text is explicitly marked unreliable for numerals.
* **No price/return recomputation from raw prices.** Reference price, `observation_count` and `mrl_full` are reported as they stand in the release. They are internally consistent: the prior audit's own recomputation from the price panel reproduces `observation_count` in 34/34, `t_bottom` in 34/34, `mrl_full` to 9.5e-17 and the reference price to 2.8e-14, and that ledger's `reference_precedes_event` / `path_starts_after_event` flags are True for all 34. For 29 of 34 rows `reference_date == event_date` (session = next trading day); the five exceptions use the prior session (EXCL 2024-12-10, GGRM 2025-02-28, MAPI 2026-05-07, PTPP 2024-06-20, BCP 2024-09-27). Whether that is the correct pre-event close belongs to the price-clock workstream, not this one.
* **No legal conclusion.** "Disclosure was not required" is the issuer's own assertion, quoted, not an adjudication that the assertion is correct under Thai rules.
* **No reclassification was performed.** The release and the prior audit keep their original labels in `event_evidence_ledger.csv`; my classification is an added column, not a replacement.

## 8. Recommended handling

1. **SCC and BTS 2026-02-27** should not be described in the paper as sourced, qualifying material-event disclosures. Either drop them from the headline failure sample or describe them as "issuer statements in which the issuer itself denies a disclosure obligation" — and note that BTS is also censored and the smallest transaction in the set.
2. **REE** should be relabelled: the row is a regulator's dossier letter, not an M&A disclosure, and the genuine tender-offer event (`P2A32VN-8a9873be…`, 2024-09-05, artifact present) is the defensible unit if REE is kept at all.
3. **The 7 no-artifact rows** should be reported separately as an unavailable-evidence block, not merged into a "source-supported" denominator.
4. **Report 33 distinct security-days, not 34**, because the two TPIPL 2025-08-21 rows share price, session, MRL and recovery window.
5. **Report the failure count from the metric actually used** — 29 of 34 rows have negative `mrl_full`; 5 rows (INTP, LPB, CII 2024-08-15, KBANK 2025-10-15, MAPI) are positive, all with `rec_obs` = 1.
6. Correct the "10 image-only scans" figure to **12**, and the "15 usable documents" figure to **26 events with readable evidence** if the visual reads are accepted, or keep 15 and label the other 11 as "read visually, not machine-readable".
