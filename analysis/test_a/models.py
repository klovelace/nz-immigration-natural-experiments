"""Test A models: do non-NZ immigrant arrivals raise local rents, and does building respond?

All regressions absorb district (TA) and year fixed effects, so they compare districts that
received more migrants with districts that received fewer *in the same year*; national shocks
(interest rates, COVID lockdowns, the national rent cycle) drop out. Standard errors are
clustered by TA (66 clusters).

Key regressor
  z_pred_pc  predicted non-NZ arrivals per 100 residents: each TA's 2013-census share of NZ's
             residents born in each of 78 origin groups x national non-NZ arrivals from that
             origin that year. Uses no district flow data, so it is available for every year and
             is not driven by local rents (people follow earlier settlers from their country).

Outputs: results/*.csv, printed summary.
"""
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)


# ------------------------------------------------------------------ estimation helpers
def demean(df, cols, fe=("ta", "year"), w=None, tol=1e-10, max_iter=500):
    """Absorb fixed effects by alternating projections (works on unbalanced panels)."""
    X = df[cols].to_numpy(float).copy()
    w = np.ones(len(df)) if w is None else np.asarray(w, float)
    groups = [pd.factorize(df[f])[0] for f in fe]
    for _ in range(max_iter):
        prev = X.copy()
        for g in groups:
            sw = np.bincount(g, weights=w)
            for j in range(X.shape[1]):
                X[:, j] -= (np.bincount(g, weights=w * X[:, j]) / sw)[g]
        if np.max(np.abs(X - prev)) < tol:
            break
    return X


def cluster_vcov(Xh, u, cl, w):
    n, k = Xh.shape
    Xw = Xh * w[:, None]
    bread = np.linalg.inv(Xh.T @ Xw)
    meat = np.zeros((k, k))
    for g in np.unique(cl):
        s = (Xw[cl == g] * u[cl == g, None]).sum(0)
        meat += np.outer(s, s)
    G = len(np.unique(cl))
    adj = G / (G - 1) * (n - 1) / (n - k)
    return adj * bread @ meat @ bread


def reg(df, y, x, endog=None, z=None, fe=("ta", "year"), weight=None, label=""):
    """OLS (endog=None) or 2SLS with FE absorbed. x = exogenous regressors; endog/z lists."""
    endog, z = endog or [], z or []
    cols = [y] + x + endog + z
    d = df.dropna(subset=cols + ([weight] if weight else [])).copy()
    w = d[weight].to_numpy(float) if weight else np.ones(len(d))
    D = demean(d, cols, fe, w)
    Y, Xex = D[:, 0], D[:, 1:1 + len(x)]
    En, Z = D[:, 1 + len(x):1 + len(x) + len(endog)], D[:, 1 + len(x) + len(endog):]
    cl = pd.factorize(d.ta)[0]
    W = np.sqrt(w)
    if endog:
        Zf = np.column_stack([Xex, Z])
        pi = np.linalg.lstsq(Zf * W[:, None], En * W[:, None], rcond=None)[0]
        Xh = np.column_stack([Xex, Zf @ pi])
        Xa = np.column_stack([Xex, En])
        # first-stage F on excluded instruments (cluster-robust Wald / q)
        fs = []
        for j in range(En.shape[1]):
            bj = np.linalg.lstsq(Zf * W[:, None], En[:, j] * W, rcond=None)[0]
            uj = En[:, j] - Zf @ bj
            V = cluster_vcov(Zf, uj, cl, w)
            idx = list(range(len(x), Zf.shape[1]))
            b_ex = bj[idx]
            fs.append(float(b_ex @ np.linalg.inv(V[np.ix_(idx, idx)]) @ b_ex / len(idx)))
    else:
        Xh = Xa = Xex
        fs = []
    b = np.linalg.lstsq(Xh * W[:, None], Y * W, rcond=None)[0]
    u = Y - Xa @ b
    V = cluster_vcov(Xh, u, cl, w)
    se = np.sqrt(np.diag(V))
    names = x + endog
    rows = []
    for i, nm in enumerate(names):
        rows.append({"model": label, "term": nm, "coef": b[i], "se": se[i], "t": b[i] / se[i],
                     "n": len(d), "n_ta": d.ta.nunique(),
                     "years": f"{int(d.year.min())}-{int(d.year.max())}" if "year" in d else "",
                     "first_stage_F": fs[0] if fs else np.nan,
                     "weight": weight or "none"})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ models
def annual_models(p):
    res = []
    p = p.copy()
    p["z_lag1"] = p.groupby("ta").z_pred_pc.shift(1)
    p["z_lag2"] = p.groupby("ta").z_pred_pc.shift(2)
    yrs_all = p.year.between(2015, 2026)
    yrs_good = p.year.between(2015, 2018)          # district allocation of arrivals ~90%
    yrs_scaled = p.year.between(2015, 2024)

    # 1 Reduced form: rent growth on predicted arrivals
    for wt in [None, "pop_lag"]:
        res.append(reg(p[yrs_all], "dlog_rent_gmean", ["z_pred_pc"], weight=wt,
                       label="RF rent growth (geo mean) ~ predicted arrivals"))
    res.append(reg(p[yrs_all], "dlog_rent_lq", ["z_pred_pc"], label="RF lower-quartile rent growth"))
    res.append(reg(p[yrs_all], "dlog_rent_median", ["z_pred_pc"], label="RF median rent growth"))
    res.append(reg(p[yrs_all & p.year.ge(2017)], "dlog_rent_gmean", ["z_pred_pc", "z_lag1", "z_lag2"],
                   label="RF dynamics (current + 2 lags)"))

    # 2 First stage and 2SLS
    res.append(reg(p[yrs_good], "nonnz_arr_pc", ["z_pred_pc"],
                   label="First stage: actual arrivals ~ predicted (2015-18)"))
    res.append(reg(p[yrs_scaled], "nonnz_arr_scaled_pc", ["z_pred_pc"],
                   label="First stage: scaled arrivals ~ predicted (2015-24)"))
    for wt in [None, "pop_lag"]:
        res.append(reg(p[yrs_good], "dlog_rent_gmean", [], endog=["nonnz_arr_pc"], z=["z_pred_pc"],
                       weight=wt, label="2SLS rent growth ~ arrivals (2015-18)"))
    res.append(reg(p[yrs_scaled], "dlog_rent_gmean", [], endog=["nonnz_arr_scaled_pc"],
                   z=["z_pred_pc"], label="2SLS rent growth ~ scaled arrivals (2015-24)"))

    # 3 OLS comparisons, incl. returning New Zealanders (same housing demand, not immigrants)
    res.append(reg(p[yrs_good], "dlog_rent_gmean", ["nonnz_arr_pc", "nz_arr_pc"],
                   label="OLS rent growth ~ non-NZ and NZ-citizen arrivals (2015-18)"))
    res.append(reg(p[yrs_good], "dlog_rent_gmean", ["nonnz_net_pc", "nz_net_pc"],
                   label="OLS rent growth ~ non-NZ and NZ-citizen net migration (2015-18)"))

    # 4 Supply response: new dwellings consented per 1,000 residents
    res.append(reg(p[yrs_all], "dwellings_per_1000", ["z_pred_pc"],
                   label="RF dwellings consented per 1000 ~ predicted arrivals"))
    res.append(reg(p[yrs_all & p.year.ge(2017)], "dwellings_per_1000", ["z_pred_pc", "z_lag1", "z_lag2"],
                   label="RF dwellings dynamics (current + 2 lags)"))

    # 5 Robustness: drop Auckland (largest, most migrant-heavy) and Queenstown-Lakes (tourism)
    for drop in [["Auckland"], ["Queenstown-Lakes"], ["Auckland", "Queenstown-Lakes", "Wellington",
                                                      "Christchurch"]]:
        res.append(reg(p[yrs_all & ~p.ta.isin(drop)], "dlog_rent_gmean", ["z_pred_pc"],
                       label=f"RF rent growth, excluding {', '.join(drop)}"))
    # 6 Placebo: does FUTURE predicted inflow 'explain' past rent growth? (should be ~0)
    p["z_lead2"] = p.groupby("ta").z_pred_pc.shift(-2)
    res.append(reg(p[yrs_all], "dlog_rent_gmean", ["z_pred_pc", "z_lead2"],
                   label="Placebo: predicted arrivals 2 years ahead"))
    return pd.concat(res, ignore_index=True)


def event_study(mm, outcome="rent_gmean", exposure="exposure_pred_pc_1519", ref=2019,
                years=range(2010, 2027), drop=(), weight=None):
    """log monthly rent on exposure x calendar-year dummies, TA and month FE.
    Exposure is standardised (per 1 SD across TAs); reference year 2019."""
    d = mm[mm.month.dt.year.between(min(years), max(years)) & ~mm.ta.isin(drop)].copy()
    d = d[d[outcome] > 0]
    d["y"] = 100 * np.log(d[outcome])
    e = d.groupby("ta")[exposure].first()
    d["e"] = (d[exposure] - e.mean()) / e.std()
    d["year"] = d.month.dt.year
    d["mfe"] = d.month.dt.strftime("%Y-%m")
    terms = []
    for yv in years:
        if yv == ref:
            continue
        d[f"e_{yv}"] = d.e * (d.year == yv)
        terms.append(f"e_{yv}")
    r = reg(d, "y", terms, fe=("ta", "mfe"), weight=weight, label=f"event study {outcome}")
    r["year"] = r.term.str[2:].astype(int)
    ref_row = pd.DataFrame([{"model": r.model.iloc[0], "term": f"e_{ref}", "coef": 0.0, "se": 0.0,
                             "t": np.nan, "year": ref}])
    return pd.concat([r, ref_row]).sort_values("year").reset_index(drop=True), e.describe()


def main():
    p = pd.read_csv(HERE / "district_annual.csv")
    mm = pd.read_csv(HERE / "district_monthly_rent.csv", parse_dates=["month"])
    pd.set_option("display.width", 220)
    pd.set_option("display.max_colwidth", 70)

    a = annual_models(p)
    a.to_csv(OUT / "annual_models.csv", index=False)
    print(a[["model", "term", "coef", "se", "t", "n", "years", "first_stage_F", "weight"]]
          .round(3).to_string(index=False))

    es, edesc = event_study(mm)
    es_q = event_study(mm, drop=("Queenstown-Lakes",))[0]
    es_w = event_study(mm, weight="pop_2018")[0]
    es_act = event_study(mm, exposure="exposure_nonnz_arr_pc_1519")[0]
    es_lq = event_study(mm, outcome="rent_lq")[0]
    es_bonds = event_study(mm, outcome="bonds_active")[0]
    mm2 = mm.copy()
    mm2["dw"] = mm2.new_dwellings.clip(lower=0) + 1
    es_cons = event_study(mm2.dropna(subset=["dw"]), outcome="dw")[0]
    out = []
    for name, e in [("main", es), ("excl_queenstown", es_q), ("pop_weighted", es_w),
                    ("actual_exposure", es_act), ("lower_quartile", es_lq),
                    ("active_bonds", es_bonds), ("new_dwellings", es_cons)]:
        e = e.assign(spec=name)
        out.append(e)
    ev = pd.concat(out, ignore_index=True)
    ev.to_csv(OUT / "event_study.csv", index=False)
    print("\nExposure (predicted non-NZ arrivals per 100 residents, 2015-19 avg) across TAs:")
    print(edesc.round(2).to_dict())
    print("\nEvent study: % difference in rent level per 1 SD more exposure, relative to 2019")
    print(ev.pivot_table(index="year", columns="spec", values="coef").round(2).to_string())
    print("\nstandard errors (main):", es.set_index("year").se.round(2).to_dict())


if __name__ == "__main__":
    main()
