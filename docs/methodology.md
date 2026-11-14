# Methodology

A condensed, self-contained statement of what the study does, transcribed from manuscript
Sections 3–5 (`manuscript/source/main.tex`, labels `sec:data`, `sec:taxonomy`, `sec:design`).
Nothing here is inferred from the code: where the implementation and this page could disagree,
this page follows the manuscript, and the manuscript is authoritative.

## 1. Sources and frame

| Element | Value |
|---|---|
| Frame | 25,657 official disclosures published through the public channels of IDX, Bursa Malaysia, SET and HOSE |
| Study universe | 196 securities — 59 Indonesian, 10 Malaysian, 84 Thai, 43 Vietnamese — of which 187 contribute at least one enumerated disclosure in the entry window |
| Entry window | 1 January 2024 – 1 June 2026 |
| Prices | one frozen provider panel; Indonesian, Malaysian and Thai series are adjusted closes, Vietnamese series are vendor-normalised closes; the panel ends 29 May (Indonesia, Malaysia) or 1 June 2026 (Thailand, Vietnam) |
| Captured sources | 115 source artefacts, used to check the registry against the documents it claims to describe |
| Review registry | 359 disclosure records — 353 inside the frame plus 6 outside it; 203 have unresolved underlying validity, 116 are not eligible, 40 are valid |

The original pipeline (B0) applied a multilingual, machine-assisted classification of "primary
shocks" and produced 107 canonical primary-shock disclosures and 57 measured outcome events on 33
securities. The corrected pipeline yields 46 active candidate events and 34 measured outcomes on
27 securities — 8, 2, 14 and 10 outcomes and 8, 2, 9 and 8 securities in Indonesia, Malaysia,
Thailand and Vietnam respectively.

## 2. Effective session

For event *i* on security *j*, the effective session *s_i* is:

- the disclosure date itself, if the exact local timestamp falls on a trading session at or
  before that market's cutoff — 16:00 Jakarta, 17:00 Kuala Lumpur, 16:30 Bangkok, 15:00 Ho Chi
  Minh City; otherwise
- the first session strictly after the disclosure date.

This rule is the reason a 14-minute margin can decide a result: one corrected event
(MAPI, Indonesia) moves because its timestamp crosses the 16:00 cutoff.

## 3. Clock validity

`V_j` is the set of dates on which security *j* has a **clock-valid** observation. A row is
excluded when it is stale or suspended — zero volume with an unchanged close for at least five
consecutive sessions, escalated to suspension when an official notice supports it — or when it
falls inside an unresolved corporate-action discontinuity.

Stale rows are not a nuisance filter. In B0, eight of 57 outcome paths advanced their event clock
through stale or suspended rows.

## 4. Reference anchor

The anchor `r_i` is the close on the latest clock-valid date preceding the effective session:

```text
r_i = P_{j,t_i^0},   t_i^0 = max{ t in V_j : t < s_i }
```

It is admitted only if it lies at most **five market sessions** before `s_i`. The reference gate
rejects, for example, three Thai candidates whose references are 919, 990 and 925 sessions stale
against that ceiling. In B0, 51 of 57 references were valid; in the final cohort, 34 of 34.

## 5. Retained path, boundaries, corporate actions

With `x_ik = P_ik / r_i − 1`, the retained path is the sequence of valid observations with

```text
s_i < t < min(b_i, kappa_i)
```

where `b_i` is the effective session of the next primary event on the same security strictly
after `s_i`, and `kappa_i` is the first unresolved corporate-action discontinuity.

`b_i` is recomputed from the corrected timeline, never cached. Caching the boundary is a failure
mode in its own right: repairing or re-timing one event changes the truncation point of the event
before it on the same security, and a pipeline that caches boundaries keeps the old truncation.

## 6. Estimands

| Estimand | Definition |
|---|---|
| Maximum reference-relative loss | `MRL_i = min_k x_ik` over the retained path |
| Complete-horizon MRL | `MRL_i^(h) = min_{k<=h} x_ik`, defined only where `n_i >= h` |
| Recovery time | `T_i = min{ k : P_ik >= r_i }` — the first return to the anchor |
| Censoring | if no such `k` exists, the duration `D_i = n_i` is right-censored by the next primary event, a discontinuity, or the end of the series |
| Kaplan–Meier | `S_hat(t) = prod_{u<=t} (1 - d(u)/Y(u))`; `Recovery@h = 1 - S_hat(h)` |
| RMST | `RMST_h = integral_0^h S_hat(u) du` |
| Relapse | a close below `0.95 r_i` within 20 observations after recovery, evaluated where it is observed or where at least 20 post-recovery observations exist |

**Recovery time is not durable recovery.** In 26 of the 34 final events the running minimum falls
*after* the coded recovery time — one security returns to its anchor on observation 1 and then
falls 52.15 % by observation 348 of its extended window. `T_i` and `MRL` answer different
questions and neither substitutes for the other.

## 7. Identification

Let `t_max` be the largest observed duration. `S_hat(h)` is identified **if and only if**
`h <= t_max` or `S_hat(t_max) = 0`. If `t_max` is a censoring time with `S_hat(t_max) > 0`, the
data contain no information about whether the remaining mass recovers in `(t_max, h]`, and the
estimand is bounded but not identified:

```text
1 - S_hat(h)  in [ 1 - S_hat(t_max), 1 ]
RMST_h        in [ integral_0^{t_max} S_hat(u) du ,  integral_0^{t_max} S_hat(u) du + S_hat(t_max)(h - t_max) ]
```

The release reports the bounds and no point value. For the final cohort, `t_max = 60` is an
administrative censoring with `S_hat(60) = 0.0294`, so `Recovery@100` is bounded in
`[97.06 %, 100 %]` and `RMST(100)` in `[5.68, 6.85]`.

**Identification is not precision.** The presentation-support rule was fixed before the final
outcome run: at `h in {20, 40, 60, 100}` both cohorts must be identified and have
`Y(h) >= max(10, ceil(0.2 N))` and at least five distinct securities at risk. The final cohort has
2, 1 and 1 events at risk at 20, 40 and 60 (B0: 6, 4, 3), far below that floor, so **no horizon
meets the rule**. The rule was fixed in advance, with the caveat that earlier stages had already
exposed the tail problem, so it is not blind to it.

## 8. Five record axes

The original registry stored one label per disclosure. The audit registry stores five separate
axes, because a single label cannot express "valid event, wrong instrument":

1. **underlying-event validity** — valid, not eligible, unresolved;
2. **disclosure role** — initial disclosure, follow-up, proposal, outcome or implementation
   notice, amendment;
3. **focal entity** — issuer, issuer via subsidiary, insider or related party, external
   shareholder, target;
4. **instrument** — ordinary share, warrant, subscription right, bond, subsidiary equity;
5. **equity-outcome eligibility** — determined only after the measurement gates.

## 9. Six removable gates

Each gate is a deterministic rule with regression tests, and each is implemented so it can be
disabled through the pipeline's own `omit` switch.

| Gate | Enforces |
|---|---|
| Semantic | validity and role axes: routine notices and non-initial disclosures do not enter as events |
| Canonical | one root per source-linked underlying event — the earliest qualifying public disclosure |
| Reference | the anchor is valid and at most five sessions old |
| Price clock | only clock-valid rows advance the event clock |
| Corporate action | withhold the outcome until corporate-action terms are validated |
| Boundaries | recompute the next-event truncation from the corrected timeline |

The gates are not independent of one another, and their measured effects are not additive. The
ablation design and its results are in [results.md](results.md#ablations).

## 10. What is deliberately not treated as an independent channel

The reference anchor is, by construction, the analysis close of the last valid session before the
effective session. It is therefore a deterministic function of the timing decision, not a separate
mechanism: across all 418 event arms the declared reference equals that prior-session close to
machine precision. Root selection and timing are the only independent degrees of freedom, and a
"reference" change is always the timing change expressed in the level. The three are still
reported separately because each is diagnosable in isolation.

## 11. Where this is implemented

| Concern | Code | Test |
|---|---|---|
| Path construction, clock validity, anchors | `src/release/vdq/price_qc.py`, `src/release/common.py` | `tests/smoke/test_measure.py` |
| Canonicalisation and the five axes | `src/release/vdq/registry_qc.py` | `tests/smoke/test_gates.py` |
| MRL, recovery, KM, RMST, identification | `src/release/e4_measure.py`, `src/release/vdq/estimands.py` | `tests/smoke/test_measure.py`, `tests/smoke/test_estimands.py` |
| Gate logic and boundary rules | `src/release/final_analysis.py` | `tests/smoke/test_gates.py` |
| Ablations | `src/experiments/ablations.py`, `src/experiments/ablations_gate_table.py` | `tests/smoke/test_measure.py::test_gate_removal_changes_the_measured_result` |
| Verified quantities | `reproducibility/expected_results.json` | `reproducibility/validation_rules.yaml` |

Portability changes made to run this code on Linux — and only those — are listed in
`REPRODUCIBILITY.md` §3 and mapped file by file in `src/experiments/PORT_MANIFEST.json`.
