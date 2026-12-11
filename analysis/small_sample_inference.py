"""Small-sample inference for the tests with few units (reviewer point 5).

Test J: long difference 2022->2025 across 28 police-area units (population weighted).
        Reports HC1 (as published), HC3, a permutation p-value (exposure shuffled across units,
        20,000 draws) and the range of slopes dropping one unit at a time.
Test N: change in high trust 2016->2023 across 5 region groups. With five points no
        asymptotic standard error is credible; report the exact permutation p-value (all 120
        orderings) for the slope and correlation.
"""
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
rng = np.random.default_rng(20261211)
rows = []

# ---------------- Test J
j = pd.read_csv(HERE / "test_j/results/long_diff_total.csv")
X = sm.add_constant(j[["expo"]])
fit = lambda d, x: sm.WLS(d.dln, sm.add_constant(x), weights=d["pop"]).fit()
m1 = sm.WLS(j.dln, X, weights=j["pop"]).fit(cov_type="HC1")
m3 = sm.WLS(j.dln, X, weights=j["pop"]).fit(cov_type="HC3")
b = m1.params["expo"]
perm = np.array([fit(j, pd.Series(rng.permutation(j.expo.to_numpy()), name="expo")).params["expo"] for _ in range(20000)])
p_perm = float((np.abs(perm) >= abs(b)).mean())
loo = [fit(j.drop(i), j.drop(i)[["expo"]]).params["expo"] for i in j.index]
rows.append(dict(test="J crime, long difference 2022-25", units=len(j), slope=b, se_hc1=m1.bse["expo"],
                 se_hc3=m3.bse["expo"], p_hc1=m1.pvalues["expo"], p_hc3=m3.pvalues["expo"], p_permutation=p_perm,
                 loo_min=min(loo), loo_max=max(loo),
                 ci95_hc3_lo=b - 1.96 * m3.bse["expo"], ci95_hc3_hi=b + 1.96 * m3.bse["expo"]))

# ---------------- Test N
n = pd.read_csv(HERE / "test_n/results/region_groups_2016_2023.csv")
x, y = n.arr_per100_2016_23.to_numpy(), n.d_high.to_numpy()
slope = lambda yy: np.polyfit(x, yy, 1)[0]
b_n = slope(y)
perms = np.array([slope(np.array(p)) for p in itertools.permutations(y)])
p_exact = float((np.abs(perms) >= abs(b_n) - 1e-12).mean())
rows.append(dict(test="N trust, 5 region groups 2016-23", units=len(n), slope=b_n, p_permutation=p_exact,
                 corr=float(np.corrcoef(x, y)[0, 1])))

out = pd.DataFrame(rows)
out.to_csv(HERE / "small_sample_inference.csv", index=False)
pd.set_option("display.width", 250)
print(out.round(4).T.to_string())
