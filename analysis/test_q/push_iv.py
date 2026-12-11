"""Test Q, part 1: an origin-country 'push' instrument for net migration, independent of Australia.

Test D instruments NZ net migration with Australian unemployment. The review's concern is that
Australia's cycle reaches NZ through trade, tourism, investment and confidence as well as migration.
This script builds a second instrument from conditions in the *other* countries migrants come from:

  push_t = sum_c  s_c  x  unemployment_c,t        (and the same with GDP-per-person growth)

  s_c = country c's share of non-NZ-citizen migrant arrivals in 2002-06 (by country of last residence),
        Australia excluded, so the instrument carries no Australian variation.
  unemployment_c,t, growth_c,t = World Bank WDI (modelled ILO unemployment; real GDP per person growth),
        annual, linearly interpolated to quarters (mid-year = Q2/Q3), then lagged.

Same local-projection IV as Test D (cumulative net migration over h quarters as the endogenous
regressor, Newey-West HAC errors, Anderson-Rubin sets), at h = 4, 8, 12, with Australian unemployment
added as a control in the 'independent' specification so only non-Australian variation is used.
Outcomes reported together: GDP, GDP per working-age person, hours per person, GDP per hour,
real hourly earnings, residential investment per person, real house prices.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "analysis/test_d"))
import models as M  # noqa: E402

OUT = HERE / "results"
OUT.mkdir(exist_ok=True)
LOG = []


def pr(*s):
    line = " ".join(str(x) for x in s)
    print(line)
    LOG.append(line)


NAME_FIX = {
    "China, People's Republic of": "China", "Korea, Republic of": "Korea, Rep.",
    "United States of America": "United States", "Hong Kong (Special Administrative Region)": "Hong Kong SAR, China",
    "Russia": "Russian Federation", "Czech Republic (to Sep 2018), Czechia (from Oct 2018)": "Czechia",
    "Iran": "Iran, Islamic Rep.", "Samoa, American": "American Samoa", "Egypt": "Egypt, Arab Rep.",
    "Turkey": "Turkiye", "Slovakia": "Slovak Republic", "Syria": "Syrian Arab Republic",
    "Macau (Special Administrative Region)": "Macao SAR, China", "Venezuela": "Venezuela, RB", "Laos": "Lao PDR",
    "Swaziland (to Sep 2018), Eswatini (from Oct 2018)": "Eswatini", "Yemen": "Yemen, Rep.",
    "Kyrgyzstan": "Kyrgyz Republic", "Bahamas": "Bahamas, The", "Gambia": "Gambia, The", "Vietnam": "Viet Nam",
    "Somalia": "Somalia, Fed. Rep.", "Nauru": "Naoero",
}

TRADE = ["China", "United States", "Japan", "Korea, Rep.", "United Kingdom"]  # top export markets after Australia

OUTCOMES = {
    "log_gdp": "GDP (total)",
    "log_gdp_pc": "GDP per working-age person",
    "log_hours_pc": "Hours per working-age person",
    "log_gdp_per_hour": "GDP per hour worked",
    "log_real_hourly_earnings": "Real hourly earnings",
    "log_gfcf_res_pc": "Residential investment per person",
    "log_house_price_index_real": "Real house prices",
}


def wdi(ind):
    rows = json.load(open(ROOT / f"raw/worldbank_wdi/wdi_{ind}.json", encoding="utf-8"))[1]
    d = pd.DataFrame([(r["country"]["value"], int(r["date"]), r["value"]) for r in rows], columns=["country", "year", "v"])
    return d.pivot(index="year", columns="country", values="v").sort_index()


def build_push():
    a = pd.read_csv(ROOT / "processed/arrivals_by_country_citizenship_visa_monthly.csv")
    a = a[(a.citizenship == "non-NZ")]
    a["year"] = a.year_month.str[:4].astype(int)
    base = a[a.year.between(2002, 2006)].groupby("country_last_residence").estimate.sum()
    base.index = [NAME_FIX.get(c, c) for c in base.index]
    base = base.groupby(level=0).sum()
    base = base.drop(["Australia", "Not Stated"], errors="ignore")
    out = {}
    jobs = [("SL.UEM.TOTL.ZS", "push_unemp", base), ("NY.GDP.PCAP.KD.ZG", "push_growth", base),
            # same, leaving out NZ's other big export markets, whose growth reaches NZ through trade
            ("SL.UEM.TOTL.ZS", "push_unemp_xtrade", base.drop(TRADE, errors="ignore")),
            ("NY.GDP.PCAP.KD.ZG", "push_growth_xtrade", base.drop(TRADE, errors="ignore"))]
    for ind, lab, base in jobs:
        W = wdi(ind)
        cs = [c for c in base.index if c in W.columns]
        s = base[cs] / base[cs].sum()
        cover = base[cs].sum() / base.sum()
        # share-weighted mean over countries with data that year (re-normalised)
        X = W[cs]
        num = (X.fillna(0) * s).sum(axis=1)
        den = (X.notna() * s).sum(axis=1)
        out[lab] = (num / den).where(den > 0.8)
        top = s.sort_values(ascending=False).head(8).round(3).to_dict()
        pr(f"{lab}: {len(cs)} countries matched, {cover:.0%} of 2002-06 non-Australian arrivals with a stated country; top shares {top}")
    P = pd.DataFrame(out)
    P = P.loc[1995:2025]
    # to quarters: annual value placed at mid-year (Q2 end / Q3 start) and interpolated linearly
    idx = pd.period_range("1995Q1", "2026Q4", freq="Q")
    Q = pd.DataFrame(index=idx, columns=P.columns, dtype=float)
    for y, r in P.iterrows():
        Q.loc[pd.Period(f"{y}Q3", "Q")] = r.values
    Q = Q.astype(float).interpolate(limit_area="inside")
    Q.index = Q.index.astype(str)
    Q.to_csv(OUT / "push_index_quarterly.csv", index_label="quarter")
    P.to_csv(OUT / "push_index_annual.csv", index_label="year")
    return Q


def lp(q, outcome, h, inst=("push_unemp",), lag_inst=4, start="2002Q1", end="2026Q2", au_control=False, n_lags=4,
       exports=False):
    d = q.copy()
    d["Y"] = (d[outcome].shift(-h) - d[outcome].shift(1)) * 100
    d["X"] = sum(d.net_mig_rate.shift(-j) for j in range(h + 1))
    Zc = []
    for z in inst:
        src = "au_unemployment_rate" if z == "au_unemp" else z
        lg = 1 if z == "au_unemp" else lag_inst
        d[f"Z_{z}"] = d[src].shift(lg)
        Zc.append(f"Z_{z}")
    Wc = ["t"]
    for l in range(1, n_lags + 1):
        for v in ["au_gdp_growth_q", "us_gdp_growth_q"]:
            d[f"{v}_l{l}"] = d[v].shift(l)
            Wc.append(f"{v}_l{l}")
        d[f"dy_l{l}"] = d[outcome].diff().shift(l) * 100
        d[f"x_l{l}"] = d.net_mig_rate.shift(l)
        Wc += [f"dy_l{l}", f"x_l{l}"]
    d["au_g_win"] = (d.log_au_real_gdp.shift(-h) - d.log_au_real_gdp.shift(1)) * 100
    d["us_g_win"] = (d.log_us_real_gdp.shift(-h) - d.log_us_real_gdp.shift(1)) * 100
    d["covid_win"] = d.covid.rolling(h + 2, min_periods=1).max().shift(-h)
    Wc += ["au_g_win", "us_g_win", "covid_win"]
    if au_control:
        d["au_u_l1"] = d.au_unemployment_rate.shift(1)
        d["au_u_win"] = d.au_unemployment_rate.shift(-h) - d.au_unemployment_rate.shift(1)
        Wc += ["au_u_l1", "au_u_win"]
    if exports:   # a 'bad control' (exports also respond to migration); shows how much runs through trade
        d["exp_win"] = (d.log_goods_exports.shift(-h) - d.log_goods_exports.shift(1)) * 100
        Wc += ["exp_win"]
    d = d.loc[start:end, ["Y", "X"] + Zc + Wc].dropna()
    W = np.column_stack([np.ones(len(d)), d[Wc].to_numpy(float)])
    W = W[:, [0] + [i for i in range(1, W.shape[1]) if np.std(W[:, i]) > 0]]
    r = M.iv(d.Y.to_numpy(float), d.X.to_numpy(float), d[Zc].to_numpy(float), W, L=h + 4)
    r["first_q"], r["last_q"] = d.index[0], d.index[-1]
    return r


SPECS = {
    "Push (origin unemployment), lag 4": dict(inst=("push_unemp",)),
    "Push (origin unemployment), lag 4, Australian unemployment controlled": dict(inst=("push_unemp",), au_control=True),
    "Push (origin unemployment), lag 8": dict(inst=("push_unemp",), lag_inst=8),
    "Push (origin GDP growth), lag 4": dict(inst=("push_growth",)),
    "Push (origin GDP growth), lag 4, Australian unemployment controlled": dict(inst=("push_growth",), au_control=True),
    "Push (origin GDP growth) excl. top export markets, lag 4, Australian unemployment controlled":
        dict(inst=("push_growth_xtrade",), au_control=True),
    "Push (origin unemployment) excl. top export markets, lag 8": dict(inst=("push_unemp_xtrade",), lag_inst=8),
    "Push (origin GDP growth), lag 4, Australian unemployment and NZ exports controlled":
        dict(inst=("push_growth",), au_control=True, exports=True),
    "Push + Australian unemployment (both instruments)": dict(inst=("push_unemp", "au_unemp")),
    "Test D baseline (Australian unemployment only)": dict(inst=("au_unemp",)),
}


def main():
    Q = build_push()
    q = M.q.copy()
    q = q.join(Q, how="left")
    pr("\ncorr(push_unemp, Australian unemployment), 2002-26:",
       round(q.loc["2002Q1":"2026Q2", ["push_unemp", "au_unemployment_rate"]].corr().iloc[0, 1], 2))
    rows = []
    for spec, kw in SPECS.items():
        for y, lab in OUTCOMES.items():
            for h in (4, 8, 12):
                try:
                    r = lp(q, y, h, **kw)
                except Exception as e:  # noqa: BLE001
                    pr("fail", spec, y, h, e)
                    continue
                rows.append(dict(spec=spec, outcome=y, label=lab, h=h, b=r["b"], se=r["se"], F=r["F"],
                                 ar_lo=r["ar_lo"], ar_hi=r["ar_hi"], ar_bounded=r["ar_bounded"], n=r["n"],
                                 ols_b=r["ols_b"], fs_b=r["fs_b"], fs_se=r["fs_se"], sample=f"{r['first_q']}-{r['last_q']}"))
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "push_iv_estimates.csv", index=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_rows", 500)
    show = res[res.h == 8][["spec", "label", "b", "se", "F", "ar_lo", "ar_hi", "ar_bounded", "n"]]
    pr("\nh = 8 quarters (effect of net migration adding 1% of population, % change in outcome):\n" + show.round(2).to_string(index=False))
    (OUT / "push_iv_log.txt").write_text("\n".join(LOG), encoding="utf-8")


if __name__ == "__main__":
    main()
