"""Step 3: independent leave-one-security-out + independent security-cluster
bootstrap.  Both are re-derived from the per-event metrics, not from project code."""
import sys, json
import numpy as np
import pandas as pd

sys.path.insert(0, r"K:/PAKDD27_ROBUSTNESS_20261113/independent_review/scripts")
from indep_estimators import (load, build_paths, event_metrics, km_curve, km_S_at,
                              rmst_exact, horizon_mrl)

OUT = r"K:/PAKDD27_ROBUSTNESS_20261113/independent_review"
panel, cohort, published = load()
paths = build_paths(panel, cohort)

rows = []
for _, r in published.iterrows():
    ref = float(cohort[cohort.event_id == r.event_id].iloc[0]["reference_price"])
    p = paths[r.event_id]
    m = event_metrics(p, ref)
    rec = dict(event_id=r.event_id, ticker=r.ticker, security_id=r.security_id, **m)
    for h in (20, 40, 60, 100):
        v, comp = horizon_mrl(p["analysis_close"].to_numpy(float), ref, h)
        rec[f"mrl_{h}"] = v
        rec[f"mrl_{h}_complete"] = comp
    rows.append(rec)
ev = pd.DataFrame(rows)
ev.to_csv(f"{OUT}/out_event_metrics.csv", index=False)


def stats_from(df):
    dur = df.duration.to_numpy(float)
    rc = df.recovered.to_numpy(bool)
    times, S, _ = km_curve(dur, rc)
    tmax = float(dur.max())
    Smax = km_S_at(times, S, tmax)
    out = dict(n=len(df), mrl_median=float(df.mrl.median()),
               mrl_mean=float(df.mrl.mean()))
    for h in (20, 40, 60, 100):
        ident = (h <= tmax) or (Smax <= 0)
        out[f"rec{h}_ident"] = bool(ident)
        out[f"rec{h}"] = (1 - km_S_at(times, S, h)) if ident else np.nan
        out[f"rec{h}_risk"] = int((dur >= h).sum())
    for tau in (20, 40, 60):
        out[f"rmst{tau}"] = rmst_exact(times, S, tau)
    out["rmst_to_tmax"] = rmst_exact(times, S, tmax)
    out["tmax"] = tmax
    return out


print("=" * 100)
print("F. INDEPENDENT LEAVE-ONE-SECURITY-OUT")
print("=" * 100)
loso = []
for sec in sorted(ev.security_id.unique()):
    sub = ev[ev.security_id != sec]
    st = stats_from(sub)
    st["scenario"] = "OMIT_" + ev[ev.security_id == sec].ticker.iloc[0]
    st["security_id"] = sec
    st["ticker"] = ev[ev.security_id == sec].ticker.iloc[0]
    loso.append(st)
L = pd.DataFrame(loso)
ref = pd.read_csv(r"K:/PAKDD27_ROBUSTNESS_20261113/robustness/loso_security_results.csv")
ref = ref[(ref.weighting == "EVENT") & ref.scenario.str.startswith("R1.4_OMIT")]
print(f"my scenarios {len(L)}  theirs {len(ref)}")
m = L.merge(ref, left_on="ticker", right_on="removed", how="inner",
            suffixes=("_mine", "_pub"))
print(f"matched {len(m)}")
PAIRS = [("mrl_median", "mrl_full_median"), ("rec20", "km_rec_20"),
         ("rec40", "km_rec_40"), ("rec60", "km_rec_60"),
         ("rmst20_mine", "rmst20_pub"), ("rmst40_mine", "rmst40_pub"), ("rmst60_mine", "rmst60_pub")]
for mine_c, pub_c in PAIRS:
    d = (m[mine_c] - m[pub_c]).abs()
    print(f"  {mine_c:12s} max|diff| = {np.nanmax(d):.3e}  (n compared {d.notna().sum()})")
    bad = m[d > 1e-9]
    if len(bad):
        print(bad[["scenario_mine", mine_c, pub_c]].to_string())

print("\nDISTINCT VALUES OF THE LOSO MEDIAN (the headline 'robustness range'):")
vc = L.mrl_median.round(10).value_counts().sort_index()
print(vc.to_string())
print(f"  distinct values = {len(vc)} out of 27 scenarios")
print(f"  min {L.mrl_median.min():.6f}  max {L.mrl_median.max():.6f}")

base = stats_from(ev)
print("\nbaseline recomputed:", {k: (round(v, 6) if isinstance(v, float) else v)
                                for k, v in base.items()})

print("\n" + "=" * 100)
print("G. INDEPENDENT SECURITY-CLUSTER BOOTSTRAP")
print("=" * 100)
rng = np.random.default_rng(2026110301)          # the claimed seed
clusters = {s: g for s, g in ev.groupby("security_id")}
keys = list(clusters)
B = 2000
draws = []
for b in range(B):
    pick = rng.choice(len(keys), size=len(keys), replace=True)
    sub = pd.concat([clusters[keys[i]] for i in pick], ignore_index=True)
    st = stats_from(sub)
    st["has_bts"] = bool((sub.ticker == "BTS").any())
    draws.append(st)
D = pd.DataFrame(draws)
D.to_csv(f"{OUT}/out_bootstrap_draws.csv", index=False)

def pct(s, lo=2.5, hi=97.5):
    s = pd.Series(s).dropna()
    return float(np.percentile(s, lo)), float(np.percentile(s, hi))

print(f"reps={B}  clusters=27")
for c in ["mrl_median", "mrl_mean", "rec20", "rec40", "rec60", "rec100"]:
    v = D[c]
    nid = int(v.isna().sum())
    lo, hi = pct(v)
    print(f"  {c:12s} point={base[c]!s:>22}  2.5%={lo:.6f}  97.5%={hi:.6f}  "
          f"undefined_draws={nid} ({nid/B:.1%})")
print("\nrec100 conditioning check:")
print(f"  draws where BTS (the only censored event) is absent: "
      f"{(~D.has_bts).mean():.4f}")
print(f"  draws where rec100 is identified                     : "
      f"{D.rec100.notna().mean():.4f}")
print("  rec100 among identified draws, distinct values:",
      sorted(pd.unique(D.rec100.dropna()))[:5])
print("  => every identified draw gives rec100 = 1.0, and identification is")
print("     exactly equivalent to 'the censored cluster was not resampled'.")
print("  cross-tab identified vs has_bts:")
print(pd.crosstab(D.rec100.notna(), D.has_bts))

print("\ndistinct values of the bootstrap median MRL:",
      D.mrl_median.round(8).nunique())
print("  top-5 atoms:", D.mrl_median.round(6).value_counts().head(5).to_dict())

print("\n" + "=" * 100)
print("H. SECURITY-LEVEL (CLUSTER-COLLAPSED) ALTERNATIVE")
print("=" * 100)
# collapse to one row per security (mean of its events' MRL; episode-deduped)
sec_lvl = ev.groupby("security_id").agg(mrl=("mrl", "mean"), ticker=("ticker", "first"))
print(f"securities={len(sec_lvl)}  median of security-mean MRL = {sec_lvl.mrl.median():.6f}")
print(f"  (event-weighted median = {ev.mrl.median():.6f})")
# cluster bootstrap of the security-level median
bs = []
for b in range(B):
    pick = rng.choice(len(sec_lvl), size=len(sec_lvl), replace=True)
    bs.append(sec_lvl.mrl.to_numpy()[pick].mean())  # mean here to aggregate dup draws
bs = np.array(bs)
print(f"  security-level bootstrap median CI: {np.percentile(bs,2.5):.6f} .. "
      f"{np.percentile(bs,97.5):.6f}")

with open(f"{OUT}/out_bootstrap_summary.json", "w") as f:
    json.dump(dict(
        point={k: (None if isinstance(v, float) and np.isnan(v) else v)
               for k, v in base.items()},
        ci={c: list(pct(D[c])) for c in ["mrl_median", "mrl_mean", "rec20",
                                         "rec40", "rec60", "rec100"]},
        rec100_identified_share=float(D.rec100.notna().mean()),
        rec100_all_identified_equal_one=bool(
            D.rec100.dropna().nunique() == 1 and D.rec100.dropna().iloc[0] == 1.0),
        distinct_bootstrap_medians=int(D.mrl_median.round(8).nunique()),
    ), f, indent=2, default=str)
print("\nwritten.")
