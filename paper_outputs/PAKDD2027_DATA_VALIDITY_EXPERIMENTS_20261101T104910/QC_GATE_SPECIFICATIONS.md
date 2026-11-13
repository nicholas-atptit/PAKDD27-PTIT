# QC Gate Specifications: Ruleset VDQ-QC-1.1.1

**Code.** `vdq/registry_qc.py`, `vdq/lexicon.py`, `vdq/price_qc.py`, `vdq/pipeline.py`.

**Parameters.** `config/qc_params_v1.json` (v1.0) and `config/qc_params_v1_1.json` (v1.1).

**Rule freezes.** `config/RULESET_FREEZE_SEMANTIC.txt` (v1.0), `RULESET_FREEZE_V1_1.txt` (before the held-out sample was drawn), and `RULESET_FREEZE_V1_1_1.txt` (after the unit-test bug fix). The rule history is in `logs/CHANGE_LOG.txt`.

**Status.** All gates were designed **after** the original results had been inspected. The exercise is a retrospective, post-hoc data-quality evaluation, not an ex-ante protocol.

**Common properties.**

- No gate references an event ID or a ticker. The test `test_no_hardcoded_event_ids_or_tickers_in_qc_code` enforces this, and also that QC code never imports the reference-label module.
- Every gate emits machine-readable reason codes.
- Unknown or ambiguous cases go to `REQUIRES_HUMAN_REVIEW` or `INSUFFICIENT_EVIDENCE`, never to a silent pass.
- No gate uses returns, losses, or recovery outcomes.

| Gate | Inputs | Deterministic rule | Parameters | Reason codes / outputs | Unknown handling | Tests |
|---|---|---|---|---|---|---|
| **QC1** Provenance | headline, source, timestamp | All three present and non-empty | — | `QC1_MISSING_HEADLINE` / `_SOURCE` / `_TIMESTAMP` → status `INSUFFICIENT_EVIDENCE` | Fails closed | covered in integration |
| **QC2** Issuer and instrument identity | headline | Instrument = WARRANT if the headline contains `<CODE>-W<n>`, "warrant", or "chứng quyền"; = RIGHT if `<CODE>-R` or HMETD. Subject = insider/related party if an insider-subject term **and** a transaction term co-occur. A focal-entity review is raised when a capital reduction names another entity sharing no tokens with the issuer. | — | `QC2_INSTRUMENT_IS_WARRANT_NOT_UNDERLYING_SHARE`, `QC2_SUBJECT_IS_INSIDER_OR_RELATED_PARTY_TRANSACTION`, `QC2_FOCAL_ENTITY_MAY_BE_SUBSIDIARY_REVIEW` | Review | `test_warrant_expiry_is_not_a_share_suspension`, `test_insider_rights_trade_…` |
| **QC3** Ontology / semantic validity | headline (+ HOSE body text for Vietnam), frozen family | Concept lexicon with **exact Vietnamese diacritics and word boundaries**. Routine patterns come from the frozen V7 routine list: insider trade → `MINOR_SHAREHOLDING_NOTIFICATION`; warrant + listing administration → `ADMINISTRATIVE_LISTING_NOTICE`; debt documentation without default, insolvency or rating concept → `ROUTINE_DEBT_DOCUMENTATION`. The family must be supported by a required concept; if not, the family is corrected to the detected concept, or the record is marked unsupported. Review triggers: plan without decision, rating affirmation, resumption notice, compound announcement. | — | Statuses `CONFIRMED_VALID`, `CONFIRMED_INVALID`, `WRONG_EVENT_FAMILY`, `INSUFFICIENT_EVIDENCE`, `REQUIRES_HUMAN_REVIEW`; `corrected_family`; `rights_subtype` | Review / insufficient | `test_diacritic_exact_matching_fixes_no_va_collision`, `test_debt_documentation_and_rating_exception`, `test_family_without_supporting_concept_is_flagged` |
| **QC4** Canonicalization | security, effective session, headline, family, market calendar | Union-find within a security using rules C1–C6 (below). The earliest disclosure is canonical. Non-canonical rows are neither outcome events nor boundaries. | `entity_window_sessions`=120, `similarity_window_sessions`=20, `similarity_threshold`=0.5, `short_window_sessions`=5, `canonical_rules` | `duplicate_group`, `canonical_event_id`, `group_role`, `canonicalization_rule` | Ambiguous same-family chains without keys are not merged | `test_canonicalization_rules`, `test_canonicalization_has_no_one_to_many_expansion` |
| **QC5** Timing | timestamp, precision, market calendar | Frozen cutoffs (16:00 / 17:00 / 16:30 / 15:00 local). Same session if at or before the cutoff on a session day; otherwise the next session; date-only → next session. | `timing_cutoffs_local` | `effective_session` | — | `test_qc5_effective_sessions_match_frozen` (104/104) |
| **QC6** Corporate action | price row class, rights flags | Rights events remain outcome-ineligible (the frozen rule: terms unavailable). A discontinuity row censors the path at the last observation before it. | `discontinuity_abs_return`=0.5 | `CORPORATE_ACTION_UNRESOLVED`, censor `PRICE_DISCONTINUITY` | Censor, never adjust | `test_stale_run_suspension_and_discontinuity` |
| **QC7** Trading activity / stale / suspended | `analysis_close`, `raw_volume`, calendar, official disclosures | Stale = zero volume **and** close unchanged **and** a run of ≥ K such rows. Escalated to suspended if an official suspension, resumption, or rehabilitation disclosure (share instrument only) falls within ±30 days of the run. Discontinuity = absolute return > 0.5 after a stale run, a session gap ≥ K, or a provider corporate-action flag. Only traded or limited-evidence rows enter the clock. | `stale_run_min_sessions` K=5 (grid 2–20 in robustness), `suspension_evidence_days`=30 | Classes `VALID_TRADED_OBSERVATION`, `VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE`, `STALE_OR_PROVIDER_CARRIED`, `SUSPENDED_NONTRADING`, `CORPORATE_ACTION_UNRESOLVED`, `INSUFFICIENT_EVIDENCE`; `clock_eligible` | Missing volume → limited evidence (kept, flagged) | `test_zero_volume_alone_and_constant_price_alone_are_not_invalid`, `test_stale_run_suspension_and_discontinuity` |
| **QC8** Reference validity | last clock-row before the effective session | The reference must be a clock-eligible class and within ≤5 market sessions of the effective session (the frozen MAIN ceiling) | `reference_max_staleness_sessions`=5 | `REFERENCE_NOT_VALID_TRADED_OBSERVATION`, `REFERENCE_STALENESS_EXCEEDS_CEILING` | Event becomes outcome-ineligible; never interpolated | `test_b5_timeline_invariants` |
| **QC9** Boundaries / censoring | corrected active canonical events | Next boundary = next active canonical primary of the same security; inactive (invalid or duplicate) rows never bound. Censor reasons: next shock, administrative end, or price discontinuity. | — | `boundary`, `boundary_event_id`, `censor` | — | `test_b5_timeline_invariants` |
| **QC10** Final eligibility / consistency | all gates | Eligible iff active, frozen technical member, not a rights event, valid reference, and ≥1 retained observation (and not under review when `include_review=False`). Assertions cover a unique canonical key, reference < effective session < first path date, last path date < boundary, and clock-eligible reference. | — | `exclusion_reason` | — | `test_b5_timeline_invariants`, `test_corrected_run_is_deterministic`, `test_b0_reproduces_frozen_release_event_by_event` |

## QC4 rules

- **C1.** Normalized headline equality, after removing "(Edit template)", "(revised)" and punctuation.
- **C2.** Same effective session. This is a *joint shock*: the paths cannot be separated, so it is not necessarily a semantic duplicate.
- **C3.** Shared entity key within the same family group and 120 sessions. Keys are a Vietnamese target ticker after "cổ phiếu", a Thai civil-case number, a warrant code, or the first three capitalized tokens of an acquisition or tender target.
- **C4.** Token Jaccard ≥ 0.5 within the same family group and 20 sessions, with no conflicting entity keys. The conflict guard was added in v1.1.1.
- **C5** (v1.1). A later results, completion or clarification notice in the same family group within 120 sessions, with no conflicting keys.
- **C6** (v1.1). Same family group within 5 sessions, with no conflicting keys.

## Parameter justification

- **K=5.** Equals the frozen MAIN reference-staleness ceiling, which already encodes a five-session tolerance. A sensitivity grid {2, 3, 5, 10, 20} is reported; it was not used to select a value.
- **Discontinuity 0.5.** A ±50% one-observation move after non-trading was taken as the boundary of plausible un-annotated trading moves. It flags only 2 rows in 297,736.
- **Windows of 120 and 20 sessions.** Chosen to cover tender-offer timetables, which run about 1–4 months, while keeping unrelated same-family events apart.
- No parameter was tuned on downstream outcomes.
