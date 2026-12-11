"""Test D sensitivity: is the quarterly GDP-per-person result robust to sample, lags and other channels?

The reviewer's concern: Australian unemployment can reach NZ through trade, tourism, investment,
confidence and the shared business cycle, not only through migration. This script re-estimates the
8-quarter (and 4/12-quarter) local-projection IV under alternative samples, instrument lags and
extra controls for the non-migration channels, and reports the weak-instrument-robust
Anderson-Rubin set each time.

Outcomes: total GDP (per-person effect = b - 1, because each 1% of population added by net
migration adds 1% to population by construction) and GDP per hour worked.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import models as M  # noqa: E402

q = M.q.copy()
q["log_nzd_aud"] = np.log(q.nzd_per_aud)
q["log_exports"] = q.log_goods_exports


def lp(outcome, h, start="2002Q1", end="2026Q2", lag_inst=1, extra=(), drop_start=None, n_lags=4):
    d = q.copy()
    d["Y"] = (d[outcome].shift(-h) - d[outcome].shift(1)) * 100
    d["X"] = sum(d.net_mig_rate.shift(-j) for j in range(h + 1))
    d["Z"] = d.au_unemployment_rate.shift(lag_inst)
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
    if "financial" in extra:   # Australian monetary policy and the exchange rate over the window
        d["au_r_win"] = d.au_interest_3m.shift(-h) - d.au_interest_3m.shift(1)
        d["fx_win"] = (d.log_nzd_aud.shift(-h) - d.log_nzd_aud.shift(1)) * 100
        Wc += ["au_r_win", "fx_win"]
    if "exports" in extra:     # absorb the trade channel directly (a 'bad control': exports also respond to migration)
        d["exp_win"] = (d.log_exports.shift(-h) - d.log_exports.shift(1)) * 100
        Wc += ["exp_win"]
    d = d.loc[start:end, ["Y", "X", "Z"] + Wc].dropna()
    if drop_start:
        d = d[~d.index.isin(drop_start)]
    W = np.column_stack([np.ones(len(d)), d[Wc].to_numpy(float)])
    W = W[:, [0] + [i for i in range(1, W.shape[1]) if np.std(W[:, i]) > 0]]
    return M.iv(d.Y.to_numpy(float), d.X.to_numpy(float), d[["Z"]].to_numpy(float), W, L=h + 4)


def quarters(a, b):
    return [str(p) for p in pd.period_range(a, b, freq="Q")]


SPECS = {
    "Baseline (instrument lag 1, 4 control lags, 2002-26)": {},
    "Instrument lag 0": dict(lag_inst=0),
    "Instrument lag 2": dict(lag_inst=2),
    "Instrument lag 4": dict(lag_inst=4),
    "2 control lags": dict(n_lags=2),
    "Start 2005Q1": dict(start="2005Q1"),
    "End 2019Q4 (pre-COVID)": dict(end="2019Q4"),
    "Drop windows starting 2007-09 (GFC)": dict(drop_start=quarters("2007Q1", "2009Q4")),
    "Drop windows starting 2018-22 (COVID)": dict(drop_start=quarters("2018Q1", "2022Q4")),
    "+ AU interest rate and NZD/AUD": dict(extra=("financial",)),
    "+ NZ goods exports (bad control)": dict(extra=("exports",)),
}


def main():
    rows = []
    for name, kw in SPECS.items():
        for h in (4, 8, 12):
            for o in ("log_gdp", "log_gdp_per_hour"):
                r = lp(o, h, **kw)
                pp = o == "log_gdp"   # report the per-person effect for total GDP
                rows.append(dict(spec=name, h=h, outcome="GDP per person (total GDP - 1)" if pp else "GDP per hour worked",
                                 b=r["b"] - pp, se=r["se"], ar_lo=r["ar_lo"] - pp, ar_hi=r["ar_hi"] - pp,
                                 ar_bounded=r["ar_bounded"], F=r["F"], n=r["n"]))
    out = pd.DataFrame(rows)
    out.to_csv(HERE / "results/sensitivity_quarterly.csv", index=False)
    pd.set_option("display.width", 250)
    for o in out.outcome.unique():
        print(f"\n== {o}")
        print(out[(out.outcome == o)].pivot_table(index="spec", columns="h", values=["b", "ar_lo", "ar_hi", "F"],
                                                  sort=False).round(2).to_string())
    s8 = out[(out.h == 8) & out.outcome.str.startswith("GDP per person")]
    print(f"\nh=8 GDP per person: {len(s8)} specs, point estimates {s8.b.min():.2f} to {s8.b.max():.2f}; "
          f"AR set excludes 0 in {(s8.ar_lo > 0).sum()}; min F {s8.F.min():.1f}")


if __name__ == "__main__":
    main()
