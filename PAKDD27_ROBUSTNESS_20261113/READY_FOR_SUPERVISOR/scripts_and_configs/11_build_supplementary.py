"""Build the Supplementary Information LaTeX (and PDF) from the executed result tables."""
import sys
sys.path.insert(0, r"K:/PAKDD27_ROBUSTNESS_20261113/scripts")
import numpy as np
import pandas as pd
import rb_core as rc

W = rc.WORK
OUT = W / "manuscript"
OUT.mkdir(parents=True, exist_ok=True)

def esc(s):
    s = str(s)
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("_", r"\_"),
                 ("#", r"\#"), ("$", r"\$"), ("{", r"\{"), ("}", r"\}")):
        s = s.replace(a, b)
    return s

def num(x, nd=4):
    if isinstance(x, str):
        return esc(x)
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "NI"
    return f"{x:.{nd}f}"

def table(df, cols, headers, caption, label, font=r"\scriptsize", nd=4):
    spec = "".join("r" if pd.api.types.is_numeric_dtype(df[c]) else "l" for c in cols)
    body = []
    for r in df[cols].itertuples(index=False):
        cells = []
        for c, v in zip(cols, r):
            cells.append(num(v, nd) if isinstance(v, (int, float, np.floating, np.integer)) else esc(v))
        body.append(" & ".join(cells) + r" \\")
    return "\n".join([
        r"\begin{longtable}{@{}" + spec + "@{}}",
        r"\caption{" + caption + r"}\label{" + label + r"}\\",
        r"\toprule",
        " & ".join(headers) + r" \\",
        r"\midrule",
        r"\endfirsthead",
        r"\toprule",
        " & ".join(headers) + r" \\",
        r"\midrule",
        r"\endhead",
        r"\bottomrule",
        r"\endfoot",
        *body,
        r"\end{longtable}", ""])

loso = pd.read_csv(W / "robustness/loso_security_results.csv")
ev_l = loso[loso.weighting == "EVENT"].copy()
LBL = {"R1.0_FULL_BASELINE": "baseline (34 events)",
       "R1.1_REMOVE_BTS": "remove BTS",
       "R1.2_REMOVE_SAB": "remove SAB",
       "R1.3_REMOVE_BTS_AND_SAB": "remove BTS and SAB"}
ev_l["scenario"] = ev_l.scenario.map(lambda s: LBL.get(s, "omit " + s.replace("R1.4_OMIT_", "") if s.startswith("R1.4_OMIT_") else s))
S1 = table(ev_l, ["scenario", "n", "securities", "mrl_full_median", "mrl_full_mean", "km_rec_20",
                  "km_rec_40", "km_rec_60", "relapse_n", "relapse_den", "censored"],
           ["scenario", "N", "sec.", "med MRL", "mean MRL", "Rec@20", "Rec@40", "Rec@60", "relapse", "den.", "cens."],
           "Leave-one-security-out and BTS/SAB scenarios, event-weighted. Recovery@60 is the last identified "
           "horizon; Recovery@100 is not identified in every scenario that retains the censored BTS episode.",
           "tab:s1_loso")

bev = pd.read_csv(W / "robustness/boundary_policy_event_level.csv")
bch = bev[(bev.path_changed_B) | (bev.path_changed_C) | (bev.path_changed_A0)].copy()
bch["boundary_A"] = bch.boundary_A.astype(str).str.slice(0, 10)
bch["boundary_C"] = bch.boundary_C.astype(str).str.slice(0, 10)
bch["boundary_A0"] = bch.boundary_A0.astype(str).str.slice(0, 10)
S2 = table(bch, ["ticker", "boundary_A", "boundary_C", "boundary_A0", "path_n_A", "path_n_C", "path_n_A0",
                 "mrl_full_A", "mrl_full_C", "mrl_full_A0"],
           ["ticker", "A bound.", "C bound.", "A0 bound.", "n A", "n C", "n A0", "MRL A", "MRL C", "MRL A0"],
           "Events whose observation window changes under an alternative boundary policy. Policy A = next active "
           "event, C = next disclosure of any kind, A0 = historical frozen session. \\emph{ni} = no valid "
           "observation retained.", "tab:s2_boundary")

mem = pd.read_csv(W / "robustness/evidence_quality_event_membership.csv")
piv = mem.pivot_table(index=["event_id", "ticker", "evidence_class"], columns="scenario",
                      values="included", aggfunc="first").reset_index()
piv = piv.rename(columns={"event_id": "event", "evidence_class": "evidence class"})
scen_order = ["E0_ORIGINAL_34", "E1_HISTORICAL_VALID_ONLY", "E2_SOURCE_CONFIRMED_ONLY",
              "E3_CONFIRMED_PLUS_SUPPORTED", "E4_EXCLUDE_CONTRADICTED", "E5_EXCLUDE_UNRESOLVED",
              "E6_EPISODE_WEIGHTED"]
for s in scen_order:
    if s in piv.columns:
        piv[s] = piv[s].map(lambda v: "Y" if str(v).lower().startswith("true") else "n")
S3 = table(piv, ["event", "ticker", "evidence class"] + [c for c in scen_order if c in piv.columns],
           ["event", "ticker", "evidence class", "E0", "E1", "E2", "E3", "E4", "E5", "E6ep"],
           "Event-level membership of the seven evidence-quality sensitivity populations. "
           "Y = included, n = excluded. E4B is identical to E0 because no event carries a formal "
           "contradiction and is omitted.", "tab:s3_evidence")

gs = pd.read_csv(W / "ablations/gate_summary.csv")
gs["gate"] = gs.removed_gate.fillna("(none: full pipeline)").replace("", "(none: full pipeline)")
gs.loc[gs.gate == "", "gate"] = "(none: full pipeline)"
S4 = table(gs, ["gate", "n", "securities", "active_underlying_n", "mrl_full_median", "mrl_full_mean",
                "recoveries", "censored", "km_rec_20", "km_rec_40", "path_obs_total"],
           ["removed gate", "N", "sec.", "active", "med MRL", "mean MRL", "recov.", "cens.", "Rec@20", "Rec@40", "obs."],
           "Full pipeline and all six one-gate-removal runs, re-executed with the original \\texttt{omit} switch.",
           "tab:s4_gates")

ep = pd.read_csv(W / "READY_FOR_SUPERVISOR/event_error_propagation.csv")
ep["boundary"] = ep.boundary.astype(str).str.slice(0, 10)
ep["evidence_class"] = ep.evidence_class.str.replace("RETAINED_COMPARABILITY_POLICY_UNDERLYING_UNRESOLVED_", "RETAINED_", regex=False) \
                                   .str.replace("SOURCE_SUPPORTED_INTERPRETATION_", "SUPPORTED_INTERP_", regex=False)
S5 = table(ep, ["ticker", "market", "evidence_class", "historical_underlying_validity",
                "reference_price", "path_observations", "t_bottom", "duration", "recovered",
                "censor", "mrl_full", "death_of_path_trigger"],
           ["ticker", "market", "evidence class", "underlying", "ref.", "obs.", "$t_{bot}$",
            "dur.", "rec.", "censor", "MRL", "path end"],
           "The 34-event analytical cohort: evidence classification, observation support and outcome. "
           "Every value is recomputed from the shipped panel.", "tab:s5_events", nd=2)

mm = pd.read_csv(rc.ROOT / "MATCHED_EVENT_COMPARISON.csv")
mm = mm[(mm.membership == "MATCHED") & (mm.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT")].copy()
mm["pair"] = mm.ticker
S6 = table(mm, ["pair", "historical_path_n", "final_path_n", "historical_mrl", "final_mrl",
                "paired_mrl_delta", "root_replaced", "boundary_changed", "reference_changed"],
           ["ticker", "$n_{B0}$", "$n_{fin}$", "MRL $B0$", "MRL final", "$\\Delta$ MRL", "root repl.", "bnd. chg", "ref. chg"],
           "The 18 source-linked matched pairs. $\\Delta$ MRL is in return units (multiply by 100 for pp).",
           "tab:s6_pairs")

bstat = pd.read_csv(W / "robustness/boundary_policy_cohort_stats.csv")
S7 = table(bstat, ["policy", "n", "securities", "events_with_no_support", "mrl_full_median",
                   "mrl_full_mean", "recoveries", "censored", "km_rec_20", "km_rec_40", "rmst20", "rmst60"],
           ["policy", "N", "sec.", "no support", "med MRL", "mean MRL", "recov.", "cens.", "Rec@20", "Rec@40", "RMST20", "RMST60"],
           "Cohort statistics under the four boundary policies, computed on the events that retain observation support.",
           "tab:s7_boundary_cohort")

evq = pd.read_csv(W / "robustness/evidence_quality_scenarios.csv")
S8 = table(evq, ["scenario", "n", "n_securities", "mrl_full_median", "mrl_full_mean", "mrl_full_q25",
                 "mrl_full_q75", "km_rec_20", "km_rec_40", "km_rec_60", "km_rec_100", "rmst20", "rmst60", "censored"],
           ["scenario", "N", "sec.", "med MRL", "mean", "q25", "q75", "Rec@20", "Rec@40", "Rec@60", "Rec@100", "RMST20", "RMST60", "cens."],
           "Evidence-quality sensitivity populations. NI = not identified at that horizon.",
           "tab:s8_evidence_stats")

doc = r"""\documentclass[11pt]{article}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage[margin=2cm]{geometry}
\usepackage{booktabs,longtable,array}
\usepackage{amsmath}
\usepackage[hidelinks]{hyperref}
\usepackage{caption}
\captionsetup{font=small}
\title{Supplementary Information\\[2pt]
\large Robustness, Sensitivity and Ablation Verification for\\
\emph{When Financial Event Data Fail}}
\author{PAKDD 2027 robustness package, 13 November 2026}
\date{}
\begin{document}
\maketitle

\noindent This supplement contains the complete tables behind the robustness subsection of the
manuscript. Every number was produced by the scripts in \texttt{scripts/} from the frozen release
\path{paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z}; no value is transcribed from an
archive. \texttt{NI} marks an estimand that is not identified at that horizon. Percentages are in
return units unless a column header states pp.

\section*{S1 Leave-one-security-out}
\input{tabs/s1}
\section*{S2 Boundary policy}
\input{tabs/s2}
\section*{S3 Evidence-quality membership}
\input{tabs/s3}
\section*{S4 Six gate-removal ablations}
\input{tabs/s4}
\section*{S5 The 34-event cohort}
\input{tabs/s5}
\section*{S6 The 18 source-linked matched pairs}
\input{tabs/s6}
\section*{S7 Boundary-policy cohort statistics}
\input{tabs/s7}
\section*{S8 Evidence-quality cohort statistics}
\input{tabs/s8}

\section*{Notes on identification}
Recovery@100 and RMST100 are not identified in the full cohort: the largest observed duration is a
censoring with survival above zero, so the risk set is exhausted by censoring rather than by events.
Only the lower bound $1-S(t_{\max})$ and the closed interval $[1-S(t_{\max}),1]$ are available, and
RMST beyond $t_{\max}$ is reported as a bound, never as a point estimate. Recovery@60 is identified
but sits exactly at the last event time, so it should not be read as a stable 60-day rate.

\end{document}
"""

(OUT / "tabs").mkdir(parents=True, exist_ok=True)
for name, body in (("s1", S1), ("s2", S2), ("s3", S3), ("s4", S4),
                   ("s5", S5), ("s6", S6), ("s7", S7), ("s8", S8)):
    (OUT / "tabs" / f"{name}.tex").write_text(body, encoding="utf-8")
(OUT / "supplementary.tex").write_text(doc, encoding="utf-8")
print("wrote supplementary.tex and", len(list((OUT / 'tabs').glob('*.tex'))), "tables")
