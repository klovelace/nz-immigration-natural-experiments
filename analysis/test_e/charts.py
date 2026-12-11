"""Charts for Test E."""
import importlib.util
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("bf", HERE / "ballot_fiscal.py")
BF = importlib.util.module_from_spec(spec)
spec.loader.exec_module(BF)
# load the working-age support profile the same way main() does
t = pd.read_csv(BF.ROOT / "raw/treasury_an24_09/data.csv")
t = t[t["Group or category"].str.match(r"^Age ") & (t.Statistic == "Average Working-age support") & (t["Sharing assumption"] == "No sharing")]
t["lo"] = t["Group or category"].str.extract(r"Age (\d+)").astype(int)
BF.prof["working_age_support"] = t.set_index("lo").Estimate.fillna(0).sort_index().reindex(np.minimum(BF.LM.AGES // 5 * 5, 80)).values

BLUE, ORANGE, BLUE_LIGHT = "#257de0", "#f47230", "#84b9f3"
TEXT, TEXT2, GRID, NEUTRAL, SHADE = "#191919", "#666666", "#e6e6e6", "#8c8c8c", "#f2f2f2"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": TEXT2, "xtick.color": TEXT2,
                     "ytick.color": TEXT2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 10, "axes.titlecolor": TEXT})
RES = HERE / "results"
FOOT = ("Lifetime fiscal balance, present value at 3% real, 2018/19 NZD. Earnings: Gibson, McKenzie, Rohorua & Stillman (IZA DP 9492), "
        "Tongan PAC ballot winners ~9 years after migrating.\nTax and transfers: 2018/19 rules; spending and other revenue: "
        "NZ Treasury AN 24/09 and Crown accounts, as in Test C.")

# ---- Figure 1: lifetime balance by earnings
g = pd.read_csv(RES / "npv_by_earnings.csv")
fig, ax = plt.subplots(figsize=(8.6, 4.8))
ax.axhline(0, color=TEXT2, linewidth=0.8)
ax.plot(g.principal_earnings / 1000, g.household / 1000, color=BLUE, linewidth=2, label="Whole household (2 adults + 2 children who arrive with them)")
ax.plot(g.principal_earnings / 1000, g.adults / 1000, color=BLUE_LIGHT, linewidth=1.6, label="The two adults, carrying all family transfers")
marks = [(BF.E_P, "Ballot winners\n(observed)", ORANGE), (BF.MINWAGE_FT_1819, "Full-time\nmin. wage", NEUTRAL),
         (0.75 * BF.A.market_income[35], "Test C's\nassumption", NEUTRAL), (BF.A.market_income[35], "NZ average\nat 35-39", NEUTRAL)]
for x, lab, col in marks:
    ax.axvline(x / 1000, color=col, linewidth=1.2 if col == ORANGE else 0.8, linestyle="-" if col == ORANGE else (0, (3, 2)))
    left = col == ORANGE
    ax.text(x / 1000 + (-0.8 if left else 0.8), -640, lab, fontsize=7.5, color=col if left else TEXT2, va="bottom",
            ha="right" if left else "left")
be = BF.breakeven("household")
ax.scatter([be / 1000], [0], color=BLUE, zorder=4, s=30)
ax.annotate(f"Break-even ≈ ${be / 1000:.0f}k\n(spouse earning half as much)", (be / 1000, 0), xytext=(be / 1000 + 4, 90),
            fontsize=8, color=TEXT, arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.7))
obs = BF.household()
ax.scatter([BF.E_P / 1000], [obs["household"] / 1000], color=ORANGE, zorder=4, s=30)
ax.annotate(f"−${-obs['household'] / 1000:.0f}k", (BF.E_P / 1000, obs["household"] / 1000), xytext=(BF.E_P / 1000 + 1.5, obs["household"] / 1000 - 45),
            fontsize=8, color=ORANGE)
ax.set_xlim(0, 90)
ax.set_ylim(-650, 350)
ax.set_xlabel("Principal applicant's annual earnings, $000 (spouse earns 0.49 of this, the ratio ballot winners report)")
ax.set_ylabel("Lifetime fiscal balance, $000 PV")
ax.grid(axis="y", color=GRID, linewidth=0.6)
ax.legend(frameon=False, loc="upper left", fontsize=8)
fig.suptitle("A ballot family with two children needs a principal earning about $61k to break even;\n"
             "Tongan ballot winners earn about $27k, so their household is a net fiscal cost",
             x=0.01, y=0.97, ha="left", fontsize=10.5, color=TEXT)
fig.text(0.01, 0.01, FOOT, fontsize=6.6, color=TEXT2)
fig.subplots_adjust(left=0.09, right=0.98, top=0.86, bottom=0.2)
fig.savefig(HERE / "fig_breakeven_by_earnings.png", dpi=200)
plt.close(fig)

# ---- Figure 2: annual net over the life course
nzavg = BF.household(e_p=BF.A.market_income[35], e_s=BF.A.market_income[30], ism=1.0, housing=0.0, remit=0.0)
fig, ax = plt.subplots(figsize=(8.6, 4.4))
for h, col, lab in ((obs, ORANGE, "Ballot household (lottery earnings)"), (nzavg, BLUE, "Same family on NZ-average earnings")):
    tb = h["table"]
    tb = tb[tb.ysa <= 60]
    ax.plot(tb.ysa + 33, tb.net / tb.in_nz / 1000, color=col, linewidth=1.8, label=lab)
ax.axhline(0, color=TEXT2, linewidth=0.8)
ax.axvspan(33, 49, color=SHADE, zorder=0, linewidth=0)
ax.text(34, 25, "children at home", fontsize=7.5, color=TEXT2)
ax.set_xlabel("Age of principal applicant (arrives at 33)")
ax.set_ylabel("Annual net to the Crown, $000\n(per household still in NZ)")
ax.grid(axis="y", color=GRID, linewidth=0.6)
ax.legend(frameon=False, loc="lower left", fontsize=8)
ax.set_xlim(33, 93)
fig.suptitle("While the children are at home, Working for Families and housing support outweigh the taxes a\n"
             "near-minimum-wage household pays; afterwards it roughly breaks even until NZ Super begins",
             x=0.01, y=0.97, ha="left", fontsize=10.5, color=TEXT)
fig.text(0.01, 0.01, "Undiscounted, 2018/19 dollars, before real growth. Includes each adult's share of other revenue (company tax etc.) and of "
         "shared spending (defence, police, roads...).\nAfter 65 both households draw NZ Super; the difference is the tax paid on higher retirement income.",
         fontsize=6.6, color=TEXT2)
fig.subplots_adjust(left=0.1, right=0.98, top=0.85, bottom=0.2)
fig.savefig(HERE / "fig_annual_net.png", dpi=200)
plt.close(fig)

# ---- Figure 3: scenarios
sc = pd.read_csv(RES / "scenarios.csv")
sc = sc[~sc.scenario.isin(["both adults full-time minimum wage", "Test C assumption (0.75 x NZ average each)"])].copy()
sc = sc.iloc[::-1]
fig, ax = plt.subplots(figsize=(8.6, 5.6))
cols = [ORANGE if s == "central" else BLUE for s in sc.scenario]
ax.barh(sc.scenario, sc.household / 1000, color=cols, height=0.6)
for y, (v, r) in enumerate(zip(sc.household, sc.observed_over_breakeven)):
    ax.text(v / 1000 - 8, y, f"−{-v / 1000:.0f}", va="center", ha="right", fontsize=7.5, color=TEXT2)
    ax.text(15, y, f"{r:.2f}", va="center", ha="left", fontsize=7.5, color=TEXT)
ax.text(15, len(sc) - 0.45, "observed ÷\nbreak-even", fontsize=7.5, color=TEXT2, va="bottom")
ax.axvline(0, color=TEXT2, linewidth=0.8)
ax.set_xlim(-800, 110)
ax.set_xlabel("Household lifetime fiscal balance, $000 PV")
ax.grid(axis="x", color=GRID, linewidth=0.6)
fig.suptitle("Under every assumption tried, the ballot household is a net cost; its earnings reach\n"
             "only 35-73% of what it would need to break even",
             x=0.01, y=0.975, ha="left", fontsize=10.5, color=TEXT)
fig.text(0.01, 0.01, FOOT, fontsize=6.6, color=TEXT2)
fig.subplots_adjust(left=0.36, right=0.97, top=0.86, bottom=0.14)
fig.savefig(HERE / "fig_scenarios.png", dpi=200)
plt.close(fig)
print("charts written")
