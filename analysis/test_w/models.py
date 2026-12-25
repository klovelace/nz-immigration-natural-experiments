"""Test W: April 2024 work-visa tightening. `power` uses pre-policy data only; `post` runs the first stage and descriptive outcomes. See PLAN.md."""
import sys, zipfile, pathlib, numpy as np, pandas as pd
from scipy import stats
sys.stdout.reconfigure(encoding="utf-8")
H=pathlib.Path(__file__).resolve().parent; R=H.parents[1]; OUT=H/"results"; CUT=2024*4+0      # quarter index of 2024Q1
MAJ={"Managers":1,"Professionals":2,"Technicians and Trade Workers":3,"Technicians and Trades Workers":3,"Community and Personal Service Workers":4,"Clerical and Administrative Workers":5,"Sales Workers":6,"Machinery Operators and Drivers":7,"Labourers":8}
INFLOW=2406*12; FALL=1-736/2406; MAXHIT=FALL*.75       # MBIE: applications a month before / after
qi=lambda p:int(p)*4+round((p%1)*100)//3-1             # 2024.03 -> index
cw=pd.read_csv(H/"crosswalk.csv")
def load():
    z=zipfile.ZipFile(R/"raw/statsnz_economy/labour-market-statistics-september-2026-quarter.zip"); b="labour-market-statistics-september-2026/"
    lc=OUT/"lci_occupation.csv"
    if not lc.exists():
        l=pd.read_csv(z.open(b+"lci-sep26qtr-csv.csv"),encoding="latin1"); l[l.Group.str.startswith("All Sectors Combined and Occupation Group")].to_csv(lc,index=False)
    l=pd.read_csv(lc); l=l[l.Group.str.startswith("All Sectors Combined and Occupation Group")&(l.Series_title_1=="Salary and Ordinary Time Wage Rates")&l.Series_title_2.isin(MAJ)]
    wage=l.assign(u=l.Series_title_2.map(MAJ),q=l.Period.map(qi)).pivot_table(index="q",columns="u",values="Data_value")
    c=OUT/"hlfs_occupation.csv"
    if not c.exists():
        k="Persons Employed by Sex by Occupation, ANZSCO"; h=pd.concat(x[(x.Group==k)&(x.Sex=="Total Both Sexes")] for x in pd.read_csv(z.open(b+"hlfs-sep26qtr-csv.csv"),chunksize=400000,dtype=str,encoding="utf-8-sig"))
        h[["Period","Data_value","Occupation ANZSCO Level 1"]].to_csv(c,index=False)
    h=pd.read_csv(c); h=h[h["Occupation ANZSCO Level 1"].isin(MAJ)]
    emp=h.assign(u=h["Occupation ANZSCO Level 1"].map(MAJ),q=h.Period.map(qi)).pivot_table(index="q",columns="u",values="Data_value")*1000
    s=pd.read_csv(H.parent/"test_b/data/subdivision_quarterly.csv"); s["q"]=s.quarter.str[:4].astype(int)*4+s.quarter.str[-1].astype(int)-1
    return wage,emp,s
def exposure(emp,s):
    w=emp.loc[2019*4:2023*4+3].mean(); E={}
    for v in ["covered","covered_strict"]:
        a=(cw.approvals*cw[v]).groupby(cw.major).sum().reindex(range(1,9)).fillna(0); E[v]=100*INFLOW*a/(cw.approvals*cw.covered).sum()/w
    mc=OUT/"industry_visa_2023.csv"
    if not mc.exists():
        z=zipfile.ZipFile(R/"raw/mbie_med/migrant-employment-data-standard-output.zip"); m=pd.read_csv(z.open("base_anzsic2_visa.csv"),dtype=str)
        m.columns=[c.strip() for c in m.columns]; dc=[c for c in m.columns if "date" in c.lower() or "month" in c.lower()][0]; cc=[c for c in m.columns if "ANZSIC2" in c and "Code" in c][0]; vc=[c for c in m.columns if "isa" in c][0]; nc=m.columns[-1]
        d=pd.to_datetime(m[dc]); m=m[(d.dt.year==2023)&m[vc].isin(["Work - AEWV","Work - ES"])]; n=pd.to_numeric(m[nc],errors="coerce").groupby(m[cc]).sum()/12; n.rename("jobs").to_csv(mc)
    n=pd.read_csv(mc,index_col=0).jobs
    sec=lambda *S:(lambda d:(d.approvals*d.covered).sum()/d.approvals.sum())(cw[cw.sector.isin(S)]); av=(cw.approvals*cw.covered).sum()/cw.approvals.sum()
    cov=dict(A=sec("Dairy","Agriculture","Forestry","Horticulture and Viticulture"),E=sec("Construction"),H=sec("Hospitality"),I=sec("Transportation and Logistics"),Q=sec("Care Workforce","Health Professional"),G=sec("Retail"),J=sec("ICT"),P=sec("Education"),M=sec("Professional"),S=sec("Service"))
    f=n*pd.Series({k:(sec("Meat","Seafood") if k=="C11" else cov.get(k[0],av)) for k in n.index}); we=s[s.q.between(2019*4,2023*4+3)].groupby("ANZSIC2_Code").total.mean()
    f=f.reindex(we.index).fillna(0); return w,E,we,100*INFLOW*f/f.sum()/we
def dlog(P,q):                                         # quarters q-1,q against the same quarters a year earlier
    L=np.log(P.replace(0,np.nan)); return 100*(L.loc[[q-1,q]].mean()-L.loc[[q-5,q-4]].mean())
def slope(y,x,w):
    d=pd.concat([y,x,w],axis=1).replace([np.inf,-np.inf],np.nan).dropna(); y,x,w=d.to_numpy(float).T; x=x-np.average(x,weights=w); return (w*x*(y-np.average(y,weights=w))).sum()/(w*x*x).sum()
def outcomes():
    wage,emp,s=load(); w,E,we,Ei=exposure(emp,s); P=lambda c:s.pivot_table(index="q",columns="ANZSIC2_Code",values=c)
    O={"Wages, 8 occupations":(wage,E["covered"],w,.15),"Employment, 8 occupations":(emp,E["covered"],w,.52),"Wages, strict coverage":(wage,E["covered_strict"],w,.15),"Employment, strict coverage":(emp,E["covered_strict"],w,.52),"Local jobs, 84 industries":(P("citizen"),Ei,we,.52)}
    return O,P("migrant"),E,Ei,we
def power(O):
    rows=[]
    for k,(Y,x,w,big) in O.items():
        Y=Y.loc[:CUT]; b=pd.Series({q:slope(dlog(Y,q),x,w) for q in range(2014*4+1,CUT+1) if q-5 in Y.index and q in Y.index})
        nc=b[[q for q in b.index if q<2020*4 or q-5>2022*4+3]]     # no quarter in 2020-22
        for lab,v in (("all dates",b),("no 2020-22",nc)):
            if len(v)>3: rows.append(dict(outcome=k,placebos=lab,n=len(v),mean=v.mean(),spread=v.std(),detectable=2.8*v.std(),largest_plausible=big,passes=2.8*v.std()<=big,pretrend_2023=slope(dlog(Y,2023*4+3),x,w)))
    return pd.DataFrame(rows)
if __name__=="__main__":
    O,mig,E,Ei,we=outcomes()
    if sys.argv[1:]!=["post"]:
        print("Exposure by occupation group (% of jobs a year)\n",pd.DataFrame(E).round(2)); print("industry exposure",Ei.describe().round(2).to_dict()); print(Ei.sort_values(ascending=False).head(6).round(1).to_dict())
        t=power(O); t.to_csv(OUT/"power.csv",index=False); print(t.round(3).to_string(index=False)); print("max hit per 1%:",round(MAXHIT,2))
    else:
        w=pd.read_csv(R/"raw/mbie_explorer/W3_work_occupations_monthly_substream_decision_submajor.csv",parse_dates=["Date"]); w=w[(w["Application Substream"]=="Skilled Work")&(w.Date>="2022-10-01")]
        w["g"]=w["Occupation Submajor Group"]; w=w[w.g.isin(cw.sector.unique())]; w["q"]=w.Date.dt.year*4+w.Date.dt.quarter-1
        A=w[w["Decision Type"]=="Approved"].pivot_table(index="q",columns="g",values="Count",aggfunc="sum").fillna(0); D=w.pivot_table(index="q",columns="g",values="Count",aggfunc="sum").fillna(0)
        A.to_csv(OUT/"sector_approvals.csv"); rng=np.random.default_rng(1); rows=[]
        share=lambda c:(cw.approvals*cw[c]).groupby(cw.sector).sum()/cw.approvals.groupby(cw.sector).sum()
        T=2024*4+1; size=A.loc[2022*4+3:CUT].sum()
        def fs(X,c,t,wt=None):
            y=100*np.log((X.loc[[t+1,t+2]].sum()+3)/(X.loc[[t-2,t-1]].sum()+3)); x=share(c).reindex(y.index); w0=(wt if wt is not None else pd.Series(1.,y.index)); b=slope(y,x,w0)
            wv,yv,xv=(a.to_numpy(float) for a in (w0,y,x)); XP=rng.permuted(np.tile(xv,(20000,1)),axis=1); XP=XP-(XP@wv/wv.sum())[:,None]
            pm=(XP*wv)@(yv-np.average(yv,weights=wv))/((XP**2)@wv); return b,(1+(abs(pm)>=abs(b)).sum())/20001,y
        for lab,X,c,wt in (("approvals, unweighted (main)",A,"covered",None),("strict coverage",A,"covered_strict",None),("weighted by size",A,"covered",size),("strict, weighted",A,"covered_strict",size),("without sectors under 1,000",A.loc[:,size>=1000],"covered",None),("all decisions",D,"covered",None)):
            for t,n in ((T,"policy"),(T-3,"placebo 2023Q3"),(T-4,"placebo 2023Q2")):
                b,p,y=fs(X,c,t,None if wt is None else wt.reindex(X.columns)); rows.append(dict(spec=lab,window=n,estimate=b,pct=100*(np.exp(b/100)-1),p=p,n=len(y)))
        f=pd.DataFrame(rows); f.to_csv(OUT/"first_stage.csv",index=False); print(f.round(3).to_string(index=False))
        y=fs(A,"covered",T)[2]; print(pd.DataFrame(dict(cov=share("covered"),before=A.loc[[T-2,T-1]].sum(),after=A.loc[[T+1,T+2]].sum(),chg=y)).sort_values("cov").round(2)); print(A.sum(axis=1))
        pw=pd.read_csv(OUT/"power.csv"); pw=pw[pw.placebos=="no 2020-22"].set_index("outcome"); r=[]
        for k,(Y,x,w0,big) in O.items():
            b=slope(dlog(Y,2024*4+3),x,w0); s=pw.spread[k]; r.append(dict(outcome=k,estimate=b,low=b-1.96*s,high=b+1.96*s,prior_year=pw.pretrend_2023[k],placebo_mean=pw["mean"][k]))
        b={q:slope(dlog(mig,q),Ei,we) for q in (2023*4+3,2024*4+3)}; print("migrant jobs, industries, % per 1% exposure:",b)
        r=pd.DataFrame(r); r.to_csv(OUT/"descriptive_outcomes.csv",index=False); print(r.round(3).to_string(index=False))
