"""Single definition of every reported quantity, used by BOTH the expected-results
builder and the verifier.

Verification must never re-implement an estimator: if it did, a verifier bug could mask
a failed reproduction. `build_payload` reads any release-shaped directory, so the
verifier feeds it the regenerated workspace while the builder feeds it the published
one. Every value is copied out of an artefact, never typed in by hand.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

from .paths import ARCHIVE_FINAL_EXPERIMENTS, ARCHIVE_ROBUSTNESS

FINAL = "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"
B0 = "B0_ORIGINAL_FROZEN"
TOL_BYTE = {"kind": "sha256_identity"}
TOL_EXACT = {"kind": "exact"}
TOL_NUM = {"kind": "absolute", "value": 1e-12}
TOL_REL = {"kind": "relative", "value": 1e-9}


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def num(v):
    if v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return v
    return None if pd.isna(f) else f




def build_payload(release: Path, repo: Path) -> dict:
    R = Path(release)
    repo = Path(repo)
    fig1 = pd.read_csv(R / "figures/figure1_pipeline_data.csv")
    stage = dict(zip(fig1.stage, fig1.n))
    bvf = pd.read_csv(R / "BASELINE_VS_FINAL.csv").set_index("condition")
    out = pd.read_csv(R / "FINAL_EVENT_LEVEL_OUTCOMES.csv")
    fin = out[out.condition == FINAL]
    b0 = out[out.condition == B0]
    matched = pd.read_csv(R / "MATCHED_EVENT_COMPARISON.csv")
    surv = pd.read_csv(R / "SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv")
    boot = json.loads((R / "outputs/SURVIVAL_CLUSTER_BOOTSTRAP.json").read_text())
    head = json.loads((R / "outputs/HEADLINE_ESTIMAND_DECISION.json").read_text())
    ab = pd.read_csv(R / "FINAL_QC_ABLATIONS.csv").set_index("condition")

    # Robustness and gate-table inputs exist only after those stages have run. Absence is
    # reported as BLOCKED_MISSING_DATA by the verifier; it is never filled with a default.
    _gate_p = repo / ARCHIVE_FINAL_EXPERIMENTS / "ABLATIONS/gate_summary.csv"
    gate = pd.read_csv(_gate_p) if _gate_p.is_file() else pd.DataFrame(
        columns=["condition", "n", "securities", "mrl_full_median", "km_rec_20", "path_obs_total"])
    _loso_p = repo / ARCHIVE_ROBUSTNESS / "robustness/loso_summary.json"
    loso = json.loads(_loso_p.read_text()) if _loso_p.is_file() else None
    _bpol_p = repo / ARCHIVE_ROBUSTNESS / "robustness/boundary_policy_cohort_stats.csv"
    bpol = pd.read_csv(_bpol_p) if _bpol_p.is_file() else pd.DataFrame(columns=["policy_code"])
    _evq_p = repo / ARCHIVE_ROBUSTNESS / "robustness/evidence_quality_scenarios.csv"
    evq = pd.read_csv(_evq_p) if _evq_p.is_file() else pd.DataFrame(columns=["scenario"])
    # R4's substantive verdict is NOT produced by the pipeline: the archived
    # `R4/validation_status.json` is a packaging-time summary. The pipeline does produce
    # the evidence, so the quantities are derived here from that evidence and the archived
    # status file is used only as a corroborating cross-check by the caller.
    _prov_p = repo / ARCHIVE_ROBUSTNESS / "robustness/independent_label_provenance.json"
    _queue_p = repo / ARCHIVE_ROBUSTNESS / "robustness/human_annotation_queue.csv"
    _status_p = repo / ARCHIVE_FINAL_EXPERIMENTS / "R4/validation_status.json"
    r4 = None
    if _prov_p.is_file() and _queue_p.is_file():
        _prov = json.loads(_prov_p.read_text())
        _copy = bool(_prov.get("reviewer2_is_byte_identical_copy"))
        _independent = bool(_prov.get("independent_second_annotator_exists")) and not _copy
        r4 = {
            "independent_annotators": 2 if _independent else 1,
            "queue_items": int(len(pd.read_csv(_queue_p))),
            "verdict": "ACCURACY ESTABLISHED" if _independent else "ACCURACY NOT ESTABLISHED",
            "reason": ("second annotation column exists and is independent"
                       if _independent else
                       "reviewer2 column is a byte-identical copy of reviewer1 and no adjudication is recorded"),
            "source": str(_prov_p.name),
            "archived_status_available": _status_p.is_file(),
        }

    src_pairs = matched[matched.match_scope.astype(str).str.contains("SOURCE_LINKED")]

    E = []

    def add(eid, stage_, estimator, value, tol, output, status="PASS", note=""):
        E.append({
            "experiment_id": eid, "stage": stage_, "estimator": estimator,
            "expected_value": value, "tolerance": tol, "status_expected": status,
            "output_path": output, "note": note,
        })

    # ------------------------------------------------------------------ corpus
    add("corpus.exchange_disclosure_frame", "corpus", "exact count",
        int(stage["official_exchange_disclosure_frame"]), TOL_EXACT,
        "figures/figure1_pipeline_data.csv", note="25,657 enumerated disclosures")
    add("corpus.reviewed_registry", "corpus", "exact count",
        int(stage["selected_review_registry"]), TOL_EXACT, "figures/figure1_pipeline_data.csv")
    add("corpus.review_registry_inside_frame", "corpus", "exact count",
        int(stage["review_registry_inside_frame"]), TOL_EXACT, "figures/figure1_pipeline_data.csv")
    add("corpus.additional_primary_outside_frame", "corpus", "exact count",
        int(stage["additional_primary_records_outside_frame"]), TOL_EXACT,
        "figures/figure1_pipeline_data.csv")
    add("corpus.captured_reviewed_artifacts", "corpus", "exact count",
        int(stage["captured_reviewed_artifacts"]), TOL_EXACT, "figures/figure1_pipeline_data.csv")

    # ------------------------------------------------------------------ B0
    add("baseline.b0_outcome_records", "baseline", "exact count",
        int(bvf.loc[B0, "n"]), TOL_EXACT, "BASELINE_VS_FINAL.csv")
    add("baseline.b0_securities", "baseline", "exact count",
        int(bvf.loc[B0, "securities"]), TOL_EXACT, "BASELINE_VS_FINAL.csv")
    add("baseline.b0_canonical_disclosures", "baseline", "exact count",
        int(len(pd.read_csv(R / "E4_CORRECTED_EVENT_REGISTRY.csv"))), TOL_EXACT,
        "E4_CORRECTED_EVENT_REGISTRY.csv", note="107 canonical disclosures in the E4 registry")

    # ------------------------------------------------------------------ Final cohort
    add("final.candidate_events", "final", "exact count",
        int(stage["working_active_canonical_candidates"]), TOL_EXACT,
        "figures/figure1_pipeline_data.csv")
    add("final.outcome_records", "final", "exact count", int(len(fin)), TOL_EXACT,
        "FINAL_EVENT_LEVEL_OUTCOMES.csv", note="34 legal event records")
    add("final.securities", "final", "exact count", int(fin.security_id.nunique()), TOL_EXACT,
        "FINAL_EVENT_LEVEL_OUTCOMES.csv")
    add("final.distinct_price_episodes", "final", "exact count",
        int(fin.analysis_episode_id.nunique()), TOL_EXACT, "FINAL_EVENT_LEVEL_OUTCOMES.csv",
        note="34 records -> 33 episodes (two TPIPL judgments share one identical path)")
    add("matched.source_linked_pairs", "matched", "exact count", int(len(src_pairs)), TOL_EXACT,
        "MATCHED_EVENT_COMPARISON.csv")
    add("matched.source_linked_securities", "matched", "exact count",
        int(src_pairs.security_id.nunique()), TOL_EXACT, "MATCHED_EVENT_COMPARISON.csv")

    # ------------------------------------------------------------------ main statistics
    add("main.mrl_median", "main", "median of mrl_full over 34 records",
        num(fin.mrl_full.median()), TOL_NUM, "FINAL_EVENT_LEVEL_OUTCOMES.csv",
        note="paper headline -16.9953 %")
    add("main.mrl_q25", "main", "q25 mrl_full", num(fin.mrl_full.quantile(.25)), TOL_NUM,
        "FINAL_EVENT_LEVEL_OUTCOMES.csv")
    add("main.mrl_q75", "main", "q75 mrl_full", num(fin.mrl_full.quantile(.75)), TOL_NUM,
        "FINAL_EVENT_LEVEL_OUTCOMES.csv")
    add("main.recovered_records", "main", "exact count", int(fin.recovered.sum()), TOL_EXACT,
        "FINAL_EVENT_LEVEL_OUTCOMES.csv")
    add("main.censored_records", "main", "exact count", int((~fin.recovered).sum()), TOL_EXACT,
        "FINAL_EVENT_LEVEL_OUTCOMES.csv")
    add("main.censored_administrative_end", "main", "exact count",
        int((fin.censor == "ADMINISTRATIVE_END").sum()), TOL_EXACT,
        "FINAL_EVENT_LEVEL_OUTCOMES.csv")
    add("main.path_observations_total", "main", "sum of c_full", int(fin.c_full.sum()), TOL_EXACT,
        "FINAL_EVENT_LEVEL_OUTCOMES.csv")
    add("main.recovered_at_first_observation", "main", "exact count",
        int((fin.rec_obs == 1).sum()), TOL_EXACT, "FINAL_EVENT_LEVEL_OUTCOMES.csv")
    add("main.never_below_reference", "main", "exact count", int((fin.mrl_full >= 0).sum()),
        TOL_EXACT, "FINAL_EVENT_LEVEL_OUTCOMES.csv")

    for h in (20, 40, 60, 100):
        ident = bool(bvf.loc[B0, f"km_rec_{h}_identifiable"]) and bool(
            bvf.loc[FINAL, f"km_rec_{h}_identifiable"]) if f"km_rec_{h}_identifiable" in bvf else None
        status = "PASS" if bool(bvf.loc[FINAL, f"km_rec_{h}_identifiable"]) else "NOT_IDENTIFIED"
        add(f"main.km_recovery_{h}", "main", "Kaplan-Meier 1-S(h), first-passage recovery",
            num(bvf.loc[FINAL, f"km_rec_{h}"]) if status == "PASS" else None,
            TOL_NUM, "BASELINE_VS_FINAL.csv", status=status,
            note=("risk set exhausted by censoring; only a bound is defensible"
                  if status != "PASS" else f"identifiable at h={h}"))
        add(f"main.km_recovery_{h}_bound_lo", "main", "lower bound when not identified",
            num(bvf.loc[FINAL, f"km_rec_{h}_bound_lo"]), TOL_NUM, "BASELINE_VS_FINAL.csv",
            status="PASS" if status != "PASS" else "PASS")
    add("main.rmst_100", "main", "restricted mean survival time, tau=100", None, TOL_NUM,
        "BASELINE_VS_FINAL.csv", status="NOT_IDENTIFIED",
        note="S(100) not identified; rmst_to_t_max and bounds are reported instead")
    add("main.rmst_20_secondary", "main", "RMST tau=20 (secondary)", num(bvf.loc[FINAL, "rmst_to_t_max"])
        if "rmst_to_t_max" in bvf else None, TOL_NUM, "BASELINE_VS_FINAL.csv")
    add("main.common_support_primary_horizons", "main", "prespecified support rule",
        head["eligible_common_primary_horizons"], TOL_EXACT, "outputs/HEADLINE_ESTIMAND_DECISION.json",
        note="empty set: no prespecified horizon meets the support rule; MRL is the primary estimand")
    add("main.relapse_rate", "main", "relapse_n / relapse_den",
        num(bvf.loc[FINAL, "relapse_rate"]), TOL_NUM, "BASELINE_VS_FINAL.csv")

    for row in boot:
        if row["condition"] != FINAL:
            continue
        tag = f"main.bootstrap_recovery_{row['horizon']}_ci"
        # A conditional interval over identified draws only is not an unconditional
        # interval: when any draw is not identified the quantity has no point value.
        identified = row["nonidentified_draws"] == 0
        add(tag + "_lo", "main", f"security-cluster bootstrap ({row['reps']} reps, seed 2026110301)",
            num(row["recovery_conditional_ci"][0]) if identified else None, TOL_NUM,
            "outputs/SURVIVAL_CLUSTER_BOOTSTRAP.json",
            status="PASS" if identified else "NOT_IDENTIFIED",
            note="" if identified else f"{row['nonidentified_draws']} of {row['reps']} draws not identified")
        add(tag + "_hi", "main", "as above",
            num(row["recovery_conditional_ci"][1]) if identified else None, TOL_NUM,
            "outputs/SURVIVAL_CLUSTER_BOOTSTRAP.json",
            status="PASS" if identified else "NOT_IDENTIFIED")
        add(f"main.bootstrap_nonidentified_draws_{row['horizon']}", "main", "exact count",
            int(row["nonidentified_draws"]), TOL_EXACT, "outputs/SURVIVAL_CLUSTER_BOOTSTRAP.json",
            status="PASS")

    # ------------------------------------------------------------------ ablations (baseline table)
    for cond, r in ab.iterrows():
        tag = cond.lower().replace("final_", "")
        add(f"ablation.internal.{tag}.n", "ablations", "exact count", int(r.n), TOL_EXACT,
            "FINAL_QC_ABLATIONS.csv", note=cond)
        add(f"ablation.internal.{tag}.mrl_median", "ablations", "median mrl_full",
            num(r.mrl_full_median), TOL_NUM, "FINAL_QC_ABLATIONS.csv", note=cond)
        add(f"ablation.internal.{tag}.km_rec_20", "ablations", "KM 1-S(20)",
            num(r.km_rec_20) if bool(r.km_rec_20_identifiable) else None, TOL_NUM,
            "FINAL_QC_ABLATIONS.csv", status="PASS" if bool(r.km_rec_20_identifiable) else "NOT_IDENTIFIED",
            note=cond)

    # ------------------------------------------------------------------ six gate ablations
    for _, r in gate.iterrows():
        cond = str(r.condition)
        add(f"ablation.gate.{cond.lower()}.n", "ablations", "exact count", int(r.n), TOL_EXACT,
            "ABLATIONS/gate_summary.csv")
        add(f"ablation.gate.{cond.lower()}.securities", "ablations", "exact count",
            int(r.securities), TOL_EXACT, "ABLATIONS/gate_summary.csv")
        add(f"ablation.gate.{cond.lower()}.mrl_median", "ablations", "median mrl_full",
            num(r.mrl_full_median), TOL_NUM, "ABLATIONS/gate_summary.csv")
        add(f"ablation.gate.{cond.lower()}.km_rec_20", "ablations", "KM 1-S(20)",
            num(r.km_rec_20), TOL_NUM, "ABLATIONS/gate_summary.csv")
        add(f"ablation.gate.{cond.lower()}.path_observations", "ablations", "exact count",
            int(r.path_obs_total), TOL_EXACT, "ABLATIONS/gate_summary.csv")

    if loso is not None:
        # ------------------------------------------------------------------ robustness R1/R2/R3/R4
        b = loso["baseline"]
        add("robustness.r1.baseline_events", "robustness-R1", "exact count", int(b["n"]), TOL_EXACT,
            "robustness/loso_summary.json")
        add("robustness.r1.baseline_episodes", "robustness-R1", "exact count",
            int(loso["episodes"]), TOL_EXACT, "robustness/loso_summary.json")
        add("robustness.r1.scenarios", "robustness-R1", "exact count", int(loso["scenarios"]), TOL_EXACT,
            "robustness/loso_summary.json", note="27 leave-one-security-out + BTS/SAB scenarios")
        add("robustness.r1.mrl_median", "robustness-R1", "median mrl_full", num(b["mrl_full_median"]),
            TOL_NUM, "robustness/loso_summary.json")
        add("robustness.r1.km_rec_20", "robustness-R1", "KM 1-S(20)", num(b["km_rec_20"]), TOL_NUM,
            "robustness/loso_summary.json")
        add("robustness.r1.episode_weighted_mrl_median", "robustness-R1", "median mrl_full (episodes)",
            num(loso["episode_baseline"]["mrl_full_median"]), TOL_NUM, "robustness/loso_summary.json")
        for code in ("A", "B"):
            _sel = bpol[bpol.policy_code == code]
            if not len(_sel):
                continue
            row = _sel.iloc[0]
            add(f"robustness.r2.policy_{code}.n", "robustness-R2", "exact count", int(row.n), TOL_EXACT,
                "robustness/boundary_policy_cohort_stats.csv")
            add(f"robustness.r2.policy_{code}.mrl_median", "robustness-R2", "median mrl_full",
                num(row.mrl_full_median), TOL_NUM, "robustness/boundary_policy_cohort_stats.csv")
            add(f"robustness.r2.policy_{code}.km_rec_20", "robustness-R2", "KM 1-S(20)",
                num(row.km_rec_20), TOL_NUM, "robustness/boundary_policy_cohort_stats.csv")
        for _, row in evq.iterrows():
            add(f"robustness.r3.{row.scenario}.n", "robustness-R3", "exact count", int(row.n_events),
                TOL_EXACT, "robustness/evidence_quality_scenarios.csv")
            add(f"robustness.r3.{row.scenario}.mrl_median", "robustness-R3", "median mrl_full",
                num(row.mrl_full_median), TOL_NUM, "robustness/evidence_quality_scenarios.csv")
            add(f"robustness.r3.{row.scenario}.rec_100_status", "robustness-R3", "identifiability verdict",
                str(row.status_rec_100), TOL_EXACT, "robustness/evidence_quality_scenarios.csv")
        if r4 is not None:
            add("robustness.r4.independent_label_accuracy", "robustness-R4",
                "classification accuracy against independent human labels", None, TOL_EXACT,
                "R4/validation_status.json", status="NOT_ESTABLISHED",
                note=f"{r4['verdict']}: {r4['reason']}")
            add("robustness.r4.independent_annotators", "robustness-R4", "exact count",
                int(r4["independent_annotators"]), TOL_EXACT, "R4/validation_status.json")
            add("robustness.r4.annotation_queue_items", "robustness-R4", "exact count",
                int(r4["queue_items"]), TOL_EXACT, "R4/validation_status.json")

    # ------------------------------------------------------------------ artefact identity
    repeat_path = R / "outputs/FINAL_REPEATABILITY_ARTIFACTS.csv"
    artifacts = {}
    if repeat_path.is_file():
        rep = pd.read_csv(repeat_path)
        for _, r in rep.iterrows():
            p = R / str(r.path)
            artifacts[str(r.path)] = {
                "sha256_published_run": str(r.before_sha256),
                "bytes": p.stat().st_size if p.is_file() else None,
            }

    payload = {
        "schema_version": "1.0.0",
        "built_utc": None,
        "built_from": {
            "release": R.name,
            "figure1_sha256": sha(R / "figures/figure1_pipeline_data.csv"),
            "outcomes_sha256": sha(R / "FINAL_EVENT_LEVEL_OUTCOMES.csv"),
            "cohort_sha256": sha(R / "FINAL_ANALYTICAL_COHORT.parquet"),
            # Provenance of the comparison target; None when a stage has not run yet, which
            # is the honest value rather than a fabricated hash.
            "gate_summary_sha256": sha(_gate_p) if _gate_p.is_file() else None,
            "loso_summary_sha256": sha(_loso_p) if _loso_p.is_file() else None,
        },
        "paper_reference": {
            "mrl_median_percent": -16.9953,
            "final_outcome_records": 34,
            "distinct_price_episodes": 33,
            "source_linked_pairs": 18,
            "matched_securities": 14,
        },
        "tolerances": {
            "counts": TOL_EXACT,
            "numeric": TOL_NUM,
            "relative": TOL_REL,
            "byte_identity": TOL_BYTE,
        },
        "environment_pins": {
            "python": "3.13.5",
            "pandas": "3.0.1",
            "numpy": "2.2.6",
            "scipy": "1.16.1",
            "pyarrow": "23.0.1",
        },
        "random_seeds": {
            "policy_cluster_bootstrap_seed": 2026110301,
            "policy_cluster_bootstrap_reps": 2000,
            "fresh_evaluation_seed": 2026110204,
            "rdi_random_seed": 20261101,
        },
        "experiments": E,
        "artifacts": artifacts,
        "status_legend": {
            "PASS": "reproduced within the declared tolerance",
            "FAIL": "reproduced outside tolerance",
            "BLOCKED_MISSING_DATA": "required authorised input absent",
            "NOT_IDENTIFIED": "estimand is not mathematically identified; no value is asserted",
            "NOT_ESTABLISHED": "no admissible data exist to establish the quantity",
        },
    }
    from datetime import datetime, timezone
    payload["built_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return payload
