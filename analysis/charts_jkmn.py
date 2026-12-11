"""Charts for Tests J (crime), K (firms), M (qualifications) and N (trust)."""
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


def scatter_fit(ax, x, y, s, labels=None, color=BLUE):
    ax.scatter(x, y, s=s, color=color, alpha=0.7, linewidth=0)
    b = np.polyfit(x, y, 1, w=np.sqrt(s))
    xs = np.linspace(x.min(), x.max(), 10)
    ax.plot(xs, np.polyval(b, xs), "--", color=TEXT2, linewidth=1)
    ax.axhline(0, color=TEXT2, linewidth=0.6)
    ax.grid(color=GRID, linewidth=0.6)


# ---------------------------------------------------------------- J crime
d = pd.read_csv(A / "test_j/results/long_diff_total.csv")
R = pd.read_csv(A / "test_j/results/estimates.csv")
fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 4.3), gridspec_kw={"width_ratios": [1.1, 1]})
scatter_fit(ax, d.expo, 100 * d.dln, np.sqrt(d["pop"]) / 6)
for _, r in d.iterrows():
    if r.unit in ["Auckland", "Wellington Area", "Hamilton City Area", "Canterbury Metro Area"]:
        ax.annotate(r.unit.replace(" Area", ""), (r.expo, 100 * r.dln), xytext=(4, 3), textcoords="offset points",
                    fontsize=7, color=TEXT2)
ax.set_xlabel("Predicted non-NZ migrant arrivals 2023-25, per 100 residents", color=TEXT2)
ax.set_ylabel("Change in victimisations 2022 → 2025 (%)", color=TEXT2)
ax.set_title("28 police-area units (Auckland's ten areas combined)", loc="left")
rows = [("total", "All victimisations"), ("violent", "Violent"), ("property", "Property"), ("burglary", "Burglary"),
        ("theft", "Theft"), ("assault", "Assault"), ("sexual", "Sexual"), ("robbery", "Robbery")]
for i, (k, lab) in enumerate(rows):
    for model, col, off in [("long diff 2022->2025", BLUE, -0.15), ("placebo 2021->2022", TEXT2, 0.15)]:
        r = R[(R.offence == k) & (R.model == model)].iloc[0]
        bx.plot([100 * (r.b - 1.96 * r.se), 100 * (r.b + 1.96 * r.se)], [i + off] * 2,
                color=BLUE_LIGHT if col == BLUE else GRID, linewidth=3, solid_capstyle="round")
        bx.plot(100 * r.b, i + off, "o", color=col, markersize=4.5)
bx.axvline(0, color=TEXT2, linewidth=0.7)
bx.axvline(1, color=ORANGE, linewidth=0.8, linestyle=":")
bx.text(1.1, -0.75, "if crime grew\nwith population", color=ORANGE, fontsize=7, va="top")
bx.set_yticks(range(len(rows)), [l for _, l in rows])
bx.invert_yaxis()
bx.set_xlabel("% change per extra arrival per 100 residents (95% CI)", color=TEXT2)
bx.set_title("Blue: during the surge (2022→25). Grey: placebo\nbefore it (2021→22, border closed)", loc="left")
bx.grid(axis="x", color=GRID, linewidth=0.6)
fig.suptitle("No crime rise where the 2023-25 migrant surge landed: victimisations fell slightly in the most-exposed areas",
             x=0.01, ha="left", fontsize=10.5, color=TEXT)
fig.text(0.01, 0.015, "NZ Police victimisations by police area (via figure.nz), calendar years 2021-2025; predicted arrivals from Test A "
         "(2013 settlement pattern × national arrivals). Dot size = population.", fontsize=6.6, color=TEXT2)
fig.subplots_adjust(left=0.07, right=0.97, top=0.84, bottom=0.17, wspace=0.35)
fig.savefig(A / "test_j/fig_crime.png", dpi=200)

# ---------------------------------------------------------------- K firms
R = pd.read_csv(A / "test_k/results/estimates.csv")
iv = R[R.model.str.startswith("2SLS")].copy()
names = {"all": "All industries", "transport": "Transport, postal, warehousing", "hospitality": "Accommodation & food",
         "admin_support": "Administrative & support", "health": "Health care & social assistance",
         "construction": "Construction", "agriculture": "Agriculture, forestry, fishing", "manufacturing": "Manufacturing",
         "real_estate": "Rental & real estate", "retail": "Retail trade", "professional": "Professional & technical"}
iv["lab"] = iv.industry.map(names)
iv = pd.concat([iv[iv.industry == "all"], iv[iv.industry != "all"].sort_values("coef", ascending=False)])
nat = pd.read_csv(A / "test_k/results/national_births.csv")
fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 4.4), gridspec_kw={"width_ratios": [0.9, 1.1]})
ax.plot(nat.year, nat.birth_units / 1000, color=BLUE, linewidth=2)
ax.set_title("New business locations per year, NZ (thousands)", loc="left")
ax.axvspan(2020.6, 2022.6, color=GRID)
ax.text(2021.6, nat.birth_units.min() / 1000, "border\nclosed", ha="center", va="bottom", fontsize=7, color=TEXT2)
ax.grid(color=GRID, linewidth=0.6)
ax.set_xlabel("Year ended February", color=TEXT2)
for i, (_, r) in enumerate(iv.iterrows()):
    col = BLUE if r.industry != "all" else TEXT
    bx.plot([100 * (r.coef - 1.96 * r.se), 100 * (r.coef + 1.96 * r.se)], [i, i], color=BLUE_LIGHT, linewidth=3,
            solid_capstyle="round")
    bx.plot(100 * r.coef, i, "o", color=col, markersize=5)
bx.axvline(0, color=TEXT2, linewidth=0.7)
bx.axvline(1, color=ORANGE, linewidth=0.8, linestyle=":")
bx.text(1.3, len(iv) - 0.6, "in proportion\nto population", color=ORANGE, fontsize=7, va="bottom")
bx.set_yticks(range(len(iv)), iv.lab, fontsize=7.5)
bx.invert_yaxis()
bx.set_xlabel("% more new businesses per extra arrival\nper 100 residents (95% CI)", color=TEXT2)
bx.set_title("Effect of migrant arrivals by industry\n(2015-24, 66 districts)", loc="left")
bx.grid(axis="x", color=GRID, linewidth=0.6)
fig.suptitle("Migrants add new businesses roughly in proportion to the people they add, mostly in transport and hospitality",
             x=0.01, ha="left", fontsize=10.5, color=TEXT)
fig.text(0.01, 0.015, "Stats NZ business demography (geographic unit births, via figure.nz), years ended February 2010-2025; "
         "arrivals instrumented with Test A's predicted arrivals; district and year fixed effects.", fontsize=6.6, color=TEXT2)
fig.subplots_adjust(left=0.06, right=0.97, top=0.84, bottom=0.17, wspace=0.55)
fig.savefig(A / "test_k/fig_firms.png", dpi=200)

# ---------------------------------------------------------------- M qualifications
t = pd.read_csv(A / "test_m/results/european_thirds.csv")
R = pd.read_csv(A / "test_m/results/estimates.csv")
fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 4.2))
w = 0.38
for j, (per, col) in enumerate([("2013-18", BLUE_LIGHT), ("2018-23", BLUE)]):
    s = t[t.period == per]
    ax.bar(np.arange(3) + (j - 0.5) * w, s.d_degree, w, color=col, label=per.replace("-", "→20"))
    for k, v in enumerate(s.d_degree):
        ax.text(k + (j - 0.5) * w, v + 0.05, f"+{v:.1f}", ha="center", fontsize=7, color=TEXT)
ax.set_xticks(range(3), ["Fewest arrivals", "Middle", "Most arrivals"])
ax.set_ylabel("Change in share with a degree (points)", color=TEXT2)
ax.set_title("European residents (about 80% NZ-born), districts in thirds", loc="left")
ax.legend(frameon=False, fontsize=7.5)
ax.grid(axis="y", color=GRID, linewidth=0.6)
eths = ["European", "Māori", "Pacific Peoples", "Asian"]
for i, e in enumerate(eths):
    for k, (y, col, off) in enumerate([("d_degree", BLUE, -0.15), ("d_none", ORANGE, 0.15)]):
        r = R[(R.eth == e) & (R.outcome == y) & (R.spec == "predicted arrivals + 2013 level")].iloc[0]
        bx.plot([r.b - 1.96 * r.se, r.b + 1.96 * r.se], [i + off] * 2, color=GRID, linewidth=3)
        bx.plot(r.b, i + off, "o", color=col, markersize=5, label=("Degree" if y == "d_degree" else "No qualification") if i == 0 else None)
bx.axvline(0, color=TEXT2, linewidth=0.7)
bx.set_yticks(range(len(eths)), eths)
bx.invert_yaxis()
bx.legend(frameon=False, fontsize=7.5, loc="lower right")
bx.set_xlabel("Points per extra predicted arrival per 100 residents (95% CI)", color=TEXT2)
bx.set_title("Change in qualification shares, 2013→18 and 2018→23 stacked", loc="left")
bx.grid(axis="x", color=GRID, linewidth=0.6)
fig.suptitle("Mixed signals on locals moving up: more degrees, but also more people with no qualification, in every group",
             x=0.01, ha="left", fontsize=10.5, color=TEXT)
fig.text(0.01, 0.015, "Census highest qualification by ethnic group and district, people 15+ (Stats NZ via figure.nz). "
         "Rising 'no qualification' in all groups suggests 2018/2023 census data issues in migrant-heavy districts.",
         fontsize=6.6, color=TEXT2)
fig.subplots_adjust(left=0.07, right=0.97, top=0.84, bottom=0.17, wspace=0.4)
fig.savefig(A / "test_m/fig_qualifications.png", dpi=200)

# ---------------------------------------------------------------- N trust
r23 = pd.read_csv(A / "test_n/results/regions_2023.csv", index_col=0)
g = pd.read_csv(A / "test_n/results/region_groups_2016_2023.csv", index_col=0)
fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 4.3))
grp = ["Born in NZ", "Long-term migrant", "Recent migrant"]
v16, v23 = [65.0, 73.1, 81.2], [55.1, 65.7, 76.1]
x = np.arange(3)
ax.bar(x - 0.19, v16, 0.38, color=BLUE_LIGHT, label="2016")
ax.bar(x + 0.19, v23, 0.38, color=BLUE, label="2023")
for i in range(3):
    ax.text(i - 0.19, v16[i] + 1, f"{v16[i]:.0f}", ha="center", fontsize=7)
    ax.text(i + 0.19, v23[i] + 1, f"{v23[i]:.0f}", ha="center", fontsize=7)
ax.set_xticks(x, grp)
ax.set_ylim(0, 95)
ax.set_ylabel("% rating trust in others 7-10 out of 10", color=TEXT2)
ax.set_title("Migrants trust other people more than the NZ-born do", loc="left")
ax.legend(frameon=False, fontsize=7.5)
ax.grid(axis="y", color=GRID, linewidth=0.6)
bx.scatter(g.arr_per100_2016_23, g.d_high, s=80, color=BLUE)
for n, r in g.iterrows():
    bx.annotate(n, (r.arr_per100_2016_23, r.d_high), xytext=(-5 if n == "Auckland" else 5, 6), ha="right" if n == "Auckland" else "left", textcoords="offset points", fontsize=7, color=TEXT2)
bx.set_xlabel("Non-NZ migrant arrivals 2016-23, per 100 residents", color=TEXT2)
bx.set_ylabel("Change in % with high trust, 2016 → 2023 (points)", color=TEXT2)
bx.set_title("Trust fell everywhere, least in Auckland and Canterbury", loc="left")
bx.grid(color=GRID, linewidth=0.6)
fig.suptitle("No sign that immigration erodes trust: trust fell least where most migrants arrived",
             x=0.01, ha="left", fontsize=10.5, color=TEXT)
fig.text(0.01, 0.015, "Stats NZ General Social Survey well-being tables (via figure.nz), 2016 and 2023 (YE April 2024); "
         "question wording changed slightly between waves. Arrivals from Test A's district panel.", fontsize=6.6, color=TEXT2)
fig.subplots_adjust(left=0.07, right=0.97, top=0.84, bottom=0.17, wspace=0.3)
fig.savefig(A / "test_n/fig_trust.png", dpi=200)
print("ok")
