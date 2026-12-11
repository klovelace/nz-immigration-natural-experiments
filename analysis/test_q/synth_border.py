"""Test Q, part 2: the 2020-22 border closure as a shock to migration, cross-country synthetic control.

New Zealand shut its border on 19 March 2020 and reopened in stages to July 2022. Net migration went
from about +1.5% of population a year to roughly zero (and negative in 2022). If migrants raise or lower
GDP per person, NZ's GDP per person should move against a weighted mix of other OECD economies that
tracked NZ before 2020.

Outcome: log real GDP (USD PPP, chain-linked volumes, seasonally adjusted, OECD QNA) per person
(OECD quarterly population), rebased to 2019Q4 = 0. Also total GDP and population.
Donors: OECD/partner economies with complete data 2010Q1-2026Q1, excluding NZ and Australia
(Australia closed its border too, so it is partly 'treated'). Weights: non-negative, sum to one,
chosen to match NZ's 2010Q1-2019Q4 path. Inference: in-space placebo (each donor treated in turn),
ranking the post/pre RMSPE ratio.

The big caveat: the border closure came with NZ's COVID elimination strategy, which shaped 2020-21
output through much more than migration (shorter lockdowns, then the 2021 Delta lockdown; tourism
collapse; fiscal support). So the gap measures NZ's whole 2020-22 experience. It cannot isolate
migration; it can only check whether a large migration effect is plausible.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)
LOG = []


def pr(*s):
    line = " ".join(str(x) for x in s)
    print(line)
    LOG.append(line)


AGG = {"EA", "EU", "EU15", "G20", "G7", "OECD", "OECD26", "OECDE", "USMCA"}
PRE = ("2010-Q1", "2019-Q4")
CLOSED = ("2020-Q2", "2022-Q3")
END = "2026-Q1"


def load():
    g = pd.read_csv(ROOT / "raw/oecd_qna/qna_real_gdp_usdppp_all.csv")
    p = pd.read_csv(ROOT / "raw/oecd_qna/qna_population_all.csv")
    G = g.pivot_table(index="TIME_PERIOD", columns="REF_AREA", values="OBS_VALUE")
    P = p.pivot_table(index="TIME_PERIOD", columns="REF_AREA", values="OBS_VALUE")
    cols = sorted((set(G.columns) & set(P.columns)) - AGG)
    G, P = G[cols], P[cols]
    # population is not seasonally adjusted: a centred 4-quarter mean removes the seasonal swing
    P = P.rolling(4, center=True, min_periods=2).mean()
    return G, P


def weights(Y, treat, donors):
    pre = Y.loc[PRE[0]:PRE[1]]
    y1 = pre[treat].to_numpy()
    Y0 = pre[donors].to_numpy()
    n = len(donors)
    f = lambda w: np.sum((y1 - Y0 @ w) ** 2)  # noqa: E731
    r = minimize(f, np.full(n, 1 / n), method="SLSQP", bounds=[(0, 1)] * n,
                 constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1}], options={"maxiter": 500, "ftol": 1e-12})
    return pd.Series(r.x, index=donors)


def run(Y, treat, donors):
    w = weights(Y, treat, donors)
    synth = Y[donors] @ w
    gap = Y[treat] - synth
    pre_rmspe = np.sqrt((gap.loc[PRE[0]:PRE[1]] ** 2).mean())
    post_rmspe = np.sqrt((gap.loc[CLOSED[0]:CLOSED[1]] ** 2).mean())
    return w, synth, gap, pre_rmspe, post_rmspe


def main():
    G, P = load()
    series = {"gdp_per_person": np.log(G / P), "gdp_total": np.log(G), "population": np.log(P)}
    rows, paths = [], []
    for name, Y in series.items():
        Y = Y.loc["2005-Q1":END]
        ok = Y.loc[PRE[0]:END].notna().all()
        Y = Y.loc[:, ok]
        Y = (Y - Y.loc["2019-Q4"]) * 100
        donors = [c for c in Y.columns if c not in ("NZL", "AUS")]
        w, synth, gap, pre, post = run(Y, "NZL", donors)
        top = w[w > 0.01].sort_values(ascending=False).round(3).to_dict()
        # placebos
        ratios, pgaps = {}, {}
        for d in donors:
            dd = [c for c in donors if c != d]
            _, _, gp, p0, p1 = run(Y, d, dd)
            ratios[d] = p1 / p0
            pgaps[d] = gp.loc["2022-Q3"]
        pg = pd.Series(pgaps)
        ratio_nz = post / pre
        rank = 1 + sum(r >= ratio_nz for r in ratios.values())
        for per, (a, b) in {"closed 2020Q2-2022Q3": CLOSED, "2022Q4-2023Q4": ("2022-Q4", "2023-Q4"),
                            "2024Q1-2026Q1": ("2024-Q1", END), "at 2022Q3": ("2022-Q3", "2022-Q3"),
                            "at 2025Q4": ("2025-Q4", "2025-Q4")}.items():
            rows.append(dict(outcome=name, period=per, gap_pct=gap.loc[a:b].mean(), pre_rmspe=pre,
                             post_pre_ratio=ratio_nz, placebo_rank=rank, n_units=len(donors) + 1,
                             donors=len(donors), weights=str(top)))
        paths.append(pd.DataFrame({"outcome": name, "quarter": Y.index, "nz": Y["NZL"].values,
                                   "synthetic": synth.values, "gap": gap.values}))
        pr(f"\n{name}: {len(donors)} donors; weights {top}")
        pr(f"  pre-2020 RMSPE {pre:.2f}%; mean gap while closed {gap.loc[CLOSED[0]:CLOSED[1]].mean():+.2f}%; "
           f"2024Q1-26Q1 {gap.loc['2024-Q1':END].mean():+.2f}%")
        pr(f"  post/pre RMSPE ratio {ratio_nz:.1f}, rank {rank} of {len(donors) + 1} (p = {rank / (len(donors) + 1):.2f})")
        pr(f"  gap at 2022Q3 {gap.loc['2022-Q3']:+.2f}%; placebo gaps at 2022Q3: 5th-95th pct {pg.quantile(0.05):+.2f} to {pg.quantile(0.95):+.2f}, "
           f"sd {pg.std():.2f}")
        rows[-1]["placebo_gap_2022q3_p05"] = pg.quantile(0.05)
        rows[-1]["placebo_gap_2022q3_p95"] = pg.quantile(0.95)
    pd.DataFrame(rows).to_csv(OUT / "synth_border_summary.csv", index=False)
    pd.concat(paths).to_csv(OUT / "synth_border_paths.csv", index=False)

    # net migration context, from the Test D panel
    q = pd.read_csv(ROOT / "analysis/test_d/data/quarterly_panel.csv", index_col="quarter")
    nm = q.net_mig_rate.loc["2017Q1":"2026Q2"]
    pr("\nNZ net migration, % of population per quarter: 2017-19 mean "
       f"{nm.loc['2017Q1':'2019Q4'].mean():.2f}; 2020Q2-2022Q3 mean {nm.loc['2020Q2':'2022Q3'].mean():.2f}; "
       f"2023 mean {nm.loc['2023Q1':'2023Q4'].mean():.2f}")
    lost = (nm.loc["2017Q1":"2019Q4"].mean() - nm.loc["2020Q2":"2022Q3"]).sum()
    pr(f"Cumulative migration 'missing' during the closure relative to 2017-19 pace: {lost:.1f}% of population")
    (OUT / "synth_border_log.txt").write_text("\n".join(LOG), encoding="utf-8")


if __name__ == "__main__":
    main()
