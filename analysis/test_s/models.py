"""Test S: international students and domestic enrolment by field x level, 2016-2025 (see ../TEST_PLAN_STU.md)."""
import sys
from pathlib import Path
import numpy as np, openpyxl, pandas as pd
from scipy import stats
sys.stdout.reconfigure(encoding="utf-8"); pd.set_option("display.width", 200)
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
from ivtools import iv
R = list(openpyxl.load_workbook(H.parents[1]/"raw"/"educationcounts"/"Provider-based-enrolments-predominant-field-of-study.xlsx", read_only=True)["FOS_ENR.2"].iter_rows(values_only=True))
h = next(i for i, r in enumerate(R) if "Domestic" in r); lev = who = None; cols = {}
for c in range(2, len(R[h])):
    lev = R[h-1][c] or lev; who = R[h][c] or who; y = R[h+1][c]
    if y and str(y).isdigit(): cols[c] = (str(lev).replace("\n"," "), who, int(y))
rows, broad = [], None
for r in R[h+2:]:
    n = next((x for x in r[:3] if isinstance(x, str)), None)
    if not n: continue
    tot = n.strip().endswith("Total") or n.strip().lower().startswith("total")
    if tot: broad = n.split(":")[0].strip()
    for c, (l, w, y) in cols.items():
        try: rows.append((broad, n.strip(), tot, l, w, y, float(r[c])))
        except (TypeError, ValueError): pass
L = pd.DataFrame(rows, columns="broad field tot level who year v".split()); L.to_csv(H/"results"/"enrolments_long.csv", index=False)
print(L.level.unique())
al = L[L.level.str.lower().str.contains("all level")]; print(al[al.field.str.lower().str.startswith("total")].pivot_table(index="who", columns="year", values="v", aggfunc="first").to_string())
C = L[~L.tot & ~L.level.str.lower().str.contains("all level")].pivot_table(index=["broad","field","level"], columns=["who","year"], values="v", aggfunc="first").dropna()
def frame(a, b, mn=200):
    T = C["Domestic"][2019] + C["International"][2019]
    d = pd.DataFrame(dict(dD=100*(C["Domestic"][b]-C["Domestic"][a])/T, dI=100*(C["International"][b]-C["International"][a])/T, z=100*C["International"][2019]/T, T=T))
    return d[T >= mn].reset_index()
deg = lambda d: d[d.level.str.contains("Bachelor|Graduate|Honours|Masters|Doctor")]
out = []
def go(name, a, b, d, fe=("level",), w=True):
    r = iv(d, "dD", ["dI"], ["z"], [], list(fe), "field", w="T" if w else None, ar=True); out.append(dict(test=name, window=f"{a}-{b}", b=r["b"]["dI"], se=r["se"]["dI"], p=r["p"]["dI"], F=r["F"], ar=tuple(np.round(r["ar"], 2)), G=r["G"], cells=len(d), mean_dI=np.average(d.dI, weights=d["T"]), mean_dD=np.average(d.dD, weights=d["T"])))
for nm, a, b in (("closure",2019,2022),("reopening",2022,2025),("placebo",2016,2019)):
    d = frame(a, b); go(nm, a, b, d); go(nm+" broad-field FE", a, b, d, ("level","broad")); go(nm+" unweighted", a, b, d, w=False); go(nm+" degrees only", a, b, deg(d))
    go(nm+" 500+ cells", a, b, frame(a, b, 500))
O = pd.DataFrame(out); O.to_csv(H/"results"/"estimates.csv", index=False); print(O.round(3).to_string(index=False))
print("reduced form of placebo-adjusted: dD(closure) - dD(2016-19) on share"); e = frame(2019,2022).merge(frame(2016,2019)[["field","level","dD","dI"]], on=["field","level"], suffixes=("","_p")); e["dD"] -= e.dD_p; e["dI"] -= e.dI_p
print(iv(e, "dD", ["dI"], ["z"], [], ["level"], "field", w="T", ar=True))
