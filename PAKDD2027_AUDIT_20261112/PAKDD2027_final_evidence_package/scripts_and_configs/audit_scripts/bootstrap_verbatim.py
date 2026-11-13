"""Replicate the release's own bootstrap code verbatim to test 1,305 vs 1,267.

Copies scripts/final_analysis.py lines 146-150 logic exactly, using the release's
own estimands module, then compares against my independent reimplementation.
"""
import json
import os
import sys

import numpy as np
import pandas as pd

REL = r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
sys.path.insert(0, os.path.join(REL, "vendor"))
sys.path.insert(0, os.path.join(REL, "scripts"))
import importlib.util

spec = importlib.util.spec_from_file_location(
    "estimands", os.path.join(REL, "scripts", "vdq", "estimands.py"))
es = importlib.util.module_from_spec(spec)
spec.loader.exec_module(es)

out = pd.read_csv(os.path.join(REL, "FINAL_EVENT_LEVEL_OUTCOMES.csv"))
o = out[out.condition == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"].copy()
o["recovered"] = o["recovered"].map(lambda v: str(v).lower() == "true")
o["duration"] = pd.to_numeric(o["duration"], errors="coerce")

policy = json.loads(open(os.path.join(REL, "config", "final_analysis_v1.json")).read())
print("seed:", policy["cluster_bootstrap_seed"], "| reps:", policy["cluster_bootstrap_reps"])

# ---- VERBATIM release logic (final_analysis.py:146-150) ----
rng = np.random.default_rng(policy["cluster_bootstrap_seed"])
groups = dict(tuple(o.groupby("security_id")))
secs = list(groups)
draws = {h: [] for h in [20, 100]}
for _ in range(policy["cluster_bootstrap_reps"]):
    d = pd.concat([groups[s] for s in rng.choice(secs, len(secs), replace=True)])
    k = es.km(d.duration, d.recovered)
    for h in draws:
        draws[h].append((1 - es.s_at(k, h), es.rmst(k, h)) if es.identifiable(k, h) else None)

for h, dd in draws.items():
    good = [x for x in dd if x is not None]
    print(f"  VERBATIM h={h}: identified={len(good)} nonidentified={len(dd)-len(good)} "
          f"reps={len(dd)}")

# published
pb = json.load(open(os.path.join(REL, "outputs", "SURVIVAL_CLUSTER_BOOTSTRAP.json")))
for x in pb:
    if x["condition"] == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS":
        print(f"  PUBLISHED h={x['horizon']}: identified={x['identified_draws']} "
              f"nonidentified={x['nonidentified_draws']}")

print("\n=== conclusion ===")
print("If VERBATIM matches PUBLISHED, the 1,267 figure came from my reimplementation")
print("differences, not from a defect in the release.")
