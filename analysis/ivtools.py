"""Shared 2SLS/OLS helper for Tests S, T and V: fixed effects, clustered errors, Anderson-Rubin ranges."""
import numpy as np, pandas as pd
from scipy import stats
def _res(M,F):
    return M-F@np.linalg.lstsq(F,M,rcond=None)[0]
def iv(d,y,x,z=None,ctrl=(),fe=(),cl=None,w=None,ar=True):
    """2SLS (OLS if z is None) with fixed effects partialled out and cluster-robust SEs (t with G-1 df)."""
    x=list(x); z=list(z) if z else None; ctrl=list(ctrl); use=list(dict.fromkeys([y]+x+(z or [])+ctrl+list(fe)+[cl]+([w] if w else [])))
    d=d[use].replace([np.inf,-np.inf],np.nan).dropna()
    for _ in range(5):
        for f in fe: d=d[d.groupby(f)[y].transform("size")>1]
    F=pd.concat([pd.get_dummies(d[f].astype(str),dtype=float) for f in fe]+[d[ctrl].astype(float)],axis=1).to_numpy()
    sw=np.sqrt(d[w].to_numpy(float))[:,None] if w else np.ones((len(d),1)); F=F*sw
    k=np.linalg.matrix_rank(F); R=lambda c:_res(d[c].to_numpy(float)*sw,F)
    Y=R([y])[:,0]; X=R(x); Z=R(z) if z else X; g=pd.factorize(d[cl])[0]; G=g.max()+1; n=len(d); adj=G/(G-1)*(n-1)/(n-k-X.shape[1])
    def meat(Q,e): s=np.zeros((G,Q.shape[1])); np.add.at(s,g,Q*e[:,None]); return s.T@s*adj
    Pi=np.linalg.lstsq(Z,X,rcond=None)[0]; Xh=Z@Pi; B=np.linalg.inv(Xh.T@X); b=B@(Xh.T@Y); V=B@meat(Xh,Y-X@b)@B.T; se=np.sqrt(np.diag(V)); tc=stats.t.ppf(.975,G-1); t90=stats.t.ppf(.95,G-1)
    o=dict(b=dict(zip(x,b)),se=dict(zip(x,se)),p={a:2*stats.t.sf(abs(i/j),G-1) for a,i,j in zip(x,b,se)},ci={a:(i-tc*j,i+tc*j) for a,i,j in zip(x,b,se)},ci90={a:(i-t90*j,i+t90*j) for a,i,j in zip(x,b,se)},N=n,G=G,V=V)
    if z and len(x)==1:
        ZZ=np.linalg.inv(Z.T@Z); f=Pi[:,0]; Vf=ZZ@meat(Z,X[:,0]-Z@f)@ZZ; o["F"]=float(f@np.linalg.solve(Vf,f)/len(f)); o["fs"]=f[0]
        if ar and len(z)==1:
            grid=np.linspace(b[0]-12*se[0],b[0]+12*se[0],2401); ok=[]
            for q in grid:
                e=Y-X[:,0]*q; r=(ZZ@(Z.T@e)); v=ZZ@meat(Z,e-Z@r)@ZZ; ok.append(r[0]**2/v[0,0]<tc**2)
            a=grid[np.array(ok)]; o["ar"]=(a.min(),a.max())
    elif z:  # conditional-style check: Cragg-type minimum over partialled F
        fs=[]
        for j in range(len(x)):
            oth=[i for i in range(len(x)) if i!=j]; xj=X[:,j]-Xh[:,oth]@np.linalg.lstsq(Xh[:,oth],X[:,j],rcond=None)[0]
            q=np.linalg.lstsq(Z,xj,rcond=None)[0]; ess=((Z@q)**2).sum(); rss=((xj-Z@q)**2).sum(); fs.append(ess/(len(z)-len(x)+1)/(rss/(n-k-len(z))))
        o["F"]=float(min(fs))
    if len(x)==2:
        dlt=b[0]-b[1]; s=np.sqrt(V[0,0]+V[1,1]-2*V[0,1]); o["diff"]=(dlt,s,2*stats.t.sf(abs(dlt/s),G-1))
    return o
