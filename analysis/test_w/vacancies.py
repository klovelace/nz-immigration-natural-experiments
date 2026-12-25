"""Test W part 2: job ads and the April 2024 visa rules. Power gate first (pre-policy only), then estimates. See PLAN_VACANCIES.md."""
import sys, pathlib, numpy as np, pandas as pd
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1])); from ivtools import iv
sys.stdout.reconfigure(encoding="utf-8"); H=pathlib.Path(__file__).resolve().parent; R=H.parents[1]; OUT=H/"results"
j=pd.read_csv(R/"raw/mbie_jobs_online/jobs-online-detailed-occupational-data-september-2026-quarter.csv"); D=pd.to_datetime(j.ACTUAL_DATE,dayfirst=True); j["q"]=D.dt.year*4+D.dt.quarter-1
assert not j.duplicated(["ANZSCO_CODE","q"]).any()
G=(100*np.log1p(j.set_index(["q","ANZSCO_CODE"]).ANNUAL_PERCENTAGE_CHANGE/100)).replace([-np.inf,np.inf],np.nan).unstack()
u=pd.read_csv(H/"unit_map.csv",index_col=0); u=u[u.title.notna()].copy(); u["g3"]=u.index//10; u["major"]=u.index//1000
Q=lambda y,q:y*4+q-1; CUT=Q(2024,1)
def frame(qs,sub=None):
    d=u.assign(y=G.reindex(qs)[u.index].mean(skipna=False)); return d if sub is None else d[sub(d)]
def est(qs,x="coverage",fe=("one",),sub=None): return iv(frame(qs,sub).assign(one=1),"y",[x],fe=fe,cl="g3")
def row(n,e,x="coverage"): return dict(spec=n,estimate=e["b"][x],pct=100*(np.exp(e["b"][x]/100)-1),low=e["ci"][x][0],high=e["ci"][x][1],p=e["p"][x],n=e["N"],groups=e["G"])
pw=[]
for x,fe,l in (("coverage",("one",),"main"),("strict",("one",),"strict"),("coverage",("sector",),"sector effects")):
    b=pd.Series({q:est([q-1,q],x,fe)["b"][x] for q in range(int(G.index.min())+1,CUT+1) if q in G.index and q-1 in G.index and frame([q-1,q]).y.notna().sum()>30})
    c=b[[q for q in b.index if q<Q(2020,1) or q-5>Q(2022,4)]]; e=b[b.index<Q(2020,1)]
    for n,v in (("all dates",b),("no 2020-22",c)): pw.append(dict(spec=l,placebos=n,n=len(v),mean=v.mean(),spread=v.std(),detectable=2.8*v.std(),passes=2.8*v.std()<=15,prior_year=b.get(Q(2023,4),np.nan)))
    if l=="main": b.rename("estimate").to_csv(OUT/"vacancy_placebos.csv")
pw=pd.DataFrame(pw); pw.to_csv(OUT/"vacancy_power.csv",index=False); print(pw.round(2).to_string(index=False)); print("units with data by quarter:",G[u.index].notna().sum(axis=1).loc[Q(2022,1):].to_dict())
P=[Q(2024,3),Q(2024,4)]; gl=[3223,3232,3241,3243,3125]
r=[row("Main",est(P)),row("Strict coverage",est(P,"strict"),"strict"),row("Sector effects",est(P,fe=("sector",))),row("Major-group effects",est(P,fe=("major",)))]
r+=[row(f"Without {n}",est(P,sub=lambda d,s=s:~d.sector.isin(s))) for n,s in (("construction",["Construction"]),("hospitality",["Hospitality"]),("farming, forestry, food processing",["Dairy","Agriculture","Forestry","Horticulture and Viticulture","Meat","Seafood"]),("hospitality and tourism",["Hospitality","Tourism"]))]
r+=[row("Without Green List changes",est(P,sub=lambda d:~d.index.isin(gl))),row("Including 2024 Q2",est([Q(2024,2)]+P)),row("Placebo: 2022 Q3-Q4",est([Q(2022,3),Q(2022,4)])),row("Placebo: 2023 Q3-Q4",est([Q(2023,3),Q(2023,4)])),row("Placebo: 2023 Q4-2024 Q1",est([Q(2023,4),Q(2024,1)])),row("2025 (separate)",est([Q(2025,k) for k in (1,2,3,4)]))]
r=pd.DataFrame(r); r.to_csv(OUT/"vacancy_results.csv",index=False); print(r.round(3).to_string(index=False))
d=frame(P).dropna(subset="y"); x,y=d.coverage.to_numpy(),d.y.to_numpy(); rng=np.random.default_rng(1); X=rng.permuted(np.tile(x,(20000,1)),axis=1); pm=(X@y)/X.sum(1)-((1-X)@y)/(1-X).sum(1); b0=y[x==1].mean()-y[x==0].mean(); print("reshuffled p:",(1+(abs(pm)>=abs(b0)).sum())/20001)
s=G[u.index].T.groupby(u.coverage).agg(["mean","count"]).T.unstack(); s.columns=[f"{'covered' if c else 'not'}_{k}" for c,k in s.columns]; s.to_csv(OUT/"vacancy_group_means.csv"); print(s.loc[Q(2019,1):].round(1).to_string())
