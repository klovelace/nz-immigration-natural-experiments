"""Test F charts: event studies and long-difference estimates."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ES = pd.read_csv(HERE / "results/event_study.csv")
LD = pd.read_csv(HERE / "results/long_differences.csv")
BLUE, ORANGE, BLUE_LIGHT = "#257de0", "#f47230", "#84b9f3"
TEXT, TEXT2, GRID, SHADE = "#191919", "#666666", "#e6e6e6", "#f2f2f2"
plt.rcParams.update({"font.size": 8.5, "axes.edgecolor": GRID, "xtick.color": TEXT2, "ytick.color": TEXT2,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 9, "axes.titlecolor": TEXT})

# ---------------------------------------------------------------- figure 1: event studies
panels = [("unit", "migrant_pct2019", "Migrant employees\n(% of 2019 workforce)", BLUE),
          ("unit", "ln_emp", "All employees (%)", BLUE),
          ("unit", "ln_K", "Real capital stock (%)", ORANGE),
          ("unit", "inv_rate", "Investment rate\n(GFCF / capital, pp)", ORANGE),
          ("productivity", "ln_hours", "Hours worked (%)", BLUE),
          ("productivity", "ln_output_per_hour", "Output per hour (%)", ORANGE)]
fig, axes = plt.subplots(2, 3, figsize=(10, 5.6), sharex=True)
for ax, (lev, y, title, col) in zip(axes.flat, panels):
    e = ES[(ES.level == lev) & (ES.outcome == y)].sort_values("year")
    e = pd.concat([e, pd.DataFrame({"year": [2020], "b": [0.0], "se": [0.0]})]).sort_values("year")
    ax.axvspan(2020.5, 2022.5, color=SHADE, zorder=0)
    ax.axhline(0, color=TEXT2, linewidth=0.7)
    ax.fill_between(e.year, e.b - 1.96 * e.se, e.b + 1.96 * e.se, color=col, alpha=0.18, linewidth=0)
    ax.plot(e.year, e.b, color=col, marker="o", markersize=3, linewidth=1.5)
    ax.set_title(title, loc="left")
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.set_xticks([2014, 2016, 2018, 2020, 2022, 2024])
    n = int(ES[(ES.level == lev) & (ES.outcome == y)].n_units.iloc[0])
    ax.text(0.02, 0.03, f"{n} industries", transform=ax.transAxes, fontsize=7, color=TEXT2)
axes[0, 0].text(2021.5, axes[0, 0].get_ylim()[0] + 0.3, "border\nclosed", ha="center", fontsize=7, color=TEXT2, va="bottom")
fig.suptitle("Industries that lost the most migrants cut hours, but did not build up capital",
             x=0.01, ha="left", fontsize=10.5, color=TEXT)
fig.text(0.01, 0.895, "Extra change for an industry with 10 points more of its 2019 workforce on visa types that drained in the closure "
         "\n(working holiday, student, post-study), relative to YE March 2020. 95% intervals.", fontsize=7.5, color=TEXT2)
fig.text(0.01, 0.01, "Sources: MBIE Migrant Employment Data; Stats NZ national accounts (capital stock, GFCF by industry, YE March 2013-2025); "
         "Stats NZ productivity statistics (bottom row, measured sector). Shaded: YE March 2021-22.", fontsize=6.6, color=TEXT2)
fig.subplots_adjust(left=0.06, right=0.98, top=0.82, bottom=0.08, hspace=0.42, wspace=0.25)
fig.savefig(HERE / "fig_event_study.png", dpi=200)

# ---------------------------------------------------------------- figure 2: long differences forest
rows = [("all market industries", "ln_K", "Real capital stock"),
        ("all market industries", "ln_gfcf", "Investment (GFCF)"),
        ("all market industries", "ln_capex_per_worker_aes", "Capex per worker (AES)"),
        ("high-level by asset", "ln_K_plant", "Plant, machinery & equipment stock"),
        ("productivity industries", "ln_capital_services", "Capital services"),
        ("productivity industries", "ln_hours", "Hours worked"),
        ("productivity industries", "ln_output_per_hour", "Output per hour"),
        ("productivity industries excl. tourism-hit", "ln_output_per_hour", "Output per hour, excl. tourism-hit")]
fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True)
for ax, (w, title) in zip(axes, [("closure", "Closure: per 1% of workforce LOST in migrants\n(YE Mar 2020 → 2022)"),
                                  ("reopening", "Reopening: per 1% of workforce GAINED in migrants\n(YE Mar 2022 → 2025)")]):
    for i, (spec, y, lab) in enumerate(rows):
        r = LD[(LD.spec == spec) & (LD.outcome == y) & (LD.window == w)].iloc[0]
        yy = len(rows) - 1 - i
        lo, hi = max(r.ar_lo, -8), min(r.ar_hi, 8)
        col = ORANGE if "capital" in lab.lower() or "invest" in lab.lower() or "capex" in lab.lower() or "plant" in lab.lower() else BLUE
        ax.plot([lo, hi], [yy, yy], color=col, linewidth=2, alpha=0.5, solid_capstyle="round")
        ax.plot(r.b, yy, "o", color=col, markersize=5)
        ax.text(7.9, yy, f"{r.b:+.1f}", va="center", ha="right", fontsize=7.5, color=TEXT2)
    ax.axvline(0, color=TEXT2, linewidth=0.8)
    ax.set_xlim(-8, 8)
    ax.set_title(title, loc="left")
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    ax.set_xlabel("% change in outcome (2SLS, Anderson–Rubin 95% set)", color=TEXT2)
axes[0].set_yticks(range(len(rows)), [r[2] for r in rows][::-1])
fig.suptitle("Losing migrants raised no investment; the productivity gain is confined to COVID-hit tourism industries",
             x=0.01, ha="left", fontsize=10.5, color=TEXT)
fig.text(0.01, 0.01, "Orange = capital measures. Instrument: 2019 share on drained visa types (closure) or on any temporary visa (reopening). "
         "Weighted by 2019 employment.", fontsize=6.6, color=TEXT2)
fig.subplots_adjust(left=0.24, right=0.98, top=0.82, bottom=0.17, wspace=0.08)
fig.savefig(HERE / "fig_long_differences.png", dpi=200)
print("written")
