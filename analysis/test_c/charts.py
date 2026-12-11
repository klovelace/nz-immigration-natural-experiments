"""Charts for Test C (lifetime fiscal balance). Palette: dataviz reference (light)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
BLUE, ORANGE, BLUE_LIGHT = "#257de0", "#f47230", "#84b9f3"
TEXT, TEXT2, GRID, NEUTRAL = "#191919", "#666666", "#e6e6e6", "#8c8c8c"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": TEXT2, "xtick.color": TEXT2,
                     "ytick.color": TEXT2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 10, "axes.titlecolor": TEXT})

g = pd.read_csv(RES / "npv_grid_all_scenarios.csv")
central = g[g.scenario == "central (r 3%, average cost)"]
nzcal = g[g.scenario.str.startswith("NZ-calibrated")]
lo_s = g[g.scenario == "migrant earnings gaps 50% worse"]


def series(df, t, lo, hi):
    x = df[(df.type == t) & (df.age_at_arrival.between(lo, hi))]
    return x.age_at_arrival.to_numpy(), x.npv.to_numpy() / 1000


# ---- Figure 1: small multiples, NPV by age at arrival vs NZ-born of the same age
panels = [("Skilled principal", 18), ("Skilled secondary", 18), ("Partnership", 18),
          ("Pacific quota", 18), ("Parent", 45), ("Refugee quota", 18)]
fig, axes = plt.subplots(2, 3, figsize=(10, 6), sharey=True)
for ax, (t, lo) in zip(axes.flat, panels):
    x, y = series(central, t, lo, 80)
    _, yhi = series(nzcal, t, lo, 80)
    _, ylo = series(lo_s, t, lo, 80)
    xb, yb = series(central, "NZ-born comparator", lo, 80)
    ax.fill_between(x, ylo.clip(max=None), yhi, color=BLUE_LIGHT, alpha=0.35, linewidth=0)
    ax.axhline(0, color=TEXT2, linewidth=0.8)
    ax.plot(xb, yb, color=NEUTRAL, linewidth=1.5, linestyle=(0, (4, 2)))
    ax.plot(x, y, color=BLUE, linewidth=2)
    ax.set_title(t, loc="left")
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.set_xlim(18, 80)
    pos = x[y > 0]
    if len(pos):
        ax.annotate(f"positive to age {pos.max()}", xy=(pos.max(), 0), xytext=(4, 10), textcoords="offset points",
                    fontsize=8, color=TEXT)
    else:
        ax.text(0.97, 0.93, "negative at every adult age", transform=ax.transAxes, ha="right", fontsize=8, color=TEXT)
for ax in axes[1]:
    ax.set_xlabel("Age at arrival")
for ax in axes[:, 0]:
    ax.set_ylabel("Lifetime net fiscal balance, $000 NPV")
axes[0, 0].text(48, 250, "migrant (central)", color=TEXT, fontsize=8)
axes[0, 0].text(20, -290, "NZ-born person\nof the same age", color=TEXT2, fontsize=8)
fig.suptitle("Lifetime net fiscal balance by age at arrival and visa type, New Zealand (2018/19 $, 3% real discount)",
             x=0.01, ha="left", fontsize=11, color=TEXT, y=0.995)
fig.text(0.01, 0.005, "Band: earnings gaps 50% worse (low) to NZ-calibrated earnings (high). Average-cost allocation of "
         "public goods;\nonward emigration included; NZ Super 2024 residency rule. Model estimates, not observed outcomes.",
         fontsize=7.5, color=TEXT2)
fig.tight_layout(rect=(0, 0.05, 1, 0.97))
fig.savefig(HERE / "fig_lifetime_npv_by_age.png", dpi=200)
plt.close(fig)

# ---- Figure 2: approvals-cohort mean NPV by scenario
cs = pd.read_csv(RES / "scenario_cohort_summary.csv").sort_values("approvals_mean_npv")
fig, ax = plt.subplots(figsize=(9.5, 5.2))
yy = range(len(cs))
ax.barh(yy, cs.approvals_mean_npv / 1000, color=BLUE, height=0.6)
ax.scatter(cs.nz_newborn_npv / 1000, yy, color=NEUTRAL, s=40, zorder=3, marker="D")
for i, (v, s) in enumerate(zip(cs.approvals_mean_npv / 1000, cs.share_in_negative_cells)):
    ax.text(max(v, 0) + 4, i, f"{v:,.0f}k  ({s:.0%} in negative cells)", va="center", fontsize=8, color=TEXT)
ax.set_yticks(list(yy), cs.scenario)
ax.axvline(0, color=TEXT2, linewidth=0.8)
ax.grid(axis="x", color=GRID, linewidth=0.6)
ax.set_xlim(-130, 260)
ax.set_xlabel("Lifetime net fiscal balance per person, $000 NPV")
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Line2D([], [], color=NEUTRAL, marker="D", linestyle="")],
          labels=["Residence approvals since mid-2016 (mean)", "NZ-born newborn"], loc="upper center", bbox_to_anchor=(0.45, -0.12), ncol=2, frameon=False,
          fontsize=8)
fig.suptitle("Average lifetime fiscal balance: residence approvals vs an NZ-born newborn, by scenario",
             x=0.01, ha="left", fontsize=10, color=TEXT)
fig.text(0.01, 0.01, "Approvals weighted by actual substream x age mix (MBIE, Jul 2016 onward). Model estimates.",
         fontsize=7.5, color=TEXT2)
fig.tight_layout(rect=(0, 0.03, 1, 0.97))
fig.savefig(HERE / "fig_cohort_by_scenario.png", dpi=200)
plt.close(fig)

# ---- Figure 3: Parent category, old vs new NZ Super residency rule
pa = pd.read_csv(RES / "parent_nzs_rule.csv")
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(pa.age_at_arrival, pa.npv_old_rule / 1000, color=ORANGE, linewidth=2)
ax.plot(pa.age_at_arrival, pa.npv_new_rule / 1000, color=BLUE, linewidth=2)
ax.text(56, -172, "10-year rule (before July 2024)", color=TEXT, fontsize=8)
ax.text(57.5, -131, "Phased 20-year rule (from July 2024)", color=TEXT, fontsize=8)
ax.grid(axis="y", color=GRID, linewidth=0.6)
ax.set_xlabel("Age at arrival (Parent category, arriving 2025)")
ax.set_ylabel("Lifetime net fiscal balance, $000 NPV")
ax.set_title("Parent-category migrants: lifetime balance under\nold and new NZ Super residency rules", loc="left", fontsize=10)
fig.tight_layout()
fig.savefig(HERE / "fig_parent_nzs_rule.png", dpi=200)
plt.close(fig)
print("charts written")
