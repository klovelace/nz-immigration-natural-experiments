"""Test B: when the border shut (2020-22) and reopened (2022-24), did locals gain jobs and pay in the
industries that lost migrant workers, and lose them again when migrants returned? (H2)

Unit: 28 private-sector industry groups (wages, jobs, output) and 84 ANZSIC subdivisions (jobs).
Locals = NZ citizens and residents of 5+ years ('NZ Citizen' in MBIE's Migrant Employment Data).
Migrants = temporary visa holders + residents of under 5 years.

A. Event study:  y_it = a_i + d_t + sum_k b_k * (E_i/10) * 1[t = k] + e_it,  base 2019Q4
   E_i = 2019 temporary-visa share of the industry's employees (%), so b_k is the extra change in
   y for an industry with 10 points more pre-COVID migrant reliance. Weighted by 2019 employment,
   SEs clustered by industry. Also a version net of each industry's own 2015-19 linear trend.
B. Long differences, 2SLS (each end point is the average of the 4 quarters ending there):
     dLocal_i = b * dMigrant_i + controls, both in % of the industry's 2019 employment
     shut: calendar 2019 -> year to June 2022; reopen: year to June 2022 -> year to June 2024
   dMigrant instrumented by the 2019 share of working-holiday, student and post-study workers
   (shut: the visa types that drained away when new arrivals stopped) or the 2019 temporary share
   (reopen: industries that relied on migrants before were the ones refilled after).
   b = locals' jobs per migrant job: -1 means each migrant job lost was taken by a local
   (full displacement), 0 means no local response, positive means locals' jobs fell with migrants'
   (complements). Wages: 100*dlog LCI on dMigrant.
   Trend-adjusted version: subtract the same-length change just before (2017Q2 -> 2019Q4).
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
pd.set_option("display.width", 220)
pd.set_option("display.max_rows", 200)

g = pd.read_csv(HERE / "data" / "group_quarterly.csv")
s = pd.read_csv(HERE / "data" / "subdivision_quarterly.csv")
s = s[s.emp2019 >= 1000].copy()  # drop very small subdivisions (rounding noise)
for df in (g, s):
    df["t"] = pd.PeriodIndex(df.quarter, freq="Q")
LAST = pd.Period("2026Q2", "Q")
FIRST = pd.Period("2015Q1", "Q")
BASE = pd.Period("2019Q4", "Q")


# ------------------------------------------------------------------ helpers
def wls(y, X, w=None, cluster=None):
    w = np.ones(len(y)) if w is None else w
    sw = np.sqrt(w)
    Xw, yw = X * sw[:, None], y * sw
    b, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    u = yw - Xw @ b
    A = np.linalg.pinv(Xw.T @ Xw)
    n, k = X.shape
    if cluster is None:
        meat = (Xw * u[:, None]).T @ (Xw * u[:, None])
        V = A @ meat @ A * n / (n - k)
    else:
        G = np.unique(cluster)
        meat = np.zeros((k, k))
        for c in G:
            sc = (Xw[cluster == c] * u[cluster == c, None]).sum(0)
            meat += np.outer(sc, sc)
        nG = len(G)
        V = A @ meat @ A * nG / (nG - 1) * (n - 1) / (n - k)
    return b, V


def tsls(y, x, z, W, w):
    """One endogenous regressor, one instrument, HC1 SEs; AR 95% set by grid."""
    ZW = np.column_stack([z, W])
    b1, V1 = wls(x, ZW, w)
    F = b1[0] ** 2 / V1[0, 0]
    xhat = ZW @ b1
    X2 = np.column_stack([xhat, W])
    sw = np.sqrt(w)
    b2, *_ = np.linalg.lstsq(X2 * sw[:, None], y * sw, rcond=None)
    u = (y - np.column_stack([x, W]) @ b2) * sw
    A = np.linalg.inv((X2 * sw[:, None]).T @ (X2 * sw[:, None]))
    n, k = X2.shape
    meat = ((X2 * sw[:, None]) * u[:, None]).T @ ((X2 * sw[:, None]) * u[:, None])
    V2 = A @ meat @ A * n / (n - k)
    bo, Vo = wls(y, np.column_stack([x, W]), w)
    br, Vr = wls(y, ZW, w)
    crit = stats.chi2.ppf(0.95, 1)
    acc = [b0 for b0 in np.linspace(-10, 10, 2001)
           if (lambda r: r[0][0] ** 2 / r[1][0, 0])(wls(y - b0 * x, ZW, w)) < crit]
    lo, hi = (min(acc), max(acc)) if acc else (np.nan, np.nan)
    return dict(b=b2[0], se=np.sqrt(V2[0, 0]), F=F, fs=b1[0], ols=bo[0], ols_se=np.sqrt(Vo[0, 0]),
                rf=br[0], rf_se=np.sqrt(Vr[0, 0]), ar_lo=lo, ar_hi=hi, n=len(y))


def event_study(df, unit, ycol, expo="temp_share2019", weight="emp2019", detrend=False):
    d = df[(df.t >= FIRST) & (df.t <= LAST)].dropna(subset=[ycol]).copy()
    d = d[d[ycol] > 0]
    d["y"] = 100 * np.log(d[ycol])
    # keep units observed in every quarter of the window (balanced)
    nq = d.groupby(unit).t.transform("size")
    d = d[nq == nq.max()].copy()
    # remove each unit's seasonal pattern (2015-19 mean by quarter of year, relative to its 2015-19 mean);
    # MED headcounts are not seasonally adjusted and migrant-reliant industries are highly seasonal
    d["qoy"] = d.t.apply(lambda p: p.quarter)
    pre = d[d.t <= BASE]
    seas = pre.groupby([unit, "qoy"]).y.mean() - pre.groupby(unit).y.mean().reindex(
        pre.groupby([unit, "qoy"]).y.mean().index.get_level_values(0)).values
    d["y"] = d.y - seas.reindex(pd.MultiIndex.from_arrays([d[unit], d.qoy])).values
    if detrend:  # remove each unit's own 2015Q1-2019Q4 linear trend
        d["tt"] = (d.t - FIRST).apply(lambda x: x.n)
        out = []
        for u_, dd in d.groupby(unit):
            pre = dd[(dd.t <= BASE) & np.isfinite(dd.y)]
            if len(pre) < 12:
                continue
            c = np.polyfit(pre.tt.astype(float), pre.y.astype(float), 1)
            dd = dd.copy()
            dd["y"] = dd.y - np.polyval(c, dd.tt)
            out.append(dd)
        d = pd.concat(out)
    periods = sorted(d.t.unique())
    units = sorted(d[unit].unique())
    ev = [p for p in periods if p != BASE]
    E = d[expo].values / 10
    X = [np.ones(len(d))]
    X += [(d[unit] == u_).values.astype(float) for u_ in units[1:]]
    X += [(d.t == p).values.astype(float) for p in periods[1:]]
    X += [(d.t == p).values * E for p in ev]
    X = np.column_stack(X)
    b, V = wls(d.y.values, X, d[weight].values if weight else None, cluster=d[unit].values)
    k0 = X.shape[1] - len(ev)
    return pd.DataFrame({"quarter": [str(p) for p in ev], "b": b[k0:], "se": np.sqrt(np.diag(V)[k0:]),
                         "outcome": ycol, "detrended": detrend, "level": unit,
                         "n_units": len(units)})


def avg4(df, unit, t_end, cols):
    """Average of the 4 quarters ending t_end (removes seasonality from non-adjusted headcounts)."""
    e = pd.Period(t_end, "Q")
    d = df[(df.t > e - 4) & (df.t <= e)]
    return d.groupby(unit)[[c for c in cols if c in d] + ["emp2019"]].mean()


def window(df, unit, t0, t1, cols):
    """Change between the years ending t0 and t1 (4-quarter averages)."""
    a = avg4(df, unit, t0, cols)
    b = avg4(df, unit, t1, cols)
    out = pd.DataFrame(index=a.index)
    base = a.emp2019
    for c in cols:
        if c in ("lci", "gdp", "qes_ahe"):
            out["d_" + c] = 100 * np.log(b[c] / a[c])
        else:
            out["d_" + c] = 100 * (b[c] - a[c]) / base
    return out


log = open(RES / "run_log.txt", "w", encoding="utf-8")


def say(*a):
    msg = " ".join(str(x) for x in a)
    print(msg)
    log.write(msg + "\n")


# ------------------------------------------------------------------ A. event studies
say("=" * 100)
say("A. EVENT STUDIES (b = extra % change vs 2019Q4 per 10 points of 2019 temporary-visa share)")
es = []
for ycol in ["temp", "migrant", "citizen", "total", "lci", "gdp", "qes_ahe"]:
    for det in (False, True):
        es.append(event_study(g, "group", ycol, detrend=det))
for ycol in ["temp", "migrant", "citizen", "total"]:
    for det in (False, True):
        es.append(event_study(s, "ANZSIC2_Code", ycol, detrend=det))
es = pd.concat(es)
es.to_csv(RES / "event_study.csv", index=False)
show = es[es.quarter.isin(["2017Q4", "2018Q4", "2020Q2", "2020Q4", "2021Q4", "2022Q2", "2022Q4",
                           "2023Q4", "2024Q4", "2025Q4"])]
for (lev, det), dd in show.groupby(["level", "detrended"]):
    say(f"\n-- level={lev}, own-trend removed={det}")
    say(dd.assign(cell=dd.b.round(2).astype(str) + " (" + dd.se.round(2).astype(str) + ")")
          .pivot(index="outcome", columns="quarter", values="cell").to_string())

# ------------------------------------------------------------------ B. long differences
say("\n" + "=" * 100)
say("B. LONG DIFFERENCES, 2SLS. b = change in outcome per migrant job (both in % of 2019 employment);")
say("   wages/output: % change per migrant job equal to 1% of the industry's 2019 workforce")
cols = ["citizen", "migrant", "temp", "total", "lci", "gdp", "qes_ahe"]
WINDOWS = {"shut": ("2019Q4", "2022Q2"), "reopen": ("2022Q2", "2024Q2"), "full": ("2019Q4", "2026Q1"),
           "pre": ("2017Q2", "2019Q4"),
           "pre_reopen": ("2020Q2", "2022Q2")}
rows = []


def ld_run(df, unit, label, instr, extra=None, drop=None, trend_adj=False, wname="emp2019", fe=None):
    for win in ("shut", "reopen"):
        t0, t1 = WINDOWS[win]
        d = window(df, unit, t0, t1, [c for c in cols if c in df.columns])
        if trend_adj:
            p0, p1 = WINDOWS["pre"]
            pre = window(df, unit, p0, p1, [c for c in cols if c in df.columns])
            # scale the pre change to the same length as the window
            L = (pd.Period(t1, "Q") - pd.Period(t0, "Q")).n / (pd.Period(p1, "Q") - pd.Period(p0, "Q")).n
            for c in d.columns:
                d[c] = d[c] - L * pre[c]
        x0 = df[df.t == BASE].set_index(unit)
        d = d.join(x0[["emp2019", "temp_share2019", "flow_share2019", "migrant_share2019"]
                      + (["tourism"] if "tourism" in x0 else []) + (["division"] if "division" in x0 else [])])
        if drop is not None:
            d = d[~d.index.isin(drop)]
        z = d[instr[win]].values
        for out in [c for c in ["d_citizen", "d_total", "d_lci", "d_qes_ahe", "d_gdp"] if c in d.columns]:
            if extra and out in extra:
                continue
            dd = d.dropna(subset=[out, "d_migrant"] + (extra or []))
            W = [np.ones(len(dd))]
            if extra:
                W += [dd[e].values for e in extra]
            if fe:
                W += [(dd[fe] == v).values.astype(float) for v in sorted(dd[fe].unique())[1:]]
            r = tsls(dd[out].values, dd.d_migrant.values, dd[instr[win]].values, np.column_stack(W),
                     dd[wname].values if wname else np.ones(len(dd)))
            r.update(spec=label, level=unit, window=win, outcome=out, mean_dM=np.average(dd.d_migrant, weights=dd.emp2019))
            rows.append(r)


INSTR = {"shut": "flow_share2019", "reopen": "temp_share2019", "full": "flow_share2019"}
ld_run(g, "group", "baseline", INSTR)
ld_run(g, "group", "trend-adjusted", INSTR, trend_adj=True)
ld_run(g, "group", "drop tourism industries", INSTR, drop=["GH2", "RS1", "II1"])
ld_run(g, "group", "trend-adj, drop tourism", INSTR, drop=["GH2", "RS1", "II1"], trend_adj=True)
ld_run(g, "group", "control output growth", INSTR, extra=["d_gdp"])
ld_run(g, "group", "unweighted", INSTR, wname=None)
ld_run(g, "group", "drop admin & support (labour hire)", INSTR, drop=["MN2"])
ld_run(g, "group", "temp share as instrument", {"shut": "temp_share2019", "reopen": "temp_share2019", "full": "temp_share2019"})
ld_run(s, "ANZSIC2_Code", "baseline", INSTR)
ld_run(s, "ANZSIC2_Code", "trend-adjusted", INSTR, trend_adj=True)
ld_run(s, "ANZSIC2_Code", "within division", INSTR, fe="division")
ld_run(s, "ANZSIC2_Code", "trend-adj, within division", INSTR, fe="division", trend_adj=True)
ld_run(s, "ANZSIC2_Code", "drop admin services (labour hire)", INSTR, drop=["N72"])
ld_run(s, "ANZSIC2_Code", "drop tourism", INSTR, drop=[c for c in s.ANZSIC2_Code.unique()
                                                       if c[:3] in ("H44", "H45", "I49", "R91", "R92", "R89", "R90")])
ld = pd.DataFrame(rows)
ld = ld[~((ld.spec == "control output growth") & (ld.outcome == "d_gdp"))]
ld.to_csv(RES / "long_differences.csv", index=False)
fmt = ld.assign(cell=ld.b.round(2).astype(str) + " (" + ld.se.round(2).astype(str) + ") F=" + ld.F.round(0).astype(int).astype(str)
                + " [" + ld.ar_lo.round(2).astype(str) + "," + ld.ar_hi.round(2).astype(str) + "]",
                ols_cell=ld.ols.round(2).astype(str))
for (lev, out), dd in fmt.groupby(["level", "outcome"], sort=False):
    say(f"\n-- {lev}: {out}")
    say(dd.pivot(index="spec", columns="window", values="cell").to_string())
    say("   OLS: " + dd.pivot(index="spec", columns="window", values="ols_cell").to_string().replace("\n", "\n        "))
say("\nThe 2019Q4 -> 2026Q1 window is shown only in the industry table: 2019 exposure does not predict the")
say("net migrant change over the full cycle (first-stage F < 5), so there is no IV estimate for it.")
say("\nAverage migrant change (% of 2019 employment, weighted):",
    ld[(ld.spec == "baseline") & (ld.outcome == "d_citizen")][["level", "window", "mean_dM"]].round(2).to_string(index=False))

# ------------------------------------------------------------------ industry table
tab = []
for win, (t0, t1) in WINDOWS.items():
    d = window(g, "group", t0, t1, cols).add_prefix(win + ":")
    tab.append(d)
tab = pd.concat(tab, axis=1).join(g[g.t == BASE].set_index("group")[["label", "emp2019", "temp_share2019", "flow_share2019"]])
tab.sort_values("temp_share2019", ascending=False).to_csv(RES / "industry_windows.csv")
say("\nBy industry (changes in % of 2019 employment; wages = % change in LCI):")
say(tab.sort_values("temp_share2019", ascending=False)[["label", "temp_share2019", "shut:d_migrant", "shut:d_citizen", "shut:d_lci",
    "reopen:d_migrant", "reopen:d_citizen", "reopen:d_lci", "full:d_migrant", "full:d_citizen", "full:d_lci"]].round(1).to_string())

# ------------------------------------------------------------------ C. pre-period placebo
say("\n" + "=" * 100)
say("C. PLACEBO: same regressions on the pre-COVID window 2017Q2 -> 2019Q4 (reduced form on instrument)")
pl = []
for lev, df, unit in (("group", g, "group"), ("subdivision", s, "ANZSIC2_Code")):
    d = window(df, unit, *WINDOWS["pre"], [c for c in cols if c in df.columns])
    d = d.join(df[df.t == BASE].set_index(unit)[["emp2019", "flow_share2019", "temp_share2019"]])
    for out in [c for c in ["d_citizen", "d_migrant", "d_lci"] if c in d.columns]:
        dd = d.dropna(subset=[out])
        for z in ("flow_share2019", "temp_share2019"):
            b, V = wls(dd[out].values, np.column_stack([np.ones(len(dd)), dd[z].values]), dd.emp2019.values)
            pl.append(dict(level=lev, outcome=out, instrument=z, b=b[1], se=np.sqrt(V[1, 1]), n=len(dd)))
pl = pd.DataFrame(pl)
pl.to_csv(RES / "placebo_pre.csv", index=False)
say(pl.round(3).to_string(index=False))
log.close()
