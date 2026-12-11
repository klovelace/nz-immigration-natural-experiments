"""Test K: do migrants start firms? New business units by district vs migrant arrivals.

Outcome: births of geographic units (new business locations; Stats NZ business demography, via figure.nz),
by territorial authority (TA) and year ended February, 2001-2025, all industries and by industry.
Regressor: Test A's district panel (same TAs, same years ended February):
  z_pred_pc            predicted non-NZ arrivals per 100 residents (2013 settlement pattern x national arrivals)
  nonnz_arr_scaled_pc  recorded non-NZ arrivals per 100 residents, scaled to national totals (2015-24)
All models absorb TA and year fixed effects; SEs clustered by TA (Test A's reg()).

Benchmark: if new business locations simply scale with population, one extra arrival per 100 residents
(+1% population) raises births by about 1% (0.01 in log points). Coefficients well above 0.01 mean
migrants raise business formation more than proportionally; near zero means they add no new firms.
"""
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "analysis" / "test_a"))
from models import reg  # noqa: E402

OUT = HERE / "results"
OUT.mkdir(exist_ok=True)


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    for w in [" district", " city", " territory"]:
        s = s.replace(w, "")
    return s.strip()


def load_births():
    b = pd.read_csv(ROOT / "raw/figurenz_jn/business_births_deaths_TA_industry_2001_2025.csv")
    b = b[b.Measure.isin(["Geographic Units", "Employee Count"])]
    b["ta_n"] = b["Territorial authority"].map(norm)
    w = b.pivot_table(index=["ta_n", "Year ended February", "Industry"], columns=["Event", "Measure"],
                      values="Value", aggfunc="sum")
    w.columns = [f"{e.lower()}_{'units' if m.startswith('Geo') else 'emp'}" for e, m in w.columns]
    return w.reset_index().rename(columns={"Year ended February": "year"})


IND = {"Total all industries": "all", "Professional, scientific and technical services": "professional",
       "Construction": "construction", "Accommodation and food services": "hospitality",
       "Retail trade": "retail", "Transport, postal and warehousing": "transport",
       "Rental, hiring and real estate services": "real_estate", "Health care and social assistance": "health",
       "Administrative and support services": "admin_support", "Manufacturing": "manufacturing",
       "Agriculture, forestry and fishing": "agriculture"}


def main():
    log = []

    def pr(*s):
        line = " ".join(str(x) for x in s)
        print(line)
        log.append(line)

    p = pd.read_csv(ROOT / "analysis/test_a/district_annual.csv")
    p["ta_n"] = p.ta.map(norm)
    births = load_births()
    miss = sorted(set(p.ta_n) - set(births.ta_n))
    pr("Test A districts without business data:", miss)

    rows = []
    for ind, short in IND.items():
        d = p.merge(births[births.Industry == ind], on=["ta_n", "year"], how="inner")
        d = d[d.year.between(2010, 2025)].copy()
        d["ln_births"] = np.log(d.birth_units.where(d.birth_units > 0))
        d["births_per_1000"] = 1000 * d.birth_units / d.pop_lag
        d["ln_birth_emp"] = np.log1p(d.birth_emp)
        specs = [
            ("RF log births ~ predicted arrivals (2010-25)", d, "ln_births", ["z_pred_pc"], None, None, None),
            ("RF births per 1000 ~ predicted arrivals (2010-25)", d, "births_per_1000", ["z_pred_pc"], None, None, None),
            ("2SLS log births ~ arrivals (2015-24)", d[d.year.between(2015, 2024)], "ln_births", [],
             ["nonnz_arr_scaled_pc"], ["z_pred_pc"], None),
            ("OLS log births ~ arrivals (2015-24)", d[d.year.between(2015, 2024)], "ln_births",
             ["nonnz_arr_scaled_pc"], None, None, None),
            ("RF log births ~ predicted arrivals, pop-weighted", d, "ln_births", ["z_pred_pc"], None, None, "pop_lag"),
            ("RF log births ~ predicted arrivals, excl. Auckland & Queenstown",
             d[~d.ta_n.isin(["auckland", "queenstown-lakes"])], "ln_births", ["z_pred_pc"], None, None, None),
            ("RF log employees in new units ~ predicted arrivals", d, "ln_birth_emp", ["z_pred_pc"], None, None, None),
        ]
        if short != "all":
            specs = [specs[0], specs[2]]
        for lab, dd, y, x, en, z, wt in specs:
            r = reg(dd, y, x, endog=en, z=z, weight=wt, label=lab)
            r["industry"] = short
            rows.append(r)
        if short == "all":
            # benchmark: same model with all net migration (incl. NZ citizens) and natural growth via pop growth
            d["dlog_pop"] = np.log(d["pop"] / d.pop_lag) * 100
            r = reg(d, "ln_births", ["dlog_pop"], label="OLS log births ~ population growth (%), benchmark")
            r["industry"] = short
            rows.append(r)
            r = reg(d[d.year.between(2015, 2024)], "ln_births", ["nonnz_arr_scaled_pc", "nz_arr_scaled_pc"],
                    label="OLS log births ~ non-NZ and NZ-citizen arrivals (2015-24)")
            r["industry"] = short
            rows.append(r)
            # border-shock long differences: 2019->2022 and 2022->2025
            expo = d[d.year.between(2015, 2019)].groupby("ta_n").z_pred_pc.mean().rename("expo")
            ld = []
            for a, bb in [(2019, 2022), (2022, 2025)]:
                x = d.set_index(["ta_n", "year"]).ln_births.unstack()
                ch = (x[bb] - x[a]).rename("dln").to_frame().join(expo)
                ch["pop19"] = d[d.year == 2019].set_index("ta_n").pop_lag
                ch = ch.dropna()
                c = np.polyfit(ch.expo, ch.dln, 1)
                X = np.column_stack([np.ones(len(ch)), ch.expo])
                u = ch.dln - X @ c[::-1]
                V = np.linalg.inv(X.T @ X) @ (X.T * u.values ** 2) @ X @ np.linalg.inv(X.T @ X) * len(ch) / (len(ch) - 2)
                ld.append(dict(period=f"{a}-{bb}", slope=c[0], se=np.sqrt(V[1, 1]), n=len(ch)))
                ch.to_csv(OUT / f"long_diff_{a}_{bb}.csv")
            pd.DataFrame(ld).to_csv(OUT / "long_differences.csv", index=False)
            pr("\n== Border shock long differences: change in log births vs 2015-19 predicted arrivals per 100")
            pr(pd.DataFrame(ld).round(3).to_string(index=False))
            nat = births[(births.Industry == ind)].groupby("year")[["birth_units", "death_units"]].sum()
            nat.to_csv(OUT / "national_births.csv")
    R = pd.concat(rows)
    R.to_csv(OUT / "estimates.csv", index=False)
    pr("\n== Estimates (log points per extra arrival per 100 residents; benchmark ~0.01 if births scale with population)")
    pr(R[["industry", "model", "term", "coef", "se", "n", "n_ta", "first_stage_F"]].round(4).to_string(index=False))
    (OUT / "run_log.txt").write_text("\n".join(log), encoding="utf-8")


if __name__ == "__main__":
    main()
