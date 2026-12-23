"""Test U: prices, real sales and profit margins when migrant workers leave (see ../TEST_PLAN_STU.md)."""
import ast, io, sys, zipfile
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
sys.stdout.reconfigure(encoding="utf-8"); pd.set_option("display.width", 220)
H = Path(__file__).resolve().parent; ROOT = H.parents[1]
# reuse Test B's estimator exactly, without running its script
src = (H.parent/"test_b"/"models.py").read_text(encoding="utf-8")
for n in ast.parse(src).body:
    if isinstance(n, ast.FunctionDef) and n.name in ("wls", "tsls"): exec(ast.get_source_segment(src, n))
g = pd.read_csv(H.parent/"test_b"/"data"/"group_quarterly.csv")
def rd(f):
    z = zipfile.ZipFile(ROOT/"raw"/"statsnz_business"/f"{f}.zip"); d = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])), dtype=str)
    d["v"] = pd.to_numeric(d.Data_value); p = d.Period.str.split(".", expand=True)
    d["quarter"] = p[0] + "Q" + (p[1].str.ljust(2, "0").astype(int)//3).astype(str); return d
names = dict(zip(["Agriculture","Forestry and Logging","Fishing, Aquaculture and Agriculture, Forestry and Fishing Support Services","Mining",
 "Food, Beverage and Tobacco Product Manufacturing","Textile, Leather, Clothing and Footwear Manufacturing","Wood and Paper Products Manufacturing","Printing",
 "Petroleum, Chemical, Polymer and Rubber Product Manufacturing","Non-Metallic Mineral Product Manufacturing","Metal Product Manufacturing",
 "Transport Equipment, Machinery and Equipment Manufacturing","Furniture and Other Manufacturing","Electricity, Gas, Water and Waste Services","Construction",
 "Wholesale Trade","Retail Trade","Accommodation and Food Services","Transport, Postal and Warehousing","Information Media and Telecommunications",
 "Financial and Insurance Services","Rental, Hiring and Real Estate Services","Professional, Scientific and Technical Services","Administrative and Support Services",
 "Education and Training","Health Care and Social Assistance","Arts and Recreation Services","Other Services"], g.group.drop_duplicates()))
P = rd("business-price-indexes-september-2026-quarter"); F = rd("business-financial-data-september-2026-quarter")
def ppi(k):
    d = P[P.Group.str.startswith(f"{k} (ANZSIC06) - NZSIOC level 2, Base")]; d = d.assign(group=d.Series_title_1.map(names)).dropna(subset=["group"])
    return d.set_index(["group","quarter"]).v
def bfd(k):
    d = F[(F.Group.str.contains("Level 2")) & (F.Series_title_1 == k) & (F.Series_title_4 == "Unadjusted")]
    d = d.assign(group=d.Series_title_2.map(names)).dropna(subset=["group"]); return d.set_index(["group","quarter"]).v
D = g.set_index(["group","quarter"])
for c, s in dict(pout=ppi("Outputs"), pin=ppi("Inputs"), sales=bfd("Sales (operating income)"), profit=bfd("Operating profit")).items():
    assert s.index.is_unique, c; D[c] = s
D["rsales"] = D.sales/D.pout; D = D.reset_index(); D["t"] = pd.PeriodIndex(D.quarter, freq="Q")
D.to_csv(H/"results"/"panel.csv", index=False)
meta = D[D.quarter == "2019Q4"].set_index("group")[["label","emp2019","temp_share2019","flow_share2019"]]
def a4(e):
    e = pd.Period(e, "Q"); d = D[(D.t > e-4) & (D.t <= e)]; c = ["pout","pin","sales","rsales","profit","migrant","lci"]
    return d.groupby("group")[c].mean().where(d.groupby("group")[c].count() == 4)
W = dict(pre=("2017Q2","2019Q4"), shut=("2019Q4","2022Q2"), reopen=("2022Q2","2024Q2"))
def win(w):
    a, b = map(a4, W[w]); o = pd.DataFrame({c: 100*np.log(b[c]/a[c]) for c in ["pout","pin","rsales","sales","lci"]})
    o["margin"] = 100*(b.profit/b.sales - a.profit/a.sales); o = o.join(meta); o["dM"] = 100*(b.migrant-a.migrant)/o.emp2019; return o
Z = dict(shut="flow_share2019", reopen="temp_share2019"); tour = ["GH2","RS1","II1"]; rows = []
def perm(y, z, X, ww, t0, B=4000):
    sw = np.sqrt(ww)[:, None]; Q = np.linalg.qr(X*sw)[0]; res = lambda A: A - Q@(Q.T@A); rng = np.random.default_rng(1)
    def tv(ZZ):
        e = res(ZZ*sw); yy = res(y[:, None]*sw); b = (e*yy).sum(0)/(e**2).sum(0); u = yy - e*b
        n, q = len(y), X.shape[1]+1; return np.abs(b)/np.sqrt((e**2*u**2).sum(0)/(e**2).sum(0)**2*n/(n-q))
    assert abs(tv(z[:, None])[0]-t0) < 1e-6; return (1+(tv(np.column_stack([rng.permutation(z) for _ in range(B)])) >= t0).sum())/(B+1)
def ratio(e, z):  # just-identified 2SLS point estimate = weighted cov(z,y)/cov(z,x)
    v = np.cov(np.vstack([e[z], e.pout, e.dM]), aweights=e.emp2019); return v[0,1]/v[0,2]
def run(w, y, spec, drop=(), extra=(), adj=False, wt=True):
    d = win(w).drop(index=list(drop))
    if adj: p = win("pre"); d[y] = d[y] - p[y]*(8 if w == "reopen" else 10)/10; d["dM"] = d.dM - p.dM*(8 if w == "reopen" else 10)/10
    d = d.dropna(subset=[y,"dM",*extra]); X = np.column_stack([np.ones(len(d))]+[d[e].values for e in extra])
    ww = d.emp2019.values if wt else np.ones(len(d)); z = d[Z[w]].values; r = tsls(d[y].values, d.dM.values, z, X, ww)
    # permutation p-value: reshuffle exposure across industries 4,000 times, compare HC1 t-statistics (vectorised)
    t0 = abs(r["rf"]/r["rf_se"]); k = perm(d[y].values, z, X, ww, t0)
    rows.append(dict(window=w, outcome=y, spec=spec, n=r["n"], b=r["b"], ar_lo=r["ar_lo"], ar_hi=r["ar_hi"], F=r["F"], rf=r["rf"], p_rf=2*stats.t.sf(t0, len(d)-X.shape[1]-1), p_perm=k))
for w in ("shut","reopen"):
    for y in ("pout","rsales","margin","pin"): run(w, y, "baseline")
    run(w, "pout", "control input prices", extra=["pin"]); run(w, "pout", "trend-adjusted", adj=True); run(w, "pout", "unweighted", wt=False)
    for y in ("pout","rsales"):
        run(w, y, "drop accommodation & food", drop=["GH2"]); run(w, y, "drop tourism industries", drop=tour)
    run(w, "pout", "drop tourism, control input prices", drop=tour, extra=["pin"])
R = pd.DataFrame(rows); R.to_csv(H/"results"/"estimates.csv", index=False); print(R.round(3).to_string(index=False))
print("\nPLACEBO 2017Q2->2019Q4: outcome on 2019 share"); pl = []
for y in ("pout","rsales","margin"):
    for z in ("flow_share2019","temp_share2019"):
        d = win("pre").dropna(subset=[y]); b, V = wls(d[y].values, np.column_stack([d[z], np.ones(len(d))]), d.emp2019.values); pl.append(dict(outcome=y, z=z, b=b[0], se=V[0,0]**.5, p=2*stats.t.sf(abs(b[0]/V[0,0]**.5), len(d)-2), n=len(d)))
print(pd.DataFrame(pl).round(3).to_string(index=False)); pd.DataFrame(pl).to_csv(H/"results"/"placebo.csv", index=False)
print("\nLEAVE-ONE-OUT price coefficient")
for w in ("shut","reopen"):
    d = win(w).dropna(subset=["pout","dM"]); L = {meta.label[u]: ratio(d.drop(index=u), Z[w]) for u in d.index}
    L = pd.Series(L).sort_values(); print(w, L.head(3).round(2).to_dict(), L.tail(3).round(2).to_dict())
print(win("shut").sort_values("flow_share2019", ascending=False).round(1).to_string())
