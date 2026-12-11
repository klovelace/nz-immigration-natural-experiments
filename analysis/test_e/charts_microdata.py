"""Chart: lifetime fiscal balance of each surveyed ballot household (World Bank LTIMS microdata)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
P = pd.read_csv(HERE / "results/microdata_households_central.csv")
BLUE, ORANGE, BLUE_LIGHT = "#257de0", "#f47230", "#84b9f3"
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": TEXT2, "xtick.color": TEXT2,
                     "ytick.color": TEXT2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 10, "axes.titlecolor": TEXT})
n_kids = P.kids.str.count(r"\d+") + P.nz_born_kids.str.count(r"\d+")
P["children"] = n_kids.clip(upper=4)

fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.4), gridspec_kw=dict(width_ratios=[1.6, 1]))
none = P.children == 0
a1.scatter((P.e_p + P.e_s)[~none] / 1000, P.household[~none] / 1000, s=18, color=BLUE, alpha=0.75, linewidth=0,
           label="With children (arrived or born in NZ)")
a1.scatter((P.e_p + P.e_s)[none] / 1000, P.household[none] / 1000, s=22, color=ORANGE, alpha=0.9, linewidth=0,
           label="No children")
a1.axhline(0, color=TEXT2, linewidth=0.8)
a1.set_xlabel("Principal + spouse earnings, $000 a year (2018/19 dollars)")
a1.set_ylabel("Household lifetime fiscal balance, $000 PV")
a1.set_title("Each surveyed household", loc="left")
a1.grid(axis="y", color=GRID, linewidth=0.6)
a1.legend(frameon=False, loc="lower right", fontsize=8)

g = P.groupby("children").agg(n=("household", "size"), mean=("household", "mean"), pos=("household", lambda x: (x > 0).sum()))
labels = ["0", "1", "2", "3", "4+"]
a2.bar(labels, g["mean"] / 1000, color=[ORANGE] + [BLUE] * 4, width=0.6)
for i, (m, n, p) in enumerate(zip(g["mean"], g.n, g.pos)):
    a2.text(i, m / 1000 - 15, f"−{-m / 1000:.0f}k\n{p} of {n}\npositive", ha="center", va="top", fontsize=7.5, color=TEXT2)
a2.axhline(0, color=TEXT2, linewidth=0.8)
a2.set_ylim(-700, 20)
a2.set_xlabel("Children (arrived + born in NZ)")
a2.set_title("Average by number of children", loc="left")
a2.grid(axis="y", color=GRID, linewidth=0.6)

fig.suptitle("130 of 133 surveyed Tongan ballot households are a lifetime net fiscal cost; the 3 exceptions have no children",
             x=0.01, y=0.97, ha="left", fontsize=10.5, color=TEXT)
fig.text(0.01, 0.01, "Source: World Bank Long-Term Impacts of Migration Survey 2013-14 (Tongan PAC ballot winners in NZ, long survey, n = 133), "
         "priced with the Test E household model.\nPV at 3% real; excludes the own lifetimes of children born in NZ (their Working for Families is included). "
         "Other relatives in the household are left out.", fontsize=6.6, color=TEXT2)
fig.subplots_adjust(left=0.08, right=0.98, top=0.86, bottom=0.2, wspace=0.22)
fig.savefig(HERE / "fig_microdata_households.png", dpi=200)
print("written")
