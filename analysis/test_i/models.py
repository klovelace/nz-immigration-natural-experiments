"""Test I, step 2: did anti-immigration votes rise more in electorates that received more migrants?

Long differences on fixed boundaries: 2014 -> 2017 (2014 general electorates), 2020 -> 2023 (2020 electorates).
Outcome: change in party-vote share (pp of valid party votes). Exposure: predicted non-NZ arrivals between the two
elections per 100 residents (SA2 shift-share, build_exposure.py). 2014-17 also 2SLS with the census change in
overseas-born (2013->2018). Maori electorates are excluded (they overlap general electorates).
Inputs: raw/elections/votes_by_electorate_{year}.csv (Electoral Commission "Votes for Registered Parties by Electorate").
"""
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)
E = pd.read_csv(HERE / "data/electorate_exposure.csv", dtype={"ged": str})

GROUPS = {
    "nzfirst": [r"^new zealand first", r"^nz first"],
    "nzf_plus_fringe_right": [r"^new zealand first", r"^nz first", r"conservative", r"nz loyal", r"freedoms nz",
                              r"democracynz", r"new nation", r"newzeal", r"vision new zealand", r"one party", r"advance nz"],
    "national_act": [r"^national party", r"^act new zealand"],
    "labour_green": [r"^labour party", r"^green party"],
}


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = s.replace("mount ", "mt ").replace("-", " ")
    return re.sub(r"[^a-z ]", "", s).strip()


def load_votes(year):
    p = ROOT / f"raw/elections/votes_by_electorate_{year}.csv"
    raw = p.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    hdr = next(i for i, l in enumerate(raw) if l.lower().startswith("electorate") or l.startswith(","))
    from io import StringIO
    d = pd.read_csv(StringIO("\n".join(raw[hdr:])))
    d = d.rename(columns={d.columns[0]: "electorate"})
    d = d[d.electorate.notna() & ~d.electorate.astype(str).str.contains("Total|Overall|^Party", regex=True)]
    num = d.columns.drop("electorate")
    d[num] = d[num].apply(lambda s: pd.to_numeric(s.astype(str).str.replace(",", ""), errors="coerce"))
    valid = next(c for c in d.columns if "valid" in c.lower() and "party" in c.lower())
    parties = [c for c in num if not re.search(r"valid|informal|counted|total", c, re.I)]
    out = pd.DataFrame({"key": d.electorate.map(norm), "electorate": d.electorate, "valid": d[valid]})
    for g, pats in GROUPS.items():
        cols = [c for c in parties if any(re.search(pt, c.lower()) for pt in pats)]
        out[g] = 100 * d[cols].sum(axis=1) / d[valid]
    out["year"] = year
    return out


def wls(y, X, w=None):
    X = sm.add_constant(X)
    m = sm.WLS(y, X, weights=w if w is not None else np.ones(len(y))).fit(cov_type="HC1")
    return m


def iv(y, x_endog, z, W, w):
    """2SLS with exogenous controls W, HC1 SEs, Anderson-Rubin style not needed (strong instrument reported)."""
    Z = sm.add_constant(pd.concat([z, W], axis=1))
    fs = sm.WLS(x_endog, Z, weights=w).fit(cov_type="HC1")
    xhat = fs.fittedvalues.rename(x_endog.name)
    X2 = sm.add_constant(pd.concat([xhat, W], axis=1))
    ss = sm.WLS(y, X2, weights=w).fit()
    # correct residuals for SEs
    Xr = sm.add_constant(pd.concat([x_endog, W], axis=1))
    resid = y - Xr @ ss.params.values
    Xh = X2.values * np.sqrt(w.values)[:, None]
    u = resid.values * np.sqrt(w.values)
    bread = np.linalg.inv(Xh.T @ Xh)
    meat = (Xh * u[:, None]).T @ (Xh * u[:, None])
    n, k = Xh.shape
    V = bread @ meat @ bread * n / (n - k)
    return ss.params[x_endog.name], np.sqrt(V[1, 1]), fs.tvalues[z.name] ** 2


def main():
    log = []

    def pr(*s):
        line = " ".join(str(x) for x in s)
        print(line)
        log.append(line)

    V = {y: load_votes(y) for y in [2014, 2017, 2020, 2023]}
    for y, v in V.items():
        nat = (v[list(GROUPS)].mul(v.valid, axis=0).sum() / v.valid.sum()).round(2).to_dict()
        pr(f"{y}: {len(v)} electorates; vote-weighted shares {nat}")

    rows, frames = [], []
    for (y0, y1, bnd, per, dos, base) in [(2014, 2017, 2014, "2014-17", "d_os_13_18", "pop2013"),
                                          (2020, 2023, 2020, "2020-23", "d_os_18_23", "pop2018")]:
        ex = E[E.boundaries == bnd].copy()
        ex["key"] = ex.ged_name.map(norm)
        a, b = V[y0].set_index("key"), V[y1].set_index("key")
        d = ex.set_index("key").join(a[list(GROUPS) + ["valid"]].add_suffix("_0"), how="inner") \
              .join(b[list(GROUPS) + ["valid"]].add_suffix("_1"), how="inner")
        miss = sorted(set(ex.key) - set(d.index))
        pr(f"\n== {y0}->{y1}: matched {len(d)} of {len(ex)} general electorates; unmatched: {miss}")
        d["pred_pc"] = 100 * d[f"pred_{per}"] / d[base]
        d["dos_pc"] = 100 * d[dos] / d[base]
        d["dnz_pc"] = 100 * d[dos.replace("os", "nz")] / d[base]
        d["auck"] = d.auckland.astype(float)
        d["os13_pc"] = 100 * d.os2013 / d.pop2013
        d["period"] = per
        w = d.valid_0
        for g in GROUPS:
            d[f"d_{g}"] = d[f"{g}_1"] - d[f"{g}_0"]
            y = d[f"d_{g}"]
            specs = {
                "no controls": [],
                "+ Auckland, starting share": ["auck", f"{g}_0"],
                "+ Auckland, starting share, NZ-born growth": ["auck", f"{g}_0", "dnz_pc"],
            }
            for sn, ctrl in specs.items():
                m = wls(y, d[["pred_pc"] + ctrl], w)
                rows.append(dict(period=per, outcome=g, spec=sn, estimator="reduced form (per 1 predicted arrival /100)",
                                 b=m.params["pred_pc"], se=m.bse["pred_pc"], n=len(d)))
            m = wls(y, d[["pred_pc", "auck", f"{g}_0"]], None)
            rows.append(dict(period=per, outcome=g, spec="+ Auckland, starting share (unweighted)",
                             estimator="reduced form (per 1 predicted arrival /100)", b=m.params["pred_pc"],
                             se=m.bse["pred_pc"], n=len(d)))
            ex_auck = d[d.auck == 0]
            m = wls(ex_auck[f"d_{g}"], ex_auck[["pred_pc", f"{g}_0"]], ex_auck.valid_0)
            rows.append(dict(period=per, outcome=g, spec="outside Auckland, starting share",
                             estimator="reduced form (per 1 predicted arrival /100)", b=m.params["pred_pc"],
                             se=m.bse["pred_pc"], n=len(ex_auck)))
            m = wls(y, d[["pred_pc", "os13_pc", "auck", f"{g}_0"]], w)
            rows.append(dict(period=per, outcome=g, spec="+ Auckland, starting share, 2013 overseas-born share",
                             estimator="reduced form (per 1 predicted arrival /100)", b=m.params["pred_pc"],
                             se=m.bse["pred_pc"], n=len(d)))
            rows.append(dict(period=per, outcome=g, spec="+ Auckland, starting share, predicted arrivals",
                             estimator="2013 overseas-born share (per 1 point)", b=m.params["os13_pc"],
                             se=m.bse["os13_pc"], n=len(d)))
            if per == "2014-17":
                bb, se, F = iv(y, d["dos_pc"], d["pred_pc"], d[["auck", f"{g}_0"]], w)
                rows.append(dict(period=per, outcome=g, spec="+ Auckland, starting share", n=len(d),
                                 estimator=f"2SLS (per +1 overseas-born /100, census; first-stage F={F:.0f})", b=bb, se=se))
        frames.append(d.reset_index())
    R = pd.DataFrame(rows)
    R["t"] = R.b / R.se
    R.to_csv(OUT / "estimates.csv", index=False)
    D = pd.concat(frames, ignore_index=True)
    D.to_csv(OUT / "electorate_panel.csv", index=False)
    pd.set_option("display.width", 220)
    pr("\n== Estimates (pp change in party-vote share)")
    pr(R.round(3).to_string(index=False))

    # exposure thirds, plain numbers
    th = []
    for per, d in D.groupby("period"):
        d = d.copy()
        d["third"] = pd.qcut(d.pred_pc, 3, labels=["least", "middle", "most"])
        for t, x in d.groupby("third", observed=True):
            w = x.valid_0
            th.append(dict(period=per, third=t, n=len(x), pred_pc=np.average(x.pred_pc, weights=w),
                           **{f"{g}_{s}": np.average(x[f"{g}_{s}"], weights=w) for g in GROUPS for s in "01"}))
    T = pd.DataFrame(th)
    T.to_csv(OUT / "exposure_thirds.csv", index=False)
    pr("\n== Exposure thirds (vote-weighted shares, %)")
    pr(T.round(2).to_string(index=False))
    (OUT / "run_log.txt").write_text("\n".join(log), encoding="utf-8")


if __name__ == "__main__":
    main()
