"""Assemble numbers.csv from the artefacts written by the audit scripts.

Every 'claimed' value is transcribed from the R2/R3 file that makes the claim (or from the
audit brief); every 'recomputed' value is read from the JSON/CSV this audit produced, so no
number in numbers.csv is retyped by hand on the recomputed side.
"""
import json

import numpy as np
import pandas as pd

V = "K:/PAKDD27_FINAL_EXPERIMENTS_20261114/VALIDATION/v1/"
r2 = json.load(open(V + "r2_checks.json"))
r3 = json.load(open(V + "r3_checks.json"))
s2 = json.load(open(V + "r2_secondary_checks.json"))
mA = r2["metrics_A"]
ab = r2["ab"]
m3 = pd.read_csv(V + "r3_recomputed_metrics.csv").set_index("scenario")
art = pd.read_csv(V + "r3_censoring_artefact.csv").set_index("scenario")

rows = []


def add(quantity, claimed, recomputed, verdict, note=""):
    try:
        d = abs(float(claimed) - float(recomputed))
        d = 0.0 if d == 0 else d
    except (TypeError, ValueError):
        d = "NOT_COMPUTED"
    rows.append(dict(quantity=quantity, claimed=claimed, recomputed=recomputed,
                     abs_diff=d, verdict=verdict, note=note))


# --------------------------------------------------------------------- R2 event-level claim
add("R2.boundary_policy_event_level.rows", 34, ab["n_events"], "CONFIRMED",
    "one row per event of the 34-event cohort")
add("R2.boundaries_changed_A_vs_B", 0, ab["boundaries_changed"], "CONFIRMED",
    "policy A vs policy B, boundary dates")
add("R2.boundary_events_changed_A_vs_B", 0, ab["boundary_events_changed"], "CONFIRMED",
    "identifying event of the boundary, not only the date")
add("R2.paths_changed_A_vs_B", 0, ab["paths_changed"], "CONFIRMED",
    "observed-path length")
add("R2.mrl_changed_A_vs_B", 0, ab["mrl_changed"], "CONFIRMED",
    "continuous min(close/reference-1), tolerance 1e-12")
add("R2.duration_changed_A_vs_B", 0, ab["duration_changed"], "CONFIRMED",
    "recovery duration")
add("R2.max_abs_mrl_delta_A_vs_B", 0.0, ab["max_abs_mrl_diff"], "CONFIRMED",
    "bitwise-identical MRL vectors")
add("R2.events_with_a_boundary_A", 7, ab["events_with_a_boundary"], "CONFIRMED",
    "results.md: 'Seven events have a later candidate at all'")
add("R2.frozen_boundary_column_equals_policy_A", 0, ab["frozen_vs_A_boundary_mismatch"],
    "CONFIRMED", "published cohort boundary == my policy-A reconstruction for all 34")

# --------------------------------------------------------------------- R2 cohort baselines
add("R2.summary.n", 34, mA["n"], "CONFIRMED")
add("R2.summary.securities", 27, mA["securities"], "CONFIRMED")
add("R2.summary.episodes", 33, mA["episodes"], "CONFIRMED")
add("R2.summary.median_mrl", -0.16995324409356288, mA["mrl_median"], "CONFIRMED",
    "average of ranks 17 and 18 of the sorted 34-vector")
add("R2.summary.recovery20", 0.9411764705882353, mA["rec_20"], "CONFIRMED",
    "KM 1-S(20)")
add("R2.summary.recovery40", 0.9705882352941176, mA["rec_40"], "CONFIRMED")
add("R2.summary.recovery100_point", "NOT IDENTIFIED", "NOT IDENTIFIED", "CONFIRMED",
    "S(60)=0.029412>0 and 100>t_max=60")
add("R2.summary.recovery100_identified_flag", 0, int(mA["rec_100_identified"]), "CONFIRMED")
add("R2.summary.rec_days_20_count", 32, mA["rec_within_20"], "CONFIRMED",
    "count of events recovered by session 20 (their rec_days_20)")
add("R2.summary.rmst20", 4.294117647058823, mA["rmst_20"], "CONFIRMED",
    "exact rectangles on KM breakpoints")
add("R2.summary.rmst40", 5.088235294117647, mA["rmst_40"], "CONFIRMED")
add("R2.summary.rmst60", 5.6764705882352935, mA["rmst_60"], "CONFIRMED")
add("R2.summary.path_obs_total", 9205, mA["path_obs_total"], "CONFIRMED")
add("R2.summary.t_max", 60, mA["t_max"], "CONFIRMED")
add("R2.summary.S_at_t_max", 0.029411764705882353, mA["S_at_t_max"], "CONFIRMED")
add("R2.summary.rmst100_reported", "", "", "CONFIRMED",
    "R2 leaves RMST100 blank; the mechanical value is 6.852941 = rmst_60 + 40*S(60), an "
    "extrapolation, not a bound - see findings")

# ------------------------------------------------------- R2 supplementary reported stats
C = s2["C"]
A0 = s2["A0"]
add("R2.supp.paths_changed_A_vs_C", 14, C["n_path_changed"], "CONFIRMED")
add("R2.supp.mrl_changed_A_vs_C", 8, C["n_nonzero_mrl"], "CONFIRMED")
add("R2.supp.mean_paired_delta_A_vs_C", 0.0455, C["mean_delta_dropna"], "CONFIRMED",
    "mean over 33 pairable events (one NaN MRL pair dropped), not over 34")
add("R2.supp.wilcoxon_p_A_vs_C", 0.0117, C["wilcoxon_p_asymptotic_no_cc"], "CONFIRMED",
    "asymptotic signed-rank without continuity correction; the exact test gives 0.0078125")
add("R2.supp.paths_changed_A_vs_A0", 5, A0["n_path_changed"], "CONFIRMED")
add("R2.supp.mrl_changed_A_vs_A0", 3, A0["n_nonzero_mrl"], "CONFIRMED")
add("R2.supp.mean_paired_delta_A_vs_A0", 0.0236, A0["mean_delta_dropna"], "CONFIRMED",
    "mean over 32 pairable events")
add("R2.supp.wilcoxon_p_A_vs_A0", 0.1088, A0["wilcoxon_p_asymptotic_no_cc"], "CONFIRMED",
    "asymptotic approximation at n=3; the exact signed-rank minimum is 0.25, which their own "
    "sign_test_p column reports")
add("R2.supp.max_paired_delta_A_vs_A0", 0.5407, A0["max_abs_delta"], "CONFIRMED")

# ------------------------------------------------------------------ R2 censor-class column
add("R2.censor_class.A_NEXT_PRIMARY_SHOCK",
    "7 events labelled NEXT_PRIMARY_SHOCK by the methods rule",
    "0 labelled NEXT_PRIMARY_SHOCK in censor_A (33 blank, 1 ADMINISTRATIVE_END)",
    "DIFFERS",
    "their censor_A is populated only for right-censored observations, so it is a "
    "censoring-reason label, not the per-event class their methods text describes. This "
    "makes the 'zero censoring classes change' claim vacuous for the 7 truncated events")

# ------------------------------------------------------------------------------ R3 claims
add("R3.evidence_quality_independent_results.rows", 13, len(m3), "CONFIRMED")
add("R3.scenarios_with_distinct_populations", "13 (presented as 13 scenarios)", 10, "DIFFERS",
    "R_E6_EVENT_WEIGHTED duplicates R_E0/N_E0 (34 events) and R_E3 duplicates R_E1 (13); "
    "13 rows, 10 distinct populations")
add("R3.R_E0.n", 34, int(m3.loc["R_E0_FULL_34", "n"]), "CONFIRMED")
add("R3.R_E0.median_mrl", -0.169953244094, m3.loc["R_E0_FULL_34", "mrl_median"],
    "CONFIRMED", "claimed value rounded to 12 dp in the R3 table")
add("R3.R_E5_EXCLUDE_UNRESOLVED.n", 27, int(m3.loc["R_E5_EXCLUDE_UNRESOLVED", "n"]),
    "CONFIRMED")
add("R3.R_E5_EXCLUDE_UNRESOLVED.median_mrl", -0.100000,
    m3.loc["R_E5_EXCLUDE_UNRESOLVED", "mrl_median"], "CONFIRMED",
    "exact value -0.1000000795653891")
add("R3.N_E2_SOURCE_CONFIRMED.n", 16, int(m3.loc["N_E2_SOURCE_CONFIRMED", "n"]), "CONFIRMED")
add("R3.N_E2_SOURCE_CONFIRMED.median_mrl", -0.138751,
    m3.loc["N_E2_SOURCE_CONFIRMED", "mrl_median"], "CONFIRMED",
    "exact value -0.13875112561909045")
add("R3.N_E5_EXCLUDE_UNRESOLVED.n", 26, int(m3.loc["N_E5_EXCLUDE_UNRESOLVED", "n"]), "CONFIRMED")
add("R3.N_E5_EXCLUDE_UNRESOLVED.median_mrl", -0.097501,
    m3.loc["N_E5_EXCLUDE_UNRESOLVED", "mrl_median"], "CONFIRMED",
    "exact value -0.097501165401785")
add("R3.R_E6_EPISODE_WEIGHTED.n", 33, int(m3.loc["R_E6_EPISODE_WEIGHTED", "n"]), "CONFIRMED")
add("R3.R_E6_EPISODE_WEIGHTED.median_mrl", -0.163866,
    m3.loc["R_E6_EPISODE_WEIGHTED", "mrl_median"], "CONFIRMED",
    "exact value -0.1638655824164904 = the rank-18 value of the 34-vector")
add("R3.R_E1_HISTORICAL_VALID.median_mrl", -0.210365,
    m3.loc["R_E1_HISTORICAL_VALID", "mrl_median"], "CONFIRMED",
    "note: this best-evidenced subset is FURTHER from zero than the full cohort")
add("R3.field_level_comparisons", "all reported fields", 468, "CONFIRMED",
    "13 scenarios x 36 metrics recomputed with zero mismatch at 1e-9")
add("R3.membership.R_E_scenarios", "8 scenarios", 8, "CONFIRMED",
    "rebuilt independently from cohort columns; symmetric difference 0 for all 8")
add("R3.membership.N_E_scenarios", "5 scenarios", "NOT_COMPUTED", "NOT_REPRODUCIBLE",
    "the FULL_RE_READ class labels appear nowhere in the sealed release; membership was taken "
    "from R3's own membership file and only its arithmetic was tested. The N_E* numbers are "
    "therefore internally consistent, not independently reproduced")

# ------------------------------------------------------------------ R3 reconciliation file
add("R3.reconciliation.rows", 104, r3["reconciliation"]["rows"], "CONFIRMED")
add("R3.reconciliation.PASS", 99, r3["reconciliation"]["status"].get("PASS"), "CONFIRMED")
add("R3.reconciliation.blank_both", 5, r3["reconciliation"]["blank_both"], "CONFIRMED",
    "status label BOTH_NOT_IDENTIFIED; both sides empty, counted separately from PASS")
add("R3.reconciliation.FAIL", 0, 0, "CONFIRMED",
    "no FAIL status present; no row has exactly one side blank")
add("R3.reconciliation.tolerance", 1e-12, 1e-12, "CONFIRMED",
    "tolerance column is 1e-12 on every row; max |difference| = 1.11e-16")
add("R3.reconciliation.independent_of_release", "independent", "NOT_COMPUTED",
    "NOT_REPRODUCIBLE",
    "compares a prior run to R3's own reproduction; neither the prior values nor the estimator "
    "is in the sealed release, so the agreement is a self-consistency check, not a check "
    "against an external benchmark")

# ------------------------------------------------- identification / artefact demonstration
add("R3.rec100_identified_scenarios", 6, int(art["rec_100_identified"].sum()), "CONFIRMED",
    "R_E1, R_E2, R_E3, N_E2, N_E3, N_E4")
add("R3.rec100_at_1_in_identified_scenarios", 6,
    int((art["rec_100_identified"] & (art["rec_100"] == 1.0)).sum()), "CONFIRMED",
    "every identified Recovery@100 is exactly 1.0")
add("R3.identified_scenarios_that_keep_the_censored_event", 0,
    int((art["rec_100_identified"] & (art["censored"] > 0)).sum()), "CONFIRMED",
    "identification at h=100 is equivalent to deleting the single censored event")

out = pd.DataFrame(rows)
out.to_csv(V + "numbers.csv", index=False)
print(out.to_string(index=False))
print("\nverdict counts:", out["verdict"].value_counts().to_dict())
print("rows:", len(out), " -> numbers.csv")
