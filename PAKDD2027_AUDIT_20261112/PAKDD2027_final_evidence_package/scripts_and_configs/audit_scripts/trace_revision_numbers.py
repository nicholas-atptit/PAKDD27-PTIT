"""Trace every number the revision added back to a sealed-release artifact.

Each entry must name the artifact and the exact field/row that produced the value.
Anything that cannot be traced is reported as UNTRACED and fails the check.
"""
import json
import os
import sys

import numpy as np
import pandas as pd

AUD = r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112"
REL = r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"

results = []


def check(token, claim, artifact, verify):
    """verify() -> (ok: bool, found_value: str)"""
    try:
        ok, found = verify()
    except Exception as e:                                    # noqa: BLE001
        ok, found = False, f"ERROR {e}"
    results.append(dict(token=token, claim=claim, artifact=artifact,
                        found=found, ok=ok))


# --- -16.3866 : episode-level median MRL -------------------------------------
def v_episode_median():
    d = pd.read_csv(os.path.join(AUD, "reproduced_outputs", "episode_vs_event_stats.csv"))
    d = d.set_index(d.columns[0])
    val = float(d.loc["mrl_median", "EPISODE_LEVEL_33"])
    return round(100 * val, 4) == -16.3866, f"{100*val:.4f} %"


check("-16.3866", "episode-level median MRL", "reproduced_outputs/episode_vs_event_stats.csv",
      v_episode_median)


# --- 0.93 : INTP equal-clock-prefix paired delta ------------------------------
def v_intp_prefix():
    p = os.path.join(REL, "MATCHED_EVENT_COMPARISON.csv")
    d = pd.read_csv(p)
    d = d[(d.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT") & (d.ticker == "INTP")]
    p2 = os.path.join(AUD, "logs", "phase3_propagation_v2.json")
    if os.path.exists(p2):
        j = json.load(open(p2, encoding="utf-8"))
        for case in j.get("cases", []):
            if case.get("ticker") == "INTP":
                v = case.get("equal_clock_prefix_delta_pp")
                if v is not None:
                    return round(float(v), 2) == 0.93, f"{v}"
    cs = pd.read_csv(os.path.join(REL, "COMMON_SUPPORT_ANALYSIS.csv"))
    cs = cs[(cs.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT") & (cs.ticker == "INTP")]
    row = cs[cs.design == "EQUAL_VALID_CLOCK_PREFIX"]
    v = 100 * float(row.paired_common_mrl_delta.iloc[0])
    return round(v, 2) == 0.93, f"{v:.4f}"


check("0.93", "INTP equal-clock-prefix delta (pp)",
      "COMMON_SUPPORT_ANALYSIS.csv [EQUAL_VALID_CLOCK_PREFIX, INTP]", v_intp_prefix)


# --- 82 : TPIPL shared observation count -------------------------------------
def v_tippl_n():
    obs = pd.read_parquet(os.path.join(REL, "outputs", "E4_PRICE_PATH_OBSERVATIONS.parquet"))
    f = obs[obs.condition == "E4_SOURCE_SUPPORTED_REMEDIATION"]
    ev = pd.read_csv(os.path.join(REL, "FINAL_EVENT_LEVEL_OUTCOMES.csv"))
    tp = ev[(ev.condition == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS") & (ev.ticker == "TPIPL")]
    dup = tp.analysis_episode_id.value_counts()
    ep = dup[dup > 1].index[0]
    ids = tp[tp.analysis_episode_id == ep].event_id.tolist()
    a = f[f.event_id == ids[0]].sort_values("date").reset_index(drop=True)
    b = f[f.event_id == ids[1]].sort_values("date").reset_index(drop=True)
    same_dates = bool((a.date.to_numpy() == b.date.to_numpy()).all())
    same_close = bool(np.allclose(a.analysis_close, b.analysis_close, rtol=0, atol=0))
    same_ref = bool((a.reference_price.to_numpy() == b.reference_price.to_numpy()).all())
    mx = float(np.max(np.abs(a.analysis_close.to_numpy() - b.analysis_close.to_numpy())))
    ok = len(a) == 82 and len(b) == 82 and same_dates and same_close and same_ref and mx == 0.0
    return ok, (f"n={len(a)}/{len(b)} same_dates={same_dates} same_close={same_close} "
                f"same_ref={same_ref} max|diff|={mx}")


check("82", "TPIPL shared price-path length", "outputs/E4_PRICE_PATH_OBSERVATIONS.parquet",
      v_tippl_n)


# --- 66 : residual missing-originals register --------------------------------
def v_residual():
    d = pd.read_csv(os.path.join(REL, "SOURCE_MISSING_RESIDUAL.csv"))
    n = len(d)
    return n == 66, f"rows={n}"


check("66", "packets lacking originals (residual register)",
      "SOURCE_MISSING_RESIDUAL.csv", v_residual)


# --- 2025 / 21 / 2559 / 2560 : TPIPL case numbers and notification date -------
def v_case_numbers():
    reg = pd.read_csv(os.path.join(REL, "FINAL_EVENT_REGISTRY.csv"))
    tp = reg[reg.ticker == "TPIPL"]
    aug = tp[tp.event_date.astype(str) == "2025-08-21"]
    heads = " || ".join(aug["headline"].astype(str).tolist())
    keys = sorted(aug["source_event_key"].dropna().astype(str).tolist())
    hits = {"1/2560": "1/2560" in heads, "4/2559": "4/2559" in heads,
            "6/2559": "6/2559" in heads}
    ok = all(hits.values()) and len(aug) == 2 and len(keys) == 2
    return ok, (f"{len(aug)} events on 2025-08-21; source_event_key={keys}; "
                f"case numbers in headline={hits}")


check("2559, 2560, 2025, 21", "TPIPL case numbers and notification date",
      "FINAL_EVENT_REGISTRY.csv [TPIPL]", v_case_numbers)


# --- 256 : SHA-256 in the footnote -------------------------------------------
def v_sha():
    j = json.load(open(os.path.join(AUD, "logs", "p2_input_integrity.json"), encoding="utf-8"))
    n = j.get("n_inputs")
    mism = j.get("mismatches", [])
    return (n == 14 and len(mism) == 0), f"n_inputs={n}, mismatches={len(mism)}"


check("256", "SHA-256 verification method", "logs/p2_input_integrity.json", v_sha)


# -----------------------------------------------------------------------------
print("=== PROVENANCE OF NUMBERS ADDED BY THE REVISION ===\n")
bad = 0
for r in results:
    flag = "OK  " if r["ok"] else "FAIL"
    if not r["ok"]:
        bad += 1
    print(f"[{flag}] {r['token']:<18} {r['claim']}")
    print(f"        artifact: {r['artifact']}")
    print(f"        found   : {r['found']}\n")

print(f"{len(results)-bad}/{len(results)} added numbers traced to artifacts")
json.dump(results, open(os.path.join(AUD, "logs", "revision_number_provenance.json"), "w",
                        encoding="utf-8"), indent=2, default=str)
sys.exit(0 if bad == 0 else 1)
