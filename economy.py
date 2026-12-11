"""Economic covariates for the NZ immigration study.

Reads Stats NZ release files (raw/statsnz_economy) and FRED series (raw/fred),
keeps the national headline series, derives growth rates and trans-Tasman gaps,
and returns quarterly, monthly and annual tables. Used by build_tables.py.

Timing convention: every quarterly value is stamped at the quarter's last month
(Mar, Jun, Sep, Dec). In the monthly table, quarterly series are repeated across
the three months of their quarter (step function); columns from quarterly sources
carry the suffix `_q` there so this is never mistaken for monthly data.
"""
from __future__ import annotations

import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ECON = HERE / "raw" / "statsnz_economy"
FRED = HERE / "raw" / "fred"

LMS = ("labour-market-statistics-september-2026-quarter.zip", "labour-market-statistics-september-2026/")

# (file in zip or None, member/file name) -> {series code: column name}
STATSNZ_QUARTERLY = {
    (LMS[0], LMS[1] + "lms-sep26qtr-tables.csv"): {
        "HLFQ.S1F3S": "unemployment_rate",          # %, SA, 15+
        "HLFQ.S1H3S": "employment_rate",            # %, SA
        "HLFQ.S1E3S": "participation_rate",         # %, SA
        "HLFQ.S1A3S": "employed_000",               # thousands, SA
        "HLFQ.S1D3S": "working_age_pop_000",        # thousands, SA
    },
    (LMS[0], LMS[1] + "lci-sep26qtr-csv.csv"): {
        "LCIQ.SG53Z9": "lci_wage_index",            # all sectors, salary & wage rates (Jun 2009 = 1000)
    },
    (LMS[0], LMS[1] + "qes-sep26qtr-csv.csv"): {
        "QEMQ.SAAZ9A": "avg_hourly_earnings",       # $, ordinary time, all industries, both sexes
    },
    (None, "gross-domestic-product-june-2026-quarter.csv"): {
        "SNEQ.SG01RSC00B01": "real_gdp_m",          # $m, chain volume, SA, production measure
        "SNEQ.SG02NSC00B15": "nominal_gdp_m",       # $m, nominal, SA, expenditure measure
    },
    (None, "consumers-price-index-september-2026-quarter-index-numbers.csv"): {
        "CPIQ.SE9A": "cpi",                         # all groups (Jun 2017 qtr = 1000)
    },
}
STATSNZ_MONTHLY = {
    ("employment-indicators-october-2026.zip", "employment-indicators-october-2026-csv-tables.csv"): {
        "MEIM.S1ZS": "filled_jobs",                 # SA, all industries
        "MEIM.S2ZS": "earnings_cash_m",             # $m, SA, all industries
    },
    ("building-consents-issued-october-2026.zip", "Building consents by region (Monthly).csv"): {
        "BLDM.SFTZ1100A1A": "dwellings_consented",  # new dwelling units, actual
        "BLDM.SFTZ1100A1S": "dwellings_consented_sa",
    },
}
STATSNZ_ANNUAL_DEC = {
    (None, "gross-domestic-product-june-2026-quarter.csv"): {
        "SNEA.SG09RAC00B01NZD": "real_gdp_per_capita",  # $ chain volume, December years
    },
}
FRED_SERIES = {
    # code: (name, frequency)
    "QNZN628BIS": ("house_price_index", "Q"),            # BIS nominal residential property prices, 2010=100
    "QNZR628BIS": ("house_price_index_real", "Q"),
    "LRUNTTTTNZQ156S": ("oecd_nz_unemployment_rate", "Q"),  # used only to cross-check HLFS
    "NZLCPIALLQINMEI": ("oecd_nz_cpi", "Q"),               # used only to cross-check CPI
    "LRUNTTTTAUM156S": ("au_unemployment_rate", "M"),
    "CCUSMA02NZM618N": ("nzd_per_usd", "M"),
    "CCUSMA02AUM618N": ("aud_per_usd", "M"),
    "IR3TIB01NZM156N": ("nz_interest_3m", "M"),
    "IR3TIB01AUM156N": ("au_interest_3m", "M"),
    "NYGDPPCAPKDNZL": ("nz_gdp_per_capita_usd", "A"),     # World Bank, constant 2015 US$
    "NYGDPPCAPKDAUS": ("au_gdp_per_capita_usd", "A"),
}


def _open(zipname, member):
    return zipfile.ZipFile(ECON / zipname).open(member) if zipname else open(ECON / member, "rb")


def read_infoshare(spec: dict) -> pd.DataFrame:
    """Stream Stats NZ Infoshare-format CSVs and keep only the requested series (long format)."""
    out = []
    for (zipname, member), codes in spec.items():
        with _open(zipname, member) as f:
            for ch in pd.read_csv(f, chunksize=500_000, dtype=str, encoding="utf-8",
                                  usecols=lambda c: c.lstrip("﻿") in ("Series_reference", "Period", "Data_value")):
                ch.columns = [c.lstrip("﻿") for c in ch.columns]
                ch = ch[ch.Series_reference.isin(codes)]
                if len(ch):
                    out.append(ch.assign(name=ch.Series_reference.map(codes)))
    df = pd.concat(out, ignore_index=True)
    missing = {n for spec_codes in spec.values() for n in spec_codes.values()} - set(df.name)
    if missing:
        raise ValueError(f"series not found: {missing}")
    df["value"] = pd.to_numeric(df.Data_value, errors="coerce")
    yr = df.Period.str.split(".").str[0].astype(int)
    mo = df.Period.str.split(".").str[1].str.ljust(2, "0").astype(int)  # "2026.1" would be October
    df["year_month"] = yr.astype(str) + "-" + mo.astype(str).str.zfill(2)
    dup = df.duplicated(["name", "year_month"]).sum()
    if dup:
        raise ValueError(f"{dup} duplicate series-period rows")
    return df.pivot(index="year_month", columns="name", values="value").sort_index()


def read_fred(freq: str) -> pd.DataFrame:
    cols = {}
    for code, (name, fq) in FRED_SERIES.items():
        if fq != freq:
            continue
        s = pd.read_csv(FRED / f"{code}.csv")
        d = pd.to_datetime(s.iloc[:, 0])
        if fq == "Q":  # FRED stamps quarters at their first month; move to last month
            d = d + pd.offsets.MonthBegin(2)
        key = d.dt.year.astype(str) if fq == "A" else d.dt.strftime("%Y-%m")
        cols[name] = pd.Series(pd.to_numeric(s.iloc[:, 1], errors="coerce").values, index=key)
    return pd.DataFrame(cols).sort_index()


def _yoy(s: pd.Series, lag: int) -> pd.Series:
    return (100 * (s / s.shift(lag) - 1)).round(2)


def build_quarterly() -> pd.DataFrame:
    q = read_infoshare(STATSNZ_QUARTERLY).join(read_fred("Q"), how="outer")
    q = q[q.index >= "1986-01"]
    q = q[pd.to_datetime(q.index + "-01").month.isin([3, 6, 9, 12])]
    # monthly sources averaged (rates, FX) or summed (counts) to quarters
    m = build_monthly_sources()
    per = pd.to_datetime(m.index + "-01").to_period("Q")
    m["qkey"] = per.asfreq("M", "end").strftime("%Y-%m")
    agg = {"filled_jobs": "mean", "earnings_cash_m": "sum", "dwellings_consented": "sum",
           "au_unemployment_rate": "mean", "nzd_per_usd": "mean", "aud_per_usd": "mean",
           "nz_interest_3m": "mean", "au_interest_3m": "mean"}
    mq = m.groupby("qkey").agg(agg)
    nmonths = m.groupby("qkey").size()
    mq[nmonths < 3] = np.nan  # incomplete quarters
    q = q.join(mq, how="left")
    q = derive(q, lag=4)
    q.index.name = "quarter_end"
    return q.reset_index()


_MONTHLY_CACHE: dict[str, pd.DataFrame] = {}


def build_monthly_sources() -> pd.DataFrame:
    if "m" not in _MONTHLY_CACHE:  # the consents file is ~235 MB; read it once per build
        m = read_infoshare(STATSNZ_MONTHLY).join(read_fred("M"), how="outer")
        _MONTHLY_CACHE["m"] = m[m.index >= "1986-01"]
    return _MONTHLY_CACHE["m"].copy()


def derive(df: pd.DataFrame, lag: int) -> pd.DataFrame:
    """Growth rates and gaps. lag = periods per year (4 quarterly, 12 monthly)."""
    d = df.copy()
    if "cpi" in d:
        d["cpi_inflation_yoy"] = _yoy(d.cpi, lag)
    if "real_gdp_m" in d:
        d["real_gdp_growth_yoy"] = _yoy(d.real_gdp_m, lag)
        d["real_gdp_per_working_age"] = (d.real_gdp_m * 1e6 / (d.working_age_pop_000 * 1e3)).round(0)
    if "lci_wage_index" in d:
        d["lci_wage_growth_yoy"] = _yoy(d.lci_wage_index, lag)
    if "avg_hourly_earnings" in d:
        d["avg_hourly_earnings_growth_yoy"] = _yoy(d.avg_hourly_earnings, lag)
        d["real_hourly_earnings"] = (d.avg_hourly_earnings / d.cpi * 1000).round(3)  # Jun 2017 $
        d["real_hourly_earnings_growth_yoy"] = _yoy(d.real_hourly_earnings, lag)
    if "house_price_index" in d:
        d["house_price_growth_yoy"] = _yoy(d.house_price_index, lag)
        d["real_house_price_growth_yoy"] = _yoy(d.house_price_index_real, lag)
    if "filled_jobs" in d:
        d["filled_jobs_growth_yoy"] = _yoy(d.filled_jobs, lag)
    if "au_unemployment_rate" in d and "unemployment_rate" in d:
        d["unemployment_gap_au_minus_nz"] = (d.au_unemployment_rate - d.unemployment_rate).round(2)
    if "nzd_per_usd" in d:
        d["nzd_per_aud"] = (d.nzd_per_usd / d.aud_per_usd).round(4)
        d["interest_gap_nz_minus_au"] = (d.nz_interest_3m - d.au_interest_3m).round(2)
    return d


def build_monthly(quarterly: pd.DataFrame) -> pd.DataFrame:
    m = build_monthly_sources()
    m = derive(m, lag=12)
    m["dwellings_consented_12m"] = m.dwellings_consented.rolling(12, min_periods=12).sum()
    # repeat quarterly-only series across their quarter's months, marked with _q
    qcols = ["unemployment_rate", "employment_rate", "participation_rate", "employed_000",
             "working_age_pop_000", "lci_wage_index", "avg_hourly_earnings", "real_gdp_m",
             "cpi", "house_price_index", "house_price_index_real", "cpi_inflation_yoy",
             "real_gdp_growth_yoy", "lci_wage_growth_yoy", "real_hourly_earnings_growth_yoy",
             "house_price_growth_yoy", "real_house_price_growth_yoy"]
    q = quarterly.set_index("quarter_end")[qcols]
    idx = pd.period_range(m.index.min(), max(m.index.max(), q.index.max()), freq="M")
    qkey = idx.asfreq("Q").asfreq("M", "end").strftime("%Y-%m")
    rep = q.reindex(qkey)
    rep.index = idx.strftime("%Y-%m")
    rep.columns = [c + "_q" for c in rep.columns]
    m = m.reindex(idx.strftime("%Y-%m")).join(rep)
    m["unemployment_gap_au_minus_nz"] = (m.au_unemployment_rate - m.unemployment_rate_q).round(2)
    m.index.name = "year_month"
    return m.reset_index()


def build_annual(quarterly: pd.DataFrame, monthly: pd.DataFrame) -> pd.DataFrame:
    q = quarterly.copy()
    q["year"] = q.quarter_end.str[:4].astype(int)
    rates = ["unemployment_rate", "employment_rate", "participation_rate", "au_unemployment_rate",
             "nz_interest_3m", "au_interest_3m", "nzd_per_aud", "unemployment_gap_au_minus_nz",
             "interest_gap_nz_minus_au"]
    levels = ["cpi", "lci_wage_index", "avg_hourly_earnings", "house_price_index", "house_price_index_real",
              "employed_000", "working_age_pop_000", "filled_jobs", "real_hourly_earnings"]
    flows = ["real_gdp_m", "nominal_gdp_m", "earnings_cash_m", "dwellings_consented"]
    g = q.groupby("year")
    a = pd.concat([g[rates + levels].mean(), g[flows].sum(min_count=4)], axis=1)
    a[g.size() < 4] = np.nan  # incomplete years: blank rather than partial averages
    for c in ["cpi", "lci_wage_index", "avg_hourly_earnings", "house_price_index", "house_price_index_real",
              "real_gdp_m", "real_hourly_earnings", "employed_000"]:
        a[c.replace("_index", "").replace("_m", "") + "_growth"] = _yoy(a[c], 1)
    dec = read_infoshare(STATSNZ_ANNUAL_DEC)
    dec.index = dec.index.str[:4].astype(int)
    a = a.join(dec)
    a["real_gdp_per_capita_growth"] = _yoy(a.real_gdp_per_capita, 1)
    wb = read_fred("A")
    wb.index = wb.index.astype(int)
    a = a.join(wb, how="outer")
    a["gdp_per_capita_ratio_au_to_nz"] = (a.au_gdp_per_capita_usd / a.nz_gdp_per_capita_usd).round(3)
    a.index.name = "year"
    return a[a.index >= 1986].reset_index()


def checks(quarterly: pd.DataFrame, log) -> list[str]:
    problems = []

    def check(name, ok, detail=""):
        log(f"  [{'ok' if ok else 'FAIL'}] {name}{(' - ' + detail) if detail else ''}")
        if not ok:
            problems.append(name)

    q = quarterly.set_index("quarter_end")
    both = q[["unemployment_rate", "oecd_nz_unemployment_rate"]].dropna()
    d = (both.unemployment_rate - both.oecd_nz_unemployment_rate).abs()
    check("HLFS unemployment matches OECD copy (FRED)", d.max() <= 0.15,
          f"{len(both)} quarters, max abs diff {d.max():.2f} pp")
    infl = pd.DataFrame({"statsnz": _yoy(q.cpi, 4), "oecd": _yoy(q.oecd_nz_cpi, 4)}).dropna()
    d = (infl.statsnz - infl.oecd).abs()
    check("CPI inflation matches OECD copy (FRED)", d.max() <= 0.3, f"{len(infl)} quarters, max abs diff {d.max():.2f} pp")
    core = ["unemployment_rate", "lci_wage_index", "avg_hourly_earnings", "real_gdp_m", "cpi", "house_price_index"]
    gaps = {c: int(q.loc[q[c].first_valid_index():q[c].last_valid_index(), c].isna().sum()) for c in core}
    check("no gaps inside quarterly core series", not any(gaps.values()), str({k: v for k, v in gaps.items() if v}))
    last = {c: q[c].last_valid_index() for c in core}
    log(f"  [note] latest quarter per series: {last}")
    return problems
