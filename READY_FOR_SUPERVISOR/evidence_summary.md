# Phase 1 — Evidence audit of the 34 final-cohort outcome events

Audit performed: 2026-11-12
Auditor role: independent evidence audit (read-only)
Release audited: `K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`
Cohort selector: `FINAL_EVENT_LEVEL_OUTCOMES.csv`, `condition == FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS`
Manuscript audited: `PAKDD2027_LAB_FINAL_SOURCE/main.tex` (extracted to `source_inventory/manuscript_source/`)

No pipeline was rerun. No label, threshold, inclusion rule or manuscript value was modified.
All writes went to `PAKDD2027_AUDIT_20261112/`.

---

## 1. Cohort extraction — reconciled

| Quantity | Manuscript / target | Reproduced | Status |
|---|---:|---:|---|
| Outcome events | 34 | **34** | PASS |
| Unique event IDs | 34 | **34** (0 duplicates) | PASS |
| Securities | 27 | **27** | PASS |
| Markets | 4 | **4** (TH 14, VN 10, ID 8, MY 2) | PASS |
| Active candidate events | 46 | **46** (`FINAL_EVENT_TIMELINE.active == True`) | PASS |
| Review-registry disclosures | 359 | **359** | PASS |
| Registry validity split | 203 / 116 / 40 | **203 / 116 / 40** | PASS |
| B0 outcomes | 57 | **57** | PASS |
| B0 securities | 33 | **33** | PASS |
| Source-linked matched pairs | 18 on 14 securities | **18 on 14** | PASS |
| Same-record unsourced diagnostics | 7 | **7** | PASS |
| Strictly source-confirmed outcomes | 2 | **2** (SMGR, SCC) | PASS |

No count was forced to match. The extraction is complete and covers all 34 events with no sampling.

---

## 2. Evidence classification of the 34 events

Denominator for every row is the same 34 events. **Categories overlap**: a strict
source-confirmation applies to 2 events, and those same 2 are also counted in the
"artifact present and hash-matched" row. Rows must not be summed.

| Class | n | Meaning |
|---|---:|---|
| `SOURCE_CONFIRMED` | **2** | `strict_source_confirmed == True`; artifact readable and consistent |
| `SOURCE_SUPPORTED_INTERPRETATION_SOURCE_READABLE` | **10** | machine-assisted reading of a captured, readable document; **not** source-confirmed |
| `SOURCE_SUPPORTED_INTERPRETATION_SOURCE_RERENDERED_VERIFIED` | **1** | image-only in the release; **re-rendered and read during this audit** (SAB) |
| `RETAINED_COMPARABILITY_POLICY_..._SOURCE_READABLE` | **3** | underlying validity **UNRESOLVED**, retained under the frozen comparability policy, document readable |
| `RETAINED_COMPARABILITY_POLICY_..._SOURCE_RERENDERED_VERIFIED` | **1** | same, image-only in the release, re-rendered and read during this audit (PVD) |
| `RETAINED_COMPARABILITY_POLICY_..._SOURCE_IMAGE_ONLY` | **10** | same, artifact image-only and still unread |
| `SOURCE_ARTIFACT_MISSING` | **7** | no lineage row, no captured document, no exposure-register entry |
| **Total** | **34** | |

Cross-cutting view, same 34 events:

| Dimension | n |
|---|---:|
| Has a source-lineage row | 27 |
| **No source-lineage row at all** | **7** |
| Artifact on disk with independently recomputed SHA-256 **matching** the lineage | 27 / 27 |
| Extracted text layer usable (>200 chars after stripping page markers) | 15 |
| Image-only scan, **no persisted page raster** in the release | 12 |
| ...of which re-rendered and read during this audit | 2 (PVD, SAB) |
| ...of which still unread | **10** |
| Underlying-event validity VALID | 13 |
| Underlying-event validity UNRESOLVED | 21 |
| Recovered | 33 |
| Administratively censored | 1 (BTS, 2026-03-02) |

### The headline integrity statement

Of 34 measured outcomes, **2 are strictly source-confirmed**. The other 32 divide into
**23 retained under the comparability policy** (21 unresolved-validity plus 2 that are
"valid" only by machine interpretation with no strict confirmation) and **7 with no
recoverable source artifact at all**. The manuscript states this correctly
("only two outcomes are strictly source-confirmed"), and this audit confirms the number.
It does not confirm anything stronger.

---

## 3. Independent recomputation of every event-level measurement

Every event's outcome was recomputed from `outputs/E4_PRICE_PATH_OBSERVATIONS.parquet`
using the frozen estimand definition in `scripts/vdq/estimands.py`
(`rel = close/reference - 1`; `mrl_full = min(rel)`; `t_bottom = argmin(rel)+1`;
`rec_obs` = first index where `close >= reference`).

| Check | Result |
|---|---|
| MRL max absolute difference | **9.45e-17** (all 34 within 1e-12) |
| Reference price max absolute difference | 2.84e-14 |
| Observation count mismatches | **0 / 34** |
| `t_bottom` mismatches | **0 / 34** |
| Look-ahead violations (`reference_date` not strictly before `effective_session`) | **0 / 34** |
| Paths starting before the effective session | **0 / 34** |

The event-level arithmetic in the release is internally correct and reproduces exactly.

The same check was applied to B0: all **627** saved metrics (57 events × 11 metrics)
recompute from `B0_RECONSTRUCTED_PATHS.parquet` with a maximum absolute difference of
**9.71e-17**, confirming the manuscript's `627 metrics within 1e-12` claim.

---

## 4. Source-artifact verification

### 4.1 Byte-level
All 27 events that have a lineage row point to a file that exists in
`evidence/documents/`, and the independently computed SHA-256 matches the declared hash
in **27 / 27** cases. Bytes are intact; nothing was silently substituted.

### 4.2 Content-level
27 documents exist but only **15** carry a usable text layer. The remaining **12** are
image-only scans. Their page rasters were indexed in
`evidence/DOCUMENT_PAGE_RENDER_INDEX.csv` (958 page rows, all `embedded_text_usable =
False`) but **`evidence/pages/<sha>/` contains no page images** — only 19
`CONTACT_SCANNED_*.jpg` contact sheets. Content for those 12 events therefore cannot be
re-verified from the release as shipped; it requires re-rendering the PDF.

**This audit re-rendered and read 2 of the 12** (PVD, SAB); both match their registry
entries and are recorded as `_SOURCE_RERENDERED_VERIFIED`. The other **10 remain unread**.

For the 15 readable documents, distinctive registry-headline tokens were matched against
the artifact text. **13 / 15 matched at ratio ≥ 0.79** (median 1.00), i.e. the registry
headline is genuinely present in the captured source. Two fell below:
| Ticker | Ratio | Assessment |
|---|---:|---|
| LPB (Vietnam) | 0.00 | Registry headline is in Vietnamese with OCR-corrupted diacritics; the artifact is a genuine LPBank resolution 857/2024 about buying LPBank Securities rights shares. Registry `corrected_family = INVESTMENT_OTHER_ISSUER` is **consistent** with the lineage facts (LPB is the investor, not the rights issuer). **Not a defect** — a tokenization artifact of the scan. |
| INTP (Indonesia) | 0.20 | Artifact is an Indonesian-language RUPST release. Searched for `treasury`/`cancellation` returned 0 hits because the document uses *"penarikan kembali … melalui mekanisme pengurangan modal"* (withdrawal via capital reduction). On correct-language inspection the source **does** establish EGMS approval to cancel ~84.5m treasury shares, exactly as the lineage facts state. **Not a defect** — an English-keyword artifact. |

Both apparent mismatches were investigated and cleared. No case of a registry headline
being attributed to an unrelated document was found.

### 4.3 The 7 events with no recoverable artifact

| Ticker | Market | Event ID | Packet | Registry headline |
|---|---|---|---|---|
| CII | Vietnam | `P2A32VN-5379a84dc546a24c12677662` | HA-0035 | CBTT về việc giảm vốn điều lệ tại Công ty TNHH MTV Khu Bắc Thủ Thiêm |
| REE | Vietnam | `P2A32VN-bb0ffbd67ddbf1349c31de17` | HA-0257 | Thông báo công văn của UBCKNN về hồ sơ đăng ký chào mua công khai cổ phiếu REE |
| CII | Vietnam | `P2A32VN-ec576e7720abbb530c12c28a` | HA-0055 | Báo cáo kết quả đợt chào mua công khai cổ phiếu NBB |
| GGRM | Indonesia | `V9EVT-32d2d5a4f16fe977b69364a3` | HA-0248 | Capital Reduction of PT Surya Kerta Agung |
| PTPP | Indonesia | `V9EVT-de73de3e0186b47cd603b2c4` | HA-0191 | Sanction for Other Than Late Filing of Financial Report |
| BJC | Thailand | `V9EVT-e7e67abe63815e516bb9906e` | HA-0234 | Clarifying additional information regarding the acquisition of all shares of TCC Land International |
| BCP | Thailand | `V9EVT-fbd93fa4885bf6c5e37fe5a8` | HA-0091 | The Credit Rating Upgrade to "A+" with "Stable" Outlook by TRIS Rating |

For all seven: `source_original_document_available = False`, `source_urls` is null,
no `evidence/documents/` file, no `SOURCE_TO_EVENT_LINEAGE` row, `disclosure_role =
UNRESOLVED`, `realization_status = SOURCE_DOCUMENT_UNAVAILABLE`,
`reason_code = SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY`.

**These seven are correctly labelled in the registry as unresolved.** They are retained
under the comparability policy, not claimed as source-confirmed. The manuscript's
`2 of 34 strictly source-confirmed` statement already excludes them. The defect is not
mislabeling — it is that **six of the seven packets are absent from every documented
exposure register**, so the release under-states how much of the cohort rests on
no evidence at all.

### 4.4 A documentation gap worth correcting

`SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv` has 53 rows and
`SOURCE_MISSING_RESIDUAL.csv` has 66 rows. Of the seven packets above, only **HA-0191
(PTPP)** appears in either. `HA-0035`, `HA-0257`, `HA-0055`, `HA-0248`, `HA-0234` and
`HA-0091` appear in **neither** register and in none of the 69 CSV/parquet artifacts
except the registry/timeline/repair files themselves.

Consequence: a reader who follows the release's own pointer ("53 missing-original packets
have exposure classifications") will conclude that 53 is the complete accounting of
missing sources. It is not — at least 6 more packets are missing with no documented
exposure classification. This does not change any computed number; it changes the
completeness claim about limitations.

---

## 5. Eligibility and policy audit — independent review

The registry's own five axes were checked against the artifact text where readable.

| Axis | Finding |
|---|---|
| **Underlying-event validity** | 21 UNRESOLVED / 13 VALID. The 21 unresolved events carry `reason_code` values that match their stated reasons (`SOURCE_UNAVAILABLE_BASELINE_RETENTION_ONLY`, `SOURCE_FACTS_ESTABLISHED_MATERIALITY_OR_REALIZATION_UNRESOLVED`, `PROPOSAL_OR_PETITION_IS_NOT_REALIZED_OUTCOME`). No case was found where a resolved label was applied without a readable artifact. |
| **Disclosure role** | 27 INITIAL_DISCLOSURE / 7 UNRESOLVED. The 7 UNRESOLVED are exactly the 7 artifact-missing events. Consistent. |
| **Focal entity** | Checked against artifact text for all 15 readable events. SAB (`ISSUER_AS_ACQUIRER`, offeror SABECO / target SBB), SCC (`ISSUER_VIA_OPERATING_SUBSIDIARY`, SCGP), MINT (`WHOLLY_OWNED_SUBSIDIARIES_WITH_PARENT_EXPOSURE`, MHG), EXCL (`ISSUER_MERGING_ENTITY`) all match the documents. **No focal-entity error found.** |
| **Instrument** | `TARGET_ORDINARY_SHARES` (SAB, SCCC), `ISSUER_TREASURY_ORDINARY_SHARES` (INTP), `ISSUER_CREDIT_AND_DEBENTURES` (SMGR), `OPERATING_SERVICE_CONTRACT_LITIGATION` (BTS) all match. **No instrument error found.** |
| **Outcome eligibility** | All 34 are `outcome_eligible = True` by construction of the exported cohort. Validity of that construction is a policy question, not an arithmetic one. |
| **Look-ahead** | Zero violations of `reference_date < effective_session`; zero paths starting before the event. |

### One substantive policy tension (SCC) — raised by adversarial review, unresolved

`V9EVT-4970a229a04857c62fc91253` (SCC, Thailand) is one of the **two** strictly
source-confirmed outcomes. Its captured source (CSO S67-174, 30 August 2024) states:

> "This transaction is equal to 1.75% of total assets stated in SCC consolidated
> financial statements as of June 30, 2024, and when combined with those in the past six
> months … the total size is 1.78%. **Thus, the disclosure of this transaction is not
> required** pursuant to disclosure rule for the acquisition and disposition of assets.
> This transaction is not a connected transaction."

The registry records `materiality_status = DOCUMENTED_OPERATING_ASSET_CHANGE` and
`reason_code = SOURCE_SUPPORTS_QUALIFYING_MATERIAL_CHANGE`, with
`unresolved_dependencies = "Research major-asset interpretation versus regulatory
threshold; parent/subsidiary perspective remains explicit"`.

Assessment: the source **does** confirm the transaction facts (SCGP bought an additional
44.48% of Fajar for USD 652.42m, taking ownership 55.24% → 99.72%). Whether that
constitutes a *qualifying material change for SCC's own listed equity* is contradicted by
the issuer's own statement that it fell below the disclosure threshold. The registry's
own `unresolved_dependencies` field already flags this. **This is correctly disclosed in
the registry but not reflected in the manuscript's "2 strictly source-confirmed"
framing**, which implies both are confirmed without qualification.

Severity: medium. It does not change any computed MRL or recovery value. It changes how
strongly the "2 source-confirmed" claim can be read.

---

## 6. Scientific consequence flags

| Impact class | n | Basis |
|---|---:|---|
| `POTENTIALLY_MATERIAL` | **7** | No artifact and no exposure-register entry; the measurement rests on nothing reproducible |
| `POSSIBLY_RELEVANT` | **13** | 10 image-only scans still unread; 3 readable-but-unresolved |
| `NO_IDENTIFIED_IMPACT` | **14** | 2 strict-confirmed + 10 readable-and-verified + 2 re-rendered-and-verified |

**Important limit on this table.** "Potentially material" here means *the evidence is
absent*, not *the number is wrong*. No verified result in this audit shows that any of
the 7 missing-artifact events changes a reported conclusion. Their measured values
reproduce exactly from the price panel; what is unverified is whether the events are the
right events. Establishing that would require the original disclosures.

Which measurements those 7 actually move, for the record:

| Ticker | Obs | MRL | Recovered @ obs | Next-event boundary |
|---|---:|---:|---:|---|
| CII (HA-0035) | 82 | −0.176041 | 9 | 2024-08-16 |
| REE (HA-0257) | 428 | −0.057113 | 3 | — |
| CII (HA-0055) | 407 | −0.274920 | 1 | — |
| GGRM (HA-0248) | 292 | −0.180095 | 3 | — |
| PTPP (HA-0191) | 464 | −0.288732 | 1 | — |
| BJC (HA-0234) | 79 | −0.069930 | 1 | — |
| BCP (HA-0091) | 404 | −0.324895 | 5 | — |

Exact per-event values are in `final_34_events_audit.xlsx` → `all_34_events`.

**None of the 7 is in the 18 source-linked matched pairs** (0 in historical, 0 in final),
so the headline paired result (mean −2.6356 pp, median 0) is **not** affected by them.

However, **all 7 do appear in the 7 same-record, no-source-link diagnostics**
(`SAME_RECORD_MEASUREMENT_DIAGNOSTIC_NO_SOURCE_LINK`). Those diagnostics are the release's
own instrument for exactly this situation: events matched to themselves across pipelines
without a source link. The manuscript reports them separately and never pools them, which
is correct. But the reader should note that the entire "seven unsourced same-record
diagnostics" table **is** the seven artifact-missing events — the two sets are identical,
not merely overlapping. That makes the release's own diagnostic table a complete
enumeration of the unverifiable outcomes.

The full-cohort median MRL (−16.9953%) *is* computed over all 34 and therefore includes
these 7.

---

## 7. Release integrity — a pre-existing seal failure

`scripts/seal_release.py --verify` **fails** on the release as it stands today:

```
status: FAIL, pass_check: False
changed: ['README_REPRODUCE.md']
covered_files: 1072, missing: [], unexpected: []
```

`SHA256SUMS.txt` (dated 2026-11-03 01:26) declares
`e2d1f624d3d4e8ee1f931f5460435ae2a369608df878dc21971701cc805d7f48`; the file on disk
(dated 01:52, i.e. 26 minutes after sealing) hashes to
`906485d2c428558b2c876e75cb9b1dd9cfa73e94111eb4d9ddaae9d595658193`.

This is **pre-existing and already disclosed** by the authors in
`FINAL_VERIFICATION_RECEIPT.md`: *"changed 1 (README_REPRODUCE.md) … It is
documentation, not a numerical artifact."* This audit independently confirms that
characterisation: the only changed file is the README, and **all 21 authoritative data
artifacts listed in `source_inventory.csv` are unaffected**. `SEAL_VERIFICATION.json`
still records the original dated PASS receipt (2026-11-02T18:29:21Z, 1072 files), which
is accurate as a historical statement and stale as a present-tense one.

Consequence for the manuscript: the sentence *"a checksum manifest covers all 1,072
release files"* is true of the manifest, but a reader who runs the documented verify
command today gets a FAIL. Either the README should be restored/re-sealed or the
verification receipt should be the cited authority. Flagged, not fixed — sealing is a
write to the release and requires author approval.

---

## 8. Environment drift (recorded, not resolved)

`ENVIRONMENT_MANIFEST.json` declares Python 3.13.5 with pandas **3.0.1**, numpy 2.2.6,
pyarrow 23.0.1 (task-local vendor). The only interpreter available for this audit with
parquet support is the repository venv at `K:\VSEF NEW PAPER\.venv`, which carries
pandas **3.1.0**, numpy 2.5.4, pyarrow 26.0.0. `openpyxl` was absent and supplied
transiently via `uv run --with openpyxl`.

This drift did **not** affect Phase 1, which is read-only recomputation from stored
parquet. It **will** matter for Phase 2 (pipeline reproduction) if authorised: the
V8.1 experience in this repository is that a pandas minor-version change moved a
rolling-volatility gate error from 0.0 to 2.5e-09 and broke a 1e-12 tolerance. No
reproduction claim should be made in this environment without first pinning.

---

## 9. Phase 1 verdict

**What is verified.** The cohort is exactly 34 events on 27 securities across 4 markets.
Every event-level measurement (MRL, observation count, `t_bottom`, censoring, reference
price) reproduces to machine precision from the published price paths. B0 reproduces
627/627 metrics to 9.71e-17. All 17 headline counts reconcile. All 27 available source
artifacts are byte-intact. No look-ahead. Registry validity, role, focal-entity and
instrument labels are consistent with the source text wherever the text is readable.

**What is not verified.** Seven of 34 outcomes (20.6%) rest on no recoverable source
document and, for six of them, no documented exposure classification. Twelve more rest
on image-only scans whose page rasters were not shipped. Only 2 of 34 outcomes are
strictly source-confirmed. One of those two (SCC) is contradicted by its own source on
materiality while being correctly flagged in the registry.

**What this does not license.** None of the above shows a computed number is wrong. The
manuscript's bounded framing ("the contribution is a set of reproducible failure
mechanisms and controls, not validated population error rates";
"only two outcomes are strictly source-confirmed") is consistent with what this audit
found. The gap is in the completeness accounting of missing evidence, not in the
arithmetic.

---

## 10. Deliverables

| File | Contents |
|---|---|
| `final_34_events_audit.xlsx` | 6 sheets: `all_34_events`, `source_evidence`, `eligibility_review`, `status_summary`, `needs_follow_up`, `field_definitions` |
| `evidence_summary.md` | this document |
| `events_requiring_manual_review.md` | the 20 events still needing follow-up (PVD and SAB closed by this audit), with the specific action each needs |
| `source_inventory.csv` | 27 artifacts with paths, sizes, SHA-256 and role |
| `source_provenance.md` | provenance chain and hash ledger |
| `environment_manifest.md` | declared vs. observed environment |
| `independent_review_findings.md` | adversarial pass, including the two cleared false alarms and the SCC finding |
| `logs/event_audit_full.csv` | the full 34 × 96 audit record |
| `logs/phase1_summary.json` | machine-readable totals |
| `logs/independent_reconcile/RECONCILIATION_RERUN.csv` | 69/69 manuscript strings re-derived from the release |

**STOP — supervisor approval gate.** Phase 2 (pipeline reproduction), Phase 3 (error
propagation) and Phase 4 (manuscript revision) have not been started and must not be
assumed to be in progress.
