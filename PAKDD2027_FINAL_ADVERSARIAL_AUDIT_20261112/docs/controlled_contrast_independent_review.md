# Independent adversarial review of the four controlled contrasts (BTS, SAB, MAPI, INTP)

Audit workspace: `PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112`
Release under audit (READ-ONLY): `paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`
Interpreter: `PAKDD2027_AUDIT_20261112/env/pakdd2027-repro/Scripts/python.exe`
(pandas 3.0.1, numpy 2.2.6, pyarrow 23.0.1, scipy 1.16.1)

Estimand, re-implemented from `scripts/vdq/estimands.py` and not imported from it:

```
rel       = analysis_close / reference - 1
mrl_full  = min(rel) over the retained path
```

Scripts: `scripts/contrasts/recompute_contrasts.py`, `adversarial_probes.py`,
`adversarial_probes_2.py` … `adversarial_probes_6.py`, `consolidate.py`.
Machine-readable record: `outputs/contrasts/contrast_recompute.json`.

---

## 0. Headline

**Every arithmetic number in the prior analysis reproduces.** The largest absolute deviation
across all 34 checked quantities is `4.9e-05`, entirely attributable to the prior analysis
quoting 4 decimal places. I found no wrong number.

**The evidentiary grading does not survive.** Five grades are wrong or overstated, one
component the prior audit declared uncomputable is in fact computable, the flagship
"exact additive decomposition" certifies an algebraic identity rather than a measurement,
and two manuscript sentences are factually false about registry state and about dates.

The prior analysis's own top-line conclusion — *"the components cannot be separated here"*
for SAB, *"this is a genuine isolated contrast"* for BTS — is the right shape of caution
applied inconsistently. The correct position is:

| Case | Clean single-input contrast exists? | Delta reproduced? |
|---|---|---|
| BTS | yes — boundary only, B0 policy held fixed | −54.066993 pp, exact |
| SAB | yes — boundary only, B0 policy held fixed | −19.696970 pp (prior audit: "undefined") |
| MAPI | yes — anchor only, on 14 nested dates | +12.525035 pp, exact |
| INTP | no — order-dependent by 0.301601 pp | n/a (not identified) |

---

## 1. BTS — "boundary propagation, exactly additive"

### 1.1 Recomputed

| Quantity | Prior claim | Recomputed | Δ |
|---|---:|---:|---:|
| B0 path n | 2 | 2 | 0 |
| Final path n | 381 | 381 | 0 |
| Reference (both arms) | 4.180000 | 4.180000 | 0 |
| B0 MRL | +1.9139% | +1.913885% | −1.5e−05 |
| Final MRL | −52.1531% | −52.153108% | −8e−06 |
| Paired Δ | −54.0670 pp | −54.066993 pp | +7e−06 |
| B0 boundary | 2024-08-02 | 2024-08-02 | match |
| Final boundary | 2026-03-02 | 2026-03-02 | match |
| Boundary component | −54.0670 pp | −54.066993 pp | +7e−06 |
| "Other" component | 0.0 | 0.0 | 0 |
| Calendar Δ (n=2) | 0.0 | 0.0 | 0 |
| Prefix Δ (n=2) | 0.0 | 0.0 | 0 |

Path derivation verified independently: 386 raw sessions in `(2024-07-30, 2026-03-02)`, minus
5 `STALE_OR_PROVIDER_CARRIED` rows (2024-09-16…2024-09-20) = 381. Arithmetic consistent.

### 1.2 The "exact additive decomposition" is an identity, not a measurement

The prior analysis reports `residual = +6.9e-15 pp (machine zero)` and calls this a
"genuine isolated contrast". The residual is zero because it cannot be anything else.

The release computes (`scripts/final_analysis.py:83-88`):

```python
counter = observed_path(prices, final_effective_session, B0_boundary, clock=True, corporate=True)
boundary_induced = final_mrl - mrl(counter, final_reference)
other_measurement = mrl(counter, final_reference) - B0_mrl
```

BTS has **identical effective session, identical reference, and a 2-observation window**.
I verified by exact array equality that the counterfactual path is observation-for-observation
identical to the B0 path:

```
CF_EQUALS_B0 = True    (same dates, same closes, atol=0, rtol=0)
CF_EQUALS_FINAL = False
```

Therefore `other = counter − B0 ≡ 0` **by construction**, and
`boundary = final − counter = final − B0 = total`. The decomposition is a one-term
restatement of the total delta wearing two labels. The machine-zero residual tests nothing:
`total = (final − c) + (c − B0)` closes for *any* `c`.

This is systematic, not incidental. Cohort-wide, **16 of the 17 defined boundary components
are exactly zero** for the same reason (`CF_EQUALS_FINAL` for those pairs). The reported
"boundary component averages −3.18 pp over the 17 pairs" is arithmetically correct
(recomputed −3.180411) but is `−54.066993 / 17` — one number divided by seventeen zeros.
It is not a distribution over boundary effects, and the manuscript's sentence
("A single re-timed or removed event can thus move an MRL by tens of points") is supported by
`n=1`, not by 17 observations.

### 1.3 The boundary channel IS identified — by a contrast the prior audit did not run

Holding B0's own policy (no clock filter, no corporate-action filter), B0's effective session
and B0's reference, and changing **only** the boundary:

| Counterfactual | n | MRL | Δ vs B0 |
|---|---:|---:|---:|
| B0 boundary on (2024-08-02) | 2 | +1.913885% | — |
| Corrected boundary (2026-03-02) | 386 | −52.153108% | **−54.066993 pp** |
| Boundary removed entirely (to panel end 2026-06-01) | 447 | −52.392342% | −54.306228 pp |

The corrected-boundary counterfactual reproduces the reported number **exactly**, so the
boundary is genuinely the operative input. Grade: **IDENTIFIED BY CONTROLLED CONTRAST** —
but the identification comes from my B0-policy counterfactual, not from the release's
decomposition, which is degenerate.

### 1.4 Where the −54 pp actually lives

MRL is a running minimum, hence monotone non-increasing in window length **by construction**.
The BTS window grows from 2 to 381 observations (×190.5) and spans 576 days.

| Horizon | Δ vs B0 (pp) |
|---|---:|
| h = 2 | 0.00 |
| h = 20 | −11.961729 |
| h = 100 | −11.961729 |
| h = 200 | −11.961729 |
| h = 381 (full) | −54.066993 |

**77.9% of the delta exists only past observation 200.** The minimising observation is
2026-01-13 (close 2.00), 345 sessions after the B0 boundary. So:

- The boundary mechanism is real and isolated.
- The *magnitude* is dominated by the estimand's horizon-dependence, not by the chronology
  defect. Quoting "−54.07 pp, the whole difference is boundary-induced" invites the reading
  that the cached boundary "cost" 54 pp. On any like-for-like horizon the contrast is
  ≈ −11.96 pp.
- The prior analysis does note "the entire difference lies beyond any support the two arms
  share", but does not draw the arithmetic consequence, and grades the mechanism
  "Directly verified, isolated" without qualification.

### 1.5 The truncating event was NOT removed — the eligibility RULE changed

Prior analysis and manuscript both assert the truncating event "is no longer active after the
correction". This is **false about the record's status**.

`V9EVT-f3b6a0c089b315460bfdbeb4` is present in `FINAL_EVENT_REGISTRY.csv` with:

```
underlying_event_validity = VALID
realization_status        = CONDITIONAL_COMPOUND_RESTRUCTURING_PROPOSAL
materiality_status        = POTENTIALLY_MATERIAL_UNREALIZED_PLAN
outcome_eligible          = False
```

It sits between the two boundary dates (2024-08-02), along with three other skipped records
(2024-09-11, 2024-09-20, 2025-06-03). What changed is the **boundary rule**:

- B0: boundary = the next event of **any kind** (event is absent from B0's outcome cohort).
- Final: boundary = the next **outcome-eligible** event's effective session.

Verified: final boundary 2026-03-02 = `effective_session` of `V9EVT-5f45fa1a...`
(`boundary_equals_next_eligible = True`, `boundary_equals_next_any = False`).
Six cohort events have boundaries that skip intermediate registry records under this rule —
so boundary-skipping is normal operation, not evidence of a chronology defect.

**Correct characterisation:** B0 cached a boundary computed under a superseded eligibility
rule. That is a caching/recompute defect. It is *not* "a spurious event was deleted from the
chronology", and the scientific lesson ("boundaries must be recomputed, never cached") survives
while the stated mechanism does not.

### 1.6 Grades assigned (BTS)

| Mechanism | Prior grade | This audit |
|---|---|---|
| Root replacement | not claimed | **DIRECTLY OBSERVED** (absent: same event id, same dates) |
| Re-anchoring | not claimed | **DIRECTLY OBSERVED** (absent: reference 4.18 in both arms) |
| Boundary propagation | "Directly verified, isolated" | **IDENTIFIED BY CONTROLLED CONTRAST** (via B0-policy counterfactual; the release's own split is degenerate) |
| Observation support / clock | "residual = machine zero" ⇒ inert | **DESCRIPTIVE ONLY** — the zero is forced; the two arms *do* use different clock policies (final drops 5 stale rows), but on a 2-row window neither binds, so the contrast is uninformative rather than probative |

---

## 2. SAB — "components not separable"

### 2.1 Recomputed

| Quantity | Prior claim | Recomputed | Δ |
|---|---:|---:|---:|
| B0 path n | 33 | 33 | 0 |
| Final path n | 394 | 394 | 0 |
| Reference | 46.20 → 45.54 | 46.200000 → 45.540000 | 0 |
| B0 MRL | −2.4675% | −2.467532% | −3.2e−05 |
| Final MRL | −21.0365% | −21.036451% | +4.9e−05 |
| Paired Δ | −18.5689 pp | −18.568919 pp | −1.9e−05 |
| Prefix Δ (n=33) | +0.8645 pp | +0.864546 pp | +4.6e−05 |
| Calendar n | 0 | 0 | 0 |
| Boundary component | NaN ("undefined") | **−19.696970 pp** | claim withdrawn |

### 2.2 The n=33 prefix is NOT a re-anchoring contrast

The prior analysis says the prefix "isolates the re-anchoring contribution" and that
"on the only shared support the two arms have — the first 33 observations — the difference is
+0.86 pp". The windows are:

```
B0  prefix: 2024-09-10 .. 2024-10-24   (n=33)
FIN prefix: 2024-10-28 .. 2024-12-11   (n=33)
shared dates between them: 0
anchors: 46.20 vs 45.54   (differ)
gap between windows: 4 days
```

The prefix contrast varies **four** things simultaneously: calendar dates, reference anchor,
market regime, and which 33 of 394 sessions are sampled. It holds only path length fixed.
**+0.86 pp must not be read as "the re-anchoring contribution", and the word "isolates" is
wrong.** Grade for the prefix-as-re-anchoring: **NOT IDENTIFIED**.

### 2.3 A genuine anchor contrast does exist (and disagrees with +0.86)

Two realisable single-input contrasts, each holding the date set fixed:

| Design | Cell | Δ pp |
|---|---|---:|
| B0's 33 dates, old anchor → new anchor | anchor only, at B0 support | **+1.413514** |
| Final's 394 dates, new anchor → old anchor | anchor only, at final support | **+1.128051** |

Both isolate the anchor. They differ by **0.285463 pp** (the interaction), so the anchor effect
is real and identified, but its size depends on which support you condition on.

### 2.4 The "undefined" boundary component is computable

The prior analysis states: *"the release reports boundary_induced_mrl_delta = NaN for SAB
precisely because the B0 boundary equals the new root session — restoring it would restore the
truncation that the root replacement removed. The components cannot be separated here."*

The NaN is real but it is an artefact of **one specific counterfactual construction**, not a
property of the data. The release builds the counterfactual with the *final* effective session
(2024-10-25) **and** the B0 boundary (2024-10-25), so `date > 2024-10-25 AND date < 2024-10-25`
→ **n = 0** observations, and `boundary_induced = NaN` because `len(counter) == 0` is tested
(`final_analysis.py:86`).

Holding B0's own effective session (2024-09-09) and B0's policy, and removing only the
2024-10-25 boundary:

| Counterfactual | n | MRL | Δ vs B0 |
|---|---:|---:|---:|
| B0 boundary on | 33 | −2.467532% | — |
| Boundary removed | 428 | −22.164502% | **−19.696970 pp** |
| Corrected boundary (= none) | 428 | −22.164502% | −19.696970 pp |

So the boundary channel for SAB is **−19.696970 pp** and the anchor channel is
**+1.128051 pp**; they sum to −18.568919, the full delta. **"Cannot be separated" is false.**
What is true is that the split is **order-dependent** (support-first −19.696970 + 1.128051;
anchor-first +1.413514 − 19.982433; disagreement 0.285463 pp), so no *unique* allocation exists.
That is a weaker and different statement.

### 2.5 The prior analysis's causal sentence is unsupported

*"The remaining −19.43 pp is entirely attributable to the extra 361 observations that B0 never
saw."* This is a tautology of the running minimum (see §5.3), not a mechanism attribution.
The final arm's argmin is **2025-04-08** (35.96), which lies 5.5 months beyond the B0 window
entirely. The two arms differ in length by ×11.9; the estimand guarantees the longer arm looks
worse. No contrast separates "extra observations" from "different months observed".

### 2.6 Grades assigned (SAB)

| Mechanism | Prior grade | This audit |
|---|---|---|
| Root replacement | "Verified jointly, not separable" | **DIRECTLY OBSERVED** (ids differ; 2024-09-06 → 2024-10-24; plan → formal offer) |
| Re-anchoring | "Verified jointly, not separable" | **IDENTIFIED BY CONTROLLED CONTRAST** (+1.413514 at B0 support; +1.128051 at final support) |
| Boundary propagation | "Verified jointly, not separable" / undefined | **IDENTIFIED BY CONTROLLED CONTRAST** (−19.696970 pp; the release's NaN is a construction artefact) |
| Observation support / clock | "entirely attributable to the extra 361 observations" | **DESCRIPTIVE ONLY** — horizon length and which months were observed are perfectly confounded; no contrast separates them |
| Joint separability | "not separable" | **NOT IDENTIFIED** — right conclusion, wrong reason (order-dependence, not uncomputability) |

---

## 3. MAPI — "pure re-anchoring, the strongest claim"

### 3.1 Recomputed

| Quantity | Prior claim | Recomputed | Δ |
|---|---:|---:|---:|
| B0 path n | 14 | 14 | 0 |
| Final path n | 15 | 15 | 0 |
| Reference | 1445.427612 → 1286.480347 | identical | 0 |
| B0 MRL | +1.3746% | +1.374578% | −2.2e−05 |
| Final MRL | +13.8996% | +13.899613% | +1.3e−05 |
| Paired Δ | +12.5250 pp | +12.525035 pp | +3.5e−05 |
| Calendar Δ (n=14) | +12.525035 pp | **+12.525035 pp** | **0.0** |
| Boundary component | ≈0 | 0.0 | 0 |

### 3.2 The claim survives — and it is the only one that fully does

The 2×2 is fully realisable on observed prices, which is unusual:

| Cell | Value | Realisable? |
|---|---:|---|
| B0's 14 dates, old anchor | +1.374578% | the B0 arm itself |
| B0's 14 dates, new anchor | +13.899613% | all 14 dates are in the final arm, **elementwise-identical closes** |
| Final's 15 dates, old anchor | +1.374578% | 2026-05-08 close is in the panel |
| Final's 15 dates, new anchor | +13.899613% | the final arm itself |

- Support component: **0.0 pp** in both orderings (joint argmin 2026-05-13, close 1465.296143,
  is inside the 14 shared dates, so the 15th observation cannot move the minimum).
- Anchor component: **+12.525035 pp** in both orderings.
- Interaction: **0.0**.
- Closed-form check: `1465.296143 × (1/1286.480347 − 1/1445.427612) = +12.525035 pp`. ✓

**This is a genuine, order-independent, fully-identified single-input contrast** and it is the
strongest result in the set. The prior analysis is right about the arithmetic and about it
being the cleanest case.

### 3.3 But "pure re-anchoring" is a mislabel, and the result is knife-edge fragile

**F3.3a — the anchor is not an independent input.** Across 396 events (B0 and final pooled),
`reference_price` equals the close of the last session strictly before the effective session,
with **maximum absolute deviation 0.0**. The anchor is a deterministic function of the timing
decision. So "re-anchoring" is not a mechanism distinct from "the root moved three days
earlier" — it *is* that. The paper's root/timing/reference taxonomy has two independent degrees
of freedom, not three, and giving the reference channel its own causal label is a redundancy.
(Ten events carry a stale `reference_date` string, e.g. THAI `2021-05-17`, while the *value* is
correct — a separate metadata defect.)

**F3.3b — a 14-minute-38-second margin decides the entire effect.** The root timestamp is
`2026-05-08T15:45:22+07:00` against a `16:00 Asia/Jakarta` cutoff (`historical_qc_params_v1_1.json`).
Beyond 16:00 the effective session becomes 2026-05-11 and the reference becomes the 2026-05-08
close (1445.427612, the B0 anchor) — and the reported effect becomes **exactly 0.000000 pp**.
The whole +12.53 pp is one session's +12.355% return being assigned to the post-event window
instead of the pre-event window. Neither the release nor the manuscript reports any sensitivity
to the timing cutoff.

**F3.3c — the "identical calendar intersection" design only works here by nesting.** B0's 14
dates are a strict subset of the final's 15 dates. That nesting is why the calendar contrast
equals the full-path delta exactly. It is not a general property of the design: in INTP the
same design captures only 77.8% of the delta, and in SAB it does not exist at all.

### 3.4 Grades assigned (MAPI)

| Mechanism | Prior grade | This audit |
|---|---|---|
| Root replacement | "root replaced" | **DIRECTLY OBSERVED** (2026-05-11 → 2026-05-08; disclosure → completed-acquisition context) |
| Re-anchoring | "Directly verified, isolated" / "pure re-anchoring" | **IDENTIFIED BY CONTROLLED CONTRAST** — the arithmetic grade is right; the *mechanism label* is redundant (anchor = f(timing)) and the result is knife-edge dependent on a 14m38s timestamp margin |
| Boundary propagation | "unchanged" | **DIRECTLY OBSERVED** (absent: no boundary in either arm) |
| Observation support / clock | implied inert | **NOT IDENTIFIED** — the support component is exactly 0 *because* the argmin is shared, so the design carries no information about support or clock effects. Nothing to identify. |

---

## 4. INTP — "identical-calendar n=5 isolates re-anchoring"

### 4.1 Recomputed

| Quantity | Prior claim | Recomputed | Δ |
|---|---:|---:|---:|
| B0 path n | 31 | 31 | 0 |
| Final path n | 5 | 5 | 0 |
| Reference | 4821.545410 → 4355.236328 | identical | 0 |
| B0 MRL | −10.7981% | −10.798119% | −1.9e−05 |
| Final MRL | +1.8711% | +1.871098% | −2e−06 |
| Paired Δ | +12.6692 pp | +12.669217 pp | +1.7e−05 |
| Calendar Δ (n=5) | +9.8523 pp | **+9.852322 pp** | +2.2e−05 |
| Prefix Δ (n=5) | +0.9321 pp | +0.932136 pp | +3.6e−05 |

### 4.2 The calendar contrast is not a pure re-anchoring isolation

The five "identical dates" are **the final arm's own five dates**:

```
FIN dates  : 2026-05-25 .. 2026-05-29  (all 5)
shared set : 2026-05-25 .. 2026-05-29  (all 5)  → final_support_equals_shared_set = True
B0 rows deleted by the calendar restriction: 26 of 31
```

The design restricts the B0 arm by ×6.2 while leaving the final arm untouched. Critically,
**it deletes the B0 arm's own minimum**: the B0 argmin is 2026-05-20 (close 4300.909180,
rel −10.798119%), which is **not** among the five shared dates. On the five shared dates at the
old anchor, B0's MRL is only −7.981224%.

So the calendar contrast measures the anchor change **conditional on deleting the observation
that produced the B0 result**. Decomposition:

| Step | pp |
|---|---:|
| B0 full → B0 on 5 shared dates (old anchor) = support restriction | **+2.816895** |
| B0 on 5 dates (old anchor) → final on 5 dates (new anchor) = calendar contrast | **+9.852322** |
| Total | +12.669217 |

The prior analysis calls the second line "isolating the anchor effect". It does not: it holds
dates fixed but only on the subset where the B0 arm has been defanged. Applying the new anchor
to the B0 arm's **full 31 observations** instead gives **+9.550721 pp**, not +9.852322 pp.

- Both are realisable, both isolate the anchor, they differ by **0.301601 pp** (interaction).
- **Order-dependent** ⇒ no unique allocation ⇒ **NOT IDENTIFIED**.

### 4.3 The prior audit applies inconsistent standards

The prior analysis grades:

- INTP: *"re-anchoring + window compression — **Directly verified**. 5 identical dates; calendar
  vs equal-clock contrast quantifies the split"*
- SAB: *"root replacement + re-anchoring + boundary — verified jointly, **not separable**"*

Both cases have: disjoint or near-disjoint supports, differing anchors, and an order-dependent
split of the same structural form. SAB's split is 0.285463 pp order-dependent; INTP's is
0.301601 pp order-dependent — INTP is *more* order-dependent. Yet SAB is graded "not separable"
and INTP "directly verified". That is not a defensible distinction; the correct grade for both
joint splits is **NOT IDENTIFIED**.

### 4.4 Membership is unresolved on BOTH sides

The prior analysis correctly flags the final INTP root as `UNRESOLVED`. It does not note that
the **B0 root is also `UNRESOLVED`**:

| | B0 root `V9EVT-8de720d108a3cd80045ec4e0` | Final root `E4PUB-d2a30a19c17dfd9345b9` |
|---|---|---|
| underlying_event_validity | UNRESOLVED | UNRESOLVED |
| realization_status | CONDITIONAL_CAPITAL_REDUCTION_PROPOSAL | FORMAL_CAPITAL_REDUCTION_DECISION |
| evidence_tier | — | UNRESOLVED |
| materiality_status | — | UNDETERMINED_TREASURY_CANCELLATION_ECONOMIC_EFFECT |

(Note also the id-namespace change `V9EVT` → `E4PUB`: the final root is a record introduced by
the remediation pipeline, not a re-classification of a pre-existing one.)

So the "root replacement" replaces one unresolved record with another unresolved record. What
is observed is a **different** event definition, not a **better** one. The delta therefore
cannot be attributed to improved measurement.

### 4.5 Grades assigned (INTP)

| Mechanism | Prior grade | This audit |
|---|---|---|
| Root replacement | "root replaced" | **DIRECTLY OBSERVED** (different id, different namespace, both UNRESOLVED) |
| Re-anchoring | "Directly verified" | **IDENTIFIED BY CONTROLLED CONTRAST** — but two valid answers (+9.550721 at B0 support, +9.852322 at final support), differing by 0.301601 pp |
| Boundary propagation | "no boundary component" | **DIRECTLY OBSERVED** (absent) |
| Observation support / clock | "window compression quantified" | **IDENTIFIED BY CONTROLLED CONTRAST** (+2.816895 pp at old anchor; +3.118496 pp after the anchor swap) |
| Joint separability | "directly verified" | **NOT IDENTIFIED** — order-dependent by 0.301601 pp, same structure as SAB which was graded unseparable |

---

## 5. Cross-cutting structural findings

### 5.1 F1 — the reference channel has no independent variation

`reference_price` = prior session's close in **396/396** events tested (max |Δ| = 0.0), in both
conditions. Consequence: "re-anchoring" is a deterministic consequence of the timing change.
Where the paper enumerates root / timing / reference as three channels, there are at most two
independent ones. Every audit verdict of the form "this is a pure reference effect" reduces to
"the root moved", and the anchor language adds no evidential content.

### 5.2 F2 — the BTS boundary moved because the eligibility rule changed

Documented in §1.5. The 2024-08-02 event is still `VALID` in the final registry, merely
`outcome_eligible=False`. Six cohort events have boundaries that skip registry records, so this
is normal rule operation. The defect is cached-boundary-under-superseded-rule, not
spurious-event-removal.

### 5.3 F3 — MRL's horizon dependence is a confound, not a mechanism

`min(closes/ref − 1)` is monotone non-increasing in window length **by construction**. Ranked
by length ratio:

| Case | n B0 | n fin | ratio | Δ at common horizon | Full-path Δ | share surviving |
|---|---:|---:|---:|---:|---:|---:|
| BTS | 2 | 381 | ×190.5 | 0.000000 (n=2) | −54.066993 | 0.0% |
| SAB | 33 | 394 | ×11.9 | +0.864546 (n=33) | −18.568919 | −4.7% |
| MAPI | 14 | 15 | ×1.07 | +12.525035 (n=14) | +12.525035 | 100% |
| INTP | 31 | 5 | ÷6.2 | +0.932136 (n=5) | +12.669217 | 7.4% |

Only MAPI's full-path delta is horizon-invariant. For BTS, SAB and INTP the full-path delta is
substantially an artefact of unequal window length under a running-minimum estimand, in a known
direction, before any mechanism acts. The release's own machinery says this (the manuscript even
writes "the full-path contrast mixes path length with price behavior") — and then the four case
narratives report full-path deltas as the headline.

### 5.4 F4 — degenerate counterfactuals are the norm, not the exception

For any counterfactual path `c`, `total = (final − c) + (c − B0)` is an identity. It carries
information only if `c` is a *different realisable measurement*.

| Case | CF_EQUALS_FINAL | CF_EQUALS_B0 | Information content of the split |
|---|:--:|:--:|---|
| BTS | false | **true** | "other" ≡ 0 by construction; only the boundary term is informative |
| SAB | false | false | counterfactual empty (n=0) in the release's form; NaN, not a result |
| MAPI | **true** | false | "boundary" ≡ 0 by construction; only the anchor term is informative |
| INTP | **true** | false | "boundary" ≡ 0 by construction |

Cohort-wide 16/17 boundary components are exact zeros for this reason. Any argument of the form
"the residual is machine zero, therefore the decomposition is validated" is circular.

### 5.5 F5 — timestamp-cutoff fragility is unquantified

MAPI: `15:45:22` vs a `16:00` cutoff → 14m38s margin decides +12.525035 pp vs 0.000000 pp.
INTP: final root is `DATE_ONLY`, so the +1-session shift is *forced* by the precision rule
(`effective_session` returns the next session when precision is not exact), not by evidence
about when the market learned of it.
SAB: timestamps are `SECOND`-resolution, so its 46-day root move is real; but the manuscript
reports "9 September → 25 October" — those are **effective sessions**, not root dates
(2024-09-06 → 2024-10-24). The same conflation appears in the INTP sentence
("15 April to 22 May" vs root dates 2026-04-14 → 2026-05-21).

### 5.6 F6 — "identical calendar intersection" is not a general re-anchoring design

In INTP the intersection *is* the final arm's support, so the design restricts only the B0 arm
and deletes the B0 argmin. In MAPI it works only because of strict nesting. In SAB it does not
exist. Only in MAPI does the calendar contrast equal the full-path delta — and only by luck of
nesting, not by design.

---

## 6. Manuscript consistency check

Verified against `PAKDD2027_AUDIT_20261112/manuscript_revision/main.tex` lines 204–207, 209, 220.

| Manuscript statement | Verdict |
|---|---|
| BTS "Root, timing and reference are unchanged" | **Verified** |
| BTS "(-54.07 pp) is boundary-induced" | **SUPPORTED as arithmetic; OVERSTATED as attribution** — boundary-only contrast does reproduce −54.066993 pp, but 77.9% accrues past observation 200 and the contrast is ≈ −11.96 pp at any shared horizon |
| BTS "That event ... is no longer active" | **FALSE** — `V9EVT-f3b6a0...` is in `FINAL_EVENT_REGISTRY` with `underlying_event_validity=VALID`; only `outcome_eligible=False`. The *rule* changed |
| SAB "qualifying root is later (9 September → 25 October 2024)" | **MISLABELLED** — those are effective sessions; root dates are 2024-09-06 → 2024-10-24 |
| SAB "On the 33-observation equal-clock prefix the difference is only +0.86 pp" | **ARITHMETIC CORRECT (+0.864546), interpretation unsupported** — 0 shared dates, different anchors; changes four things at once |
| MAPI "on the same 14 calendar dates MRL rises by +12.53 pp: a pure reference effect" | **ARITHMETIC EXACT (+12.525035); label redundant and fragile** — anchor = f(timing); 14m38s timestamp margin flips it to 0.000000 pp |
| INTP "On the five identical dates the change is +9.85 pp" | **ARITHMETIC CORRECT (+9.852322); not a pure re-anchoring contrast** — the five dates exclude the B0 argmin; full-support anchor effect is +9.550721 |
| INTP "root moves from 15 April to 22 May 2026" | **MISLABELLED** — effective sessions; root dates 2026-04-14 → 2026-05-21 |
| INTP "(membership unresolved)" | **Verified, but incomplete** — the B0 root is *also* UNRESOLVED, so the replacement swaps one unresolved record for another |
| "The boundary component averages −3.18 pp over the 17 pairs where it is defined, all from BTS" | **ARITHMETIC CORRECT (−3.180411)**; 16/17 are exact zeros by construction, so this is −54.0670/17, not a distribution |
| "A single re-timed or removed event can thus move an MRL by tens of points" | **Verified, n=1** |
| mean −2.6356 pp, median 0, 14 clusters | **Verified** (−2.635648, 0.0, 14) |
| prefix +0.80, calendar +1.32 | **Verified** (+0.795651 over 18 pairs; +1.316315 over 17 pairs) |
| h40/h60/h100 all zero; h20 only SAB nonzero | **Verified** (exactly 0.0; h20 +0.057636 with SAB the only nonzero pair) |

---

## 7. Where the prior analysis overclaims

1. **BTS "genuine isolated contrast, not an additive decomposition of dependent parts"** —
   the reported split *is* an additive decomposition of dependent parts (`CF_EQUALS_B0=true`;
   `other ≡ 0` algebraically). The contrast is genuine, but only via a counterfactual the prior
   audit never constructed.
2. **BTS "residual +6.9e-15 ≈ machine zero" treated as evidence** — it certifies a telescoping
   identity with zero free parameters. It is not a validity test.
3. **BTS "the boundary is the *only* operative mechanism"** — true for the boundary vs the rest
   as the release defines them, but the two arms genuinely differ in clock policy (5 stale rows
   dropped in the final arm). The contrast cannot see it because the window is 2 rows long. The
   correct statement is "unobservable here", not "inoperative".
4. **BTS "boundary propagation, directly verified"** — the *mechanism* is "a cached boundary
   under a superseded eligibility rule", and the truncating event was re-classified, not removed.
   The prior analysis half-notices this ("is no longer active after the correction") but states
   it as a fact about the record.
5. **BTS "−54.07 pp" as the case's headline quantity** — 77.9% of it exists only past
   observation 200 because MRL is a running minimum over a window 190× longer. Quoting it as the
   consequence of the boundary defect is a horizon artefact presented as an attribution.
6. **SAB "the 33-observation prefix isolates the re-anchoring contribution"** — it isolates
   nothing: zero shared dates, different anchors, different regime, different sampling of 33 of
   394 sessions.
7. **SAB "the components cannot be separated here"** — false. The boundary channel is
   −19.696970 pp under a B0-policy counterfactual; the anchor channel is +1.128051 pp; they sum
   to the total. The release's NaN is an artefact of pairing the *final* effective session with
   the *B0* boundary, which yields n=0. The right objection is order-dependence (0.285463 pp),
   not uncomputability.
8. **SAB "the remaining −19.43 pp is entirely attributable to the extra 361 observations"** —
   tautological given the estimand, and confounded: the final argmin (2025-04-08) is 5.5 months
   beyond the B0 window, so "extra observations" and "different months observed" cannot be
   separated.
9. **INTP graded "directly verified" while SAB's structurally identical split is graded "not
   separable"** — inconsistent standard; INTP's split is *more* order-dependent (0.301601 vs
   0.285463 pp).
10. **INTP calendar Δ presented as the anchor effect** — the five dates delete the B0 argmin
    (2026-05-20, −10.798119%); on full B0 support the anchor effect is +9.550721 pp.
11. **MAPI "pure re-anchoring"** — the anchor is a deterministic function of the timing decision
    (396/396 events), so the label is redundant; and the effect is decided by a 14m38s margin
    against the 16:00 cutoff (other side → 0.000000 pp), which is nowhere stress-tested.
12. **All four: full-path deltas quoted as the mechanism's magnitude** — only MAPI's is
    horizon-invariant.
13. **"The boundary component averages −3.18 pp over 17 pairs"** — 16 of 17 are exact zeros by
    construction; this is one number divided by seventeen.

---

## 8. What survives

- **MAPI +12.525035 pp**: a genuine, order-independent, fully-realised single-input contrast,
  reproduced to 6 dp, with a closed-form identity check that holds exactly. The prior analysis is
  right that this is the strongest result — provided the "reference" label is dropped in favour
  of "the effective session moved across a 16:00 cutoff".
- **BTS boundary = −54.066993 pp**: correctly isolated once you hold B0's policy fixed. The
  mechanism (cached boundary recomputed under a changed eligibility rule) is real, and the
  engineering lesson (never cache boundaries) is sound.
- **SAB boundary = −19.696970 pp**: newly computed here; the prior audit's "uncomputable" verdict
  is withdrawn.
- **All cohort-level arithmetic** the manuscript quotes: verified exactly.
- The release's own epistemic hygiene is good: `decomposition_scope` already says
  `RESIDUAL_INCLUDES_TIMING_REFERENCE_CLOCK_INTERACTIONS`, the common-support table already
  separates designs, and every counterfactual's construction is documented in code. The
  overclaims live in the case narratives and the prior audit, not in the release's data.

---

## 9. Recommended minimum corrections to the manuscript

1. BTS: replace "That event ... is no longer active" with "the boundary rule changed from
   next-event to next-outcome-eligible event; the 2024-08-02 record remains in the registry as
   `VALID` with `outcome_eligible=False`."
2. BTS: report the boundary contrast as −54.07 pp **at full path** alongside ≈ −11.96 pp at any
   shared horizon, and state that 77.9% of it accrues past observation 200 because MRL is a
   running minimum.
3. SAB and INTP: replace effective-session dates with root event dates, or label them explicitly.
4. SAB: delete "the components cannot be separated"; report boundary −19.70 pp and anchor
   +1.13 pp with the 0.29 pp order-dependence flagged.
5. INTP: report +9.55 pp (full B0 support) as the anchor effect, or label +9.85 pp explicitly as
   "conditional on the final arm's five dates"; note the B0 root is also `UNRESOLVED`.
6. MAPI: note the 16:00 timing cutoff and that the opposite side of it yields 0.00 pp; drop
   "pure reference effect" or define it as "the anchor is the prior session close, so this is the
   timing decision expressed in the level".
7. State once, in the methods, that `reference_price = prior-session close` by construction, so
   that "re-anchoring" and "timing change" are not independent channels.
8. Replace "averages −3.18 pp over 17 pairs" with "is −54.07 pp in one pair and exactly zero in
   the other 16 by construction".

---

## 10. Reproduction

```bash
PY=PAKDD2027_AUDIT_20261112/env/pakdd2027-repro/Scripts/python.exe
$PY PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/scripts/contrasts/recompute_contrasts.py
$PY PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/scripts/contrasts/adversarial_probes.py     # Q1-Q6
$PY PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/scripts/contrasts/adversarial_probes_2.py   # Q7-Q12
$PY PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/scripts/contrasts/adversarial_probes_3.py   # H1-H3
$PY PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/scripts/contrasts/adversarial_probes_4.py   # H1'-H2'
$PY PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/scripts/contrasts/adversarial_probes_5.py   # H4-H6
$PY PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/scripts/contrasts/adversarial_probes_6.py   # clean counterfactuals
$PY PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/scripts/contrasts/consolidate.py            # -> contrast_recompute.json
```

The sealed release was opened read-only. This audit wrote nothing under
`paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z`; it only ever opened release files for
reading.

### Seal-integrity note (pre-existing defect, surfaced here)

Re-running the release's own 1072-file SHA256 manifest reproduces its `SEAL_VERIFICATION.json`
verdict exactly:

```
covered_files = 1072   missing = 0   unexpected = 0   changed = ["README_REPRODUCE.md"]
status = FAIL   (verified_at_utc 2026-11-12T11:25:48Z)
```

`README_REPRODUCE.md` carries an mtime of **2026-11-03** (seal day), so it was not touched during
this session; the manifest entry and the file simply disagree. This is a **pre-existing seal-record
defect**, and it does not affect any number in this review — `README_REPRODUCE.md` is prose, not an
analysis input.

Two release files do carry a 2026-11-12 mtime: `SEAL_VERIFICATION.json` itself (the seal check run)
and `legacy_validation/source_reconciliation/outputs/H4_CONTRACT_VALIDATION.json` — the latter's
sha256 **does** match its manifest entry, and neither was written by this audit.

**Recommendation:** the release's own gate reports `status=FAIL`. Whatever else is done with this
package, that flag should be resolved (by reconciling the manifest entry for
`README_REPRODUCE.md` and re-sealing) before the release is cited as sealed and verified.

