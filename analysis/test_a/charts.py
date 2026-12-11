"""Charts for Test A (static PNGs for the write-up)."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLUE, ORANGE = "#257de0", "#f47230"
SEQ = ["#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]      # blue ramp steps 250/400/550/700

plt.rcParams.update({"font.family": "Segoe UI", "font.size": 10, "text.color": INK,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.edgecolor": AXIS, "axes.spines.top": False, "axes.spines.right": False})


def event_chart():
    ev = pd.read_csv(OUT / "event_study.csv")
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
    ax.axvspan(2020.2, 2022.55, color="#efefef", zorder=0)
    ax.text(2021.37, 3.6, "Border closed\nto most migrants", ha="center", va="top", color=INK2, fontsize=9)
    ax.axvspan(2022.95, 2024.9, color="#f6f6f6", zorder=0)
    ax.text(2023.9, 3.6, "Record\narrivals", ha="center", va="top", color=INK2, fontsize=9)
    ax.axhline(0, color=AXIS, lw=1)
    ax.grid(axis="y", color=GRID, lw=0.8)
    for spec, col, lab in [("main", BLUE, "All 66 districts"),
                           ("excl_auckland", ORANGE, "Excluding Auckland")]:
        e = ev[ev.spec == spec].sort_values("year")
        if spec == "main":
            ax.fill_between(e.year, e.coef - 1.96 * e.se, e.coef + 1.96 * e.se, color=BLUE,
                            alpha=0.14, lw=0, label="95% confidence band (all districts)")
        ax.plot(e.year, e.coef, color=col, lw=2, marker="o", ms=5, mec="white", mew=1.5, label=lab)
        last = e.iloc[-1]
        ax.annotate(f"{lab}: {last.coef:+.1f}%", (last.year, last.coef), xytext=(6, -2 if spec == "main" else 10),
                    textcoords="offset points", color=INK, fontsize=9, va="center")
    ax.set_xlim(2009.5, 2028.6)
    ax.set_xticks(range(2010, 2027, 2))
    ax.set_ylabel("Rent level vs 2019, % (per 1 SD more migrant exposure)")
    ax.set_title("Districts that normally get more immigrants saw rents fall behind after 2019,\n"
                 "and the 2023-24 migration surge did not reverse it", loc="left", fontsize=12, color=INK)
    ax.legend(frameon=False, loc="lower left", fontsize=9, labelcolor=INK2)
    fig.text(0.01, 0.01, "Monthly geometric-mean rent of new bonds, district and month fixed effects. Exposure = predicted "
             "non-NZ arrivals per 100 residents, 2015-19 (1 SD = 0.31).\nSource: MBIE bond data, Stats NZ census and "
             "migration. Note the relative rise in 2010-17 and turn in 2018: the pattern predates the border closure.",
             fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / "fig_event_study_rents.png")


def quartile_chart():
    q = pd.read_csv(OUT / "exposure_quartiles.csv")
    labels = ["Q1 least", "Q2", "Q3", "Q4 most"]
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.6), dpi=150)
    panels = [
        ("Predicted non-NZ arrivals\nper 100 residents",
         ["pred_arrivals_per100_2015_19", "pred_arrivals_per100_2021_22", "pred_arrivals_per100_2024"],
         ["2015-19", "2021-22", "2024"], "{:.1f}"),
        ("Rent growth, %",
         ["rent_growth_pct_2015_19", "rent_growth_pct_2019_22", "rent_growth_pct_2022_26"],
         ["2015-19", "2019-22", "2022-26"], "{:.0f}"),
        ("New dwellings consented\nper 1,000 residents per year",
         ["dwellings_per_1000_2010_14", "dwellings_per_1000_2015_19", "dwellings_per_1000_2020_25"],
         ["2010-14", "2015-19", "2020-25"], "{:.1f}"),
    ]
    w = 0.19
    for ax, (title, cols, xl, fmt) in zip(axes, panels):
        x = np.arange(len(cols))
        for i in range(4):
            vals = q.loc[i, cols].to_numpy(float)
            bars = ax.bar(x + (i - 1.5) * (w + 0.01), vals, w, color=SEQ[i], label=labels[i])
            if i in (0, 3):
                for b, v in zip(bars, vals):
                    ax.text(b.get_x() + b.get_width() / 2, v, fmt.format(v), ha="center", va="bottom",
                            fontsize=7.5, color=INK)
        ax.set_xticks(x, xl)
        ax.set_title(title, loc="left", fontsize=10, color=INK)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.axhline(0, color=AXIS, lw=1)
    axes[0].legend(title="Migrant exposure quartile", frameon=False, fontsize=8, title_fontsize=8,
                   loc="upper left", labelcolor=INK2)
    fig.suptitle("The most migrant-exposed districts (Auckland, Christchurch, Wellington...) got most of the surge,\n"
                 "had the slowest rent growth, and built the most", x=0.01, y=0.97, ha="left", fontsize=12, color=INK)
    fig.text(0.01, 0.01, "Quartiles of 66 districts by predicted non-NZ arrivals per 100 residents, 2015-19; "
             "averages weighted by 2013 population. Rent = geometric mean of new bonds, year ended February.",
             fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, 0.04, 1, 0.93))
    fig.savefig(OUT / "fig_exposure_quartiles.png")


if __name__ == "__main__":
    event_chart()
    quartile_chart()
