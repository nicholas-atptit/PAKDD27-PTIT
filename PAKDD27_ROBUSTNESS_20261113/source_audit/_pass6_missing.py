"""Pass 6: the seven events with no recoverable artifact; duplicate security-days;
observation-count / reference-price recomputation against FINAL_ANALYTICAL_COHORT."""
import json
import os

import pandas as pd

REL = "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
OUT = "K:/PAKDD27_ROBUSTNESS_20261113/source_audit"
rows = json.load(open(os.path.join(OUT, "_raw_checks.json"), encoding="utf-8"))
ids = [r["event_id"] for r in rows]

resid = pd.read_csv(os.path.join(REL, "SOURCE_MISSING_RESIDUAL.csv"), encoding="utf-8-sig")
exp = pd.read_csv(os.path.join(REL, "SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv"), encoding="utf-8-sig")
out = pd.read_csv(os.path.join(REL, "FINAL_EVENT_LEVEL_OUTCOMES.csv"), encoding="utf-8-sig")
coh = out[out.condition == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"]
reg = pd.read_csv(os.path.join(REL, "FINAL_EVENT_REGISTRY.csv"), encoding="utf-8-sig")

print("== residual rows for cohort ==")
pd.set_option("display.width", 300)
pd.set_option("display.max_colwidth", 40)
r7 = resid[resid.event_id.isin(ids)]
print(r7[["packet_id", "event_id", "ticker", "disclosure_date", "acquisition_blocker",
          "e4_casework_status", "current_underlying_validity", "current_disclosure_role"]].to_string(index=False))
print("\nexposure cols:", list(exp.columns)[:20])
e7 = exp[exp.event_id.isin(ids)] if "event_id" in exp.columns else exp[exp.get("packet_id", pd.Series()).isin(r7.packet_id)]
print(e7.to_string(index=False)[:3000] if len(e7) else "no exposure rows")

print("\n== packet -> event map for the seven named packets ==")
for pid in ["HA-0035", "HA-0257", "HA-055", "HA-0248", "HA-0191", "HA-0234", "HA-0091"]:
    hit = reg[reg.packet_ids.astype(str).str.contains(pid, regex=False)]
    hit2 = resid[resid.packet_id.astype(str) == pid]
    print(pid, "->", hit.event_id.tolist(), "| residual:", hit2[["ticker", "disclosure_date", "acquisition_blocker"]].to_dict("records"))

print("\n== no-artifact events in cohort ==")
for r in rows:
    if not [c for c in r["candidates"] if c.get("exists")]:
        print(r["event_id"], r["ticker"], r["event_date"], r["packet_ids"], "|", r["residual_status"], "|", r["residual_blocker"])

print("\n== duplicate security-day / identical outcome rows ==")
d = coh[["event_id", "ticker", "market", "effective_session", "reference_price", "mrl_full", "rec_obs", "censor"]]
dup = d[d.duplicated(subset=["ticker", "effective_session"], keep=False)]
print(dup.to_string(index=False))
print("distinct ticker-session:", d.drop_duplicates(["ticker", "effective_session"]).shape[0], "of", len(d))
print("identical mrl_full pairs:", d[d.duplicated(subset=["mrl_full", "rec_obs"], keep=False)].to_string(index=False))

print("\n== cohort-level denominators ==")
print("events:", len(coh), "outcome_eligible True:", int((coh.outcome_eligible == True).sum()))
print("censored:", coh.censor.notna().sum(), coh.censor.value_counts().to_dict())
print("rec_obs NaN:", coh.rec_obs.isna().sum())
print("evidence_tier:", coh.evidence_tier.value_counts().to_dict())
print("markets:", coh.market.value_counts().to_dict())
print("tickers:", coh.ticker.value_counts().to_dict())
