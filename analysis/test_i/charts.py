"""Test I chart: change in NZ First party vote vs predicted migrant arrivals, by general electorate."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
D = pd.read_csv(HERE / "results/electorate_panel.csv")
R = pd.read_csv(HERE / "results/estimates.csv")
BLUE, ORANGE, BLUE_LIGHT = "#257de0", "#f47230", "#84b9f3"
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 8.5, "axes.edgecolor": GRID, "xtick.color": TEXT2, "ytick.color": TEXT2,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 9, "axes.titlecolor": TEXT})

fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), sharey=False)
for ax, (per, title) in zip(axes, [("2014-17", "2014 → 2017 election (NZ First fell 1.5 points nationally)"),
                                   ("2020-23", "2020 → 2023 election (NZ First rose 3.5 points nationally)")]):
    d = D[D.period == per]
    for auck, col, lab in [(False, BLUE, "rest of NZ"), (True, ORANGE, "Auckland")]:
        x = d[d.auckland == auck]
        ax.scatter(x.pred_pc, x.d_nzfirst, s=np.sqrt(x.valid_0) / 4, color=col, alpha=0.75, linewidth=0, label=lab)
    b, a = np.polyfit(d.pred_pc, d.d_nzfirst, 1, w=np.sqrt(d.valid_0))
    xs = np.linspace(d.pred_pc.min(), d.pred_pc.max(), 10)
    ax.plot(xs, a + b * xs, color=TEXT2, linewidth=1, linestyle="--")
    ax.axhline(0, color=TEXT2, linewidth=0.6)
    r = R[(R.period == per) & (R.outcome == "nzfirst") & (R.spec == "+ Auckland, starting share")
          & R.estimator.str.startswith("reduced")].iloc[0]
    ax.text(0.98, 0.96, f"With Auckland and starting-share controls:\n{r.b:+.2f} points per extra arrival per 100 residents"
            f"\n(95% CI {r.b - 1.96 * r.se:+.2f} to {r.b + 1.96 * r.se:+.2f})", transform=ax.transAxes, ha="right", va="top",
            fontsize=7.3, color=TEXT2)
    for _, row in d.nlargest(1, "pred_pc").iterrows():
        ax.annotate(row.ged_name, (row.pred_pc, row.d_nzfirst), xytext=(-4, 6), textcoords="offset points",
                    fontsize=6.8, color=TEXT2, ha="right")
    ax.set_title(title, loc="left")
    ax.set_xlabel("Predicted non-NZ migrant arrivals between the elections, per 100 residents", color=TEXT2)
    ax.grid(color=GRID, linewidth=0.6)
axes[0].set_ylabel("Change in NZ First party vote (points)", color=TEXT2)
axes[1].legend(frameon=False, loc="center right", fontsize=7.5)
fig.suptitle("No sign of a local backlash: NZ First gained least where the most migrants arrived (and already lived)",
             x=0.01, ha="left", fontsize=10.5, color=TEXT)
fig.text(0.01, 0.015, "General electorates on fixed boundaries (64 in 2014-17, 65 in 2020-23); dot size = votes cast. Predicted arrivals: each "
         "small area's 2013 share of NZ's overseas-born, by birth region, x national\nnon-NZ arrivals from that region between the elections "
         "(Stats NZ census SA2 data and international migration). Votes: Electoral Commission.", fontsize=6.6, color=TEXT2)
fig.subplots_adjust(left=0.06, right=0.98, top=0.86, bottom=0.2, wspace=0.18)
fig.savefig(HERE / "fig_nzfirst_vs_arrivals.png", dpi=200)
