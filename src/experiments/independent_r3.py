"""R3 - Evidence-quality sensitivity, independently implemented.

Two things are done and kept apart:

1. REPRODUCTION. The prior R3 populations are rebuilt with an independent implementation of
   every estimator, from the event-level inputs, using the *same evidence instrument* the
   prior run used (the Phase-1 audit ledger). Any difference here is an implementation
   difference, and the tolerance is 1e-12.

2. REVISION. The same populations are rebuilt with the improved instrument from the later
   full-document re-read (11 previously unread scans), which classifies events differently.
   Differences here are instrument differences and are reported, never forced to agree.

No project module is imported; KM and RMST are implemented with a different algorithm from
the R2 script (cumulative products over sorted event times, not a loop over risk sets).
"""
from __future__ import annotations

# --------------------------------------------------------------------------- #
# Containerisation shim. Added by scripts/port_experiments.py.
# The experiment logic below is byte-identical to the executed original; only the
# absolute Windows path literals are resolved through the environment so the same
# script runs from an authorised read-only mount inside the container.
# --------------------------------------------------------------------------- #
import os as _os
from pathlib import Path as _Path

REPO = _Path(_os.environ.get("VDQ_REPOSITORY") or r"K:/VSEF NEW PAPER")
RELEASE = _Path(_os.environ.get("VDQ_RELEASE") or REPO / "paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
RWORK = _Path(_os.environ.get("VDQ_ROBUSTNESS_WORK") or r"K:/PAKDD27_ROBUSTNESS_20261113")
FINAL_WORK = _Path(_os.environ.get("VDQ_FINAL_WORK") or RWORK)
AUDIT_LEDGER = _Path(_os.environ.get("VDQ_AUDIT_LEDGER") or REPO / "PAKDD2027_AUDIT_20261112/logs/event_audit_full.csv")
RELEASE_SCRIPTS = RELEASE / "scripts"
# --------------------------------------------------------------------------- #

import hashlib
import json
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REL = Path(str(RELEASE))
OLD_AUDIT = Path(str(AUDIT_LEDGER))
NEW_AUDIT = Path(str(RWORK / "source_audit/event_evidence_ledger.csv"))
PRIOR_R3 = Path(str(RWORK / "robustness/evidence_quality_scenarios.csv"))
W = Path(str(FINAL_WORK))
OUT = W / "R3"
OUT.mkdir(parents=True, exist_ok=True)
H = (20, 40, 60, 100)
CLOCK = {"VALID_TRADED_OBSERVATION", "VALID_MARKET_OBSERVATION_WITH_LIMITED_EVIDENCE"}
COND = "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"
REPS, SEED, TOL = 2000, 2026110301, 1e-12


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1048576), b""):
            h.update(b)
    return h.hexdigest()


INPUTS = dict(panel=REL / "E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet",
              cohort=REL / "FINAL_ANALYTICAL_COHORT.parquet",
              outcomes=REL / "FINAL_EVENT_LEVEL_OUTCOMES.csv",
              old_audit=OLD_AUDIT, new_audit=NEW_AUDIT, prior_r3=PRIOR_R3)
HASHES = {k: sha(p) for k, p in INPUTS.items()}

# ------------------------------------------------------------------ estimators
def survivor(durations, events):
    """S(t) by cumulative product over sorted event times.

    Different algorithm from R2's risk-set loop: counts are accumulated with bincount and
    the product is taken vectorised.
    """
    d = np.asarray(durations, float)
    e = np.asarray(events, bool).astype(int)
    times, counts = np.unique(d, return_counts=True)
    deaths = np.bincount(np.searchsorted(times, d[e == 1]), minlength=len(times))
    at_risk = len(d) - np.concatenate([[0], np.cumsum(counts)[:-1]])
    with np.errstate(divide="ignore", invalid="ignore"):
        factors = np.where(deaths > 0, 1.0 - deaths / at_risk, 1.0)
    S = np.cumprod(factors)
    return times, S, at_risk, deaths


def S_at(times, S, h):
    idx = np.searchsorted(times, h, side="right") - 1
    return 1.0 if idx < 0 else float(S[idx])


def is_identified(times, S, h):
    return bool(h <= times[-1] or S[-1] == 0.0)


def rmst(times, S, tau):
    t = np.concatenate([[0.0], times])
    s = np.concatenate([[1.0], S])
    widths = np.diff(np.minimum(t, tau))
    return float(np.sum(s[:-1] * np.clip(widths, 0, None)))


def metrics(df, label, instrument, note):
    d = np.asarray(df.duration, float)
    e = np.asarray(df.recovered, bool)
    times, S, at_risk, deaths = survivor(d, e)
    row = dict(scenario=label, instrument=instrument, note=note,
               n=len(df), securities=int(df.security_id.nunique()),
               episodes=int(df.episode_key.nunique()),
               events=";".join(sorted(df.event_id)),
               mrl_mean=float(df.mrl_full.mean()), mrl_median=float(df.mrl_full.median()),
               mrl_q25=float(df.mrl_full.quantile(.25)), mrl_q75=float(df.mrl_full.quantile(.75)),
               mrl_min=float(df.mrl_full.min()), mrl_max=float(df.mrl_full.max()),
               mrl_sd=float(df.mrl_full.std(ddof=1)) if len(df) > 1 else np.nan,
               recoveries=int(e.sum()), censored=int((~e).sum()),
               censored_next_shock=int((df.censor == "NEXT_PRIMARY_SHOCK").sum()),
               censored_admin=int((df.censor == "ADMINISTRATIVE_END").sum()),
               path_obs_total=int(df.path_n.sum()), duration_median=float(np.median(d)),
               t_max=float(times[-1]), S_at_t_max=float(S[-1]))
    for h in H:
        ok = is_identified(times, S, h)
        row[f"rec_{h}"] = (1 - S_at(times, S, h)) if ok else np.nan
        row[f"rec_{h}_identified"] = bool(ok)
        row[f"rec_{h}_bound_lo"] = (1 - S_at(times, S, h)) if ok else 1 - float(S[-1])
        row[f"risk_{h}"] = int((d >= h).sum())
        row[f"rmst_{h}"] = rmst(times, S, h) if ok else np.nan
        if ok:
            lo = 1 - (1 - S_at(times, S, h))
            row[f"rec_{h}_ci_lo"] = float("nan")
            row[f"rec_{h}_ci_hi"] = float("nan")
    return row


def cluster_boot(df, horizon=20):
    """Security-cluster bootstrap, resampling securities."""
    rng = np.random.default_rng(SEED)
    groups = {s: g for s, g in df.groupby("security_id")}
    keys = sorted(groups)
    med, rec, skipped = [], [], 0
    draws = []
    for _ in range(REPS):
        pick = rng.choice(keys, len(keys), replace=True)
        draw = pd.concat([groups[k] for k in pick], ignore_index=True)
        med.append(float(draw.mrl_full.median()))
        t, S, _, _ = survivor(draw.duration, draw.recovered)
        if is_identified(t, S, horizon):
            v = 1 - S_at(t, S, horizon)
            rec.append(v)
        else:
            skipped += 1
            v = np.nan
        draws.append(dict(mrl_median=med[-1], rec_horizon=v, horizon=horizon))
    q = lambda a: (float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))) if len(a) else (np.nan, np.nan)
    return dict(clusters=len(keys), reps=REPS, seed=SEED,
                mrl_ci=q(med), rec_ci=q(rec), rec_not_identified=skipped,
                rec_valid=len(rec)), pd.DataFrame(draws)


# ------------------------------------------------------------------ data
panel = pd.read_parquet(INPUTS["panel"])
panel["date"] = pd.to_datetime(panel["date"])
cohort = pd.read_parquet(INPUTS["cohort"])
for c in ("effective_session", "boundary", "reference_date"):
    cohort[c] = pd.to_datetime(cohort[c])
cof = cohort[cohort.condition == COND].set_index("event_id")

out = pd.read_csv(INPUTS["outcomes"])
out = out[out.condition == COND].copy()
out["recovered"] = out.recovered.astype(str).str.lower().eq("true")
for c in ("first_date", "last_date", "boundary"):
    out[c] = pd.to_datetime(out[c])

old = pd.read_csv(OLD_AUDIT).set_index("event_id")
new = pd.read_csv(NEW_AUDIT, dtype=str, keep_default_na=False).set_index("event_id")

rows = []
for r in out.itertuples():
    c = cof.loc[r.event_id]
    rows.append(dict(event_id=r.event_id, ticker=r.ticker, security_id=r.security_id,
                     c_full=r.c_full, duration=r.duration, recovered=r.recovered,
                     censor=r.censor, mrl_full=r.mrl_full, t_bottom=r.t_bottom,
                     rec_obs=r.rec_obs, reference_price=r.reference_price,
                     effective_session=c.effective_session, boundary=c.boundary,
                     reference_date=c.reference_date,
                     validity=c.underlying_event_validity,
                     strict=bool(c.strict_source_confirmed),
                     old_class=old.evidence_class.get(r.event_id, ""),
                     new_class=new.evidence_classification.get(r.event_id, ""),
                     new_read_method=new.read_method.get(r.event_id, ""),
                     first_date=r.first_date, last_date=r.last_date))
ev = pd.DataFrame(rows)
ev["path_n"] = ev.c_full
sig = ev.apply(lambda r: (r.security_id, int(r.c_full), str(r.first_date), str(r.last_date)), axis=1)
ev["episode_key"] = sig

# ------------------------------------------------------------------ scenarios
SC = {}

# --- reproduction instrument: the Phase-1 audit ledger
SC["R_E0_FULL_34"] = (ev, "PHASE1_AUDIT", "full original cohort")
SC["R_E1_HISTORICAL_VALID"] = (ev[ev.validity == "VALID"], "PHASE1_AUDIT", "pipeline axis VALID")
SC["R_E2_STRICT_CONFIRMED"] = (ev[ev.strict], "PHASE1_AUDIT", "release strict_source_confirmed flag")
SC["R_E3_CONFIRMED_PLUS_SUPPORTED"] = (
    ev[ev.old_class.isin(["SOURCE_CONFIRMED",
                          "SOURCE_SUPPORTED_INTERPRETATION_SOURCE_READABLE",
                          "SOURCE_SUPPORTED_INTERPRETATION_SOURCE_RERENDERED_VERIFIED"])],
    "PHASE1_AUDIT", "confirmed + source-supported reading")
SC["R_E4_EXCLUDE_CONTRADICTED"] = (ev[ev.ticker != "SCC"], "PHASE1_AUDIT", "exclude SCC (only contradiction known then)")
SC["R_E5_EXCLUDE_UNRESOLVED"] = (ev[ev.old_class != "SOURCE_ARTIFACT_MISSING"], "PHASE1_AUDIT",
                                 "exclude events with no recoverable artifact")
SC["R_E6_EVENT_WEIGHTED"] = (ev, "PHASE1_AUDIT", "event-weighted (same as E0 by construction)")
SC["R_E6_EPISODE_WEIGHTED"] = (ev.drop_duplicates("episode_key"), "PHASE1_AUDIT", "identical paths collapsed")

# --- revision instrument: full-document re-read of all 34 artifacts
SC["N_E0_FULL_34"] = (ev, "FULL_RE_READ", "full original cohort")
SC["N_E2_SOURCE_CONFIRMED"] = (ev[ev.new_class == "SOURCE_CONFIRMED"], "FULL_RE_READ",
                               "audit SOURCE_CONFIRMED (document read, transaction established)")
SC["N_E3_CONFIRMED_PLUS_PARTIAL"] = (ev[ev.new_class.isin(["SOURCE_CONFIRMED", "PARTIALLY_VERIFIED"])],
                                     "FULL_RE_READ", "confirmed + partially verified")
SC["N_E4_EXCLUDE_CONTRADICTED"] = (ev[~ev.new_class.eq("CONTRADICTED")], "FULL_RE_READ",
                                   "exclude the two filings that deny disclosure was required")
SC["N_E5_EXCLUDE_UNRESOLVED"] = (ev[ev.new_class != "UNRESOLVED"], "FULL_RE_READ",
                                 "exclude events with unresolved underlying validity")

res = pd.DataFrame([metrics(df, k, inst, note) for k, (df, inst, note) in SC.items()])

# ------------------------------------------------------------------ membership ledger
mem = []
for k, (df, inst, note) in SC.items():
    keep = set(df.event_id)
    for r in ev.itertuples():
        mem.append(dict(scenario=k, instrument=inst, event_id=r.event_id, ticker=r.ticker,
                        included=r.event_id in keep, old_class=r.old_class,
                        new_class=r.new_class, validity=r.validity, strict=r.strict,
                        exclusion_reason="" if r.event_id in keep else "EXCLUDED_BY_SCENARIO_RULE"))
MEM = pd.DataFrame(mem)

# ------------------------------------------------------------------ bootstrap
boot_rows, draw_frames = [], []
for k in ("R_E0_FULL_34", "R_E1_HISTORICAL_VALID", "R_E3_CONFIRMED_PLUS_SUPPORTED",
          "R_E5_EXCLUDE_UNRESOLVED", "N_E0_FULL_34", "N_E2_SOURCE_CONFIRMED",
          "N_E3_CONFIRMED_PLUS_PARTIAL", "N_E4_EXCLUDE_CONTRADICTED", "N_E5_EXCLUDE_UNRESOLVED"):
    df = SC[k][0]
    if df.security_id.nunique() < 5:
        boot_rows.append(dict(scenario=k, clusters=int(df.security_id.nunique()), reps=0,
                              status="NOT_IDENTIFIED_INSUFFICIENT_CLUSTERS"))
        continue
    b, draws = cluster_boot(df)
    draws["scenario"] = k
    draw_frames.append(draws)
    boot_rows.append(dict(scenario=k, clusters=b["clusters"], reps=b["reps"], seed=b["seed"],
                          mrl_ci_lo=b["mrl_ci"][0], mrl_ci_hi=b["mrl_ci"][1],
                          rec20_ci_lo=b["rec_ci"][0], rec20_ci_hi=b["rec_ci"][1],
                          rec20_valid_draws=b["rec_valid"], rec20_not_identified=b["rec_not_identified"],
                          status="BOOTSTRAP_COMPLETED"))
BOOT = pd.DataFrame(boot_rows)

# ------------------------------------------------------------------ reconciliation
prior = pd.read_csv(PRIOR_R3).set_index("scenario")
PAIRS = [("E0_ORIGINAL_34", "R_E0_FULL_34"), ("E1_HISTORICAL_VALID_ONLY", "R_E1_HISTORICAL_VALID"),
         ("E2_SOURCE_CONFIRMED_ONLY", "R_E2_STRICT_CONFIRMED"),
         ("E3_CONFIRMED_PLUS_SUPPORTED", "R_E3_CONFIRMED_PLUS_SUPPORTED"),
         ("E4_EXCLUDE_CONTRADICTED", "R_E4_EXCLUDE_CONTRADICTED"),
         ("E5_EXCLUDE_UNRESOLVED", "R_E5_EXCLUDE_UNRESOLVED"),
         ("E6_EVENT_WEIGHTED", "R_E6_EVENT_WEIGHTED"),
         ("E6_EPISODE_WEIGHTED", "R_E6_EPISODE_WEIGHTED")]
FIELDS = [("n", "n"), ("n_securities", "securities"), ("mrl_full_median", "mrl_median"),
          ("mrl_full_mean", "mrl_mean"), ("mrl_full_q25", "mrl_q25"),
          ("mrl_full_q75", "mrl_q75"),
          ("km_rec_20", "rec_20"), ("km_rec_40", "rec_40"), ("km_rec_60", "rec_60"),
          ("km_rec_100", "rec_100"), ("rmst20", "rmst_20"), ("rmst60", "rmst_60"),
          ("censored", "censored")]
recon = []
for old_name, new_name in PAIRS:
    if old_name not in prior.index:
        recon.append(dict(prior_scenario=old_name, reproduced_scenario=new_name, field="ALL",
                          prior_value=np.nan, reproduced_value=np.nan, difference=np.nan,
                          tolerance=TOL, status="PRIOR_MISSING"))
        continue
    prow = prior.loc[old_name]
    nrow = res.set_index("scenario").loc[new_name]
    for pfield, nfield in FIELDS:
        pv = pd.to_numeric(prow.get(pfield), errors="coerce")
        nv = pd.to_numeric(nrow.get(nfield), errors="coerce")
        if pd.isna(pv) and pd.isna(nv):
            status, diff = "BOTH_NOT_IDENTIFIED", 0.0
        elif pd.isna(pv) or pd.isna(nv):
            status, diff = "NOT_COMPARABLE", np.nan
        else:
            diff = abs(float(pv) - float(nv))
            status = "PASS" if diff <= TOL else "FAIL"
        recon.append(dict(prior_scenario=old_name, reproduced_scenario=new_name, field=pfield,
                          prior_value=pv, reproduced_value=nv, difference=diff,
                          tolerance=TOL, status=status))
REC = pd.DataFrame(recon)

# ------------------------------------------------------------------ write
res.to_csv(OUT / "evidence_quality_independent_results.csv", index=False, encoding="utf-8-sig")
MEM.to_csv(OUT / "evidence_quality_membership.csv", index=False, encoding="utf-8-sig")
REC.to_csv(OUT / "independent_reconciliation.csv", index=False, encoding="utf-8-sig")
BOOT.to_csv(OUT / "bootstrap_summary.csv", index=False, encoding="utf-8-sig")
pd.concat(draw_frames, ignore_index=True).to_csv(OUT / "bootstrap_distributions.csv", index=False,
                                                 encoding="utf-8-sig")

with pd.ExcelWriter(OUT / "evidence_quality_independent_results.xlsx", engine="openpyxl") as xw:
    res.drop(columns=["events"]).to_excel(xw, sheet_name="scenario_results", index=False)
    REC.to_excel(xw, sheet_name="reconciliation", index=False)
    BOOT.to_excel(xw, sheet_name="bootstrap", index=False)
    MEM.pivot_table(index=["event_id", "ticker", "old_class", "new_class"], columns="scenario",
                    values="included", aggfunc="first").reset_index().to_excel(
        xw, sheet_name="membership", index=False)

(OUT / "run_metadata.json").write_text(json.dumps(
    dict(inputs={k: dict(path=str(p), sha256=HASHES[k]) for k, p in INPUTS.items()},
         python=sys.version.split()[0], platform=platform.platform(),
         numpy=np.__version__, pandas=pd.__version__,
         estimator="vectorised cumulative-product KM; exact-rectangle RMST",
         tolerance=TOL, reps=REPS, seed=SEED), indent=2, default=str), encoding="utf-8")

print(res[["scenario", "instrument", "n", "securities", "mrl_median", "rec_20", "rec_100"]].to_string())
print()
print(REC.status.value_counts().to_string())
print()
bad = REC[REC.status == "FAIL"]
print("FAIL rows:", len(bad))
if len(bad):
    print(bad.to_string())
print()
print(BOOT[["scenario", "clusters", "mrl_ci_lo", "mrl_ci_hi", "status"]].to_string())
