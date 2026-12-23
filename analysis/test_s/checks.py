"""Checks on Test S, added after seeing the main estimates (not in the plan): free trades training, single fields, exposure reshuffling."""
import contextlib, io, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8"); H = Path(__file__).resolve().parent
with contextlib.redirect_stdout(io.StringIO()): exec((H/"models.py").read_text(encoding="utf-8").replace("Path(__file__).resolve().parent", "H").replace('sys.stdout.reconfigure(encoding="utf-8"); ', "").split("deg = lambda")[0])
say = lambda n, r, v: print(f"{n:52s} b={r['b'][v]:6.3f} [{r['ci'][v][0]:6.3f},{r['ci'][v][1]:6.3f}] p={r['p'][v]:.3f} N={r['N']} F={r.get('F', np.nan):.0f} AR={np.round(r.get('ar', (np.nan,)*2), 2)}")
print("reduced form: domestic change on 2019 international share (placebo should be 0)")
for a, b in ((2016,2019),(2019,2020),(2019,2021),(2019,2022),(2019,2023),(2019,2024),(2019,2025),(2022,2025)): say(f"{a}-{b}", iv(frame(a,b), "dD", ["z"], None, [], ["level"], "field", w="T"), "z")
for a, b in ((2019,2022),(2022,2025)):
    d = frame(a, b); d["lb"] = d.level + d.broad; d["w"] = d["T"]; print("\n2SLS", a, b); G = lambda n, q, fe=("level",): say(n, iv(q, "dD", ["dI"], ["z"], [], list(fe), "field", w="w"), "dI")
    G("base", d); G("level x broad field FE", d, ("lb",)); G("drop certificates 1-4", d[~d.level.str.contains("Certificates ?[1-4]")])
    G("drop engineering, architecture, agriculture (trades)", d[~d.broad.str.contains("Engineering|Architecture|Agriculture")]); G("cap weights at 5,000", d.assign(w=d["T"].clip(upper=5000)))
    p = frame(2016, 2019).set_index(["field","level"]).dD; q = d.join(p.rename("pre"), on=["field","level"]); say("control 2016-19 domestic growth", iv(q, "dD", ["dI"], ["z"], ["pre"], ["level"], "field", w="w"), "dI")
    L1 = {f: iv(d[d.field != f], "dD", ["dI"], ["z"], [], ["level"], "field", w="w", ar=False)["b"]["dI"] for f in d.field.unique()}; L1 = pd.Series(L1).sort_values(); print("leave one field out", L1.iloc[[0,1,-2,-1]].round(2).to_dict())
    rng = np.random.default_rng(2); D1 = pd.get_dummies(d.level, dtype=float).to_numpy()*np.sqrt(d["T"].to_numpy())[:, None]; Q = np.linalg.qr(D1)[0]; sw = np.sqrt(d["T"].to_numpy()); r = lambda v: v - Q@(Q.T@v); y = r(d.dD.to_numpy()*sw); z = d.z.to_numpy(); ix = [np.flatnonzero((d.level == l).to_numpy()) for l in d.level.unique()]
    def rf(z): e = r(z*sw); return (e@y)/(e@e)
    k = 0
    for _ in range(3000):
        zz = z.copy(); [zz.__setitem__(i, z[rng.permutation(i)]) for i in ix]; k += abs(rf(zz)) >= abs(rf(z))
    print("reduced form", round(rf(z), 3), "permutation p (within level)", (k+1)/3001)
