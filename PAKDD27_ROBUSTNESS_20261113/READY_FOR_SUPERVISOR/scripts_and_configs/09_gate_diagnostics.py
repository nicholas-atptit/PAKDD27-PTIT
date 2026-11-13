"""Diagnostics for why three of the six gates are non-binding on this cohort."""
import sys
sys.path.insert(0, r"K:/PAKDD27_ROBUSTNESS_20261113/scripts")
import json
import numpy as np
import pandas as pd
import rb_core as rc

OUT = rc.WORK / "ablations"
OUT.mkdir(parents=True, exist_ok=True)

o = rc.final_outcomes()
co = rc.load_cohort()
cof = co[co.condition == rc.FINAL].set_index("event_id")
prices = rc.load_prices()
params = json.loads((rc.ROOT / "config/historical_qc_params_v1_1.json").read_text())

print("params:", json.dumps(params, indent=2)[:800])

# 1. reference gate: every reference already valid and inside the staleness ceiling
ref = pd.DataFrame([dict(event_id=r.event_id, ticker=r.ticker,
                         reference_class=cof.loc[r.event_id, "reference_class"],
                         staleness=cof.loc[r.event_id, "reference_staleness_sessions"],
                         ceiling=params.get("reference_max_staleness_sessions"))
                    for r in o.itertuples()])
ref["valid_class"] = ref.reference_class.isin(rc.CLOCK_CLASSES)
ref["within_ceiling"] = ref.staleness <= ref.ceiling
rc.dump_csv(ref, OUT / "diagnostic_reference_gate.csv")

# 2. corporate-action gate: how many CORPORATE_ACTION_UNRESOLVED observations fall inside
#    any retained event window
ca_total = int((prices.validity_class == "CORPORATE_ACTION_UNRESOLVED").sum())
hits = []
for r in o.itertuples():
    c = cof.loc[r.event_id]
    g = prices[prices.security_id == r.security_id]
    win = g[(g.date > c.effective_session) & (g.date < c.boundary if pd.notna(c.boundary) else True)]
    n = int((win.validity_class == "CORPORATE_ACTION_UNRESOLVED").sum())
    if n:
        hits.append(dict(event_id=r.event_id, ticker=r.ticker, n_in_window=n))
rc.dump_csv(pd.DataFrame(hits) if hits else pd.DataFrame(columns=["event_id", "ticker", "n_in_window"]),
            OUT / "diagnostic_corpaction_gate.csv")

# 3. price-clock gate: which events change path length, and why MRL does not move
pc = []
for r in o.itertuples():
    c = cof.loc[r.event_id]
    g = prices[prices.security_id == r.security_id]
    post = g[g.date > c.effective_session]
    b = c.boundary
    win = post[post.date < b] if pd.notna(b) else post
    clk = win[win.validity_class.isin(rc.CLOCK_CLASSES)]
    allv = win
    pc.append(dict(event_id=r.event_id, ticker=r.ticker,
                   n_all=len(allv), n_clock=len(clk),
                   mrl_all=float((allv.analysis_close / float(r.reference_price) - 1).min()) if len(allv) else np.nan,
                   mrl_clock=float((clk.analysis_close / float(r.reference_price) - 1).min()) if len(clk) else np.nan,
                   n_dropped=len(allv) - len(clk)))
PC = pd.DataFrame(pc)
PC["mrl_changed"] = (PC.mrl_all - PC.mrl_clock).abs() > 1e-12
rc.dump_csv(PC, OUT / "diagnostic_price_clock_gate.csv")

# 4. semantic and canonical gate composition deltas
sc = pd.read_csv(OUT / "gate_event_changes.csv")
sem = sc[sc.gate == "semantic"].iloc[0]
can = sc[sc.gate == "canonical"].iloc[0]
bnd = sc[sc.gate == "boundaries"].iloc[0]

diag = dict(
    reference_gate=dict(all_valid_class=bool(ref.valid_class.all()),
                        all_within_ceiling=bool(ref.within_ceiling.all()),
                        max_staleness=float(ref.staleness.max()), ceiling=params.get("reference_max_staleness_sessions"),
                        reason="no reference in the cohort breaches its own validity or staleness predicate, so "
                               "removing the gate cannot change any reference"),
    corp_action_gate=dict(total_unresolved_observations_in_panel=ca_total,
                          events_with_unresolved_obs_in_window=len(hits),
                          reason="no CORPORATE_ACTION_UNRESOLVED observation falls inside any retained event window, "
                                 "so the truncation branch never fires"),
    price_clock_gate=dict(events_with_length_change=int((PC.n_dropped > 0).sum()),
                          events_with_mrl_change=int(PC.mrl_changed.sum()),
                          max_mrl_change=float((PC.mrl_all - PC.mrl_clock).abs().max()),
                          reason="invalid-clock observations extend the path but never contain the minimum return, "
                                 "so MRL is unchanged while observation support differs"),
    semantic_gate=dict(events_added=int(sem.events_added), events_removed=int(sem.events_removed),
                       median_mrl_delta=float(sem.mrl_median_delta),
                       note="widest gate: admits 25 records and drops 3, changing canonical roots and boundaries"),
    canonical_gate=dict(events_added=int(can.events_added), events_removed=int(can.events_removed),
                        median_mrl_delta=float(can.mrl_median_delta),
                        note="admits attachment-stage documents as separate events"),
    boundaries_gate=dict(events_added=int(bnd.events_added), events_removed=int(bnd.events_removed),
                         median_mrl_delta=float(bnd.mrl_median_delta),
                         note="restores the frozen historical session boundary; two events lose all support"),
)
rc.dump_json(diag, OUT / "gate_binding_diagnostics.json")
print(json.dumps(diag, indent=2))
print(PC[PC.n_dropped > 0].to_string())
print(ref.groupby(["reference_class", "valid_class"]).size().to_string())
