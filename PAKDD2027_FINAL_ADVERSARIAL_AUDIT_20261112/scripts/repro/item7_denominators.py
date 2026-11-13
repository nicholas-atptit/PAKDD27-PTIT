"""Item 7: enumerate and verify every unresolved denominator / missingness classification
claimed by the release and by the prior audit.

Claims to test:
  34 events, 27 securities, 46 active candidates, 359 registry records,
  203/116/40 validity split, 57 B0 events, 33 B0 securities,
  107 canonical disclosures, 18 matched pairs on 14 securities,
  7 same-record diagnostics, 2 strict-confirmed,
  53 rows in SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv,
  66 in SOURCE_MISSING_RESIDUAL.csv,
  53 is a strict subset of 66 (intersection 53, residual-only 13, union 66),
  sensitivity cohorts 46/33/32/30/13, ablation cohorts 56/38/34/34/34/32.

Writes outputs/repro/item7_denominators.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

REL = Path(r"K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z")
OUT = Path(r"K:/VSEF NEW PAPER/PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/outputs/repro")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    reg = pd.read_csv(REL / "FINAL_EVENT_REGISTRY.csv")
    outs = pd.read_csv(REL / "FINAL_EVENT_LEVEL_OUTCOMES.csv")
    cohort = pd.read_parquet(REL / "FINAL_ANALYTICAL_COHORT.parquet")
    matched = pd.read_csv(REL / "MATCHED_EVENT_COMPARISON.csv")
    smep = pd.read_csv(REL / "SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv")
    smr = pd.read_csv(REL / "SOURCE_MISSING_RESIDUAL.csv")
    qc = pd.read_csv(REL / "QC_FAILURE_MODE_EVIDENCE.csv")
    abl = pd.read_csv(REL / "FINAL_QC_ABLATIONS.csv")
    b0raw = pd.read_csv(REL / "inputs/HUMAN_INFORMED_EVENT_LEVEL_OUTCOMES.csv")

    MAIN = "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"
    fin = outs[outs.condition == MAIN]

    r: dict = {}

    # --- core cohort ---
    r["final_events"] = int(len(fin))
    r["final_securities"] = int(fin.security_id.nunique())
    r["final_unique_event_ids"] = int(fin.event_id.nunique())
    r["registry_records"] = int(len(reg))
    r["registry_unique_event_ids"] = int(reg.event_id.nunique()) if "event_id" in reg else None

    # --- validity split 203/116/40 ---
    if "underlying_event_validity" in reg:
        vc = reg.underlying_event_validity.value_counts(dropna=False)
        r["validity_split"] = {str(k): int(v) for k, v in vc.items()}
        r["validity_split_total"] = int(vc.sum())

    # --- B0 ---
    b0 = b0raw[b0raw.condition == "B0_ORIGINAL_FROZEN"]
    r["b0_events"] = int(len(b0))
    r["b0_securities"] = int(b0.security_id.nunique())
    r["b0_recurrent_securities"] = int((b0.groupby("security_id").size() > 1).sum())

    # --- active candidates 46 ---
    r["sensitivity_cohorts_counts"] = {
        str(k): int(v) for k, v in outs.condition.value_counts().items()
    }
    r["active_candidates_46"] = int((outs.condition == "FINAL_UNRESOLVED_SENSITIVITY_INCLUDE_POSSIBLE").sum())

    # --- strict confirmed ---
    strict = outs[outs.condition == "FINAL_STRICT_SOURCE_CONFIRMED"]
    r["strict_confirmed_n"] = int(len(strict))
    r["strict_confirmed_securities"] = int(strict.security_id.nunique())

    # --- ablation cohorts ---
    r["ablation_cohort_sizes"] = {str(k): int(v) for k, v in
                                  outs[outs.condition.str.startswith("FINAL_WITHOUT_")].condition.value_counts().items()}
    r["ablation_file_rows"] = int(len(abl))
    if "n" in abl:
        r["ablation_file_n_values"] = abl["n"].tolist()

    # --- matched pairs ---
    r["matched_rows"] = int(len(matched))
    if "membership" in matched:
        r["matched_membership_counts"] = {str(k): int(v) for k, v in matched.membership.value_counts().items()}
    m_match = matched[matched.membership == "MATCHED"] if "membership" in matched else matched
    r["matched_matched_rows"] = int(len(m_match))
    r["matched_matched_securities"] = int(m_match.security_id.nunique())
    if "match_scope" in matched:
        r["match_scope_counts"] = {str(k): int(v) for k, v in matched.match_scope.value_counts().items()}
        sl = matched[matched.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT"]
        r["source_linked_pairs"] = int(len(sl))
        r["source_linked_pair_securities"] = int(sl.security_id.nunique())
        sr = matched[matched.match_scope.astype(str).str.contains("SAME_RECORD", na=False)]
        r["same_record_diagnostic_rows"] = int(len(sr))
        r["match_scope_all"] = sorted({str(x) for x in matched.match_scope})

    # --- missing-source registers ---
    r["smep_rows"] = int(len(smep))
    r["smr_rows"] = int(len(smr))
    r["smep_packet_ids"] = int(smep.packet_id.nunique())
    r["smr_packet_ids"] = int(smr.packet_id.nunique())
    a, b = set(smep.packet_id.astype(str)), set(smr.packet_id.astype(str))
    r["packet_intersection"] = len(a & b)
    r["packet_smep_only"] = len(a - b)
    r["packet_smr_only"] = len(b - a)
    r["packet_union"] = len(a | b)
    r["smep_strict_subset_of_smr"] = bool(a <= b)
    a2, b2 = set(smep.event_id.astype(str)), set(smr.event_id.astype(str))
    r["event_intersection"] = len(a2 & b2)
    r["event_smep_only"] = len(a2 - b2)
    r["event_smr_only"] = len(b2 - a2)
    r["event_union"] = len(a2 | b2)

    # --- 107 canonical disclosures ---
    r["qc_failure_mode_rows"] = int(len(qc))
    if "denominator" in qc:
        r["qc_denominators"] = {str(row["failure_mode"]): (int(row["denominator"]) if pd.notna(row["denominator"]) else None)
                                for _, row in qc.iterrows()}
        r["qc_denominators_unique"] = sorted({int(x) for x in qc.denominator.dropna().unique()})

    # --- canonical disclosure definition probe ---
    probes = {}
    if "disclosure_role" in reg:
        probes["registry_role_INITIAL_DISCLOSURE"] = int((reg.disclosure_role == "INITIAL_DISCLOSURE").sum())
        probes["registry_role_counts"] = {str(k): int(v) for k, v in reg.disclosure_role.value_counts().items()}
    if "canonical_event_id" in reg:
        probes["registry_nonnull_canonical"] = int(reg.canonical_event_id.notna().sum())
        probes["registry_distinct_canonical"] = int(reg.canonical_event_id.nunique())
        probes["registry_self_canonical"] = int((reg.canonical_event_id == reg.event_id).sum())
    if "source_event_key" in reg:
        probes["registry_nonempty_source_event_key"] = int(reg.source_event_key.fillna("").astype(str).str.len().gt(0).sum())
    for f in ("SOURCE_TO_EVENT_LINEAGE.csv", "FINAL_EVENT_TIMELINE.csv"):
        p = REL / f
        if p.exists():
            d = pd.read_csv(p)
            probes[f"{f}_rows"] = int(len(d))
    r["canonical_disclosure_probes"] = probes

    # --- cohort composition artifact ---
    comp = pd.read_csv(REL / "outputs/COHORT_COMPOSITION.csv")
    r["cohort_composition_rows"] = int(len(comp))
    r["cohort_composition_conditions"] = sorted(set(comp.condition.astype(str)))

    # --- sensitivity cohort sizes as file-declared ---
    r["cohort_parquet_condition_counts"] = {str(k): int(v) for k, v in cohort.condition.value_counts().items()}

    (OUT / "item7_denominators.json").write_text(json.dumps(r, indent=2, default=str), encoding="utf-8")
    print(json.dumps(r, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
