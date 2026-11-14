"""Step 1: rebuild all 34 event paths from the raw panel and recompute every
baseline statistic independently.  Writes per-event table + cohort stats."""
import sys, json
import numpy as np
import pandas as pd

sys.path.insert(0, r"K:/PAKDD27_ROBUSTNESS_20261113/independent_review/scripts")
from indep_estimators import (load, build_paths, event_metrics, horizon_mrl,
                              cohort_stats, km_curve)

OUT = r"K:/PAKDD27_ROBUSTNESS_20261113/independent_review"

panel, cohort, published = load()
print("panel", panel.shape, "cohort rows", cohort.shape, "events", published.shape)

paths = build_paths(panel, cohort)

rows, path_audit = [], []
for _, row in published.iterrows():
    eid = row["event_id"]
    meta = cohort[cohort.event_id == eid].iloc[0]
    ref = float(meta["reference_price"])
    p = paths[eid]
    m = event_metrics(p, ref)
    rec = dict(event_id=eid, ticker=row["ticker"], security_id=row["security_id"],
               reference_price=ref, **m)
    for h in (20, 40, 60, 100):
        v, complete = horizon_mrl(p["analysis_close"].to_numpy(float), ref, h)
        rec[f"mrl_{h}"] = v
        rec[f"mrl_{h}_complete"] = complete
    rows.append(rec)
    path_audit.append(dict(event_id=eid, ticker=row["ticker"],
                           my_path_n=m["path_n"], pub_c_full=int(row["c_full"]),
                           my_mrl=m["mrl"], pub_mrl=float(row["mrl_full"]),
                           my_rec=m["recovered"], pub_rec=bool(row["recovered"]),
                           my_rec_obs=m["rec_obs"], pub_rec_obs=row["rec_obs"],
                           my_t_bottom=m["t_bottom"], pub_t_bottom=row["t_bottom"],
                           my_ref=ref, pub_ref=float(row["reference_price"])))

mine = pd.DataFrame(rows)
audit = pd.DataFrame(path_audit)
audit["d_path"] = audit.my_path_n - audit.pub_c_full
audit["d_mrl"] = (audit.my_mrl - audit.pub_mrl).abs()
audit["d_rec_obs"] = (audit.my_rec_obs.fillna(-1) - audit.pub_rec_obs.fillna(-1)).abs()
audit["d_t_bottom"] = (audit.my_t_bottom - audit.pub_t_bottom).abs()
audit["d_ref"] = (audit.my_ref - audit.pub_ref).abs()

pd.set_option("display.width", 250)
print(audit[["ticker", "my_path_n", "pub_c_full", "my_mrl", "pub_mrl", "d_mrl",
             "d_rec_obs", "d_t_bottom", "d_ref"]].to_string())
print("\nMAX |d_path| =", audit.d_path.abs().max(),
      " MAX |d_mrl| =", audit.d_mrl.max(),
      " MAX d_rec_obs =", audit.d_rec_obs.max(),
      " MAX d_t_bottom =", audit.d_t_bottom.max(),
      " MAX d_ref =", audit.d_ref.max())
print("n path mismatches:", int((audit.d_path != 0).sum()),
      " n recovery flips:", int((audit.my_rec != audit.pub_rec).sum()))

stats = cohort_stats(rows, "MINE_EVENT_WEIGHTED")
print("\n--- my cohort stats ---")
for k, v in stats.items():
    print(f"{k:28s} {v}")

audit.to_csv(f"{OUT}/out_path_audit.csv", index=False)
mine.to_csv(f"{OUT}/out_event_metrics.csv", index=False)
with open(f"{OUT}/out_baseline_stats.json", "w") as f:
    json.dump({k: (None if isinstance(v, float) and np.isnan(v) else v)
               for k, v in stats.items()}, f, indent=2, default=str)
print("\nwritten.")
