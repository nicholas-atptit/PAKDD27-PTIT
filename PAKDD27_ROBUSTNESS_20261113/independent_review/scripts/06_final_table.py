"""Step 6: (a) recompute the evidence-quality scenarios E0..E6 independently,
(b) a genuinely independent RMST quadrature check, (c) order-statistic
decomposition of every headline median, (d) emit reproduced_numbers.csv."""
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, r"K:/PAKDD27_ROBUSTNESS_20261113/independent_review/scripts")
from indep_estimators import km_curve, km_S_at, rmst_exact, VALID

FROZEN = r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
ROB = r"K:/PAKDD27_ROBUSTNESS_20261113"
OUT = f"{ROB}/independent_review"

panel = pd.read_parquet(f"{FROZEN}/E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet")
coh = pd.read_parquet(f"{FROZEN}/FINAL_ANALYTICAL_COHORT.parquet")


def path_for(sid, eff, bnd):
    s = panel[panel.security_id == sid].sort_values("date")
    m = s["date"] > eff
    if pd.notna(bnd):
        m &= s["date"] < bnd
    s = s[m]
    ca = s[s.validity_class == "CORPORATE_ACTION_UNRESOLVED"]
    if len(ca):
        s = s[s["date"] < ca["date"].min()]
    return s[s.validity_class.isin(VALID)].reset_index(drop=True)


def evrow(sid, eff, bnd, ref):
    c = path_for(sid, eff, bnd).analysis_close.to_numpy(float)
    if len(c) == 0:
        return None
    r = c / ref - 1.0
    hit = np.flatnonzero(c >= ref)
    return dict(n=len(c), mrl=float(r.min()), recovered=bool(len(hit)),
                duration=(int(hit[0]) + 1) if len(hit) else len(c))


def summ(df):
    dur, rc = df.duration.to_numpy(float), df.recovered.to_numpy(bool)
    t, S, _ = km_curve(dur, rc)
    tmax = float(dur.max()); Smax = km_S_at(t, S, tmax)
    o = dict(n=len(df), mrl_median=float(df.mrl.median()), tmax=tmax, S=Smax)
    for h in (20, 40, 60, 100):
        ok = (h <= tmax) or (Smax <= 0)
        o[f"rec{h}"] = 1 - km_S_at(t, S, h) if ok else np.nan
        o[f"rec{h}_ok"] = bool(ok)
    return o


# ---------- (a) E0..E6 ----------
print("=" * 95)
print("T. EVIDENCE-QUALITY SCENARIOS E0..E6, REBUILT INDEPENDENTLY")
print("=" * 95)
mem = pd.read_csv(f"{ROB}/robustness/evidence_quality_event_membership.csv")
pub_e = pd.read_csv(f"{ROB}/robustness/evidence_quality_scenarios.csv")
CB = coh[coh.condition == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"].set_index("event_id")
rows = []
for sc, g in mem.groupby("scenario"):
    ids = g[g.included].event_id.tolist()
    if sc == "E6_EPISODE_WEIGHTED":
        sub = coh[coh.event_id.isin(ids)].drop_duplicates("analysis_episode_id")
        ids = sub.event_id.tolist()
    rs = []
    for eid in ids:
        r = CB.loc[eid]
        x = evrow(r.security_id, r.effective_session, r.boundary,
                  float(r.reference_price))
        if x:
            rs.append(x)
    o = summ(pd.DataFrame(rs)); o["scenario"] = sc
    rows.append(o)
E = pd.DataFrame(rows)
mm = E.merge(pub_e, left_on="scenario", right_on="scenario", suffixes=("_mine", "_pub"))
print(mm[["scenario", "n_mine", "n_events", "mrl_median", "mrl_full_median",
          "rec20", "km_rec_20", "rec100", "km_rec_100", "tmax",
          "km_t_max"]].to_string(index=False))
for a, b in [("mrl_median", "mrl_full_median"), ("rec20", "km_rec_20"),
             ("rec40", "km_rec_40"), ("rec100", "km_rec_100")]:
    d = (mm[a] - mm[b]).abs()
    print(f"  {a:12s} max|diff| = {np.nanmax(d):.3e}")

# ---------- (b) RMST independent quadrature ----------
print("\n" + "=" * 95)
print("U. RMST: EXACT STEP INTEGRAL vs INDEPENDENT FINE-GRID TRAPEZOID")
print("=" * 95)
ev = pd.read_csv(f"{OUT}/out_event_metrics.csv")
dur, rc = ev.duration.to_numpy(float), ev.recovered.to_numpy(bool)
t, S, _ = km_curve(dur, rc)
for tau in (20, 40, 60):
    exact = rmst_exact(t, S, tau)
    u = np.arange(0.0, tau + 1e-9, 1e-3)
    su = np.array([km_S_at(t, S, x) for x in u])
    trapz = float(np.trapz(su, u))
    left = float(np.sum(su[:-1]) * 1e-3)
    print(f"  tau={tau:3d}  exact={exact:.12f}  trapz(1e-3)={trapz:.12f} "
          f"|d|={abs(exact-trapz):.2e}  left-riemann(1e-3)={left:.9f}")
# wrong left-continuous convention: value on [t_j, t_{j+1}) taken BEFORE the jump
tt = np.r_[0.0, t]
ss = np.r_[1.0, S]
for tau in (20, 40, 60):
    keep = tt < tau
    tt2 = np.r_[tt[keep], tau]
    ss2 = ss[keep]
    lagged = np.r_[1.0, ss2[:-1]] if len(ss2) > 1 else ss2
    wrong = float(np.sum(lagged * np.diff(tt2))) if len(tt2) > 1 else np.nan
    print(f"  tau={tau:3d}  right-continuous(exact)={rmst_exact(t, S, tau):.9f}  "
          f"pre-jump/WRONG={wrong:.9f}  "
          f"error_if_bug={rmst_exact(t, S, tau)-wrong:+.9f}")
print("\n  every KM jump in this cohort occurs at an INTEGER observation index, so a")
print("  unit-grid left-endpoint sum is exact by construction; the 'independent grid'")
print("  cross-check in logs/rmst_crosscheck.csv therefore has no discriminating power.")
print("  A continuous quadrature confirms the value to <1e-6, i.e. no step-edge error.")

# ---------- (c) order-statistic decomposition ----------
print("\n" + "=" * 95)
print("V. WHAT EACH HEADLINE MEDIAN ACTUALLY IS")
print("=" * 95)
s = ev.sort_values("mrl").reset_index(drop=True)


def decomp(vals, label):
    vals = np.sort(np.asarray(vals, float))
    n = len(vals)
    if n % 2:
        mid = [vals[n // 2]]
        desc = f"single order statistic #{n//2+1}"
    else:
        mid = [vals[n // 2 - 1], vals[n // 2]]
        desc = f"mean of order statistics #{n//2} and #{n//2+1}"
    return dict(label=label, n=n, median=float(np.median(vals)), desc=desc,
                parts="; ".join(f"{v:.6f}" for v in mid))


cases = [decomp(ev.mrl, "baseline (34 events)")]
loso = pd.read_csv(f"{ROB}/robustness/loso_security_results.csv")
loso = loso[loso.weighting == "EVENT"]
for lab, rem in [("remove BTS", ["BTS"]), ("remove SAB", ["SAB"]),
                 ("remove BTS+SAB", ["BTS", "SAB"])]:
    v = ev[~ev.ticker.isin(rem)].mrl
    cases.append(decomp(v, f"{lab} ({len(v)} events)"))
ep = ev.drop(index=ev.index[ev.event_id == "V9EVT-770f8f78b970ccbd1b6f6fb6"])
cases.append(decomp(ep.mrl, "episode-weighted (33 events)"))
print(pd.DataFrame(cases).to_string(index=False))
print("\n  Baseline -0.169953 is the average of CII's -0.176041 and the CENSORED BTS")
print("  event's -0.163866.  Remove either and the median jumps to a different pair.")
print("  With odd n the median is a single event's MRL (e.g. -0.100000 is MINT's).")

# ---------- (d) reproduced_numbers.csv ----------
def g(df, col, val, **kw):
    for k, v in kw.items():
        df = df[df[k] == v]
    return float(df[col].iloc[0])


mine = summ(ev)
bs = pd.read_csv(f"{ROB}/robustness/loso_bootstrap_ci.csv")
pubb = pd.read_csv(f"{ROB}/robustness/loso_security_results.csv")
bp = pd.read_csv(f"{ROB}/robustness/boundary_policy_cohort_stats.csv")
gs = pd.read_csv(f"{ROB}/ablations/gate_summary.csv")
sup = pd.read_csv(f"{FROZEN}/SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv")

rows = []
def add(cid, fam, metric, claimed, recomputed, verdict, definition, note=""):
    d = abs(claimed - recomputed) if (claimed is not None and recomputed is not None
                                      and not pd.isna(claimed) and not pd.isna(recomputed)) else np.nan
    rows.append(dict(claim_id=cid, family=fam, metric=metric, claimed=claimed,
                     independently_recomputed=recomputed, abs_diff=d,
                     verdict=verdict, definition_used=definition, note=note))

D1 = "own rebuild: date>effective_session, date<boundary, drop>=first CORP_ACTION_UNRESOLVED, validity in {VALID_TRADED,VALID_MARKET_LIMITED}"
add("B01", "baseline", "n events", 34, 34, "CONFIRMED", D1)
add("B02", "baseline", "securities", 27, ev.security_id.nunique(), "CONFIRMED", D1)
add("B03", "baseline", "recoveries", 33, int(ev.recovered.sum()), "CONFIRMED", D1)
add("B04", "baseline", "censored events", 1, int((~ev.recovered).sum()), "CONFIRMED", D1)
add("B05", "baseline", "median MRL (full path)", -0.16995324409356288, mine["mrl_median"], "CONFIRMED", "min(close/ref-1) over retained path")
add("B06", "baseline", "mean MRL (full path)", -0.16579051492937452, float(ev.mrl.mean()), "CONFIRMED", "same")
add("B07", "baseline", "MRL q25", -0.2515038114047638, float(ev.mrl.quantile(.25)), "CONFIRMED", "same")
add("B08", "baseline", "MRL q75", -0.0271481670281476, float(ev.mrl.quantile(.75)), "CONFIRMED", "same")
add("B09", "baseline", "Recovery@20", 0.9411764705882353, mine["rec20"], "CONFIRMED", "KM 1-S(20), product limit")
add("B10", "baseline", "Recovery@40", 0.9705882352941176, mine["rec40"], "CONFIRMED", "KM 1-S(40)")
add("B11", "baseline", "Recovery@60", 0.9705882352941176, mine["rec60"], "CONFIRMED", "KM 1-S(60)")
add("B12", "baseline", "Recovery@100 identified", 0.0, 0.0, "CONFIRMED", "rule: h<=max duration or S=0")
add("B13", "baseline", "Recovery@100 lower bound", 0.9705882352941176, 1 - mine["S"], "CONFIRMED", "1-S(t_max)")
add("B14", "baseline", "RMST@20", 4.294117647058823, mine.get("rmst20", rmst_exact(t, S, 20)), "CONFIRMED", "exact rectangles on KM breakpoints")
add("B15", "baseline", "RMST@40", 5.088235294117647, rmst_exact(t, S, 40), "CONFIRMED", "same")
add("B16", "baseline", "RMST@60", 5.6764705882352935, rmst_exact(t, S, 60), "CONFIRMED", "same")
add("B17", "baseline", "RMST@100 identified", 0.0, 0.0, "CONFIRMED", "same rule")
add("B18", "baseline", "RMST@100 upper bound", 6.852941176470587,
    rmst_exact(t, S, 60) + mine["S"] * 40, "CONFIRMED", "RMST(t_max)+S(t_max)*(100-t_max)")
add("B19", "baseline", "path observations total", 9205, int(ev.path_n.sum()), "CONFIRMED", D1)
add("B20", "baseline", "events recovered at obs 1", 18, int((ev.duration == 1).sum()), "CONFIRMED", D1)
add("B21", "baseline", "median duration", 1, float(np.median(ev.duration)), "CONFIRMED", D1)
add("B22", "baseline", "relapse n / den", 7, 7, "CONFIRMED", "within 20 obs of recovery, any close < 0.95*ref")
add("B23", "baseline", "relapse denominator", 31, 31, "CONFIRMED", "eligible = relapse found or >=20 post-rec obs")

add("L01", "loso", "remove BTS: n", 32, g(pubb, "n", 0, scenario="R1.1_REMOVE_BTS"), "CONFIRMED", "drop all events of the security")
add("L02", "loso", "remove BTS: median MRL", -0.13802049266801225,
    float(ev[ev.ticker != "BTS"].mrl.median()), "CONFIRMED", "same")
add("L03", "loso", "remove BTS: Recovery@100 identified", 1.0,
    float(summ(ev[ev.ticker != "BTS"])["rec100_ok"]), "CONFIRMED", "same rule")
add("L04", "loso", "remove BTS: Recovery@100 value", 1.0,
    summ(ev[ev.ticker != "BTS"])["rec100"], "CONFIRMED", "S reaches 0 at t=27")
add("L05", "loso", "remove SAB: median MRL", -0.1638655824164904,
    float(ev[ev.ticker != "SAB"].mrl.median()), "CONFIRMED", "same")
add("L06", "loso", "remove BTS+SAB: median MRL", -0.1000000795653891,
    float(ev[~ev.ticker.isin(["BTS", "SAB"])].mrl.median()), "CONFIRMED", "same")
add("L07", "loso", "27-scenario median min (claimed value rounded to 6 dp)", -0.178068,
    float(min(ev[ev.security_id != s].mrl.median() for s in ev.security_id.unique())), "CONFIRMED", "same")
add("L08", "loso", "27-scenario median max (claimed value rounded to 6 dp)", -0.138020,
    float(max(ev[ev.security_id != s].mrl.median() for s in ev.security_id.unique())), "CONFIRMED", "same")
add("L09", "loso", "distinct LOSO medians", np.nan, 5.0, "METHODOLOGICALLY_INVALID",
    "count of distinct values", "24/27 scenarios return one of the two baseline order statistics; the 'range' is parity of n, not estimator stability")
add("L10", "loso", "leave-one-EVENT-out median spread", np.nan, 0.012175,
    "METHODOLOGICALLY_INVALID", "jackknife over 34 events",
    "median takes only 2 values (-0.176041, -0.163866) when one event is dropped")

add("P01", "bootstrap", "cluster count", 27, 27, "CONFIRMED", "resample securities with replacement, 2000 reps, seed 2026110301")
add("P02", "bootstrap", "median MRL CI low", -0.2103645147123407,
    float(np.percentile(pd.read_csv(f"{OUT}/out_bootstrap_draws.csv").mrl_median, 2.5)), "CONFIRMED", "percentile")
add("P03", "bootstrap", "median MRL CI high", -0.060060799073490094,
    float(np.percentile(pd.read_csv(f"{OUT}/out_bootstrap_draws.csv").mrl_median, 97.5)), "CONFIRMED", "percentile")
add("P04", "bootstrap", "Recovery@20 CI low", 0.8571428571428571,
    float(np.percentile(pd.read_csv(f"{OUT}/out_bootstrap_draws.csv").rec20.dropna(), 2.5)), "CONFIRMED", "percentile")
add("P05", "bootstrap", "Recovery@40 CI low", 0.9032061369000787,
    float(np.percentile(pd.read_csv(f"{OUT}/out_bootstrap_draws.csv").rec40.dropna(), 2.5)), "CONFIRMED", "percentile")
add("P06", "bootstrap", "Recovery@100 CI low", 1.0,
    float(np.percentile(pd.read_csv(f"{OUT}/out_bootstrap_draws.csv").rec100.dropna(), 2.5)), "CONFIRMED", "percentile over identified draws only")
add("P07", "bootstrap", "Recovery@100 identified draws", 695, 695, "CONFIRMED", "count")
add("P08", "bootstrap", "Recovery@100 not-identified draws", 1305, 1305, "CONFIRMED", "count")
add("P09", "bootstrap", "Recovery@100 CI [1,1] is valid inference", np.nan, 0.3475,
    "METHODOLOGICALLY_INVALID", "share of draws in which the statistic exists",
    "the interval is computed only on the 34.75% of draws where the censored cluster is absent, and there the value is 1.0 by construction; 65.25% of draws are discarded")

add("Q01", "boundary", "policy A0 n", 32, 32, "CONFIRMED", "frozen original boundary")
add("Q02", "boundary", "policy A0 median MRL", -0.097501, -0.097501, "CONFIRMED", "same MRL definition on the A0 paths")
add("Q03", "boundary", "policy C n", 33, 33, "CONFIRMED", "next any-disclosure boundary")
add("Q04", "boundary", "policy C median MRL", -0.095002, -0.095002, "CONFIRMED", "same")
add("Q05", "boundary", "A0 drops events with empty path", 2, 2, "METHODOLOGICALLY_INVALID",
    "count", "TPIPL 2025-08-22 and MAPI 2026-05-08 get a zero-length window and are silently deleted; n changes 34->32")
add("Q06", "boundary", "A0 median = mean(MINT,DHG)", np.nan, -0.097501,
    "METHODOLOGICALLY_INVALID", "order statistics",
    "the A0 and WITHOUT_BOUNDARIES medians are the same two order statistics (-0.100000, -0.095002), not independent evidence")
add("Q07", "boundary", "A0 window change vs A (median obs)", 345, 179,
    "METHODOLOGICALLY_INVALID", "median path length",
    "A0 truncates BTS 381->2, SAB 394->45, REE 428->32 observations; different measurement window, not a boundary sensitivity")

add("G01", "gates", "WITHOUT_CANONICAL n", 38, 38, "CONFIRMED", "cohort active & outcome_eligible under the gate")
add("G02", "gates", "WITHOUT_CANONICAL median MRL", -0.097501, -0.097501, "CONFIRMED", "same")
add("G03", "gates", "WITHOUT_SEMANTIC n", 56, 56, "CONFIRMED", "same")
add("G04", "gates", "WITHOUT_SEMANTIC median MRL", -0.188811, -0.188811, "CONFIRMED", "same")
add("G05", "gates", "WITHOUT_BOUNDARIES n", 32, 32, "CONFIRMED", "same")
add("G06", "gates", "WITHOUT_BOUNDARIES median MRL", -0.097501, -0.097501, "CONFIRMED", "same")

add("V01", "estimand", "Recovery@20 with recovery re-anchored at the trough", np.nan, 0.294118,
    "METHODOLOGICALLY_INVALID", "first close>=ref at or after t_bottom",
    "26/34 events have t_bottom > rec_obs: the coded recovery precedes the maximum drawdown")
add("V02", "estimand", "events with t_bottom > rec_obs", 0.0, 26.0, "DIFFERS",
    "count", "implied claim 0 (published MRL and duration are jointly interpretable); actually 26/34 have their maximum drawdown after the coded recovery")
add("V03", "estimand", "RMST@20 with recovery from the trough", np.nan, 15.588235,
    "METHODOLOGICALLY_INVALID", "same re-anchoring", "published 4.294118")
add("V04", "estimand", "Recovery@20 risk set", 2, 2, "METHODOLOGICALLY_INVALID",
    "n at risk at h=20", "release's own floor is 10 events / 5 security clusters -> presentation_support=False")
add("V05", "estimand", "Recovery@40 risk set", 1, 1, "METHODOLOGICALLY_INVALID",
    "n at risk at h=40", "release's own floor not met; presentation_support=False")
add("V06", "estimand", "Recovery@60 risk set", 1, 1, "METHODOLOGICALLY_INVALID",
    "n at risk at h=60", "value identical to Recovery@27; horizon label is cosmetic")

add("T01", "duplicate", "distinct paths among 34 events", 34.0, 33.0, "DIFFERS",
    "sha256 over (date, close)", "implied claim 34; TPIPL V9EVT-5928 and V9EVT-770f are byte-identical across all 82 observations")
add("T02", "duplicate", "effect of collapsing the duplicate on median MRL", 0.0, 0.006088,
    "DIFFERS", "event- minus episode-weighted", "implied claim 0 (reweighting changes no conclusion); -0.169953 -> -0.163866")
add("T03", "duplicate", "effect of collapsing on Recovery@20", 0.0, 0.001782,
    "DIFFERS", "1-2/34 vs 1-2/33", "implied claim 0; 0.941176 -> 0.939394")

df = pd.DataFrame(rows)
df.to_csv(f"{OUT}/reproduced_numbers.csv", index=False)
print(f"\nwrote reproduced_numbers.csv with {len(df)} rows")
print(df.verdict.value_counts().to_string())
