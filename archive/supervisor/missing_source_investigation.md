# Missing-source investigation — independent verification (parent audit)

Companion to `missing_source_investigation.md` (the delegated agent's report). This file
records what **I** re-tested myself, and corrects one provenance error in that report.

Disagreement recorded, not smoothed over: the agent stated the three Vietnam
`ATTACHMENT_SHA256` values live in
`_RECOVERY/staging/paper2_final_submission/P2_FINAL_PRIMARY_REGISTRY.csv`. That file has 107
rows and **no** `ATTACHMENT_SHA256` column. I found the actual declaration site —
`paper_outputs/paper2_primary_shock_recovery_a32/P2_A32_ATTACHMENT_TEXT_EXTRACTION_AUDIT.csv`
(17,549 rows) — and re-tested the claim from zero. The agent's *substance* survives; its
*citation* does not.

---

## 1. Bottom line

**All seven events were recovered from primary sources, and five of the seven contradict
their registry classification.** This replaces the prior audit's "7 UNRESOLVED" with a more
serious problem: the documents exist, and they show **misclassified evidence**, not missing
evidence.

Three of the seven are **byte-identical to SHA-256 values the release's own acquisition
registry declared**, complete with the original HOSE URL and filename — while the local file
is absent. The release recorded the hash of a document it never shipped.

---

## 2. What I verified, and how

### 2.1 Three hash-authenticated Vietnam documents

The acquisition registry records `attachment_sha256`, `raw_attachment_filename`,
`raw_attachment_url` and `attachment_local_path` for every HOSE attachment ever enumerated.
For three cohort packets it declares a hash and a live URL, and `attachment_local_path`
points at a file that **no longer exists**.

| Packet | Declared filename | Declared host |
|---|---|---|
| HA-0035 | `20240416_20240415 - CII - CBTT vv giam von dieu le KBTT.PDF` | `staticfile.hsx.vn` |
| HA-0257 | `20240906_20240906 - REE - Cong bo nhan duoc van ban cua SSC ve ho so CMCK co phieu REE cua PVPL.pdf` | `staticfile.hsx.vn` |
| HA-0055 | `20241007_20241004 - CII - Bao cao ket qua CMCK co phieu NBB.pdf` | `staticfile.hsx.vn` |

I re-downloaded two of them from those **original HOSE URLs** and hashed the bytes:

```
a5ac5c2af9722b8c57f0482bb7af486a91eaded94a5cce8b315f150ceb026a77  orig_HA0035.pdf   HTTP 200, 384,091 bytes
79dab5721023e3efbc738775faecffa1d564df1cd2e4fae32f6963f11f784e84  orig_HA0055.pdf   HTTP 200, 3,433,505 bytes
```

Both match the registry's declared `attachment_sha256` **exactly**, and match the agent's
captured copies exactly. These are the exchange's own bytes, not a secondary mirror. This is
the strongest provenance class available: declared hash + still-live primary URL + byte match.

### 2.2 HA-0055 — the most serious contradiction, read from the document

Registry: `INITIAL_DISCLOSURE`, event date 2024-10-07. Page 2/3 of the recovered PDF is headed:

> **III. Kết quả chào mua công khai** — "Results of the public tender offer"

with: 5,000,000 offered; **5,520,334 shares registered by 34 investors**; **5,000,000 actually
purchased from 34 investors**; VND 25,488; closed 01/10/2024; 54.55% → 59.54%.

This is a **result report of a completed tender**. The corresponding initial disclosure is
packet **HA-0050** (CII notice 660/2024/CV-CII, 14/08/2024, *"THÔNG BÁO CHÀO MUA CÔNG KHAI"*) —
**already in the cohort**, and verified by me in the image-only audit with the same 5,000,000
shares, same price, same 19/08–01/10 window.

So the event is dated to the **outcome announcement of a shock eight weeks earlier**, and the
same underlying transaction sits in the cohort twice (HA-0050 and HA-0055). That is a
look-at-the-outcome defect in event construction, not a metadata slip.

### 2.3 BJC — follow-up, from the filing's own text layer

> "…according to the information the company disclosed to the Stock Exchange on
> **December 17, 2025**, the Company considers it appropriate to disclose its
> **deleveraging plan and asset disposal approach**…"

> "the above figures and plans are **preliminary estimates** from the Management Committee and
> **may change** depending on market conditions, negotiation processes, and transaction terms."

A clarification about **financing**, referring to a 17 Dec 2025 disclosure, explicitly
preliminary. `INITIAL_DISCLOSURE` contradicts the document; `M_AND_A` is a poor family fit for
a deleveraging plan.

### 2.4 PTPP — zero-fine first warning

> "Bursa mengenakan sanksi berupa **Peringatan Tertulis Pertama** kepada PTPP dan PNMP atas
> keterlambatan penyampaian Laporan Kesiapan Dana untuk Pelunasan Efek"

Reporting table: deadline **7 Juni 2024**, submitted **10 Juni 2024** — three days late. The
mildest available sanction, issued **jointly** with PT Permodalan Nasional Madani, for a
**debt repayment-fund readiness report** (not the financial statements the headline implies).
Registry rates it `POTENTIALLY_MATERIAL` with MRL −0.2887 — contradicted by the document.

The release logged this packet `NOT_ATTEMPTED_HOST_ACCESS_BLOCK` on "IDX 403 / Cloudflare";
the recorded URLs now return HTTP 200. It had never been read by anyone in the pipeline.

### 2.5 GGRM — event date 28 February 2025

IDX form text layer: `Tanggal Kejadian 28 Februari 2025`. Registry's 2025-03-03 is the
disclosure timestamp (announcement stamped 2025-03-03T15:34:24, which the registry also
records). Substance confirmed: authorised capital Rp 8.0tn → Rp 300bn at a **99.99%-held
subsidiary**; GGRM's own issued capital untouched; the `Dampak` field points to an attachment
asserting no operational, legal or financial impact.

### 2.6 CII HA-0035 and REE HA-0257

- **HA-0035**: disclosure 380/2024/CV-CII dated **15/04/2024** (registry's 16/04 is the HOSE
  dissemination time). Board resolution 81/NQ-HĐQT reducing charter capital at Công ty TNHH
  MTV Khu Bắc Thủ Thiêm (100%-owned), VND 1,500bn → 1,265bn, CII's ownership unchanged. A
  realised board decision, but the affected capital is the **subsidiary's**.
- **HA-0257**: REE disclosure 258/CĐL.2024 (06/09/2024) enclosing SSC letter 5480/UBCK-QLCB
  (27/08/2024) — a **receipt that a tender dossier is complete**, not an approval and not
  evidence any shares were acquired. REE is the **target**; the offeror is Platinum Victory
  Pte. Ltd. The initial offer disclosure was the prior day (packet HA-0285).

### 2.7 BCP — facts correct, framing weakest

SET filing 12000/022/2024 and TRIS report 168/2024 confirm A → A+, stable, 30 September 2024.
Date, issuer, direction, outlook all match. Caveats: three instruments at two notches, and it
is a **rating agency's action relayed same-day by the issuer** — no issuer decision, no
transaction.

---

## 3. Status register

| # | Event | Verified finding | Status |
|---|---|---|---|
| 1 | CII `…5379a84d` HA-0035 | 380/2024/CV-CII, 15/04/2024, res. 81/NQ-HĐQT, subsidiary VND 1,500→1,265bn | **VERIFIED** (date/focal caveats) |
| 2 | REE `…bb0ffbd6` HA-0257 | 258/CĐL.2024 enclosing SSC 5480/UBCK-QLCB; completeness receipt; REE is target; follow-up to HA-0285 | **VERIFIED** (role wrong) |
| 3 | CII `…ec576e77` HA-0055 | "Kết quả chào mua công khai" — tender **results**; duplicates HA-0050 transaction | **VERIFIED** (most serious) |
| 4 | GGRM `…32d2d5a4` HA-0248 | E0001/GG-30/III-25; event 28/02/2025; 99.99% subsidiary; no stated impact | **VERIFIED** (date/focal/impact) |
| 5 | PTPP `…de73de3e` HA-0191 | Peng-S-00020/BEI.PLP/06-2024; first written warning, zero fine; 7→10 June delay; joint with PNMP | **VERIFIED** (materiality contradicted) |
| 6 | BJC `…e7e67abe` HA-0234 | CGD 003/2026; refers back to 17 Dec 2025; deleveraging plan; preliminary | **VERIFIED** (follow-up confirmed) |
| 7 | BCP `…fbd93fa4` HA-0091 | A→A+ stable, 30 Sep 2024, three instruments | **VERIFIED** (framing caveat) |

**7 verified, 0 unresolved.** The prior "7 UNRESOLVED" is superseded. The live issue is that
five of the seven need classification correction.

---

## 4. What this means, precisely

1. **The S1 defect was a sealing defect, not an evidence defect.** Three documents were
   downloaded, hashed and indexed by the pipeline, then omitted from the seal. Fixing the seal
   is packaging work.
2. **Fixing the seal converts seven unknown events into five documented event-design
   problems.** `disclosure_role` and event-date fields are wrong for HA-0055 (result not
   initial), HA-0234 (clarification not initial, and not really M&A), HA-0257 (procedural
   receipt; target not offeror), HA-0191 (routine zero-fine censure), and HA-0035/HA-0248
   (focal entity is a subsidiary).
3. **Two events carry the least defensible shock framing:** HA-0055 (dated to the outcome
   announcement) and HA-0091 (a rating agency's action, no issuer decision).
4. **The PTPP `POTENTIALLY_MATERIAL` label cannot survive** a zero-fine first warning for a
   three-day debt-report delay, whatever the price path did.
5. **If HA-0055 is a result report of the HA-0050 transaction, the cohort contains a duplicate
   underlying transaction** — so the 34-event count overstates independent primary shocks by
   at least two, independent of the TPIPL shared-path issue.

---

## 5. Honest limits

1. **I did not prove the recovered file is the exact artifact the sampling frame drew**, except
   for the three hash matches and GGRM's exact timestamp. For REE, PTPP, BJC and BCP the
   document matches headline, date and issuer — strong, but weaker than byte-identity.
2. **Six of the seven are image-only scans.** The BJC, PTPP and GGRM findings above come from
   real text layers, not OCR. Where a figure could not be read it is not asserted.
3. **Two release access conclusions are stale.** IDX 403 was transient; the HOSE JSON APIs are
   genuinely dead but the `staticfile` PDF path works. Any "inaccessible" claim carried forward
   from the release must be re-tested.
4. **This does not show the cohort is wrong.** It shows seven events now have primary documents
   and five of those contradict the registry's event design. The remedy is an author decision.

Reproduce: `scripts/verify_provenance.py`, `scripts/verify_f1_v2.py`. Records:
`outputs/provenance_verification.json`, `outputs/sources/missing_source_investigation.json`,
`outputs/sources/evidence_matrix_34.csv`, captured PDFs in `outputs/sources/captured/`.
