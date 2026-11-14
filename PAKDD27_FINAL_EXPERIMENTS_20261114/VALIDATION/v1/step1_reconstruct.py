"""Step 1 - sanity check: reconstruct the 34-event paths from the price panel alone and
compare them with the release's own event-level outcome file. This establishes that my
path/MRL/recovery reconstruction matches the frozen release before it is used to audit
R2 and R3."""
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, ".")
from lib_estimators import observed_path, path_stats  # noqa: E402

F = "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z/"
OUT = "K:/PAKDD27_FINAL_EXPERIMENTS_20261114/VALIDATION/v1/"

p = pd.read_parquet(F + "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet")
c = pd.read_parquet(F + "FINAL_ANALYTICAL_COHORT.parquet")
s = c[c["condition"] == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"]
E = s[s["active"] & s["outcome_eligible"]].reset_index(drop=True)
pb = {k: g.sort_values("date") for k, g in p.groupby("security_id")}

rows = []
for _, r in E.iterrows():
    path = observed_path(pb, r["security_id"], r["effective_session"], r["boundary"])
    st = path_stats(path, r["reference_price"])
    st.pop("rel", None)
    st["event_id"] = r["event_id"]
    st["boundary"] = r["boundary"]
    rows.append(st)
mine = pd.DataFrame(rows)

ev = pd.read_csv(F + "FINAL_EVENT_LEVEL_OUTCOMES.csv")
ev = ev[ev["condition"] == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"]
print("release event rows:", len(ev), " my rows:", len(mine))
m = mine.merge(ev[["event_id", "c_full", "mrl_full", "duration", "recovered",
                   "censor", "boundary", "t_bottom", "rec_obs"]],
               on="event_id", how="outer", suffixes=("", "_rel"))
print("\n--- reconstruction vs FINAL_EVENT_LEVEL_OUTCOMES ---")
print("path_n vs c_full  max|diff| :", float((m["path_n"] - m["c_full"]).abs().max()))
print("mrl    vs mrl_full max|diff| :", float((m["mrl"] - m["mrl_full"]).abs().max()))
print("duration max|diff|           :", float((m["duration"] - m["duration_rel"]).abs().max()))
print("recovered mismatches         :", int((m["recovered"] != m["recovered_rel"]).sum()))
print("rec_obs  mismatches (nan==nan):",
      int((np.isnan(m["rec_obs"]) != np.isnan(m["rec_obs_rel"])).sum()))
print("\ncensor class counts (release):")
print(ev["censor"].value_counts(dropna=False).to_string())
print("\nmismatch rows (any):")
bad = m[(m["path_n"] != m["c_full"]) | (m["mrl"].sub(m["mrl_full"]).abs() > 1e-12)
        | (m["duration"] != m["duration_rel"]) | (m["recovered"] != m["recovered_rel"])]
print(bad[["event_id", "path_n", "c_full", "mrl", "mrl_full", "duration",
           "duration_rel", "recovered", "recovered_rel"]].to_string())

# how many events carry a non-null boundary in the release
print("\nrelease events with boundary:", int(ev["boundary"].notna().sum()))
print("distinct price episodes (analysis_episode_id):", E["analysis_episode_id"].nunique())
print("securities:", E["security_id"].nunique())
print("\nsorted mrl_full:")
print(np.sort(ev["mrl_full"].to_numpy()))
