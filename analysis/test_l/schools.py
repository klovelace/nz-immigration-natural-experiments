"""Test L: do migrants strain public services? Pupils per teacher by district vs migrant arrivals.

Data (Education Counts, downloaded by the user 11 Dec 2026):
  school roll by territorial authority (TA), July each year 1996-2026 (all schools, incl. international
  fee-paying students); teacher headcount in state and state-integrated schools by TA, 2004-2025 ("Total").
Auckland's local boards are summed to Auckland. Exposure: Test A's predicted non-NZ arrivals per 100
residents (z_pred_pc), for the year ended February before the July roll (YE Feb t -> roll of July t),
plus recorded arrivals 2015-24 instrumented with it. TA and year fixed effects; SEs clustered by TA.

Questions: does the roll rise where migrants arrive (it should), do teacher numbers keep up, and does
the pupil-teacher ratio (the strain measure) rise? Also the border shock: 2019->2022 and 2022->2025.
"""
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "analysis" / "test_a"))
from models import reg  # noqa: E402

RAW = ROOT / "raw/educationcounts_schools"
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower().strip()
    if s.startswith("auckland"):
        return "auckland"
    for w in [" district", " city", " territory"]:
        s = s.replace(w, "")
    return s.strip()


def rolls():
    d = pd.read_excel(RAW / "1-Time-series-for-trend-analysis-1996-2026.xlsx", sheet_name="Territorial Authority - Board",
                      header=None)
    yrs = d.iloc[2, 1:].astype(int).tolist()
    t = d.iloc[3:, :len(yrs) + 1].dropna(subset=[0])
    t.columns = ["ta"] + yrs
    t = t[~t.ta.astype(str).str.contains("Total|Not Applicable", case=False)]
    t["ta_n"] = t.ta.map(norm)
    t = t.drop(columns="ta").groupby("ta_n").sum(numeric_only=True)
    return t.stack().rename("roll").reset_index().rename(columns={"level_1": "year"})


def teachers():
    d = pd.read_excel(RAW / "All-Teachers-Headcount-2004-2025.xlsx", sheet_name="Territorial Authority", header=None)
    yrs = d.iloc[4, 2:].astype(int).tolist()
    start = d.index[d[0].astype(str).str.strip() == "Total"][0]
    t = d.loc[start:, [1] + list(range(2, 2 + len(yrs)))].dropna(subset=[1])
    t.columns = ["ta"] + yrs
    t = t[~t.ta.astype(str).str.contains("Total|Not Applicable", case=False)]
    t["ta_n"] = t.ta.map(norm)
    t = t.drop(columns="ta").groupby("ta_n").sum(numeric_only=True)
    return t.stack().rename("teachers").reset_index().rename(columns={"level_1": "year"})


def main():
    log = []

    def pr(*s):
        line = " ".join(str(x) for x in s)
        print(line)
        log.append(line)

    r, t = rolls(), teachers()
    p = pd.read_csv(ROOT / "analysis/test_a/district_annual.csv")
    p["ta_n"] = p.ta.map(norm)
    pr("Test A districts missing roll / teacher data:", sorted(set(p.ta_n) - set(r.ta_n)), sorted(set(p.ta_n) - set(t.ta_n)))
    d = p.merge(r, on=["ta_n", "year"], how="left").merge(t, on=["ta_n", "year"], how="left")
    d = d[d.year.between(2010, 2025)].copy()
    d["ln_roll"] = np.log(d.roll)
    d["ln_teachers"] = np.log(d.teachers)
    d["ptr"] = d.roll / d.teachers
    d["ln_ptr"] = np.log(d.ptr)
    d.to_csv(OUT / "district_school_panel.csv", index=False)
    nat = d.groupby("year")[["roll", "teachers"]].sum()
    nat["ptr"] = nat.roll / nat.teachers
    pr("National (66 districts):")
    pr(nat.round(2).to_string())

    rows = []
    for y in ["ln_roll", "ln_teachers", "ln_ptr", "ptr"]:
        for lab, dd, x, en, z, wt in [
            ("RF predicted arrivals (2010-25)", d, ["z_pred_pc"], None, None, None),
            ("RF predicted arrivals, pop-weighted", d, ["z_pred_pc"], None, None, "pop_lag"),
            ("2SLS recorded arrivals (2015-24)", d[d.year.between(2015, 2024)], [], ["nonnz_arr_scaled_pc"], ["z_pred_pc"], None),
            ("RF excl. Auckland & Queenstown", d[~d.ta_n.isin(["auckland", "queenstown-lakes"])], ["z_pred_pc"], None, None, None),
        ]:
            res = reg(dd, y, x, endog=en, z=z, weight=wt, label=lab)
            res["outcome"] = y
            rows.append(res)
        # dynamics: current + 2 lags
        dd = d.copy()
        dd["z_lag1"] = dd.groupby("ta").z_pred_pc.shift(1)
        dd["z_lag2"] = dd.groupby("ta").z_pred_pc.shift(2)
        res = reg(dd[dd.year >= 2012], y, ["z_pred_pc", "z_lag1", "z_lag2"], label="RF current + 2 lags")
        res["outcome"] = y
        rows.append(res)
    R = pd.concat(rows)
    R.to_csv(OUT / "estimates.csv", index=False)
    pr("\n== Per extra predicted arrival per 100 residents (log outcomes x100 = %); ptr = pupils per teacher")
    pr(R[["outcome", "model", "term", "coef", "se", "n", "first_stage_F"]].round(4).to_string(index=False))

    # border shock long differences against 2015-19 exposure
    expo = d[d.year.between(2015, 2019)].groupby("ta_n").z_pred_pc.mean().rename("expo")
    ld = []
    for a, b in [(2019, 2022), (2022, 2025)]:
        w = d.set_index(["ta_n", "year"])[["ln_roll", "ln_teachers", "ptr"]].unstack()
        ch = pd.DataFrame({k: w[(k, b)] - w[(k, a)] for k in ["ln_roll", "ln_teachers", "ptr"]}).join(expo).dropna()
        for k in ["ln_roll", "ln_teachers", "ptr"]:
            X = np.column_stack([np.ones(len(ch)), ch.expo])
            bta = np.linalg.lstsq(X, ch[k], rcond=None)[0]
            u = ch[k] - X @ bta
            XtX = np.linalg.inv(X.T @ X)
            V = XtX @ (X.T * u.values ** 2) @ X @ XtX * len(ch) / (len(ch) - 2)
            ld.append(dict(period=f"{a}-{b}", outcome=k, slope=bta[1], se=np.sqrt(V[1, 1]), n=len(ch)))
    L = pd.DataFrame(ld)
    L.to_csv(OUT / "long_differences.csv", index=False)
    pr("\n== Border shock: change vs 2015-19 predicted arrivals per 100")
    pr(L.round(4).to_string(index=False))

    # thirds over the surge 2022 -> 2025
    s = d[d.year.isin([2022, 2025])].pivot_table(index="ta_n", columns="year", values=["roll", "teachers", "pop_lag"])
    s.columns = [f"{a}_{b}" for a, b in s.columns]
    s["arr"] = d[d.year.between(2023, 2025)].groupby("ta_n").z_pred_pc.sum()
    s = s.dropna(subset=["roll_2022", "roll_2025", "teachers_2022", "teachers_2025", "arr"])
    pr(f"districts with both 2022 and 2025 in Test A panel: {len(s)}")
    s["third"] = pd.qcut(s.arr, 3, labels=["fewest", "middle", "most"])
    g = s.groupby("third").apply(lambda q: pd.Series({
        "arrivals_per100_2023_25": np.average(q.arr, weights=q["roll_2022"]),
        "roll_change_pct": 100 * (q["roll_2025"].sum() / q["roll_2022"].sum() - 1),
        "teacher_change_pct": 100 * (q["teachers_2025"].sum() / q["teachers_2022"].sum() - 1),
        "ptr_2022": q["roll_2022"].sum() / q["teachers_2022"].sum(),
        "ptr_2025": q["roll_2025"].sum() / q["teachers_2025"].sum()}))
    g.to_csv(OUT / "thirds_2022_2025.csv")
    pr("\n== Surge 2022 -> 2025 by thirds of predicted arrivals")
    pr(g.round(2).to_string())
    (OUT / "run_log.txt").write_text("\n".join(log), encoding="utf-8")


if __name__ == "__main__":
    main()
