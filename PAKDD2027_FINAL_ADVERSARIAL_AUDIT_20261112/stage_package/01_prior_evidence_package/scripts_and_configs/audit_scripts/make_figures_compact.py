"""Re-render the two LNCS figures from the sealed release's own data CSVs.

This is an audit-side copy of the manuscript's `scripts/make_figures.py`. The only
change is the canvas geometry: both figures are made *shorter* rather than scaled
down, so that the point size of every label stays at the manuscript's declared size
(7.2-7.5 pt) while the figures occupy less vertical space on the page. No data,
grouping, ordering, colour or annotation is altered, and no new computation is
performed: both figures are drawn from the same sealed inputs as the originals.

Usage: python make_figures_compact.py <release_dir> <out_dir>
"""
import sys
import pathlib

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REL = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
OUT.mkdir(exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 7.5, "axes.titlesize": 8,
    "axes.labelsize": 7.5, "xtick.labelsize": 7.4, "ytick.labelsize": 7.2,
    "pdf.fonttype": 42, "svg.hashsalt": "fixed",
    "axes.spines.top": False, "axes.spines.right": False,
})
BLUE, ORANGE, GREY = "#1f5fa8", "#b35400", "#555555"

# ---- Figure 1: matched pairs (source-linked only) ----
m = pd.read_csv(REL / "figures/figure4_matched_impact_data.csv")
m = m[m.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT"].copy()
assert len(m) == 18, len(m)

c = pd.read_csv(REL / "COMMON_SUPPORT_ANALYSIS.csv")
c = c[(c.design == "IDENTICAL_CALENDAR_INTERSECTION")
      & (c.match_scope == "SOURCE_LINKED_UNDERLYING_EVENT")].set_index("underlying_event_id")
m["cal"] = m.underlying_event_id.map(
    lambda u: c.loc[u, "paired_common_mrl_delta"] if c.loc[u, "supported"] else np.nan)
m = m.sort_values(["paired_mrl_delta", "ticker"], ascending=[True, True]).reset_index(drop=True)
y = np.arange(len(m))

# geometry only: height reduced from 2.65 to 2.05 in; width unchanged so fonts keep size
fig, ax = plt.subplots(1, 2, figsize=(4.8, 2.05), sharey=True,
                       gridspec_kw={"width_ratios": [1.35, 1]})
for k, r in m.iterrows():
    col = ORANGE if r.root_replaced else BLUE
    mk = "s" if (not r.paths_unchanged and not r.root_replaced) else "o"
    ax[0].plot(100 * r.paired_mrl_delta, k, mk, color=col, ms=3.4)
    if np.isfinite(r.cal):
        ax[1].plot(100 * r.cal, k, mk, color=col, ms=3.4)
    else:
        ax[1].text(0.4, k, "no common dates", va="center", fontsize=6.2, color=GREY)

for a in ax:
    a.axvline(0, color=GREY, lw=0.7)
    a.grid(axis="x", color="#e6e6e6", lw=0.6)
    a.set_axisbelow(True)

CODE = {"Indonesia": "ID", "Malaysia": "MY", "Thailand": "TH", "Vietnam": "VN"}
lab = [f"{t} ({CODE[mk]})" for t, mk in zip(m.ticker, m.market)]
ax[0].set_yticks(y, lab)
ax[0].invert_yaxis()
ax[0].set_title("(a) Full retained path (18 pairs)")
ax[1].set_title("(b) Identical dates (17 pairs)")
ax[0].set_xlabel("Final $-$ B0 MRL (pp)")
ax[1].set_xlabel("Final $-$ B0 MRL (pp)")

from matplotlib.lines import Line2D
h = [Line2D([], [], marker="o", ls="", color=ORANGE, ms=3.4, label="root disclosure replaced"),
     Line2D([], [], marker="s", ls="", color=BLUE, ms=3.4, label="boundary changed only"),
     Line2D([], [], marker="o", ls="", color=BLUE, ms=3.4, label="path unchanged")]
fig.legend(handles=h, loc="lower center", ncol=3, frameon=False, fontsize=6.8,
           bbox_to_anchor=(0.55, -0.02))
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "fig_matched.pdf")
fig.savefig(OUT / "fig_matched.png", dpi=300)
plt.close(fig)

# ---- Figure 2: KM cumulative recovery with identification boundary ----
k = pd.read_csv(REL / "outputs/FINAL_KM_CURVES.csv")
# geometry only: height reduced from 1.85 to 1.35 in; width unchanged
fig, ax = plt.subplots(figsize=(4.8, 1.35))
for cond, col, name in [("B0_ORIGINAL_FROZEN", BLUE, "B0 original (N=57)"),
                        ("FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS", ORANGE, "Final (N=34)")]:
    g = k[k.condition == cond].sort_values("time")
    t = np.r_[0, g.time.to_numpy()]
    s = np.r_[1, g.S.to_numpy()]
    ax.step(t, 1 - s, where="post", color=col, lw=1.3, label=name)
    cens = g[g.censored > 0]
    ax.plot(cens.time, 1 - cens.S, "|", color=col, ms=6, mew=1.1)
    tmax = g.time.max()
    if g.S.iloc[-1] > 0:
        ax.axvspan(tmax, 100, color="#e9e9e9", zorder=0)
        ax.text((tmax + 100) / 2, 0.30,
                "final tail not identified\n(last time %d is censored,\n" % int(tmax)
                + r"$\hat{S}$" + "=%.4f)" % g.S.iloc[-1],
                ha="center", fontsize=6.6, color=GREY)

ax.set_xlim(0, 100)
ax.set_ylim(0, 1.02)
ax.set_xlabel("Valid-observation clock (observations after event session)")
ax.set_ylabel("KM cumulative recovery")
ax.grid(color="#eeeeee", lw=0.6)
ax.legend(loc="lower right", frameon=False, fontsize=7)
fig.tight_layout()
fig.savefig(OUT / "fig_km.pdf")
fig.savefig(OUT / "fig_km.png", dpi=300)
plt.close(fig)
print("ok")
