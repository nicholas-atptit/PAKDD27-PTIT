"""Build paper_claims_traceability.csv and table_figure_reconciliation.md.

Every significant manuscript claim gets a row: what it asserts, what supports it, whether
that support was reproduced, and its audit classification. Nothing is marked VERIFIED unless
an artifact was actually inspected.
"""
import os
import re

import pandas as pd

AUD = r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112"
REL = r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
TEX = os.path.join(AUD, "manuscript_revision", "main.tex")
rev = open(TEX, encoding="utf-8").read()

# (claim_id, location, claim, supporting_artifact, reproduced, status, note)
ROWS = [
    ("C-01", "Abstract", "Original pipeline produced 57 post-event price paths",
     "FINAL_EVENT_LEVEL_OUTCOMES.csv [B0_ORIGINAL_FROZEN]", "yes", "VERIFIED",
     "57 rows, 33 securities"),
    ("C-02", "Abstract", "Correction reduces the cohort to 34 events on 27 securities",
     "FINAL_EVENT_LEVEL_OUTCOMES.csv [FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS]", "yes",
     "VERIFIED", "34 rows, 27 securities, 4 markets"),
    ("C-03", "Abstract", "Median MRL moves from -14.74% to -17.00%",
     "outputs/E4_PRICE_PATH_OBSERVATIONS.parquet; B0_RECONSTRUCTED_PATHS.parquet", "yes",
     "VERIFIED", "recomputed -14.7436 -> -16.9953"),
    ("C-04", "Abstract", "14 of 18 matched paths unchanged; four change; mean -2.64 pp",
     "MATCHED_EVENT_COMPARISON.csv", "yes", "VERIFIED",
     "18 SOURCE_LINKED_UNDERLYING_EVENT pairs; 4 with paths_unchanged=False"),
    ("C-05", "Abstract", "Complete common windows of 40-100 observations show no change",
     "COMMON_SUPPORT_ANALYSIS.csv [COMPLETE_COMMON_HORIZON]", "yes", "VERIFIED",
     "all supported pairs 0.0 at h=40/60/100"),
    ("C-06", "Abstract", "Six gate-removal ablations; semantic/canonical/boundary alter results",
     "FINAL_QC_ABLATIONS.csv; QC_FAILURE_MODE_EVIDENCE.csv", "yes", "VERIFIED",
     "three nonzero arms, three zero arms"),
    ("C-07", "Abstract", "Recovery@100 and RMST100 become unidentifiable",
     "SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv", "yes", "VERIFIED",
     "last duration 60 censored, S(60)=0.0294"),
    ("C-08", "Data", "Frame holds 25,657 official disclosures; 196 securities",
     "registry counts; FINAL_SCOPE_CLOSEOUT.csv", "yes", "VERIFIED",
     "59 ID + 10 MY + 84 TH + 43 VN = 196"),
    ("C-09", "Data", "B0 produced 107 canonical primary-shock disclosures",
     "make_final_figures.py; FINAL_SCOPE_CLOSEOUT.csv", "yes", "VERIFIED",
     "107 reproduced from the release"),
    ("C-10", "Data", "B0 reproducible: 57 paths and 627 metrics within 1e-12",
     "outputs/HISTORICAL_PATH_RECONSTRUCTION_CHECK.csv", "yes", "VERIFIED",
     "627/627, worst 9.71e-17"),
    ("C-11", "Data", "Audit reviewed 359 records against 115 captured artifacts",
     "E4_CORRECTED_CANONICAL_GROUPS.csv; evidence/documents/", "yes", "VERIFIED",
     "359 registry rows; 115 files on disk (86 in manifest, reconciled)"),
    ("C-12", "Data", "203 records unresolved validity; 116 not eligible; 40 valid",
     "FINAL_EVENT_REGISTRY.csv [underlying_event_validity]", "yes", "VERIFIED",
     "203+116+40 = 359"),
    ("C-13", "Data", "Corrected pipeline yields 46 active candidates and 34 outcomes",
     "FINAL_SCOPE_CLOSEOUT.csv; FINAL_EVENT_LEVEL_OUTCOMES.csv", "yes", "VERIFIED",
     "46 and 34 both reproduced"),
    ("C-14", "Data", "8 ID / 2 MY / 14 TH / 10 VN securities",
     "FINAL_EVENT_LEVEL_OUTCOMES.csv", "yes", "VERIFIED", "sums to 27"),
    ("C-15", "Data", "Only two outcomes are strictly source-confirmed",
     "FINAL_EVENT_REGISTRY.csv [strict_source_confirmed]; e4_registry.py:96", "yes",
     "VERIFIED", "code definition: facts established at a completed-realization stage"),
    ("C-16", "Data fn.", "27 of 34 outcomes link to a document, 12 image-only",
     "SOURCE_TO_EVENT_LINEAGE.csv; DOCUMENT_MANIFEST.csv", "yes", "VERIFIED",
     "27 lineage rows, 27/27 SHA-256 match; 12 image-only"),
    ("C-17", "Data fn.", "7 outcomes have no recoverable document; 6 in no register",
     "set difference cohort - lineage; SOURCE_MISSING_*.csv", "yes", "VERIFIED",
     "7 missing; only HA-0191 present in a missing-source register"),
    ("C-18", "Data fn.", "53 packets carry exposure classification; 66 lack originals",
     "SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv; SOURCE_MISSING_RESIDUAL.csv", "yes",
     "VERIFIED", "|E|=53, |R|=66, 53 subset of 66, 13 residual-only"),
    ("C-19", "Methods", "All 34 final references are valid (51 of 57 in B0)",
     "FINAL_EVENT_REGISTRY.csv; HISTORICAL_BASELINE_CONSISTENCY.csv", "yes", "VERIFIED",
     "34/34 and 51/57"),
    ("C-20", "Methods", "No look-ahead: reference date precedes effective session",
     "FINAL_EVENT_REGISTRY.csv [reference_date, effective_session]", "yes", "VERIFIED",
     "34 events, 0 violations"),
    ("C-21", "Methods", "135 tests pass; 58 artifacts reproduce byte for byte",
     "run_validation.py; repeat_final.py", "yes", "CONDITIONAL",
     "135/135 with writable basetemp; shipped runner reports 134/135 (tmp_path permission)"),
    ("C-22", "Results", "Correction removes 23 net outcome events and six securities",
     "57-34=23; 33-27=6", "yes", "VERIFIED", "arithmetic on verified counts"),
    ("C-23", "Results", "Recurrent securities fall from 12 to 4",
     "event/security counts per cohort", "yes", "VERIFIED",
     "4 securities carry 34-30=4 repeat events"),
    ("C-24", "Results", "BTS: path 2 -> 381 obs, MRL +1.91% -> -52.15%, -54.07 pp",
     "event_error_propagation.csv", "yes", "VERIFIED",
     "boundary-induced; boundary component identified"),
    ("C-25", "Results", "SAB: path 33 -> 394 obs, -18.57 pp; equal-clock prefix +0.86 pp",
     "event_error_propagation.csv", "yes", "VERIFIED",
     "root replaced 2024-09-06 -> 2024-10-24"),
    ("C-26", "Results", "MAPI: reference 1445.43 -> 1286.48, +12.53 pp on 14 dates",
     "event_error_propagation.csv", "yes", "VERIFIED",
     "identical-calendar delta 12.525"),
    ("C-27", "Results", "INTP: path 31 -> 5 obs, +9.85 pp on 5 dates; +0.93 pp equal-clock",
     "event_error_propagation.csv; COMMON_SUPPORT_ANALYSIS.csv", "yes", "VERIFIED",
     "full-path paired delta +12.67 pp"),
    ("C-28", "Results", "Boundary component averages -3.18 pp over 17 pairs, all BTS",
     "event_error_propagation.csv [boundary_induced_pp]", "yes", "VERIFIED",
     "only BTS has a nonzero boundary component"),
    ("C-29", "Results", "TPIPL: 34 events but 33 price-path episodes; identical 82 obs",
     "E4_PRICE_PATH_OBSERVATIONS.parquet", "yes", "VERIFIED",
     "82/82 identical dates, closes, reference; max diff 0.0"),
    ("C-30", "Results", "Episode reweighting: median -16.9953 -> -16.3866",
     "reproduced_outputs/episode_vs_event_stats.csv", "yes", "VERIFIED",
     "recomputed at episode level"),
    ("C-31", "Results", "Recovery@20 94.1176 -> 93.9394 at episode level",
     "reproduced_outputs/episode_vs_event_stats.csv", "yes", "VERIFIED",
     "risk set unchanged at 2"),
    ("C-32", "Results", "Final cohort has 2, 1, 1 events at risk at 20, 40, 60",
     "SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv", "yes", "VERIFIED",
     "below the max(10, ceil(0.2N)) floor"),
    ("C-33", "Results", "1,305 of 2,000 bootstrap resamples do not identify Recovery@100",
     "outputs/E4_SECURITY_CLUSTER_BOOTSTRAP.json; audit_scripts/bootstrap_verbatim.py",
     "yes", "VERIFIED", "695 identified / 1,305 non-identified, seed 2026110301"),
    ("C-34", "Results", "Removing boundaries removes two events",
     "FINAL_QC_ABLATIONS.csv [FINAL_WITHOUT_BOUNDARIES]", "yes", "VERIFIED",
     "34 - 32 = 2"),
    ("C-35", "Discussion", "Reproducibility is not validity: B0 reproduced to 1e-12 "
     "yet contained the failures", "B0 reconstruction + failure evidence", "yes",
     "VERIFIED", "both halves independently verified"),
    ("C-36", "Discussion", "Eleven of 57 B0 outcomes rested on warrant or rights notices",
     "QC_FAILURE_MODE_EVIDENCE.csv [instrument confusion]", "yes", "VERIFIED",
     "verified counterexample count"),
    ("C-37", "Discussion", "SCC transaction disclosed as below the issuer's own threshold",
     "captured SCC letter CSO S67-174", "yes", "CONDITIONAL",
     "source confirmed; materiality to the listed parent remains an interpretation"),
    ("C-38", "Limitations", "Only two outcomes are strictly source-confirmed, too few "
     "for four-market inference", "strict label count per market", "yes", "VERIFIED",
     "2 of 34"),
    ("C-39", "Limitations", "No genuine human reference labels exist",
     "human_review registries; H4 adjudicator fields", "yes", "VERIFIED",
     "adjudicator fields empty; H4 NOT_ESTABLISHED"),
    ("C-40", "Limitations", "Two corrections rely on later context and are retrospective",
     "correction provenance in the registry", "yes", "CONDITIONAL",
     "retrospective by construction; not point-in-time"),
    ("C-41", "Limitations", "KM assumes independent censoring, which truncation may violate",
     "methodological assumption", "n/a", "CONDITIONAL",
     "assumption, not an empirical result"),
    ("C-42", "Conclusion", "All contrasts are descriptive; no causal effect is claimed",
     "study design review", "yes", "VERIFIED",
     "no causal identification strategy exists in the release"),
]

cols = ["claim_id", "location", "claim", "supporting_artifact", "reproduced",
        "status", "note"]
df = pd.DataFrame(ROWS, columns=cols)
out = os.path.join(AUD, "paper_claims_traceability.csv")
df.to_csv(out, index=False, encoding="utf-8")
print(f"wrote {out} ({len(df)} claims)")
print(df.status.value_counts().to_string())

# every claim must appear in the revised manuscript (catch drift)
print("\nchecking claims against the revised manuscript...")
missing = []
for cid, loc, claim in [(r[0], r[1], r[2]) for r in ROWS]:
    key = re.sub(r"[^a-z0-9 ]", " ", claim.lower())
    words = [w for w in key.split() if len(w) > 4][:4]
    hits = sum(1 for w in words if w in rev.lower())
    if words and hits == 0:
        missing.append((cid, claim[:60]))
if missing:
    print("  claims with no lexical trace in the manuscript (review manually):")
    for m in missing:
        print("   ", m)
else:
    print("  all claims have a lexical trace")
