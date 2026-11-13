# Overlap policy A2

A subsequent primary shock contaminates the AT-RISK WINDOW of an earlier event; standard survival methodology treats this as administrative censoring, not as evidence the earlier event never happened. Main-cohort treatment: retain the earlier event and RIGHT-CENSOR at the next primary-shock session (or the earlier of last-valid-price/horizon). Whether the event eventually recovered is NEVER used to decide inclusion. Otherwise-usable events previously excluded by overlap: **24**; rescued by censoring: **24**; still unusable: **5** (per-event reasons in P2_OVERLAP_RESCUE_AUDIT.csv). The old ISOLATED_SHOCK_ONLY sample remains available unchanged as the strict robustness specification.

## Potentially informative censoring (frozen clarification)

Main specification: NEXT_PRIMARY_SHOCK_CENSORING â€” subsequent validated shocks contaminate attribution of later price behavior to the original shock. However, shock recurrence may itself be associated with issuer risk, so next-shock censoring MAY BE INFORMATIVE rather than ignorable; independence is claimed ONLY with evidence. Mandatory sensitivity: ISOLATED_SHOCK_ONLY. Optional when supported: ALL_SHOCKS_DEPENDENCE_AWARE â€” it is never forced when final sample support is poor.
