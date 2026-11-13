"""Pass 7: denominators, price-clock flags, and release integrity (manifest vs disk)."""
import hashlib
import json
import os

import pandas as pd

REL = "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
OUT = "K:/PAKDD27_ROBUSTNESS_20261113/source_audit"
out = pd.read_csv(os.path.join(REL, "FINAL_EVENT_LEVEL_OUTCOMES.csv"), encoding="utf-8-sig")
coh = out[out.condition == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"].copy()
reg = pd.read_csv(os.path.join(REL, "FINAL_EVENT_REGISTRY.csv"), encoding="utf-8-sig")
m = coh.merge(reg[["event_id", "event_date", "outcome_eligible", "evidence_tier", "underlying_event_validity",
                   "disclosure_role", "realization_status", "materiality_status", "exclusion_reason",
                   "canonical_event_id", "boundary", "reason_code"]],
              on="event_id", how="left", suffixes=("", "_reg"))

print("events:", len(m))
print("outcome_eligible:", m.outcome_eligible.value_counts(dropna=False).to_dict())
print("censored:", int(m.censor.notna().sum()), m.censor.value_counts(dropna=False).to_dict())
print("rec_obs NaN:", int(m.rec_obs.isna().sum()), "| mean rec_obs:", round(m.rec_obs.mean(), 3))
print("evidence_tier:", m.evidence_tier.value_counts(dropna=False).to_dict())
print("underlying_validity:", m.underlying_event_validity.value_counts(dropna=False).to_dict())
print("realization:", m.realization_status.value_counts(dropna=False).to_dict())
print("materiality:", m.materiality_status.value_counts(dropna=False).to_dict())
print("markets:", m.market.value_counts().to_dict())
print("tickers:", m.ticker.value_counts().to_dict())
print("boundary set:", m.boundary.notna().sum())
print("reference_date == event_date:", int((m.reference_date == m.event_date).sum()))
print(m.loc[m.reference_date == m.event_date, ["ticker", "event_id", "event_date", "reference_date", "effective_session"]].to_string(index=False))
print("\nreference_date > event_date:", int((m.reference_date > m.event_date).sum()))
print(m.loc[m.reference_date > m.event_date, ["ticker", "event_id", "event_date", "reference_date", "effective_session"]].to_string(index=False))
print("\nrec_obs vs observation_count (audit):")
aud = pd.read_csv("K:/VSEF NEW PAPER/PAKDD2027_AUDIT_20261112/logs/event_audit_full.csv", encoding="utf-8-sig")
chk = m.merge(aud[["event_id", "observation_count", "recomputed_observation_count", "recompute_count_match"]], on="event_id", how="left")
print(chk[["ticker", "event_id", "rec_obs", "observation_count", "recomputed_observation_count", "recompute_count_match"]].to_string(index=False))

# ---- release integrity ----
print("\n== manifest verification (SHA256SUMS vs disk) ==")
bad = []
n = 0
for line in open(os.path.join(REL, "SHA256SUMS.txt"), encoding="utf-8", errors="replace"):
    line = line.strip()
    if not line:
        continue
    h, p = line.split(None, 1)
    fp = os.path.join(REL, p.replace(chr(92), "/"))
    n += 1
    if not os.path.exists(fp):
        bad.append(("MISSING", p, h, None))
        continue
    hh = hashlib.sha256(open(fp, "rb").read()).hexdigest()
    if hh != h:
        bad.append(("CHANGED", p, h, hh))
print("manifest entries:", n, "mismatches:", len(bad))
for b in bad:
    print(" ", b[0], b[1], b[2][:12], (b[3] or "")[:12])
