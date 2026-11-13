# Phase 1 — Supervisor decision document

Audit workspace: `K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112\`
Authoritative release: `paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`
Prepared: 2026-11-12

**HISTORICAL DOCUMENT — superseded.** This file was written *before* the approval gate, when
Phase 2 was not yet authorised. The author subsequently reviewed this document and returned
explicit decisions (F-01 SCC approved, F-02 TPIPL approved with additional testing, F-03
missing exposure approved, F-04 seal approved with preservation) and authorised Phases 2–4 and
final packaging. Those decisions are executed and recorded in `phase2_issue_register.md`,
`episode_level_sensitivity.md`, `seal_provenance_incident.md` and
`tables_and_figures/exposure_exception_register.csv`.

The text below is preserved as written at the gate; its "not authorised" statement describes
the state at the time of writing and is no longer current. **Do not read it as the present
status.**

---

## 0. Phase 1 artifact integrity (verified before reuse)

All 11 Phase 1 deliverables re-hashed at the start of this session; ledger written to
`logs/phase1_artifact_ledger.json`. All present, none corrupted. Phase 1 was reused, not
re-run.

| File | Bytes | SHA-256 (first 16) |
|---|---:|---|
| `evidence_summary.md` | 20,388 | `d0fca55f217dd18d` |
| `final_34_events_audit.xlsx` | 44,841 | `bc91196d87cd9bcf` |
| `events_requiring_manual_review.md` | 11,723 | `6e3b82329cfa6997` |
| `independent_review_findings.md` | 12,328 | `79f58de7dc02cb82` |
| `logs/event_audit_full.csv` | 63,336 | `0dadb56dbb4aa25a` |

---

## 1. F-01 — SCC strict-source classification

### Verified facts

The captured document (`SHA-256 3b5a…` verified) contains **two** disclosures concatenated:

1. **SCC letter CSO S67-174** (30 Aug 2024): reports that SCGP disclosed an acquisition of
   additional Fajar shares; states the transaction is *"1.75% of total assets … combined
   … 1.78%. Thus, the disclosure of this transaction is **not required** pursuant to
   disclosure rule for the acquisition and disposition of assets."*
2. **SCGP letter CSO-SCGPS67-047** (30 Aug 2024): SCGP Solutions (Singapore) Pte. Ltd., a
   wholly-owned subsidiary of SCGP, **had completed** the acquisition of an additional
   **44.48%** of Fajar from PT Intercipta Sempana for **USD 652.42 million**; SCGP's stake
   rose **55.24% → 99.72%**. It repeats the not-required statement against a *10.94%*
   (12.51% combined) threshold measured on **SCGP's** assets.

Registry: `underlying_event_validity = VALID`, `realization_status =
COMPLETED_MAJOR_SUBSIDIARY_ASSET_ACQUISITION`, `materiality_status =
DOCUMENTED_OPERATING_ASSET_CHANGE`, `evidence_tier = SOURCE_CONFIRMED`,
`strict_source_confirmed = True`, `unresolved_dependencies = "Research major-asset
interpretation versus regulatory threshold; parent/subsidiary perspective remains
explicit"`.

**Field semantics, newly established this session.** `strict_source_confirmed == True`
appears on exactly **4 of 359** registry records: SMGR, GULF, THAI, SCC. Two of those four
(**SMGR** and **SCC**) are the two strict outcomes in the cohort. GULF and THAI are
strict-confirmed but *not* outcome-eligible, which proves the field is independent of
outcome selection. Crucially, **THAI and GULF carry the same
`reason_code = SOURCE_SUPPORTS_QUALIFYING_MATERIAL_CHANGE`** and the same tier, so the
field is applied uniformly across a set that includes an unrelated default/rehabilitation
case.

Against this, the release's own policy (`inputs/PRIMARY_SHOCK_SEMANTIC_POLICY_V7.md`)
requires a *"contemporaneously documented, firm-specific event whose official title or
metadata unambiguously identifies a material change in operating risk, financing risk,
control, assets, legal/regulatory exposure, or expected cash flows"*, and lists
`MAJOR_ASSET_SALE_OR_ACQUISITION` as a qualifying concept. The policy contains **no**
percentage-of-assets threshold. There is no rule in the release under which the
issuer's own "not required to disclose" statement would demote the record.

### Correction to my Phase 1 finding

My Phase 1 note said the source *"contradicts"* the materiality label and that the
manuscript implication was that neither confirmation is qualified. That framing was
**stronger than the evidence supports** and I am withdrawing it. What is verified is:

- The transaction facts are **source-confirmed beyond dispute** (counterparty, percentage,
  consideration, completion, resulting ownership).
- The issuer's regulatory-threshold statement is about **securities-disclosure
  obligation**, measured against SCC's *consolidated* assets, and is **not** a statement
  that the event was immaterial as an operating-asset change.
- The registry **already discloses** the tension in `unresolved_dependencies`.

So the correct finding is narrower: the label is **defensible under the release's own
published policy**, and the residual issue is a **manuscript-reader problem**, not a
label-integrity problem.

### Remaining uncertainty

Whether `strict_source_confirmed` is intended to mean "the record's facts are confirmed by
a primary source" (defensible) or "the event independently clears a materiality threshold"
(not established). The release never defines the field in prose. This is a **definitional
gap in the release documentation**, and it is the only genuine defect here.

Whether SCC's own share price should respond to a subsidiary's asset purchase at all is an
outcome-eligibility question the audit cannot settle; the registry's `focal_entity =
ISSUER_VIA_OPERATING_SUBSIDIARY` records the choice explicitly rather than hiding it.

### Recommended decision

**Retain the classification. Do not reclassify.** Add one qualifying sentence to the
manuscript. The release's `unresolved_dependencies` already flags it; the paper should not
be less careful than its own registry.

### Alternatives and implications

| Option | Implication |
|---|---|
| **A. Retain label, add manuscript qualification** *(recommended)* | No data change. Requires one sentence in Results/Limitations. Honest and cheap. |
| B. Downgrade to `SOURCE_SUPPORTED_INTERPRETATION` | Changes the "2 strictly source-confirmed" headline to 1, and the strict-subset table (N=2 → N=1). Would make the release internally inconsistent with the other 3 strict records unless all are rescoped. **Not recommended** — it would punish a record for disclosing its own caveat. |
| C. Leave entirely unchanged, no manuscript change | Defensible, but leaves the paper implying more than the source's own threshold language supports. |
| D. Remove SCC from the cohort | Unjustified. The underlying event is real and completed; removing it would be outcome-driven exclusion. |

### Approval required

**Yes** — option A needs your sign-off on the manuscript sentence, because it is a
scientific-interpretation change, not a technical fix.

---

## 2. F-02 — TPIPL shared price path

### Verified facts

Two cohort events share one analysis episode:

| Event | Packet | `source_event_key` | Headline |
|---|---|---|---|
| `V9EVT-5928ab7bdb9fd4c1aa8cfada` | HA-0044 | `TPIPL_CASE_1_2560` | Supreme Court Judgment, Civil Case Sor Wor. 1/2560 (Red 6/2562) |
| `V9EVT-770f8f78b970ccbd1b6f6fb6` | HA-0190 | `TPIPL_CASES_4_AND_6_2559` | Supreme Court Judgments, Civil Cases Sor Wor. 4/2559 (Red 7/2562) and 6/2559 |

**These are two distinct legal events** — different case numbers, different
`underlying_event_id`. Retaining both is correct.

**But the price paths are bitwise identical, verified this session:**

```
n1 = 82, n2 = 82
same dates (all)      : True
same closes (all)     : True      max |close diff| = 0.0
same reference (all)  : True      0.786757
same validity classes : True
first date 2025-08-25 ... last 2025-12-22
```

Both share `analysis_episode_id = SEC-4b2f559ab8f407c2d5d0eba5|2025-08-22`, identical
`effective_session`, `reference_date`, `boundary`, `t_bottom=64`, `rec_obs=13`, and
`mrl_full = −0.195122`. A scan across **all 34** engine events found exactly **one**
identical-path group — this one.

### Full statistic set, recomputed (not only the median)

| Statistic | As published (34 events) | Episode level (33) | Δ |
|---|---:|---:|---:|
| N | 34 | 33 | −1 |
| Securities | 27 | 27 | 0 |
| Median MRL | **−16.9953%** | **−16.3866%** | +0.6087 pp |
| Mean MRL | −16.5791% | −16.4902% | +0.0889 pp |
| Q25 MRL | −25.1504% | −25.3623% | −0.2119 pp |
| Q75 MRL | −2.7148% | −2.4096% | +0.3052 pp |
| Recovery@20 | 94.1176% | 93.9394% | −0.1782 pp |
| Recovery@40 | 97.0588% | 96.9697% | −0.0891 pp |
| Recovery@60 | 97.0588% | 96.9697% | −0.0891 pp |
| Recovery@100 | not identified | not identified | — |
| Risk set @20/40/60/100 | 2 / 1 / 1 / 0 | 2 / 1 / 1 / 0 | 0 |
| Path observations total | 9,205 | 9,123 | −82 |
| Censored (admin) | 1 | 1 | 0 |
| Relapse n / den | 7 / 31 | 6 / 30 | −1 / −1 |

The reported median change (−16.9953 → −16.3866) is **independently verified**. Every
other affected statistic moves too, so the manuscript cannot revise only the median.

My recovery estimator was validated against the release before use: it reproduces all four
published `km_rec_h` values and all four risk-set counts and all four identifiability flags
to < 1e-12 on the 34-event cohort. Episode-level numbers are therefore computed with a
verified estimator, not a reimplementation guess.

### Dependency assessment

The bootstrap resamples **by security cluster** (27 clusters for 34 events). Both TPIPL
rows sit in the same cluster, so they are drawn together — the bootstrap already **preserves**
this dependency rather than treating the two rows as independent. The IID assumption is
therefore **not** violated in the published uncertainty statement. What *is* affected is
purely descriptive: every point statistic counts one trading path twice, and recurrent-
security counts are unaffected (`recurrent_securities = 4` at both levels, because TPIPL is
already recurrent).

### Remaining uncertainty

Whether the two judgments should share one episode at all. Two Supreme Court judgment
notifications on one date for one issuer would normally be two events with a zero-length
gap between them, which is exactly what "same effective session" produces. The pipeline's
grouping is arguably correct; the duplication is an *unavoidable* consequence of
simultaneity, not a coding error.

### Recommended decision

**Preserve the 34-event primary cohort** (as instructed) and **report the 33-episode
sensitivity alongside it**. Do not exclude either legal event. State in the manuscript that
one security contributes two simultaneous judgments that share a price path, and give the
episode-level median as the sensitivity.

### Alternatives and implications

| Option | Implication |
|---|---|
| **A. Keep 34 primary + add episode sensitivity** *(recommended)* | No change to existing numbers. One added sentence + one table row. Preserves both legal events. |
| B. Switch primary unit to 33 episodes | Changes the headline N and every count in the paper and the failure-mechanism denominators. Large rewrite, and discards a real event. |
| C. Pool the two events into one observation permanently | Loses the information that two distinct judgments occurred. |
| D. Drop one TPIPL event | Outcome-driven exclusion. Not justified. |

### Approval required

**Yes** — you must confirm 34 events remains the primary unit and 33 episodes is a
sensitivity. This is a cohort-policy decision.

---

## 3. F-03 — Missing exposure registry

### Verified facts — the seventh event

The seven events with no recoverable artifact and their packets:

| # | Ticker | Market | Event ID | Packet | In `SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv` |
|---:|---|---|---|---|---|
| 1 | CII | Vietnam | `P2A32VN-5379a84dc546a24c12677662` | HA-0035 | **no** |
| 2 | REE | Vietnam | `P2A32VN-bb0ffbd67ddbf1349c31de17` | HA-0257 | **no** |
| 3 | CII | Vietnam | `P2A32VN-ec576e7720abbb530c12c28a` | HA-0055 | **no** |
| 4 | GGRM | Indonesia | `V9EVT-32d2d5a4f16fe977b69364a3` | HA-0248 | **no** |
| 5 | PTPP | Indonesia | `V9EVT-de73de3e0186b47cd603b2c4` | **HA-0191** | **yes** |
| 6 | BJC | Thailand | `V9EVT-e7e67abe63815e516bb9906e` | HA-0234 | **no** |
| 7 | BCP | Thailand | `V9EVT-fbd93fa4885bf6c5e37fe5a8` | HA-0091 | **no** |

**The seventh packet is HA-0191 (PTPP).** It is the *only* one of the seven that was ever
registered. The six you were given are exactly the six unregistered ones. Your list was
correct and complete; HA-0191 was the missing identifier.

### Verified facts — set membership (not arithmetic)

```
exposure register  : 53 rows, 53 distinct packets
residual register  : 66 rows, 66 distinct packets
intersection       : 53          <- exposure is a STRICT SUBSET of residual
exposure-only      :  0
residual-only      : 13
union              : 66
```

So **53 is not an incomplete count of the 66 — it is a subset by construction.** Adding six
would be wrong twice over: the 66 already contains the 53, and none of the six appear in
either register.

**Neither register contains the six.** Verified by full-string scan of both registers and of
all 69 CSV artifacts in the release; the six appear only in the registry/timeline/blank-ID
repair files, as *records*, never as *exposure classifications*.

The 13 residual-only packets are the ones with a documented acquisition attempt that did
not reach the exposure-classification stage. All 13 are absent from the cohort.

### Remaining uncertainty

Whether the six were ever *sampled* into a packet at all, or were registry records whose
packet reference survives without a corresponding acquisition record. The registry carries
`packet_ids` for all six, so a packet ID existed; what is missing is any acquisition attempt
log for them. That distinction determines whether the right characterisation is "not
attempted" or "attempted and lost".

### Recommended decision

Create an **append-only exposure exception register outside the release** with six rows
(HA-0035, HA-0257, HA-0055, HA-0248, HA-0234, HA-0091), each marked
`ACQUISITION_RECORD_ABSENT_NOT_ATTEMPTED_STATUS_UNKNOWN`, with the event ID, ticker, packet,
and the reason code already present in the registry. Amend the manuscript limitations
sentence from "53 missing-original packets have exposure classifications" to state that the
53 is a documented subset, that 66 packets total lack originals, and that 6 cohort packets
carry no acquisition or exposure record at all.

### Alternatives and implications

| Option | Implication |
|---|---|
| **A. Append-only exception register + corrected limitations text** *(recommended)* | Complete accounting. No release modification. |
| B. Add six to the 53 | **Arithmetically wrong** (53 ⊂ 66) and would double-count if ever unioned. Reject. |
| C. Report only the manuscript text change, no register | Loses the machine-readable record. |
| D. Do nothing | Leaves a completeness claim the artifacts do not support. |

### Approval required

**Yes** — the limitations wording is a claims decision.

---

## 4. F-04 — Release seal

### Verified facts

| Item | Value |
|---|---|
| `SHA256SUMS.txt` written | `2026-11-02T18:26:28Z` |
| Original seal verified | `2026-11-02T18:29:21.387450Z`, status **PASS** |
| Original `covered_bytes` | **316,187,055** |
| `README_REPRODUCE.md` mtime | `2026-11-02T18:52:57.413658Z` — **23.6 min after sealing** |
| Current README size | 6,186 bytes (implied original 6,094; **Δ +92 bytes**) |
| Declared hash | `e2d1f624d3d4e8ee1f931f5460435ae2a369608df878dc21971701cc805d7f48` |
| Current hash | `906485d2c428558b2c876e75cb9b1dd9cfa73e94111eb4d9ddaae9d595658193` |

**Independent full-manifest verification** (bypassing `seal_release.py`, walking the tree
and recomputing all 1,072 hashes):

```
declared entries : 1072
verified OK      : 1071
missing          : 0
changed          : 1   ['README_REPRODUCE.md']
unexpected       : 0
```

All empirical artifacts verified unchanged, including `FINAL_EVENT_REGISTRY.csv`,
`FINAL_EVENT_LEVEL_OUTCOMES.csv`, `BASELINE_VS_FINAL.csv`, `MATCHED_EVENT_COMPARISON.csv`,
`FINAL_QC_ABLATIONS.csv`, `QC_FAILURE_MODE_EVIDENCE.csv`, both Parquet inputs, and all
scripts and configs. **No executable, dataset, configuration or empirical output changed.**
The only changed file is documentation, +92 bytes.

### Disclosure I owe you

My Phase 1 session ran `scripts/seal_release.py --verify`, and **that script writes its
receipt into the release**, overwriting `SEAL_VERIFICATION.json`. The file now carries my
verify timestamp and `status: FAIL` instead of the authors' 2026-11-02 PASS.

- The **data** is untouched (verified above, 1,071/1,072).
- The **receipt** was clobbered by me, not by the authors.
- I preserved the original receipt content verbatim in
  `logs/SEAL_VERIFICATION_original_captured_phase1.json`.
- I did **not** restore the file, and I will not, because writing into the release to
  "fix" it is precisely the concealment you prohibited. **This is your call, not mine.**

### Consequence assessment

The README change **does not compromise reproducibility** of any numerical result — the
sealed artifacts are intact and every downstream number recomputes. It compromises
**release-document integrity**: the documented one-command verification now fails, and
because of my verify run the receipt's historical PASS is no longer what the file says.
The manuscript sentence "a checksum manifest covers all 1,072 release files" remains true
of the manifest itself.

### Recommended decision

Zero is the wrong fix and re-sealing is the wrong fix. Correct action is:
1. **Do not reseal.** Keep the failing state as the auditable fact.
2. Cite the **original receipt** (`logs/SEAL_VERIFICATION_original_captured_phase1.json`,
   plus the values in `FINAL_VERIFICATION_RECEIPT.md`) as the historical PASS, and describe
   the current state honestly as "sealed 2026-11-02; README edited 23 min later; data
   verified intact by independent manifest recomputation on 2026-11-12".
3. If the paper cites a verify command, change it to a data-only check or a
   manifest-minus-documentation check, and say so.

### Approval required

**Yes** — specifically authorising me to (a) leave `SEAL_VERIFICATION.json` in its
overwritten state, and (b) state the README provenance in the manuscript/repository notes.

---

## 5. Environment preparation and Phase 2 feasibility (completed, read-only, nothing in the release touched)
Built and verified **before** any Phase 2 authorisation, as instructed:

| Item | Value |
|---|---|
| Location | `PAKDD2027_AUDIT_20261112/env/pakdd2027-repro` (inside audit workspace) |
| Interpreter | **CPython 3.13.5** at `C:\Python\python.exe` — the *exact* declared executable |
| pandas | **3.0.1** ✓ (declared 3.0.1) |
| numpy | **2.2.6** ✓ |
| scipy | **1.16.1** ✓ |
| pyarrow | **23.0.1** ✓ |
| pytest | **9.0.2** ✓ |
| matplotlib | **3.10.5** ✓ |
| openpyxl | **3.1.5** ✓ |
| pypdf | **6.14.2** ✓ |
| Pillow | **11.3.0** ✓ |
| requests | **2.32.4** ✓ |
| beautifulsoup4 | **4.13.5** ✓ |
| pypdfium2 | **5.14.0** ✓ |

**All 12 declared pins verified equal — not pandas alone.** Parquet roundtrip confirmed.
The global environment was not modified: this is a separate venv under the audit workspace.

Note the release's declared `arrow_module` points to a task-local `vendor313` pyarrow. The
pinned venv installs pyarrow 23.0.1 from PyPI at the same version; whether the vendors are
byte-identical must be checked before asserting behavioural equivalence, and is listed as the
first Phase 2 task.

### Drift test — does the environment change Phase 1's conclusions?

Phase 1 conclusions were re-derived in the pinned environment:

| Check | Original venv (pandas 3.1.0) | Pinned (pandas 3.0.1) |
|---|---|---|
| 34-event MRL worst abs diff | 9.45e-17 | **9.45e-17** |
| 34-event mismatches | 0 | **0** |
| B0 recompute worst abs diff | 9.71e-17 | **9.71e-17** (513 comparisons) |
| Median MRL, 34 events | −16.9953% | **−16.9953%** |
| Median MRL, 33 episodes | −16.3866% | **−16.3866%** |

**The environment mismatch does not affect any Phase 1 result.** Read-only recomputation
from stored Parquet is insensitive to this drift. The V8.1 precedent (rolling-volatility
gate breaching 1e-12 under a pandas minor change) applies to *pipeline execution*, not to
these recomputations — so Phase 2 must still run only in the pinned env.

### Phase 2 feasibility — verified this session

Four things determined whether Phase 2 can be executed at all. All are now established:

**1. Every external path the pipeline declares still exists.**

`config/run_v1.json` names seven absolute dependencies; all seven are present —
`source_reconciliation`, `human_release`, `historical`, `baseline_e4`, the workspace, the
repository, and `C:/Users/luong/Downloads/label.xlsx`.

**2. All 14 declared analysis inputs are byte-intact.**

`evidence/ANALYSIS_INPUT_CHECKSUMS.csv` lists 14 inputs totalling ~51 MB
(`disclosure_population` 36.8 MB, `price_panel` 14.2 MB, and 12 frozen `P2_FINAL_*`
registries). Recomputed SHA-256 for all 14: **14/14 match, 0 missing**
(`logs/p2_input_integrity.json`). The input layer is reproducible from bytes, not merely
from a manifest claim.

**3. Vendored Arrow is declared, not standard.**

The release's declared `arrow_module` is a task-local vendored pyarrow under
`PAKDD2027_HUMAN_LABEL_INTEGRATION_20261102T094734/vendor313/pyarrow` (852 files, 87.5 MB),
and `scripts/common.py` prepends vendor paths before importing pandas. The release's own
`vendor/` dir contains only `pypdfium2`, **not** pyarrow. The pinned venv has PyPI
pyarrow 23.0.1 at the same version string, but **byte-identity of the vendor vs. PyPI
build is not established**. This matters for Phase 2: the pipeline must either use the
declared vendor path (preserving exact behaviour) or the pinned PyPI wheel, and the choice
must be recorded as part of the reproduction configuration. Listed as Phase 2 task 1.

**4. Reproduction is additive by design, and two helpers write into the release.**

`README_REPRODUCE.md` instructs copying the workspace to a *new* directory and running
there — which is exactly why this audit has not executed the pipeline in place.
`scripts/reproduce_check.py` writes `logs/repeat_*.log` **inside the tree**, and
`scripts/seal_release.py` writes its receipt there too. Both would violate the release on
first use. Phase 2 must therefore run against a **copy** under `reproduced_outputs/`, never
against `REL` itself.

**Conclusion: Phase 2 is executable.** No dependency is missing; the blocker is
authorisation, not feasibility.

---

## 6. Summary of what needs your decision

| # | Decision | Recommendation | Blocks Phase 2? |
|---|---|---|---|
| 1 | F-01 SCC: retain label vs. reclassify | **Retain + add manuscript qualification** | No |
| 2 | F-02 TPIPL: primary unit 34 events vs. 33 episodes | **34 primary + 33-episode sensitivity** | No |
| 3 | F-03: exposure exception register + limitations wording | **Append-only 6-row register, correct the text** | No |
| 4 | F-04: leave clobbered receipt, cite original | **Leave failing state; cite preserved original** | No |
| 5 | **Phase 2 authorisation** | — | **Yes** |

None of items 1–4 is a prerequisite for Phase 2 *execution*, but all four change what the
Phase 2 deliverables must contain. If you want Phase 2 to proceed with these four settled
first, say so; otherwise Phase 2 can run and the four are reported as open items in
`phase2_issue_register.md`.

---

## 7. What I have not done

- Not started Phase 2, Phases 3 or 4.
- Not executed the historical B0 or final pipeline.
- Not modified, re-sealed, restored or reverted the release.
- Not altered any Phase 1 number, label, cohort membership or manuscript claim.
- Not obtained supervisor approval for anything.
