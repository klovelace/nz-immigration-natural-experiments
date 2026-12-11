"""Supplementary checks for Test A: event study without Auckland, and a plain-numbers table
comparing the most and least migrant-exposed districts."""
import sys
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
from models import event_study, HERE, OUT

mm = pd.read_csv(HERE / "district_monthly_rent.csv", parse_dates=["month"])
p = pd.read_csv(HERE / "district_annual.csv")
e_noak = event_study(mm, drop=("Auckland",))[0].assign(spec="excl_auckland")
e_noak4 = event_study(mm, drop=("Auckland", "Queenstown-Lakes", "Wellington", "Christchurch"))[0].assign(spec="excl_big4")
ev = pd.read_csv(OUT / "event_study.csv")
ev = pd.concat([ev[~ev.spec.isin(["excl_auckland", "excl_big4"])], e_noak, e_noak4], ignore_index=True)
ev.to_csv(OUT / "event_study.csv", index=False)
print(pd.concat([e_noak.set_index("year")[["coef", "se"]].add_prefix("noAK_"),
                 e_noak4.set_index("year")[["coef", "se"]].add_prefix("noBig4_")], axis=1).round(2).to_string())

# quartiles of exposure (predicted non-NZ arrivals per 100 residents, 2015-19)
x = p[p.year.between(2015, 2019)].groupby("ta").z_pred_pc.mean()
q = pd.qcut(x, 4, labels=["Q1 least exposed", "Q2", "Q3", "Q4 most exposed"])
p["q"] = p.ta.map(q)
pop = p[p.year == 2013].set_index("ta")["pop"]   # fixed 2013 census weights
END = [2015, 2019, 2022, 2026]
complete = p[p.year.isin(END)].groupby("ta").rent_gmean.count().eq(len(END))
complete = set(complete[complete].index)
def wmean(g, col):
    g = g.dropna(subset=[col])
    return np.average(g[col], weights=g.ta.map(pop))
rows = []
for name, g in p.groupby("q", observed=True):
    def lvl(y, col="rent_gmean"):
        s = g[(g.year == y) & g.ta.isin(complete)]
        return np.average(s[col], weights=s.ta.map(pop))
    rows.append({
        "group": name, "n_districts": g.ta.nunique(),
        "example_districts": ", ".join(g[g.year == 2013].nlargest(3, "pop").ta),
        "n_in_rent_growth": len(set(g.ta) & complete),
        "pred_arrivals_per100_2015_19": wmean(g[g.year.between(2015, 2019)], "z_pred_pc"),
        "pred_arrivals_per100_2021_22": wmean(g[g.year.between(2021, 2022)], "z_pred_pc"),
        "pred_arrivals_per100_2024": wmean(g[g.year == 2024], "z_pred_pc"),
        "rent_growth_pct_2015_19": 100 * (lvl(2019) / lvl(2015) - 1),
        "rent_growth_pct_2019_22": 100 * (lvl(2022) / lvl(2019) - 1),
        "rent_growth_pct_2022_26": 100 * (lvl(2026) / lvl(2022) - 1),
        "dwellings_per_1000_2010_14": wmean(g[g.year.between(2010, 2014)], "dwellings_per_1000"),
        "dwellings_per_1000_2015_19": wmean(g[g.year.between(2015, 2019)], "dwellings_per_1000"),
        "dwellings_per_1000_2020_25": wmean(g[g.year.between(2020, 2025)], "dwellings_per_1000"),
    })
t = pd.DataFrame(rows)
t.to_csv(OUT / "exposure_quartiles.csv", index=False)
pd.set_option("display.width", 250)
print(t.round(2).T.to_string())
