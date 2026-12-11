"""Charts for the Test B regional extension."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
BLUE, ORANGE, BLUE_LIGHT, ORANGE_LIGHT = "#257de0", "#f47230", "#84b9f3", "#f9b48f"
TEXT, TEXT2, GRID, NEUTRAL, SHADE = "#191919", "#666666", "#e6e6e6", "#8c8c8c", "#f2f2f2"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": TEXT2, "xtick.color": TEXT2,
                     "ytick.color": TEXT2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 10, "axes.titlecolor": TEXT})


def qnum(qs):
    p = pd.PeriodIndex(qs, freq="Q")
    return p.year + (p.quarter - 1) / 4 + 0.125


# ---- Figure R1: locals' event study, industry-level vs same industry across regions
ind = pd.read_csv(RES / "event_study.csv")
ind = ind[(ind.level == "group") & (~ind.detrended)]
reg = pd.read_csv(RES / "regional_event_study.csv")
fig, axes = plt.subplots(1, 2, figsize=(10, 4.3), sharey=False)
for ax, outcome, title in ((axes[0], "migrant", "Migrant employees"),
                           (axes[1], "citizen", "Local employees (citizens and 5+ year residents)")):
    for d, col, colL, lab in ((ind[ind.outcome == outcome], ORANGE, ORANGE_LIGHT, "Across industries (28 groups)"),
                              (reg[reg.outcome == outcome], BLUE, BLUE_LIGHT,
                               "Same industry across regions (304 cells)")):
        d = d.copy()
        d["x"] = qnum(d.quarter)
        d = pd.concat([d, pd.DataFrame({"x": [qnum(["2019Q4"])[0]], "b": [0.0], "se": [0.0]})]).sort_values("x")
        ax.fill_between(d.x, d.b - 1.96 * d.se, d.b + 1.96 * d.se, color=colL, alpha=0.35, linewidth=0)
        ax.plot(d.x, d.b, color=col, linewidth=1.8, label=lab)
    ax.axvspan(2020.2, 2022.6, color=SHADE, zorder=0, linewidth=0)
    ax.axhline(0, color=TEXT2, linewidth=0.8)
    ax.set_title(title, loc="left")
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.set_xlim(2015, 2026.6)
axes[0].set_ylabel("% difference vs 2019Q4,\nper 10 points of migrant reliance")
axes[1].legend(frameon=False, loc="lower left", fontsize=8)
fig.suptitle("Comparing the same industry across regions, locals gained a little while migrants were away and were not\n"
             "pushed out when they returned: the post-2023 fall in the industry comparison came from national industry slumps",
             x=0.01, y=0.97, ha="left", fontsize=10.5, color=TEXT)
fig.text(0.01, 0.01, "Orange: industry and quarter fixed effects. Blue: region x industry cells with cell and industry x quarter "
         "fixed effects (removes every national industry shock), 95% CI clustered by region.\nSeasonal pattern removed. "
         "Source: MBIE Migrant Employment Data (IDI; not official statistics). Shaded: border closed.",
         fontsize=7, color=TEXT2)
fig.subplots_adjust(left=0.09, right=0.98, top=0.8, bottom=0.17, wspace=0.18)
fig.savefig(HERE / "fig_regional_event_study.png", dpi=200)
plt.close(fig)

# ---- Figure R2: locals per migrant job across designs
ld = pd.read_csv(RES / "long_differences.csv")
rl = pd.read_csv(RES / "regional_long_differences.csv")
ROWS = [("Industries (28 groups)", ld, dict(level="group", spec="baseline", outcome="d_citizen")),
        ("Subdivisions within division (84)", ld, dict(level="ANZSIC2_Code", spec="within division", outcome="d_citizen")),
        ("Region x industry cells, no fixed effects", rl, dict(level="region x division", spec="no fixed effects", outcome="citizen")),
        ("Same industry across regions", rl, dict(level="region x division", spec="industry FE", outcome="citizen")),
        ("Same industry across regions, net of trend", rl, dict(level="region x division", spec="industry FE, net of 2017-19 trend", outcome="citizen")),
        ("Industry + region fixed effects", rl, dict(level="region x division", spec="industry + region FE", outcome="citizen")),
        ("Whole regions (16), industry-mix control", rl, dict(level="region", spec="industry mix", outcome="citizen"))]
fig, ax = plt.subplots(figsize=(8.5, 4.6))
for i, (lab, src, f) in enumerate(ROWS):
    for j, (win, col) in enumerate((("shut", BLUE), ("reopen", ORANGE))):
        r = src
        for k, v in f.items():
            r = r[r[k] == v]
        r = r[r.window == win].iloc[0]
        y = i + (-0.17 if j == 0 else 0.17)
        ax.plot([r.ar_lo, r.ar_hi], [y, y], color=col, linewidth=1.6)
        weak = r.F < 10
        ax.scatter([r.b], [y], s=28, zorder=3, color=col, marker="D" if weak else "o",
                   facecolor="white" if weak else col)
ax.axvline(0, color=TEXT2, linewidth=0.8)
ax.axvline(-1, color=NEUTRAL, linewidth=1, linestyle=(0, (4, 2)))
ax.text(-1.03, -0.75, "full displacement", fontsize=7, color=TEXT2, ha="right", va="center")
ax.set_yticks(range(len(ROWS)))
ax.set_yticklabels([r[0] for r in ROWS])
ax.set_ylim(len(ROWS) - 0.5, -1.0)
ax.set_xlim(-2.0, 1.5)
ax.grid(axis="x", color=GRID, linewidth=0.6)
ax.set_xlabel("Local jobs per migrant job (2SLS, 95% Anderson-Rubin interval)")
h = [plt.Line2D([], [], color=BLUE, marker="o", linewidth=1.6), plt.Line2D([], [], color=ORANGE, marker="o", linewidth=1.6)]
fig.legend(h, ["Border closed (2019 to YE Jun 2022)", "Reopened (YE Jun 2022 to YE Jun 2024)"], frameon=False,
           loc="lower center", ncol=2, fontsize=8, bbox_to_anchor=(0.6, 0.04))
fig.suptitle("The reopening 'displacement' appears only when comparing different industries;\n"
             "within the same industry, and across whole regions, local jobs did not fall as migrants arrived",
             x=0.01, y=0.97, ha="left", fontsize=10.5, color=TEXT)
fig.text(0.01, 0.01, "All first-stage F >= 10. Source: MBIE Migrant Employment Data (IDI; not official statistics).",
         fontsize=7, color=TEXT2)
fig.subplots_adjust(left=0.33, right=0.98, top=0.83, bottom=0.22)
fig.savefig(HERE / "fig_regional_designs.png", dpi=200)
plt.close(fig)
print("regional charts written")
