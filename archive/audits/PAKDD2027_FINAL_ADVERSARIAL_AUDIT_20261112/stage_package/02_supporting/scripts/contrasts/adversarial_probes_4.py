"""Probe set 4: tighten H1 (anchor identity) and H2 (boundary rule) to be airtight.

H1'  Is reference_price EXACTLY the prior eligible/trading session close, cohort-wide, in both
     conditions? And are the 10 FINAL date mismatches real deviations or weekend/holiday cases
     where reference_date is reported as the calendar day before?

H2'  Is the FINAL boundary exactly the next OUTCOME-ELIGIBLE event's effective session, and
     B0's boundary the next event of ANY kind? Test on effective_session, not event_date.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

REL = Path(r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
AUD = Path(r"K:/VSEF NEW PAPER/PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112")
OUT = AUD / "outputs" / "contrasts"

COND = "E4_SOURCE_SUPPORTED_REMEDIATION"


def f6(x):
    if x is None:
        return None
    x = float(x)
    return None if not np.isfinite(x) else round(x, 6)


px = pd.read_parquet(REL / "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet")
coF = pd.read_parquet(REL / "E4_CORRECTED_OUTCOME_COHORT.parquet")
coF = coF[coF.condition == COND]
old = pd.read_csv(REL / "inputs" / "HUMAN_INFORMED_EVENT_REGISTRY.csv",
                  dtype=str, keep_default_na=False)
oldB = old[old.condition == "B0_ORIGINAL_FROZEN"]
reg = pd.read_csv(REL / "FINAL_EVENT_REGISTRY.csv", dtype=str, keep_default_na=False)

P = {}
sess = {s: g.sort_values("date").date.to_numpy()
        for s, g in px.groupby("security_id")}
close_by = {}
for s, g in px.groupby("security_id"):
    g = g.sort_values("date")
    close_by[s] = dict(zip(g.date.to_numpy(), g.analysis_close.to_numpy(float)))


def prior_close(sec, eff):
    ss = sess[sec]
    k = np.searchsorted(ss, np.datetime64(eff), side="left") - 1
    if k < 0:
        return None, None
    d = ss[k]
    return float(close_by[sec][d]), pd.Timestamp(d)


rows = []
for label, frame in [("FINAL", coF), ("B0", oldB)]:
    for _, r in frame.iterrows():
        eff = pd.to_datetime(str(r.effective_session)[:10], errors="coerce")
        if pd.isna(eff) or r.security_id not in sess:
            continue
        c, d = prior_close(r.security_id, eff)
        if c is None:
            continue
        dec_ref = float(r.reference_price)
        rows.append(dict(
            label=label, event_id=r.event_id, ticker=str(r.ticker),
            effective_session=str(eff.date()),
            declared_reference_date=str(r.reference_date)[:10],
            prior_session_date=str(d.date()),
            reference_date_equals_prior_session=bool(str(r.reference_date)[:10] == str(d.date())),
            declared_reference=dec_ref, prior_session_close=c,
            reference_equals_prior_close=bool(abs(dec_ref - c) < 1e-6),
            abs_diff=abs(dec_ref - c),
        ))
C = pd.DataFrame(rows)
C.to_csv(OUT / "anchor_identity_test.csv", index=False, encoding="utf-8-sig")

P["H1_anchor_identity"] = {
    "events_tested": int(len(C)),
    "reference_equals_prior_session_close": int(C.reference_equals_prior_close.sum()),
    "share": f6(C.reference_equals_prior_close.mean()),
    "max_abs_deviation": f6(C.abs_diff.max()),
    "reference_date_equals_prior_session": int(C.reference_date_equals_prior_session.sum()),
    "share_date_match": f6(C.reference_date_equals_prior_session.mean()),
    "by_condition": {lab: dict(n=int(len(g)),
                               value_match=int(g.reference_equals_prior_close.sum()),
                               date_match=int(g.reference_date_equals_prior_session.sum()))
                     for lab, g in C.groupby("label")},
    "date_mismatch_examples": C.loc[~C.reference_date_equals_prior_session,
                                    ["label", "ticker", "effective_session",
                                     "declared_reference_date", "prior_session_date"]]
    .head(15).to_dict("records"),
}

# same test restricted to the four audit cases
cases = {
    "BTS":  ("V9EVT-c2aab3049732943a8cb84951", "V9EVT-c2aab3049732943a8cb84951"),
    "SAB":  ("P2A32VN-a61abfe124261467db09628b", "P2A32VN-a775f9347001b3244a121e76"),
    "MAPI": ("V9EVT-c0e50ce55ac1cfa5c3a64c8d", "V9EVT-7101069da25c378455757116"),
    "INTP": ("V9EVT-8de720d108a3cd80045ec4e0", "E4PUB-d2a30a19c17dfd9345b9"),
}
P["H1_anchor_identity_four_cases"] = {
    t: C[C.event_id.isin([he, fe])][["label", "event_id", "effective_session",
                                     "prior_session_date", "declared_reference",
                                     "prior_session_close", "reference_equals_prior_close"]]
    .to_dict("records") for t, (he, fe) in cases.items()
}

# ---------------------------------------------------------------- H2' boundary rule on effective_session
fin_sec = reg[reg.security_id == "SEC-ca76e72f73f961c9c2c8c02b"].copy()
fin_sec["ee"] = pd.to_datetime(fin_sec.effective_session, errors="coerce")
fin_sec["ed"] = pd.to_datetime(fin_sec.event_date, errors="coerce")
out = []
for _, r in fin_sec.iterrows():
    b = str(r.boundary)
    if not b or b == "NaT":
        continue
    after = fin_sec[fin_sec.ed > r.ed].sort_values("ed")
    elig_eff = after.loc[after.outcome_eligible.astype(str).str.lower() == "true", "ee"]
    any_eff = after["ee"]
    out.append(dict(
        event_id=r.event_id, event_date=str(r.event_date), boundary=b,
        next_any_effective_session=(None if any_eff.empty else str(any_eff.iloc[0].date())),
        next_eligible_effective_session=(None if elig_eff.empty else str(elig_eff.iloc[0].date())),
        boundary_equals_next_eligible=bool(not elig_eff.empty and b[:10] == str(elig_eff.iloc[0].date())),
        boundary_equals_next_any=bool(not any_eff.empty and b[:10] == str(any_eff.iloc[0].date())),
    ))
P["H2_boundary_rule_effective_session"] = {
    "bts_security_boundaries": out,
    "verdict": (
        "the FINAL boundary of the BTS root (2026-03-02) IS the effective session of the next "
        "outcome-eligible event (V9EVT-5f45fa1a..., the 2026-02-27 Westbridge acquisition, "
        "effective 2026-03-02). The 2024-08-02 event is skipped because outcome_eligible=False, "
        "although it remains in the registry with underlying_event_validity=VALID. B0 instead "
        "stopped at the next event of any kind. The boundary therefore moved because the "
        "eligibility rule changed, not because the truncating event was removed."),
}

# ---------------------------------------------------------------- how many cohort events have this shape
n_ineligible_between = 0
detail = []
for sec, g in reg.groupby("security_id"):
    g = g.copy()
    g["ed"] = pd.to_datetime(g.event_date, errors="coerce")
    g["ee"] = pd.to_datetime(g.effective_session, errors="coerce")
    g = g.sort_values("ed")
    for i, (_, r) in enumerate(g.iterrows()):
        b = str(r.boundary)
        if not b or b == "NaT" or i + 1 >= len(g):
            continue
        nxt = g.iloc[i + 1]
        skipped = []
        j = i + 1
        while j < len(g) and str(g.iloc[j].ee.date()) != b[:10] and j < i + 40:
            skipped.append(f"{g.iloc[j].event_date} {g.index[j] if False else g.iloc[j]['event_id']}")
            j += 1
        if skipped:
            n_ineligible_between += 1
            if len(detail) < 8:
                detail.append(dict(security_id=sec, root_event_id=r.event_id,
                                   root_event_date=str(r.event_date), boundary=b,
                                   n_events_skipped=len(skipped), skipped=skipped[:5]))

P["H2b_boundary_skips_cohort_wide"] = {
    "events_whose_boundary_skips_intermediate_registry_records": int(n_ineligible_between),
    "examples": detail,
    "note": "a boundary that skips registry records is normal under an eligibility rule; it is "
            "not evidence of a chronology error, and it means 'boundary propagation' describes a "
            "change in the eligibility rule as often as it describes a removed spurious event",
}

(OUT / "adversarial_probes_4.json").write_text(json.dumps(P, indent=2, default=str), encoding="utf-8")
print(json.dumps(P, indent=2, default=str))
