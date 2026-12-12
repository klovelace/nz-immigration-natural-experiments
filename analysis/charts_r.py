"""Chart for Test R (leave-out outflow push; Australian rule changes for NZ citizens)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

A = Path(__file__).resolve().parent
sys.path.insert(0, str(A / "test_d"))
import models as M  # noqa: E402

BLUE, ORANGE, BLUE_LIGHT, GREY = "#257de0", "#f47230", "#84b9f3", "#9a9a9a"
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 8.5, "axes.edgecolor": GRID, "xtick.color": TEXT2, "ytick.color": TEXT2,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 9, "axes.titlecolor": TEXT})

P = pd.read_csv(A / "test_r/results/leaveout_push_annual.csv", index_col=0)
a = M.a
fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.5, 4.2))

# Left: what moves with NZ's net migration -- the common intake of other rich countries, not origin push
z = lambda s: (s - s.loc[2000:2024].mean()) / s.loc[2000:2024].std()  # noqa: E731
nm = a.net_mig_rate.loc[2001:2025]
ax.plot(nm.index, z(a.net_mig_rate).loc[2001:2025], color=TEXT, linewidth=1.8, label="NZ net migration")
ax.plot(P.index + 1, z(P.dest_intake_index), color=BLUE, linewidth=1.5, label="Other rich countries' total intake (previous year)")
ax.plot(P.index + 1, z(P.lo_push_rel), color=ORANGE, linewidth=1.5,
        label="NZ's source countries' emigration relative\nto that intake (the push, previous year)")
ax.axhline(0, color=GRID, linewidth=0.8)
ax.grid(axis="y", color=GRID, linewidth=0.6)
ax.set_ylabel("Standardised (2000-24)", color=TEXT2)
ax.legend(frameon=False, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2)
ax.set_title("NZ's inflow tracks the rich-world intake cycle, not origin push", loc="left")

# Right: NZ-citizen net migration and the three Australian rule changes
s = a.net_mig_nzc_rate.loc[1990:2025]
bx.bar(s.index, s.values, color=BLUE_LIGHT, width=0.8)
for y, lab, xt in [(2001, "2001: welfare cut for\nnew arrivals (expect +)", 2001.5), (2016, "2016: residence\npath (expect -)", 2013.5),
                   (2023, "2023: citizenship\n(expect -)", 2023.5)]:
    bx.axvspan(y - 0.5, y + 1.5, color=ORANGE, alpha=0.15, linewidth=0)
    bx.text(xt, -1.38, lab, ha="center", fontsize=7, color=TEXT2, va="top")
bx.axhline(0, color=TEXT2, linewidth=0.7)
bx.set_ylim(-1.6, 0.7)
bx.grid(axis="y", color=GRID, linewidth=0.6)
bx.set_ylabel("NZ-citizen net migration, % of working-age pop", color=TEXT2)
bx.set_title("Australian rule changes for NZ citizens (shaded)", loc="left")
fig.suptitle("Test R: two new instruments, neither strong or consistent enough to identify the GDP effect",
             x=0.01, ha="left", fontsize=10, color=TEXT)
fig.tight_layout(rect=(0, 0, 1, 0.95))
fig.savefig(A / "test_r/fig_new_instruments.png", dpi=170)
print("saved")
