"""Test G chart: long-difference scatter and elasticity forest."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
R = pd.read_csv(HERE / "results/estimates.csv")
L = pd.read_csv(HERE / "results/long_difference_2019_2023.csv", index_col=0)
P = pd.read_csv(HERE / "data/field_panel.csv")
BLUE, ORANGE, BLUE_LIGHT = "#257de0", "#f47230", "#84b9f3"
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 8.5, "axes.edgecolor": GRID, "xtick.color": TEXT2, "ytick.color": TEXT2,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 9, "axes.titlecolor": TEXT})

fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 4.6), gridspec_kw={"width_ratios": [1.15, 1]})
size = P[P.year == 2019].set_index("field").domestic.reindex(L.index)
x, y = 100 * L.d_ln_au_vac_2018_22, 100 * L.d_ln_domestic_2019_23
ax.scatter(x, y, s=np.sqrt(size) / 2.2, color=BLUE, alpha=0.7, linewidth=0)
ax.axhline(0, color=TEXT2, linewidth=0.6)
for f in ["Nursing", "Teacher Education", "Building", "Electrical and Electronic Engineering and Technology",
          "Veterinary Studies", "Tourism", "Food and Hospitality", "Computer Science"]:
    if f in L.index:
        ax.annotate(f.replace(" Engineering and Technology", " eng."), (x[f], y[f]), xytext=(4, 3),
                    textcoords="offset points", fontsize=6.8, color=TEXT2)
ax.set_xlabel("Australian job ads in matching occupations,\n% change 2018 → 2022 (log points)", color=TEXT2)
ax.set_ylabel("NZ domestic enrolments,\n% change 2019 → 2023 (log points)", color=TEXT2)
ax.set_title(f"46 fields of study (correlation {np.corrcoef(x, y)[0, 1]:.2f})",
             loc="left")
ax.grid(color=GRID, linewidth=0.6)

rows = [("domestic enrolments", "All fields"), ("domestic enrolments, weighted by field size", "Weighted by field size"),
        ("domestic enrolments, + field trends", "With field-specific trends"),
        ("domestic enrolments, fields >= 1,000 students", "Fields with 1,000+ students"),
        ("domestic enrolments, same-year vacancies", "Same-year job ads"),
        ("domestic enrolments, trade fields", "Trade fields only"),
        ("domestic enrolments, non-trade fields", "Non-trade fields only")]
for i, (spec, lab) in enumerate(rows):
    r = R[(R.spec == spec) & R.regressor.isin(["ln_vac_lag", "ln_vac"])].iloc[0]
    bx.plot([r.lo, r.hi], [i, i], color=BLUE_LIGHT, linewidth=3, solid_capstyle="round")
    bx.plot(r.b, i, "o", color=BLUE, markersize=5)
    bx.text(1.08, i, f"{r.b:+.2f}", va="center", fontsize=7.5, color=TEXT)
r = R[(R.spec == "domestic enrolments, lag + lead (placebo)") & (R.regressor == "ln_vac_lead")].iloc[0]
i = len(rows)
bx.plot([r.lo, r.hi], [i, i], color=GRID, linewidth=3, solid_capstyle="round")
bx.plot(r.b, i, "o", color=TEXT2, markersize=5)
bx.text(1.08, i, f"{r.b:+.2f}", va="center", fontsize=7.5, color=TEXT)
bx.set_yticks(range(len(rows) + 1), [l for _, l in rows] + ["Placebo: NEXT year's job ads"], fontsize=7.5)
bx.axvline(0, color=TEXT2, linewidth=0.7)
bx.set_xlim(-0.6, 1.2)
bx.invert_yaxis()
bx.set_title("% change in NZ enrolments per 1% more\nAustralian job ads the year before (95% CI)", loc="left")
bx.grid(axis="x", color=GRID, linewidth=0.6)

fig.suptitle("No brain gain from Australian demand: NZ training barely responds when Australia hires in a field",
             x=0.01, ha="left", fontsize=10.5, color=TEXT)
fig.text(0.01, 0.015, "Education Counts provider-based enrolments by predominant narrow field (domestic students, all levels), 2016-2025; "
         "Jobs and Skills Australia Internet Vacancy Index, ANZSCO 4-digit, national.\nEach field is matched to the occupations it trains for "
         "(crosswalk in brain_gain.py). Dot size = 2019 enrolments.", fontsize=6.6, color=TEXT2)
fig.subplots_adjust(left=0.08, right=0.96, top=0.84, bottom=0.22, wspace=0.6)
fig.savefig(HERE / "fig_brain_gain.png", dpi=200)
