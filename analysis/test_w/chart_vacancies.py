"""Chart for Test W part 2: annual change in job ads, covered against other occupations."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd
H=Path(__file__).resolve().parent; BLUE,ORANGE,TEXT,T2,GRID="#257de0","#f47230","#191919","#666666","#e6e6e6"
plt.rcParams.update({"font.size":9,"axes.edgecolor":GRID,"xtick.color":T2,"ytick.color":T2,"axes.spines.top":False,"axes.spines.right":False,"axes.titlesize":10.5,"axes.titlecolor":TEXT})
s=pd.read_csv(H/"results/vacancy_group_means.csv",index_col=0).loc[2022*4+1:]; t=s.index/4; pc=lambda v:100*(np.exp(v/100)-1)
f,x=plt.subplots(figsize=(8,4.2))
for c,l,co in (("covered_mean","Covered by the extra rules (skill levels 4-5)",ORANGE),("not_mean","Not covered (skill levels 1-3)",BLUE)): x.plot(t,pc(s[c]),color=co,lw=2,marker="o",ms=4,label=l)
x.axhline(0,color=T2,lw=.8); x.axvline(2024.25,color=T2,lw=1,ls="--"); x.text(2024.29,22,"Rules change\n7 April 2024",va="top",fontsize=8.5,color=T2)
x.set_xticks(range(2023,2027)); x.set_xticklabels([f"{y} Q1" for y in range(2023,2027)]); x.set_ylim(-50,25); x.set_yticks(range(-40,21,20)); x.set_yticklabels(["-40%","-20%","0%","+20%"]); x.grid(axis="y",color=GRID,lw=.6)
x.set_ylabel("Change in job ads from a year earlier",color=T2); x.legend(frameon=False,fontsize=8.5,loc="upper center",bbox_to_anchor=(.5,-.1),ncol=2)
x.set_title("Job ads in covered occupations were already falling faster before the policy",loc="left"); f.savefig(H/"fig_vacancies.png",dpi=170,bbox_inches="tight")
