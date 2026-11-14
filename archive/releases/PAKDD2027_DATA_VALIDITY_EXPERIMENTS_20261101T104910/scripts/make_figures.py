"""Figures regenerated from executed outputs in ../outputs (no new computation of results)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

WS = Path(__file__).resolve().parents[1]
O, F = WS / "outputs", WS / "figures"
B0C, B5C, GREY = "#8c1d40", "#2c6e8f", "#7f7f7f"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})


def save(fig, name):
    fig.tight_layout(); fig.savefig(F / name, dpi=200); plt.close(fig)


comp = pd.read_csv(O / "COHORT_COMPOSITION_CHANGES.csv")
flow = comp[comp.dimension == "cohort_flow"]
# 1 cohort flow
fig, ax = plt.subplots(figsize=(8.6, 4.4))
conds = ["B0_ORIGINAL_FROZEN", "B5_INTEGRATED_CORRECTED"]
cats = ["OUTCOME_ELIGIBLE", "SEMANTIC_INVALID", "DUPLICATE_OR_UPDATE", "RIGHTS_TERMS_UNAVAILABLE", "ZERO_RETAINED_CLOCK",
        "REFERENCE_STALENESS_EXCEEDS_CEILING", "FROZEN_TECHNICAL_FAIL_NO_PERMITTED_SERIES"]
cols = ["#2c6e8f", "#c0504d", "#e39b3a", "#8064a2", "#9bbb59", "#4bacc6", GREY]
left = np.zeros(2)
for c, col in zip(cats, cols):
    v = np.array([flow[(flow.condition == k) & (flow.value == c)].outcome_events.sum() for k in conds])
    ax.barh(["B0 original (frozen)", "B5 integrated corrected"], v, left=left, color=col, label=c.replace("_", " ").lower())
    for i, (l, w) in enumerate(zip(left, v)):
        if w >= 3:
            ax.text(l + w / 2, i, str(int(w)), ha="center", va="center", color="white", fontsize=8)
    left += v
ax.set_xlabel("Registry rows (107)"); ax.set_title("Cohort flow: original vs corrected pipeline")
ax.legend(frameon=False, fontsize=7, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.18))
save(fig, "FIG1_COHORT_FLOW_B0_VS_B5.png")

# 2 QC detection effectiveness
e = pd.read_csv(O / "QC_DETECTION_EFFECTIVENESS.csv")
e = e[e.precision.notna()]
fig, ax = plt.subplots(figsize=(8.6, 4.8))
y = np.arange(len(e))
def ci(s):
    s = str(s)
    return (np.nan, np.nan) if not s.startswith("[") else tuple(float(v) for v in s.strip("[]").split(","))
for i, r in enumerate(e.itertuples()):
    lo, hi = ci(r.precision_ci95)
    ax.errorbar(r.precision, i + 0.15, xerr=[[r.precision - lo], [hi - r.precision]], fmt="o", color=B5C, capsize=3, label="precision" if i == 0 else None)
    rec = pd.to_numeric(r.recall, errors="coerce")
    if np.isfinite(rec):
        lo, hi = ci(r.recall_ci95)
        ax.errorbar(rec, i - 0.15, xerr=[[rec - lo], [hi - rec]], fmt="s", color=B0C, capsize=3, label="recall" if i == 0 else None)
ax.set_yticks(y, [f"{g[:52]}\n({s.split('_')[0].lower()})" for g, s in zip(e.gate, e.evaluation_set)], fontsize=6.5)
ax.set_xlim(0, 1.05); ax.set_xlabel("Estimate with Wilson 95% CI (unweighted sample counts)")
ax.set_title("QC detection effectiveness (registry: in-sample; heldout: blinded AI labels, not human-verified)", fontsize=8.5)
ax.legend(frameon=False, fontsize=8)
save(fig, "FIG2_QC_DETECTION_EFFECTIVENESS.png")

# 3 before/after family errors
led = pd.read_csv(O / "EVENT_ADJUDICATION_LEDGER.csv")
fam = led.groupby(["original_family", "adjudication_status"]).size().unstack(fill_value=0)
fam = fam.loc[fam.sum(axis=1).sort_values().index]
fig, ax = plt.subplots(figsize=(8.6, 4.8))
colors = {"CONFIRMED_VALID": "#2c6e8f", "WRONG_EVENT_FAMILY": "#e39b3a", "REQUIRES_HUMAN_REVIEW": "#9bbb59",
          "DUPLICATE_OR_UPDATE": "#8064a2", "CONFIRMED_INVALID": "#c0504d", "INSUFFICIENT_EVIDENCE": GREY}
left = np.zeros(len(fam))
for s in [c for c in colors if c in fam.columns]:
    ax.barh(fam.index, fam[s], left=left, color=colors[s], label=s.replace("_", " ").lower()); left += fam[s].to_numpy()
ax.set_xlabel("Frozen registry rows"); ax.set_title("Frozen event family (all labelled valid in B0) vs corrected adjudication")
ax.legend(frameon=False, fontsize=7)
save(fig, "FIG3_EVENT_FAMILY_ADJUDICATION.png")

# 4 price validity
pv = pd.read_parquet(O / "CORRECTED_PRICE_VALIDITY_FLAGS.parquet")
tab = pv[~pv.clock_eligible].groupby(["market", "validity_class"]).size().unstack(fill_value=0)
fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.8))
tot = pv.groupby("market").size()
axs[0].bar(tot.index, tot, color=GREY, label="all rows (frozen: 100% safe_for_recovery)")
axs[0].bar(tot.index, pv[pv.clock_eligible].groupby("market").size(), color=B5C, label="clock-eligible after QC7")
axs[0].set_title("Price rows retained"); axs[0].legend(frameon=False, fontsize=7)
tab.plot.bar(stacked=True, ax=axs[1], color=["#c0504d", "#e39b3a", "#8064a2"][: tab.shape[1]], rot=0)
axs[1].set_title("Rows removed from the clock"); axs[1].legend(frameon=False, fontsize=6.5)
save(fig, "FIG4_PRICE_VALIDITY_BEFORE_AFTER.png")

# 5 KM curves
km = pd.read_csv(O / "KM_CURVES_B0_B5.csv")
fig, ax = plt.subplots(figsize=(8.6, 4.4))
for k, col, lab in (("B0_ORIGINAL_FROZEN", B0C, "B0 original (N=57)"), ("B5_INTEGRATED_CORRECTED", B5C, "B5 corrected (N=33)"),
                    ("B5_STRICT_EXCLUDING_REVIEW", GREY, "B5 excluding review cases (N=28)")):
    c = km[km.condition == k]
    ax.step(np.r_[0, c.time], np.r_[1, c.S], where="post", color=col, lw=2 if k != "B5_STRICT_EXCLUDING_REVIEW" else 1.2,
            ls="-" if k != "B5_STRICT_EXCLUDING_REVIEW" else "--", label=lab)
ax.set_xlabel("Valid post-event observations"); ax.set_ylabel("Probability not yet at/above reference")
ax.set_title("Kaplan–Meier: original vs corrected cohort"); ax.legend(frameon=False); ax.set_xlim(0, 240)
save(fig, "FIG5_KM_ORIGINAL_VS_CORRECTED.png")

# 6 MRL distribution
o0 = pd.read_csv(WS.parent / "paper2_final_submission" / "P2_FINAL_EVENT_LEVEL_OUTCOMES.csv")
o5 = pd.read_csv(O / "CORRECTED_EVENT_LEVEL_OUTCOMES.csv")
fig, ax = plt.subplots(figsize=(8.6, 4.0))
data = [o0.maximum_reference_relative_loss_full * 100, o5.mrl_full * 100]
ax.boxplot(data, vert=False, widths=0.5, tick_labels=["B0 original (N=57)", "B5 corrected (N=33)"])
rng = np.random.default_rng(1)
for i, d in enumerate(data, 1):
    ax.scatter(d, i + rng.uniform(-0.15, 0.15, len(d)), s=10, color=[B0C, B5C][i - 1], alpha=0.6)
ax.axvline(0, color="#999999", lw=0.8); ax.set_xlabel("Full-path maximum reference-relative loss (%)")
ax.set_title("MRL distribution before and after correction")
save(fig, "FIG6_MRL_DISTRIBUTION_CHANGE.png")

# 7 ablation
ab = pd.read_csv(O / "QC_ABLATION_RESULTS.csv").set_index("condition")
order = ["B0_ORIGINAL_FROZEN", "B5_INTEGRATED_CORRECTED", "B5_WITHOUT_SEMANTIC", "B5_WITHOUT_CANONICAL", "B5_WITHOUT_PRICE_CLOCK",
         "B5_WITHOUT_REFERENCE", "B5_WITHOUT_PRICE_CLOCK_AND_REFERENCE", "B5_WITHOUT_CORP_ACTION", "B5_WITHOUT_BOUNDARIES"]
ab = ab.loc[order]
defects = ab[["defect_invalid_semantic_in_cohort", "defect_duplicate_or_update_in_cohort", "defect_rights_misfamily_in_cohort", "defect_stale_reference_in_cohort"]]
fig, axs = plt.subplots(1, 2, figsize=(8.6, 4.4), sharey=True)
left = np.zeros(len(ab))
for c, col in zip(defects.columns, ["#c0504d", "#8064a2", "#e39b3a", "#4bacc6"]):
    axs[0].barh(ab.index, defects[c], left=left, color=col, label=c.replace("defect_", "").replace("_in_cohort", "").replace("_", " ")); left += defects[c]
axs[0].set_xlabel("Reference-confirmed defects in outcome cohort"); axs[0].legend(frameon=False, fontsize=6.5); axs[0].invert_yaxis()
axs[1].barh(ab.index, ab.outcome_n, color=GREY); axs[1].set_xlabel("Outcome-eligible events")
for i, (n, r) in enumerate(zip(ab.outcome_n, ab.km_rec_100)):
    axs[1].text(n + 0.5, i, f"R@100 {r*100:.1f}%", va="center", fontsize=7)
axs[0].set_yticks(range(len(ab)), [i.replace("B5_WITHOUT_", "B5 − ").replace("_", " ").lower() for i in ab.index], fontsize=7)
fig.suptitle("Ablation: defects re-admitted and cohort size", fontsize=10)
save(fig, "FIG7_QC_ABLATION_IMPACT.png")

# 8 event-level attribution
at = pd.read_csv(O / "EVENT_LEVEL_CHANGE_ATTRIBUTION.csv", keep_default_na=False)
cnt = at.change_category.str.split(";").explode().value_counts()
fig, ax = plt.subplots(figsize=(8.6, 4.0))
ax.barh(cnt.index[::-1], cnt.values[::-1], color=[B5C if c == "UNCHANGED" else B0C for c in cnt.index[::-1]])
for i, v in enumerate(cnt.values[::-1]):
    ax.text(v + 0.3, i, str(v), va="center", fontsize=8)
ax.set_xlabel("Events (union of B0 and B5 cohorts)"); ax.set_title("Event-level attribution of downstream changes (B0 → B5)")
save(fig, "FIG8_EVENT_LEVEL_ATTRIBUTION.png")
print("figures:", sorted(p.name for p in F.glob("*.png")))
