# Image-only source verification — all ten documents read

**Scope.** The prior audit left ten of thirty-four cohort outcomes resting on image-only
scans whose page rasters were never shipped: it re-rendered two (PVD, SAB) and left ten
unread. This document closes all ten. Every page of every available source was rendered and
read directly. No conclusion here rests on OCR text, filenames, metadata, or automated
classification.

**Method.** `scripts/render_unread_10.py` renders every page with `pypdfium2` at 190 dpi and
recomputes SHA-256 for each PDF before reading. Where a digit was ambiguous, the page was
re-rendered at 600–800 dpi and binarised (`scripts/crop_headers.py`) and re-read. Thirty-six
pages in total. All ten documents hashed to their declared lineage value (**10/10**), so the
bytes read are the bytes the release shipped.

---

## Verdict

| | n |
|---|---:|
| Documents read | **10** |
| Pages read | **36** |
| SHA-256 verified before reading | **10 / 10** |
| Event identity established against the document | **10 / 10** |
| Identity contradicted by the document | **0** |
| Documents with at least one registry-annotation discrepancy | 4 |
| Significant registry-annotation discrepancies | **4** |
| Discrepancies that change a reported statistic | **0** |

**All ten events move from `RETAINED_COMPARABILITY_POLICY_..._SOURCE_IMAGE_ONLY` (unread) to
`SOURCE_RERENDERED_VERIFIED`.** The prior audit's open count of 20 manual-review items falls
to 10, and the "10 image-only documents never read" limitation is fully retired.

Two apparent contradictions were investigated and **withdrawn**; they are recorded below
because a reviewer who hides their own false positives is not doing the job.

---

## Per-document findings

### TPIPL — HA-0204 · `V9EVT-90d9a1f3e0fffeb4ab532096`
Thor Hor 027/2568, 22 Dec 2025. Civil Case Sor Wor. 5/2559 (Red 5/2562); Supreme Court
Judgment 3711/2568 read 17 Dec 2025. Principal THB 1,498,082,820; 12,484,023.50 metric tons;
attorney fee THB 100,000. **Identity VERIFIED**, date matches.
*Discrepancy:* the registry says provisions covered "three disputes"; the letter says **five**
cases, ~47.9m tons, ~THB 479m. Annotation only — no reported statistic depends on it.

### TPIPL — HA-0010 · `V9EVT-a03ba2e4a20f294ba32aa4e8`
Thor Hor 016/2568, 26 Jun 2025. Civil Black Case Sor Wor. 2/2561 (Red 1/2563); Supreme Court
Judgment 1328/2568 read 24 Jun 2025. **Identity VERIFIED**, date matches.
*Discrepancy — digit transposition:* registry records the mineral value as **THB 62,289,900**;
the letter says **Baht 62,289,990** (and spells it out in words). No statistic derives from
this figure; the MRL comes from the price panel.

### TPIPL — HA-0044 · `V9EVT-5928ab7bdb9fd4c1aa8cfada`
Thor Hor 021/2568, 21 Aug 2025. Civil Case Sor Wor. 1/2560 (Red 6/2562); Judgment 1830/2568
read 19 Aug 2025. Principal **THB 305,139,955** — matches the registry exactly. Attorney fee
THB 40,000. "No material impact" statement confirmed on page 2. **Identity VERIFIED. No
discrepancy.** The registry's note that this is a different case from Sor Wor 4/2559 and
6/2559 is confirmed by the document.

### TPIPL — HA-0190 · `V9EVT-770f8f78b970ccbd1b6f6fb6`
Thor Hor 022/2568, 21 Aug 2025. **One letter, two separate civil cases**: Sor Wor. 4/2559
(Red 7/2562) and Sor Wor. 6/2559 (Red 8/2562); Judgments **1329–1330/2568** read 19 Aug 2025.
Case 1: THB 3,782,684,911.20 / 31,522,374.26 tons. Case 2: THB 293,748,811.20 / 2,447,906.76
tons. Attorney fees THB 200,000. **Identity VERIFIED.**

This is a genuine second event, distinct from HA-0044 — but it also **sharpens the study-unit
problem**. HA-0044 records *one* case, HA-0190 records *two* cases, and both rows share one
price path. The cohort is therefore heterogeneous in event granularity as well as double-
counting one trading path. That is a new observation this audit adds: the 34-vs-33 episode
question is not only "one path counted twice", it is "the event record is not a consistent
unit of analysis".

### CII — HA-0050 · `P2A32VN-dedcd74a9000afbb05573dc8`
660/2024/CV-CII, 14 Aug 2024. Initial tender **notice** (THÔNG BÁO CHÀO MUA CÔNG KHAI) for
5,000,000 NBB shares at VND 25,488, subscription 19 Aug–1 Oct 2024, agent Viet Thanh
Securities. Board resolution 94/NQ-HĐQT dated 18 Jul 2024. **Identity VERIFIED**, date matches,
focal entity and instrument correct.

> **False positive withdrawn.** Section VII shows 59.54% post-offer and Section V shows 54.55%,
> which first appeared to contradict the registry's 54.53% → 59.52%. Page 7 resolves it: the
> document reports **both** bases. CII **alone** holds 54,618,432 = **54.53%**, rising to
> 59,618,432 = **59.52%**; adding 19,200 related-person shares gives 54.55% → 59.54%. The
> registry is **correct** and internally consistent. Arithmetic: 54,618,432 / 100,159,795 =
> 54.5313%; 59,618,432 / 100,159,795 = 59.5233%. Recorded because accepting the first read
> would have produced a false finding against an accurate registry.

Also confirmed: Section XII states the offer may only begin **after written UBCKNN approval**,
so at the filing date approval was a future condition. This is a registration-stage notice, not
an approval — and `materiality_status = UNDETERMINED_EXISTING_CONTROL` is the right label for
an incremental purchase by an existing controller.

### HAG — HA-0004 · `P2A32VN-c7fff9a64ecd0c7458bfac5c`
Cover 33/24/CBTT-HAGL dated 29 Dec 2024; decision 3495/QĐ-XPHC-KG; received 28 Dec 2024.
Fine **VND 159,049,196**; additional tax **VND 721,995,983**; late payment **VND 92,845,018**;
carried-forward loss VND 1,685,842,939,403. **All three amounts match the registry.**
*Discrepancy — date:* the registry records the decision as dated **23 December 2024**; the
decision itself is dated **25 December 2024** (confirmed on three independent reads, including
a 600 dpi binarised header crop). The effective session is driven by the disclosure date, so no
statistic moves; the annotation is simply wrong.

### KBC — HA-0015 · `P2A32VN-6d8a9894f16cb4cf8d7ff665`
Cover 2012.1/2024/KBC-CK and decision 4763/QĐ-XPHC, both 20 Dec 2024, Bắc Ninh Tax Department.
Fine **VND 91,734,245**; additional CIT **VND 71,171,227**; late payment **VND 29,016,509**;
VAT credit reduction **VND 2,564,213,925** — all match the registry.
*Discrepancy — field semantics:* the registry labels **VND 319,920,107,171** as the "carried
loss reduction". It is not. The **reduction** is VND 2,819,534,882; VND 319,920,107,171 is the
**remaining** carried-forward 2022 loss *after* the adjustment. A reader comparing the two
registries would mis-state the size of the adjustment by two orders of magnitude.

### DHG — HA-0276 · `P2A32VN-e9ef6e19e3ceb8021385f011`
Cover 139.1/DHG-FN dated 4 Dec 2024; decision 2207/QĐ-XPHC dated 3 Dec 2024, Cần Thơ Tax
Department. Total recovered tax plus fine **VND 434,855,798** — matches the registry exactly.
**Identity VERIFIED, date matches, no discrepancy.**

> **False positive withdrawn.** A low-resolution read suggested the decision was "220 or 920"
> dated 05/04/2024. A targeted 600 dpi crop resolved it unambiguously as **2207/QĐ-XPHC dated
> 03/12/2024**, exactly as the registry states. Recorded because this is precisely the error
> class this audit exists to avoid, and it was caught only by re-rendering rather than by
> accepting a plausible-looking read.

### KBANK — HA-0102 · `V9EVT-5ba2b7d57995be18d7a2e037`
ST. 0018/2024, 2 Dec 2024. The Management Committee **approved KIV to enter into** a share
purchase agreement for the T2P Holdings companies; KIV (100% KBank-owned) holds **50.16%** of
T2PH, with T2P, Lendnovate and DeepBLOK at 100% through the group. Bank of Thailand approval
already granted for conglomerate inclusion. **Identity VERIFIED.**
The document does **not** state the SPA was signed or the acquisition completed. The registry's
`MAJORITY_CONTROL_ACQUISITION_ANNOUNCEMENT` and `UNRESOLVED` validity are therefore both
correct and appropriately conservative — this is a commitment stage, not a completed deal.

### KBANK — HA-0214 · `V9EVT-68f8e0b4d3b15a27615b699b`
ST. 0024/2025, 15 Oct 2025. The share subscription agreement for Atome (Thailand) was entered
into on **15 October 2025**; KBank indirectly holds **50% plus 1 share** via KIV. BOT approval
dated 15 May 2025 is correctly *not* used as the event date. **Identity VERIFIED, no
discrepancy.** `SIGNED_MAJORITY_CONTROL_ACQUISITION` is accurate — signed, not completed.

---

## What this changes, and what it does not

**Changes.** Ten outcomes that previously rested on no readable evidence now rest on a
document that was read, page by page, by the auditor. The registry's identity, date, focal
entity and instrument assignments survived for all ten. Every discrepancy found is in a
*descriptive annotation* field, not in an estimand input.

**Does not change.** Not one reported statistic moves. MRL, recovery, RMST, episode counts and
the matched-pair results are computed from the price panel; none of the four discrepancies
enters the computation. The strict-source-confirmed count stays at 2: these ten were never
claimed as strict, and reading them does not promote them, because several record an
*announcement* or an *authorisation* stage rather than a completed realisation.

**Scientific consequence.** The evidence-coverage limitation narrows materially (from "10
unread image-only documents" to zero) but the two structural limitations do not move: seven
outcomes still have no recoverable artifact, and there is still no human-labelled validation
set, so classification accuracy remains **NOT ESTABLISHED**. Reading ten more documents
correctly does not substitute for a labelled benchmark.

**Manuscript sections affected.** The Limitations paragraph that counts unread image-only
documents must be updated from 10 to 0. The coverage footnote (27/34 documented) is unchanged.
No Results or Abstract number changes. The HA-0190 heterogeneous-granularity observation
belongs in the study-unit limitation alongside the 34-vs-33 episode sensitivity.

---

## Status register for Priority 1A

| Doc | Event | Original problem | Evidence inspected | Verified finding | Status |
|---|---|---|---|---|---|
| TPIPL HA-0204 | `…90d9a1f3` | image-only, unread | 1 page, 190 dpi | Judgment 3711/2568, THB 1.498bn, identity confirmed | **VERIFIED** |
| TPIPL HA-0010 | `…a03ba2e4` | image-only, unread | 1 page + crop | Judgment 1328/2568; amount is 62,289,990 not 62,289,900 | **VERIFIED** (registry annotation wrong) |
| TPIPL HA-0044 | `…5928ab7b` | image-only, unread | 2 pages | Judgment 1830/2568; THB 305,139,955 matches | **VERIFIED** |
| TPIPL HA-0190 | `…770f8f78` | image-only, unread | 2 pages | Two cases in one letter, Judgments 1329–1330/2568 | **VERIFIED** (adds granularity issue) |
| CII HA-0050 | `…dedcd74a` | image-only, unread | 12 pages | Notice 660/2024; 54.53%→59.52% CII-alone basis correct | **VERIFIED** |
| HAG HA-0004 | `…c7fff9a6` | image-only, unread | 4 pages + crops | Decision 3495 dated **25** Dec, not 23; amounts match | **VERIFIED** (date annotation wrong) |
| KBC HA-0015 | `…6d8a9894` | image-only, unread | 6 pages | Amounts match; loss-reduction field conflated | **VERIFIED** (field semantics wrong) |
| DHG HA-0276 | `…e9ef6e19` | image-only, unread | 5 pages + crop | Decision 2207 dated 03/12/2024, VND 434,855,798 | **VERIFIED** |
| KBANK HA-0102 | `…5ba2b7d5` | image-only, unread | 2 pages | SPA approval, not completion; 50.16% T2PH | **VERIFIED** |
| KBANK HA-0214 | `…68f8e0b4` | image-only, unread | 1 page | Agreement 15 Oct 2025; 50%+1 share | **VERIFIED** |

Reproducible artefacts: `outputs/image_only_verification.json`,
`outputs/unread_10_manifest.csv`, `renders/` (36 PNG pages at 190 dpi),
`scripts/render_unread_10.py`, `scripts/crop_headers.py`.
