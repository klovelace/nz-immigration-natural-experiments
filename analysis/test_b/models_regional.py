"""Test B, regional extension.

The industry-level reopening result (local jobs fell about one-for-one in industries that took in the
most migrants) could reflect national industry cycles in the 2023-25 recession rather than displacement.
Region x industry cells let us compare the SAME industry across regions, with industry (division) fixed
effects absorbing every national industry shock. Region-level and HLFS results then ask whether locals
pushed out of one industry found work in another in the same regional labour market.

A. Cell event study:  y_ct = a_c + d_(division,t) + sum_k b_k (E_c/10) 1[t=k],  base 2019Q4
B. Cell long differences, 2SLS (4-quarter averages; closure 2019 -> YE Jun 2022, reopening
   YE Jun 2022 -> YE Jun 2024): dLocal_c = b * dMigrant_c + FE, both as % of the cell's 2019 employment;
   instrument = cell's 2019 working-holiday/student/post-study share (closure) or temporary share
   (reopening). SEs clustered by region (16).
C. Region level (16): dLocal_r on dMigrant_r, controlling for industry mix (the change the region would
   have had if each of its industries followed the rest of the country) and NZ-citizen net migration.
D. HLFS areas (12): unemployment and employment rates.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
RES, DATA = HERE / "results", HERE / "data"
pd.set_option("display.width", 220)
pd.set_option("display.max_rows", 200)

cell = pd.read_csv(DATA / "region_division_quarterly.csv")
reg = pd.read_csv(DATA / "region_quarterly.csv")
hl = pd.read_csv(DATA / "hlfs_region_quarterly.csv")
mig = pd.read_csv(DATA / "region_migration_citizenship_yefeb.csv")
rmap = pd.read_csv(DATA / "region_to_hlfs_area.csv")
for df in (cell, reg, hl):
    df["t"] = pd.PeriodIndex(df.quarter, freq="Q")
cell = cell[cell.emp2019 >= 300].copy()
FIRST, BASE, LAST = pd.Period("2015Q1", "Q"), pd.Period("2019Q4", "Q"), pd.Period("2026Q2", "Q")
WINDOWS = {"shut": ("2019Q4", "2022Q2"), "reopen": ("2022Q2", "2024Q2"), "pre": ("2017Q2", "2019Q4")}
INSTR = {"shut": "flow_share2019", "reopen": "temp_share2019"}
MIGYRS = {"shut": [2021, 2022], "reopen": [2023, 2024]}  # years ended February
log = open(RES / "run_log_regional.txt", "w", encoding="utf-8")


def say(*a):
    msg = " ".join(str(x) for x in a)
    print(msg)
    log.write(msg + "\n")


def wls(y, X, w, cluster=None):
    sw = np.sqrt(w)
    Xw, yw = X * sw[:, None], y * sw
    b, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    u = yw - Xw @ b
    A = np.linalg.pinv(Xw.T @ Xw)
    n, k = X.shape
    k_eff = np.linalg.matrix_rank(Xw)
    if cluster is None:
        g = Xw * u[:, None]
        V = A @ (g.T @ g) @ A * n / (n - k_eff)
    else:
        G = np.unique(cluster)
        meat = np.zeros((k, k))
        for c in G:
            sc = (Xw[cluster == c] * u[cluster == c, None]).sum(0)
            meat += np.outer(sc, sc)
        V = A @ meat @ A * len(G) / (len(G) - 1) * (n - 1) / (n - k_eff)
    return b, V


def tsls(y, x, z, W, w, cluster=None):
    ZW = np.column_stack([z, W])
    b1, V1 = wls(x, ZW, w, cluster)
    F = b1[0] ** 2 / V1[0, 0]
    X2 = np.column_stack([ZW @ b1, W])
    sw = np.sqrt(w)
    b2, *_ = np.linalg.lstsq(X2 * sw[:, None], y * sw, rcond=None)
    u = (y - np.column_stack([x, W]) @ b2) * sw
    Xw = X2 * sw[:, None]
    A = np.linalg.pinv(Xw.T @ Xw)
    n, k = X2.shape
    k_eff = np.linalg.matrix_rank(Xw)
    if cluster is None:
        g = Xw * u[:, None]
        V2 = A @ (g.T @ g) @ A * n / (n - k_eff)
    else:
        G = np.unique(cluster)
        meat = np.zeros((k, k))
        for c in G:
            sc = (Xw[cluster == c] * u[cluster == c, None]).sum(0)
            meat += np.outer(sc, sc)
        V2 = A @ meat @ A * len(G) / (len(G) - 1) * (n - 1) / (n - k_eff)
    bo, Vo = wls(y, np.column_stack([x, W]), w, cluster)
    crit = stats.chi2.ppf(0.95, 1)
    acc = []
    for b0 in np.linspace(-6, 6, 1201):
        g_, Vg = wls(y - b0 * x, ZW, w, cluster)
        if g_[0] ** 2 / Vg[0, 0] < crit:
            acc.append(b0)
    lo, hi = (min(acc), max(acc)) if acc else (np.nan, np.nan)
    return dict(b=b2[0], se=np.sqrt(V2[0, 0]), F=F, fs=b1[0], ols=bo[0], ols_se=np.sqrt(Vo[0, 0]),
                ar_lo=lo, ar_hi=hi, n=len(y))


def avg4(df, unit, t_end, cols):
    e = pd.Period(t_end, "Q")
    d = df[(df.t > e - 4) & (df.t <= e)]
    return d.groupby(unit)[cols].mean()


def window(df, unit, win, cols, rates=()):
    t0, t1 = WINDOWS[win]
    a, b = avg4(df, unit, t0, cols + list(rates)), avg4(df, unit, t1, cols + list(rates))
    base = df[df.t == BASE].set_index(unit).emp2019 if "emp2019" in df else None
    out = pd.DataFrame(index=a.index)
    for c in cols:
        out["d_" + c] = 100 * (b[c] - a[c]) / base
    for c in rates:
        out["d_" + c] = b[c] - a[c]
    return out


fmt = lambda r: f"{r['b']:+.2f} ({r['se']:.2f}) F={r['F']:.0f} [{r['ar_lo']:+.2f},{r['ar_hi']:+.2f}]  OLS {r['ols']:+.2f}"
cols = ["citizen", "migrant", "total"]

# ------------------------------------------------------------------ A. cell event study
say("=" * 100)
say("A. CELL EVENT STUDY (region x division, cell FE + division x quarter FE; b per 10 points of 2019 temporary share)")
es_rows = []
for ycol in ["migrant", "citizen", "total"]:
    d = cell[(cell.t >= FIRST) & (cell.t <= LAST) & (cell[ycol] > 0)].copy()
    nq = d.groupby("cell").t.transform("size")
    d = d[nq == nq.max()].copy()
    d["y"] = 100 * np.log(d[ycol])
    d["qoy"] = d.t.apply(lambda p: p.quarter)
    pre = d[d.t <= BASE]
    s1 = pre.groupby(["cell", "qoy"]).y.mean()
    s0 = pre.groupby("cell").y.mean()
    seas = s1 - s0.reindex(s1.index.get_level_values(0)).values
    d["y"] = d.y - seas.reindex(pd.MultiIndex.from_arrays([d.cell, d.qoy])).values
    # absorb cell FE by within-cell demeaning, then division x quarter FE by dummies on demeaned data
    periods = sorted(d.t.unique())
    ev = [p for p in periods if p != BASE]
    E = d.temp_share2019.values / 10
    X = [(d.t == p).values * E for p in ev]
    dq = d.division + "_" + d.t.astype(str)
    D = pd.get_dummies(dq).values.astype(float)
    X = np.column_stack(X + [D])
    w = d.emp2019.values
    # within-cell transformation (weighted)
    cid = d.cell.values
    def demean(M):
        M = np.asarray(M, float)
        df_ = pd.DataFrame(M.reshape(len(M), -1))
        return (df_ - df_.groupby(cid).transform("mean")).values
    yd, Xd = demean(d.y.values).ravel(), demean(X)
    keep = np.abs(Xd).sum(0) > 1e-10
    Xd = Xd[:, keep]
    b, V = wls(yd, Xd, w, cluster=d.region.values)
    k = len(ev)
    es_rows.append(pd.DataFrame({"quarter": [str(p) for p in ev], "b": b[:k], "se": np.sqrt(np.diag(V)[:k]),
                                 "outcome": ycol, "n_cells": d.cell.nunique()}))
es = pd.concat(es_rows)
es.to_csv(RES / "regional_event_study.csv", index=False)
sh = es[es.quarter.isin(["2018Q4", "2020Q4", "2021Q4", "2022Q2", "2022Q4", "2023Q4", "2024Q4", "2025Q4", "2026Q2"])]
say(sh.assign(c=sh.b.round(2).astype(str) + " (" + sh.se.round(2).astype(str) + ")")
      .pivot(index="outcome", columns="quarter", values="c").to_string())

# ------------------------------------------------------------------ B. cell long differences
say("\n" + "=" * 100)
say("B. CELL LONG DIFFERENCES, 2SLS (local jobs per migrant job; SEs clustered by region)")
rows = []
for win in ("shut", "reopen"):
    d = window(cell, "cell", win, cols)
    pre = window(cell, "cell", "pre", cols)
    base = cell[cell.t == BASE].set_index("cell")[["region", "division", "emp2019", "flow_share2019", "temp_share2019"]]
    d = d.join(base)
    L = 10 / 10  # pre window is 10 quarters; closure window 10 quarters, reopening 8
    Lr = {"shut": 1.0, "reopen": 0.8}[win]
    for c in cols:
        d["ta_" + c] = d["d_" + c] - Lr * pre["d_" + c]
    specs = [("no fixed effects", [], "d_", None, False),
             ("industry FE", ["division"], "d_", None, False),
             ("industry + region FE", ["division", "region"], "d_", None, False),
             ("industry FE, net of 2017-19 trend", ["division"], "ta_", None, False),
             ("industry + region FE, net of trend", ["division", "region"], "ta_", None, False),
             ("industry FE, excluding Auckland", ["division"], "d_", "Auckland", False),
             ("industry FE, unweighted", ["division"], "d_", None, True)]
    for name, fes, pref, drop, unw in specs:
        dd = d[d.region != drop] if drop else d
        dd = dd.dropna(subset=[pref + "citizen", pref + "migrant"])
        W = [np.ones(len(dd))]
        for f in fes:
            W += [(dd[f] == v_).values.astype(float) for v_ in sorted(dd[f].unique())[1:]]
        W = np.column_stack(W)
        for out in ("citizen", "total"):
            r = tsls(dd[pref + out].values, dd[pref + "migrant"].values, dd[INSTR[win]].values, W,
                     np.ones(len(dd)) if unw else dd.emp2019.values, cluster=dd.region.values)
            r.update(spec=name, window=win, outcome=out, level="region x division")
            rows.append(r)
cl = pd.DataFrame(rows)
for out in ("citizen", "total"):
    say(f"\n-- outcome: {out} employees per migrant job")
    x = cl[cl.outcome == out]
    say(x.assign(c=x.apply(fmt, axis=1)).pivot(index="spec", columns="window", values="c").to_string())

# ------------------------------------------------------------------ C. region level
say("\n" + "=" * 100)
say("C. REGION LEVEL (16 regions; HC1). Industry-mix control = region's predicted local change if each industry")
say("   followed the rest of the country; emigration = NZ-citizen net migration over the window (% of 2019 employment).")


def industry_mix(win, unit_col, units_of_cell):
    """Predicted % change in locals for each unit from leave-unit-out national industry changes."""
    t0, t1 = WINDOWS[win]
    c = cell.copy()
    c["unit"] = c[unit_col].map(units_of_cell) if units_of_cell is not None else c[unit_col]
    a = avg4(c, ["unit", "division"], t0, ["citizen"]).rename(columns={"citizen": "c0"})
    b = avg4(c, ["unit", "division"], t1, ["citizen"]).rename(columns={"citizen": "c1"})
    e = c[c.t == BASE].groupby(["unit", "division"]).emp2019.sum().rename("e")
    ab = a.join(b).join(e).reset_index()
    tot = ab.groupby("division")[["c0", "c1", "e"]].sum()
    out = {}
    for u, g in ab.groupby("unit"):
        rest = tot.loc[g.division] - g.set_index("division")[["c0", "c1", "e"]]
        rate = (rest.c1 - rest.c0) / rest.e
        out[u] = 100 * (g.set_index("division").e * rate).sum() / g.e.sum()
    return pd.Series(out)


rrows = []
for win in ("shut", "reopen"):
    d = window(reg, "region", win, cols).join(reg[reg.t == BASE].set_index("region")[["emp2019", "flow_share2019", "temp_share2019"]])
    d["mix"] = industry_mix(win, "region", None)
    em = mig[mig.ye_feb.isin(MIGYRS[win])].groupby("region").net_nz.sum()
    d["emig"] = 100 * em / d.emp2019
    for name, ctrl in (("no controls", []), ("industry mix", ["mix"]), ("industry mix + NZ-citizen migration", ["mix", "emig"])):
        W = np.column_stack([np.ones(len(d))] + [d[c].values for c in ctrl])
        for out in ("citizen", "total"):
            r = tsls(d["d_" + out].values, d.d_migrant.values, d[INSTR[win]].values, W, d.emp2019.values)
            r.update(spec=name, window=win, outcome=out, level="region")
            rrows.append(r)
    d.round(3).to_csv(RES / f"region_windows_{win}.csv")
rr = pd.DataFrame(rrows)
for out in ("citizen", "total"):
    say(f"\n-- outcome: {out} employees per migrant job")
    x = rr[rr.outcome == out]
    say(x.assign(c=x.apply(fmt, axis=1)).pivot(index="spec", columns="window", values="c").to_string())

# ------------------------------------------------------------------ D. HLFS areas
say("\n" + "=" * 100)
say("D. HLFS AREAS (12): change in unemployment / employment rate (percentage points) per migrant job equal to")
say("   1% of the area's 2019 employment. HC1.")
area_of = dict(zip(rmap.region, rmap.hlfs_area))
ra = reg.copy()
ra["area"] = ra.region.map(area_of)
ar = ra.groupby(["area", "t"])[["citizen", "migrant", "total", "temp", "temp_flow"]].sum().reset_index()
b19 = ar[ar.t.astype(str).str[:4] == "2019"].groupby("area")[["total", "temp", "temp_flow"]].mean()
ar = ar.merge(pd.DataFrame({"emp2019": b19.total, "temp_share2019": 100 * b19.temp / b19.total,
                            "flow_share2019": 100 * b19.temp_flow / b19.total}), left_on="area", right_index=True)
ar = ar.merge(hl[["area", "t", "urate", "erate"]], on=["area", "t"], how="left")
hrows = []
for win in ("shut", "reopen"):
    d = window(ar, "area", win, cols, rates=("urate", "erate"))
    d = d.join(ar[ar.t == BASE].set_index("area")[["emp2019", "flow_share2019", "temp_share2019"]])
    d["mix"] = industry_mix(win, "region", area_of)
    em = mig[mig.ye_feb.isin(MIGYRS[win])].assign(area=lambda x: x.region.map(area_of)).groupby("area").net_nz.sum()
    d["emig"] = 100 * em / d.emp2019
    for name, ctrl in (("no controls", []), ("industry mix", ["mix"]), ("industry mix + NZ-citizen migration", ["mix", "emig"])):
        W = np.column_stack([np.ones(len(d))] + [d[c].values for c in ctrl])
        for out in ("urate", "erate", "citizen"):
            r = tsls(d["d_" + out].values, d.d_migrant.values, d[INSTR[win]].values, W, d.emp2019.values)
            r.update(spec=name, window=win, outcome=out, level="HLFS area")
            hrows.append(r)
    d.round(3).to_csv(RES / f"hlfs_area_windows_{win}.csv")
hr = pd.DataFrame(hrows)
for out in ("urate", "erate", "citizen"):
    say(f"\n-- outcome: {out}")
    x = hr[hr.outcome == out]
    say(x.assign(c=x.apply(fmt, axis=1)).pivot(index="spec", columns="window", values="c").to_string())

pd.concat([cl, rr, hr]).to_csv(RES / "regional_long_differences.csv", index=False)

# ------------------------------------------------------------------ placebo
say("\n" + "=" * 100)
say("PLACEBO (2017Q2 -> 2019Q4): cell local-employment change on 2019 exposure, industry FE, clustered by region")
d = window(cell, "cell", "pre", cols).join(cell[cell.t == BASE].set_index("cell")[["region", "division", "emp2019", "flow_share2019", "temp_share2019"]])
for z in ("flow_share2019", "temp_share2019"):
    W = np.column_stack([d[z].values, np.ones(len(d))] + [(d.division == v_).values.astype(float) for v_ in sorted(d.division.unique())[1:]])
    b, V = wls(d.d_citizen.values, W, d.emp2019.values, cluster=d.region.values)
    say(f"  {z}: {b[0]:+.3f} ({np.sqrt(V[0, 0]):.3f})")
log.close()
