"""Test I, step 1: migrant exposure by general electorate (2014 and 2020 boundaries).

SA2 (2023) census counts of overseas-born by broad birthplace region, 2013/2018/2023 (Stats NZ ArcGIS),
placed in electorates by SA2 centroid. Exposure per election period:
  predicted arrivals = sum_r  [SA2 share of NZ's 2013 stock born in region r]  x  [national non-NZ arrivals
                       from region r during the period]   (shift-share, as Test A but at SA2 level)
  actual census change in overseas-born (2013->2018, 2018->2023), for the first stage.
Outputs data/sa2_exposure.csv, data/electorate_exposure.csv.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.path import Path as MPath

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "raw"
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)

# census broad birthplace (VAR_1_100.. for 2013; +12 for 2018; +24 for 2023) -> arrivals region
BROAD = {101: ("Australia", "Oceania and Antarctica"), 102: ("Pacific Islands", "Oceania and Antarctica"),
         103: ("UK and Ireland", "Europe"), 104: ("Europe excl UK", "Europe"), 105: ("North America", "The Americas"),
         106: ("Asia", "Asia"), 107: ("Middle East and Africa", "Africa and the Middle East"),
         108: ("Other", "The Americas")}
PERIODS = {  # election-to-election windows of arrivals (inclusive months)
    "2014-17": ("2014-10", "2017-09"),
    "2017-20": ("2017-10", "2020-10"),
    "2020-23": ("2020-11", "2023-10"),
    "2023-26": ("2023-11", "2026-09"),  # data end Sep 2026; 2026 election 7 Nov
}


def load_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def census_sa2():
    rows = []
    for part in ["part0", "part2000"]:
        rows += [f["attributes"] for f in load_json(RAW / f"statsnz_census_sa2/census_sa2_birthplace_{part}.json")["features"]]
    c = pd.DataFrame(rows).rename(columns={"SA22023_V1_00": "sa2", "SA22023_V1_00_NAME_ASCII": "sa2_name"})
    out = pd.DataFrame({"sa2": c.sa2, "sa2_name": c.sa2_name})
    for k, yr in enumerate([2013, 2018, 2023]):
        out[f"pop{yr}"] = c[f"VAR_1_{1 + k}"]
        out[f"os{yr}"] = c[f"VAR_1_{86 + 5 * k}"]          # overseas born
        out[f"stated{yr}"] = c[f"VAR_1_{89 + 5 * k}"]      # total stated
        for v, (lab, _) in BROAD.items():
            out[f"b{yr}_{lab}"] = c[f"VAR_1_{v + 12 * k}"]
    num = out.columns.drop(["sa2", "sa2_name"])
    out[num] = out[num].apply(pd.to_numeric, errors="coerce").clip(lower=0)  # confidentialised negatives
    return out


def centroids():
    rows = []
    for part in ["part0", "part2000"]:
        for f in [g for g in load_json(RAW / f"statsnz_census_sa2/sa2_2023_centroids_{part}.json")["features"] if g.get("centroid")]:
            rows.append(dict(sa2=f["attributes"]["SA22023_V1_00"], x=f["centroid"]["x"], y=f["centroid"]["y"]))
    return pd.DataFrame(rows)


def polygons(path, code, name):
    feats = load_json(path)["features"]
    return [(f["attributes"][code], f["attributes"][name], [MPath(np.array(r)) for r in f["geometry"]["rings"]])
            for f in feats if f.get("geometry")]


def assign(pts, polys):
    """Even-odd rule over all rings of each feature (handles holes and multipart)."""
    xy = pts[["x", "y"]].to_numpy()
    out = np.array([None] * len(xy), dtype=object)
    names = np.array([None] * len(xy), dtype=object)
    for code, nm, rings in polys:
        inside = np.zeros(len(xy), dtype=int)
        for r in rings:
            inside += r.contains_points(xy).astype(int)
        hit = (inside % 2 == 1) & (out == None)  # noqa: E711
        out[hit], names[hit] = code, nm
    # unassigned (coastal centroids after generalisation): nearest ring vertex
    miss = np.where(out == None)[0]  # noqa: E711
    for i in miss:
        best, bd = None, np.inf
        for code, nm, rings in polys:
            for r in rings:
                d = np.min(((r.vertices - xy[i]) ** 2).sum(1))
                if d < bd:
                    best, bd = (code, nm), d
        out[i], names[i] = best
    return out, names, len(miss)


def national_arrivals():
    a = pd.read_csv(ROOT / "processed/arrivals_by_region_citizenship_visa_monthly.csv")
    a = a[(a.citizenship == "non-NZ") & (a.region_last_residence != "Not Stated")]
    res = {}
    for p, (s, e) in PERIODS.items():
        x = a[(a.year_month >= s) & (a.year_month <= e)]
        res[p] = x.groupby("region_last_residence").estimate.sum()
        res[p]["_months"] = x.year_month.nunique()
    return pd.DataFrame(res)


def main():
    c = census_sa2()
    cen = centroids()
    c = c.merge(cen, on="sa2", how="inner")
    print(f"SA2s with census + centroid: {len(c)}; pop 2023 {c.pop2023.sum():,.0f}")
    A = national_arrivals()
    print("National non-NZ arrivals by region and period:\n", A.round(0).to_string())

    # shift-share: share of each 2013 birthplace stock, national arrivals by region
    labs = [lab for lab, _ in BROAD.values()]
    stock = c[[f"b2013_{l}" for l in labs]]
    share = stock / stock.sum()
    reg_of = {lab: reg for lab, reg in BROAD.values()}
    # split a region's arrivals across its census groups in proportion to their national 2013 stocks
    natstock = stock.sum()
    natstock.index = labs
    for p in PERIODS:
        pred = np.zeros(len(c))
        for lab in labs:
            reg = reg_of[lab]
            grp = [l for l in labs if reg_of[l] == reg]
            w = natstock[lab] / natstock[grp].sum()
            pred += share[f"b2013_{lab}"].to_numpy() * A.loc[reg, p] * w
        c[f"pred_{p}"] = pred
    c["d_os_13_18"] = c.os2018 - c.os2013
    c["d_os_18_23"] = c.os2023 - c.os2018
    c["d_nz_13_18"] = (c.pop2018 - c.os2018) - (c.pop2013 - c.os2013)
    c["d_nz_18_23"] = (c.pop2023 - c.os2023) - (c.pop2018 - c.os2018)

    for yr in [2014, 2020]:
        polys = polygons(RAW / f"statsnz_boundaries/general_electorates_{yr}_nztm_gen50m.json",
                         f"GED{yr}_V1_00", f"GED{yr}_V1_00_NAME")
        c[f"ged{yr}"], c[f"ged{yr}_name"], nmiss = assign(c, polys)
        print(f"{yr} boundaries: {len(polys)} electorates; {nmiss} SA2 centroids assigned by nearest edge")
    ta = polygons(RAW / "statsnz_boundaries/territorial_authority_2023_nztm_gen50m.json", "TA2023_V1_00", "TA2023_V1_00_NAME")
    c["ta"], c["ta_name"], nmiss = assign(c, ta)
    print(f"TA: {nmiss} by nearest edge")
    c.to_csv(DATA / "sa2_exposure.csv", index=False)

    sumcols = ["pop2013", "pop2018", "pop2023", "os2013", "os2018", "os2023", "d_os_13_18", "d_os_18_23",
               "d_nz_13_18", "d_nz_18_23"] + [f"pred_{p}" for p in PERIODS] + [f"b2013_{l}" for l in labs]
    out = []
    for yr in [2014, 2020]:
        g = c.groupby([f"ged{yr}", f"ged{yr}_name"])[sumcols].sum().reset_index()
        g.columns = ["ged", "ged_name"] + sumcols
        g.insert(0, "boundaries", yr)
        g["auckland"] = c.groupby(f"ged{yr}").apply(lambda d: (d.ta_name == "Auckland").mean() > 0.5).values
        out.append(g)
    e = pd.concat(out, ignore_index=True)
    e.to_csv(DATA / "electorate_exposure.csv", index=False)
    for yr in [2014, 2020]:
        g = e[e.boundaries == yr]
        base = "pop2013" if yr == 2014 else "pop2018"
        p = "2014-17" if yr == 2014 else "2020-23"
        d = "d_os_13_18" if yr == 2014 else "d_os_18_23"
        x = 100 * g[f"pred_{p}"] / g[base]
        z = 100 * g[d] / g[base]
        print(f"\n{yr} boundaries, period {p}: predicted arrivals per 100 residents mean {x.mean():.2f} "
              f"(min {x.min():.2f}, max {x.max():.2f}); census change in overseas-born per 100 mean {z.mean():.2f};"
              f" corr {np.corrcoef(x, z)[0, 1]:.2f}")
        print(g.assign(pred_pc=x, dos_pc=z).sort_values("pred_pc", ascending=False)[["ged_name", "pred_pc", "dos_pc"]]
              .head(5).round(2).to_string(index=False))


if __name__ == "__main__":
    main()
