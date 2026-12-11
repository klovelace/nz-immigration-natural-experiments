"""Test M: do locals move up when migrants arrive? Census qualifications of mainly NZ-born groups by district.

No public table gives occupation by birthplace by district over time, so this uses the closest substitute:
highest qualification of people 15+ by ethnic group and territorial authority, censuses 2013, 2018, 2023
(Stats NZ via figure.nz). European and Maori residents are about 80% and 98% NZ-born, so their
qualification mix tracks locals; Asian residents (about 75% overseas-born) are shown for contrast.

Outcomes (percentage points of people 15+ with a stated qualification):
  degree  = bachelor's or higher;  post_school = level 4+ (incl. degree);  none = no qualification.
Exposure: predicted non-NZ arrivals per 100 residents over each intercensal period (Test A shift-share,
2013 settlement pattern x national arrivals). Long differences 2013->2018 and 2018->2023, stacked with a
period effect; weighted by group size; SEs clustered by TA. Also a check: the locals' change in 2018->2023
vs actual (scaled) arrivals, and controlling for the 2013 degree share (catch-up).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)

DEGREE = ["Bachelor degree and level 7 qualification", "Honours or postgraduate diploma/certificate",
          "Masters degree", "Doctorate degree"]
POST = DEGREE + ["Level 4 certificate", "Level 5 diploma", "Level 6 diploma"]


def quals():
    q = pd.read_csv(ROOT / "raw/figurenz_jn/census_qualification_ethnic_TA_2013_2018_2023.csv")
    q = q[q.Unit == "Count"]
    w = q.pivot_table(index=["Territorial authority", "Ethnic group", "Census Year"],
                      columns="Highest qualification", values="Value", aggfunc="sum")
    out = pd.DataFrame(index=w.index)
    st = w["Total people stated"]
    out["stated"] = st
    out["degree"] = 100 * w[DEGREE].sum(1) / st
    out["post_school"] = 100 * w[POST].sum(1) / st
    out["none"] = 100 * w["No qualification"] / st
    return out.reset_index().rename(columns={"Territorial authority": "ta", "Ethnic group": "eth", "Census Year": "year"})


def cl_ols(d, y, xs, w, cl):
    X = sm.add_constant(d[xs])
    return sm.WLS(d[y], X, weights=d[w]).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(d[cl])[0]})


def main():
    log = []

    def pr(*s):
        line = " ".join(str(x) for x in s)
        print(line)
        log.append(line)

    q = quals()
    p = pd.read_csv(ROOT / "analysis/test_a/district_annual.csv")
    # census nights: Mar 2013, Mar 2018, Mar 2023 ~ years ended Feb 2014-2018 and 2019-2023
    expo = []
    for per, (a, b) in {"2013-18": (2014, 2018), "2018-23": (2019, 2023)}.items():
        w = p[p.year.between(a, b)].groupby("ta")[["pred_nonnz_arrivals", "nonnz_arr_scaled", "nz_arr_scaled"]].sum()
        base = p[p.year == a - 1].set_index("ta")["pop"]
        e = w.div(base, axis=0) * 100
        e.columns = ["pred_per100", "actual_per100", "nzcit_per100"]
        e["period"] = per
        expo.append(e.reset_index())
    expo = pd.concat(expo)
    missing = sorted(set(p.ta) - set(q.ta))
    pr("Test A TAs missing in census table:", missing)

    rows, frames = [], []
    for eth in ["European", "Māori", "Asian", "Pacific Peoples", "Total"]:
        d = q[q.eth == eth].set_index(["ta", "year"])
        for per, (a, b) in {"2013-18": (2013, 2018), "2018-23": (2018, 2023)}.items():
            ch = (d.xs(b, level="year")[["degree", "post_school", "none"]] -
                  d.xs(a, level="year")[["degree", "post_school", "none"]]).add_prefix("d_")
            ch["degree0"] = d.xs(a, level="year").degree
            ch["n0"] = d.xs(a, level="year").stated
            ch["period"] = per
            ch["eth"] = eth
            frames.append(ch.reset_index())
    L = pd.concat(frames).merge(expo, on=["ta", "period"], how="inner")
    L["p2"] = (L.period == "2018-23").astype(float)
    L.to_csv(OUT / "long_differences.csv", index=False)
    for eth in ["European", "Māori", "Asian", "Pacific Peoples", "Total"]:
        d = L[(L.eth == eth)].dropna(subset=["d_degree", "pred_per100"])
        d = d[d.n0 >= 100]
        for y in ["d_degree", "d_post_school", "d_none"]:
            for lab, xs in [("predicted arrivals", ["pred_per100", "p2"]),
                            ("predicted arrivals + 2013 level", ["pred_per100", "p2", "degree0"]),
                            ("predicted arrivals, excl. Auckland", ["pred_per100", "p2"])]:
                dd = d[d.ta != "Auckland"] if "excl" in lab else d
                m = cl_ols(dd, y, xs, "n0", "ta")
                rows.append(dict(eth=eth, outcome=y, spec=lab, b=m.params["pred_per100"], se=m.bse["pred_per100"],
                                 n=int(m.nobs), tas=dd.ta.nunique()))
        d2 = d[d.period == "2018-23"]
        m = cl_ols(d2, "d_degree", ["actual_per100"], "n0", "ta")
        rows.append(dict(eth=eth, outcome="d_degree", spec="2018-23, actual arrivals", b=m.params["actual_per100"],
                         se=m.bse["actual_per100"], n=int(m.nobs), tas=d2.ta.nunique()))
    R = pd.DataFrame(rows)
    R.to_csv(OUT / "estimates.csv", index=False)
    pr("== Change in qualification share (pp) per extra predicted arrival per 100 residents over the period")
    pr(R.round(3).to_string(index=False))

    # descriptive: thirds of exposure, European degree share change
    e = L[(L.eth == "European") & (L.n0 >= 100)].copy()
    e["third"] = e.groupby("period").pred_per100.transform(lambda s: pd.qcut(s, 3, labels=["fewest", "middle", "most"]))
    t = e.groupby(["period", "third"]).apply(lambda g: pd.Series({
        "pred_per100": np.average(g.pred_per100, weights=g.n0), "d_degree": np.average(g.d_degree, weights=g.n0),
        "d_none": np.average(g.d_none, weights=g.n0)}))
    t.to_csv(OUT / "european_thirds.csv")
    pr("\n== European residents, by thirds of predicted arrivals")
    pr(t.round(2).to_string())
    (OUT / "run_log.txt").write_text("\n".join(log), encoding="utf-8")


if __name__ == "__main__":
    main()
