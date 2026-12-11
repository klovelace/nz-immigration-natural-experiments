"""Charts for Tests P (housing and the ability to build) and Q (alternative instruments for GDP)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

A = Path(__file__).resolve().parent
BLUE, ORANGE, BLUE_LIGHT, GREY = "#257de0", "#f47230", "#84b9f3", "#9a9a9a"
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 8.5, "axes.edgecolor": GRID, "xtick.color": TEXT2, "ytick.color": TEXT2,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 9, "axes.titlecolor": TEXT})


def forest(ax, items, xlabel):
    for i, (lab, b, lo, hi, col) in enumerate(items):
        ax.plot([lo, hi], [i, i], color=GRID, linewidth=3, solid_capstyle="round")
        ax.plot(b, i, "o", color=col, markersize=5.5)
        ax.text(b, i - 0.2, f"{b:+.2f}", fontsize=7, color=TEXT2, ha="center")
    ax.set_yticks(range(len(items)), [x[0] for x in items])
    ax.set_ylim(len(items) - 0.5, -0.75)
    ax.axvline(0, color=TEXT2, linewidth=0.7)
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    ax.set_xlabel(xlabel, color=TEXT2)


# ---------------------------------------------------------------- P housing
E = pd.read_csv(A / "test_p/results/estimates.csv")


def g(model, term="expo"):
    r = E[(E.model == model) & (E.term == term)].iloc[0]
    return r.b, r.lo, r.hi


fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.5, 4.6))
items = []
for lab, m, col in [("Different areas, same window", "SA2 rents, window FE only", GREY),
                    ("Different areas, same district\nand window", "SA2 rents, district x window FE", GREY),
                    ("Same area over time", "SA2 rents, SA2 FE + district x window FE", BLUE),
                    ("...excluding Auckland", "SA2 rents, SA2 FE + district x window FE, excl. Auckland", BLUE_LIGHT),
                    ("Placebo: NEXT window's\narrivals (should be 0)", "Placebo: SA2 rents on NEXT window's arrivals (SA2 FE + district x window FE)", ORANGE)]:
    items.append((lab, *g(m), col))
ax.set_xlim(-3, 3)
forest(ax, items, "% rent growth over 3 years per extra predicted\narrival per 100 residents (95% CI)")
ax.set_title("Small-area rents (~900 areas x 4 three-year windows)", loc="left")
items = []
for lab, m, col in [("House prices, all districts", "District d_price, district FE", BLUE),
                    ("...excluding Auckland", "District d_price, district FE, excl. Auckland", BLUE_LIGHT),
                    ("Dwellings consented, all", "District consents_per1000, district FE", ORANGE),
                    ("...excluding Auckland", "District consents_per1000, district FE, excl. Auckland", "#f9b48e"),
                    ("Rents, all districts", "District d_rent, district FE", GREY)]:
    items.append((lab, *g(m), col))
bx.set_xlim(-20, 30)
forest(bx, items, "Per extra predicted arrival per 100 residents (95% CI);\nprices and rents % over 3 years, consents per 1,000 a year")
bx.set_title("Districts (67), district and window fixed effects", loc="left")
fig.suptitle("Finer geography doesn't settle the housing question: the within-place estimates rest on Auckland and fail a placebo",
             x=0.01, ha="left", fontsize=10, color=TEXT)
fig.text(0.01, 0.015, "Tenancy Services bonds by SA2 (geometric mean rent, change within dwelling type x bedrooms); HUD urban development dashboard "
         "(prices, rents, consents). Predicted arrivals = 2013 birthplace shares\nx national arrivals by region (Tests A and I). Associations with "
         "predicted arrivals, clustered by district. Supply-constraint interactions and crowding are in the write-up (imprecise or Auckland-driven).",
         fontsize=6.5, color=TEXT2)
fig.subplots_adjust(left=0.2, right=0.96, top=0.86, bottom=0.22, wspace=0.72)
fig.savefig(A / "test_p/fig_housing_supply.png", dpi=200)

# ---------------------------------------------------------------- Q instruments
R = pd.read_csv(A / "test_q/results/push_iv_estimates.csv")
specs = [("Test D baseline (Australian unemployment only)", "Australian unemployment\n(Test D)", TEXT),
         ("Push (origin unemployment), lag 8", "Origin-country unemployment\n(lag 8)", BLUE),
         ("Push (origin unemployment) excl. top export markets, lag 8", "...excluding top\nexport markets", BLUE_LIGHT),
         ("Push (origin GDP growth), lag 4, Australian unemployment controlled", "Origin GDP growth,\nAustralia controlled", ORANGE)]
outs = [("log_gdp_pc", "GDP per working-age person"), ("log_gdp_per_hour", "GDP per hour"),
        ("log_real_hourly_earnings", "Real hourly earnings")]
fig, axs = plt.subplots(1, 3, figsize=(11, 4.2), sharey=True)
for k, (y, ylab) in enumerate(outs):
    ax = axs[k]
    for i, (s, lab, col) in enumerate(specs):
        r = R[(R.spec == s) & (R.outcome == y) & (R.h == 8)].iloc[0]
        lo, hi = r.ar_lo, r.ar_hi
        unb = (not np.isfinite(lo)) or lo <= -15 or hi >= 15
        lo_p, hi_p = max(lo if np.isfinite(lo) else -6, -6), min(hi if np.isfinite(hi) else 6, 6)
        ax.plot([lo_p, hi_p], [i, i], color=GRID, linewidth=3, linestyle=":" if unb else "-")
        ax.plot(np.clip(r.b, -6, 6), i, "o", color=col, markersize=5.5)
        ax.text(-5.8, i - 0.3, f"first-stage F {r.F:.0f}", fontsize=6.5, color=TEXT2, ha="left")
    ax.set_xlim(-6, 6)
    ax.axvline(0, color=TEXT2, linewidth=0.7)
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    ax.set_title(ylab, loc="left")
    if k == 0:
        ax.set_yticks(range(len(specs)), [s[1] for s in specs])
        ax.set_ylim(len(specs) - 0.5, -0.75)
axs[1].set_xlabel("% change after 8 quarters when net migration adds 1% to population (Anderson-Rubin 95% set; dotted = unbounded or beyond ±6)",
                  color=TEXT2)
fig.suptitle("A second instrument from migrants' origin countries is weak or rides the same global cycle; it neither confirms nor overturns Test D",
             x=0.01, ha="left", fontsize=10, color=TEXT)
fig.text(0.01, 0.015, "Push index = 2002-06 shares of non-NZ-citizen arrivals by country of last residence (Australia excluded) x World Bank unemployment "
         "or GDP-per-person growth.\nSame local-projection IV, controls and sample as Test D (2002-26). F = first-stage F.",
         fontsize=6.5, color=TEXT2)
fig.subplots_adjust(left=0.19, right=0.98, top=0.85, bottom=0.2, wspace=0.12)
fig.savefig(A / "test_q/fig_push_instrument.png", dpi=200)

S = pd.read_csv(A / "test_q/results/synth_border_paths.csv")
fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.5, 4.2))
for o, axx, title in [("gdp_per_person", ax, "Real GDP per person, % vs 2019Q4"), ("population", bx, "Population, % vs 2019Q4")]:
    d = S[(S.outcome == o) & (S.quarter >= "2015-Q1")]
    x = np.arange(len(d))
    axx.axvspan(list(d.quarter).index("2020-Q2"), list(d.quarter).index("2022-Q3"), color="#f2f2f2")
    axx.plot(x, d.synthetic, color=GREY, linewidth=1.6, label="Synthetic NZ (weighted OECD mix)")
    axx.plot(x, d.nz, color=BLUE, linewidth=1.8, label="New Zealand")
    ticks = [i for i, q in enumerate(d.quarter) if q.endswith("Q1") and int(q[:4]) % 2 == 1]
    axx.set_xticks(ticks, [d.quarter.iloc[i][:4] for i in ticks])
    axx.grid(axis="y", color=GRID, linewidth=0.6)
    axx.set_title(title, loc="left")
ax.legend(frameon=False, fontsize=7, loc="lower left")
ax.text(list(S[(S.outcome == "gdp_per_person") & (S.quarter >= "2015-Q1")].quarter).index("2020-Q2") + 0.5, -9, "border\nclosed", fontsize=7, color=TEXT2)
fig.suptitle("When the border shut, NZ's population fell ~3% behind its comparison group but GDP per person did not fall behind",
             x=0.01, ha="left", fontsize=10, color=TEXT)
fig.text(0.01, 0.015, "OECD Quarterly National Accounts (real GDP, USD PPP, chain-linked; quarterly population). Weights fitted on 2010-19; "
         "Australia excluded. Placebo rank of NZ's post/pre fit ratio: 21 of 38 (GDP per person). \nConfounded by NZ's COVID elimination "
         "strategy: a check on whether a large migration effect is plausible, not an estimate of one.", fontsize=6.5, color=TEXT2)
fig.subplots_adjust(left=0.06, right=0.98, top=0.85, bottom=0.2, wspace=0.2)
fig.savefig(A / "test_q/fig_border_synth.png", dpi=200)
print("charts P/Q written")
