"""Test R, part 2: Australian rule changes for New Zealand citizens as instruments (annual, 1980-2025).

Test D's instrument (Australian unemployment) moves New Zealanders across the Tasman through Australia's
business cycle, which may also reach NZ through trade and confidence. Three Australian law changes move the
same people for reasons unrelated to NZ's economy:

  2001  26 Feb 2001: NZ citizens arriving after this date lose access to most Australian social security
        and the automatic path to permanent residence.                    Expected sign on NZ net migration: +
  2016  19 Feb 2016: pathway to permanent residence for NZ citizens who arrived 2001-2016 (opened July 2017);
        makes staying in Australia more attractive for those already there (fewer returns).          Sign: -
  2023  22 Apr 2023: direct citizenship after four years for NZ citizens (from 1 July 2023).          Sign: -

Quarterly net migration starts only in 2001, so this uses Test D's annual panel (permanent & long-term
migration to 2000, outcomes-based after). The instrument is the signed two-year window starting in each
announcement year (2001-02, 2016-17, 2023-24).

(a) Does net migration (total, and NZ citizens) shift in those windows beyond what Australian and NZ
    unemployment predict?
(b) Annual long-difference IV (Test D's annual design: outcome change over k years on cumulative net
    migration over the same years), instrument = mean policy window over the k years, with Australian
    unemployment (window mean and the year before) controlled so only policy variation is used; and jointly
    with Australian unemployment as an overidentification check. k = 2, 3.
"""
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


EVENTS = {"ev2001": (2001, +1), "ev2016": (2016, -1), "ev2023": (2023, -1)}
WIN = 2
OUTCOMES = {k: v[0] for k, v in M.ANNUAL_OUT.items()
            if k in ["log_gdp", "log_gdp_pwap", "log_hours_pwap", "log_gdp_per_hour", "log_real_wage",
                     "log_gfcf_res_pwap", "log_house_real"]}


def panel():
    a = M.a.copy()
    for k, (y, s) in EVENTS.items():
        a[k] = np.where((a.index >= y) & (a.index < y + WIN), s, 0)
    a["ev_all"] = a[list(EVENTS)].sum(axis=1)
    a["ev_x2023"] = a.ev2001 + a.ev2016
    return a


def context(a):
    pr("NZ-citizen permanent & long-term flows with Australia, and net migration rates (% of working-age pop):")
    cols = ["nzc_aus_plt_departures", "nzc_aus_plt_arrivals", "nzc_aus_plt_net", "net_mig_nzc_rate", "net_mig_rate",
            "au_unemployment_rate", "unemployment_rate"]
    pr(a.loc[1996:2025, cols].round(2).to_string())


def shifts(a):
    rows = []
    for dep in ["net_mig_nzc_rate", "net_mig_rate"]:
        d = a.copy()
        X = ["ev2001", "ev2016", "ev2023"]
        d["dep_l1"] = d[dep].shift(1)
        d["au_u"] = d.au_unemployment_rate
        d["au_u_l1"] = d.au_unemployment_rate.shift(1)
        d["nz_u"] = d.unemployment_rate
        d["nz_u_l1"] = d.unemployment_rate.shift(1)
        d["covid"] = d.index.isin([2020, 2021, 2022]).astype(int)
        d["trend"] = d.index - 2000
        X += ["dep_l1", "au_u", "au_u_l1", "nz_u", "nz_u_l1", "covid", "trend"]
        d = d.loc[1981:2025, [dep] + X].dropna()
        W = np.column_stack([np.ones(len(d)), d[X].to_numpy(float)])
        b, V = M.ols(d[dep].to_numpy(float), W, 2)
        for i, k in enumerate(["ev2001", "ev2016", "ev2023"]):
            rows.append(dict(dep=dep, event=k, shift=b[i + 1], se=np.sqrt(V[i + 1, i + 1]),
                             sample=f"{d.index[0]}-{d.index[-1]}"))
    r = pd.DataFrame(rows)
    pr("\n(a) Shift in annual net migration (% of working-age pop) in each 2-year policy window, sign-adjusted "
       "(positive = expected direction), controlling for Australian and NZ unemployment, lagged migration, trend, COVID:")
    pr(r.round(3).to_string(index=False))
    r.to_csv(OUT / "tasman_policy_shifts.csv", index=False)


def iv(a, outcome, k, inst, au_control=True):
    d = a.copy()
    s0 = max(M.ANNUAL_OUT[outcome][1], 1980)
    d["Y"] = (d[outcome].shift(-(k - 1)) - d[outcome].shift(1)) * 100
    d["X"] = sum(d.net_mig_rate.shift(-j) for j in range(k))
    Zc = []
    for z in inst:
        src = "au_unemployment_rate" if z == "au_unemp" else z
        d[f"Z_{z}"] = sum(d[src].shift(-j) for j in range(k)) / k
        Zc.append(f"Z_{z}")
    d["au_w"] = sum(d.au_growth.shift(-j) for j in range(k))
    d["us_w"] = sum(d.us_growth.shift(-j) for j in range(k))
    d["trend"] = d.index - 2000
    d["ylag"] = d[outcome].diff().shift(1) * 100
    d["covid"] = np.clip(sum((d.index + j).isin([2020, 2021, 2022]).astype(int) for j in range(k)), 0, 1)
    Wc = ["au_w", "us_w", "covid", "trend", "ylag"]
    if au_control:
        d["au_u_w"] = sum(d.au_unemployment_rate.shift(-j) for j in range(k)) / k
        d["au_u_l1"] = d.au_unemployment_rate.shift(1)
        Wc += ["au_u_w", "au_u_l1"]
    d = d.loc[s0:2025 - (k - 1), ["Y", "X"] + Zc + Wc].dropna()
    W = np.column_stack([np.ones(len(d)), d[Wc].to_numpy(float)])
    W = W[:, [0] + [i for i in range(1, W.shape[1]) if np.std(W[:, i]) > 0]]
    r = M.iv(d.Y.to_numpy(float), d.X.to_numpy(float), d[Zc].to_numpy(float), W, L=k + 1)
    r["sample"] = f"{d.index[0]}-{d.index[-1]}"
    return r


SPECS = {
    "All three changes, AU unemployment controlled": dict(inst=("ev_all",)),
    "Each change separately (3 instruments), AU unemployment controlled": dict(inst=("ev2001", "ev2016", "ev2023")),
    "2001 and 2016 only (drops 2023, which coincides with NZ's recession), AU unemployment controlled":
        dict(inst=("ev_x2023",)),
    "All three changes + Australian unemployment (overidentified)": dict(inst=("ev_all", "au_unemp"), au_control=False),
    "Test D annual baseline (Australian unemployment only)": dict(inst=("au_unemp",), au_control=False),
}


def main():
    a = panel()
    context(a)
    shifts(a)
    rows = []
    for spec, kw in SPECS.items():
        for y, lab in OUTCOMES.items():
            for k in (2, 3):
                try:
                    r = iv(a, y, k, **kw)
                except Exception as e:  # noqa: BLE001
                    pr("fail", spec, y, k, e)
                    continue
                rows.append(dict(spec=spec, outcome=y, label=lab, k=k, b=r["b"], se=r["se"], F=r["F"],
                                 ar_lo=r["ar_lo"], ar_hi=r["ar_hi"], ar_bounded=r["ar_bounded"], n=r["n"],
                                 ols_b=r["ols_b"], fs_b=r["fs_b"], fs_se=r["fs_se"], sample=r["sample"]))
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "tasman_policy_estimates.csv", index=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_rows", 500)
    for k in (2, 3):
        show = res[res.k == k][["spec", "label", "b", "se", "F", "fs_b", "ar_lo", "ar_hi", "n", "sample"]]
        pr(f"\n(b) k = {k} years:\n" + show.round(2).to_string(index=False))
    (OUT / "tasman_policy_log.txt").write_text("\n".join(LOG), encoding="utf-8")


if __name__ == "__main__":
    main()
