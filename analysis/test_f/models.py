"""Test F: did industries that lost migrant workers in the 2020-22 border closure substitute capital for labour? (H6)

A. Event study (March years 2013-2025, base YE March 2020):
     y_it = a_i + d_t + sum_k b_k * (E_i/10) * 1[t = k] + e_it
   E_i = 2019 share of employees on visa types that drained during the closure (flow_share2019, %).
   b_k = extra change (log points x100, or pp) in year k for an industry 10 points more exposed.
   Weighted by 2019 employment; SEs clustered by industry.
B. Long differences, 2SLS (one endogenous regressor, one instrument, HC1 SEs, Anderson-Rubin 95% set):
     closure   YE Mar 2020 -> 2022, dMigrant instrumented by flow_share2019
     reopening YE Mar 2022 -> 2025, dMigrant instrumented by temp_share2019
   dMigrant = change in migrant employees as % of 2019 employment. Coefficients are reported per
   1% of the workforce LOST (closure) or GAINED (reopening), so H6 predicts capital > 0 on closure and < 0 on reopening.
   Flows (investment) use the average of the window's years against the average of the two years before it.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
DATA, RES = HERE / "data", HERE / "results"
RES.mkdir(exist_ok=True)
pd.set_option("display.width", 240)
pd.set_option("display.max_rows", 300)
LOG = open(RES / "run_log.txt", "w", encoding="utf-8")
BASE = 2020
TOURISM = {"GH21", "II12", "RS11"}  # accommodation & food, air/rail/water transport, arts & recreation


def say(*a):
    m = " ".join(str(x) for x in a)
    print(m)
    LOG.write(m + "\n")


def wls(y, X, w, cluster=None):
    sw = np.sqrt(w)
    Xw, yw = X * sw[:, None], y * sw
    b, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    u = yw - Xw @ b
    A = np.linalg.pinv(Xw.T @ Xw)
    n, k = X.shape
    if cluster is None:
        meat = (Xw * u[:, None]).T @ (Xw * u[:, None])
        V = A @ meat @ A * n / max(n - k, 1)
    else:
        G = np.unique(cluster)
        meat = np.zeros((k, k))
        for c in G:
            sc = (Xw[cluster == c] * u[cluster == c, None]).sum(0)
            meat += np.outer(sc, sc)
        nG = len(G)
        V = A @ meat @ A * nG / (nG - 1) * (n - 1) / max(n - k, 1)
    return b, V


def tsls(y, x, z, W, w, grid=np.linspace(-30, 30, 6001)):
    ZW = np.column_stack([z, W])
    b1, V1 = wls(x, ZW, w)
    F = b1[0] ** 2 / V1[0, 0]
    X2 = np.column_stack([ZW @ b1, W])
    sw = np.sqrt(w)
    b2, *_ = np.linalg.lstsq(X2 * sw[:, None], y * sw, rcond=None)
    u = (y - np.column_stack([x, W]) @ b2) * sw
    A = np.linalg.inv((X2 * sw[:, None]).T @ (X2 * sw[:, None]))
    n, k = X2.shape
    meat = ((X2 * sw[:, None]) * u[:, None]).T @ ((X2 * sw[:, None]) * u[:, None])
    V2 = A @ meat @ A * n / (n - k)
    br, Vr = wls(y, ZW, w)
    crit = stats.chi2.ppf(0.95, 1)
    acc = [b0 for b0 in grid if (lambda r: r[0][0] ** 2 / r[1][0, 0])(wls(y - b0 * x, ZW, w)) < crit]
    lo, hi = (min(acc), max(acc)) if acc else (np.nan, np.nan)
    if acc and (lo == grid[0] or hi == grid[-1]):
        lo, hi = (-np.inf if lo == grid[0] else lo), (np.inf if hi == grid[-1] else hi)
    return dict(b=b2[0], se=np.sqrt(V2[0, 0]), F=F, rf=br[0], rf_se=np.sqrt(Vr[0, 0]), ar_lo=lo, ar_hi=hi, n=len(y))


def add_outcomes(P):
    P = P.sort_values(["unit", "year"]).copy()
    P["ln_K"] = 100 * np.log(P.K_real)
    P["ln_K_per_worker"] = 100 * np.log(P.K_real / P.emp)
    P["ln_emp"] = 100 * np.log(P.emp)
    P["migrant_pct2019"] = 100 * P.migrant / P.emp2019
    P["ln_gfcf"] = 100 * np.log(P.gfcf)
    P["inv_rate"] = 100 * P.gfcf / P.groupby("unit").K_nom.shift(1)
    P["ln_capex_aes"] = 100 * np.log(P.aes_capex.where(P.aes_capex > 0))
    P["ln_capex_per_worker_aes"] = 100 * np.log((P.aes_capex / P.aes_emp).where(P.aes_capex > 0))
    P["labour_share"] = 100 * P.coe / (P.coe + P.gos)
    P["ln_gdp_per_worker"] = 100 * np.log(P.gdp_nom / P.emp)
    return P


def event_study(D, unit, y, expo="flow_share2019", years=range(2013, 2026)):
    d = D[D.year.isin(years)].dropna(subset=[y]).copy()
    d = d[np.isfinite(d[y])]
    n = d.groupby(unit).year.transform("size")
    d = d[n == n.max()]
    units, yrs = sorted(d[unit].unique()), sorted(d.year.unique())
    ev = [t for t in yrs if t != BASE]
    E = d[expo].values / 10
    X = [np.ones(len(d))] + [(d[unit] == u).values.astype(float) for u in units[1:]]
    X += [(d.year == t).values.astype(float) for t in yrs[1:]] + [(d.year == t).values * E for t in ev]
    X = np.column_stack(X)
    b, V = wls(d[y].values, X, d.emp2019.values, cluster=d[unit].values)
    k0 = X.shape[1] - len(ev)
    return pd.DataFrame({"year": ev, "b": b[k0:], "se": np.sqrt(np.diag(V)[k0:]), "outcome": y, "n_units": len(units)})


def long_diff(D, unit, y, window, flow=False, drop=(), extra_ctrl=None):
    t0, t1, z = {"closure": (2020, 2022, "flow_share2019"), "reopening": (2022, 2025, "temp_share2019"),
                 "placebo": (2017, 2020, "flow_share2019")}[window]
    d = D[~D[unit].isin(drop)].set_index([unit, "year"])
    u = d.reset_index()[unit].unique()
    g = lambda col, yrs: d[col].unstack("year").reindex(u)[list(yrs)].mean(axis=1)
    x = (g("migrant_pct2019", [t1]) - g("migrant_pct2019", [t0]))
    if flow:
        win = range(t0 + 1, t1 + 1)
        pre = range(t0 - 1, t0 + 1)
        dy = g(y, win) - g(y, pre)
    else:
        dy = g(y, [t1]) - g(y, [t0])
    base = d.xs(t0, level="year").reindex(u)
    W = np.ones((len(u), 1))
    if extra_ctrl is not None:
        W = np.column_stack([W, extra_ctrl.reindex(u).values])
    ok = dy.notna().values & x.notna().values & np.isfinite(dy.values)
    r = tsls(dy.values[ok], x.values[ok], base[z].values[ok], W[ok], base.emp2019.values[ok])
    sign = -1 if window in ("closure", "placebo") else 1  # per 1% of workforce lost (closure) / gained (reopening)
    out = dict(outcome=y, window=window, n=r["n"], first_stage_F=r["F"], b=sign * r["b"], se=r["se"],
               ar_lo=sign * (r["ar_hi"] if sign < 0 else r["ar_lo"]), ar_hi=sign * (r["ar_lo"] if sign < 0 else r["ar_hi"]),
               rf_per10=10 * r["rf"], rf_se_per10=10 * r["rf_se"], mean_dx=float(np.average(x.values[ok], weights=base.emp2019.values[ok])))
    return out


# ============================================================ unit level (44 market industries)
P = add_outcomes(pd.read_csv(DATA / "unit_panel.csv"))
M = P[P.market].copy()
say("== Test F: migrant labour and capital (44 market-sector industry groups, YE March)")
say(f"Industries {M.unit.nunique()}; exposure flow_share2019 mean {np.average(M[M.year == 2020].flow_share2019, weights=M[M.year == 2020].emp2019):.1f}%,"
    f" range {M.flow_share2019.min():.1f}-{M.flow_share2019.max():.1f}%")

ES = []
for y in ["migrant_pct2019", "ln_emp", "ln_K", "ln_K_per_worker", "ln_gfcf", "inv_rate", "ln_capex_aes",
          "ln_capex_per_worker_aes", "labour_share", "ln_gdp_per_worker"]:
    e = event_study(M, "unit", y)
    e["level"] = "unit"
    ES.append(e)
    show = e[e.year.isin([2016, 2018, 2019, 2021, 2022, 2023, 2024, 2025])]
    say(f"\nEvent study: {y} (per 10 pp of flow share; base 2020; {e.n_units.iloc[0]} units)")
    say("  " + "  ".join(f"{t}: {b:+6.2f} ({s:.2f})" for t, b, s in zip(show.year, show.b, show.se)))

say("\n== Long differences, 2SLS. b = effect of migrant employment equal to 1% of the 2019 workforce\n"
    "   (closure: per 1% LOST; reopening: per 1% GAINED). rf_per10 = reduced form per 10 pp of instrument.")
LD = []
OUT = [("ln_emp", False), ("ln_K", False), ("ln_K_per_worker", False), ("ln_gfcf", True), ("inv_rate", True),
       ("ln_capex_aes", True), ("ln_capex_per_worker_aes", True), ("labour_share", False), ("ln_gdp_per_worker", False)]
SPECS = {"all market industries": dict(), "excl. tourism-hit industries": dict(drop=TOURISM)}
for spec, kw in SPECS.items():
    for w in ("closure", "reopening", "placebo"):
        for y, flow in OUT:
            if w == "placebo" and y in ("ln_capex_aes", "ln_capex_per_worker_aes") and False:
                continue
            r = long_diff(M, "unit", y, w, flow=flow, **kw)
            r["spec"] = spec
            LD.append(r)
LD = pd.DataFrame(LD)
for spec in SPECS:
    say(f"\n-- {spec}")
    say(LD[LD.spec == spec][["window", "outcome", "n", "first_stage_F", "mean_dx", "b", "se", "ar_lo", "ar_hi", "rf_per10", "rf_se_per10"]]
        .round(2).to_string(index=False))

# ============================================================ productivity statistics (16 measured industries with hours)
Q = pd.read_csv(DATA / "prod_panel.csv").sort_values(["prod_ind", "year"])
Q = Q[Q.hours.notna()].copy()
Q["ln_output_per_hour"] = 100 * np.log(Q.output / Q.hours)
Q["ln_kl_ratio"] = 100 * np.log(Q.kl_ratio)
Q["ln_capital_services"] = 100 * np.log(Q.cap_input)
Q["ln_hours"] = 100 * np.log(Q.hours)
Q["ln_mfp"] = 100 * np.log(Q.mfp)
Q["ln_output"] = 100 * np.log(Q.output)
Q["migrant_pct2019"] = 100 * Q.migrant / Q.emp2019
say(f"\n== Productivity statistics: {Q.prod_ind.nunique()} measured-sector industries")
for y in ["ln_hours", "ln_capital_services", "ln_kl_ratio", "ln_output_per_hour", "ln_mfp", "ln_output"]:
    e = event_study(Q, "prod_ind", y)
    e["level"] = "productivity"
    ES.append(e)
    show = e[e.year.isin([2018, 2019, 2021, 2022, 2023, 2024, 2025])]
    say(f"Event study {y}: " + "  ".join(f"{t}: {b:+6.2f} ({s:.2f})" for t, b, s in zip(show.year, show.b, show.se)))
LDQ = []
for w in ("closure", "reopening", "placebo"):
    for y in ["ln_hours", "ln_capital_services", "ln_kl_ratio", "ln_output_per_hour", "ln_mfp"]:
        r = long_diff(Q, "prod_ind", y, w)
        r["spec"] = "productivity industries"
        LDQ.append(r)
for w in ("closure", "reopening"):
    for y in ["ln_hours", "ln_capital_services", "ln_kl_ratio", "ln_output_per_hour", "ln_mfp", "ln_output"]:
        r = long_diff(Q, "prod_ind", y, w, drop={"Accommodation and Food Services", "Arts and Recreation Services"})
        r["spec"] = "productivity industries excl. tourism-hit"
        LDQ.append(r)
LDQ = pd.DataFrame(LDQ)
say(LDQ[["spec", "window", "outcome", "n", "first_stage_F", "b", "se", "ar_lo", "ar_hi", "rf_per10", "rf_se_per10"]].round(2).to_string(index=False))

# ============================================================ plant, machinery and equipment (13 market high-level industries)
H = pd.read_csv(DATA / "asset_panel.csv").sort_values(["high_ind", "year"])
H = H[H.market].copy()
H["migrant_pct2019"] = 100 * H.migrant / H.emp2019
H["ln_K_plant"] = 100 * np.log(H["K_real|Plant machinery and equipment"])
H["ln_K_plant_per_worker"] = H.ln_K_plant - 100 * np.log(H.emp)
H["ln_gfcf_plant"] = 100 * np.log(H["gfcf|Plant machinery and equipment"])
H["ln_K_intangible"] = 100 * np.log(H["K_real|Intangible Fixed Assets"])
say(f"\n== Plant, machinery and equipment: {H.high_ind.nunique()} market high-level industries")
LDH = []
for y, flow in [("ln_K_plant", False), ("ln_K_plant_per_worker", False), ("ln_gfcf_plant", True), ("ln_K_intangible", False)]:
    e = event_study(H, "high_ind", y)
    e["level"] = "asset"
    ES.append(e)
    show = e[e.year.isin([2018, 2019, 2021, 2022, 2023, 2024, 2025])]
    say(f"Event study {y}: " + "  ".join(f"{t}: {b:+6.2f} ({s:.2f})" for t, b, s in zip(show.year, show.b, show.se)))
    for w in ("closure", "reopening", "placebo"):
        r = long_diff(H, "high_ind", y, w, flow=flow)
        r["spec"] = "high-level by asset"
        LDH.append(r)
LDH = pd.DataFrame(LDH)
say(LDH[["window", "outcome", "n", "first_stage_F", "b", "se", "ar_lo", "ar_hi", "rf_per10", "rf_se_per10"]].round(2).to_string(index=False))

pd.concat(ES).to_csv(RES / "event_study.csv", index=False)
pd.concat([LD, LDQ, LDH]).to_csv(RES / "long_differences.csv", index=False)

# descriptive: most vs least exposed thirds, indexed to 2020
M["third"] = pd.qcut(M.flow_share2019.rank(method="first"), 3, labels=["least", "middle", "most"])
desc = M.groupby(["third", "year"], observed=True)[["K_real", "emp", "migrant", "gfcf", "coe", "gos"]].sum()
for c in ["K_real", "emp", "migrant", "gfcf"]:
    desc[c + "_idx"] = 100 * desc[c] / desc[c].xs(BASE, level="year").reindex(desc.index.get_level_values(0)).values
desc["labour_share"] = 100 * desc.coe / (desc.coe + desc.gos)
desc.reset_index().to_csv(RES / "exposure_thirds.csv", index=False)
say("\nMost vs least exposed third of industries (index, YE Mar 2020 = 100):")
say(desc[["K_real_idx", "emp_idx", "migrant_idx", "gfcf_idx", "labour_share"]].unstack("third").loc[2016:2025].round(1).to_string())
say("Units by third:", M[M.year == BASE].groupby("third", observed=True).unit.apply(list).to_dict())
LOG.close()
