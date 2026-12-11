"""Test H chart: what NZ loses when an NZ-born person moves to Australia, by age, and the annual scale."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
G = pd.read_csv(HERE / "results/loss_by_age_central.csv").set_index("age")
S = pd.read_csv(HERE / "results/annual_scale.csv").iloc[0]
BLUE, ORANGE, BLUE_LIGHT = "#257de0", "#f47230", "#84b9f3"
TEXT, TEXT2, GRID, SHADE = "#191919", "#666666", "#e6e6e6", "#f2f2f2"
plt.rcParams.update({"font.size": 8.5, "axes.edgecolor": GRID, "xtick.color": TEXT2, "ytick.color": TEXT2,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 9, "axes.titlecolor": TEXT})

fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 4.4), gridspec_kw={"width_ratios": [1.6, 1]})
g = G.loc[0:64] / 1000
ax.axhline(0, color=TEXT2, linewidth=0.7)
ax.fill_between(g.index, g.leave, g.stay, where=g.stay >= g.leave, color=ORANGE, alpha=0.15, linewidth=0)
ax.plot(g.index, g.stay, color=BLUE, linewidth=1.8)
ax.plot(g.index, g.leave, color=ORANGE, linewidth=1.8)
ax.text(31, g.stay[31] + 12, "if they stay in NZ", color=BLUE, fontsize=8)
ax.text(14, -30, "if they move to Australia", color=ORANGE, fontsize=8)
ax.annotate(f"NZ loses ${g.loss[25]:.0f}k\nat age 25", xy=(25, (g.stay[25] + g.leave[25]) / 2), xytext=(4, 110),
            fontsize=8, color=TEXT, arrowprops=dict(arrowstyle="-", color=TEXT2, linewidth=0.7))
ax.set_title("Remaining lifetime value to the NZ Crown, by age when they leave\n($000, present value)", loc="left")
ax.set_xlabel("Age when they move to Australia", color=TEXT2)
ax.grid(axis="y", color=GRID, linewidth=0.6)
ax.set_xlim(0, 64)

vals = [(-S.total_loss_bn, f"One year's NZ-citizen leavers to Australia\n({S.dep_au/1000:.0f}k people x ${S.loss_per_leaver/1000:.0f}k)", ORANGE),
        (S.approvals_value_bn, f"One year's residence approvals\n({S.approvals_per_year/1000:.0f}k people x ${S.approval_mean/1000:.0f}k, Test C)", BLUE)]
for i, (v, lab, col) in enumerate(vals):
    bx.barh(i, v, color=col, height=0.45)
    bx.text(-0.15 if v < 0 else 0.15, i - 0.3, lab, ha="right" if v < 0 else "left", va="bottom", fontsize=7.5, color=TEXT2)
    bx.text(v + (0.15 if v > 0 else -0.15), i, f"{'+' if v > 0 else '−'}${abs(v):.1f}bn", va="center",
            ha="left" if v > 0 else "right", fontsize=9, color=TEXT)
bx.set_yticks([])
bx.spines["left"].set_visible(False)
bx.axvline(0, color=TEXT2, linewidth=0.7)
bx.set_xlim(-6.5, 6.5)
bx.set_ylim(1.45, -0.75)
bx.set_title("Lifetime value of one year's flows\n($bn, present value)", loc="left")
bx.grid(axis="x", color=GRID, linewidth=0.6)

fig.suptitle("Each young New Zealander who moves to Australia costs the Crown about $100-160k; immigration more than refills it",
             x=0.01, ha="left", fontsize=10.5, color=TEXT)
fig.text(0.01, 0.015, "Test C generational-accounting model (Treasury AN 24/09 age profiles, 2018/19 $, 3% discount, 1% growth). Leavers: about a third "
         "eventually return; NZ pays pro-rata NZ Super to those\nwho retire in Australia (2017 Social Security Agreement). Flows: Stats NZ, average "
         "YE Sep 2023-26; Australia's share of NZ-citizen departures from 2014-17 PLT data.", fontsize=6.6, color=TEXT2)
fig.subplots_adjust(left=0.06, right=0.98, top=0.86, bottom=0.2, wspace=0.12)
fig.savefig(HERE / "fig_transtasman.png", dpi=200)
