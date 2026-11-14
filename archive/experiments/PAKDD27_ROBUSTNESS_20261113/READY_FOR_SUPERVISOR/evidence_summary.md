# Evidence summary — 34-event source audit

**Date:** 2026-11-13 · **Cohort:** `FINAL_EVENT_LEVEL_OUTCOMES.condition == FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS` (34 events)
**Release audited:** `PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z` (read-only; nothing written inside `K:/VSEF NEW PAPER`)
**Detail:** `source_audit/evidence_audit.md` · `source_audit/event_evidence_ledger.csv` · `source_audit/texts/` (extracted text) · `source_audit/_page_images/` (page images from the scans)

## Bottom line

Document custody is solid; event verification is not. All **27** captured documents exist and are **byte-identical to their declared SHA-256** (27/27, and each file name *is* its content hash). But **7 events have no artifact**, **12 documents have no text layer**, and, after reading the scans visually, the release's "15 readable" becomes **26 events with readable evidence**. Two documents **contradict** the premise that they are qualifying primary disclosures, and 8 more support less than their label claims.

## Classification (historical labels preserved, not replaced)

| | Events | Which |
|---|---|---|
| **SOURCE_CONFIRMED** | **16** | SMGR, PVD, SAB, HAG, CII 2024-08-15, DHG, EXCL, 3816, TLKM, TPIPL 2025-08-21 ×2, KBANK ×2, BTS 2024-07-26, ADVANC, SCCC |
| **PARTIALLY_VERIFIED** | **8** | INTP, LPB, MINT, MAPI, TPIPL 2025-12-22, TPIPL 2025-06-26, AADI, 6742 |
| **UNRESOLVED** | **8** | CII 2024-04-16, CII 2024-10-07, REE, GGRM, PTPP, BJC, BCP (no artifact); KBC (blank scan) |
| **CONTRADICTED** | **2** | **SCC**, **BTS 2026-02-27** |

## The four verification questions

| question | answer |
|---|---|
| (a) does the claimed document exist on disk? | **27 / 34 yes**, 7 no |
| (b) does its SHA-256 match the declared hash? | **27 / 27 yes** (recomputed from bytes; the prior ledger's "match" is guaranteed by construction because the declared hash is the file name) |
| (c) is the text layer readable? | 15 by machine; **11 more readable only as page images** (I extracted and read them); **1 unreadable** (KBC blank/faint scan) |
| (d) any statement contradicting a qualifying primary disclosure? | **Yes — 2**: SCC and BTS 2026-02-27. Two TPIPL filings separately state the judgment has **no material impact** on finances |

## Findings that change how the cohort can be described

1. **SCC says its own disclosure was not required.** The certified `SOURCE_CONFIRMED` document states the transaction is 1.75 % of total assets (1.78 % combined) and "**the disclosure of this transaction is not required pursuant to disclosure rule for the acquisition and disposition of assets**"; the SCGP page repeats it at 10.94 %/12.51 %. The acquisition itself (44.48 % of Fajar, USD 652.42 m) is confirmed — the *disclosure obligation* is denied by the issuer.
2. **BTS 2026-02-27 says the same**: "the transaction does not fall under the disclosure requirement… Material Transactions". It is also the cohort's **only censored row** and its smallest transaction (THB 160 m).
3. **"10 image-only scans" is actually 12.** No file supports the number 10; the prior audit's own ledger shows 12 zero-text rows. 11 of the 12 are now read; only KBC remains `IMAGE_ONLY_NOT_READ`.
4. **REE is not the event it is labelled as.** No artifact, and the headline is the securities commission's letter *about a tender-offer dossier*, not an M&A disclosure. The genuine REE tender announcement (`P2A32VN-8a9873be…`, 2024-09-05) is a different event — with a document that *is* in the release — and `bb0ffbd` is recorded as its censoring boundary. This is the likely origin of the earlier "REE contradiction".
5. **CII is three rows with three different problems** and no single contradiction: 2024-08-15 is a genuine, readable tender offer; 2024-04-16 and 2024-10-07 have no document, and the latter is a tender *result* report that doubles as the 08-15 row's boundary.
6. **The 7 no-artifact events are the release's own `SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY` rows** — the release already knows. Three of them are not issuer-initiated material disclosures even in principle (a regulator's letter, a listing sanction against the issuer, a clarification of an earlier disclosure).
7. **Count 33 security-days, not 34.** Both TPIPL 2025-08-21 rows share reference price (0.786757), session (2025-08-22), MRL (−0.195122) and recovery window (13).
8. **5 of 34 rows have positive MRL** (INTP +1.9 %, LPB +0.3 %, CII +4.2 %, KBANK +0.6 %, MAPI +13.9 %, all `rec_obs` = 1), so a "34 failures" denominator is not right on the release's own metric — 29 rows are negative.
9. **Three artifacts post-date their event**: MAPI's KSEI letter is 40 days later, 6742's offer document 13–17 days later, and MINT's filing reports an award received 233 days earlier. Document retrieved ≠ event-date disclosure.
10. **`evidence/DOCUMENT_PAGE_RENDER_INDEX.csv` indexes 958 page images that are not in the release** (only 19 contact sheets exist, and only those 19 are in `SHA256SUMS.txt`). The "all_pages_rendered = True" flag cannot be used as evidence of visual coverage.

## Release integrity (checked, not assumed)

1,072 manifest entries: **1,071 byte-identical, 0 missing, 1 changed** (`README_REPRODUCE.md`, commentary, already logged as ISS-05). This matches both the release's own `SEAL_VERIFICATION.json` (`status: FAIL`) and the sibling `release_integrity_note.md`. No evidence file differs from the manifest; every measurement above was taken on the manifest-matching bytes.

## Recommended handling

Keep the 16 confirmed events; **drop or re-word SCC and BTS 2026-02-27**; move the 8 unresolved events into an explicitly "evidence unavailable" block; report **33 security-days** and **29 negative-MRL rows**; and replace "10 image-only / 15 readable" with "12 image-only, 11 read visually, 15 machine-readable". Nothing was reclassified in the release — the historical label sits next to my assessment in every row of `event_evidence_ledger.csv`.
