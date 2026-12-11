"""Charts for Test B. Palette: dataviz reference (light)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RES, DATA = HERE / "results", HERE / "data"
BLUE, ORANGE, BLUE_LIGHT = "#257de0", "#f47230", "#84b9f3"
TEXT, TEXT2, GRID, NEUTRAL, SHADE = "#191919", "#666666", "#e6e6e6", "#8c8c8c", "#f2f2f2"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": TEXT2, "xtick.color": TEXT2,
                     "ytick.color": TEXT2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 10, "axes.titlecolor": TEXT})
SRC = ("Source: MBIE Migrant Employment Data (IDI; not official statistics), Stats NZ Labour Cost Index. "
       "Shaded: border closed (Mar 2020 - Jul 2022).")


def qnum(qs):
    p = pd.PeriodIndex(qs, freq="Q")
    return p.year + (p.quarter - 1) / 4 + 0.125


def shade(ax):
    ax.axvspan(2020.2, 2022.6, color=SHADE, zorder=0, linewidth=0)


# ---- Figure 1: national migrant employees by visa group
g = pd.read_csv(DATA / "group_quarterly.csv")
nat = g.groupby("quarter")[["temp_flow", "temp_other", "recent"]].sum() / 1000
nat = nat[nat.index <= "2026Q2"]
x = qnum(nat.index)
fig, ax = plt.subplots(figsize=(7.5, 4.2))
shade(ax)
series = [("recent", "Residents of under 5 years", BLUE_LIGHT),
          ("temp_other", "Other temporary work visas\n(Essential Skills, AEWV, partner, RSE...)", ORANGE),
          ("temp_flow", "Working holiday, student\nand post-study visas", BLUE)]
for c, lab, col in series:
    ax.plot(x, nat[c], color=col, linewidth=2)
    ax.text(x[-1] + 0.15, nat[c].iloc[-1], lab, color=TEXT, fontsize=8, va="center")
ax.set_xlim(2012, 2030.2)
ax.set_ylim(0, 225)
ax.set_xticks(range(2012, 2027, 2))
ax.grid(axis="y", color=GRID, linewidth=0.6)
ax.set_ylabel("Employees (000s, quarterly average)")
ax.set_title("The border closure drained working-holiday and student workers; other visas were extended\n"
             "Migrant employees in New Zealand by visa group, 2012-2026", loc="left")
ax.text(2021.4, 222, "Border\nclosed", ha="center", fontsize=8, color=TEXT2, va="top")
ax.annotate("2021 Resident Visa:\ntemporary workers\nbecome residents", xy=(2022.9, 150), xytext=(2014.2, 160),
            fontsize=8, color=TEXT2, arrowprops=dict(arrowstyle="-", color=NEUTRAL, linewidth=0.8))
fig.text(0.01, 0.01, "Source: MBIE Migrant Employment Data (IDI; not official statistics). "
         "Shaded: border closed (Mar 2020 - Jul 2022).", fontsize=7, color=TEXT2)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(HERE / "fig_national_migrant_workers.png", dpi=200)
plt.close(fig)

# ---- Figure 2: event studies
es = pd.read_csv(RES / "event_study.csv")
es = es[(es.level == "group") & (~es.detrended)]
panels = [("migrant", "Migrant employees"), ("citizen", "Local employees (citizens and 5+ year residents)"),
          ("lci", "Wage rates for the same job (Labour Cost Index)"), ("total", "All employees")]
fig, axes = plt.subplots(2, 2, figsize=(10, 6.4), sharex=True)
for ax, (o, t) in zip(axes.flat, panels):
    d = es[es.outcome == o].copy()
    d["x"] = qnum(d.quarter)
    base = pd.DataFrame({"x": [qnum(["2019Q4"])[0]], "b": [0.0], "se": [0.0]})
    d = pd.concat([d, base]).sort_values("x")
    shade(ax)
    ax.fill_between(d.x, d.b - 1.96 * d.se, d.b + 1.96 * d.se, color=BLUE_LIGHT, alpha=0.45, linewidth=0)
    ax.plot(d.x, d.b, color=BLUE, linewidth=1.8)
    ax.axhline(0, color=TEXT2, linewidth=0.8)
    ax.set_title(t, loc="left")
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.set_xlim(2015, 2026.6)
for ax in axes[:, 0]:
    ax.set_ylabel("% difference vs 2019Q4,\nper 10 points of migrant reliance")
fig.suptitle("Industries that relied on migrants lost them in the closure, but local employment barely moved;\n"
             "wage rates rose about 1.5% (per 10 points of reliance) and fell back after reopening", x=0.01, y=0.97,
             ha="left", fontsize=10.5, color=TEXT)
fig.text(0.01, 0.01, "Each line: extra change in an industry with 10 points more of its 2019 workforce on temporary visas, relative to other\n"
         "industries (28 industry groups, weighted by employment, each industry's 2015-19 seasonal pattern removed, 95% CI clustered by industry).\n"
         + SRC, fontsize=7, color=TEXT2)
fig.subplots_adjust(left=0.09, right=0.98, top=0.83, bottom=0.13, hspace=0.3, wspace=0.18)
fig.savefig(HERE / "fig_event_study.png", dpi=200)
plt.close(fig)

# ---- Figure 3: industry scatter, shut vs reopen
t = pd.read_csv(RES / "industry_windows.csv", index_col=0)
ld = pd.read_csv(RES / "long_differences.csv")
LABS = {"shut": {"GH2": ("Accommodation & food", (4, 4)), "MN2": ("Admin & support", (4, -10)),
                 "AA3": ("Fishing & farm support", (4, 4)), "EE1": ("Construction", (6, 0)),
                 "QQ1": ("Health care", (8, -2)), "CC4": ("Printing", (5, 0)), "RS1": ("Arts & recreation", (-30, -12))},
        "reopen": {"GH2": ("Accommodation & food", (-40, 8)), "MN2": ("Admin & support", (-30, -14)),
                   "AA1": ("Agriculture", (-20, -14)), "AA3": ("Fishing & farm support", (-50, 7)),
                   "AA2": ("Forestry", (6, 0)), "QQ1": ("Health care", (10, -3)), "RS1": ("Arts & recreation", (6, 2)),
                   "EE1": ("Construction", (8, -10))}}
fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
for ax, win, title in ((axes[0], "shut", "Border closed: 2019 to year to June 2022"),
                       (axes[1], "reopen", "Reopened: year to June 2022 to year to June 2024")):
    xx, yy = t[f"{win}:d_migrant"], t[f"{win}:d_citizen"]
    sz = t.emp2019 / t.emp2019.max() * 400
    lim_x = (min(-12, xx.min() - 1), max(14, xx.max() + 1))
    xs = np.linspace(*lim_x, 10)
    ax.plot(xs, -xs, color=ORANGE, linewidth=1.2, linestyle=(0, (4, 2)))
    ax.axhline(0, color=TEXT2, linewidth=0.8)
    ax.axvline(0, color=TEXT2, linewidth=0.8)
    ax.scatter(xx, yy, s=sz, color=BLUE, alpha=0.7, edgecolor="white", linewidth=0.8, zorder=3)
    for k, (lab, off) in LABS[win].items():
        ax.annotate(lab, (xx[k], yy[k]), xytext=off, textcoords="offset points", fontsize=7, color=TEXT)
    r = ld[(ld.spec == "baseline") & (ld.level == "group") & (ld.window == win) & (ld.outcome == "d_citizen")].iloc[0]
    ax.text(0.02, 0.03 if win == "shut" else 0.97,
            f"2SLS: {r.b:+.2f} local jobs per migrant job\n(95% robust CI {r.ar_lo:+.2f} to {r.ar_hi:+.2f})",
            transform=ax.transAxes, fontsize=8, color=TEXT, va="bottom" if win == "shut" else "top")
    ax.set_xlim(*lim_x)
    ax.set_title(title, loc="left")
    ax.grid(color=GRID, linewidth=0.6)
    ax.set_xlabel("Change in migrant employees (% of 2019 workforce)")
axes[0].set_ylabel("Change in local employees (% of 2019 workforce)")
axes[0].text(4.5, -9.5, "Dashed: each migrant job\nleft or taken is matched\nby a local", color=ORANGE, fontsize=7.5, va="top")
fig.suptitle("When migrants left, locals did not move in; when migrants returned, industries taking the most\n"
             "saw local jobs fall (28 industry groups; bubble size = 2019 employment)", x=0.01, y=0.97, ha="left",
             fontsize=10.5, color=TEXT)
fig.text(0.01, 0.01, "Source: MBIE Migrant Employment Data (IDI; not official statistics). Locals = NZ citizens and "
         "residents of 5+ years; migrants = temporary visa holders and residents of under 5 years.",
         fontsize=7, color=TEXT2)
fig.subplots_adjust(left=0.08, right=0.98, top=0.82, bottom=0.16, wspace=0.15)
fig.savefig(HERE / "fig_industry_scatter.png", dpi=200)
plt.close(fig)

# ---- Figure 4: robustness forest
SPECS = [("group", "baseline", "Baseline (28 groups)"), ("group", "trend-adjusted", "Net of 2017-19 trend"),
         ("group", "control output growth", "Control for industry output"),
         ("group", "drop tourism industries", "Drop tourism industries"),
         ("group", "drop admin & support (labour hire)", "Drop labour hire"),
         ("group", "unweighted", "Unweighted"),
         ("ANZSIC2_Code", "baseline", "84 subdivisions"),
         ("ANZSIC2_Code", "within division", "Subdivisions, within division")]
fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True)
for ax, out, title, ref in ((axes[0], "d_citizen", "Local jobs per migrant job", -1),
                            (axes[1], "d_lci", "Wage rate change (%) per migrant job\nequal to 1% of the workforce", None)):
    for i, (lev, spec, lab) in enumerate(SPECS):
        for j, (win, col) in enumerate((("shut", BLUE), ("reopen", ORANGE))):
            r = ld[(ld.level == lev) & (ld.spec == spec) & (ld.window == win) & (ld.outcome == out)]
            if r.empty:
                continue
            r = r.iloc[0]
            y = i + (0.18 if j == 0 else -0.18)
            lo, hi = r.b - 1.96 * r.se, r.b + 1.96 * r.se
            ax.plot([lo, hi], [y, y], color=col, linewidth=1.6)
            ax.scatter([r.b], [y], color=col, s=26, zorder=3, marker="o" if r.F >= 10 else "D",
                       facecolor=col if r.F >= 10 else "white")
    ax.axvline(0, color=TEXT2, linewidth=0.8)
    if ref is not None:
        ax.axvline(ref, color=NEUTRAL, linewidth=1, linestyle=(0, (4, 2)))
        ax.text(ref - 0.05, -0.62, "full displacement", fontsize=7, color=TEXT2, ha="right", va="center")
    ax.set_title(title, loc="left")
    ax.grid(axis="x", color=GRID, linewidth=0.6)
axes[0].set_yticks(range(len(SPECS)))
axes[0].set_yticklabels([s[2] for s in SPECS])
axes[0].invert_yaxis()
axes[1].text(0.98, 0.02, "Negative = wages moved opposite to migrant numbers", transform=axes[1].transAxes,
             ha="right", fontsize=7.5, color=TEXT2)
h = [plt.Line2D([], [], color=BLUE, marker="o", linewidth=1.6), plt.Line2D([], [], color=ORANGE, marker="o", linewidth=1.6)]
fig.legend(h, ["Border closed (2019 to YE Jun 2022)", "Reopened (YE Jun 2022 to YE Jun 2024)"], loc="lower center", ncol=2,
           frameon=False, bbox_to_anchor=(0.5, 0.02))
fig.suptitle("Closure: no local take-up, small wage gain. Reopening: local jobs fell in high-inflow industries,\n"
             "but not when comparing subdivisions within the same broad sector", x=0.01, y=0.97, ha="left",
             fontsize=10.5, color=TEXT)
fig.text(0.01, 0.005, "2SLS with HC1 95% CIs; all first-stage F >= 10.", fontsize=7, color=TEXT2)
fig.subplots_adjust(left=0.2, right=0.98, top=0.8, bottom=0.17, wspace=0.08)
axes[0].set_ylim(len(SPECS) - 0.5, -0.9)
fig.savefig(HERE / "fig_robustness.png", dpi=200)
plt.close(fig)
print("charts written")
