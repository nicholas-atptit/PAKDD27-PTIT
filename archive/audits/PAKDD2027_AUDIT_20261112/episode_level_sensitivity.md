# Episode-level sensitivity — the 34 events vs. 33 price-path episodes

Phase 2 / F-02, authorised as **APPROVED WITH ADDITIONAL TESTING**.
Primary analysis remains **34 events**. This document is a sensitivity analysis and does
**not** replace the prespecified primary unit.

Script: `audit_scripts/episode_sensitivity.py`, `audit_scripts/bootstrap_verbatim.py`
Data: `reproduced_outputs/episode_vs_event_stats.csv`, `_deltas.csv`
Log: `logs/f02_episode_sensitivity_full.json`

---

## 1. Why there are 33 episodes

Two cohort events share one `analysis_episode_id` (`SEC-4b2f559ab8f407c2d5d0eba5|2025-08-22`):

| Event | Packet | `source_event_key` | Headline |
|---|---|---|---|
| `V9EVT-5928ab7bdb9fd4c1aa8cfada` | HA-0044 | `TPIPL_CASE_1_2560` | Supreme Court Judgment, Civil Case Sor Wor. 1/2560 (Red 6/2562) |
| `V9EVT-770f8f78b970ccbd1b6f6fb6` | HA-0190 | `TPIPL_CASES_4_AND_6_2559` | Supreme Court Judgments, Civil Cases Sor Wor. 4/2559 (Red 7/2562) and 6/2559 |

**They are two distinct legal events** — different case numbers, different
`underlying_event_id`, different packets. Both are correctly retained.

**Their price paths are not merely similar but bitwise identical** (verified):

```
n1 = 82, n2 = 82
same calendar dates (all)  : True
same closes (all)          : True      max |close diff| = 0.0
same reference (all)       : True      0.786757
same validity classes (all): True
window 2025-08-25 .. 2025-12-22
```

A scan of all 34 engine events found **exactly one** identical-path group — this one. Both
rows also share `effective_session`, `reference_date`, `boundary` (2025-12-23),
`t_bottom = 64`, `rec_obs = 13` and `mrl_full = −0.195122`.

The duplication is a *consequence of simultaneity*, not a coding error: two judgments on one
date for one issuer produce the same post-event window. The pipeline groups them into one
episode precisely because it recognises that.

---

## 2. Estimator validation

Before applying any estimator to the deduplicated unit, it was validated against the sealed
release on the 34-event cohort:

| Horizon | Published | Recomputed | Risk set | Identified |
|---|---|---|---|---|
| 20 | 0.9411764705882352 | 0.9411764705882353 | 2 == 2 | True == True |
| 40 | 0.9705882352941176 | 0.9705882352941176 | 1 == 1 | True == True |
| 60 | 0.9705882352941176 | 0.9705882352941176 | 1 == 1 | True == True |
| 100 | nan | None | 0 == 0 | False == False |

**Estimator validated: True.** All episode-level figures below are produced by an estimator
that exactly reproduces the release.

---

## 3. Complete statistic set

| Statistic | 34 events (primary) | 33 episodes (sensitivity) | Δ |
|---|---:|---:|---:|
| N | 34 | 33 | −1 |
| Securities | 27 | 27 | 0 |
| Analysis episodes | 33 | 33 | 0 |
| Recurrent securities | 4 | 4 | 0 |
| **Median MRL** | **−16.9953%** | **−16.3866%** | **+0.6087 pp** |
| Mean MRL | −16.5791% | −16.4902% | +0.0889 pp |
| Q25 | −25.1504% | −25.3623% | −0.2119 pp |
| Q75 | −2.7148% | −2.4096% | +0.3052 pp |
| Min / Max | −56.2116% / +13.8996% | −56.2116% / +13.8996% | 0 |
| Path observations total | 9,205 | 9,123 | −82 |
| Path observations median | 345 | 347 | +2 |
| Recovered | 33 | 32 | −1 |
| Censored (administrative) | 1 | 1 | 0 |
| Relapse n / den | 7 / 31 | 6 / 30 | −1 / −1 |
| KM t_max | 60 | 60 | 0 |
| KM S(t_max) | 0.029412 | 0.030303 | +0.000891 |
| KM n at risk at t_max | 1 | 1 | 0 |
| Survival reaches zero | no | no | — |
| **Recovery@20** | **94.1176%** | **93.9394%** | −0.1782 pp |
| Recovery@40 | 97.0588% | 96.9697% | −0.0891 pp |
| Recovery@60 | 97.0588% | 96.9697% | −0.0891 pp |
| **Recovery@100** | not identified | not identified | — |
| Risk set @20/40/60/100 | 2 / 1 / 1 / 0 | 2 / 1 / 1 / 0 | 0 |
| RMST@20 | 3.8235 | 3.5606 | −0.2629 |
| RMST@40 | 4.6029 | 4.3636 | −0.2393 |
| RMST@60 | 5.1912 | 4.9697 | −0.2215 |
| RMST@100 | not identified | not identified | — |

**The reported median change −16.9953% → −16.3866% is independently verified.** Every other
affected statistic is quantified above; the manuscript cannot revise only the median.

---

## 4. Dependence and inference

### Does the bootstrap keep the two TPIPL rows together?

**Yes.** The release resamples by `security_id` (`final_analysis.py:146-148`,
`groups = dict(tuple(o.groupby('security_id')))`). Both TPIPL rows carry
`SEC-4b2f559ab8f407c2d5d0eba5`, so they are **always drawn together**.

Consequence: the published uncertainty statement does **not** violate an independence
assumption by treating the two rows as independent. **No dependency-adjusted estimator is
warranted for the interval claims.** The defect is purely descriptive — one trading path
enters every point statistic twice.

### Bootstrap results

| | Nonidentified draws @h=100 | MRL median 95% CI |
|---|---:|---|
| 34 events | 1,305 / 2,000 | — |
| 33 episodes | (same cluster structure) | — |

The published 1,305 was verified by **verbatim replication** of the release's own loop
(`audit_scripts/bootstrap_verbatim.py`): identified 695 / nonidentified 1,305, exact match.
An independent reimplementation gave 1,267; that figure was my artefact and is recorded as
superseded.

Because both TPIPL rows are in one cluster, dropping one does not change the number of
clusters (27), does not change the resampling scheme, and does not alter the nonidentification
count — which is why the episode-level and event-level inference agree. **The bootstrap
supports the manuscript's claims as written.**

### Point-estimate weighting

The mean paired delta over the 18 source-linked pairs is **unaffected** — neither TPIPL event
is in that set (verified in Phase 1). Only the full-cohort descriptive statistics move.

---

## 5. Recommendation

1. **Keep 34 events as the primary analysis.** It is the prespecified unit, it preserves both
   legal events, and revising it would cascade through every count in the paper.
2. **Report the 33-episode sensitivity** alongside, with the table above or its median/mean
   rows.
3. **State the mechanism plainly** in the paper: two Supreme Court judgments on one date for
   one issuer share a price path; the second is not independent market information.
4. **Do not describe the two TPIPL rows as independent observations.** This is the essential
   scientific correction.
5. **Do not exclude either event** and **do not merge them permanently** — that would discard
   the fact that two distinct judgments occurred.
6. Note that the cluster bootstrap already respects the dependence, so intervals need no
   adjustment.

---

## 6. What remains unresolved

- Whether two same-day judgments *should* share one episode is a modelling convention. The
  pipeline's choice is defensible and is documented in the release.
- Whether the 0.61 pp median shift is material to any conclusion. It is not material to any
  claim in the manuscript, all of which are either qualitative or far larger in magnitude
  (the four case deltas are −54.07, −18.57, +12.53, +9.85 pp).
- Author decision required: whether the sensitivity table goes in the main text or the
  appendix. This is a presentation choice, not an integrity issue.
