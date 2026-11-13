# Table and figure reconciliation

Every table and figure in the revised manuscript, checked against the numerical data actually
used to generate it — not against visual similarity.

## Scope

The manuscript contains 3 tables and 2 figures. All were regenerated or recomputed from sealed
release inputs; none was carried forward on trust.

---

## Tables

### Table 1 — `tab:failures` (failure mechanisms)

| Check | Result |
|---|---|
| Denominators stated per row | yes — each row names its own population |
| Counts reproducible from release | **yes** (`QC_FAILURE_MODE_EVIDENCE.csv`) |
| Counts additive across rows | **no, and the caption does not imply they are** |
| Every count is a verified counterexample, not a rate | yes — stated in the text |

No change required. The audit verified that the caption's caution ("counts must not be added")
matches how the rows are actually constructed.

### Table 2 — `tab:cohort` (full-cohort contrast)

This is the table the revision touched indirectly, so it was checked value by value.

| Row | B0 | Final | Recomputed | Status |
|---|---|---|---|---|
| Events/securities/repeat | 57/33/12 | 34/27/4 | 57/33/12 and 34/27/4 | **PASS** |
| Valid references | 51/57 | 34/34 | 51/57 and 34/34 | **PASS** |
| Median MRL | −14.7436 | −16.9953 | −14.7436 and −16.9953 | **PASS** |
| IQR | [−30.76, −1.60] | [−25.15, −2.71] | matches to 2 dp | **PASS** |
| Recovery@20 | 89.0526 | 94.1176 | 89.0526 and 94.1176 | **PASS** |
| Recovery@40 | 89.0526 | 97.0588 | matches | **PASS** |
| Recovery@60 | 91.7895 | 97.0588 | matches | **PASS** |
| Recovery@100 | 91.7895 | NI | B0 identified; final bounded [97.06, 100] | **PASS** |
| RMST100 (obs.) | 12.6954 | NI | B0 identified; final bounded [5.68, 6.85] | **PASS** |
| RMST20 (secondary) | 5.1418 | 4.2941 | matches | **PASS** |
| Relapse | 11/48 | 7/31 | matches | **PASS** |
| Censored: next/admin. | 3/1 | 0/1 | matches | **PASS** |

**NI is used correctly.** `NI` appears only where the estimand is genuinely not identified,
and the bounds are given in the text. No `NI` cell carries a fabricated number.

**Episode column deliberately not added.** A fourth column would overflow the minipage
(measured: 50.3 pt overfull). The episode figures are therefore stated as one sentence in the
Results text instead, with all values traced to
`reproduced_outputs/episode_vs_event_stats.csv`.

### Table 3 — `tab:common` (paired differences by estimand)

| Estimand | Pairs | Mean | Median | Recomputed |
|---|---:|---:|---:|---|
| Complete h=20 | 15 | +0.06 | 0 | **PASS** |
| Complete h=40 | 12 | 0 | 0 | **PASS** |
| Complete h=60 | 12 | 0 | 0 | **PASS** |
| Complete h=100 | 10 | 0 | 0 | **PASS** |
| Equal clock | 18 | +0.80 | 0 | **PASS** |
| Identical dates | 17 | +1.32 | 0 | **PASS** |
| Full path | 18 | −2.64 | 0 | **PASS** |

The support counts (15/12/12/10/18/17/18) were each recomputed from
`COMMON_SUPPORT_ANALYSIS.csv` `supported` flags. The declining support with horizon is the
substantive point of the table and it is real, not an artifact.

---

## Figures

### Figure 1 — `fig:matched` (paired MRL change, 18 pairs)

| Check | Result |
|---|---|
| Source data | `figures/figure4_matched_impact_data.csv` (18 SOURCE_LINKED rows) + `COMMON_SUPPORT_ANALYSIS.csv` |
| Panel (a) values = full-path deltas | **PASS** — matches `paired_mrl_delta` |
| Panel (b) values = identical-calendar deltas | **PASS** — matches `paired_common_mrl_delta` where supported |
| "no common dates" annotation | correct for the one unsupported pair |
| Colour coding | orange = root replaced (4 pairs), blue square = boundary only (BTS), blue circle = unchanged |
| Axis label | "Final − B0 MRL (pp)" — units stated |
| Significance claim | **none** — caption says so explicitly |
| Rendered at width | `\textwidth`, unmodified from the released figure |

**Legibility check performed.** The figure was rendered to PNG and inspected. Event labels on
the y-axis are small but present; at an intermediate test width (0.60 `\textwidth`) they became
illegible, so the figure was **not** shrunk. Space was recovered from prose instead.

**Known limitation.** With 18 rows the y-labels are dense. This is a property of the released
figure, not of the audit; changing the figure's design was out of scope (it is a
data-faithful re-render of the release's own plotting script).

### Figure 2 — `fig:km` (Kaplan–Meier cumulative recovery)

| Check | Result |
|---|---|
| Source data | `outputs/FINAL_KM_CURVES.csv` |
| B0 curve reaches 1.0 (recovery) | **PASS** — last duration 233 is a recovery |
| Final curve stops at duration 60 | **PASS** — administratively censored, Ŝ(60)=0.0294 |
| Shaded "not identified" region | correct — beyond the final cohort's last duration |
| Censoring ticks plotted | yes |
| Axis | "Valid-observation clock" — the event clock, not calendar days |
| Fabricated continuation beyond 60 | **none** — the curve is not drawn there |

This figure is the visual counterpart of the `NI` cells in Table 2. Verified consistent: the
shaded region begins exactly at *t* = 60 and the annotation states Ŝ(60) = 0.0294.

---

## Cross-document consistency

| Statement | Where it appears | Consistent? |
|---|---|---|
| 34 events / 27 securities | Abstract, Data, Table 2, Discussion, Limitations | **yes** |
| Median MRL −16.9953% | Abstract (−17.00), Data, Table 2, Discussion | **yes** (rounding only) |
| 18 pairs / 14 securities | Abstract, Methods, Results, Table 3 | **yes** |
| −2.64 pp mean paired difference | Abstract, Results, Table 3 | **yes** |
| Recovery@100 not identified | Abstract, Table 2, Results, Limitations | **yes** |
| 34 events vs 33 episodes | Results, Limitations | **yes** (added by CH-04) |
| 53 vs 66 packets | Data footnote, Limitations | **yes** (corrected by CH-02) |
| Two strict outcomes | Data, Limitations | **yes** |

Rounding differences (`−17.00` vs `−16.9953`, `−2.64` vs `−2.6356`) are documented separately
from substantive differences. **No substantive inconsistency remains.**

---

## Build verification

| Check | Result |
|---|---|
| Pages | 12 (matches `README_COMPILE.md` expectation) |
| LaTeX errors | 0 |
| Undefined citations | 0 |
| Undefined `\ref` | 0 (11 refs, 12 labels; `sec:design` is labelled but not referenced) |
| Overfull boxes | 0 |
| Citations | 25 used / 25 in bibliography; none undeclared, none uncited |
| Brace balance | 0 |
| Environments balanced | itemize 1/1, table 3/3, figure 2/2, tabularx 1/1, equation 3/3, minipage 2/2 |
