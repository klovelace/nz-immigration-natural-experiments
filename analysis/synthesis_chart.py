"""Synthesis chart: lifetime fiscal balance per approved person, by residence stream (Test C, revised by Test E)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
c = pd.read_csv(HERE / "test_c/results/scenario_cohort_summary.csv")
c = c[c.scenario.str.startswith("central")].iloc[0]
u = pd.read_csv(HERE / "test_e/results/test_c_cohort_update.csv").iloc[0]

rows = [  # label, mean NPV per person, approved people Jul 2016 on
    ("Skilled stream\n(incl. secondary applicants\nand children)", c["mean_Skilled principal"], 406176),
    ("Partnership", c["mean_Partnership"], 113151),
    ("Refugee quota and\nfamily support", c["mean_Refugee quota"], 15987),
    ("Pacific ballot\n(revised by Test E)", u.ballot_per_person, int(u.pq_people)),
    ("Parent", c["mean_Parent"], 14598),
]
BLUE, ORANGE, TEXT, TEXT2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRID, "xtick.color": TEXT2, "ytick.color": TEXT,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False})
fig, ax = plt.subplots(figsize=(8.6, 4.3))
y = list(range(len(rows)))[::-1]
for yi, (lab, v, n) in zip(y, rows):
    ax.barh(yi, v / 1000, color=BLUE if v > 0 else ORANGE, height=0.6)
    share = 100 * n / u.all_people
    txt = f"{'+' if v > 0 else '−'}${abs(v) / 1000:.0f}k   ({n:,} people, {share:.0f}%)"
    ax.text(v / 1000 + (4 if v > 0 else -4), yi, txt, va="center", ha="left" if v > 0 else "right", color=TEXT2, fontsize=8.5, bbox=dict(facecolor="white", edgecolor="none", pad=1))
ax.set_yticks(y, [r[0] for r in rows])
ax.axvline(0, color=TEXT2, linewidth=0.8)
ax.axvline(u.mean_new / 1000, color=BLUE, linewidth=1, linestyle=(0, (3, 3)))
ax.text(u.mean_new / 1000 + 2, 4.45, f"All approvals: +${u.mean_new / 1000:.0f}k", color=BLUE, fontsize=8.5, va="bottom")
ax.axvline(c.nz_newborn_npv / 1000, color=TEXT2, linewidth=1, linestyle=(0, (1, 2)))
ax.text(c.nz_newborn_npv / 1000 - 2, 4.45, f"NZ-born newborn: −${-c.nz_newborn_npv / 1000:.0f}k", color=TEXT2,
        fontsize=8.5, va="bottom", ha="right")
ax.set_xlim(-430, 340)
ax.set_ylim(-0.6, 4.9)
ax.set_xlabel("Mean lifetime fiscal balance per approved person, $000 (present value, 2018/19 dollars)", color=TEXT2)
ax.grid(axis="x", color=GRID, linewidth=0.6)
ax.set_axisbelow(True)
fig.suptitle("Most residence migrants pay their way; the net costs sit in three small, identifiable streams",
             x=0.01, ha="left", fontsize=10.5, color=TEXT)
fig.text(0.01, 0.015, "Residence approvals July 2016 onward (564,351 people), central assumptions: 3% real discount, average cost of shared spending.\n"
         "Sources: Test C lifetime model (Treasury AN 24/09 age profiles, FIONA migrant multipliers); Pacific ballot repriced in Test E.",
         fontsize=6.8, color=TEXT2)
fig.subplots_adjust(left=0.22, right=0.98, top=0.9, bottom=0.2)
fig.savefig(HERE / "fig_synthesis_fiscal_map.png", dpi=200)
print("written")
