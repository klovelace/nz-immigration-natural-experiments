"""Test D: build the quarterly (1986-2026) and annual (1979-2025) panels.

Quarterly: NZ real GDP, hours, employment, working-age population (HLFS 15+), real investment (GFCF:
total, residential, non-residential), goods-export volume, Australian and US real GDP, Australian
and NZ unemployment, interest rates.
Annual: permanent & long-term (PLT) migration of NZ citizens to/from Australia (1979-2017), total
PLT net migration by citizenship (YE June 1979-2015), plus 2001+ 12/16-month-rule flows.
"""
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "raw"
OUT = Path(__file__).resolve().parent / "data"
OUT.mkdir(exist_ok=True)


def q_end(period):
    """Stats NZ 'YYYY.MM' period -> quarter-end Period."""
    s = f"{period:.2f}"
    y, m = int(s[:4]), int(s[5:7])
    return pd.Period(year=y, month=m, freq="M").asfreq("Q")


def statsnz_series(df, codes):
    x = df[df.Series_reference.isin(codes)].copy()
    x["q"] = x.Period.map(q_end)
    return x.pivot_table(index="q", columns="Series_reference", values="Data_value", aggfunc="first")


def fred_quarterly(code, how="mean"):
    d = pd.read_csv(RAW / f"fred/{code}.csv")
    d.columns = ["date", "v"]
    d["v"] = pd.to_numeric(d.v, errors="coerce")
    d["q"] = pd.to_datetime(d.date).dt.to_period("Q")
    return d.groupby("q").v.agg(how)


def main():
    # ---- existing quarterly economy panel (1986+)
    eq = pd.read_csv(ROOT / "processed/economy_quarterly.csv")
    eq["q"] = pd.PeriodIndex(pd.to_datetime(eq.iloc[:, 0]), freq="Q")
    eq = eq.set_index("q")
    keep = ["real_gdp_m", "nominal_gdp_m", "employed_000", "working_age_pop_000", "unemployment_rate",
            "employment_rate", "participation_rate", "au_unemployment_rate", "nz_interest_3m", "au_interest_3m",
            "house_price_index_real", "real_hourly_earnings", "cpi", "nzd_per_aud", "dwellings_consented"]
    p = eq[keep].copy()

    # ---- GDP expenditure components (real, SA)
    g = pd.read_csv(RAW / "statsnz_economy/gross-domestic-product-june-2026-quarter.csv", low_memory=False)
    codes = {"SNEQ.SG02RSC01P51T4": "gfcf", "SNEQ.SG02RSC11P51AN1110": "gfcf_residential",
             "SNEQ.SG02RSC11P51AN1199": "gfcf_nonresidential", "SNEQ.SG02RSC01P51T1": "gfcf_private"}
    gx = statsnz_series(g, list(codes)).rename(columns=codes)
    exp_codes = sorted(c for c in g.Series_reference.unique() if c.startswith("SNEQ.SG02RSC17P61"))
    ex = statsnz_series(g, exp_codes)
    gx["goods_exports"] = ex.sum(axis=1, min_count=len(exp_codes))  # approx volume (sum of chain-volume parts)
    p = p.join(gx, how="left")

    # ---- HLFS total actual weekly hours (SA, 000s)
    z = zipfile.ZipFile(RAW / "statsnz_economy/labour-market-statistics-september-2026-quarter.zip")
    lm = pd.read_csv(z.open("labour-market-statistics-september-2026/lms-sep26qtr-tables.csv"), low_memory=False)
    hrs = statsnz_series(lm, ["HLFQ.SHC"]).rename(columns={"HLFQ.SHC": "hours_000"})
    p = p.join(hrs, how="left")

    # ---- Australia / US
    p = p.join(fred_quarterly("NGDPRSAXDCAUQ").rename("au_real_gdp"), how="left")
    p = p.join(fred_quarterly("GDPC1").rename("us_real_gdp"), how="left")
    p = p.join(fred_quarterly("LRUNTTTTAUQ156S").rename("au_unemp_oecd_q"), how="left")

    # ---- quarterly net migration, 12/16-month rule (2001+), from monthly flows
    fm = pd.read_csv(ROOT / "processed/flows_monthly.csv")
    fm["q"] = pd.PeriodIndex(pd.to_datetime(fm.date), freq="Q")
    nm = fm.groupby("q").agg(net_mig=("net", "sum"), arrivals=("arrivals", "sum"), departures=("departures", "sum"),
                             months=("net", "size"))
    p = p.join(nm[nm.months == 3].drop(columns="months"), how="left")
    p["net_mig_rate"] = p.net_mig / (p.working_age_pop_000 * 1000) * 100  # % of working-age pop per quarter

    # ---- derived
    p["log_pop"] = np.log(p.working_age_pop_000)
    p["log_gdp"] = np.log(p.real_gdp_m)
    p["log_gdp_pc"] = p.log_gdp - p.log_pop
    p["log_gdp_per_hour"] = p.log_gdp - np.log(p.hours_000)
    p["log_hours_pc"] = np.log(p.hours_000) - p.log_pop
    p["log_emp_pc"] = np.log(p.employed_000) - p.log_pop
    for c in ["gfcf", "gfcf_residential", "gfcf_nonresidential", "gfcf_private", "goods_exports",
              "au_real_gdp", "us_real_gdp", "real_hourly_earnings", "house_price_index_real"]:
        p[f"log_{c}"] = np.log(p[c])
    p["log_gfcf_pc"] = p.log_gfcf - p.log_pop
    p["log_gfcf_res_pc"] = p.log_gfcf_residential - p.log_pop
    p["log_gfcf_nonres_pc"] = p.log_gfcf_nonresidential - p.log_pop
    p["pop_growth_q"] = p.log_pop.diff() * 100
    p["pop_growth_yoy"] = p.log_pop.diff(4) * 100
    p["au_gdp_growth_q"] = p.log_au_real_gdp.diff() * 100
    p["us_gdp_growth_q"] = p.log_us_real_gdp.diff() * 100
    p["covid"] = ((p.index >= pd.Period("2020Q2")) & (p.index <= pd.Period("2022Q2"))).astype(int)
    p["post2001"] = (p.index >= pd.Period("2001Q2")).astype(int)  # Feb 2001 change to NZers' access in Australia
    p["post2023"] = (p.index >= pd.Period("2023Q3")).astype(int)  # July 2023 direct citizenship pathway
    p = p.loc["1986Q1":]
    p.index = p.index.astype(str)
    p.index.name = "quarter"
    p.to_csv(OUT / "quarterly_panel.csv")

    # ---- annual migration: PLT NZ citizens with Australia (calendar years 1979-2017)
    d = pd.read_csv(RAW / "figurenz_longrun/plt_departures_by_destination.csv", low_memory=False)
    au = d[(d["Country of residence"] == "Australia") & (d.Citizenship == "New Zealand")]
    au = au.pivot_table(index="Year", columns="Measure", values="Value").add_prefix("nzc_aus_plt_").rename(columns=str.lower)
    allc = d[(d["Country of residence Code"] == "Total all countries") & (d.Citizenship == "All countries")]
    allc = allc.pivot_table(index="Year", columns="Measure", values="Value").add_prefix("all_plt_").rename(columns=str.lower)
    nzc = d[(d["Country of residence Code"] == "Total all countries") & (d.Citizenship == "New Zealand")]
    nzc = nzc.pivot_table(index="Year", columns="Measure", values="Value").add_prefix("nzc_plt_").rename(columns=str.lower)
    a = au.join(allc, how="outer").join(nzc, how="outer")
    # 2001+ outcomes-based flows (12/16-month rule), calendar years
    fa = pd.read_csv(ROOT / "processed/flows_annual.csv").set_index("year")
    fa = fa[fa.complete_year == 1] if "complete_year" in fa else fa
    a = a.join(fa[["net", "net_nz_citizen", "net_non_nz_citizen"]].add_prefix("itm16_"), how="outer")
    # annual means of quarterly macro
    qa = pd.read_csv(OUT / "quarterly_panel.csv")
    qa["year"] = qa.quarter.str[:4].astype(int)
    full = lambda s: s.sum(min_count=4)
    ann = qa.groupby("year").agg(au_unemployment_rate=("au_unemployment_rate", "mean"),
                                 employed_000=("employed_000", "mean"),
                                 hours_000=("hours_000", "mean"),
                                 gfcf=("gfcf", full), gfcf_residential=("gfcf_residential", full),
                                 gfcf_nonresidential=("gfcf_nonresidential", full),
                                 house_price_index_real=("house_price_index_real", "mean"),
                                 real_hourly_earnings=("real_hourly_earnings", "mean"),
                                 unemployment_rate=("unemployment_rate", "mean"),
                                 working_age_pop_000=("working_age_pop_000", "mean"),
                                 real_gdp_m=("real_gdp_m", lambda s: s.sum(min_count=4)),
                                 au_real_gdp=("au_real_gdp", lambda s: s.sum(min_count=4)),
                                 us_real_gdp=("us_real_gdp", lambda s: s.sum(min_count=4)))
    a = a.join(ann.drop(columns="au_unemployment_rate"), how="outer")
    um = pd.read_csv(RAW / "fred/LRUNTTTTAUM156S.csv")
    um.columns = ["date", "v"]
    um["year"] = pd.to_datetime(um.date).dt.year
    um = um.groupby("year").v.agg(["mean", "size"])
    a = a.join(um.loc[um["size"] == 12, "mean"].rename("au_unemployment_rate"), how="left")
    for code, name in [("NYGDPPCAPKDNZL", "wb_gdppc_nz"), ("NYGDPPCAPKDAUS", "wb_gdppc_au")]:
        w = pd.read_csv(RAW / f"fred/{code}.csv")
        w.columns = ["date", "v"]
        a = a.join(pd.Series(w.v.values, index=pd.to_datetime(w.date).dt.year, name=name), how="left")
    # spliced net migration: PLT (calendar years) to 2000, 12/16-month rule from 2001
    a["net_mig"] = np.where(a.index <= 2000, a.all_plt_net, a.itm16_net)
    a["net_mig_nzc"] = np.where(a.index <= 2000, a.nzc_plt_net, a.itm16_net_nz_citizen)
    # working-age population; 1979-85 backcast at 1.2%/yr (HLFS starts 1986)
    wp = a.working_age_pop_000.copy()
    f0 = wp.first_valid_index()
    for y in a.index[a.index < f0]:
        wp.loc[y] = wp.loc[f0] * (1.012 ** (y - f0))
    a["wap_000"] = wp
    a["net_mig_rate"] = a.net_mig / (a.wap_000 * 1000) * 100
    a["net_mig_nzc_rate"] = a.net_mig_nzc / (a.wap_000 * 1000) * 100
    a.index.name = "year"
    a.to_csv(OUT / "annual_panel.csv")

    print("quarterly:", p.shape, p.index[0], p.index[-1])
    print(p[["real_gdp_m", "working_age_pop_000", "hours_000", "gfcf", "goods_exports", "au_real_gdp",
             "us_real_gdp", "au_unemployment_rate"]].notna().groupby(p.index.str[:4]).sum().iloc[[0, 1, 4, 10, 30, -2, -1]])
    print("annual:", a.shape)
    print(a[["nzc_aus_plt_net", "all_plt_net", "nzc_plt_net", "itm16_net", "au_unemployment_rate"]].dropna(how="all").iloc[::6])


if __name__ == "__main__":
    main()
