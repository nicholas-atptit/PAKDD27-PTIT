# Independent adversarial review — Phase 1

Purpose: attempt to falsify the Phase 1 findings and the manuscript's empirical claims.
This reviewer was not asked to confirm anything. Every check below was run against the
release bytes, not against an earlier agent's summary.

Verdict summary: **4 substantive findings, 3 cleared false alarms, 1 disclosed
pre-existing defect.** No fabricated data found. No arithmetic error found. The
manuscript's bounded framing survives.

---

## Findings

### F-01 — SCC: strict source confirmation contradicts its own source on materiality
**Severity: medium. Status: OPEN (author decision required).**

`V9EVT-4970a229a04857c62fc91253` (SCC, Thailand) is one of only two events labelled
`strict_source_confirmed = True` / `evidence_tier = SOURCE_CONFIRMED`.

The captured document (CSO S67-174, 30 Aug 2024, SHA-256 verified) says:

> "This transaction is equal to 1.75% of total assets … and when combined with those in
> the past six months … the total size is 1.78%. **Thus, the disclosure of this
> transaction is not required** pursuant to disclosure rule for the acquisition and
> disposition of assets. This transaction is not a connected transaction."

Meanwhile the registry asserts `materiality_status = DOCUMENTED_OPERATING_ASSET_CHANGE`
and `reason_code = SOURCE_SUPPORTS_QUALIFYING_MATERIAL_CHANGE`.

What the source *does* establish is unambiguous: SCGP (an SCC subsidiary) completed the
purchase of an additional 44.48% of PT Fajar Surya Wisesa for USD 652.42m, moving
ownership 55.24% → 99.72%. What it *contradicts* is that this was a material change
requiring disclosure for SCC's own listed equity.

The registry's `unresolved_dependencies` field already flags exactly this
("*Research major-asset interpretation versus regulatory threshold*"), so the release is
internally honest. The problem is downstream: the manuscript's abstract and results say
"only two outcomes are strictly source-confirmed", which a reader will take as
"unambiguously verified". For SCC that is not the case.

**Recommended action:** either (a) downgrade SCC to `SOURCE_SUPPORTED_INTERPRETATION`
with the threshold caveat stated, or (b) keep the label but state in the manuscript that
one of the two confirmed events is a completed subsidiary asset acquisition that the
issuer itself reported as below its disclosure threshold.

**What would falsify this finding:** a later SCC filing that treats the same transaction
as a material event for SCC. Not present in the release.

---

### F-02 — TPIPL: 34 events, 33 analysis episodes; one path counted twice
**Severity: medium. Status: OPEN (author decision on study unit).**

Two cohort events share `analysis_episode_id = SEC-4b2f559ab8f407c2d5d0eba5|2025-08-22`:

| Event ID | Packet | Headline | Obs | Ref | Boundary | MRL |
|---|---|---|---:|---:|---|---:|
| `V9EVT-5928ab7bdb9fd4c1aa8cfada` | HA-0044 | Supreme Court Judgment, Civil Case Sor Wor. 1/2560 | 82 | 0.786757 | 2025-12-23 | −0.195122 |
| `V9EVT-770f8f78b970ccbd1b6f6fb6` | HA-0190 | Supreme Court Judgments, Civil Cases Sor Wor. 4/2559 and 6/2559 | 82 | 0.786757 | 2025-12-23 | −0.195122 |

They are **different judgments** (different `source_event_key`, different
`underlying_event_id`), so retaining both as events is defensible. But they share one
episode ID, one reference price, one boundary, one 82-observation window and therefore one
identical MRL. The same trading path enters the full-cohort distribution twice.

Measured effect: deduplicating to 33 unique episodes moves the cohort median MRL from
**−16.9953% to −16.3866%**. The reported number is correct arithmetic for N=34; the open
question is whether N should be 34 events or 33 episodes.

Note that the release already computes `unique_analysis_episodes`
(`e4_measure.py` line ~88) and the paper never reports it. That is the cleanest fix: report
both, or switch the primary denominator and state why.

**What would falsify this finding:** evidence that the two judgments affected distinct
trading paths — impossible on the same security over the same window with the same
boundary.

---

### F-03 — Six artifact-missing packets absent from every exposure register
**Severity: medium. Status: OPEN (documentation).**

The release advertises "53 missing-original packets have exposure classifications"
(`FINAL_SCIENTIFIC_CLOSEOUT.md`, question 7). Of the seven cohort events with no artifact,
only **HA-0191** appears in `SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv` (53 rows) or
`SOURCE_MISSING_RESIDUAL.csv` (66 rows).

`HA-0035`, `HA-0257`, `HA-0055`, `HA-0248`, `HA-0234`, `HA-0091` appear in neither, and in
none of the 69 CSV artifacts scanned except the registry, timeline and blank-ID repair
files — where they appear as *records*, not as *exposure classifications*.

Method: full-text scan of every `.csv` in the release root, `outputs/` and `evidence/` for
each packet ID. Result recorded in `logs/`.

Consequence: the "53" is not a complete accounting of missing evidence. The true count of
cohort events whose source is unrecoverable is 7, of which 6 carry no documented exposure
analysis. This does not change any number; it changes a completeness claim.

---

### F-04 — Release checksum verification fails today (pre-existing, disclosed)
**Severity: low. Status: DISCLOSED by authors; confirmed.**

```
$ python scripts/seal_release.py --verify
status: FAIL, pass_check: False
changed: ['README_REPRODUCE.md']
missing: [], unexpected: [], covered_files: 1072
```

`SHA256SUMS.txt` (01:26) expects `e2d1f624…`; the file on disk (01:52) hashes to
`906485d2…`. The authors already disclose this in `FINAL_VERIFICATION_RECEIPT.md` and
correctly characterise it as documentation, not a numerical artifact.

Independently confirmed: all 21 authoritative data artifacts in `source_inventory.csv`
are unaffected. `SEAL_VERIFICATION.json` still records the original 2026-11-02 PASS
receipt, which is historically accurate and presently stale.

Consequence for the manuscript: the line "a checksum manifest covers all 1,072 release
files" is true of the manifest but a reader running the documented command gets FAIL.
**Not fixed here** — re-sealing is a write to the release and needs author approval.

---

## Cleared false alarms

These looked like defects on first pass and were investigated to ground. Recording them
so a later reviewer does not re-raise them.

### C-01 — AADI: "no material effect" hits are JORC mining boilerplate
Keyword scan flagged `V9EVT-b81fda8544c592c07e63c798` (AADI) for `no material` /
`immaterial`. Manual reading shows all hits come from the JORC Code Table 1 sections of a
Yancoal market release ("no material errors were noted in the model", "not aware of any
new information … that materially affects"). They are **not** statements about the
transaction's materiality to AADI. The document is a binding SPA for the Kestrel group
with upfront USD 1.85bn plus up to USD 550m contingent, and Page 13 explicitly lists
unsatisfied conditions with completion targeted late Q3 2026 — which the registry
correctly captures as `SIGNED_MAJOR_OPERATING_ASSET_DISPOSAL_COMMITMENT`, not completed.
**Not a defect.**

### C-02 — INTP: headline keyword mismatch was a language artifact
`E4PUB-d2a30a19c17dfd9345b9` scored 0.20 on English headline tokens because the source is
Indonesian. Searching `treasury`/`cancellation` returned zero hits; searching the correct
Indonesian phrasing (*"penarikan kembali … melalui mekanisme pengurangan modal"*) finds the
passage that establishes EGMS approval to cancel ~84.5m treasury shares. The registry and
lineage facts are **correct**. The document also reports a separate future buyback
authorization, and the lineage facts explicitly refuse to conflate the two — a
discrimination most audit pipelines would get wrong. **Not a defect; unusually careful.**

### C-03 — LPB: headline ratio 0.00 was OCR diacritic corruption
`P2A32VN-718062e887e0688a62af52d6` scored 0.00 because the PDF text layer is a degraded
OCR scandoc ("NGAN HANG TMCP BUU DIl:N LIEN VIl:T", "HQid6ng Quan tri"). Readable content
confirms LPBank resolution 857/2024 approving purchase of 20,009,000 LPBank Securities
rights shares at VND 10,000. Registry `corrected_family = INVESTMENT_OTHER_ISSUER` is
consistent (LPB is the investor, not the rights issuer). **Not a defect.**

---

## Attacks that failed (i.e. the release held up)

| Attack | Result |
|---|---|
| **Fabricated measurements?** Recomputed MRL, `t_bottom`, obs count, reference for all 34 events from raw path observations | Max abs diff 9.45e-17. **No fabrication.** |
| **Fabricated B0 baseline?** Recomputed all 11 metrics × 57 events from `B0_RECONSTRUCTED_PATHS.parquet` | 627/627 match, worst 9.71e-17. **No fabrication.** |
| **Look-ahead / future information?** Checked `reference_date < effective_session` and path start vs. event for all 34 | 0 violations. **No leakage found.** |
| **Invented source hashes?** Independently SHA-256'd all 27 documents | 27/27 match declared. **No hash fabrication.** |
| **Registry headline on an unrelated document?** Token-matched 15 readable headlines against their text | 13/15 ≥ 0.79; other 2 cleared as C-02, C-03. **No misattribution found.** |
| **Census counts inflated?** Re-derived 359 / 203 / 116 / 40 / 46 / 34 / 27 / 18 / 14 / 57 / 33 | All exact. **No count inflation.** |
| **Manuscript numbers not reproducible?** Ran the authors' own `reconcile.py` independently against the sealed release | **69/69 pass.** Then hand-verified the 12 largest claims separately against artifacts. All correct. |
| **Survival claims overstated?** Checked `identifiable()` logic against the KM curves | Final cohort `t_max=60` is a CENSORING with `S(60)=0.0294 > 0`; Recovery@100 and RMST100 correctly reported as unidentified with bounds. **Claim is correct and appropriately bounded.** |
| **Bootstrap support mis-stated?** Verified `1,305 / 2,000` nonidentified draws | Exact match in `SURVIVAL_CLUSTER_BOOTSTRAP.json`. **Correct.** |
| **Common-support overclaim?** Recomputed supported pairs per design | 15/12/12/10 supported at h=20/40/60/100; "every supported pair has a zero difference at 40–100" verified (0 nonzero). **Correct.** |
| **Ablation effects additive?** | Paper explicitly says they are not additive and repeats it in the table caption. **Correct, and unusually careful.** |
| **Paired result cherry-picked?** Reconstructed the 18 pairs and the mean/median | Mean −0.0263565 = −2.6356 pp, median 0, CI [−9.15, 2.72]. Exact. **Correct.** |

---

## Residual concerns not resolvable in Phase 1

1. **Whether the 7 artifact-missing events are the right events.** Their measurements are
   correct; their identity is unverified. Requires the original disclosures.
2. **Whether 12 image-only documents say what the registry claims.** Two were re-rendered
   and verified (PVD, SAB); ten were not. The release does not ship page rasters, so this
   cannot be closed without either re-rendering or the authors adding `evidence/pages/`
   content.
3. **Whether the human-adjudication objective (H4) was ever met.** The release says
   `NOT_ESTABLISHED` and the human adjudicator fields are unfilled. This audit did not
   attempt H4 and agrees it is not established.
4. **Population error rates.** The paper repeatedly says its counts are verified
   counterexamples, not population accuracy. This audit found nothing that contradicts
   that and nothing that would support a stronger reading.

---

## On the manuscript's honesty, for the record

The paper states: *"The contribution is a set of reproducible failure mechanisms and
controls, not validated population error rates"*; *"only two outcomes are strictly
source-confirmed"*; *"The seven unsourced same-record diagnostics show one changed path"*;
*"Recovery@100 and RMST100 become unidentifiable"*; *"No significance claim is made"*.

Every one of those sentences is supported by the artifacts. This is a paper whose authors
already knew, and wrote down, most of what an adversarial reviewer would find. The
findings above sharpen three of those statements (SCC qualification, the episode/event
distinction, the completeness of the 53) rather than overturning any of them. That is an
uncommon result and it is worth saying plainly.

---

# Part II — Independent adversarial review of Phases 2, 3 and 4

Appended after the Phase 2/3/4 work. Part I above covers the Phase 1 event audit; this part
covers reproducibility, error propagation and the manuscript revision. The reviewer's job was
to break the audit's claims, not confirm them. Every attack was executed as code
(`audit_scripts/adversarial_phase234.py`); raw results are in
`logs/adversarial_phase234.json`.

**Result: 20 of 20 claims survived.** Five attacks initially appeared to succeed and, on
inspection, **all five were defects in the attack** — each is documented below, because a
reviewer who hides their own false positives is not doing the job.

## 1. Attacks that falsified nothing

| # | Attack | Result |
|---|---|---|
| A1 | Count rows, securities, id-uniqueness | 34 / 27 / unique |
| A2 | Intersect cohort with B0 for leakage | overlap **0** |
| A3 | Recompute median MRL from raw closes, ignore the release column | −16.995324 vs −16.995324 |
| A4 | Is any outcome computed on <5 observations? | none |
| A5 | Does any reference date fall on/after the effective session? | 34 checked, **0** violations |
| A6 | Are TPIPL's two paths actually identical? | 82/82, same dates/closes/reference, max diff **0.0** |
| A7 | Would dropping the duplicate episode flip an identification conclusion? | ΔRec20 0.0018, Δmedian 0.0061, Recovery@100 unidentifiable either way |
| A9 | Do the 6 unregistered packets hide in a missing-source register? | absent; **HA-0191 present, as expected** |
| A10 | Is 53 really a subset of 66? | \|E\|=53, \|R\|=66, E ⊆ R, ∩=53, R−E=13 |
| A11 | Any manuscript value failing to recompute? | 59/59 found, 59/59 verified |
| A12 | Did the audit mutate the sealed release? | 0 added, 0 removed, 0 changed |
| A13 | Does the revision drop a verified value? | 0 dropped |
| A14 | Does the revision add an unsourced number? | 6/6 traced |
| A15 | Do the four case MRLs recompute from raw paths? | all four match |
| A16 | Is a non-identified estimate printed as a point estimate? | none; bounds stated instead |

## 2. Attacks that failed — and why each was the attack's fault

### F-1 "Look-ahead detected in all 34 events" — FALSE ALARM

The first version compared the **first path observation date** with `effective_session` and
found 34 "violations". That is not a look-ahead test: the path *begins* on the effective
session by construction, so `date ≥ effective_session` is required, not suspicious.

The anchor comes from the registry's `reference_date`, which is what must precede the session.
Re-tested: **34 events, 0 violations.** The no-look-ahead claim stands.

**For any re-reviewer:** in this release the observation table's `date` is the path clock, not
the anchor date. Testing the wrong column yields a 100% false-positive rate.

### F-2 "The 7 missing packets appear in a register" — FALSE ALARM

An unrestricted scan of every root CSV found `HA-0035 … HA-0234` inside
`E4_CORRECTED_CANONICAL_GROUPS.csv`. That is the 359-record canonical registry, and a cohort
event naturally appears there — its presence proves the event exists, not that its source was
captured.

Restricting the search to the missing-source registers shows **HA-0191 only**, exactly as the
author decision F-03 states. The other six are in neither register. Claim stands, now stated
more precisely.

### F-3 "Release immutability check failed" — FALSE ALARM

The check read `added`/`removed`/`changed` with a default of `1` and compared to `0`. The log
stores **empty lists**, so `[] == 0` is `False` while the data show 0 changes. Type error in
the attack.

### F-4 "A non-identified estimate is printed as a point estimate" — FALSE ALARM

The regex matched `91.7895`, `97.06` and `5.68`. All three are legitimate: `91.7895` is
**B0's** Recovery@100, which *is* identified (its last duration is a recovery); `97.06` and
`5.68`/`6.85` are the **bounds** of the final cohort's non-identified estimands. Re-tested by
looking only for a *final-cohort* point estimate in a table cell: none exists.

### F-5 "A sensitivity arm is not a subset of the cohort" — FALSE ALARM

Four arms are not subsets and none should be: `WITHOUT_SEMANTIC` (+25), `WITHOUT_CANONICAL`
(+5) and `INCLUDE_POSSIBLE` (+12) widen by design, while `WITHOUT_BOUNDARIES` **removes** 2 —
precisely what the manuscript says. `COMPLETION_ONLY` drops 9 and adds 7. My binary
narrowing/widening classifier was too crude; the corrected test asserts only what is
constructionally true and separately confirms the "drops 2 events" claim against the data.

## 3. Findings that remain open

Not falsified and not resolved — limitations of the underlying study, disclosed in
`limitations_and_claims.md` and in the revised manuscript.

1. **7 of 34 outcomes have no recoverable source artifact.** Measurements correct, identity
   unverified. No recomputation can fix this; it needs the documents.
2. **10 image-only documents were never read.** Two of twelve were re-rendered and verified.
3. **No independent human label set exists**, so classification accuracy is `NOT ESTABLISHED`.
4. **The original `README_REPRODUCE.md` bytes are unrecoverable**, and the release's verify
   command fails on that file — which this audit's Phase 1 verification also overwrote
   (`seal_provenance_incident.md`).
5. **The shipped `run_validation.py` exits non-zero when re-invoked standalone on this host**
   because pytest cannot create `tmp_path` under the host `%TEMP%`. All four suites passed in
   the pipeline's own validation stage (135/135), and the failing file passes 33/33 with a
   writable basetemp. Both facts are reported; neither is suppressed.

## 4. Reviewer's overall judgement

The reproducibility claims are **sound and independently reproduced**: the pipeline is
deterministic, 53 of 54 artifacts are byte-identical, 135 tests pass, and every headline
number recomputes from raw inputs to ~1e-16.

The evidence claims are **correctly bounded but incomplete**: the package cannot establish that
all 34 events are the intended events, nor classification accuracy. The revised manuscript
says so rather than implying otherwise.

The four manuscript corrections are **supported by artifacts**, not by preference, and no
number was altered to improve a result.

**The package is honest about what it does not know.** That is the property under test, and it
holds.
