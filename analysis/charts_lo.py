"""Charts for Tests L (schools) and O (children of migrants)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

A = Path(__file__).resolve().parent
BLUE, ORANGE, BLUE_LIGHT = "#257de0", "#f47230", "#84b9f3"
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 8.5, "axes.edgecolor": GRID, "xtick.color": TEXT2, "ytick.color": TEXT2,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 9, "axes.titlecolor": TEXT})

# ---------------------------------------------------------------- L schools
t = pd.read_csv(A / "test_l/results/thirds_2022_2025.csv", index_col=0)
R = pd.read_csv(A / "test_l/results/estimates.csv")
fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 4.3))
x = np.arange(3)
ax.bar(x - 0.19, t.roll_change_pct, 0.38, color=BLUE_LIGHT, label="Pupils")
ax.bar(x + 0.19, t.teacher_change_pct, 0.38, color=BLUE, label="Teachers")
for i in range(3):
    ax.text(i - 0.19, t.roll_change_pct.iloc[i] + 0.15, f"+{t.roll_change_pct.iloc[i]:.1f}%", ha="center", fontsize=7)
    ax.text(i + 0.19, t.teacher_change_pct.iloc[i] + 0.15, f"+{t.teacher_change_pct.iloc[i]:.1f}%", ha="center", fontsize=7)
ax.set_xticks(x, [f"Fewest arrivals\n({t.arrivals_per100_2023_25.iloc[0]:.1f} per 100)",
                  f"Middle\n({t.arrivals_per100_2023_25.iloc[1]:.1f} per 100)",
                  f"Most arrivals\n({t.arrivals_per100_2023_25.iloc[2]:.1f} per 100)"])
ax.set_title("2022 → 2025, districts in thirds by predicted arrivals 2023-25", loc="left")
ax.legend(frameon=False, fontsize=7.5, loc="upper left")
ax.grid(axis="y", color=GRID, linewidth=0.6)
ax.set_ylabel("% change", color=TEXT2)
rows = [("ln_roll", "Pupils (school roll)"), ("ln_teachers", "Teachers"), ("ln_ptr", "Pupils per teacher")]
specs = [("RF predicted arrivals (2010-25)", "2010-25, all districts", BLUE), ("RF predicted arrivals, pop-weighted", "weighted by population", BLUE_LIGHT),
         ("2SLS recorded arrivals (2015-24)", "2015-24, recorded arrivals (IV)", ORANGE)]
for i, (y, lab) in enumerate(rows):
    for j, (m, slab, col) in enumerate(specs):
        r = R[(R.outcome == y) & (R.model == m)].iloc[0]
        yy = i + (j - 1) * 0.22
        bx.plot([100 * (r.coef - 1.96 * r.se), 100 * (r.coef + 1.96 * r.se)], [yy, yy], color=GRID, linewidth=3)
        bx.plot(100 * r.coef, yy, "o", color=col, markersize=5, label=slab if i == 0 else None)
bx.axvline(0, color=TEXT2, linewidth=0.7)
bx.set_yticks(range(3), [l for _, l in rows])
bx.invert_yaxis()
bx.legend(frameon=False, fontsize=7, loc="lower right")
bx.set_xlabel("% change per extra arrival per 100 residents (95% CI)", color=TEXT2)
bx.set_title("District and year fixed effects, 66 districts", loc="left")
bx.grid(axis="x", color=GRID, linewidth=0.6)
fig.suptitle("Schools kept up: teacher numbers grew with the roll where migrants arrived, so class ratios didn't rise",
             x=0.01, ha="left", fontsize=10.5, color=TEXT)
fig.text(0.01, 0.015, "Education Counts school rolls (July) and teacher headcount in state and state-integrated schools, by district; "
         "predicted arrivals from Test A.\nPupils per teacher fell everywhere 2022-25, slightly less in the most-exposed third.",
         fontsize=6.6, color=TEXT2)
fig.subplots_adjust(left=0.07, right=0.97, top=0.84, bottom=0.2, wspace=0.4)
fig.savefig(A / "test_l/fig_schools.png", dpi=200)

# ---------------------------------------------------------------- O second generation
u = pd.read_csv(A / "test_o/results/ue_by_ethnicity.csv", index_col=0)
P = pd.read_csv(A / "test_o/results/priced_by_group.csv")
order = ["Asian", "MELAA", "European/Pākehā", "Pacific", "Māori"]
lab = {"Asian": "Asian", "MELAA": "Middle Eastern, Latin\nAmerican, African", "European/Pākehā": "European/Pākehā",
       "Pacific": "Pacific", "Māori": "Māori"}
mig = {"Asian": ORANGE, "MELAA": ORANGE, "Pacific": BLUE_LIGHT, "European/Pākehā": BLUE, "Māori": BLUE}
fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 4.3))
vals = u.loc[order, "mean_2015_25"]
ax.barh(range(5), vals, color=[mig[g] for g in order])
for i, v in enumerate(vals):
    ax.text(v + 1, i, f"{v:.0f}%", va="center", fontsize=7.5)
ax.axvline(u.loc["All Leavers", "mean_2015_25"], color=TEXT2, linestyle=":", linewidth=1)
ax.text(u.loc["All Leavers", "mean_2015_25"] + 1, 4.45, "all leavers 41%", fontsize=7, color=TEXT2)
ax.set_yticks(range(5), [lab[g] for g in order])
ax.invert_yaxis()
ax.set_xlim(0, 80)
ax.set_title("School leavers with University Entrance, 2015-25 average", loc="left")
ax.grid(axis="x", color=GRID, linewidth=0.6)
for i, g in enumerate(order):
    s = P[P.group == g].set_index("premium")
    bx.plot([s.loc[0.3, "vs_average"] / 1000, s.loc[0.7, "vs_average"] / 1000], [i, i], color=GRID, linewidth=4)
    bx.plot(s.loc[0.5, "vs_average"] / 1000, i, "o", color=mig[g], markersize=6)
    bx.text(s.loc[0.5, "vs_average"] / 1000, i + 0.36, f"{s.loc[0.5, 'vs_average'] / 1000:+.0f}k", ha="center", fontsize=7)
bx.axvline(0, color=TEXT2, linewidth=0.7)
bx.set_yticks(range(5), [lab[g] for g in order])
bx.set_ylim(4.7, -0.5)
bx.set_xlabel("Value at birth vs the average child ($k, 2018/19)", color=TEXT2)
bx.set_title("Lifetime value of the gap, if it carries\ninto earnings (range: UE premium 30-70%)", loc="left")
bx.grid(axis="x", color=GRID, linewidth=0.6)
fig.suptitle("Children of Asian and other recent migrant groups out-achieve the average; Pacific children trail",
             x=0.01, ha="left", fontsize=10.5, color=TEXT)
fig.text(0.01, 0.015, "Education Counts school leavers with University Entrance by ethnic group (domestic students). Orange = groups made up mainly "
         "of migrants' children; light blue = Pacific (mainly NZ-born descendants of migrants).\nPriced with the Test C "
         "lifetime model (r 3%, g 1%, no emigration), assuming leavers with UE earn 1.3-1.7x those without.", fontsize=6.6, color=TEXT2)
fig.subplots_adjust(left=0.15, right=0.97, top=0.84, bottom=0.2, wspace=0.6)
fig.savefig(A / "test_o/fig_second_generation.png", dpi=200)
print("ok")
