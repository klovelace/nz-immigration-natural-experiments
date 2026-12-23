"""Test V: business closures where migrant workers left; same industry across regions (see ../TEST_PLAN_STU.md addendum)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8"); H = Path(__file__).resolve().parent; ROOT = H.parents[1]; sys.path.insert(0, str(H.parent))
from ivtools import iv
MAP = {"Northland":"Far North,Whangarei,Kaipara","Auckland":"Auckland","Waikato":"Thames-Coromandel,Hauraki,Waikato,Matamata-Piako,Hamilton,Waipa,Otorohanga,South Waikato,Waitomo,Taupo",
"Bay of Plenty":"Western Bay of Plenty,Tauranga,Rotorua,Whakatane,Kawerau,Opotiki","Gisborne":"Gisborne","Hawke's Bay":"Wairoa,Hastings,Napier,Central Hawke's Bay","Taranaki":"New Plymouth,Stratford,South Taranaki",
"Manawatu-Wanganui":"Ruapehu,Wanganui,Rangitikei,Manawatu,Palmerston North,Tararua,Horowhenua","Wellington":"Kapiti Coast,Porirua,Upper Hutt,Lower Hutt,Wellington,Masterton,Carterton,South Wairarapa",
"Tasman":"Tasman","Nelson":"Nelson","Marlborough":"Marlborough","West Coast":"Buller,Grey,Westland","Canterbury":"Kaikoura,Hurunui,Waimakariri,Christchurch,Selwyn,Ashburton,Timaru,Mackenzie,Waimate",
"Otago":"Waitaki,Dunedin,Central Otago,Queenstown-Lakes,Clutha","Southland":"Southland,Gore,Invercargill"}
t2r = {t: r for r, s in MAP.items() for t in s.split(",")}
b = pd.read_csv(ROOT/"raw"/"figurenz_jn"/"business_births_deaths_TA_industry_2001_2025.csv")
b["ta"] = b["Territorial authority Code"].str.replace(r" (District|City|Territory)$", "", regex=True); b["region"] = b.ta.map(t2r)
print("unmapped:", sorted(b[b.region.isna()].ta.unique())); b = b[b.region.notna() & ~b["Industry Code"].isin(["TOTAL","O"])]
assert not b.duplicated(["ta","Year ended February","Industry Code","Event","Measure"]).any()
B = b.pivot_table(index=["region","Industry Code","Year ended February"], columns=["Event","Measure"], values="Value", aggfunc="sum", fill_value=0); B.columns = ["d_emp" if c == ("Death","Employee Count") else "d" if c[0] == "Death" else "b_emp" if c[1].startswith("Emp") else "b" for c in B.columns]
r = pd.read_csv(H.parent/"test_b"/"data"/"region_division_quarterly.csv"); q = r.pivot_table(index=["region","division"], columns="quarter", values="migrant")
E = r[r.quarter == "2019Q4"].set_index(["region","division"])[["emp2019","flow_share2019","temp_share2019"]]
yr = lambda c, ys: B[c].unstack().reindex(columns=ys).fillna(0).mean(axis=1)
qa = lambda e: q[[str(p) for p in pd.period_range(end=e, periods=4, freq="Q")]].mean(axis=1)
def frame(post, base, m0, m1, mn=20):
    d = pd.DataFrame({k: 100*np.log(yr(c, post)/yr(c, base)) for k, c in (("ld","d"),("lb","b"))}).replace([np.inf,-np.inf], np.nan)
    d["base"] = yr("d", base); d["demp"] = yr("d_emp", post)-yr("d_emp", base); d.index.names = ["region","division"]; d = d.join(E, how="inner"); d["demp"] = 100*d.demp/d.emp2019
    d["dM"] = 100*(qa(m1)-qa(m0))/d.emp2019; return d[(d.base >= mn) & (d.emp2019 > 0)].reset_index()
S = frame([2021,2022],[2018,2019,2020],"2019Q4","2022Q1"); O = frame([2023,2024,2025],[2021,2022],"2022Q1","2024Q4"); P = frame([2018,2019,2020],[2015,2016,2017],"2017Q1","2019Q4")
out = []
def go(n, d, y="ld", z="flow_share2019", rf=False, fe=("division","region"), w="base"):
    x = iv(d, y, [z] if rf else ["dM"], None if rf else [z], [], list(fe), "region", w=w); k = z if rf else "dM"
    out.append(dict(test=n, y=y, kind="on 2019 share" if rf else "2SLS", b=x["b"][k], lo=x["ci"][k][0], hi=x["ci"][k][1], p=x["p"][k], F=x.get("F", np.nan), ar=np.round(x.get("ar", (np.nan,)*2), 2), N=x["N"], G=x["G"]))
go("closure (PRIMARY)", S); go("closure", S, rf=True); go("closure openings", S, "lb"); go("closure jobs in closed firms, % of jobs", S, "demp", w="emp2019")
go("closure no tourism industries", S[~S.division.isin(["H","R","I"])]); go("closure no Auckland/Otago", S[~S.region.isin(["Auckland","Otago"])]); go("closure industry effects only", S, fe=("division",)); go("closure unweighted", S, w=None)
go("closure hospitality + admin + farms only", S[S.division.isin(["H","N","A"])])
go("PLACEBO 2018-20 v 2015-17", P, rf=True); go("PLACEBO openings", P, "lb", rf=True); go("reopening", O, z="temp_share2019"); go("reopening", O, z="temp_share2019", rf=True); go("reopening openings", O, "lb", z="temp_share2019")
T = pd.DataFrame(out); T.to_csv(H/"results"/"estimates.csv", index=False); pd.set_option("display.width", 220); print(T.round(3).to_string(index=False))
N = B.groupby(["Industry Code","Year ended February"])[["d","b"]].sum().unstack(); print(N["d"].loc[:, 2015:].assign(chg=lambda t: 100*(t[[2021,2022]].mean(axis=1)/t[[2018,2019,2020]].mean(axis=1)-1)).round(0).to_string()); print("closures all:", B.groupby("Year ended February").d.sum().loc[2014:].to_dict())
rng = np.random.default_rng(3); d = S.dropna(subset=["ld"]).reset_index(drop=True); w = np.sqrt(d.base.to_numpy())[:, None]; D = pd.concat([pd.get_dummies(d[c], dtype=float) for c in ("division","region")], axis=1).to_numpy()*w; U, s, _ = np.linalg.svd(D, full_matrices=False); U = U[:, s > 1e-9]; R = lambda v: v-U@(U.T@v); y = R(d.ld.to_numpy()*w[:, 0]); z = d.flow_share2019.to_numpy(); ix = [np.flatnonzero((d.division == k).to_numpy()) for k in d.division.unique()]
rf = lambda z: (lambda e: (e@y)/(e@e))(R(z*w[:, 0])); k = 0
for _ in range(4000):
    a = z.copy()
    for i in ix: a[i] = z[rng.permutation(i)]
    k += abs(rf(a)) >= abs(rf(z))
print("closure reduced form", round(rf(z), 3), "permutation p, exposure reshuffled across regions within industry:", round((k+1)/4001, 3))
