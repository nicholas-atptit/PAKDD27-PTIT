# Independent verification — ablation cross-checks and label provenance

Verification of `K:/PAKDD27_FINAL_EXPERIMENTS_20261114` (ABLATIONS + R4) against the frozen
release `PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`. All code in this directory was written from
scratch for this audit; nothing imports the project pipeline, and nothing in the frozen release was
written to.

Reproduce:

```
python v2_ablation_verify.py        -> ablation_checks.json
python v2_label_provenance.py       -> label_checks.json, adjudication_scan.csv
python v2_scorer_refusal_test.py    -> scorer_refusal_checks.json, built_*.xlsx, CONTROL_*.csv
python v2_make_numbers.py           -> numbers.csv
```

**Bottom line.** Every numeric claim in the ablation set reproduces. The label-provenance claims
reproduce too, and two of them are understated: the project's own adjudication packet exists and is
completely blank, and the workbook's machine column never once contradicts its human column, so the
workbook cannot yield a confusion matrix at all, let alone an accuracy estimate.

---

## 1. Ablation cross-checks — all six gates CONFIRMED

| claim | claimed | recomputed | verdict |
|---|---|---|---|
| six gate removals execute | 6 | 6 (each with an observed effect, §2) | CONFIRMED |
| semantic events added / removed | 25 / 3 | 25 / 3 (id sets identical, not just counts) | CONFIRMED |
| canonical events added / removed | 5 / 1 | 5 / 1 (id sets identical) | CONFIRMED |
| boundaries events added / removed | 0 / 2 | 0 / 2 (id sets identical) | CONFIRMED |
| price_clock events added / removed | 0 / 0 | 0 / 0 | CONFIRMED |
| price_clock path lengths changed | 2 | 2 (`V9EVT-c2aab3049732943a8cb84951` 381→386, `V9EVT-ed701d352ab41905dfae7b57` 451→456) | CONFIRMED |
| reference completely null | 0/0, 0 path changes | 0/0, 0 path, 0 boundary, 0 root, 0 session, 0 reference, 0 censor | CONFIRMED |
| corp_action completely null | 0/0, 0 path changes | 0/0, 0 on all six change counters | CONFIRMED (on the cohort; see §2) |
| MRL cross-check rows / max abs diff | 262 / 0.0 | 262 / 1.53e-16 | CONFIRMED (float tolerance) |
| baseline path rebuild | 34/34, max abs diff 0.0 | 34/34, 0 count mismatches, max abs diff 9.45e-17 | CONFIRMED |

How each was recomputed, without the project's code:

- **Path-length accounting.** Row counts of the saved per-condition path tables
  (`ABLATIONS/logs/paths_*.csv`) were recomputed per event and summed:
  9205 / 14284 / 9467 / 9215 / 9205 / 9205 / 7984 for baseline, semantic, canonical, price_clock,
  reference, corp_action, boundaries — identical to `gate_summary.path_obs_total` in every case.
- **Event-set differences.** Sets of `event_id` in the path tables differ by exactly 25/3 for
  semantic, 5/1 for canonical, 0/2 for boundaries, 0/0 for the other three, and the listed ids match
  the set difference exactly (I compared sets, not counts).
- **Estimator identity.** For all 262 event-conditions I recomputed
  `min(close/reference − 1)` over the retained observations in the path table and compared to the
  pipeline's `mrl_full`: max |diff| = 1.53e-16, zero differences above 1e-12.
- **Path construction.** I rebuilt every baseline path from the raw panel
  (`E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet`, 297 736 rows) with my own implementation of
  the rules: rows after the effective session, cut at the event boundary, cut at the first
  unresolved corporate-action row, restricted to the clock-eligible validity classes
  (`VALID_TRADED_OBSERVATION`, `VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE` — inferred from the
  data, not copied from the project constant). 34/34 path lengths identical, 0 mismatches, max
  MRL difference 9.45e-17.
- **Release corroboration.** The release contains its own ablation cohort
  (`FINAL_ANALYTICAL_COHORT.parquet`, conditions `FINAL_WITHOUT_*`, a separate execution). Per-event
  path lengths agree with this run's path tables in all seven conditions: 34/34, 56/56, 38/38,
  34/34, 34/34, 34/34, 32/32.

**Scope limit.** I did not reimplement the registry or the semantic/canonical membership rules, so I
cannot independently confirm that the 25 events admitted without the semantic gate *semantically
qualify*. What I confirm is that the admitted/removed sets are exactly as claimed and that every
path length and MRL downstream of them follows from the raw panel. The claim's arithmetic is sound;
its semantics rest on the frozen registry, which is out of scope for an ablation audit.

Also note what the "independent MRL cross-check" actually is: it recomputes the estimator from the
pipeline's **own** saved path table. It is an estimator-identity check (useful, and it passes), not
an independent check of path construction. The path rebuild is the check that does that.

---

## 2. Are the "null" gates genuinely null, or did the switch fail?

All six switches demonstrably take effect. For four of them the proof is inside the ablation run;
for `reference` and `corp_action` the cohort-level effect is invisible by construction, so I proved
execution two other ways — from the release's separate ablation cohort and, independently, by
toggling the rule myself on the raw panel.

| gate | evidence the omission executed | effect on the 34 included events |
|---|---|---|
| semantic | 25 events added, 3 removed, 1 path changed | visible |
| canonical | 5 added, 1 removed, 3 path lengths changed | visible |
| boundaries | 2 removed, 3 path lengths changed | visible |
| price_clock | **2 included events gain 5 observations each** (381→386, 451→456); 18 events change in total | +10 observations, MRL unchanged |
| reference | 3 active events change exclusion reason from `REFERENCE_STALENESS_EXCEEDS_CEILING` to `ZERO_RETAINED_VALID_CLOCK` | none |
| corp_action | 9 excluded events change; 7 of them go from a 0-length path to a 202-observation path | none |

**price_clock — yes, it changes path lengths, and the change is real.** The 10 added rows are dated
2024-09-16 to 2024-09-20 in both events, and every one carries
`validity_class = STALE_OR_PROVIDER_CARRIED`, i.e. exactly the rows the clock gate is meant to
exclude. Their closes sit at least 14.4 % (and 20.1 %) **above** the reference price, so they cannot
lower the path minimum: the two events' MRLs stay at −0.5215310808290350 and −0.0045247917767217.
So the "0/0 events, 2 path lengths" pattern is correct and is not a stalled switch. It is also why
the MRL column is insensitive to this gate: the gate binds on the *tail* of the path, not the trough.

**reference — null because of the data, not a dead switch.** Three active THAI events
(`V9EVT-149e501f9d45c1f16e6105d1`, `V9EVT-2259b5866d06b5687288378e`,
`V9EVT-646809f5032a24666906c4c4`) have a reference dated 2021-05-17 with staleness 919, 990 and 925
sessions against a ceiling of 5 — I recomputed all three from the panel, and reproduced all 41
reference dates and prices exactly. Removing the gate admits them past the staleness test, and they
then hit `ZERO_RETAINED_VALID_CLOCK`: their retained path is empty either way (rebuilt from the raw
panel: 0 observations under both settings). They therefore cannot enter the cohort, which is why
the included set stays at 34. The gate fires; the data leaves it nothing to add.

**corp_action — same structure.** The whole panel contains exactly **2** rows with
`validity_class = CORPORATE_ACTION_UNRESOLVED` (2023-03-03 and 2025-08-04, in two different
securities), against 297 736 panel rows. Neither falls inside the window of any of the 34 included
events — I checked every included window explicitly and got an empty list. So the corporate-action
cut can never fire on an included path. But it does fire on excluded ones: switching only that rule
in my own reconstruction moves 7 events from a 0-length to a 202-observation path, and the release's
own run shows the same 0→202 (plus a_i 201→202 on all nine). Genuine structural null, live switch.

**Verdict wording.** "Completely null" is accurate for the numbers the paper reports (event counts,
path lengths, MRLs, all survival quantities on the 34 events). It is not accurate as a statement
about the pipeline: both switches change observable state on excluded events. The distinction
matters because a reader could otherwise read "null" as "I could not get the ablation to run".

---

## 3. Label provenance

### (a) reviewer2 is a copy — CONFIRMED at row level, including free text

- `label.xlsx` sheet `packet`: 294 rows × 22 columns.
- Exact string comparison, row by row, on all six reviewer questions:
  294/294 identical for Q1, Q2, Q3, Q4, Q5 and Q6. Total differing cells across the six questions:
  **0**.
- Full 294×6 block comparison: `reviewer1_*` and `reviewer2_*` are equal in every cell.
- The free-text column `reviewer1_Q6_notes` has 207 distinct values, none empty, longest 406
  characters (Vietnamese notes about blocked sources and materiality judgements). Every one of those
  207 strings repeats verbatim in `reviewer2_Q6_notes`. Two reviewers writing independent notes on
  294 real disclosures cannot produce identical prose; this is a duplicated column, not a second
  annotator.
- `human_consensus` in `HUMAN_AI_LABEL_COMPARISON.csv` equals `reviewer1_Q1` in **294/294** rows.
  The "consensus" is the single label restated, so inter-annotator agreement is undefined — a kappa
  computed from these two columns is 1.0 by construction and carries no information.

### (b) No adjudication exists anywhere — CONFIRMED, and worse than stated

- `adjudicator_final_label`: 0/294 non-empty. `adjudicator_notes`: 0/294 non-empty.
- Cohort `human_adjudicator_final_label`: 0 non-empty in 359 rows / 359 unique events (baseline
  condition). Across the whole 4667-row, 13-condition cohort file: 0 non-empty.
- Sweep of every CSV/XLSX/parquet in the release plus R4: 57 columns have "adjudic" in the name. The
  only populated ones are requirement flags and reasons —
  `adjudication_required` (145 `True` of 294 packets), `adjudication_reason`
  (`BOTH_REVIEWERS_UNSURE_NO_ADJUDICATION` 61, `NEGATIVE_LABEL_NEEDS_ONTOLOGY_OR_EVENT_ROLE_ADJUDICATION`
  30, …), and `human_evidence_status` = `PENDING_ADJUDICATION` (25). Every one of them says
  adjudication is **owed**, none records a decision. Full table: `adjudication_scan.csv`.
- The decisive artefact the audit did not previously cite:
  `legacy_validation/source_reconciliation/PRIORITIZED_FINAL_ADJUDICATION.xlsx` is the project's
  own third-party adjudication packet, with 8 sheets: an `adjudication` sheet of **147** packets and
  **18** decision fields (`adjudication_status`, `final_ontology_family`, `policy_decision_ids`,
  `adjudicator_name`, `adjudicated_at_utc`, `adjudicator_rationale`, plus `final_registry_action`,
  `final_canonical_event_id`, `final_family`, `final_equity_path_eligible`,
  `human_approval_name/timestamp/rationale`, `decision_type`, `decision_text`,
  `final_pair_relation`, `adjudicator_name`, `adjudicator_rationale`). **All 18 are empty in every
  row.** Its READ_ME states: "Third-party adjudication packet; no final answers have been selected"
  and "Original labels/notes are immutable and are not final adjudications."
  The project built the instrument and never filled it in.

### (c) The root-level copy is content-identical — CONFIRMED, with a byte-level caveat

- Bytes and hashes differ: release `label.xlsx` 77 780 bytes,
  sha256 `21793f45f759f70064f06eb7b32ad6ed22add8bd6d6c6e52a35d24bc91ff43eb`; root
  `label (1).xlsx` 77 798 bytes,
  sha256 `e7530a2ac64b8571024042b0e3a04011db2b17d598733682f9a42ff5b11067ac`.
- Cell content: **5 917 cells** compared across both sheets (`packet`, `families`), every row and
  column, values compared exactly — **0 differing cells**. The 18-byte difference is container
  metadata, not data. So "content-identical" is right, and "byte-identical" would be wrong.

### (d) The annotation queue

`R4/human_annotation_queue.csv`: **95** rows = **34** `P1_COHORT_EVENT` + **61** `P2_REVIEWER_UNSURE`,
95 unique `queue_id`s, all 7 annotation columns blank (665 blank cells), `annotator_id` blank on all
95 rows, `blind_to_pipeline` blank on all 95. Structurally correct and entirely unexecuted — it is a
form, not a result.

---

## 4. Does the scorer refuse? — CONFIRMED, and it refuses for the right reason

`R4/classification_evaluation.py` was re-run against label files built from the project's own
workbook, in three constructions, the last two deliberately generous to the project:

| construction | result |
|---|---|
| A — workbook columns verbatim, `adjudicated_Q1` from `adjudicator_final_label` | exit 2: "annotator_1_Q1 and annotator_2_Q1 are identical on every row" + "adjudication is incomplete" |
| B — `adjudicator_final_label` is empty, so promote `reviewer1_Q1` to "adjudicated" (most favourable reading) | exit 2: identical-columns rule |
| C — B, with distinct annotator ids, so only the independence rule can fire | exit 2: identical-columns rule |
| D — control: synthetic genuinely independent annotations | **exit 0, scored 60 rows** |

The control matters: it shows the refusal is caused by the workbook's defects, not by a validator
that rejects everything or a script that crashes. No `validation_results*.csv` was produced from any
workbook construction; the only scored file is `CONTROL_synthetic_scored.csv`, which is synthetic and
is not evidence about this project. The published `classification_selftest.json` (kappa 0.4797,
accuracy 0.7547) is likewise random numbers and must not be cited as a result.

---

## 5. Can the label workbook support any accuracy estimate?

**No. Not one, on any question, at any sample size, from these artefacts.** Four independent reasons,
each sufficient on its own:

1. **There is one annotator.** `reviewer2` is a byte-for-byte duplicate of `reviewer1` (0/294
   differing cells on all six questions, including 207 distinct free-text notes). Any quantity
   labelled "reviewer agreement" or "consensus" is the same column counted twice.
2. **There is no reference standard.** `adjudicator_final_label` and `adjudicator_notes` are empty in
   294/294 rows; `human_adjudicator_final_label` is empty in 359/359 cohort events; and the
   dedicated 147-packet adjudication workbook has all 18 decision fields empty and states in its
   READ_ME that no final answers have been selected. Accuracy requires a reference standard
   independent of both the annotator column and the machine column; none exists anywhere in the
   project's label artefacts.
3. **The machine label is not in the same response space.** `ai_label` takes 14 distinct values:
   118/294 rows are categorical codes (`CONFIRMED_INVALID`, `DUPLICATE_OR_UPDATE`,
   `REQUIRES_HUMAN_REVIEW`, `ADDED_IN_B6:QUALIFYING`, …) and 176 are compound `P=…;I=…;W=…;D=…`
   strings. Neither is a YES/NO/UNSURE answer to Q1, so terms must be recoded before any comparison —
   and the recoding rule would be chosen by the people reporting the accuracy.
4. **Even the in-workbook "machine" column is a function of the human column.** Cross-tabulating
   `human_consensus` against `supported_label` over all 294 packets gives **zero** direct
   YES/NO contradictions: human YES → 1 YES / 3 UNRESOLVED / 0 NO; human NO → 148 NO / 81
   UNRESOLVED / 0 YES; human UNSURE → 61 UNSURE. The machine column only ever weakens or confirms
   the human label. A 2×2 table from this has an empty off-diagonal by construction, so "accuracy" is
   100 % before any data is examined. Any number computed from this workbook would be an artefact of
   how the columns were written.

Consistent with this, R4 correctly produced no `validation_results.csv` and recorded
`"verdict": "ACCURACY NOT ESTABLISHED"`. That is the right call; the finding should be reported as a
limitation, not softened.

### Minimal annotation design that would change this

The smallest credible design that produces a defensible accuracy number:

1. **Target and unit.** Q1 ("does this packet qualify as a primary shock?") on a fixed item set:
   the existing 95-item queue (34 P1 cohort events + 61 P2 reviewer-UNSURE packets). Keep the two
   strata separate; do not pool them silently, because the P2 stratum is deliberately enriched for
   hard cases.
2. **Two genuinely independent annotators.** Two different people, annotating the same 95 items
   separately, each blind to `ai_label`, to the original reviewer columns, and to each other. Record
   `annotator_id`, timestamp, and a signed statement of independence per annotator. The current
   columns fail this on all counts.
3. **Adjudication of every disagreement**, by a named third party, with `adjudicated_label`,
   `adjudicator_id`, `adjudicated_at_utc` and a one-line rationale. Pre-specify the UNSURE policy
   (recommended: keep UNSURE out of the decisive set and report its frequency, rather than forcing
   it to YES/NO). The 147-packet `PRIORITIZED_FINAL_ADJUDICATION.xlsx` already has exactly these
   fields — they need filling, not redesigning.
4. **Recode the machine side into the same space** and publish the recoding table before scoring.
   `ai_label` must be mapped to YES/NO/UNSURE per question, or the comparison is undefined.
5. **Report the right quantities**: Cohen's/Fleiss' kappa between the two annotators *before*
   adjudication, then accuracy, precision, recall and F1 against the adjudicated labels with Wilson
   intervals, plus the decisive n and the UNSURE fraction.
6. **Size.** 95 decisive items gives a Wilson 95 % half-width of ±0.099 at p = 0.5 and ±0.086 at
   p = 0.75. The 34 cohort events alone give ±0.159 and ±0.138 — too wide to support any claim that
   one pipeline variant beats another. If the headline number must be cohort-only, annotate beyond
   the cohort to reach ≥150 items (±0.079 at p = 0.5, ±0.069 at p = 0.75) or state the interval and
   make no comparative claim.

Until 1–3 exist, the correct sentence in the manuscript is that classification accuracy is
unmeasured, with the reason stated — not that it is high, low, or pending.

---

## 6. What I could not verify

- Semantic/canonical gate logic: not reimplemented, so gate *content* is taken from the frozen
  registry. The counts and downstream arithmetic are verified; the semantic correctness of which
  events qualify is not.
- Event anchors (effective session, boundary, reference price) necessarily come from the pipeline's
  cohort; my path rebuild re-derives everything downstream of those anchors. Rebuilding the registry
  from raw disclosures is a different, much larger task.
- The release's `FINAL_WITHOUT_*` cohorts are used as corroboration only. They are a separate
  execution of the same code, so they confirm that this run is a faithful reproduction — they are not
  independent of the pipeline.

## 7. Files in this directory

| file | contents |
|---|---|
| `v2_ablation_verify.py` | independent recomputation of all ablation quantities, path rebuild, switch-execution proofs |
| `v2_label_provenance.py` | cell-level reviewer comparison, adjudication sweep, workbook/copy comparison, queue checks |
| `v2_scorer_refusal_test.py` | builds label files from the workbook and re-runs `R4/classification_evaluation.py` |
| `v2_make_numbers.py` | assembles `numbers.csv` from the three JSONs |
| `numbers.csv` | quantity, claimed, recomputed, abs_diff, verdict (56 rows) |
| `ablation_checks.json`, `label_checks.json`, `scorer_refusal_checks.json` | full evidence, including every per-event detail quoted above |
| `adjudication_scan.csv` | all 57 adjudication-named columns across the release and R4, with fill counts |
| `built_A/B/C_*.xlsx`, `CONTROL_synthetic_*.xlsx`, `CONTROL_synthetic_scored.csv` | scorer test inputs and the synthetic control output (not evidence) |
| `run_ablation_verify.log`, `run_label_provenance.log`, `run_scorer_refusal_test.log`, `run_make_numbers.log` | console output of each run |
