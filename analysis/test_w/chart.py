"""Chart for Test W: the policy window against earlier approvals, and what the design could detect."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pandas as pd
H=Path(__file__).resolve().parent; BLUE,ORANGE,GREY,TEXT,T2,GRID="#257de0","#f47230","#c9c9c9","#191919","#666666","#e6e6e6"
plt.rcParams.update({"font.size":9,"axes.edgecolor":GRID,"xtick.color":T2,"ytick.color":T2,"axes.spines.top":False,"axes.spines.right":False,"axes.titlesize":10,"axes.titlecolor":TEXT})
a=pd.read_csv(H/"results/sector_approvals.csv",index_col=0); a=a.loc[8091:2024*4+3]; c=pd.read_csv(H/"crosswalk.csv")
s=(c.approvals*c.covered).groupby(c.sector).sum()/c.approvals.groupby(c.sector).sum()
f,(x,y)=plt.subplots(1,2,figsize=(11,4.3),gridspec_kw=dict(wspace=.5))
t=[i/4 for i in a.index]
for k,l,co in ((s>=.5,"Sectors at least half covered",ORANGE),(s<.5,"Sectors less than half covered",BLUE)):
    v=a[[g for g in a.columns if k[g]]].sum(axis=1); x.plot(t,v/1000,color=co,lw=2,marker="o",ms=4,label=l)
x.axvline(2024.25,color=T2,lw=1,ls="--"); x.text(2024.22,14.6,"Rules change\n7 April 2024",ha="right",va="top",fontsize=8,color=T2)
x.set_xticks([2023,2023.5,2024,2024.5]); x.set_xticklabels(["2023 Q1","2023 Q3","2024 Q1","2024 Q3"]); x.set_ylim(0,15); x.grid(axis="y",color=GRID,lw=.6); x.set_ylabel("People approved per quarter (thousands)",color=T2)
x.legend(frameon=False,fontsize=8,loc="upper center",bbox_to_anchor=(.5,-.1),ncol=2); x.set_title("Approvals were already falling a year before",loc="left")
p=pd.read_csv(H/"results/power.csv"); p=p[p.placebos=="no 2020-22"].set_index("outcome").loc[["Local jobs, 84 industries","Employment, 8 occupations","Wages, 8 occupations"]]
r=p.detectable/p.largest_plausible; y.barh(range(3),r,color=GREY,height=.5); y.axvline(1,color=ORANGE,lw=2)
for i,v in enumerate(r): y.text(v+.04,i,f"{v:.1f}x",va="center",color=TEXT)
y.set_yticks(range(3)); y.set_yticklabels(["Locals' jobs\n(84 industries)","Total employment\n(8 occupations)","Wages\n(8 occupations)"]); y.set_xlim(0,3.3); y.set_ylim(-.5,2.85); y.text(1.04,2.62,"Largest plausible effect",color=ORANGE,fontsize=8.5)
y.set_xlabel("Smallest effect the test can detect, as a multiple of the largest plausible effect",color=T2,fontsize=8.5); y.set_title("Every test is too noisy to see the effect",loc="left")
f.savefig(H/"fig_test_w.png",dpi=170,bbox_inches="tight")
