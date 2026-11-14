"""Append S9 (R3 scenarios) and S10 (R2 look-ahead) to the supplementary document."""
from pathlib import Path

import numpy as np
import pandas as pd

W = Path(r"K:/PAKDD27_FINAL_EXPERIMENTS_20261114")
MS = W / "MANUSCRIPT"
TABS = MS / "tabs"

R3 = pd.read_csv(W / "R3/evidence_quality_independent_results.csv")
LA = pd.read_csv(W / "R2/boundary_policy_lookahead.csv")


def esc(s):
    return str(s).replace("\\", "").replace("&", r"\&").replace("%", r"\%").replace("_", r"\_")


def fmt(v, nd=4):
    if isinstance(v, str):
        return esc(v)
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return "NI"
    return f"{v:.{nd}f}"


def longtable(df, cols, heads, caption, label):
    spec = "".join("r" if pd.api.types.is_numeric_dtype(df[c]) else "l" for c in cols)
    body = "\n".join(" & ".join(fmt(r[c]) for c in cols) + r" \\" for _, r in df.iterrows())
    head = " & ".join(heads) + r" \\"
    return "\n".join([r"\begin{longtable}{@{}" + spec + "@{}}",
                      r"\caption{" + caption + r"}\label{" + label + r"}\\",
                      r"\toprule", head, r"\midrule", r"\endfirsthead",
                      r"\toprule", head, r"\midrule", r"\endhead",
                      r"\bottomrule", r"\endfoot", body, r"\end{longtable}", ""])


R3 = R3.copy()
LAB = {
    "R_E0_FULL_34": "E0 full cohort (prior instrument)",
    "R_E1_HISTORICAL_VALID": "E1 pipeline VALID",
    "R_E2_STRICT_CONFIRMED": "E2 strict source-confirmed",
    "R_E3_CONFIRMED_PLUS_SUPPORTED": "E3 confirmed + supported",
    "R_E4_EXCLUDE_CONTRADICTED": "E4 exclude contradicted",
    "R_E5_EXCLUDE_UNRESOLVED": "E5 exclude unresolved",
    "R_E6_EVENT_WEIGHTED": "E6 event-weighted",
    "R_E6_EPISODE_WEIGHTED": "E6 episode-weighted",
    "N_E0_FULL_34": "E0 full cohort (revised instrument)",
    "N_E2_SOURCE_CONFIRMED": "E2 document-confirmed",
    "N_E3_CONFIRMED_PLUS_PARTIAL": "E3 confirmed + partial",
    "N_E4_EXCLUDE_CONTRADICTED": "E4 exclude contradicted",
    "N_E5_EXCLUDE_UNRESOLVED": "E5 exclude unresolved",
}
R3["scenario"] = R3.scenario.map(lambda s: LAB.get(s, s))
s9 = longtable(R3, ["scenario", "instrument", "n", "securities", "episodes", "mrl_median", "mrl_mean",
                    "rec_20", "rec_40", "rec_100", "rmst_20", "censored"],
               ["scenario", "instrument", "N", "sec.", "episodes", "med MRL", "mean MRL", "Rec@20",
                "Rec@40", "Rec@100", "RMST20", "cens."],
               "Evidence-quality scenarios, rebuilt with an independent implementation. Scenarios marked "
               "\\emph{prior instrument} reproduce the earlier run exactly; those marked \\emph{revised "
               "instrument} use the full-document re-read and therefore contain different events. "
               "NI = not identified.", "tab:s9_r3")

LA2 = LA.copy()
LA2["knowable_by"] = LA2.knowable_by.astype(str).str.slice(0, 10)
s10 = longtable(LA2, ["event_id", "session", "eligible", "knowable_by", "lag_days"],
                ["candidate event", "session", "outcome-eligible", "eligibility settled on", "lag (days)"],
                "Look-ahead test for Policy B. Every candidate the rule would truncate on is settled "
                "only after its own session, so the decision cannot be taken in real time.",
                "tab:s10_lookahead")

(TABS / "s9.tex").write_text(s9, encoding="utf-8")
(TABS / "s10.tex").write_text(s10, encoding="utf-8")

sup = MS / "supplementary.tex"
txt = sup.read_text(encoding="utf-8")
add = r"""
\section*{S9 Evidence-quality scenarios (independent rebuild)}
\input{tabs/s9}
\section*{S10 Boundary-policy look-ahead test}
\input{tabs/s10}
"""
if "tabs/s9" not in txt:
    txt = txt.replace(r"\end{document}", add + "\n" + r"\end{document}")
    sup.write_text(txt, encoding="utf-8")
print("appended S9 and S10")
