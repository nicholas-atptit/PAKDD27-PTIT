"""Additional derived checks computable from repository contents alone.

Each check returns a dict with: id, claim, value(s), pass/fail, and the inputs used.
Only files physically present in the staged repository are read.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(sys.argv[1])
res = []


def add(cid, claim, ok, detail, inputs):
    res.append(dict(id=cid, claim=claim, pass_=bool(ok), detail=detail, inputs=inputs))


oc = pd.read_csv(R / "data/processed/final_cohort/FINAL_EVENT_LEVEL_OUTCOMES.csv",
                 dtype=str, keep_default_na=False)
MAIN = "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"
main = oc[oc.condition == MAIN].copy()
mrl = pd.to_numeric(main.mrl_full, errors="coerce")

# A1 cohort cardinality
add("A1", "Final cohort = 34 outcome records / 27 securities / 4 markets",
    len(main) == 34 and main.security_id.nunique() == 27 and main.market.nunique() == 4,
    dict(rows=len(main), securities=int(main.security_id.nunique()),
         markets=int(main.market.nunique()), market_list=sorted(main.market.unique())),
    ["data/processed/final_cohort/FINAL_EVENT_LEVEL_OUTCOMES.csv"])

# A2 MRL distribution (stored as fractions; claimed values are in percent)
pct = mrl * 100.0
add("A2", "MRL median -16.9953%, mean -16.5791%, Q25 -25.1504%, Q75 -2.7148%",
    abs(pct.median() + 16.9953) < 5e-4 and abs(pct.mean() + 16.5791) < 5e-4
    and abs(pct.quantile(.25) + 25.1504) < 5e-4 and abs(pct.quantile(.75) + 2.7148) < 5e-4,
    dict(median_pct=round(float(pct.median()), 4), mean_pct=round(float(pct.mean()), 4),
         q25_pct=round(float(pct.quantile(.25)), 4), q75_pct=round(float(pct.quantile(.75)), 4),
         median_fraction=repr(float(mrl.median())), mean_fraction=repr(float(mrl.mean())),
         n=int(mrl.notna().sum())),
    ["data/processed/final_cohort/FINAL_EVENT_LEVEL_OUTCOMES.csv"])

# A3 matched pairs
m = pd.read_csv(R / "data/processed/matched_events/MATCHED_EVENT_COMPARISON.csv",
                dtype=str, keep_default_na=False)
pairs = m[m.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT"]
add("A3", "18 source-linked matched pairs on 14 securities",
    len(pairs) == 18 and pairs.security_id.nunique() == 14,
    dict(pairs=len(pairs), securities=int(pairs.security_id.nunique()),
         membership=pairs.membership.value_counts().to_dict()),
    ["data/processed/matched_events/MATCHED_EVENT_COMPARISON.csv"])

# A4 paired delta internal consistency (arithmetic identity, no prices needed)
num = pairs[["historical_mrl", "final_mrl", "paired_mrl_delta"]].apply(
    lambda c: pd.to_numeric(c, errors="coerce"))
ident = np.allclose(num.final_mrl - num.historical_mrl, num.paired_mrl_delta, atol=1e-10, rtol=0)
add("A4", "paired_mrl_delta == final_mrl - historical_mrl for all 18 pairs",
    ident, dict(n=int(num.paired_mrl_delta.notna().sum()),
                max_abs_resid=float(np.nanmax(np.abs(num.final_mrl - num.historical_mrl - num.paired_mrl_delta)))),
    ["data/processed/matched_events/MATCHED_EVENT_COMPARISON.csv"])

# A5 ablation sizes
SIX = ["FINAL_WITHOUT_SEMANTIC", "FINAL_WITHOUT_CANONICAL", "FINAL_WITHOUT_PRICE_CLOCK",
       "FINAL_WITHOUT_REFERENCE", "FINAL_WITHOUT_CORP_ACTION", "FINAL_WITHOUT_BOUNDARIES"]
sizes = [int((oc.condition == c).sum()) for c in SIX]
ab = pd.read_csv(R / "data/processed/sensitivity/FINAL_QC_ABLATIONS.csv", dtype=str, keep_default_na=False)
add("A5", "Ablation cohort sizes 56/38/34/34/34/32 (semantic/canonical/clock/reference/corp-action/boundaries)",
    sizes == [56, 38, 34, 34, 34, 32] and sorted(sizes) == sorted(int(x) for x in ab.n),
    dict(sizes=sizes, ablation_table_n=ab.n.tolist(), conditions=SIX),
    ["data/processed/final_cohort/FINAL_EVENT_LEVEL_OUTCOMES.csv",
     "data/processed/sensitivity/FINAL_QC_ABLATIONS.csv"])

# A6 episodes vs event ids
add("A6", "33 unique analysis episodes vs 34 event ids (one shared episode)",
    main.event_id.nunique() == 34 and main.analysis_episode_id.nunique() == 33,
    dict(event_ids=int(main.event_id.nunique()), episodes=int(main.analysis_episode_id.nunique()),
         shared={str(k): int(v) for k, v in
                 main.groupby("analysis_episode_id").event_id.nunique().loc[lambda s: s > 1].items()}),
    ["data/processed/final_cohort/FINAL_EVENT_LEVEL_OUTCOMES.csv"])

# A7 strict source-confirmed = 2 of 34
strict = oc[oc.condition == "FINAL_STRICT_SOURCE_CONFIRMED"]
add("A7", "2 of 34 outcomes strictly source-confirmed, both inside the main cohort",
    len(strict) == 2 and set(strict.event_id) <= set(main.event_id),
    dict(strict_rows=len(strict), subset=bool(set(strict.event_id) <= set(main.event_id))),
    ["data/processed/final_cohort/FINAL_EVENT_LEVEL_OUTCOMES.csv"])

# A8 registry outcome_eligible count
reg = pd.read_csv(R / "data/processed/final_cohort/FINAL_EVENT_REGISTRY.csv", dtype=str, keep_default_na=False)
t = reg.outcome_eligible.map(lambda v: str(v).lower() in {"true", "yes", "1"})
add("A8", "FINAL_EVENT_REGISTRY outcome_eligible count == 34",
    int(t.sum()) == 34, dict(rows=len(reg), outcome_eligible=int(t.sum())),
    ["data/processed/final_cohort/FINAL_EVENT_REGISTRY.csv"])

# A9 ablation matched path deltas reproduce the ablation table means
det = pd.read_csv(R / "results/sensitivity/ABLATION_MATCHED_PATH_DETAILS.csv", dtype=str, keep_default_na=False)
add("A9", "Per-condition matched_records and mean_paired_mrl_delta reproduce from path details",
    len(ab) == 6 and all(
        len(det[det.condition == r.condition]) == int(r.matched_records)
        and abs(pd.to_numeric(det[det.condition == r.condition].paired_mrl_delta).mean()
                - float(r.mean_paired_mrl_delta)) < 1e-9
        for r in ab.itertuples()),
    dict(conditions=ab.condition.tolist(), matched=ab.matched_records.tolist()),
    ["data/processed/sensitivity/FINAL_QC_ABLATIONS.csv",
     "results/sensitivity/ABLATION_MATCHED_PATH_DETAILS.csv"])

# A10 survival risk-set partition identity
sv = pd.read_csv(R / "data/processed/final/SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv",
                 dtype=str, keep_default_na=False)
part = all(int(r.recovered_before) + int(r.censored_before) + int(r.at_risk_start) == int(r.n)
           for r in sv.itertuples())
add("A10", "Survival risk sets partition every horizon (recovered+censored+at_risk == n)",
    part, dict(rows=len(sv), horizons=sorted(sv.horizon.unique().tolist())),
    ["data/processed/final/SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv"])

out = dict(checks=res, n=len(res), n_pass=sum(c["pass_"] for c in res))
print(json.dumps(out, indent=2))
(R / "derived_checks.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
