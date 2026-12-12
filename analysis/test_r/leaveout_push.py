"""Test R, part 1: a leave-out *outflow* push instrument (Burchardi, Chaney & Hassan 2019 style).

Test Q's push index used origin-country unemployment and growth, which also reach NZ through trade.
Here the push is what origin countries' citizens actually did: how many emigrated to *other* rich
countries that year.

  O_c,t  = inflows of citizens of c into a fixed set of 14 OECD destinations (not NZ, not Australia),
           OECD International Migration Database, measure B11, annual 2000-2024.
  pred_t = sum_c A_c x O_c,t / mean(O_c,2000-04)         'predicted arrivals' to NZ,
           A_c = NZ's average annual non-NZ-citizen arrivals from c in 2002-06 (country of last residence),
           as % of NZ's 2004 working-age population.
  rel_t  = the same with each ratio divided by the destinations' total intake ratio T_t / mean(T_2000-04),
           removing the common 'pull' of the 14 destinations (the main threat to the exclusion restriction).

Origins need at least 200 emigrants a year to the 14 destinations in 2000-04 (small counts make the ratios
noise); the coverage share of NZ's base arrivals is logged. Estimation reuses Test Q's local projection
(cumulative net migration over h quarters; Newey-West; Anderson-Rubin sets).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "analysis/test_d"))
sys.path.insert(0, str(ROOT / "analysis/test_q"))
import models as M  # noqa: E402
import push_iv as PQ  # noqa: E402

OUT = HERE / "results"
OUT.mkdir(exist_ok=True)
LOG = []


def pr(*s):
    line = " ".join(str(x) for x in s)
    print(line)
    LOG.append(line)


DEST = ["AUT", "CAN", "DEU", "DNK", "FIN", "FRA", "NLD", "NOR", "SWE", "USA", "LUX", "KOR", "HUN", "ISL"]
AGG = ["W", "W_X", "EU15", "EEA", "A4", "STLS"]
NAME_TO_ISO = {
    "China, People's Republic of": "CHN", "Korea, Republic of": "KOR", "United States of America": "USA",
    "Hong Kong (Special Administrative Region)": "HKG", "Taiwan": "TWN", "Turkey": "TUR", "Syria": "SYR",
    "Czech Republic (to Sep 2018), Czechia (from Oct 2018)": "CZE", "Slovakia": "SVK", "Laos": "LAO",
    "Macau (Special Administrative Region)": "MAC", "Swaziland (to Sep 2018), Eswatini (from Oct 2018)": "SWZ",
}
TRADE = ["CHN", "USA", "JPN", "KOR", "GBR"]
MIN_BASE = 200


def build():
    codes = pd.read_csv(ROOT / "raw/oecd_imd/oecd_area_codes.csv")
    n2c = dict(zip(codes.name, codes.code)) | NAME_TO_ISO
    d = pd.read_csv(ROOT / "raw/oecd_imd/oecd_imd_inflows_by_citizenship_B11.csv",
                    usecols=["REF_AREA", "CITIZENSHIP", "TIME_PERIOD", "OBS_VALUE"])
    d = d[d.REF_AREA.isin(DEST) & d.TIME_PERIOD.between(2000, 2024)]
    T = d[d.CITIZENSHIP == "W"].groupby("TIME_PERIOD").OBS_VALUE.sum()
    d = d[~d.CITIZENSHIP.isin(AGG) & (d.CITIZENSHIP != d.REF_AREA)]
    O = d.groupby(["TIME_PERIOD", "CITIZENSHIP"]).OBS_VALUE.sum().unstack().fillna(0)

    a = pd.read_csv(ROOT / "processed/arrivals_by_country_citizenship_visa_monthly.csv")
    a = a[a.citizenship == "non-NZ"]
    a["year"] = a.year_month.str[:4].astype(int)
    A = a[a.year.between(2002, 2006)].groupby("country_last_residence").estimate.sum() / 5
    A = A.drop(["Australia", "Not Stated"], errors="ignore")
    A.index = [n2c.get(c) for c in A.index]
    A = A[A.index.notna()].groupby(level=0).sum()

    base = O.loc[2000:2004].mean()
    ok = [c for c in A.index if c in base.index and base[c] >= MIN_BASE]
    pr(f"Origins used: {len(ok)}; they cover {A[ok].sum() / A.sum():.0%} of 2002-06 non-Australian arrivals with a stated country")
    pr("Largest: " + ", ".join(f"{c} {A[c] / A[ok].sum():.1%}" for c in A[ok].sort_values(ascending=False).index[:10]))
    ratio = O[ok] / base[ok]
    trel = T / T.loc[2000:2004].mean()
    wap = M.q.loc["2004Q1":"2004Q4", "working_age_pop_000"].mean() * 1000
    P = pd.DataFrame({
        "lo_push": (ratio * A[ok]).sum(axis=1) / wap * 100,
        "lo_push_rel": (ratio.div(trel, axis=0) * A[ok]).sum(axis=1) / wap * 100,
    })
    okx = [c for c in ok if c not in TRADE]
    P["lo_push_rel_xtrade"] = (ratio[okx].div(trel, axis=0) * A[okx]).sum(axis=1) / wap * 100
    P["dest_intake_index"] = trel
    P.to_csv(OUT / "leaveout_push_annual.csv", index_label="year")
    pr("\nAnnual index (predicted arrivals, % of working-age pop):\n" + P.round(3).to_string())
    idx = pd.period_range("2000Q1", "2026Q4", freq="Q")
    Q = pd.DataFrame(index=idx, columns=P.columns, dtype=float)
    for y, r in P.iterrows():
        Q.loc[pd.Period(f"{y}Q3", "Q")] = r.values
    Q = Q.astype(float).interpolate(limit_area="inside")
    Q.index = Q.index.astype(str)
    Q.to_csv(OUT / "leaveout_push_quarterly.csv", index_label="quarter")
    return Q


SPECS = {
    "Leave-out push, lag 4": dict(inst=("lo_push",)),
    "Leave-out push, lag 4, AU unemployment controlled": dict(inst=("lo_push",), au_control=True),
    "Leave-out push relative to destination intake, lag 4": dict(inst=("lo_push_rel",)),
    "Relative push, lag 4, AU unemployment controlled": dict(inst=("lo_push_rel",), au_control=True),
    "Relative push, lag 8, AU unemployment controlled": dict(inst=("lo_push_rel",), lag_inst=8, au_control=True),
    "Relative push excl. top export markets, lag 4, AU unemployment controlled":
        dict(inst=("lo_push_rel_xtrade",), au_control=True),
    "Relative push + Australian unemployment (both instruments)": dict(inst=("lo_push_rel", "au_unemp")),
    "Test D baseline (Australian unemployment only), same sample": dict(inst=("au_unemp",)),
}


def main():
    Qx = build()
    q = M.q.copy().join(Qx, how="left")
    s = q.loc["2002Q1":"2025Q4"]
    pr("\ncorr with Australian unemployment: lo_push", round(s.lo_push.corr(s.au_unemployment_rate), 2),
       "| lo_push_rel", round(s.lo_push_rel.corr(s.au_unemployment_rate), 2))
    pr("corr with NZ net migration rate 4q later: lo_push", round(s.lo_push.corr(s.net_mig_rate.shift(-4)), 2),
       "| lo_push_rel", round(s.lo_push_rel.corr(s.net_mig_rate.shift(-4)), 2))
    # Annual diagnostic: which part of the index tracks NZ's next-year net migration?
    a = pd.read_csv(OUT / "leaveout_push_annual.csv", index_col=0)
    ann = q.net_mig_rate.groupby(q.index.str[:4].astype(int)).sum()
    df = a.join(ann.rename("nm"))
    d = df.diff()
    d["nm_next"] = df.nm.shift(-1).diff()
    cols = ["lo_push", "lo_push_rel", "dest_intake_index"]
    pr("\nAnnual first differences, corr with change in next year's NZ net migration:")
    pr("  all years:", d[cols].corrwith(d.nm_next).round(2).to_dict())
    x = d.drop([2019, 2020, 2021, 2022], errors="ignore")
    pr("  excl. 2019-22 (COVID):", x[cols].corrwith(x.nm_next).round(2).to_dict())
    rows = []
    for spec, kw in SPECS.items():
        for y, lab in PQ.OUTCOMES.items():
            for h in (4, 8, 12):
                try:
                    r = PQ.lp(q, y, h, start="2002Q1", end="2026Q2", **kw)
                except Exception as e:  # noqa: BLE001
                    pr("fail", spec, y, h, e)
                    continue
                rows.append(dict(spec=spec, outcome=y, label=lab, h=h, b=r["b"], se=r["se"], F=r["F"],
                                 ar_lo=r["ar_lo"], ar_hi=r["ar_hi"], ar_bounded=r["ar_bounded"], n=r["n"],
                                 ols_b=r["ols_b"], fs_b=r["fs_b"], fs_se=r["fs_se"],
                                 sample=f"{r['first_q']}-{r['last_q']}"))
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "leaveout_push_estimates.csv", index=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_rows", 500)
    for h in (8, 12):
        show = res[res.h == h][["spec", "label", "b", "se", "F", "fs_b", "ar_lo", "ar_hi", "n"]]
        pr(f"\nh = {h} quarters:\n" + show.round(2).to_string(index=False))
    (OUT / "leaveout_push_log.txt").write_text("\n".join(LOG), encoding="utf-8")


if __name__ == "__main__":
    main()
