"""Test T: do residents born in a country go with more trade with it? (see ../TEST_PLAN_STU.md)"""
import io, json, sys, zipfile
from pathlib import Path
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8"); pd.set_option("display.width", 200)
H = Path(__file__).resolve().parent; ROOT = H.parents[1]; sys.path.insert(0, str(H.parent))
from ivtools import iv
U = ROOT/"raw"/"un_comtrade"; A = json.loads((U/"partnerAreas.json").read_text(encoding="utf-8-sig"))["results"]
iso = {int(a["id"]): a.get("PartnerCodeIsoAlpha3") for a in A if str(a["id"]).lstrip("-").isdigit()}
t = []
for f in "XM":
    for y in range(2007, 2025):  # every year the 3-year averages use
        p = U/f"nz_{f}_{y}.json"; assert p.exists(), f"{p.name} missing: run test_t/fetch_trade.py first"
        t += [(f, y, iso.get(r["partnerCode"]), r["primaryValue"]) for r in json.loads(p.read_text())["data"]]
T = pd.DataFrame(t, columns="flow year iso v".split()).dropna(); assert not T.duplicated(["flow","year","iso"]).any(); T = T.set_index(["flow","iso","year"]).v
z = ROOT/"raw"/"wdi_gdppc.zip"
zz = zipfile.ZipFile(z); G = pd.read_csv(io.BytesIO(zz.read(next(n for n in zz.namelist() if n.startswith("API_")))), skiprows=4).set_index("Country Code")
c = pd.read_csv(ROOT/"raw"/"figurenz_district"/"census_birthplace_age_TA_2013_2018_2023.csv", dtype=str)
c = c[(c["Territorial authority"] == "New Zealand") & (c["Age group"] == "total") & (c.Unit == "Count")]; c["n"] = pd.to_numeric(c.Value)
S = c.pivot_table(index="Birthplace", columns="Year", values="n", aggfunc="first")
M = dict(Australia="AUS",Fiji="FJI",Samoa="WSM",Tonga="TON",Vanuatu="VUT",Kiribati="KIR",Tuvalu="TUV",Germany="DEU",Netherlands="NLD",UK="GBR",Ireland="IRL",France="FRA",Switzerland="CHE",Sweden="SWE",Denmark="DNK",Austria="AUT",Belgium="BEL",Russia="RUS",Italy="ITA",Czechia="CZE",Poland="POL",Romania="ROU",Ukraine="UKR",Croatia="HRV",Spain="ESP",Hungary="HUN",Serbia="SRB",Greece="GRC",Iraq="IRQ",Iran="IRN",Egypt="EGY",UAE="ARE",Israel="ISR",Philippines="PHL",Malaysia="MYS",Thailand="THA",Vietnam="VNM",Cambodia="KHM",Indonesia="IDN",Singapore="SGP",Myanmar="MMR",Zambia="ZMB",China="CHN",Japan="JPN",India="IND",Pakistan="PAK",Nepal="NPL",Bangladesh="BGD",USA="USA",Canada="CAN",Brazil="BRA",Chile="CHL",Argentina="ARG",Colombia="COL",Mexico="MEX",Zimbabwe="ZWE",Kenya="KEN",Ethiopia="ETH")
M.update({"South Korea":"KOR","Hong Kong":"HKG","Sri Lanka":"LKA","South Africa":"ZAF","Saudi Arabia":"SAU","Papua New Guinea":"PNG","Solomon Islands":"SLB","Türkiye":"TUR"})
def tr(f, i, y): 
    v = [T.get((f, i, k), 0) for k in (y-1, y, y+1)]; return np.log(np.mean(v)) if min(v) > 0 else np.nan
R = []
for b, i in M.items():
    for a, e in ((2013,2018),(2018,2023)):
        if b not in S.index or i not in G.index: continue
        s0, s1 = S.loc[b, str(a)], S.loc[b, str(e)]
        R.append(dict(iso=i, per=a, s0=s0, dS=np.log(s1/s0) if s0 >= 100 else np.nan, dX=tr("X",i,e)-tr("X",i,a), dM=tr("M",i,e)-tr("M",i,a), dG=np.log(G.loc[i,str(e)]/G.loc[i,str(a)]),
            pX=tr("X",i,a)-tr("X",i,a-5), pM=tr("M",i,a)-tr("M",i,a-5), pG=np.log(G.loc[i,str(a)]/G.loc[i,str(a-5)]), v0=np.exp(tr("X",i,a)), m0=np.exp(tr("M",i,a))))
d = pd.DataFrame(R); d["one"] = 1; d.to_csv(H/"results"/"panel.csv", index=False); print(len(d), d[["dS","dX","dM","dG"]].describe().round(2).to_string())
out = []
def go(n, y, q, ctrl=("dG",), w=None, fe=("per",)):
    q = q.replace([np.inf,-np.inf], np.nan).dropna(subset=[y,"dS",*ctrl]); r = iv(q, y, ["dS"], None, list(ctrl), list(fe), "iso", w=w); out.append(dict(test=n, outcome=y, b=r["b"]["dS"], se=r["se"]["dS"], p=r["p"]["dS"], lo=r["ci"]["dS"][0], hi=r["ci"]["dS"][1], N=r["N"], G=r["G"]))
for y, v in (("dX","v0"),("dM","m0")):
    go("main", y, d); go("500+ migrants", y, d[d.s0 >= 500]); go("trade over $10m", y, d[d[v] > 1e7]); go("2013-18", y, d[d.per == 2013]); go("2018-23", y, d[d.per == 2018])
    go("country FE", y, d, fe=("per","iso")); d["w"] = np.sqrt(d.s0); go("weighted sqrt stock", y, d, w="w")
for y in ("pX","pM"): go("PLACEBO: earlier trade growth", y, d, ("pG",))
O = pd.DataFrame(out); O.to_csv(H/"results"/"estimates.csv", index=False); print(O.round(3).to_string(index=False))
