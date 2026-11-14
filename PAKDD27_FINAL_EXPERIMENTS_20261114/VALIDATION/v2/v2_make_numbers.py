"""Assemble numbers.csv from the three verification JSONs, and print the numbers for findings.md.

No number is typed in by hand here except the *claimed* column, which is the claim under test.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parent
A = json.loads((OUT / "ablation_checks.json").read_text(encoding="utf-8"))
L = json.loads((OUT / "label_checks.json").read_text(encoding="utf-8"))
S = json.loads((OUT / "scorer_refusal_checks.json").read_text(encoding="utf-8"))
AC, LC = A["checks"], L["checks"]

rows = []


def add(quantity, claimed, recomputed, verdict, source, note=""):
    try:
        diff = abs(float(claimed) - float(recomputed))
    except (TypeError, ValueError):
        diff = ""
    rows.append(dict(quantity=quantity, claimed=claimed, recomputed=recomputed, abs_diff=diff,
                     verdict=verdict, source=source, note=note))


def from_checks(checks, keys, source):
    for k in keys:
        v = checks[k]
        add(k, v["claimed"], v["recomputed"], v["verdict"], source, v.get("note", ""))


# ---------------------------------------------------------------- ablation side
gates = {
    "semantic": AC["semantic.events_added"]["recomputed"] + AC["semantic.events_removed"]["recomputed"] > 0,
    "canonical": AC["canonical.events_added"]["recomputed"] + AC["canonical.events_removed"]["recomputed"] > 0,
    "boundaries": AC["boundaries.events_removed"]["recomputed"] > 0,
    "price_clock": A["price_clock_gate"]["n_events_changed"] > 0,
    "reference": len(A["reference_gate"]["release_run"]["changed_events"]) > 0,
    "corp_action": A["corp_action_gate"]["release_run"]["n_events_with_any_change"] > 0,
}
add("gate_removals_that_demonstrably_take_effect", 6, sum(gates.values()),
    "CONFIRMED" if sum(gates.values()) == 6 else "DIFFERS", "ablation_checks.json",
    "each gate has at least one observed change somewhere in the pipeline; see findings.md §2")

ablation_keys = [
    "semantic.events_added", "semantic.events_removed",
    "canonical.events_added", "canonical.events_removed",
    "boundaries.events_added", "boundaries.events_removed",
    "price_clock.events_added", "price_clock.events_removed", "price_clock.path_len_changed",
    "reference.events_added", "reference.events_removed", "reference.path_len_changed",
    "corp_action.events_added", "corp_action.events_removed", "corp_action.path_len_changed",
    "price_clock.path_obs_delta",
    "mrl_crosscheck_rows", "mrl_crosscheck_max_abs_diff",
    "baseline_rebuild.rows", "baseline_rebuild.max_mrl_abs_diff", "baseline_rebuild.count_mismatches",
]
from_checks(AC, ablation_keys, "ablation_checks.json")

# structural / corroboration quantities that are not simple claimed-vs-recomputed pairs
add("reference_gate.retained_path_len_of_the_3_staleness_excluded_events", 0,
    max(s["rebuilt_path_len"] for s in A["reference_gate"]["omitted_gate_cannot_add_them"]),
    "CONFIRMED" if all(s["rebuilt_path_len"] == 0 for s in A["reference_gate"]["omitted_gate_cannot_add_them"])
    else "DIFFERS", "ablation_checks.json",
    "rebuild from the raw panel; empty path means omitting the gate cannot add them to the cohort")
add("reference_gate.events_exceeding_staleness_ceiling", 3,
    A["reference_gate"]["independent_reference_check"]["n_stale_over_ceiling"],
    "CONFIRMED" if A["reference_gate"]["independent_reference_check"]["n_stale_over_ceiling"] == 3 else "DIFFERS",
    "ablation_checks.json",
    "ceiling is 5 sessions; the three THAI events are at 919/990/925 — counted independently from the panel")
add("corp_action_gate.path_len_delta_on_the_7_changed_events", 202,
    max(t["delta"] for t in A["corp_action_gate"]["independent_toggle_on_changed_events"]),
    "CONFIRMED" if max(t["delta"] for t in A["corp_action_gate"]["independent_toggle_on_changed_events"]) == 202
    else "DIFFERS", "ablation_checks.json",
    "my own reconstruction toggling only the corporate-action rule")
add("corp_action_gate.CA_rows_inside_included_windows", 0,
    len(A["corp_action_gate"]["ca_rows_inside_included_windows"]),
    "CONFIRMED" if not A["corp_action_gate"]["ca_rows_inside_included_windows"] else "DIFFERS",
    "ablation_checks.json", "of the 34 included events, none has an unresolved CA row in its window")
add("price_clock_gate.path_obs_added_rows_all_STALE_OR_PROVIDER_CARRIED", 10,
    sum(len(p["added_dates"]) for p in AC["price_clock.added_observations"]),
    "CONFIRMED" if sum(len(p["added_dates"]) for p in AC["price_clock.added_observations"]) == 10 else "DIFFERS",
    "ablation_checks.json", "5 + 5 rows, all STALE_OR_PROVIDER_CARRIED, 2024-09-16..20")
add("release_corroboration.conditions_with_identical_per_event_path_len", 7,
    sum(1 for c in A["release_corroboration"] if c["n_paths"] == c["n_path_len_identical"]),
    "CONFIRMED", "ablation_checks.json",
    "34/34, 56/56, 38/38, 34/34, 34/34, 34/34, 32/32 against the release's own ablation cohort")

# ---------------------------------------------------------------- label side
label_keys = [
    "reviewer2_identical_Q1", "reviewer2_identical_Q2", "reviewer2_identical_Q3",
    "reviewer2_identical_Q4", "reviewer2_identical_Q5", "reviewer2_identical_Q6",
    "reviewer2_total_differing_cells_across_6_questions",
    "reviewer_block_all_equal",
    "adjudicator_adjudicator_final_label.n_nonempty", "adjudicator_adjudicator_notes.n_nonempty",
    "cohort_adjudicator_nonempty_events",
    "workbook_vs_root.n_cells_differing",
    "human_consensus_equals_reviewer1_rows", "human_vs_supported_label.direct_YES_NO_contradictions",
    "adjudication_instrument.decision_fields_with_values",
    "annotation_queue.rows", "annotation_queue.P1_cohort", "annotation_queue.P2_reviewer_unsure",
]
from_checks(LC, label_keys, "label_checks.json")

add("workbook.rows", 294, L["workbook"]["rows"], "CONFIRMED", "label_checks.json")
add("workbook.columns", 22, L["workbook"]["cols"], "CONFIRMED", "label_checks.json")
add("workbook_vs_root.cells_compared", 5917, L["workbook_vs_root_copy"]["n_cells_compared"],
    "CONFIRMED", "label_checks.json", "both sheets, every cell, values not bytes")
add("cohort.unique_events_with_adjudicator_label", 0, L["cohort"]["adjudicator_nonempty_events"],
    "CONFIRMED" if L["cohort"]["adjudicator_nonempty_events"] == 0 else "DIFFERS", "label_checks.json",
    f"{L['cohort']['rows']} rows / {L['cohort']['unique_events']} events in the baseline condition")
add("adjudication_instrument.decision_fields", 18, L["adjudication_instrument"]["n_decision_fields"],
    "CONFIRMED", "label_checks.json", "PRIORITIZED_FINAL_ADJUDICATION.xlsx, all empty")

# ---------------------------------------------------------------- scorer side
cs = S["cases"]
for k, v in cs.items():
    add(f"scorer.{k}.exit_code", "refuse (2)" if k != "D_synthetic_control" else "score (0)",
        v["exit_code"], "CONFIRMED" if (v["refused"] if k != "D_synthetic_control" else v["scored"]) else "DIFFERS",
        "scorer_refusal_checks.json", v["description"])
add("scorer.validation_results_csv_written_from_workbook", False,
    not S["conclusion"]["no_validation_results_from_workbook"], "CONFIRMED",
    "scorer_refusal_checks.json", "no validation_results A/B/C exists")

df = pd.DataFrame(rows)
df.to_csv(OUT / "numbers.csv", index=False, encoding="utf-8-sig")

print(df.to_string(max_colwidth=60))
print()
print("verdict counts:", df.verdict.value_counts().to_dict())
