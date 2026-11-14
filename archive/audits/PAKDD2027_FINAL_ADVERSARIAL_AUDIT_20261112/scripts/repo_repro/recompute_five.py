"""Recompute the five headline derived numbers from repository contents only.

Inputs are confined to files physically present in the staged repository:
  data/processed/final_cohort/FINAL_EVENT_LEVEL_OUTCOMES.csv
  data/processed/final_cohort/FINAL_EVENT_REGISTRY.csv
  data/processed/matched_events/MATCHED_EVENT_COMPARISON.csv
  data/final_cohort/FINAL_ANALYTICAL_COHORT.parquet

No licensed price series, no price-path observation files, no PDFs.
"""
import json
import sys
from pathlib import Path

import pandas as pd

REPO = Path(sys.argv[1])
MAIN = "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"
out = {}

oc = pd.read_csv(REPO / "data/processed/final_cohort/FINAL_EVENT_LEVEL_OUTCOMES.csv",
                 dtype=str, keep_default_na=False)
main = oc[oc.condition == MAIN].copy()

# (a) 34 outcome events / 27 securities / 4 markets
out["a_events"] = int(main.event_id.nunique())
out["a_rows"] = int(len(main))
out["a_securities"] = int(main.security_id.nunique())
out["a_markets"] = int(main.market.nunique())
out["a_market_list"] = sorted(main.market.unique().tolist())

# (b) MRL distribution
mrl = pd.to_numeric(main.mrl_full, errors="coerce")
out["b_n_nonnull"] = int(mrl.notna().sum())
out["b_median"] = round(float(mrl.median()), 4)
out["b_mean"] = round(float(mrl.mean()), 4)
out["b_q25"] = round(float(mrl.quantile(0.25)), 4)
out["b_q75"] = round(float(mrl.quantile(0.75)), 4)
out["b_median_fp"] = repr(float(mrl.median()))
out["b_mean_fp"] = repr(float(mrl.mean()))

# (c) matched pairs
m = pd.read_csv(REPO / "data/processed/matched_events/MATCHED_EVENT_COMPARISON.csv",
                dtype=str, keep_default_na=False)
pairs = m[m.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT"]
out["c_pairs"] = int(len(pairs))
out["c_pair_securities"] = int(pairs.security_id.nunique())
out["c_membership_counts"] = pairs.membership.value_counts().to_dict()
out["c_all_matched"] = bool(pairs.membership.eq("MATCHED").all())
out["c_distinct_underlying"] = int(pairs.underlying_event_id.nunique())

# (d) ablation cohort sizes
SIX = ["FINAL_WITHOUT_SEMANTIC", "FINAL_WITHOUT_CANONICAL", "FINAL_WITHOUT_PRICE_CLOCK",
       "FINAL_WITHOUT_REFERENCE", "FINAL_WITHOUT_CORP_ACTION", "FINAL_WITHOUT_BOUNDARIES"]
ab = pd.read_csv(REPO / "data/processed/sensitivity/FINAL_QC_ABLATIONS.csv",
                 dtype=str, keep_default_na=False)
out["d_from_outcomes_csv"] = [int((oc.condition == c).sum()) for c in SIX]
out["d_from_ablation_table_n"] = ab.n.tolist()
out["d_from_ablation_table_cond"] = ab.condition.tolist()
out["d_sorted_set_equal"] = sorted(out["d_from_outcomes_csv"]) == sorted(int(x) for x in ab.n.tolist())
out["d_claim_order_56_38_34_34_34_32"] = out["d_from_outcomes_csv"]

# (e) 33 unique analysis episodes vs 34 event ids
out["e_event_ids"] = int(main.event_id.nunique())
out["e_episodes"] = int(main.analysis_episode_id.nunique())
ep = main.groupby("analysis_episode_id").event_id.nunique()
dup = ep[ep > 1]
out["e_episodes_with_multiple_events"] = {str(k): int(v) for k, v in dup.items()}
if len(dup):
    ids = main[main.analysis_episode_id.isin(dup.index)][["analysis_episode_id", "event_id", "ticker", "security_id"]]
    out["e_shared_episode_rows"] = ids.sort_values("analysis_episode_id").to_dict("records")
out["e_events_minus_episodes"] = out["e_event_ids"] - out["e_episodes"]

# cross-checks on the registry
reg = pd.read_csv(REPO / "data/processed/final_cohort/FINAL_EVENT_REGISTRY.csv",
                  dtype=str, keep_default_na=False)
out["reg_rows"] = int(len(reg))
for col in ("in_main_cohort", "outcome_eligible", "strict_source_confirmed"):
    if col in reg.columns:
        out[f"reg_{col}_true"] = int(reg[col].map(lambda v: str(v).lower() in {"true", "yes", "1"}).sum())
out["reg_strict_true_among_main"] = None
print(json.dumps(out, indent=2, default=str))
(REPO / "recomputed_five.json").write_text(json.dumps(out, indent=2, default=str), encoding="utf-8")
