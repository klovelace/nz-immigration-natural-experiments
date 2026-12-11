"""Charts for Test D. Palette: dataviz reference (light)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
BLUE, ORANGE, BLUE_LIGHT = "#257de0", "#f47230", "#84b9f3"
TEXT, TEXT2, GRID, NEUTRAL = "#191919", "#666666", "#e6e6e6", "#8c8c8c"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": TEXT2, "xtick.color": TEXT2,
                     "ytick.color": TEXT2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 10, "axes.titlecolor": TEXT})

# ---- Figure 1: mechanism scatter
m = pd.read_csv(RES / "mechanism_series.csv", index_col=0).dropna(subset=["nzc_aus_per_100", "au_unemployment_rate"])
fig, ax = plt.subplots(figsize=(6.5, 4.2))
ax.scatter(m.au_unemployment_rate, m.nzc_aus_per_100, s=36, color=BLUE, edgecolor="white", linewidth=1, zorder=3)
b = np.polyfit(m.au_unemployment_rate, m.nzc_aus_per_100, 1)
xs = np.linspace(m.au_unemployment_rate.min(), m.au_unemployment_rate.max(), 50)
ax.plot(xs, np.polyval(b, xs), color=NEUTRAL, linewidth=1.5, linestyle=(0, (4, 2)))
for y in [1979, 1983, 1993, 2008, 2012, 2016]:
    if y in m.index:
        ax.annotate(str(y), (m.loc[y, "au_unemployment_rate"], m.loc[y, "nzc_aus_per_100"]), xytext=(5, 3),
                    textcoords="offset points", fontsize=8, color=TEXT)
ax.axhline(0, color=TEXT2, linewidth=0.8)
ax.grid(color=GRID, linewidth=0.6)
ax.set_xlabel("Australian unemployment rate, annual average (%)")
ax.set_ylabel("Net migration of NZ citizens with Australia\n(% of NZ working-age population)")
ax.set_title("When Australia's labour market is slack, fewer New Zealanders leave\n"
             "NZ-citizen permanent & long-term migration with Australia, 1979-2017", loc="left", fontsize=10)
fig.text(0.01, 0.01, "Source: Stats NZ PLT migration (figure.nz); FRED/OECD Australian unemployment. Dashed: OLS fit.",
         fontsize=7.5, color=TEXT2)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(HERE / "fig_mechanism.png", dpi=200)
plt.close(fig)

# ---- Figure 2: quarterly LP-IV responses (2002-2026)
q = pd.read_csv(RES / "quarterly_lp_iv_2001.csv")
panels = [("log_gdp_pc", "GDP per working-age person"), ("log_gdp", "GDP (total)"),
          ("log_hours_pc", "Hours worked per person"), ("log_gdp_per_hour", "GDP per hour worked")]
fig, axes = plt.subplots(2, 2, figsize=(9, 6), sharex=True)
for ax, (o, t) in zip(axes.flat, panels):
    d = q[(q.outcome == o) & (q.h >= 3)]
    strong = d.F >= 10
    lo, hi = d.b - 1.96 * d.se, d.b + 1.96 * d.se
    ax.fill_between(d.h, lo, hi, color=BLUE_LIGHT, alpha=0.4, linewidth=0)
    ax.plot(d.h, d.b, color=BLUE, linewidth=2)
    ax.scatter(d.h[~strong], d.b[~strong], s=30, facecolor="white", edgecolor=BLUE, zorder=3, linewidth=1.5)
    ax.scatter(d.h[strong], d.b[strong], s=30, color=BLUE, zorder=3)
    ax.axhline(0, color=TEXT2, linewidth=0.8)
    if o == "log_gdp_pc":
        ax.axhline(-1, color=ORANGE, linewidth=1.2, linestyle=(0, (4, 2)))
        ax.text(3.2, -1.35, "-1 = fixed pie (pure dilution)", color=TEXT, fontsize=8, va="top")
    ax.set_title(t, loc="left")
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.set_ylim(min(-2.2, lo.min() - 0.3), max(1.5, hi.max() + 0.3))
for ax in axes[1]:
    ax.set_xlabel("Quarters after the migration shock")
for ax in axes[:, 0]:
    ax.set_ylabel("% change per 1% of population\nadded by net migration")
fig.suptitle("Response to migration-driven population growth, New Zealand 2002-2026 (instrument: Australian unemployment)",
             x=0.01, ha="left", fontsize=10.5, color=TEXT)
fig.text(0.01, 0.01, "Local-projection IV, 95% HAC band. Hollow points: first-stage F < 10 (weak instrument). "
         "Horizons 0-2 omitted (F < 3).", fontsize=7.5, color=TEXT2)
fig.tight_layout(rect=(0, 0.03, 1, 0.96))
fig.savefig(HERE / "fig_lp_iv_quarterly.png", dpi=200)
plt.close(fig)

# ---- Figure 3: forest plot, annual (k=2) vs quarterly (h=8)
a = pd.read_csv(RES / "annual_iv.csv")
a = a[(a.spec.str.startswith("baseline")) & (a.k == 2)]
amap = {"log_gdp_pwap": "GDP per working-age person", "log_wb_gdppc": "GDP per person (total pop.)",
        "log_gdp": "GDP (total)", "log_hours_pwap": "Hours per person", "log_gdp_per_hour": "GDP per hour",
        "log_gfcf_nonres_pwap": "Non-residential investment pp", "log_gfcf_res_pwap": "Residential investment pp",
        "log_real_wage": "Real hourly earnings", "log_house_real": "Real house prices"}
qmap = {"log_gdp_pc": "GDP per working-age person", "log_gdp": "GDP (total)", "log_hours_pc": "Hours per person",
        "log_gdp_per_hour": "GDP per hour", "log_gfcf_nonres_pc": "Non-residential investment pp",
        "log_gfcf_res_pc": "Residential investment pp", "log_real_hourly_earnings": "Real hourly earnings",
        "log_house_price_index_real": "Real house prices"}
order = ["GDP per person (total pop.)", "GDP per working-age person", "GDP (total)", "Hours per person", "GDP per hour",
         "Non-residential investment pp", "Residential investment pp", "Real hourly earnings", "Real house prices"]
A = a.assign(lab=a.outcome.map(amap)).dropna(subset=["lab"]).set_index("lab")
Q = q[q.h == 8].assign(lab=q[q.h == 8].outcome.map(qmap)).dropna(subset=["lab"]).set_index("lab")
fig, ax = plt.subplots(figsize=(8.5, 5.8))
for i, lab in enumerate(order):
    for df, off, col, name in [(A, -0.15, BLUE, "Annual 1981-2025, 2-year window"),
                               (Q, 0.15, ORANGE, "Quarterly 2002-2026, 8 quarters")]:
        if lab not in df.index:
            continue
        r = df.loc[lab]
        y = i + off
        lo, hi = r.b - 1.96 * r.se, r.b + 1.96 * r.se
        ax.plot([max(lo, -8), min(hi, 25)], [y, y], color=col, linewidth=2, solid_capstyle="round")
        ax.scatter([r.b], [y], color=col, s=40, zorder=3, edgecolor="white", linewidth=1,
                   marker="o" if r.F >= 10 else "D")
ax.axvline(0, color=TEXT2, linewidth=0.8)
ax.set_yticks(range(len(order)), order)
ax.invert_yaxis()
ax.set_xlim(-8, 25)
ax.grid(axis="x", color=GRID, linewidth=0.6)
ax.set_xlabel("% change per 1% of population added by net migration (2SLS, 95% HAC interval)")
ax.legend(handles=[plt.Line2D([], [], color=BLUE, marker="o", linewidth=2),
                   plt.Line2D([], [], color=ORANGE, marker="o", linewidth=2),
                   plt.Line2D([], [], color=NEUTRAL, marker="D", linestyle="")],
          labels=["Annual 1981-2025, 2-year window", "Quarterly 2002-2026, 8 quarters", "first-stage F < 10"],
          loc="upper center", bbox_to_anchor=(0.4, -0.11), ncol=3, frameon=False, fontsize=8)
fig.suptitle("Effects of migration-driven population growth on New Zealand's economy, two designs",
             x=0.01, ha="left", fontsize=10, color=TEXT)
fig.text(0.01, 0.01, "Instrument: Australian unemployment, controlling for Australian and US GDP growth, trend, COVID. "
         "Intervals clipped at the axis.", fontsize=7.5, color=TEXT2)
fig.tight_layout(rect=(0, 0.03, 1, 0.97))
fig.savefig(HERE / "fig_effects_forest.png", dpi=200)
plt.close(fig)
print("charts written")
