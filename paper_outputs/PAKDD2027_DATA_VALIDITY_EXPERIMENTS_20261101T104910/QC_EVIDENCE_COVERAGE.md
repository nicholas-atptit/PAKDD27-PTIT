# QC Evidence Coverage

## 1. What counts as evidence here

| Evidence type | Available? | Used for | Independence from QC rules |
|---|---|---|---|
| Human-adjudicated labels | **None exist.** `SEMANTIC_HUMAN_QA_V9.csv` reports `NOT_RUN_NO_HUMAN_LABELS`; `SEMANTIC_HUMAN_REVIEW_BLINDED_V9.csv` has 600 rows, all `PENDING_HUMAN_REVIEW`; `human_semantic_validated_v9=False` for all 25,657 in-scope rows. | — | — |
| AI-adjudicated reference labels, registry (107 rows) | Produced here: `vdq/reference_labels.py`; `EVENT_ADJUDICATION_LEDGER.csv` column `reference_label_ai` | In-sample QC2–QC4 metrics | **Weak.** Same records used to develop the rules; same AI agent. Exploratory. |
| AI-adjudicated reference labels, held-out (176 rows) | Produced here, blinded: `evidence/HELDOUT_SAMPLE_BLINDED.csv` → `evidence/HELDOUT_AI_ADJUDICATION_LABELS.csv` | Out-of-sample detector metrics; false-exclusion estimate | **Partial.** Sample drawn after the ruleset v1.1 freeze (hashes in `config/RULESET_FREEZE_V1_1.txt`). Labels assigned without detector output. Same AI agent wrote rules and labels. **Not human ground truth.** |
| Official exchange disclosures | 25,657 in-scope disclosure records (headlines; Vietnamese bodies for 330 candidates) | Stale/suspension confirmation (QC7), reference validity (QC8), registry semantics | **Strong** for QC7 and QC8: the disclosures are separate records from the price rows |
| Cross-sectional market data pattern | Full panel | Distinguishing market-wide provider gaps from security-specific suspension | **Strong:** a pattern across other securities, not the flagged row's own volume |
| Instrument metadata | Warrant suffix `-W<n>` in exchange headlines; no separate instrument master in the repository | QC2 instrument | Moderate (headline-derived) |
| Trading-status records (official suspension calendars) | **Not available** in the repository | — | Gap |
| Rights terms | `P2_A32D_RIGHTS_TERMS_AUDIT.csv`; terms not complete for any rights event | Rights outcome eligibility | Frozen evidence; not re-acquired |

## 2. Coverage by object

| Object | Population | Evaluated | Evidence |
|---|---|---|---|
| Frozen primary registry | 107 | **107 (100%)**, every headline read (Vietnamese body text for all 58 Vietnamese rows) | AI-assisted, provisional |
| Rejected in-scope disclosures | 25,550 | 176 held-out stratified (12 strata, market × detector stratum); design weights in `evidence/HELDOUT_STRATA.csv` | AI-assisted, blinded |
| Price rows | 297,736 (296,741 panel + 995 SCB overlay) | **All** classified by QC7 | Flagged runs checked against official disclosures and the cross-sectional pattern: 27/32 runs confirmed, 5 unverified |
| Event references | 104 events with price series | All 104 | THAI official disclosures (court rehabilitation; SET approval of trading resumption from 4 Aug 2025) |
| Official share-suspension disclosures | 8 suspension-type records matched to the panel (3 THAI, 1 YTLPOWR, 4 Vietnamese bond delistings) | All 8 | Disclosure-to-price check (`outputs/PRICE_SUSPENSION_DISCLOSURE_CHECK.csv`) |

## 3. Coverage by market (registry + held-out)

See `outputs/CROSS_MARKET_QC_SUMMARY.csv`.

- **Registry events:** Indonesia 11, Malaysia 2, Thailand 36, Vietnam 58.
- **Held-out sample:** 44 per market.
- **Coverage asymmetry.** Malaysia has only 2 registry events, so registry-level QC metrics there are uninformative. The held-out Malaysian sample is dominated by "Changes in Sub. S-hldr's Int" and Chapter 10 transaction notices, which exposed the insider detector's English/Malay weakness.

## 4. What cannot be concluded

- **Human-verified precision and recall:** `NOT_ESTIMABLE`. No human labels exist.
- **Recall of the original registry (false exclusions):** estimable only with high uncertainty. 14/176 held-out rows were labelled qualifying; the design-weighted estimate is 590 of 25,550 rejected disclosures (SE ≈ 431). Most of that weight comes from one Malaysian low-prior-stratum record (weight ≈ 429). The concept-flagged strata alone imply about 160.
- **Completeness of the corrected registry:** not established. The corrected pipeline removes invalid records but does **not** add missed primaries, which would require full-population human adjudication.
- **Rights-event outcome eligibility:** unchanged (terms unavailable). Not re-acquired.
