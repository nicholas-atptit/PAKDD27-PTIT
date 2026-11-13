# QC Residual Failures

Failure modes found **after** the corrected pipeline was built. They are kept separate from the 18 events flagged by the previous audit. Evidence for each is in `outputs/QC_FALSE_POSITIVE_FALSE_NEGATIVE_AUDIT.csv`, `outputs/RESIDUAL_SCAN_CORRECTED_COHORT.csv` and `outputs/PRICE_FLAG_RUN_EVIDENCE.csv`.

## Stopping rule

There was one residual-failure revision cycle (v1.0 → v1.1: canonicalization rules C5/C6), triggered by inspecting groupings, not outcomes. A single defect found by a unit test was then fixed (v1.1.1); it was verified to leave every output byte-identical. No further rule changes were made. Anything still unresolved goes to the human-review queue below.

## Residual failures and their status

| # | Failure mode | Evidence | Status |
|---|---|---|---|
| R1 | **Canonicalization v1.0 missed update chains** when the later notice names the target by company name, not ticker: SAB 2024-12-27 (target "Bia Sài Gòn Bình Tây" = SBB), REE 2024-10-23 results, MAPI 2026-05-11. QC4 v1.0 recall was 8/12. | QC4 v1.0 FN rows | **Corrected in v1.1** (C5/C6); recall 11/12. Effect: B5 v1.0 → v1.1 changes Recovery@100 from 91.43% to 93.94% and RMST100 from 12.49 to not supported. Both versions are reported. |
| R2 | **Same-session distinct events are merged by C2:** TPIPL 2025-08-21, two Supreme Court judgments in different civil cases. | QC4 FP | Unresolved by design. Paths cannot be separated on one session, so C2 records a *joint shock*. Disclosed as a semantic FP of duplicate detection. |
| R3 | **YTLPOWR suspension-pending-announcement (5/27) and the announcement (5/28) map to different sessions**, so they are not merged. | QC4 FN (v1.1) | Unresolved. Minor path effect (the announcement path starts one session later); listed for review. |
| R4 | **Insider/holder-trade detector does not transfer to English/Malay disclosures:** "NON RELATED PARTY TRANSACTIONS" and "RECURRENT RELATED PARTY TRANSACTIONS" fire falsely; "Changes in Sub. S-hldr's Int" and "Ownership Report" are missed. | Held-out precision 8/21 = 0.38 [0.21, 0.59], recall 8/21 = 0.38 | **Not corrected** (stopping rule). It has no effect on the registry, whose 38 detections are all Vietnamese and all confirmed. It must be fixed and re-evaluated before the gate is applied to any new population. |
| R5 | **Warrant detector covers listing administration only**, not warrant exercise or right-adjustment notices (JMART-W6 exercise; VGI-W3 adjustment). | Held-out FN 2 | Definitional. Neither record is a primary, so there is no downstream effect. Documented. |
| R6 | **Suspension-evidence lexicon matches bond delisting** ("hủy niêm yết trái phiếu": LPB, BID, HDB bonds). | `PRICE_SUSPENSION_DISCLOSURE_CHECK.csv` | No effect: these securities had no zero-volume runs. A bond-instrument guard is needed before reuse. |
| R7 | **Five flagged stale runs have no independent evidence:** TRUE Feb–Mar 2023, THAI Feb–Apr 2021, KBANK Aug and Sep 2024, TINS Oct 2025. | `PRICE_FLAG_RUN_EVIDENCE.csv` (`UNVERIFIED`) | Kept flagged under the combined-evidence rule. Verified: **no** B0 or B5 outcome path overlaps any unverified run. The only corrected path touched by any flagged run is TU (568 → 563 observations), and that run is a *verified* market-wide gap. |
| R8 | **Original registry false exclusions:** rejected disclosures that qualify under the frozen ontology. Examples: WSKT PKPU insolvency proceedings (4 in the sample), regulatory penalties (HCM, REE customs), court decisions (ADVANC, NVL arbitration), major contracts (PGAS, MISC), an issuer rights offering record date (SHB 2026), a takeover result (SCCC). | 14/176 held-out labelled Y; weighted estimate 590 (SE 431) | **Not corrected.** The corrected registry is a *cleaned subset*, not a complete registry. Adding primaries requires full-population human adjudication. Several Y cases (WSKT, REE, HCM) would also introduce new next-shock boundaries for existing events. |
| R9 | **Limited-evidence observations remain in paths:** isolated zero-volume, unchanged days below the run threshold. | `RESIDUAL_SCAN_CORRECTED_COHORT.csv` | Accepted by policy (a zero-volume day alone is not invalid) and disclosed. |
| R10 | **Vietnamese suspensions are invisible to QC7:** VCI rows have no zero volume, so suspended days are absent rather than carried. | Panel profile (Vietnam zero-volume share 0) | The valid-observation clock skips them, which is correct. Reference staleness is checked through the calendar gap (QC8). |
| R11 | **Review queue (8 registry rows):** INTP plan, GGRM and CII subsidiary capital reductions, MAPI MTO plan, TU rating affirmation, THAI resumption notice, BTS compound announcement (reference = review), and 6742 (R3). | `EVENT_ADJUDICATION_LEDGER.csv` `human_review_queue` | Requires a human. B5 includes review-status events; B5_STRICT excludes them (n = 28). |

## New failure modes vs. the previous audit

The previous audit identified 18 flagged outcome events and the rights/canonicalization problems. This experiment adds:

- **R1:** update chains named by company name.
- **R2:** same-session co-occurrence.
- **R4–R6:** detector and lexicon transfer failures.
- **R7:** market-wide provider gaps on 9–15 Jul and 16–20 Sep 2024, affecting 20+ Thai securities.
- **R8:** quantified false exclusions.
- **Root cause of the NVL mislabel:** accent-optional `n[oổ]` plus an unbounded `kho` in the frozen fire lexicon. The company name "No Va" + "khoản vay" (loan) matched.
- **Root cause of the rights mislabel:** subject-agnostic `quyền mua cổ phiếu`.
