# Phase 3 — Event-level error propagation: BTS, SAB, MAPI, INTP

Data: `event_error_propagation.csv` (4 rows × 46 columns)
Scripts: `audit_scripts/phase3_propagation_v2.py`
Sources: `MATCHED_EVENT_COMPARISON.csv`, `COMMON_SUPPORT_ANALYSIS.csv`,
`B0_RECONSTRUCTED_PATHS.parquet`, `E4_PRICE_PATH_OBSERVATIONS.parquet`,
`FINAL_EVENT_REGISTRY.csv`

All four cases are **matched pairs within the 18 source-linked underlying events**. Each
number below is recomputed from the path artifacts, not copied from the release summary.

---

## Case 1 — BTS (Thailand), final legal judgment — unanchored root, boundary removal

**Root is unchanged.** Both arms are `V9EVT-c2aab3049732943a8cb84951`, the 26 July 2024 SET
notification of the Supreme Administrative Court judgment on the Green Line Extension 1 & 2
dispute between BTSC (a BTS subsidiary) and BMA/Krung Thep Thanakom. **No root replacement,
no timing change, no reference change.**

| Field | B0 | Final | Change |
|---|---|---|---|
| Event ID | `V9EVT-c2aab3…` | `V9EVT-c2aab3…` | none |
| Effective session | 2024-07-30 | 2024-07-30 | none |
| Reference price | 4.180000 | 4.180000 | 0 |
| Path length | **2** | **381** | **+379** |
| Next-event boundary | **2024-08-02** | **2026-03-02** | +19 months |
| MRL | **+0.19139 → +1.9139%** | **−0.521531 → −52.1531%** | **−54.0670 pp** |

**Mechanism: boundary propagation, directly verified.** In B0 the path was truncated after
2 observations by a cached next-event boundary at 2024-08-02. That truncating event
(`V9EVT-f3b6a0c089b315460bfdbeb4`) is a *proposal or petition not realised* and is no longer
active after the correction, so the boundary recomputes to 2026-03-02 — the 27 Feb 2026
acquisition of Westbridge.

**Decomposition is exact and additive here** (the only case where it is):

```
total delta      = −54.0670 pp
boundary component = −54.0670 pp
residual (other)   = +6.9e-15 pp   (machine zero)
```

Because root, reference, timing and clock are all unchanged, the boundary is the *only*
operative mechanism. This is a genuine isolated contrast, not an additive decomposition of
dependent parts.

**Common support is degenerate by construction:** the shared window is 2 observations, so
the equal-clock prefix (n=2) and calendar intersection (n=2) both show a delta of **0.0000 pp**.
The entire difference lies *beyond* any support the two arms share. That is the point of the
case: a cached boundary hid 379 observations of loss.

**Scientific reading:** the B0 value of +1.91% (a *gain* at minimum) was an artefact of
truncating the series two days after the event. The corrected −52.15% is the same event
measured over its actual window. Neither is an estimate of a population quantity.

---

## Case 2 — SAB (Vietnam), tender offer — root replacement + re-anchoring + boundary

**Root replaced.** B0 used `P2A32VN-a61abfe124261467db09628b`, the 6 Sep 2024 board
resolution *approving the plan* for a public tender offer for SBB shares. Final uses
`P2A32VN-a775f9347001b3244a121e76`, the 23–24 Oct 2024 formal tender notice (SABECO notice
802/TB-BSG offering 37,814,900 SBB shares; subscription 31 Oct – 25 Dec 2024).

| Field | B0 | Final | Change |
|---|---|---|---|
| Root | resolution (plan) 2024-09-06 | formal offer notice 2024-10-24 | **replaced** |
| Effective session | 2024-09-09 | 2024-10-25 | +46 days |
| Reference price | **46.2000** | **45.5400** | −0.6600 |
| Path length | **33** | **394** | **+361** |
| Next-event boundary | **2024-10-25** | none | removed |
| MRL | −2.4675% | −21.0365% | **−18.5689 pp** |

**Mechanisms, all three operative and interdependent:**

1. *Root replacement* — a board resolution is not a realized tender; the qualifying root is
   the formal offer notice.
2. *Re-anchoring* — the reference moved from 46.20 to 45.54 because the effective session
   moved 46 days later.
3. *Boundary removal* — B0 truncated the path **on 2024-10-25, the session of the corrected
   root itself**, because the new root was (in B0's timeline) the next event. Replacing the
   root dissolves that self-truncation.

**Common support isolates the re-anchoring contribution:**

| Estimand | n | Δ |
|---|---:|---:|
| Equal valid-clock prefix | 33 | **+0.8645 pp** |
| Complete common horizon 20 | 20 | +0.8645 pp |
| Identical calendar intersection | **0** | not supported |
| Complete horizons 40/60/100 | 0 | not supported |

So on the only shared support the two arms have — the first 33 observations — the difference
is **+0.86 pp**, not −18.57 pp. The remaining −19.43 pp is *entirely* attributable to the
extra 361 observations that B0 never saw.

**Calendars do not intersect at all.** The two windows are disjoint by construction (the B0
window ends where the final window begins), so no date-matched contrast exists. This is
honest non-support, not a missing computation.

**Non-additivity:** the release reports `boundary_induced_mrl_delta = NaN` for SAB precisely
because the B0 boundary equals the new root session — restoring it would restore the
truncation that the root replacement removed. **The components cannot be separated here.**
Reporting an additive split would be an error.

---

## Case 3 — MAPI (Indonesia), control acquisition — re-anchoring, pure reference effect

**Root replaced.** B0: 11 May 2026 exchange disclosure of acquisition/mandatory tender offer.
Final: 8 May 2026, the earlier official metadata timestamp of the completed control
acquisition.

| Field | B0 | Final | Change |
|---|---|---|---|
| Root | 2026-05-11 | 2026-05-08 | **−3 days** |
| Effective session | 2026-05-11 | 2026-05-08 | −3 days |
| Reference price | **1445.427612** | **1286.480347** | **−158.947265** |
| Path length | 14 | 15 | +1 |
| Next-event boundary | none | none | none |
| MRL | +1.3746% | +13.8996% | **+12.5250 pp** |

**Mechanism: pure re-anchoring.** Boundary unchanged; no boundary component
(−5.6e-15 ≈ 0). The earlier anchor (1286.48 vs 1445.43, a 11.0% lower base) mechanically
lifts every reference-relative return.

**Common support is complete and fully identified:**

| Estimand | n | Δ |
|---|---:|---:|
| Identical calendar intersection | **14** | **+12.5250 pp** |
| Equal valid-clock prefix | 14 | +12.5250 pp |
| Complete horizons 20+ | — | not supported (path is 15 obs) |

My independent recomputation on the 14 shared dates gives **+12.525035 pp**, matching the
release to 6 decimal places. On identical dates with their own anchors, the entire difference
is present: **this is a real measurement difference caused solely by the anchor**, not by
path length.

Note the release flags `reference_only_delta_on_final_path = NOT_APPLICABLE` for MAPI,
because the old reference is not a valid pre-final-event anchor. **The correct comparison is
the calendar one above**, which the audit confirms.

---

## Case 4 — INTP (Indonesia), treasury-share capital reduction — root replacement, membership unresolved

**Root replaced.** B0: 14 Apr 2026 "Share Withdrawal Plan … through Capital Reduction" (a
*plan*). Final: 21 May 2026 Indocement EGMS shareholder authorization to cancel ~84.5m
treasury shares.

| Field | B0 | Final | Change |
|---|---|---|---|
| Root | 2026-04-14 (plan) | 2026-05-21 (authorization) | **+37 days** |
| Effective session | 2026-04-15 | 2026-05-22 | +37 days |
| Reference price | **4821.545410** | **4355.236328** | **−466.309082** |
| Path length | **31** | **5** | **−26** |
| Next-event boundary | none | none | none |
| MRL | −10.7981% | +1.8711% | **+12.6692 pp** |

**Mechanism: root replacement compressing the window.** No boundary component (−9.4e-15 ≈ 0).
Moving the root 37 days later while the panel ends 2026-06-01 leaves only 5 observations
instead of 31, and changes the anchor by −9.7%.

**Two distinct contrasts, both verified:**

| Estimand | n | Δ |
|---|---:|---:|
| Identical calendar intersection | 5 | **+9.8523 pp** |
| Equal valid-clock prefix | 5 | +0.9321 pp |
| Complete horizons 20+ | — | not supported |

**These two differ and the manuscript cites +9.85 pp**, which is the *calendar* contrast —
and the text says "on five identical dates", which is correct. The full-path paired delta is
+12.6692 pp. The distinction is: the calendar contrast holds each arm on the same five dates
with its own anchor (isolating the anchor effect); the equal-clock prefix compares the first
5 observations of each arm, which re-aligns different dates and shrinks the difference to
+0.93 pp.

**Membership is unresolved.** The registry carries
`underlying_event_validity = UNRESOLVED`, `materiality_status =
UNDETERMINED_TREASURY_CANCELLATION_ECONOMIC_EFFECT`. The source confirms shareholder
authorization but not completed implementation, and the regime's economic effect on the
listed shares is undetermined. This case is retained under the comparability policy, **not**
source-confirmed.

---

## Cross-case synthesis

| Case | Root replaced | Re-anchored | Boundary moved | Support change | Δ pp (full path) | Δ pp (best common support) |
|---|:--:|:--:|:--:|---|---:|---:|
| BTS | no | no | **yes** | 2 → 381 | **−54.07** | 0.00 (n=2) |
| SAB | **yes** | **yes** | **yes** | 33 → 394 | **−18.57** | +0.86 (n=33) |
| MAPI | **yes** | **yes** | no | 14 → 15 | **+12.53** | +12.53 (n=14) |
| INTP | **yes** | **yes** | no | 31 → 5 | **+12.67** | +9.85 (n=5) |

### Mechanism attribution — what is verified, what is not

| Mechanism | Evidence grade | Basis |
|---|---|---|
| BTS boundary propagation | **Directly verified, isolated** | all other inputs identical; residual = 7e-15 |
| MAPI re-anchoring | **Directly verified, isolated** | 14 identical dates, own anchors, delta fully preserved |
| INTP re-anchoring + window compression | **Directly verified** | 5 identical dates; calendar vs equal-clock contrast quantifies the split |
| SAB root replacement + re-anchoring + boundary | **Verified jointly, not separable** | boundary counterfactual undefined; calendars disjoint |
| Additive decomposition across mechanisms | **NOT CLAIMED** | components are dependent by construction |

The release's own `decomposition_scope` field already states this:
`FINAL_TIMING_REFERENCE_CLOCK_CA_FIXED; MATCHED_B0_BOUNDARY_RESTORED; RESIDUAL_INCLUDES_TIMING_REFERENCE_CLOCK_INTERACTIONS`.

### The scientific point

Three of four changed paths stem from choosing a *qualifying* root rather than the first
document in a cluster, and one stems from a **cached** boundary. A single removed event moved
another event's MRL by 54 pp by un-truncating 379 observations. The mean paired effect is
−2.64 pp and the median is 0 — the mean is small precisely because the case distribution is
bimodal: 14 paths are untouched and 4 move by 10–54 pp.

That is why the paper's claim is about *mechanisms and controllability*, not about a typical
effect size, and why the audit endorses it.
