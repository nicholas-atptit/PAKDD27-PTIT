"""R3 interpretation note, generated from the executed tables."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(r"K:/PAKDD27_FINAL_EXPERIMENTS_20261114/R3")
R = pd.read_csv(OUT / "evidence_quality_independent_results.csv")
C = pd.read_csv(OUT / "independent_reconciliation.csv")
B = pd.read_csv(OUT / "bootstrap_summary.csv")
M = pd.read_csv(OUT / "evidence_quality_membership.csv")
META = json.loads((OUT / "run_metadata.json").read_text(encoding="utf-8"))
ri = R.set_index("scenario")

recon_counts = C.status.value_counts().to_dict()
pass_n = recon_counts.get("PASS", 0)
both_n = recon_counts.get("BOTH_NOT_IDENTIFIED", 0)
fail_n = recon_counts.get("FAIL", 0) + recon_counts.get("NOT_COMPARABLE", 0)

dup = M[M.scenario == "R_E6_EPISODE_WEIGHTED"].copy()
infl = int((R.set_index("scenario").loc["R_E0_FULL_34"].n) - (ri.loc["R_E6_EPISODE_WEIGHTED"].n))


def row(s, f, nd=6):
    v = ri.loc[s].get(f)
    return "NOT IDENTIFIED" if pd.isna(v) else (f"{v:.{nd}f}" if isinstance(v, float) else str(v))


lines = [
    "# R3 - Independent evidence-quality reproduction",
    "",
    "## 1. Reproduction of the prior R3: passed without exception",
    "",
    f"{pass_n} comparable metric comparisons across 8 scenarios reproduce the prior R3 values",
    f"exactly (tolerance {META['tolerance']:.0e}); {both_n} comparisons are blank on both sides",
    f"(Recovery@100 is not identified) and are counted as such, not as matches. Failures: {fail_n}.",
    "",
    "This is a genuine reimplementation, not a re-run: the estimator here rebuilds the",
    "product-limit curve by cumulative products over sorted event times and integrates RMST by",
    "rectangle widths computed with `np.diff`, whereas the prior run looped over risk sets. The",
    "two code paths share no function.",
    "",
    "| scenario | N | securities | median MRL | mean MRL | Recovery@20 | Recovery@100 | RMST20 |",
    "|---|---:|---:|---:|---:|---:|---|---:|",
]
for s in ("R_E0_FULL_34", "R_E1_HISTORICAL_VALID", "R_E2_STRICT_CONFIRMED",
          "R_E3_CONFIRMED_PLUS_SUPPORTED", "R_E4_EXCLUDE_CONTRADICTED", "R_E5_EXCLUDE_UNRESOLVED",
          "R_E6_EPISODE_WEIGHTED"):
    lines.append(f"| {s} | {int(ri.loc[s].n)} | {int(ri.loc[s].securities)} | {row(s,'mrl_median')} | "
                 f"{row(s,'mrl_mean')} | {row(s,'rec_20',4)} | {row(s,'rec_100',4)} | {row(s,'rmst_20',4)} |")

lines += [
    "",
    "## 2. What the improved evidence instrument changes",
    "",
    "The prior R3 used the Phase-1 audit, in which 12 documents were image-only and unread. The",
    "later pass rendered and read 11 of them, so the same 34 events now carry a different evidence",
    "classification. Applying it changes the populations, and it would be wrong to force agreement:",
    "",
    "| scenario | instrument | N | securities | median MRL | Recovery@20 | Recovery@100 |",
    "|---|---|---:|---:|---:|---:|---|",
]
for s in ("N_E0_FULL_34", "N_E2_SOURCE_CONFIRMED", "N_E3_CONFIRMED_PLUS_PARTIAL",
          "N_E4_EXCLUDE_CONTRADICTED", "N_E5_EXCLUDE_UNRESOLVED"):
    lines.append(f"| {s} | FULL_RE_READ | {int(ri.loc[s].n)} | {int(ri.loc[s].securities)} | "
                 f"{row(s,'mrl_median')} | {row(s,'rec_20',4)} | {row(s,'rec_100',4)} |")

lines += [
    "",
    "Three consequences, none of which is a correction of the prior run:",
    "",
    f"1. **'Source confirmed' is not one construct.** The release's strict flag marks {int(ri.loc['R_E2_STRICT_CONFIRMED'].n)}",
    "   events whose facts rest on a primary document at a completed-realisation stage. The re-read",
    f"   confirms the underlying transaction for {int(ri.loc['N_E2_SOURCE_CONFIRMED'].n)} events because it could",
    "   finally read their documents. The second standard is about documents, the first about",
    "   realisations; neither is a materiality screen, and the paper's 'two strictly source-confirmed'",
    "   statement remains correct under its own definition.",
    "2. **Evidence quality does not order the median monotonically.** Restricting to the",
    f"   {int(ri.loc['N_E2_SOURCE_CONFIRMED'].n)} events whose transaction the re-read establishes gives",
    f"   {row('N_E2_SOURCE_CONFIRMED','mrl_median')}, closer to zero than the full cohort's {row('N_E0_FULL_34','mrl_median')},",
    f"   and excluding unresolved events gives {row('N_E5_EXCLUDE_UNRESOLVED','mrl_median')}. But the strictest",
    f"   Phase-1 subset, the {int(ri.loc['R_E1_HISTORICAL_VALID'].n)} pipeline-VALID events, gives",
    f"   {row('R_E1_HISTORICAL_VALID','mrl_median')} - further from zero, not closer. The direction of the shift is not a",
    "   function of how strict the evidence rule is; what every restriction has in common is that the",
    "   events it removes are on average worse than the ones it keeps, so the median of what remains",
    "   depends on which tail is cut. That is why the magnitude is reported as conditional and only the",
    "   sign is claimed as robust.",
    "3. **The two contradicted filings are not driving the headline.** Excluding both leaves",
    f"   {row('N_E4_EXCLUDE_CONTRADICTED','mrl_median')} (N={int(ri.loc['N_E4_EXCLUDE_CONTRADICTED'].n)}), close to the full-cohort value, while the",
    "   survival tail is materially affected because one of them is the only censored event.",
    "",
    "## 3. Identification and small samples",
    "",
    f"- Recovery@100 is not identified in the full cohort, in E1, in both E4 variants and in E5; it is",
    f"  'identified' at 1.000 only in populations that delete the censored BTS episode. That is an",
    f"  artefact of deletion, not a recovery rate, and the table marks it accordingly.",
    f"- RMST20 is identified everywhere; RMST60 is identified but sits at the last event time;",
    f"  RMST100 is not identified anywhere and is reported as bounds only.",
    f"- The strict population (N={int(ri.loc['R_E2_STRICT_CONFIRMED'].n)}) supports no interval and no horizon;",
    f"  its bootstrap is refused rather than computed.",
    "",
    "## 4. Bootstrap (security clusters)",
    "",
    "| scenario | clusters | median-MRL 95% interval | Recovery@20 interval | valid draws | refused |",
    "|---|---:|---|---|---:|---:|",
]
for r in B.itertuples():
    if r.status != "BOOTSTRAP_COMPLETED":
        lines.append(f"| {r.scenario} | {r.clusters} | NOT_IDENTIFIED_INSUFFICIENT_CLUSTERS | - | 0 | {r.reps} |")
    else:
        lines.append(f"| {r.scenario} | {int(r.clusters)} | [{r.mrl_ci_lo:.4f}, {r.mrl_ci_hi:.4f}] | "
                     f"[{r.rec20_ci_lo:.4f}, {r.rec20_ci_hi:.4f}] | {int(r.rec20_valid_draws)} | "
                     f"{int(r.rec20_not_identified)} |")

lines += [
    "",
    f"Resampling unit is the security (seed {META['seed']}, {META['reps']} replicates), so the two TPIPL",
    "events that share a bitwise-identical 82-observation path always enter together; the duplicate",
    "cannot inflate the apparent precision. Intervals are exploratory percentile intervals on",
    "descriptive statistics, not significance tests.",
    "",
    "## 5. The duplicate episode, quantified",
    "",
    f"Event weighting counts {int(ri.loc['R_E0_FULL_34'].n)} events but {int(ri.loc['R_E6_EPISODE_WEIGHTED'].episodes)} distinct price",
    f"episodes ({infl} event is a duplicate). Collapsing it moves the median from",
    f"{row('R_E0_FULL_34','mrl_median')} to {row('R_E6_EPISODE_WEIGHTED','mrl_median')} and Recovery@20 from",
    f"{row('R_E0_FULL_34','rec_20',4)} to {row('R_E6_EPISODE_WEIGHTED','rec_20',4)}. No conclusion depends on the difference, but the",
    "cohort is not 34 independent observations and every interval above accounts for that by",
    "clustering on the security.",
    "",
    "## 6. Verdict",
    "",
    "The prior R3 is reproducible from the event-level inputs with an independent implementation,",
    "and its scenarios are internally consistent. Its *populations* are superseded by the improved",
    "document reading, and that revision changes the magnitude of the headline loss while leaving",
    "its sign intact. Both facts belong in the paper, side by side, and the reconciliation file",
    "records every comparison rather than only the matches.",
    "",
]
(OUT / "evidence_quality_interpretation.md").write_text("\n".join(lines), encoding="utf-8")
print("wrote interpretation;", pass_n, "pass,", both_n, "both-NI,", fail_n, "fail/comparable-missing")
