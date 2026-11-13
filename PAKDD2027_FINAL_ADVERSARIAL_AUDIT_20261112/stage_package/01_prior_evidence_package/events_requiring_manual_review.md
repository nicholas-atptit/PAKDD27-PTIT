# Events requiring manual review — Phase 1

22 of 34 final-cohort outcomes require a human or source-side action before their evidence
status can be upgraded. After this audit's own re-rendering of PVD and SAB, that count is
**20 outstanding**. Event IDs are exact and copy-pasteable.

Severity key:
- **S1** — no recoverable source artifact and no exposure-register entry. The event is real
  in the pipeline but rests on no evidence in the release.
- **S2** — source artifact exists but the release ships no page raster; content is
  image-only and cannot be re-verified without re-rendering.
- **S3** — source artifact is readable and verified, but the underlying event remains
  UNRESOLVED under the comparability policy. Documented, not a defect.

> **Updated status after Phase 1.** PVD (HA-0232) and SAB (HA-0119) were re-rendered from
> their shipped PDFs and read during this audit; both match their registry entries. They
> are listed below under S2 for completeness but are **closed**. S2 therefore has **10
> open** items, and the total open count is **20**.

---

## S1 — 7 events, no artifact, no exposure entry

All seven: `source_original_document_available = False`, `source_urls` null,
`disclosure_role = UNRESOLVED`, `reason_code = SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY`.
Only HA-0191 appears in `SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv`; the other six appear in
no exposure register anywhere in the release.

### 1. CII — `P2A32VN-5379a84dc546a24c12677662` (packet HA-0035)
- Market: Vietnam | Event date 2024-04-16 | Obs 82 | MRL −0.176041 | recovered @9
- Headline: *CII: CBTT về việc giảm vốn điều lệ tại Công ty TNHH MTV Khu Bắc Thủ Thiêm*
- Action: obtain the HOSE disclosure; confirm the charter-capital reduction is at a
  subsidiary (not CII itself) and that it is a realised decision, not a board proposal.
  This bears directly on the `focal_entity` axis.
- Exposure note: **absent from every exposure register.**

### 2. REE — `P2A32VN-bb0ffbd67ddbf1349c31de17` (packet HA-0257)
- Market: Vietnam | Event date 2024-09-06 | Obs 428 | MRL −0.057113 | recovered @3
- Headline: *REE: Thông báo công văn của UBCKNN về hồ sơ đăng ký chào mua công khai cổ phiếu REE*
- Action: obtain the SSC (UBCKNN) letter; establish whether this is an *initial* disclosure
  or a follow-up to the tender process, and whether REE is target or offeror.
- Exposure note: **absent from every exposure register.**

### 3. CII — `P2A32VN-ec576e7720abbb530c12c28a` (packet HA-0055)
- Market: Vietnam | Event date 2024-10-07 | Obs 407 | MRL −0.274920 | recovered @1
- Headline: *CII: Báo cáo kết quả đợt chào mua công khai cổ phiếu NBB*
- Action: obtain the report. This is titled a *result* report on a tender for **NBB**, a
  different issuer. If confirmed as a result/outcome notice rather than an initial
  disclosure, the `disclosure_role = INITIAL_DISCLOSURE` assignment in any related group
  needs review.
- Exposure note: **absent from every exposure register.**

### 4. GGRM — `V9EVT-32d2d5a4f16fe977b69364a3` (packet HA-0248)
- Market: Indonesia | Event date 2025-03-03 | Obs 292 | MRL −0.180095 | recovered @3
- Headline: *Capital Reduction of PT Surya Kerta Agung*
- Action: obtain the IDX announcement; confirm the reduced entity and whether GGRM is the
  affected listed issuer or a parent with indirect exposure.
- Exposure note: **absent from every exposure register.**

### 5. PTPP — `V9EVT-de73de3e0186b47cd603b2c4` (packet HA-0191)
- Market: Indonesia | Event date 2024-06-21 | Obs 464 | MRL −0.288732 | recovered @1
- Headline: *Sanction for Other Than Late Filing of Financial Report*
- Action: obtain the sanction document and the fine amount. `acquisition_blocker =
  NOT_ATTEMPTED_HOST_ACCESS_BLOCK` (IDX returned HTTP 403/Cloudflare); the reviewer note
  records that the sanction type and amount are unknown because the document was never read.
- Exposure note: this is the **only one of the seven** with an exposure-register row.

### 6. BJC — `V9EVT-e7e67abe63815e516bb9906e` (packet HA-0234)
- Market: Thailand | Event date 2026-02-02 | Obs 79 | MRL −0.069930 | recovered @1
- Headline: *Clarifying additional information regarding the acquisition of all shares of
  TCC Land International (Singapore) Pte. Ltd. (MM Mega Market Vietnam)*
- Action: obtain the SET filing. A "clarifying additional information" title strongly
  suggests a **follow-up**, not an initial disclosure. If so, the earliest qualifying root
  of this event is earlier than 2026-02-02.
- Exposure note: **absent from every exposure register.**

### 7. BCP — `V9EVT-fbd93fa4885bf6c5e37fe5a8` (packet HA-0091)
- Market: Thailand | Event date 2024-09-30 | Obs 404 | MRL −0.324895 | recovered @5
- Headline: *The Credit Rating Upgrade to "A+" with "Stable" Outlook by TRIS Rating*
- Action: obtain the TRIS release. Credit-rating actions are the one family where the
  "primary shock" framing is least obviously applicable; the source should confirm the
  upgrade date and issuer.
- Exposure note: **absent from every exposure register.**

---

## S2 — 12 events, image-only artifact, page raster not shipped

For these, the PDF exists in `evidence/documents/` and its SHA-256 verifies, but the text
layer is empty and `evidence/pages/<sha>/` was not included in the release (only 19
generic `CONTACT_SCANNED_*.jpg` sheets are present). Content can be checked by re-rendering
the PDF, which this audit did successfully for PVD and SAB; the other ten are unchecked.

| # | Ticker | Event ID | Packet | Pages | Status |
|---|---|---|---|---|---|
| 8 | PVD | `P2A32VN-11251fc8a89b44f4c23b7950` | HA-0232 | 4 | **CLOSED — read this audit.** PV Drilling extraordinary disclosure dated 18 Jan 2024: received tax penalty Decision 2156/QĐ-XPHC dated 29 Dec 2023 from the Tax Administration Department for Large Enterprises. Registry `REGULATORY_LEGAL` / `ISSUER` matches. |
| 9 | SAB | `P2A32VN-a775f9347001b3244a121e76` | HA-0119 | 18 | **CLOSED — read this audit.** SABECO notice 802/TB-BSG dated 23 Oct 2024: public tender offer for Saigon Binh Tay Beer Group (SBB). Offeror SABECO, target SBB — matches registry `ISSUER_AS_ACQUIRER` / `TARGET_ORDINARY_SHARES`. |
| 10 | CII | `P2A32VN-dedcd74a9000afbb05573dc8` | HA-0050 | 12 | not re-rendered — action: re-render and verify |
| 11 | TPIPL | `V9EVT-90d9a1f3e0fffeb4ab532096` | HA-0204 | 1 | not re-rendered |
| 12 | TPIPL | `V9EVT-770f8f78b970ccbd1b6f6fb6` | HA-0190 | 2 | not re-rendered |
| 13 | HAG | `P2A32VN-c7fff9a64ecd0c7458bfac5c` | HA-0004 | 4 | not re-rendered |
| 14 | KBANK | `V9EVT-5ba2b7d57995be18d7a2e037` | HA-0102 | 2 | not re-rendered |
| 15 | KBANK | `V9EVT-68f8e0b4d3b15a27615b699b` | HA-0214 | 1 | not re-rendered |
| 16 | TPIPL | `V9EVT-a03ba2e4a20f294ba32aa4e8` | HA-0010 | 1 | not re-rendered |
| 17 | KBC | `P2A32VN-6d8a9894f16cb4cf8d7ff665` | HA-0015 | 6 | not re-rendered |
| 18 | TPIPL | `V9EVT-5928ab7bdb9fd4c1aa8cfada` | HA-0044 | 2 | not re-rendered |
| 19 | DHG | `P2A32VN-e9ef6e19e3ceb8021385f011` | HA-0276 | 5 | not re-rendered |

Note: **five of the twelve are TPIPL** (Thai Petrochemical Industry) at three distinct
dates. Two of them share event date 2025-08-21 with different event IDs
(`V9EVT-5928ab7bdb9fd4c1aa8cfada`, packet HA-0044; and `V9EVT-770f8f78b970ccbd1b6f6fb6`,
packet HA-0190). Both are in the cohort with the same reference price 0.786757, the same
next-event boundary 2025-12-23, the same 82-observation count and the same MRL −0.195122.

**These are two genuinely different court judgments, not a duplicate.** The registry
headlines differ: *Civil Case No. Sor Wor. 1/2560 (Red Case No. Sor Wor. 6/2562)* vs.
*Civil Case No. Sor Wor. 4/2559 (Red Case No. Sor Wor. 7/2562) and Civil Case No.
Sor Wor. 6/2559*. They carry different `underlying_event_id` and different
`source_event_key` (`TPIPL_CASE_1_2560` vs `TPIPL_CASES_4_AND_6_2559`). Two separate
Supreme Court judgments on the same day legitimately produce two primary shocks.

**But the pipeline asserts they are one episode.** Both carry
`analysis_episode_id = SEC-4b2f559ab8f407c2d5d0eba5|2025-08-22`. That is why the cohort
has 34 events but only **33 unique analysis episodes**, and it is why
`V9EVT-a03ba2e4a20f294ba32aa4e8` (2025-06-26) records a `boundary_event_id` naming *both*
IDs.

Consequence, measured: because the two rows share one episode but not a boundary between
them, each measures the identical 82-observation window and reports the identical MRL, so
**one underlying trading path is counted twice in every full-cohort statistic.** The
(non-prespecified) paired/episode-level median MRL is −16.3866% against the reported
−16.9953%. The reported figure is arithmetically correct for N=34 as published; what is
unverified is whether the study unit should be 34 events or 33 episodes.

The manuscript's own `unique analysis episode` concept exists in the release
(`summary['unique_analysis_episodes']` in `e4_measure.py`) but is not reported in the
paper. This is a **scientific-unit question for the authors**, not an arithmetic error.
It affects one ticker, one date, and the fourth significant figure of the cohort median.

---

## S3 — 3 events, readable and verified but validity UNRESOLVED

These are **not defects**. The document was read, the facts are established, and the
registry honestly records that materiality or realization remains undetermined.

### 20. INTP — `E4PUB-d2a30a19c17dfd9345b9`
- Indonesia | 5 obs | MRL +0.018711 | recovered @1
- Artifact: indocement.co.id RUPST release, 21 May 2026 (readable, verified).
  Confirms EGMS approval to withdraw ~84.5m treasury shares via capital reduction
  (*"penarikan kembali … melalui mekanisme pengurangan modal"*). Also discloses a separate
  future buyback authorization — correctly **not** conflated with the cancellation.
- Why unresolved: shareholder authorization ≠ completed ministerial implementation.
- Action: none required for honesty. If an upgrade is wanted, obtain the completed
  capital-reduction registration.

### 21. LPB — `P2A32VN-718062e887e0688a62af52d6`
- Vietnam | 540 obs | recovered @1
- Artifact: LPBank disclosure 26 Mar 2024 of board resolution 857/2024 (OCR scan, readable).
  LPB is the *investor* buying LPBank Securities rights shares, not the rights issuer.
  Registry `corrected_family = INVESTMENT_OTHER_ISSUER` is consistent.
- Why unresolved: materiality of a related-party rights subscription is undetermined.
- Action: none required. Note the OCR diacritic corruption if comparing headlines.

### 22. BTS — `V9EVT-5f45fa1a661f2469d4dee7c3`
- Thailand | 60 obs | MRL −0.163866 | **administratively censored**
- Artifact: SET filing 27 Feb 2026, BTS acquired 100% of Westbridge Company Limited
  (readable, verified). Facts establish a completed acquisition.
- Why unresolved: materiality (THB 160m against BTS scale) unresolved.
- Action: none required. This is the cohort's only censored event and it is the boundary
  that truncates the other BTS event — see Phase 3.

---

## Not requiring review — 12 events

These 12 passed every Phase 1 check: artifact present, hash verified, text readable,
registry headline found in the text, underlying validity VALID, interpretation consistent.

SMGR, SCC\*, EXCL, 3816, TLKM, MINT, MAPI, AADI, BTS (`c2aab30…`), ADVANC, 6742, SCCC.

\* **SCC carries a separate caveat** — see `independent_review_findings.md` finding F-01.
Its source states the transaction was *below the disclosure threshold* while the registry
labels it a qualifying material change. It stays out of this section's clean list for that
reason even though every mechanical check passed.
