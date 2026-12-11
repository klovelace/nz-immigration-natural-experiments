"""Test D: does faster population growth through migration change NZ GDP per person?

Identification: trans-Tasman free movement. When Australia's labour market is slack, fewer New
Zealanders leave and more return, so NZ's population grows faster for reasons unrelated to NZ's own
economy. Australian unemployment, conditional on Australian and US output growth (the export-demand
channel) and a trend, instruments NZ net migration.

Estimators
  A. Annual mechanism, 1979-2017: NZ-citizen PLT net migration with Australia on AU unemployment.
  B. Annual IV, 1979/1988-2025, horizons k = 1..3 years:
       100*(y_{t+k-1} - y_{t-1}) = b_k * sum_{j<k} netmig_rate_{t+j} + controls
     netmig_rate = net migration / working-age population (%), instrumented by mean AU unemployment
     over the window. b on log GDP per person: 0 = per-person output unchanged (total GDP rises
     one-for-one), -1 = total GDP unchanged (pure dilution of a fixed pie).
  C. Quarterly local-projection IV, 2001-2026 (12/16-month-rule migration), horizons 0-12 quarters.
  D. First attempt with HLFS working-age population growth as the endogenous variable (kept for record).
HAC (Newey-West) standard errors; weak-instrument-robust Anderson-Rubin intervals.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
RES = HERE / "results"
RES.mkdir(exist_ok=True)


# ------------------------------------------------------------------ helpers
def hac_meat(X, u, L):
    g = X * u[:, None]
    S = g.T @ g
    for l in range(1, L + 1):
        G = g[l:].T @ g[:-l]
        S += (1 - l / (L + 1)) * (G + G.T)
    return S


def ols(y, X, L):
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    u = y - X @ b
    A = np.linalg.inv(X.T @ X)
    return b, A @ hac_meat(X, u, L) @ A


def iv(y, x, Z, W, L, ar_grid=np.linspace(-15, 15, 3001)):
    """Just/over-identified 2SLS, one endogenous regressor. Returns dict with IV, OLS, first stage,
    reduced form and a 95% Anderson-Rubin confidence set (as min/max of accepted grid points)."""
    ZW = np.column_stack([Z, W])
    k = Z.shape[1]
    b1, V1 = ols(x, ZW, L)
    F = float(b1[:k] @ np.linalg.solve(V1[:k, :k], b1[:k]) / k)
    xhat = ZW @ b1
    X2 = np.column_stack([xhat, W])
    b2, *_ = np.linalg.lstsq(X2, y, rcond=None)
    u2 = y - np.column_stack([x, W]) @ b2
    A = np.linalg.inv(X2.T @ X2)
    V2 = A @ hac_meat(X2, u2, L) @ A
    bo, Vo = ols(y, np.column_stack([x, W]), L)
    br, Vr = ols(y, ZW, L)
    # Anderson-Rubin: H0 b=b0 <=> Z coefficients zero in regression of (y - b0 x) on Z, W
    crit = stats.chi2.ppf(0.95, k)
    acc = []
    for b0 in ar_grid:
        g, Vg = ols(y - b0 * x, ZW, L)
        w = float(g[:k] @ np.linalg.solve(Vg[:k, :k], g[:k]))
        if w < crit:
            acc.append(b0)
    if acc:
        ar_lo, ar_hi = min(acc), max(acc)
        bounded = ar_lo > ar_grid[0] and ar_hi < ar_grid[-1]
    else:
        ar_lo = ar_hi = np.nan
        bounded = True
    return dict(b=b2[0], se=np.sqrt(V2[0, 0]), F=F, n=len(y), fs_b=b1[0], fs_se=np.sqrt(V1[0, 0]),
                ols_b=bo[0], ols_se=np.sqrt(Vo[0, 0]), rf_b=br[0], rf_se=np.sqrt(Vr[0, 0]),
                ar_lo=ar_lo, ar_hi=ar_hi, ar_bounded=bounded)


# ------------------------------------------------------------------ data
a = pd.read_csv(HERE / "data/annual_panel.csv", index_col="year")
a["log_wb_gdppc"] = np.log(a.wb_gdppc_nz)
a["log_gdp"] = np.log(a.real_gdp_m)
a["log_gdp_pwap"] = a.log_gdp - np.log(a.wap_000)
a["log_gdp_per_hour"] = a.log_gdp - np.log(a.hours_000)
a["log_hours_pwap"] = np.log(a.hours_000) - np.log(a.wap_000)
a["log_emp_pwap"] = np.log(a.employed_000) - np.log(a.wap_000)
a["log_gfcf_pwap"] = np.log(a.gfcf) - np.log(a.wap_000)
a["log_gfcf_res_pwap"] = np.log(a.gfcf_residential) - np.log(a.wap_000)
a["log_gfcf_nonres_pwap"] = np.log(a.gfcf_nonresidential) - np.log(a.wap_000)
a["log_house_real"] = np.log(a.house_price_index_real)
a["log_real_wage"] = np.log(a.real_hourly_earnings)
a["log_au_gdp"] = np.log(a.au_real_gdp)
a["log_us_gdp"] = np.log(a.us_real_gdp)
a["log_wb_gdppc_au"] = np.log(a.wb_gdppc_au)
# AU/US annual GDP from FRED quarterly sums start 1986 in the panel; extend AU with World Bank per-capita growth
a["au_growth"] = a.log_au_gdp.diff() * 100
a["au_growth"] = a.au_growth.fillna(a.log_wb_gdppc_au.diff() * 100 + 1.5)
us = pd.read_csv(HERE.parents[1] / "raw/fred/GDPC1.csv")
us.columns = ["date", "v"]
us["year"] = pd.to_datetime(us.date).dt.year
usa = us.groupby("year").v.agg(["sum", "size"])
a["us_growth"] = np.log(usa.loc[usa["size"] == 4, "sum"]).diff().reindex(a.index) * 100

ANNUAL_OUT = {
    "log_wb_gdppc": ("GDP per person (World Bank, total population)", 1979),
    "log_gdp_pwap": ("GDP per working-age person", 1988),
    "log_gdp": ("GDP (total)", 1988),
    "log_gdp_per_hour": ("GDP per hour worked", 1988),
    "log_hours_pwap": ("Hours per working-age person", 1987),
    "log_emp_pwap": ("Employment per working-age person", 1987),
    "log_gfcf_pwap": ("Investment per working-age person", 1988),
    "log_gfcf_res_pwap": ("Residential investment per working-age person", 1988),
    "log_gfcf_nonres_pwap": ("Non-residential investment per working-age person", 1988),
    "log_real_wage": ("Real hourly earnings", 1990),
    "log_house_real": ("Real house prices", 1987),
}


def annual_iv(outcome, k, x="net_mig_rate", start=None, end=2025, trend=True, ylag=True, drop=()):
    d = a.copy()
    s0 = start or ANNUAL_OUT[outcome][1]
    d["Y"] = (d[outcome].shift(-(k - 1)) - d[outcome].shift(1)) * 100
    d["X"] = sum(d[x].shift(-j) for j in range(k))
    d["Z"] = sum(d.au_unemployment_rate.shift(-j) for j in range(k)) / k
    d["au_w"] = sum(d.au_growth.shift(-j) for j in range(k))
    d["us_w"] = sum(d.us_growth.shift(-j) for j in range(k))
    d["trend"] = d.index - 2000
    d["ylag"] = d[outcome].diff().shift(1) * 100
    d["covid"] = np.clip(sum((d.index + j).isin([2020, 2021, 2022]).astype(int) for j in range(k)), 0, 1)
    Wc = ["au_w", "us_w", "covid"] + (["trend"] if trend else []) + (["ylag"] if ylag else [])
    d = d.loc[s0:end - (k - 1)]
    d = d.drop(index=[y for y in drop if y in d.index])
    d = d[["Y", "X", "Z"] + Wc].dropna()
    W = np.column_stack([np.ones(len(d)), d[Wc].to_numpy(float)])
    W = W[:, [0] + [i for i in range(1, W.shape[1]) if np.std(W[:, i]) > 0]]
    r = iv(d.Y.to_numpy(float), d.X.to_numpy(float), d[["Z"]].to_numpy(float), W, L=k + 1)
    r.update(start=int(d.index.min()), end=int(d.index.max()))
    return r


# ------------------------------------------------------------------ quarterly 2001+
q = pd.read_csv(HERE / "data/quarterly_panel.csv", index_col="quarter")
q["t"] = np.arange(len(q))
Q_OUT = {"log_gdp_pc": "GDP per working-age person", "log_gdp": "GDP (total)",
         "log_gdp_per_hour": "GDP per hour worked", "log_hours_pc": "Hours per person",
         "log_gfcf_pc": "Investment per person", "log_gfcf_res_pc": "Residential investment per person",
         "log_gfcf_nonres_pc": "Non-residential investment per person",
         "log_real_hourly_earnings": "Real hourly earnings", "log_house_price_index_real": "Real house prices"}


def lp_iv_q(outcome, h, x="net_mig_rate", start="2002Q1", end="2026Q2", lag_inst=1, xpop=False):
    d = q.copy()
    d["Y"] = (d[outcome].shift(-h) - d[outcome].shift(1)) * 100
    if xpop:
        d["X"] = (d.log_pop.shift(-h) - d.log_pop.shift(1)) * 100
    else:
        d["X"] = sum(d[x].shift(-j) for j in range(h + 1))
    d["Z"] = d.au_unemployment_rate.shift(lag_inst)
    Wc = ["t"]
    for l in range(1, 5):
        for v in ["au_gdp_growth_q", "us_gdp_growth_q"]:
            d[f"{v}_l{l}"] = d[v].shift(l)
            Wc.append(f"{v}_l{l}")
        d[f"dy_l{l}"] = d[outcome].diff().shift(l) * 100
        Wc.append(f"dy_l{l}")
        if not xpop:
            d[f"x_l{l}"] = d[x].shift(l)
        else:
            d[f"x_l{l}"] = d.log_pop.diff().shift(l) * 100
        Wc.append(f"x_l{l}")
    d["au_g_win"] = (d.log_au_real_gdp.shift(-h) - d.log_au_real_gdp.shift(1)) * 100
    d["us_g_win"] = (d.log_us_real_gdp.shift(-h) - d.log_us_real_gdp.shift(1)) * 100
    d["covid_win"] = d.covid.rolling(h + 2, min_periods=1).max().shift(-h)
    Wc += ["au_g_win", "us_g_win", "covid_win"]
    d = d.loc[start:end, ["Y", "X", "Z"] + Wc].dropna()
    W = np.column_stack([np.ones(len(d)), d[Wc].to_numpy(float)])
    W = W[:, [0] + [i for i in range(1, W.shape[1]) if np.std(W[:, i]) > 0]]
    return iv(d.Y.to_numpy(float), d.X.to_numpy(float), d[["Z"]].to_numpy(float), W, L=h + 4)


def main():
    pd.set_option("display.width", 250)
    out = {}

    # ---- A. mechanism
    m = a.loc[1979:2017].copy()
    m["nzc_aus_per_100"] = m.nzc_aus_plt_net / (m.wap_000 * 1000) * 100
    mm = m[["nzc_aus_per_100", "au_unemployment_rate", "unemployment_rate"]].dropna(subset=["nzc_aus_per_100", "au_unemployment_rate"])
    X = np.column_stack([np.ones(len(mm)), mm.au_unemployment_rate, mm.index - 2000])
    b, V = ols(mm.nzc_aus_per_100.to_numpy(float), X, 2)
    mm2 = mm.dropna()
    X2 = np.column_stack([np.ones(len(mm2)), mm2.au_unemployment_rate, mm2.unemployment_rate, mm2.index - 2000])
    b2, V2 = ols(mm2.nzc_aus_per_100.to_numpy(float), X2, 2)
    mech = pd.DataFrame([
        dict(model="NZ-citizen net PLT with Australia (% of working-age pop) ~ AU unemployment + trend, 1979-2017",
             b_au=b[1], se_au=np.sqrt(V[1, 1]), b_nz=np.nan, se_nz=np.nan, n=len(mm)),
        dict(model="... + NZ unemployment, 1986-2017", b_au=b2[1], se_au=np.sqrt(V2[1, 1]), b_nz=b2[2],
             se_nz=np.sqrt(V2[2, 2]), n=len(mm2))])
    mech.to_csv(RES / "mechanism.csv", index=False)
    m[["nzc_aus_plt_net", "nzc_aus_per_100", "au_unemployment_rate", "unemployment_rate"]].to_csv(RES / "mechanism_series.csv")
    print("== A. Mechanism"); print(mech.round(3).to_string(index=False))

    # ---- B. annual IV
    rows = []
    specs = {
        "baseline (total net migration)": dict(),
        "NZ-citizen net migration as X": dict(x="net_mig_nzc_rate"),
        "no trend": dict(trend=False),
        "pre-COVID (to 2019)": dict(end=2019),
        "drop 2020-2023": dict(drop=(2019, 2020, 2021, 2022, 2023)),
    }
    for sname, kw in specs.items():
        for o in ANNUAL_OUT:
            for k in [1, 2, 3]:
                r = annual_iv(o, k, **kw)
                rows.append(dict(spec=sname, outcome=o, label=ANNUAL_OUT[o][0], k=k, **r))
    an = pd.DataFrame(rows)
    an.to_csv(RES / "annual_iv.csv", index=False)
    base = an[an.spec.str.startswith("baseline")]
    print("\n== B. Annual first stage: cumulative net migration (% of WAP) on mean AU unemployment")
    print(base[base.outcome.isin(["log_wb_gdppc", "log_gdp_pwap"])][["outcome", "k", "fs_b", "fs_se", "F", "n", "start", "end"]].round(3).to_string(index=False))
    print("\n== B. Annual IV, by spec, GDP per person outcomes")
    sel = an[an.outcome.isin(["log_wb_gdppc", "log_gdp_pwap"])]
    print(sel[["spec", "outcome", "k", "b", "se", "ar_lo", "ar_hi", "F", "ols_b", "ols_se", "n"]].round(2).to_string(index=False))
    print("\n== B. Annual IV baseline, all outcomes, k=2")
    print(base[base.k == 2][["label", "b", "se", "ar_lo", "ar_hi", "F", "ols_b", "ols_se", "rf_b", "rf_se", "n"]].round(2).to_string(index=False))
    nz = an[an.spec.str.startswith("NZ-citizen")]
    print("\n== B. NZ-citizen X, all outcomes, k=2")
    print(nz[nz.k == 2][["label", "b", "se", "ar_lo", "ar_hi", "F", "ols_b", "n"]].round(2).to_string(index=False))

    # ---- C. quarterly 2001+
    rows = []
    for o in Q_OUT:
        for h in range(0, 13):
            r = lp_iv_q(o, h)
            rows.append(dict(outcome=o, label=Q_OUT[o], h=h, **r))
    qr = pd.DataFrame(rows)
    qr.to_csv(RES / "quarterly_lp_iv_2001.csv", index=False)
    print("\n== C. Quarterly 2002-2026 LP-IV (X = cumulative net migration % of WAP)")
    print(qr[qr.outcome == "log_gdp_pc"][["h", "fs_b", "fs_se", "F", "b", "se", "ar_lo", "ar_hi", "ols_b", "ols_se", "n"]].round(2).to_string(index=False))
    print(qr[qr.h.isin([4, 8])].pivot(index="label", columns="h", values=["ols_b", "ols_se"]).round(2).to_string())

    # ---- D. record: HLFS population growth as X (1988-2026)
    rows = []
    for h in [0, 4, 8, 12]:
        r = lp_iv_q("log_gdp_pc", h, start="1988Q1", xpop=True)
        rows.append(dict(h=h, **r))
    hl = pd.DataFrame(rows)
    hl.to_csv(RES / "quarterly_hlfs_pop_first_attempt.csv", index=False)
    print("\n== D. HLFS working-age population growth as X, 1988-2026 (first attempt)")
    print(hl[["h", "fs_b", "fs_se", "F", "b", "se", "n"]].round(3).to_string(index=False))

    # ---- E. exclusion check: AU unemployment and NZ goods-export volume per person (annual, 1991+)
    q["log_exports_pc"] = q.log_goods_exports - q.log_pop
    rows = []
    for h in [0, 4, 8]:
        r = lp_iv_q("log_exports_pc", h, start="2002Q1")
        rows.append(dict(h=h, rf_b=r["rf_b"], rf_se=r["rf_se"], n=r["n"]))
    ex = pd.DataFrame(rows)
    ex.to_csv(RES / "exclusion_exports.csv", index=False)
    print("\n== E. Reduced form of NZ goods exports per person on AU unemployment (2002+)")
    print(ex.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
