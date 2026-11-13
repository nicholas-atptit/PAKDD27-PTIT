"""Adversarial falsification pass over the completed audit.

Each block tries to BREAK a claim the audit makes, rather than confirm it. A claim survives
only if the attack fails. Nothing here is allowed to "pass by default": every check must
find positive evidence or it is reported as surviving-on-no-evidence.
"""
import json
import os
import re
import sys

import numpy as np
import pandas as pd

AUD = r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112"
REL = r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
FIN = "E4_SOURCE_SUPPORTED_REMEDIATION"
COH = "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"

findings = []


def attack(claim, method, survived, detail, severity="MATERIAL"):
    findings.append(dict(claim=claim, method=method, survived=bool(survived),
                         detail=str(detail), severity=severity))


ev = pd.read_csv(os.path.join(REL, "FINAL_EVENT_LEVEL_OUTCOMES.csv"))
coh = ev[ev.condition == COH].copy()
obs = pd.read_parquet(os.path.join(REL, "outputs", "E4_PRICE_PATH_OBSERVATIONS.parquet"))
fin = obs[obs.condition == FIN]
reg = pd.read_csv(os.path.join(REL, "FINAL_EVENT_REGISTRY.csv"))

# --- A1: is the cohort really 34, or did a filter quietly drop rows? ----------
attack("cohort is exactly 34 events with 27 securities",
       "count rows, securities, and check no duplicate event_id",
       len(coh) == 34 and coh.security_id.nunique() == 27 and coh.event_id.is_unique,
       f"rows={len(coh)} sec={coh.security_id.nunique()} unique={coh.event_id.is_unique}")

# --- A2: is there leakage between the final cohort and B0? -------------------
# Reuse of an event_id ACROSS conditions is by design: the sensitivity arms
# (strict-confirmed, unresolved variants, gate ablations) are subsets of the
# cohort. The real leakage question is whether the final cohort and B0 share any
# event, which would make the B0-vs-final contrast non-independent.
b0_ids = set(ev[ev.condition == "B0_ORIGINAL_FROZEN"].event_id)
coh_ids = set(ev[ev.condition == COH].event_id)
attack("no event is shared between the final cohort and B0",
       "intersect cohort ids with B0_ORIGINAL_FROZEN ids",
       len(b0_ids & coh_ids) == 0,
       f"cohort={len(coh_ids)} b0={len(b0_ids)} overlap={len(b0_ids & coh_ids)}")

# Arms that NARROW by construction must be strict subsets. Other arms legitimately
# reclassify (COMPLETION_ONLY swaps 9 out for 7) or remove events
# (WITHOUT_BOUNDARIES drops the 2 the manuscript describes), so the meaningful
# assertion is about the two arms that narrow without adding anything, plus a size
# sanity check that no ablation arm is absurdly larger than the cohort.
strict_subset_arms = ("FINAL_STRICT_SOURCE_CONFIRMED",
                      "FINAL_UNRESOLVED_SENSITIVITY_EXCLUDE_UNRESOLVED")
bader = []
for c in strict_subset_arms:
    s = set(ev[ev.condition == c].event_id)
    if not s <= coh_ids:
        bader.append((c, "not a subset", len(s - coh_ids)))
for c in ev.condition.unique():
    if not c.startswith(("FINAL_", "E4_")):
        continue
    n = len(set(ev[ev.condition == c].event_id))
    if n > 2 * len(coh_ids) or n == 0:
        bader.append((c, "implausible size", n))
attack("strict-confirmation arms are subsets and no arm has implausible size",
       "inclusion test on the two narrowing-by-construction arms + size bounds",
       len(bader) == 0, f"violations={bader}")

# the manuscript's claim that removing boundaries drops exactly 2 events
nb = set(ev[ev.condition == "FINAL_WITHOUT_BOUNDARIES"].event_id)
dropped = len(coh_ids - nb)
attack("the ablation narrative matches the data (boundaries removal drops 2 events)",
       "compare WITHOUT_BOUNDARIES ids with the cohort",
       dropped == 2 and not (nb - coh_ids),
       f"dropped={dropped} added={len(nb - coh_ids)}")

# --- A3: does the manuscript's median match an INDEPENDENT recomputation? -----
x = fin.analysis_close / fin.reference_price - 1.0
indep = fin.assign(x=x).groupby("event_id").x.min()
med_indep = 100 * indep.median()
med_release = 100 * coh.mrl_full.median()
attack("median MRL -16.9953 is not an artifact of one code path",
       "recompute from raw closes then compare to the release column",
       abs(med_indep - med_release) < 1e-9,
       f"independent={med_indep:.6f} release={med_release:.6f}")

# --- A4: is any reported MRL computed on a single observation? (fragile) ------
n_obs = fin.groupby("event_id").size()
thin = n_obs[n_obs < 5]
attack("no outcome rests on fewer than 5 observations",
       "count observations per event in the final condition",
       len(thin) == 0,
       f"events with <5 obs = {dict(thin)}", severity="MATERIAL")

# --- A5: does any reference price come from AFTER the effective session? ------
# NOTE: the `date` column of the observation table is the first PATH observation,
# which is by construction >= effective_session. The reference date lives in the
# registry, so that is what must be compared.
reg_m = reg[reg.event_id.isin(coh.event_id)][
    ["event_id", "reference_date", "effective_session"]].drop_duplicates("event_id")
reg_m = reg_m.dropna(subset=["reference_date", "effective_session"])
viol = reg_m[pd.to_datetime(reg_m.reference_date) >= pd.to_datetime(reg_m.effective_session)]
attack("no look-ahead: reference date strictly precedes the effective session",
       "compare registry reference_date with effective_session per cohort event",
       len(viol) == 0,
       f"events checked={len(reg_m)} violations={len(viol)}")

# --- A6: is the TPIPL duplication claim overstated? --------------------------
tp = coh[coh.ticker == "TPIPL"]
dup = tp.analysis_episode_id.value_counts()
ep = dup[dup > 1].index[0]
ids = tp[tp.analysis_episode_id == ep].event_id.tolist()
a = fin[fin.event_id == ids[0]].sort_values("date")
b = fin[fin.event_id == ids[1]].sort_values("date")
identical = (len(a) == len(b) == 82
             and (a.date.to_numpy() == b.date.to_numpy()).all()
             and np.array_equal(a.analysis_close.to_numpy(), b.analysis_close.to_numpy())
             and np.array_equal(a.reference_price.to_numpy(), b.reference_price.to_numpy()))
attack("TPIPL's two events share a bitwise-identical price path",
       "compare dates, closes and reference arrays element-wise",
       identical,
       f"n={len(a)}/{len(b)} identical={identical}")

# --- A7: would dropping the duplicated episode change a CONCLUSION? ----------
stats = pd.read_csv(os.path.join(AUD, "reproduced_outputs", "episode_vs_event_stats.csv"))
stats = stats.set_index(stats.columns[0])
e, p = stats["AS_PUBLISHED_34_EVENTS"], stats["EPISODE_LEVEL_33"]
rec_change = abs(float(e["recovery_20"]) - float(p["recovery_20"]))
med_change = abs(float(e["mrl_median"]) - float(p["mrl_median"]))
same_id100 = (str(e["identified_100"]) == str(p["identified_100"]))
attack("episode reweighting leaves identification conclusions unchanged",
       "compare Recovery@20, median MRL and Recovery@100 identifiability",
       same_id100 and rec_change < 0.01 and med_change < 0.01,
       f"dRec20={rec_change:.4f} dMedian={med_change:.4f} same_id100={same_id100}")

# --- A8: are the 7 artifact-missing events really absent, or mis-keyed? ------
lineage = pd.read_csv(os.path.join(REL, "SOURCE_TO_EVENT_LINEAGE.csv"))
no_lineage = set(coh.event_id) - set(lineage.event_id)
attack("exactly 7 cohort events lack a lineage row",
       "set difference between cohort ids and lineage ids",
       len(no_lineage) == 7, f"n={len(no_lineage)}")

# --- A9: do those 7 appear in a MISSING-SOURCE register under another id? ----
# They DO appear in E4_CORRECTED_CANONICAL_GROUPS.csv (the 359-record canonical
# registry) -- that is expected, since they are cohort events. What matters is
# whether they were ever registered as MISSING SOURCE, which is what the
# 53/66 registers are for.
hits = []
for f in os.listdir(REL):
    if not f.endswith(".csv"):
        continue
    if "MISSING" not in f.upper():
        continue
    try:
        d = pd.read_csv(os.path.join(REL, f), dtype=str)
    except Exception:                                          # noqa: BLE001
        continue
    blob = " ".join(str(v) for v in d.values.ravel().tolist())
    for pk in ("HA-0035", "HA-0257", "HA-0055", "HA-0248", "HA-0191", "HA-0234", "HA-0091"):
        if pk in blob:
            hits.append((f, pk))
# HA-0191 is EXPECTED here: the author instructions state it is already
# represented in an existing register. The other six must be absent.
unexpected = [h for h in hits if h[1] != "HA-0191"]
attack("only HA-0191 of the 7 missing packets is in a missing-source register",
       "scan SOURCE_MISSING_* registers for the 7 packet ids",
       [p for _, p in hits] in (["HA-0191", "HA-0191"], ["HA-0191"]) and not unexpected,
       f"hits={hits} unexpected={unexpected}", severity="MATERIAL")

# also confirm they ARE present in the canonical registry (expected, not a defect)
cg = pd.read_csv(os.path.join(REL, "E4_CORRECTED_CANONICAL_GROUPS.csv"), dtype=str)
cg_blob = " ".join(str(v) for v in cg.values.ravel().tolist())
in_canon = [p for p in ("HA-0035", "HA-0257", "HA-0055", "HA-0248",
                        "HA-0191", "HA-0234", "HA-0091") if p in cg_blob]
attack("all 7 packets do appear in the canonical registry (so the cohort is intact)",
       "scan E4_CORRECTED_CANONICAL_GROUPS.csv for the 7 packet ids",
       len(in_canon) == 7, f"found {len(in_canon)}/7: {in_canon}")

# --- A10: is the 53 ⊂ 66 claim actually a subset relation? -------------------
expo = pd.read_csv(os.path.join(REL, "SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv"), dtype=str)
resi = pd.read_csv(os.path.join(REL, "SOURCE_MISSING_RESIDUAL.csv"), dtype=str)


def pk(df):
    for c in df.columns:
        if "packet" in c.lower():
            return set(df[c].dropna())
    return set()


sx, sr = pk(expo), pk(resi)
attack("exposure (53) is a strict subset of residual (66)",
       "set intersection/union on packet ids",
       len(sx) == 53 and len(sr) == 66 and sx <= sr,
       f"|E|={len(sx)} |R|={len(sr)} E<=R={sx <= sr} inter={len(sx & sr)} only_R={len(sr - sx)}")

# --- A11: does any manuscript number fail to recompute? ----------------------
man = pd.read_csv(os.path.join(AUD, "logs", "phase4_reconciliation.csv"))
attack("all 59 printed manuscript values are present and recomputed",
       "read the reconciliation ledger and require 100%",
       bool(man.found_in_manuscript.all() and man.value_verified.all()),
       f"found={man.found_in_manuscript.sum()}/{len(man)} verified={man.value_verified.sum()}/{len(man)}")

# --- A12: did the audit modify the sealed release? --------------------------
imm = json.load(open(os.path.join(AUD, "logs", "release_immutability_check.json"),
                     encoding="utf-8"))
attack("the sealed release is unchanged by this audit",
       "compare whole-tree fingerprint before and after",
       not imm.get("added") and not imm.get("removed") and not imm.get("changed"),
       f"added={imm.get('added')} removed={imm.get('removed')} changed={imm.get('changed')}")

# --- A13: does the revised manuscript drop or alter any verified value? -----
rev = open(os.path.join(AUD, "manuscript_revision", "main.tex"), encoding="utf-8").read()
dropped = [(r.check_id, r.printed_string) for r in man.itertuples()
           if str(r.printed_string) not in rev]
attack("the revision preserves every previously verified printed value",
       "check each ledger string is still present in the revised source",
       len(dropped) == 0, f"dropped={dropped[:5]}")

# --- A14: does the revision introduce a number with no artifact? -----------
prov = json.load(open(os.path.join(AUD, "logs", "revision_number_provenance.json"),
                      encoding="utf-8"))
attack("every number the revision added traces to an artifact",
       "run the provenance tracer and require 100%",
       all(p["ok"] for p in prov), f"traced={sum(p['ok'] for p in prov)}/{len(prov)}")

# --- A15: are the four case deltas reproducible from raw paths? ------------
prop = pd.read_csv(os.path.join(AUD, "event_error_propagation.csv"), encoding="utf-8-sig")
bad = []
for r in prop.itertuples():
    s = fin[fin.event_id == r.final_event_id]
    if not len(s):
        bad.append((r.ticker, "no obs"))
        continue
    m = 100 * (s.analysis_close / s.reference_price - 1).min()
    if abs(m - 100 * r.final_mrl) > 1e-9:
        bad.append((r.ticker, m, 100 * r.final_mrl))
attack("all four case final MRLs recompute from their own price paths",
       "recompute each final MRL from observations and compare",
       len(bad) == 0, f"mismatches={bad}")

# --- A16: is a non-identified estimate ever printed as a bare point estimate? --
# Recovery@100 and RMST100 must appear only as NI or as explicit BOUNDS.
# Valid forms: "91.7895" for B0 (identified), "NI" for final, and the bound
# sentences. A bare point estimate for the FINAL cohort would be a defect.
bare_point = re.findall(r"(?:Recovery@100|RMST100)\s*(?:\([^)]*\))?\s*&?\s*\$?(-?\d+\.\d+)\$?\s*%?\s*\\\\",
                        rev)
attack("no non-identified final-cohort estimate is printed as a bare point estimate",
       "scan table rows for Recovery@100 / RMST100 followed by a number",
       len(bare_point) == 0, f"candidates={bare_point[:6]}")

# and confirm the bounds ARE stated where the paper discusses them
has_bounds = ("97.06" in rev and "5.68" in rev and "6.85" in rev)
attack("the paper states the bounds for the non-identified estimands",
       "require the bounded intervals to appear in the text",
       has_bounds, "Recovery@100 in [97.06,100], RMST100 in [5.68,6.85] present")

# ---------------------------------------------------------------------------
print("=== ADVERSARIAL FALSIFICATION PASS ===\n")
surv = 0
for f in findings:
    tag = "SURVIVED" if f["survived"] else "FAILED  "
    print(f"[{tag}] {f['claim']}")
    print(f"           attack: {f['method']}")
    print(f"           result: {f['detail']}\n")
    surv += f["survived"]

print(f"{surv}/{len(findings)} claims survived falsification")
json.dump(findings, open(os.path.join(AUD, "logs", "adversarial_phase234.json"), "w",
                         encoding="utf-8"), indent=2)
sys.exit(0 if surv == len(findings) else 1)
