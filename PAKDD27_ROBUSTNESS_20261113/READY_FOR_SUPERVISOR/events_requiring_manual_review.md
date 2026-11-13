# Events requiring manual review

24 of the 34 cohort events carry an open question that a human must settle before the paper's
source claim can be restated. 16 events are `SOURCE_CONFIRMED`; 10 of those are clean and are
not listed here, the other 6 are listed under P4 only so their caveat survives into a methods
appendix. Full evidence strings, verbatim quotes and hashes are in
`source_audit/event_evidence_ledger.csv` and `source_audit/evidence_audit.md`.

Priority: **P1 = the paper's wording is currently contradicted by its own document**; **P2 = no readable evidence exists**; **P3 = evidence exists but supports less than the label says**; **P4 = event confirmed, caveat only**.


## P1 — contradicted by the retrieved document

The document was found, hashed and read, and its own text is inconsistent with treating the row as a qualifying primary disclosure.

### BTS 2026-02-27 — `V9EVT-5f45fa1a661f2469d4dee7c3`

| field | value |
|---|---|
| market / family | Thailand / M_AND_A |
| canonical root | `V9EVT-5f45fa1a661f2469d4dee7c3` |
| focal entity / instrument | ISSUER_AS_ACQUIRER / TARGET_EQUITY |
| disclosure role | INITIAL_DISCLOSURE |
| underlying-event validity (release) | UNRESOLVED |
| evidence tier (release) | UNRESOLVED |
| prior-audit class | RETAINED_COMPARABILITY_POLICY_UNDERLYING_UNRESOLVED_SOURCE_READABLE |
| this audit | **CONTRADICTED** |
| artifact | evidence/documents/46d1385a77bd7189a4fd29657caef2c65b3e152e9cb12427d0db4e39a1c0e03d.pdf |
| sha256 match | True |
| text layer | TEXT_LAYER (READ) |
| document date | 2026-02-27 (same_day) |
| reference price / obs / MRL / censor | 2.380000114440918 / 60 / -0.1638655824164904 / ADMINISTRATIVE_END |

**Statement in the document:**

> 'In addition, after considering the transaction size, the transaction does not fall under the disclosure requirement of the Notification of the Capital Market Supervisory Board No. TorJor. 20/2551 Re: Rules on Entering into Material Transactions Deemed as Acquisition or Disposal of Assets (as amended) and the Notification of the Board of Governors of the Stock Exchange of Thailand ... B.E. 2547 (2004) (as amended).'

**Why it needs review:** Artifact states the transaction does not fall under the material-transaction disclosure requirement. Also the only censored row in the cohort (ADMINISTRATIVE_END, rec_obs NaN) and the smallest transaction (THB 160m).

**What the document does establish:** 1-page SET filing BTS 15033/2026 dated 27 February 2026: acquisition of 100% of Westbridge Company Limited for approximately THB 160,000,000 (1,600,000 shares, par THB 100), funded from working capital; Westbridge becomes a subsidiary. Underlying transaction confirmed.

### SCC 2024-08-30 — `V9EVT-4970a229a04857c62fc91253`

| field | value |
|---|---|
| market / family | Thailand / M_AND_A |
| canonical root | `V9EVT-4970a229a04857c62fc91253` |
| focal entity / instrument | ISSUER_VIA_OPERATING_SUBSIDIARY / TARGET_EQUITY |
| disclosure role | INITIAL_DISCLOSURE |
| underlying-event validity (release) | VALID |
| evidence tier (release) | SOURCE_CONFIRMED |
| prior-audit class | SOURCE_CONFIRMED |
| this audit | **CONTRADICTED** |
| artifact | evidence/documents/cadfecd60441e77a04b7b290290cfedda7fe78c64c26284945821671322eb3a0.pdf |
| sha256 match | True |
| text layer | TEXT_LAYER (READ) |
| document date | 2024-08-30 (same_day) |
| reference price / obs / MRL / censor | 217.84194946289065 / 424 / -0.4456521876175447 / NOT_CENSORED |

**Statement in the document:**

> 'This transaction is equal to 1.75% of total assets stated in SCC consolidated financial statements as of June 30, 2024, and when combined with those in the past six months prior to the date of this transaction, the total size is 1.78%. Thus, the disclosure of this transaction is not required pursuant to disclosure rule for the acquisition and disposition of assets.' (p.1)

> 'This transaction is equal to 10.94% of total assets stated in SCGP consolidated financial statements as of June 30, 2024 ... the total size is 12.51%. Thus, the investment disclosure is not required under the disclosure rule for the acquisition and disposition of assets.' (p.2)

**Why it needs review:** The document retrieved is authentic and confirms the transaction, but states in its own text that disclosure was NOT required under the asset-acquisition rule. The registry label SOURCE_CONFIRMED / reason_code SOURCE_SUPPORTS_QUALIFYING_MATERIAL_CHANGE is therefore in direct tension with the artifact.

**What the document does establish:** 2-page SET filing CSO S67-174 dated 30 August 2024: SCGP (SCC subsidiary) completed acquisition of an additional 44.48% of PT Fajar Surya Wisesa for USD652.42m, taking its stake from 55.24% to 99.72%. The underlying transaction is therefore confirmed.


## P2 — no readable evidence

No artifact, or an artifact that cannot be read. Nothing can be confirmed or contradicted.

### BCP 2024-09-30 — `V9EVT-fbd93fa4885bf6c5e37fe5a8`

| field | value |
|---|---|
| market / family | Thailand / CREDIT_EVENT |
| canonical root | `V9EVT-fbd93fa4885bf6c5e37fe5a8` |
| focal entity / instrument | ISSUER / SHARE |
| disclosure role | UNRESOLVED |
| underlying-event validity (release) | UNRESOLVED |
| evidence tier (release) | UNRESOLVED |
| prior-audit class | SOURCE_ARTIFACT_MISSING |
| this audit | **UNRESOLVED** |
| artifact | none in release |
| sha256 match | n/a |
| text layer | NO_ARTIFACT (NOT_READ) |
| document date | n/a (no_document) |
| reference price / obs / MRL / censor | 36.001243591308594 / 404 / -0.3248945431580998 / NOT_CENSORED |

**Why it needs review:** No document. For a rating-action event the missing artifact is precisely the document that would establish the action, so nothing can be verified.

**Evidence state:** No artifact (packet HA-0091; no residual row, no bytes). Registry reason_code = SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY. Headline 'The Credit Rating Upgrade to A+ with Stable Outlook by TRIS Rating' - a rating action, reported by the issuer.

### BJC 2026-02-02 — `V9EVT-e7e67abe63815e516bb9906e`

| field | value |
|---|---|
| market / family | Thailand / M_AND_A |
| canonical root | `V9EVT-e7e67abe63815e516bb9906e` |
| focal entity / instrument | ISSUER / SHARE |
| disclosure role | UNRESOLVED |
| underlying-event validity (release) | UNRESOLVED |
| evidence tier (release) | UNRESOLVED |
| prior-audit class | SOURCE_ARTIFACT_MISSING |
| this audit | **UNRESOLVED** |
| artifact | none in release |
| sha256 match | n/a |
| text layer | NO_ARTIFACT (NOT_READ) |
| document date | n/a (no_document) |
| reference price / obs / MRL / censor | 13.9399995803833 / 79 / -0.0699300527072688 / NOT_CENSORED |

**Why it needs review:** No document. Headline is a clarification/amendment, not an initial disclosure, so the INITIAL_DISCLOSURE role is unverified.

**Evidence state:** No artifact (packet HA-0234; no residual row, no bytes). Registry reason_code = SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY. Headline 'Clarifying additional information regarding the acquisition of all shares of TCC Land International (Singapore) Pte. Ltd. (MM Mega Market Vietnam)' - a clarification of an earlier disclosure.

### CII 2024-04-16 — `P2A32VN-5379a84dc546a24c12677662`

| field | value |
|---|---|
| market / family | Vietnam / CAPITAL_REDUCTION |
| canonical root | `P2A32VN-5379a84dc546a24c12677662` |
| focal entity / instrument | ISSUER / SHARE |
| disclosure role | UNRESOLVED |
| underlying-event validity (release) | UNRESOLVED |
| evidence tier (release) | UNRESOLVED |
| prior-audit class | SOURCE_ARTIFACT_MISSING |
| this audit | **UNRESOLVED** |
| artifact | none in release |
| sha256 match | n/a |
| text layer | NO_ARTIFACT (NOT_READ) |
| document date | n/a (no_document) |
| reference price / obs / MRL / censor | 13.69 / 82 / -0.1760409057706354 / NOT_CENSORED |

**Why it needs review:** No document captured. Row is retained by the release only as a baseline; nothing to verify.

**Evidence state:** No artifact. Packet HA-0035 has no row in SOURCE_MISSING_RESIDUAL.csv and no bytes anywhere in the release. Registry reason_code = SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY; headline is a capital reduction at a wholly-owned subsidiary (Khu Bac Thu Thiem).

### CII 2024-10-07 — `P2A32VN-ec576e7720abbb530c12c28a`

| field | value |
|---|---|
| market / family | Vietnam / FORMAL_MERGER_OR_TAKEOVER |
| canonical root | `P2A32VN-ec576e7720abbb530c12c28a` |
| focal entity / instrument | ISSUER / SHARE |
| disclosure role | UNRESOLVED |
| underlying-event validity (release) | UNRESOLVED |
| evidence tier (release) | UNRESOLVED |
| prior-audit class | SOURCE_ARTIFACT_MISSING |
| this audit | **UNRESOLVED** |
| artifact | none in release |
| sha256 match | n/a |
| text layer | NO_ARTIFACT (NOT_READ) |
| document date | n/a (no_document) |
| reference price / obs / MRL / censor | 12.44 / 407 / -0.27491961414791 / NOT_CENSORED |

**Why it needs review:** No document. Also note the row is an outcome/result disclosure, not an initial disclosure, and is used as the boundary for another cohort event.

**Evidence state:** No artifact (packet HA-0055; no residual row, no bytes). Registry reason_code = SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY. Headline is 'CII: Bao cao ket qua dot chao mua cong khai co phieu NBB' - a tender-offer RESULT report, i.e. an outcome notice, and it is simultaneously the censoring boundary of P2A32VN-dedcd74a.

### GGRM 2025-03-03 — `V9EVT-32d2d5a4f16fe977b69364a3`

| field | value |
|---|---|
| market / family | Indonesia / CAPITAL_ACTION |
| canonical root | `V9EVT-32d2d5a4f16fe977b69364a3` |
| focal entity / instrument | ISSUER / SHARE |
| disclosure role | UNRESOLVED |
| underlying-event validity (release) | UNRESOLVED |
| evidence tier (release) | UNRESOLVED |
| prior-audit class | SOURCE_ARTIFACT_MISSING |
| this audit | **UNRESOLVED** |
| artifact | none in release |
| sha256 match | n/a |
| text layer | NO_ARTIFACT (NOT_READ) |
| document date | n/a (no_document) |
| reference price / obs / MRL / censor | 9485.1005859375 / 292 / -0.180094799172592 / NOT_CENSORED |

**Why it needs review:** No document captured; nothing to verify about the subsidiary capital reduction or its materiality to GGRM.

**Evidence state:** No artifact (packet HA-0248; no residual row, no bytes). Registry reason_code = SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY. Headline 'Capital Reduction of PT Surya Kerta Agung' (a subsidiary), family CAPITAL_ACTION.

### KBC 2024-12-20 — `P2A32VN-6d8a9894f16cb4cf8d7ff665`

| field | value |
|---|---|
| market / family | Vietnam / REGULATORY_SANCTION_OR_PENALTY |
| canonical root | `P2A32VN-6d8a9894f16cb4cf8d7ff665` |
| focal entity / instrument | ISSUER / ISSUER_TAX_EXPOSURE |
| disclosure role | INITIAL_DISCLOSURE |
| underlying-event validity (release) | UNRESOLVED |
| evidence tier (release) | UNRESOLVED |
| prior-audit class | RETAINED_COMPARABILITY_POLICY_UNDERLYING_UNRESOLVED_SOURCE_IMAGE_ONLY |
| this audit | **UNRESOLVED** |
| artifact | evidence/documents/b2471fae1a259f55cbb542abcffba94c26831d2a26bffec61098ff093ab08241.pdf |
| sha256 match | True |
| text layer | IMAGE_ONLY (VISUAL_ATTEMPT_ILLEGIBLE) |
| document date | n/a (unknown) |
| reference price / obs / MRL / censor | 27.6 / 353 / -0.2536231884057971 / NOT_CENSORED |

**Why it needs review:** Scan is blank/faint; neither a text layer nor a legible rendered page. Cannot confirm or contradict the tax-penalty event.

**What the document does establish:** Artifact present and hash-verified (b2471fa..., 462,706 bytes, 6 pp) but carries no text layer. Visual inspection of the embedded page images shows p.1 with only the KINHBAC letterhead, a stamp and a signature and no legible body text; p.2 is a blank page with a partial red seal. Content is IMAGE_ONLY_NOT_READ.

### PTPP 2024-06-21 — `V9EVT-de73de3e0186b47cd603b2c4`

| field | value |
|---|---|
| market / family | Indonesia / REGULATORY |
| canonical root | `V9EVT-de73de3e0186b47cd603b2c4` |
| focal entity / instrument | ISSUER / SHARE |
| disclosure role | UNRESOLVED |
| underlying-event validity (release) | UNRESOLVED |
| evidence tier (release) | UNRESOLVED |
| prior-audit class | SOURCE_ARTIFACT_MISSING |
| this audit | **UNRESOLVED** |
| artifact | none in release |
| sha256 match | n/a |
| text layer | NO_ARTIFACT (NOT_READ) |
| document date | n/a (no_document) |
| reference price / obs / MRL / censor | 284.0 / 464 / -0.2887323943661971 / NOT_CENSORED |

**Why it needs review:** No document. Headline also describes an exchange sanction on the issuer for report filing, which is a compliance action rather than an issuer-initiated primary disclosure.

**Evidence state:** No artifact. Residual row HA-0191 records blocker NOT_ATTEMPTED_HOST_ACCESS_BLOCK and status PUBLIC_ISSUER_OR_ALTERNATE_ROUTE_ATTEMPTED_NO_EXACT_ORIGINAL. Headline 'Sanction for Other Than Late Filing of Financial Report' - an IDX listing sanction against the issuer.

### REE 2024-09-06 — `P2A32VN-bb0ffbd67ddbf1349c31de17`

| field | value |
|---|---|
| market / family | Vietnam / FORMAL_MERGER_OR_TAKEOVER |
| canonical root | `P2A32VN-bb0ffbd67ddbf1349c31de17` |
| focal entity / instrument | ISSUER / SHARE |
| disclosure role | UNRESOLVED |
| underlying-event validity (release) | UNRESOLVED |
| evidence tier (release) | UNRESOLVED |
| prior-audit class | SOURCE_ARTIFACT_MISSING |
| this audit | **UNRESOLVED** |
| artifact | none in release |
| sha256 match | n/a |
| text layer | NO_ARTIFACT (NOT_READ) |
| document date | n/a (no_document) |
| reference price / obs / MRL / censor | 48.15 / 428 / -0.0571131879543094 / NOT_CENSORED |

**Why it needs review:** No document, and the registry headline does not describe an issuer M&A disclosure at all: it is a regulator acknowledgement of a filing dossier. Any claim that this row is a qualifying primary M&A disclosure is unsupported by the release's own metadata.

**Evidence state:** No artifact (packet HA-0257; no residual row, no bytes). Registry reason_code = SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY. NOTE: this event is NOT the REE tender offer - its headline is 'REE: Thong bao cong van cua UBCKNN ve ho so dang ky chao mua cong khai co phieu REE' (the regulator's letter on the tender-offer registration dossier). The actual tender-offer event (P2A32VN-8a9873be..., 2024-09-05) is in the registry but is not in this cohort, and bb0ffbd is recorded as that event's censoring boundary.


## P3 — document retrieved, event only partly established

A document exists and is authentic, but it confirms less than the label claims: wrong channel, later date, degraded text, or an issuer statement that undercuts materiality.

### 6742 2024-05-28 — `V9EVT-f097980312c34e16a7a31076`

| field | value |
|---|---|
| market / family | Malaysia / M_AND_A |
| canonical root | `V9EVT-f097980312c34e16a7a31076` |
| focal entity / instrument | ISSUER_AS_ULTIMATE_OFFEROR_VIA_SUBSIDIARY / TARGET_ORDINARY_SHARES_AND_CORPORATE_CONTROL |
| disclosure role | INITIAL_DISCLOSURE |
| underlying-event validity (release) | VALID |
| evidence tier (release) | SOURCE_SUPPORTED_INTERPRETATION |
| prior-audit class | SOURCE_SUPPORTED_INTERPRETATION_SOURCE_READABLE |
| this audit | **PARTIALLY_VERIFIED** |
| artifact | evidence/documents/cf14eb12b157e4279c588f1bf19e46a27c708737943b64e8ad37a757022a03a6.pdf |
| sha256 match | True |
| text layer | TEXT_LAYER (READ) |
| document date | 2024-06-10 (disclosure_13_to_17_days_after_event) |
| reference price / obs / MRL / censor | 4.761674404144287 / 493 / -0.4613545724970721 / NOT_CENSORED |

**Why it needs review:** The artifact is the statutory offer document dated ~10-14 June 2024, i.e. 13-17 days after the 28 May 2024 event date; the 28 May announcement itself is not in evidence.

**What the document does establish:** 57-page unconditional mandatory take-over offer document by SIPP Power Sdn Bhd for all remaining Ranhill Utilities Berhad shares not held by the offeror, YTL Power International Berhad (ultimate offeror) and PACs, at RM0.995 per share, first closing 9 July 2024; SC no-further-comments letter recited. Document dates run 10-14 June 2024.

### AADI 2026-04-14 — `V9EVT-b81fda8544c592c07e63c798`

| field | value |
|---|---|
| market / family | Indonesia / OTHER_MATERIAL_EVENT |
| canonical root | `V9EVT-b81fda8544c592c07e63c798` |
| focal entity / instrument | ISSUER_VIA_CONTROLLED_SUBSIDIARY_SELLER / OPERATING_COAL_ASSET_EQUITY_AND_WARRANTS |
| disclosure role | INITIAL_DISCLOSURE |
| underlying-event validity (release) | VALID |
| evidence tier (release) | SOURCE_SUPPORTED_INTERPRETATION |
| prior-audit class | SOURCE_SUPPORTED_INTERPRETATION_SOURCE_READABLE |
| this audit | **PARTIALLY_VERIFIED** |
| artifact | evidence/documents/df5da504da8352f7cf5c89da24f75d9fc6a394d8af2c6dc2af0351eebaab2688.pdf |
| sha256 match | True |
| text layer | TEXT_LAYER (READ) |
| document date | 2026-04-14 (same_day) |
| reference price / obs / MRL / censor | 9705.333984375 / 31 / -0.2451456804016638 / NOT_CENSORED |

**Why it needs review:** The only artifact is the buyer's announcement. It identifies AADI and confirms the transaction, but no IDX/issuer filing by AADI itself is in evidence, so the 'primary disclosure by the issuer on 14 April 2026' is unverified.

**What the document does establish:** 83-page Yancoal Australia Ltd market release dated 14 April 2026: binding SPA to acquire 100% of Kestrel Coal Group for up to US$2.4bn (US$1.85bn upfront); p.~? states 'ACL is a subsidiary of PT Adaro Andalan Indonesia Tbk, a publicly listed company in the Indonesian Stock Exchange (IDX)'; ACL holds 47.99% of the Target Group. Confirms the disposal by AADI's controlled subsidiary.

### INTP 2026-05-21 — `E4PUB-d2a30a19c17dfd9345b9`

| field | value |
|---|---|
| market / family | Indonesia / CAPITAL_REDUCTION |
| canonical root | `E4PUB-d2a30a19c17dfd9345b9` |
| focal entity / instrument | ISSUER / ISSUER_TREASURY_ORDINARY_SHARES |
| disclosure role | INITIAL_DISCLOSURE |
| underlying-event validity (release) | UNRESOLVED |
| evidence tier (release) | UNRESOLVED |
| prior-audit class | RETAINED_COMPARABILITY_POLICY_UNDERLYING_UNRESOLVED_SOURCE_READABLE |
| this audit | **PARTIALLY_VERIFIED** |
| artifact | evidence/documents/d2a30a19c17dfd9345b938a12e7496b970a50c0c5a94c30d671af49b926f8f39.html |
| sha256 match | True |
| text layer | TEXT_LAYER (READ) |
| document date | 2026-05-21 (same_day) |
| reference price / obs / MRL / censor | 4355.236328125 / 5 / 0.0187109760565697 / NOT_CENSORED |

**Why it needs review:** Artifact confirms authorisation, not the capital-reduction implementation; it is an IR web page (not an exchange filing); registry materiality_status explicitly UNDETERMINED_TREASURY_CANCELLATION_ECONOMIC_EFFECT.

**What the document does establish:** Issuer IR news page (HTML, 21 Mei 2026) reports RUPST plus RUPSLB on the same day approving 'penarikan kembali sebagian saham hasil pembelian kembali pada 2021 dan 2022 melalui mekanisme pengurangan modal sebanyak 84,5 juta lembar saham'. Confirms shareholder authorisation only; no ministerial/registration completion. Same page also reports a separate buyback plan of up to Rp750bn (22 May 2026-21 May 2027), which is a different action.

### LPB 2024-03-26 — `P2A32VN-718062e887e0688a62af52d6`

| field | value |
|---|---|
| market / family | Vietnam / RIGHTS_OFFERING |
| canonical root | `P2A32VN-718062e887e0688a62af52d6` |
| focal entity / instrument | ISSUER_AS_SHAREHOLDER_OF_OTHER_COMPANY / OTHER_COMPANY_PURCHASE_RIGHTS |
| disclosure role | INITIAL_DISCLOSURE |
| underlying-event validity (release) | UNRESOLVED |
| evidence tier (release) | UNRESOLVED |
| prior-audit class | RETAINED_COMPARABILITY_POLICY_UNDERLYING_UNRESOLVED_SOURCE_READABLE |
| this audit | **PARTIALLY_VERIFIED** |
| artifact | evidence/documents/58b9d9c4dd817c2ec3f41c56509daabfbc62a0b1821f76b86eeb1a797f3c9835.pdf |
| sha256 match | True |
| text layer | TEXT_LAYER (READ) |
| document date | 2024-03-26 (same_day) |
| reference price / obs / MRL / censor | 12.7 / 540 / 0.0031496062992126 / NOT_CENSORED |

**Why it needs review:** Event confirmed but all numerals come from degraded OCR (document numbers read as 'Q59'/'g'51'); amounts cannot be relied on without re-OCR or visual re-reading.

**What the document does establish:** Text is OCR-derived (mojibake, e.g. 'LPBankeNGAN HANG'), 3 pp. Content: Board resolution dated 25/3/2024 approving the exercise of share-purchase rights offered to existing shareholders of LPBank Securities (LPBS) - 20,009,000 shares at VND 10,000, total VND 200,090,000,000, window 25/3/2024-08/4/2024; published on the bank website 26/03/2024.

### MAPI 2026-05-08 — `V9EVT-7101069da25c378455757116`

| field | value |
|---|---|
| market / family | Indonesia / M_AND_A |
| canonical root | `V9EVT-7101069da25c378455757116` |
| focal entity / instrument | ISSUER_AS_ACQUIRED_TARGET / ISSUER_ORDINARY_SHARES_AND_CORPORATE_CONTROL |
| disclosure role | INITIAL_DISCLOSURE |
| underlying-event validity (release) | VALID |
| evidence tier (release) | SOURCE_SUPPORTED_INTERPRETATION |
| prior-audit class | SOURCE_SUPPORTED_INTERPRETATION_SOURCE_READABLE |
| this audit | **PARTIALLY_VERIFIED** |
| artifact | evidence/documents/9f6aca52c1bf9cdd21c7298c504cf40feb266c56270509ebab08651ce1ab604e.pdf |
| sha256 match | True |
| text layer | TEXT_LAYER (READ) |
| document date | 2026-06-17 (disclosure_40_days_after_event) |
| reference price / obs / MRL / censor | 1286.4803466796875 / 15 / 0.1389961349661874 / NOT_CENSORED |

**Why it needs review:** The artifact is dated 40 days after the 8 May 2026 event date, so it cannot be the event-date primary disclosure; it is a downstream depository notice about the resulting MTO. Registry headline is also a generic category string, not a disclosure headline.

**What the document does establish:** 6-page KSEI letter KSEI-15295/JKU/0626 dated 17 June 2026: on 8 May 2026 the New Controller completed acquisition of 8,466,000,000 MAPI shares (51%) from PT Satya Mulia Gema Gemilang; mandatory tender offer for up to 8,134,000,000 shares (49%) at Rp1,550, aggregate up to Rp12,607,700,000,000.

### MINT 2025-11-07 — `V9EVT-6b5ffe73631f8f8b80185727`

| field | value |
|---|---|
| market / family | Thailand / LEGAL_LITIGATION |
| canonical root | `V9EVT-6b5ffe73631f8f8b80185727` |
| focal entity / instrument | WHOLLY_OWNED_SUBSIDIARIES_WITH_PARENT_EXPOSURE / HOTEL_MANAGEMENT_LITIGATION |
| disclosure role | INITIAL_DISCLOSURE |
| underlying-event validity (release) | VALID |
| evidence tier (release) | SOURCE_SUPPORTED_INTERPRETATION |
| prior-audit class | SOURCE_SUPPORTED_INTERPRETATION_SOURCE_READABLE |
| this audit | **PARTIALLY_VERIFIED** |
| artifact | evidence/documents/ba970227f39f1a4ed8cac3ff6d7ece3e6983a3e43345bc2ce12363154156fd75.pdf |
| sha256 match | True |
| text layer | TEXT_LAYER (READ) |
| document date | 2025-11-07 (award_predates_disclosure_by_233_days) |
| reference price / obs / MRL / censor | 21.574880599975582 / 135 / -0.1000000795653891 / NOT_CENSORED |

**Why it needs review:** The artifact confirms the disclosure but shows the award it reports was received on 19 March 2025, i.e. 233 days before the 7 November 2025 event date. The registry labels the row INITIAL_DISCLOSURE; the artifact instead reads as a later enforcement update, so the 'initial disclosure of the award' characterisation is not supported.

**What the document does establish:** 1-page SET filing dated 7 November 2025: on 19 March 2025 the wholly-owned subsidiaries received a 'final and binding arbitral award' from SIAC ordering Al Samrya to pay USD 21,719,543 (THB 706m) + THB 45,069 + costs >USD 3m (THB 98m), 7% compound interest; Al Samrya has not paid; enforcement and criminal proceedings commenced in Qatar.

### TPIPL 2025-12-22 — `V9EVT-90d9a1f3e0fffeb4ab532096`

| field | value |
|---|---|
| market / family | Thailand / LEGAL_LITIGATION |
| canonical root | `V9EVT-90d9a1f3e0fffeb4ab532096` |
| focal entity / instrument | ISSUER / ISSUER_LITIGATION_EXPOSURE |
| disclosure role | INITIAL_DISCLOSURE |
| underlying-event validity (release) | UNRESOLVED |
| evidence tier (release) | UNRESOLVED |
| prior-audit class | RETAINED_COMPARABILITY_POLICY_UNDERLYING_UNRESOLVED_SOURCE_IMAGE_ONLY |
| this audit | **PARTIALLY_VERIFIED** |
| artifact | evidence/documents/442934349b818d87d42e53137b6c2b9b44e5e554d35f7c322cdb4ca9108fc167.pdf |
| sha256 match | True |
| text layer | IMAGE_ONLY (VISUAL_READ_OF_RENDERED_SCAN) |
| document date | 2025-12-22 (same_day) |
| reference price / obs / MRL / censor | 0.6620270609855652 / 106 / -0.0144927901585409 / NOT_CENSORED |

**Statement in the document:**

> 'The above matter has no impact on the Company's normal operations or financial position.'

**Why it needs review:** Event confirmed, but the artifact asserts no impact on operations or financial position and discloses that the loss was already provisioned in Q3 2025 - before the event date. The qualifying-material-change and new-information premises are contradicted by the document's own text.

**What the document does establish:** Read from scanned PDF (1 p). TPIPL ref. Thor Hor 027/2568 dated 22 December 2025: Supreme Court Judgment 3711/2568 read 17 December 2025 in Civil Case Sor Wor. 5/2559: backfill 12,484,023.50 t or pay THB 1,498,082,820 plus interest; royalty claim dismissed; THB 100,000 attorney fee. States provisions for five mining cases already booked (approx. THB 479m) in reviewed Q3 2025 statements.

### TPIPL 2025-06-26 — `V9EVT-a03ba2e4a20f294ba32aa4e8`

| field | value |
|---|---|
| market / family | Thailand / LEGAL_LITIGATION |
| canonical root | `V9EVT-a03ba2e4a20f294ba32aa4e8` |
| focal entity / instrument | ISSUER / ISSUER_LITIGATION_EXPOSURE |
| disclosure role | INITIAL_DISCLOSURE |
| underlying-event validity (release) | UNRESOLVED |
| evidence tier (release) | UNRESOLVED |
| prior-audit class | RETAINED_COMPARABILITY_POLICY_UNDERLYING_UNRESOLVED_SOURCE_IMAGE_ONLY |
| this audit | **PARTIALLY_VERIFIED** |
| artifact | evidence/documents/accdb7307c917965191ac3c1e02f417ff7893a0b7e0bec16d9cee83af479c4aa.pdf |
| sha256 match | True |
| text layer | IMAGE_ONLY (VISUAL_READ_OF_RENDERED_SCAN) |
| document date | 2025-06-26 (same_day) |
| reference price / obs / MRL / censor | 0.7963513731956482 / 35 / -0.0240963720155721 / NOT_CENSORED |

**Statement in the document:**

> 'The above matter has no material impact on the Company's normal operations or financial position.'

**Why it needs review:** Event confirmed; the issuer's own text denies material impact and the amount (THB 62.3m) is the smallest of the four TPIPL judgments.

**What the document does establish:** Read from scanned PDF (1 p). TPIPL ref. Thor Hor 016/2568 dated 26 June 2025: Supreme Court Judgment 1328/2568 read 24 June 2025 in Civil Black Case Sor Wor. 2/2561 (Red 1/2563): return 249,159.96 t of shale or pay THB 62,289,990 plus 7.5% interest; royalty and cost claims dismissed.


## P4 — event confirmed, caveat recorded

The document confirms the event and nothing in it is inconsistent with the row. These are listed only because the caveat below should survive into any methods appendix; no wording change is required.

### CII 2024-08-15 — `P2A32VN-dedcd74a9000afbb05573dc8`

| field | value |
|---|---|
| market / family | Vietnam / FORMAL_MERGER_OR_TAKEOVER |
| canonical root | `P2A32VN-dedcd74a9000afbb05573dc8` |
| focal entity / instrument | ISSUER_AS_ACQUIRER / TARGET_ORDINARY_SHARES |
| disclosure role | INITIAL_DISCLOSURE |
| underlying-event validity (release) | UNRESOLVED |
| evidence tier (release) | UNRESOLVED |
| prior-audit class | RETAINED_COMPARABILITY_POLICY_UNDERLYING_UNRESOLVED_SOURCE_IMAGE_ONLY |
| this audit | **SOURCE_CONFIRMED** |
| artifact | evidence/documents/3b5aeb8771549497127883e41647c53a352c49c5f0f3b91fa9e85da5709aa7b4.pdf |
| sha256 match | True |
| text layer | IMAGE_ONLY (VISUAL_READ_OF_RENDERED_SCAN) |
| document date | 2024-08-14 (document_dated_day_before_filing) |
| reference price / obs / MRL / censor | 11.82 / 34 / 0.0423011844331642 / NOT_CENSORED |

**Why it needs review:** Event confirmed. Flag: registry focal/role is ISSUER_AS_ACQUIRER while the offer takes CII from ~54.5% to 59.52% - an incremental increase by an existing controller, which the registry itself leaves UNRESOLVED (materiality_status UNDETERMINED_EXISTING_CONTROL).

**What the document does establish:** Read from scanned PDF (12 pp). CII notice No. 660/2024/CV-CII dated 14/08/2024: public tender offer for 5,000,000 NBB shares at VND 25,488/share, registration 19/08/2024-01/10/2024; CII expects to hold 59,618,432 NBB shares = 59.52% afterwards. Matches registry headline.

### DHG 2024-12-04 — `P2A32VN-e9ef6e19e3ceb8021385f011`

| field | value |
|---|---|
| market / family | Vietnam / REGULATORY_SANCTION_OR_PENALTY |
| canonical root | `P2A32VN-e9ef6e19e3ceb8021385f011` |
| focal entity / instrument | ISSUER / ISSUER_TAX_EXPOSURE |
| disclosure role | INITIAL_DISCLOSURE |
| underlying-event validity (release) | UNRESOLVED |
| evidence tier (release) | UNRESOLVED |
| prior-audit class | RETAINED_COMPARABILITY_POLICY_UNDERLYING_UNRESOLVED_SOURCE_IMAGE_ONLY |
| this audit | **SOURCE_CONFIRMED** |
| artifact | evidence/documents/f388052818e1fe345ec3a075b4323ab74d73864df9c30bf22baf2bd0ee696d19.pdf |
| sha256 match | True |
| text layer | IMAGE_ONLY (VISUAL_READ_OF_RENDERED_SCAN) |
| document date | 2024-12-04 (same_day) |
| reference price / obs / MRL / censor | 88.84 / 365 / -0.0950022512381809 / NOT_CENSORED |

**Why it needs review:** Event confirmed and quantified, but the amount (VND 434.9m) is small in absolute terms and the release carries no issuer-size denominator, so the qualifying-materiality premise is neither supported nor refuted by the artifact.

**What the document does establish:** Read from scanned PDF (5 pp). DHG extraordinary disclosure No. 139/TTB-DHG-FN dated 04/12/2024: Decision 2207/QD-XPHC dated 03/12/2024 of the Can Tho Tax Department; total VAT + PIT + penalties payable VND 434,855,798; described as a declaration omission relating to dependent deductions; company states it has complied.

### EXCL 2024-12-11 — `V9EVT-1d40c7e2a94d1b2abd92f188`

| field | value |
|---|---|
| market / family | Indonesia / M_AND_A |
| canonical root | `V9EVT-1d40c7e2a94d1b2abd92f188` |
| focal entity / instrument | ISSUER_MERGING_ENTITY / ISSUER_EQUITY_AND_CORPORATE_ASSETS |
| disclosure role | INITIAL_DISCLOSURE |
| underlying-event validity (release) | VALID |
| evidence tier (release) | SOURCE_SUPPORTED_INTERPRETATION |
| prior-audit class | SOURCE_SUPPORTED_INTERPRETATION_SOURCE_READABLE |
| this audit | **SOURCE_CONFIRMED** |
| artifact | evidence/documents/5b3e2d393da0aee90cb8a812328278d337d8263e2f1f4a1419dd725b206239d2.pdf |
| sha256 match | True |
| text layer | TEXT_LAYER (READ) |
| document date | 2024-12-11 (same_day) |
| reference price / obs / MRL / censor | 2078.442138671875 / 343 / -0.0503427049842839 / NOT_CENSORED |

**Why it needs review:** Channel is an issuer press release, not an IDX filing; document confirms signing of an agreement, not completion or control transfer.

**What the document does establish:** 5-page press release, Jakarta 11 December 2024: 'XL Axiata and Smartfren Announce IDR104 Trillion (~US$6.5 Billion) Strategic Merger'; parties have 'entered into a definitive agreement for a proposed merger'; combined pre-synergy EV IDR104tn; pro-forma revenue >IDR45.4tn. Confirms announcement of a conditional agreement, consistent with realization_status DEFINITIVE_CONDITIONAL_MERGER_AGREEMENT.

### HAG 2024-12-30 — `P2A32VN-c7fff9a64ecd0c7458bfac5c`

| field | value |
|---|---|
| market / family | Vietnam / REGULATORY_SANCTION_OR_PENALTY |
| canonical root | `P2A32VN-c7fff9a64ecd0c7458bfac5c` |
| focal entity / instrument | ISSUER / ISSUER_TAX_EXPOSURE |
| disclosure role | INITIAL_DISCLOSURE |
| underlying-event validity (release) | UNRESOLVED |
| evidence tier (release) | UNRESOLVED |
| prior-audit class | RETAINED_COMPARABILITY_POLICY_UNDERLYING_UNRESOLVED_SOURCE_IMAGE_ONLY |
| this audit | **SOURCE_CONFIRMED** |
| artifact | evidence/documents/6759c1ce8ca26591004d74b7eb08a6071cdbc99f4876d3cd81078cc0e8f9f4f9.pdf |
| sha256 match | True |
| text layer | IMAGE_ONLY (VISUAL_READ_OF_RENDERED_SCAN) |
| document date | 2024-12-29 (document_dated_day_before_filing) |
| reference price / obs / MRL / censor | 12.0 / 347 / -0.1825 / NOT_CENSORED |

**Why it needs review:** Event confirmed but the penalty amount is absent from the captured pages, so materiality is not assessable from the artifact.

**What the document does establish:** Read from scanned PDF (4 pp). HAGL extraordinary disclosure No. 33/24/CBTT-HAGL dated 29/12/2024: on 28/12/2024 the company received tax administrative penalty Decision 3495/QD-XPHC-KG dated 23/12/2024 from the Gia Lai Provincial Tax Department; published on the company website 29/12/2024. No amount is stated in the cover letter (attached decision not in the captured pages).

### TLKM 2024-06-26 — `V9EVT-46585ac5f8048fa431c1cd59`

| field | value |
|---|---|
| market / family | Indonesia / CYBER_TECHNICAL |
| canonical root | `V9EVT-46585ac5f8048fa431c1cd59` |
| focal entity / instrument | ISSUER_AS_SERVICE_PROVIDER_PARTNER / ISSUER_OPERATING_SERVICE_CONTRACT |
| disclosure role | INITIAL_DISCLOSURE |
| underlying-event validity (release) | VALID |
| evidence tier (release) | SOURCE_SUPPORTED_INTERPRETATION |
| prior-audit class | SOURCE_SUPPORTED_INTERPRETATION_SOURCE_READABLE |
| this audit | **SOURCE_CONFIRMED** |
| artifact | evidence/documents/c5e548e424e79c1d9b2c93dcfdf0908c77cb9638ac405a153863f280091b1129.pdf |
| sha256 match | True |
| text layer | TEXT_LAYER (READ) |
| document date | 2024-06-26 (same_day) |
| reference price / obs / MRL / censor | 2571.294921875 / 460 / -0.2366666654006864 / NOT_CENSORED |

**Why it needs review:** Event confirmed. Flag: the incident is a government data-centre outage in which the issuer is one consortium partner; the artifact contains no issuer-specific financial or contractual effect, so 'qualifying material change for TLKM' remains an interpretation.

**What the document does establish:** 2-page OJK material-fact report dated Jakarta 26 June 2024 under POJK 31/POJK.04/2015: ransomware (Brain Cipher) attack on the National Data Centre (PDNS) cloud service; TelkomGroup part of the Telkom-Lintasarta-Sigma-neutraDC partnership appointed PDNS provider; 239 tenants affected as of 26 June 2024; crisis centre opened 20 June 2024.

### TPIPL 2025-08-21 — `V9EVT-770f8f78b970ccbd1b6f6fb6`

| field | value |
|---|---|
| market / family | Thailand / LEGAL_LITIGATION |
| canonical root | `V9EVT-770f8f78b970ccbd1b6f6fb6` |
| focal entity / instrument | ISSUER / ISSUER_LITIGATION_EXPOSURE |
| disclosure role | INITIAL_DISCLOSURE |
| underlying-event validity (release) | UNRESOLVED |
| evidence tier (release) | UNRESOLVED |
| prior-audit class | RETAINED_COMPARABILITY_POLICY_UNDERLYING_UNRESOLVED_SOURCE_IMAGE_ONLY |
| this audit | **SOURCE_CONFIRMED** |
| artifact | evidence/documents/5dbf9abc3ace24dc199cdd5d7757df7fe84e05fc554389165151fe2b13951b25.pdf |
| sha256 match | True |
| text layer | IMAGE_ONLY (VISUAL_READ_OF_RENDERED_SCAN) |
| document date | 2025-08-21 (same_day) |
| reference price / obs / MRL / censor | 0.7867567539215088 / 82 / -0.1951219235024608 / NOT_CENSORED |

**Why it needs review:** Confirmed, but this row and V9EVT-5928ab share the same ticker, disclosure date, reference price (0.786757), MRL (-0.195122) and rec_obs (13): they are two separate judgments disclosed the same day, so the cohort has 33 distinct security-days, not 34.

**What the document does establish:** Read from scanned PDF (2 pp). TPIPL ref. Thor Hor 022/2568 dated 21 August 2025: Supreme Court Judgment 1329-1330/2025 read 19 August 2025 in Civil Cases Sor Wor. 4/2559 (Red 7/2562) and 6/2559 (Red 8/2562): backfill 31,522,374.26 t or pay THB 3,782,684,911.20; and 2,447,906.76 t or THB 293,748,811.20, plus 7.5% interest.
