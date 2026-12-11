"""Test P: separate housing demand from the ability to build.

Two designs, both using shift-share predicted non-NZ arrivals (2013 birthplace shares x national
arrivals by world region, built at SA2 level in Test I):

1. SA2 rents within districts. Rent growth in ~1,900 small areas over four three-year windows
   (2014-17, 2017-20, 2020-23, 2023-26), composition-adjusted (change in the geometric-mean rent of
   the same dwelling type x bedroom cell), regressed on predicted arrivals per 100 residents with
   district x window fixed effects: only areas in the same district at the same time are compared,
   so district-wide shocks (Auckland's market, local policy, the regional cycle) drop out.
   Interaction with the district's pre-period supply constraint.

2. District outcomes and supply constraints. For 66 districts x 4 windows: change in real rents,
   real house prices, new dwellings per 1,000 residents, and (census 2013-18-23) crowding, on
   predicted arrivals, predicted arrivals x constraint, constraint, and window fixed effects.
   Constraints, measured before 2014 (standardised across districts):
     - land share: mean land value / capital value, 2012-13 (high = land is scarce relative to
       structures, the standard sign of binding supply constraints);
     - building response: dwelling consents per new household, 2004-13 (high = supply kept up).

Associations with predicted arrivals (reduced form); not a causal estimate unless the shift-share
assumption holds. Clustered by district.
"""
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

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


WINDOWS = {"2014-17": (2014, 2017), "2017-20": (2017, 2020), "2020-23": (2020, 2023), "2023-26": (2023, 2026)}


def norm(s):
    s = str(s).lower().replace("ā", "a").replace("ē", "e").replace("ī", "i").replace("ō", "o").replace("ū", "u")
    s = re.sub(r"\b(district|city|territory|council)\b", "", s)
    s = re.sub(r"[^a-z]", "", s)
    return "whanganui" if s == "wanganui" else s


# ------------------------------------------------------------------ data
def bonds():
    z = zipfile.ZipFile(ROOT / "raw/tenancy_bonds_sa2/detailed_quarterly_1993_2019.zip")
    old = pd.read_csv(z.open(z.namelist()[0]), encoding="utf-8-sig", low_memory=False)
    new = pd.read_csv(ROOT / "raw/tenancy_bonds_sa2/detailed_quarterly_2020_2026.csv", encoding="utf-8-sig", low_memory=False)
    b = pd.concat([old, new])
    b.columns = ["q", "sa2", "type", "beds", "lodged", "active", "closed", "median", "gmean", "uq", "lq", "lsd"]
    b["year"] = pd.to_datetime(b.q, format="%d/%m/%Y").dt.year
    b = b[(b.year >= 2014) & b.sa2.notna() & (b.sa2 != -99) & (b.type != "ALL") & (b.beds != "ALL")]
    b = b[pd.to_numeric(b.gmean, errors="coerce").notna()].copy()
    b["sa2"] = b.sa2.astype(int)
    b["gmean"] = b.gmean.astype(float)
    b["lodged"] = pd.to_numeric(b.lodged, errors="coerce").fillna(0)
    b["lg"] = np.log(b.gmean)
    # annual, bond-weighted mean of log rent per SA2 x type x beds cell
    g = b.groupby(["sa2", "type", "beds", "year"]).apply(
        lambda d: pd.Series({"lg": np.average(d.lg, weights=d.lodged.clip(lower=1)), "n": d.lodged.sum()}),
        include_groups=False).reset_index()
    return g


def sa2_rent_changes(g):
    rows = []
    for w, (a, b) in WINDOWS.items():
        A = g[g.year == a].set_index(["sa2", "type", "beds"])
        B = g[g.year == b].set_index(["sa2", "type", "beds"])
        j = A.join(B, lsuffix="0", rsuffix="1", how="inner")
        j = j[(j.n0 >= 3) & (j.n1 >= 3)]
        j["d"] = (j.lg1 - j.lg0) * 100
        j["wt"] = np.minimum(j.n0, j.n1)
        s = j.groupby("sa2").apply(lambda d: pd.Series({"dlog_rent": np.average(d.d, weights=d.wt), "bonds": d.wt.sum()}),
                                   include_groups=False).reset_index()
        s["window"] = w
        rows.append(s)
    return pd.concat(rows)


def hud():
    z = zipfile.ZipFile(ROOT / "raw/hud_urban_dev/all_dashboard_data_2026q3.zip")
    t = pd.read_csv(z.open("data_download/TA.csv"))
    t["year"] = pd.to_datetime(t.Date).dt.year
    t["key"] = t.NAME.map(norm)
    ann = t.groupby(["key", "year"])[["Median_SP_Real", "Geomean_Rent_Real", "LV_CV_mean"]].mean().reset_index()
    pc = pd.read_csv(z.open("data_download/Pop_consents.csv"))
    pc["year"] = pd.to_datetime(pc.Date).dt.year
    pc["key"] = pc.TA2013_label.map(norm)
    pc = pc[pd.to_datetime(pc.Date).dt.month == 6]   # New_Households is annual (June); consents are a 12-month rolling sum
    return ann, pc


def crowding():
    c = pd.read_csv(ROOT / "raw/figurenz_crowding/household_bedrooms_TA_counts_extract.csv", encoding="utf-8-sig",
                    usecols=["Census Year", "Territorial authority", "Household composition by number of usual residents",
                             "Number of bedrooms", "Unit", "Value"])
    c.columns = ["year", "ta_name", "comp", "beds", "unit", "v"]
    c = c[c.unit == "Count"]
    words = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight or more": 8}
    m = c.comp.str.extract(r"with (two|three|four|five|six|seven|eight or more) usual residents")[0]
    c["res"] = m.map(words)
    c["nb"] = c.beds.str.extract(r"^(\d)")[0].astype(float)
    c = c.dropna(subset=["res", "nb"])
    c["v"] = pd.to_numeric(c.v, errors="coerce").fillna(0)
    c["crowded"] = (c.res > 2 * c.nb) | ((c.res >= 2) & (c.nb == 0))
    c["ppb"] = c.res / c.nb
    g = c.groupby(["ta_name", "year"]).apply(lambda d: pd.Series({
        "crowded_pct": 100 * d.loc[d.crowded, "v"].sum() / d.v.sum(),
        "persons_per_bedroom": np.average(d.ppb, weights=d.v) if d.v.sum() > 0 else np.nan,
        "hh": d.v.sum()}), include_groups=False).reset_index()
    g["key"] = g.ta_name.map(norm)
    return g


# ------------------------------------------------------------------ regressions
def fit(formula, d, w, cl):
    m = smf.wls(formula, data=d, weights=d[w]).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(d[cl])[0]})
    return m


def coef_rows(m, label, terms, n):
    out = []
    for t in terms:
        if t in m.params:
            b, se = m.params[t], m.bse[t]
            out.append(dict(model=label, term=t, b=b, se=se, lo=b - 1.96 * se, hi=b + 1.96 * se, p=m.pvalues[t], n=n))
    return out


def main():
    rows = []
    e = pd.read_csv(ROOT / "analysis/test_i/data/sa2_exposure.csv")
    e = e[e.pop2013 >= 300].copy()
    long = []
    for w in WINDOWS:
        x = e[["sa2", "ta", "ta_name", "pop2013"]].copy()
        x["expo"] = 100 * e[f"pred_{w}"] / e.pop2013
        x["window"] = w
        long.append(x)
    E = pd.concat(long)
    E["key"] = E.ta_name.map(norm)

    # ---- constraints (district, pre-2014)
    ann, pc = hud()
    lv = ann[ann.year.between(2008, 2014)].groupby("key").LV_CV_mean.mean().rename("land_share")
    resp = pc[pc.year.between(2004, 2013)].groupby("key")[["Consents_lag_RA", "New_Households"]].sum()
    resp = (resp.Consents_lag_RA / resp.New_Households.where(resp.New_Households > 0)).rename("build_resp")
    C = pd.concat([lv, resp], axis=1)
    for c in C.columns:
        C[c + "_z"] = (C[c] - C[c].mean()) / C[c].std()
    pr(f"Constraints: land share for {C.land_share.notna().sum()} districts (mean {C.land_share.mean():.2f}); "
       f"building response for {C.build_resp.notna().sum()} (median {C.build_resp.median():.2f} consents per new household)")
    pr("corr(land share, building response) =", round(C[["land_share", "build_resp"]].corr().iloc[0, 1], 2))
    C.to_csv(OUT / "district_constraints.csv")

    # ---- 1. SA2 rents within districts
    g = bonds()
    R = sa2_rent_changes(g).merge(E, on=["sa2", "window"], how="inner").merge(C, left_on="key", right_index=True, how="left")
    R["ta_w"] = R.ta.astype(str) + "_" + R.window
    R = R[R.bonds >= 10]
    pr("Predicted arrivals per 100 residents by window (SA2 mean, sd):",
       R.groupby("window").expo.agg(["mean", "std"]).round(2).to_dict("index"))
    pr(f"\nSA2 rent panel: {R.sa2.nunique()} SA2s, {len(R)} SA2-windows, {R.ta.nunique()} districts")
    R.to_csv(OUT / "sa2_rent_changes.csv", index=False)
    n = len(R)
    m0 = fit("dlog_rent ~ expo + C(window)", R, "bonds", "ta")
    m1 = fit("dlog_rent ~ expo + C(ta_w)", R, "bonds", "ta")
    rows += coef_rows(m0, "SA2 rents, window FE only", ["expo"], n)
    rows += coef_rows(m1, "SA2 rents, district x window FE", ["expo"], n)
    for c in ["land_share_z", "build_resp_z"]:
        d = R.dropna(subset=[c])
        m = fit(f"dlog_rent ~ expo + expo:{c} + C(ta_w)", d, "bonds", "ta")
        rows += coef_rows(m, f"SA2 rents, district x window FE, x {c}", ["expo", f"expo:{c}"], len(d))
    for w in WINDOWS:
        d = R[R.window == w]
        m = fit("dlog_rent ~ expo + C(ta)", d, "bonds", "ta")
        rows += coef_rows(m, f"SA2 rents, district FE, window {w}", ["expo"], len(d))
    for w in WINDOWS:
        d = R[R.window == w].dropna(subset=["land_share_z"])
        m = fit("dlog_rent ~ expo + expo:land_share_z + C(ta)", d, "bonds", "ta")
        rows += coef_rows(m, f"SA2 rents, district FE, window {w}, x land_share_z", ["expo", "expo:land_share_z"], len(d))
    # within-SA2 design: same area across windows, so identification comes from the national inflow
    # swings (high in 2017-20 and 2023-26, near zero in 2020-23 when the border shut) times fixed shares
    R["n_win"] = R.groupby("sa2").window.transform("nunique")
    S = R[R.n_win >= 2]
    m = fit("dlog_rent ~ expo + C(sa2) + C(ta_w)", S, "bonds", "ta")
    rows += coef_rows(m, "SA2 rents, SA2 FE + district x window FE", ["expo"], len(S))
    d = S.dropna(subset=["land_share_z"])
    m = fit("dlog_rent ~ expo + expo:land_share_z + C(sa2) + C(ta_w)", d, "bonds", "ta")
    rows += coef_rows(m, "SA2 rents, SA2 FE + district x window FE, x land_share_z", ["expo", "expo:land_share_z"], len(d))
    m = fit("dlog_rent ~ expo + C(sa2) + C(ta_w)", S[S.ta_name != "Auckland"], "bonds", "ta")
    rows += coef_rows(m, "SA2 rents, SA2 FE + district x window FE, excl. Auckland", ["expo"], int((S.ta_name != "Auckland").sum()))
    S1 = S.assign(one=1.0)
    m = fit("dlog_rent ~ expo + C(sa2) + C(ta_w)", S1, "one", "ta")
    rows += coef_rows(m, "SA2 rents, SA2 FE + district x window FE, unweighted", ["expo"], len(S1))
    # lead placebo: rent growth in a window on NEXT window's predicted arrivals (should be ~0)
    order = list(WINDOWS)
    nxt = E[["sa2", "window", "expo"]].copy()
    nxt["window"] = nxt.window.map(lambda w: order[order.index(w) - 1] if order.index(w) > 0 else None)
    Ld = R.drop(columns="expo").merge(nxt.dropna(), on=["sa2", "window"])
    Ld = Ld.merge(R[["sa2", "window", "expo"]].rename(columns={"expo": "expo_now"}), on=["sa2", "window"])
    Ld["n_win"] = Ld.groupby("sa2").window.transform("nunique")
    Ld = Ld[Ld.n_win >= 2]
    m = fit("dlog_rent ~ expo + expo_now + C(sa2) + C(ta_w)", Ld, "bonds", "ta")
    rows += coef_rows(m, "Placebo: SA2 rents on NEXT window's arrivals (SA2 FE + district x window FE)", ["expo", "expo_now"], len(Ld))
    noak = R[R.ta_name != "Auckland"]
    m = fit("dlog_rent ~ expo + C(ta_w)", noak, "bonds", "ta")
    rows += coef_rows(m, "SA2 rents, district x window FE, excl. Auckland", ["expo"], len(noak))
    # placebo: 2014-17 rent growth on 2023-26 predicted arrivals (shares are fixed, so this tests pre-trends)
    pl = R[R.window == "2014-17"].drop(columns="expo").merge(E[E.window == "2023-26"][["sa2", "expo"]], on="sa2")
    m = fit("dlog_rent ~ expo + C(ta)", pl, "bonds", "ta")
    rows += coef_rows(m, "Placebo: 2014-17 SA2 rents on 2023-26 arrivals, district FE", ["expo"], len(pl))

    # ---- 2. districts
    ta_e = E.groupby(["key", "window"]).apply(lambda d: pd.Series({
        "expo": 100 * (d.expo * d.pop2013 / 100).sum() / d.pop2013.sum(), "pop": d.pop2013.sum()}),
        include_groups=False).reset_index()
    out = []
    for w, (a, b) in WINDOWS.items():
        A = ann[ann.year == a].set_index("key")
        B = ann[ann.year == b].set_index("key")
        d = pd.DataFrame({"d_price": 100 * np.log(B.Median_SP_Real / A.Median_SP_Real),
                          "d_rent": 100 * np.log(B.Geomean_Rent_Real / A.Geomean_Rent_Real)})
        cons = pc[pc.year.between(a + 1, b)].groupby("key").Consents_lag_RA.sum()   # June-year sums inside the window
        d["consents"] = cons
        d["window"] = w
        out.append(d.reset_index())
    D = pd.concat(out).merge(ta_e, on=["key", "window"]).merge(C, left_on="key", right_index=True, how="left")
    years = D.window.map(lambda w: WINDOWS[w][1] - WINDOWS[w][0])
    D["consents_per1000"] = 1000 * D.consents / D["pop"] / years
    pr(f"\nDistrict panel: {D.key.nunique()} districts x {D.window.nunique()} windows; "
       f"price data for {D.d_price.notna().sum()} district-windows")
    D.to_csv(OUT / "district_changes.csv", index=False)
    for y in ["d_rent", "d_price", "consents_per1000"]:
        d0 = D.dropna(subset=[y, "expo"])
        m = fit(f"{y} ~ expo + C(window)", d0, "pop", "key")
        rows += coef_rows(m, f"District {y}", ["expo"], len(d0))
        m = fit(f"{y} ~ expo + C(window)", d0[d0.key != "auckland"], "pop", "key")
        rows += coef_rows(m, f"District {y}, excl. Auckland", ["expo"], int((d0.key != "auckland").sum()))
        m = fit(f"{y} ~ expo + C(key) + C(window)", d0, "pop", "key")
        rows += coef_rows(m, f"District {y}, district FE", ["expo"], len(d0))
        dx = d0[d0.key != "auckland"]
        m = fit(f"{y} ~ expo + C(key) + C(window)", dx, "pop", "key")
        rows += coef_rows(m, f"District {y}, district FE, excl. Auckland", ["expo"], len(dx))
        m = fit(f"{y} ~ expo + C(key) + C(window)", d0.assign(one=1.0), "one", "key")
        rows += coef_rows(m, f"District {y}, district FE, unweighted", ["expo"], len(d0))
        for c in ["land_share_z", "build_resp_z"]:
            d = D.dropna(subset=[y, "expo", c])
            m = fit(f"{y} ~ expo + expo:{c} + C(key) + C(window)", d, "pop", "key")
            rows += coef_rows(m, f"District {y}, district FE, x {c}", ["expo", f"expo:{c}"], len(d))
            m = fit(f"{y} ~ expo + expo:{c} + {c} + C(window)", d, "pop", "key")
            rows += coef_rows(m, f"District {y}, x {c}", ["expo", f"expo:{c}", c], len(d))

    # ---- 3. crowding, census 2013-18-23
    cr = crowding()
    p = pd.read_csv(ROOT / "analysis/test_a/district_annual.csv")
    p["key"] = p.ta.map(norm)
    ex = []
    for per, (a, b) in {"2013-18": (2014, 2018), "2018-23": (2019, 2023)}.items():
        w = p[p.year.between(a, b)].groupby("key").pred_nonnz_arrivals.sum()
        base = p[p.year == a - 1].set_index("key")["pop"]
        ex.append(pd.DataFrame({"expo": 100 * w / base, "pop": base, "period": per}).reset_index())
    ex = pd.concat(ex)
    cc = []
    for per, (a, b) in {"2013-18": (2013, 2018), "2018-23": (2018, 2023)}.items():
        A = cr[cr.year == a].set_index("key")
        B = cr[cr.year == b].set_index("key")
        cc.append(pd.DataFrame({"d_crowded": B.crowded_pct - A.crowded_pct,
                                "d_ppb": B.persons_per_bedroom - A.persons_per_bedroom, "period": per}).reset_index())
    K = pd.concat(cc).merge(ex, on=["key", "period"]).merge(C, left_on="key", right_index=True, how="left").dropna(subset=["expo"])
    pr(f"\nCrowding panel: {K.key.nunique()} districts x 2 census periods; national crowded share "
       + ", ".join(f"{y}: {100 * cr[cr.year == y].eval('crowded_pct*hh').sum() / cr[cr.year == y].hh.sum() / 100:.1f}%" for y in (2013, 2018, 2023)))
    K.to_csv(OUT / "crowding_changes.csv", index=False)
    for y in ["d_crowded", "d_ppb"]:
        d = K.dropna(subset=[y, "land_share_z"])
        m = fit(f"{y} ~ expo + C(period)", d, "pop", "key")
        rows += coef_rows(m, f"Crowding {y}", ["expo"], len(d))
        m = fit(f"{y} ~ expo + expo:land_share_z + land_share_z + C(period)", d, "pop", "key")
        rows += coef_rows(m, f"Crowding {y}, x land_share_z", ["expo", "expo:land_share_z"], len(d))
        m = fit(f"{y} ~ expo + C(key) + C(period)", d, "pop", "key")
        rows += coef_rows(m, f"Crowding {y}, district FE", ["expo"], len(d))
        m = fit(f"{y} ~ expo + C(key) + C(period)", d[d.key != "auckland"], "pop", "key")
        rows += coef_rows(m, f"Crowding {y}, district FE, excl. Auckland", ["expo"], int((d.key != "auckland").sum()))

    res = pd.DataFrame(rows)
    res.to_csv(OUT / "estimates.csv", index=False)
    pd.set_option("display.width", 250)
    pr("\n" + res.round(3).to_string(index=False))
    (OUT / "run_log.txt").write_text("\n".join(LOG), encoding="utf-8")


if __name__ == "__main__":
    main()
