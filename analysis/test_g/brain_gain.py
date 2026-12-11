"""Test G: brain gain. Do more New Zealanders train in a field when Australia is hiring in the matching occupations?

Panel: NZSCED narrow field x year, 2016-2025.
  Outcomes: domestic students enrolled at tertiary providers (predominant field, all levels; Education Counts FOS_ENR.2);
            apprentices by narrow field (Education Counts ITP.15), for the trade fields.
  Treatment: log Australian online job vacancies (Jobs and Skills Australia IVI, ANZSCO 4-digit, 3-month average,
            national) in the occupations each field trains for, averaged over the PREVIOUS calendar year
            (students choose a course before they enrol).
  Field and year fixed effects absorb each field's size and anything common to all fields (NZ business cycle,
  fees-free policy, COVID border). SEs clustered by field. Robustness: field trends, lead (placebo), contemporaneous.
Outputs results/*.csv, run_log.txt.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "raw"
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)

# narrow field -> ANZSCO 4-digit occupations it mainly trains for
XWALK = {
    "Computer Science": [2611, 2612, 2613, 2621, 2631, 2632, 2633],
    "Information Systems": [2611, 2621, 2631, 2632, 3131],
    "Other Information Technology": [2612, 2632, 3131, 3132],
    "Manufacturing, Engineering and Technology": [3129, 7123],
    "Process and Resources Engineering": [2331, 2336, 3992],
    "Automotive Engineering and Technology": [3211, 3212, 3241, 3242, 3243],
    "Mechanical and Industrial Engineering and Technology": [2335, 3125, 3221, 3222, 3223, 3232, 3233, 3234, 3421],
    "Civil Engineering": [2332, 3122],
    "Electrical and Electronic Engineering and Technology": [2333, 2334, 3123, 3124, 3411, 3422, 3423, 3424],
    "Aerospace Engineering and Technology": [3231, 2311],
    "Maritime Engineering and Technology": [2312, 3991],
    "Architecture and Urban Environment": [2321, 2326, 3121],
    "Building": [1331, 3311, 3312, 3321, 3322, 3331, 3332, 3333, 3334, 3341, 8211],
    "Agriculture": [1213, 1214, 3111, 8415, 8416],
    "Horticulture and Viticulture": [1212, 3622, 3624, 8412, 8414],
    "Forestry Studies": [2341, 8413],
    "Environmental Studies": [2343],
    "Mathematical Sciences": [2241],
    "Chemical Sciences": [2342],
    "Earth Sciences": [2344],
    "Biological Sciences": [2345],
    "Medical Studies": [2531, 2532, 2533, 2534, 2535, 2539],
    "Nursing": [2541, 2542, 2543, 2544, 4114],
    "Pharmacy": [2515],
    "Dental Studies": [2523, 4112],
    "Optical Science": [2514],
    "Veterinary Studies": [2347, 3613],
    "Radiography": [2512],
    "Rehabilitation Therapies": [2524, 2525, 2527],
    "Teacher Education": [2411, 2412, 2413, 2414, 2415],
    "Accountancy": [2211, 2212],
    "Banking, Finance and Related Fields": [2221, 2222, 2223],
    "Sales and Marketing": [1311, 2251],
    "Tourism": [4514, 4516],
    "Office Studies": [5121, 5211, 5212, 5311],
    "Office Administration": [5121, 5211, 5212, 5311],
    "Law": [2711, 2713],
    "Justice and Law Enforcement": [4413, 4421],
    "Human Welfare Studies and Services": [2724, 2725, 4117],
    "Behavioural Science": [2721, 2723],
    "Economics and Econometrics": [2243],
    "Sport and Recreation": [4521, 4523],
    "Food and Hospitality": [1411, 3511, 3513, 3514],
    "Personal Services": [3911, 4511],
    "Graphic and Design Studies": [2323, 2324, 2325],
    "Communication and Media Studies": [2124, 2253],
    "Performing Arts": [2111, 2112],
}
TRADES = {"Building", "Automotive Engineering and Technology", "Mechanical and Industrial Engineering and Technology",
          "Electrical and Electronic Engineering and Technology", "Agriculture", "Horticulture and Viticulture",
          "Forestry Studies", "Food and Hospitality", "Civil Engineering", "Manufacturing, Engineering and Technology",
          "Maritime Engineering and Technology", "Aerospace Engineering and Technology", "Personal Services"}


def enrolments():
    d = pd.read_excel(RAW / "educationcounts/Provider-based-enrolments-predominant-field-of-study.xlsx",
                      sheet_name="FOS_ENR.2", header=None)
    lev, grp, yr = d.iloc[2].ffill(), d.iloc[3].ffill(), d.iloc[4]
    out = []
    for g in ["Domestic", "International"]:
        cols = [c for c in d.columns if str(lev[c]).strip() == "All levels" and str(grp[c]).strip() == g]
        t = d.loc[5:87, [2] + cols].dropna(subset=[2])
        t.columns = ["field"] + [int(float(y)) for y in yr[cols]]
        t = t.melt(id_vars="field", var_name="year", value_name="enrol")
        t["group"] = g
        out.append(t)
    e = pd.concat(out)
    e["enrol"] = pd.to_numeric(e.enrol, errors="coerce")
    return e.pivot_table(index=["field", "year"], columns="group", values="enrol").reset_index() \
            .rename(columns={"Domestic": "domestic", "International": "international"})


def apprentices():
    w = pd.read_excel(RAW / "educationcounts/Participation-workplace-based-learning-2026.xlsx", sheet_name="ITP.15", header=None)
    years = [int(float(y)) for y in w.iloc[2, 2:12]]
    start = w.index[w[1].astype(str).str.startswith("Narrow Field")][0] + 1
    end = w.index[(w.index > start) & (w[1].astype(str).str.strip() == "Total")][0]
    t = w.loc[start:end - 1, [1] + list(range(2, 12))]
    t.columns = ["field"] + years
    t = t.melt(id_vars="field", var_name="year", value_name="apprentices")
    t["apprentices"] = pd.to_numeric(t.apprentices, errors="coerce")
    return t


def vacancies():
    x = pd.read_excel(RAW / "jsa_ivi/internet_vacancies_anzsco4_occupations_states_and_territories_-_october_2026.xlsx",
                      sheet_name="4 digit 3 month average")
    x = x[(x.state == "AUST") & (x.ANZSCO_CODE.astype(str) != ".")]
    x["code"] = pd.to_numeric(x.ANZSCO_CODE, errors="coerce")
    long = x.drop(columns=["ANZSCO_TITLE", "state", "ANZSCO_CODE"]).melt(id_vars="code", var_name="month", value_name="v")
    long["month"] = pd.to_datetime(long.month)
    long["v"] = pd.to_numeric(long.v, errors="coerce")
    ann = long[long.month.dt.month.between(1, 12)].groupby(["code", long.month.dt.year]).v.mean().rename("v").reset_index()
    ann.columns = ["code", "year", "v"]
    total = ann[ann.code == 0].set_index("year").v
    return ann, total


def build():
    e = enrolments()
    a = apprentices()
    ann, total = vacancies()
    rows = []
    for f, codes in XWALK.items():
        s = ann[ann.code.isin(codes)].groupby("year").v.sum()
        for y in range(2014, 2027):
            rows.append(dict(field=f, year=y, au_vac=s.get(y, np.nan)))
    v = pd.DataFrame(rows)
    v["ln_vac"] = np.log(v.au_vac)
    v["ln_vac_rel"] = v.ln_vac - np.log(v.year.map(total))
    lag = v.assign(year=v.year + 1)[["field", "year", "ln_vac", "ln_vac_rel"]].rename(
        columns={"ln_vac": "ln_vac_lag", "ln_vac_rel": "ln_vac_rel_lag"})
    lead = v.assign(year=v.year - 1)[["field", "year", "ln_vac"]].rename(columns={"ln_vac": "ln_vac_lead"})
    p = e[e.field.isin(XWALK)].merge(v, on=["field", "year"], how="left").merge(lag, on=["field", "year"], how="left") \
         .merge(lead, on=["field", "year"], how="left").merge(a, on=["field", "year"], how="left")
    p["ln_dom"] = np.log(p.domestic.where(p.domestic > 0))
    p["ln_int"] = np.log(p.international.where(p.international > 0))
    p["ln_app"] = np.log(p.apprentices.where(p.apprentices > 0))
    p["trade"] = p.field.isin(TRADES)
    p.to_csv(DATA / "field_panel.csv", index=False)
    return p, total


def fe_reg(p, y, xs, trend=False, weight=None, min_size=None):
    d = p.dropna(subset=[y] + xs).copy()
    if min_size:
        big = d.groupby("field").domestic.transform("mean") >= min_size
        d = d[big]
    X = pd.get_dummies(d[["field"]], drop_first=True, dtype=float).join(
        pd.get_dummies(d.year.astype(str), prefix="y", drop_first=True, dtype=float))
    if trend:
        for f in d.field.unique()[1:]:
            X[f"tr_{f}"] = (d.field == f) * (d.year - 2020)
    X = sm.add_constant(pd.concat([d[xs], X], axis=1))
    w = d[weight] if weight else np.ones(len(d))
    m = sm.WLS(d[y], X, weights=w).fit(cov_type="cluster", cov_kwds={"groups": d.field.astype("category").cat.codes})
    return m, d


def main():
    log = []

    def pr(*s):
        line = " ".join(str(x) for x in s)
        print(line)
        log.append(line)

    p, total = build()
    pd.set_option("display.width", 220)
    pr(f"Panel: {p.field.nunique()} fields x {p.year.nunique()} years; domestic enrolments in matched fields 2025: "
       f"{p[p.year == 2025].domestic.sum():,.0f} of all-field total (see FOS_ENR.2)")
    pr("Australian online vacancies, annual average (all occupations):", total.loc[2015:2026].round(0).to_dict())
    p["w_dom"] = p.groupby("field").domestic.transform("mean")

    specs = [
        ("domestic enrolments", "ln_dom", ["ln_vac_lag"], {}),
        ("domestic enrolments, weighted by field size", "ln_dom", ["ln_vac_lag"], dict(weight="w_dom")),
        ("domestic enrolments, + field trends", "ln_dom", ["ln_vac_lag"], dict(trend=True)),
        ("domestic enrolments, fields >= 1,000 students", "ln_dom", ["ln_vac_lag"], dict(min_size=1000)),
        ("domestic enrolments, same-year vacancies", "ln_dom", ["ln_vac"], {}),
        ("domestic enrolments, lag + lead (placebo)", "ln_dom", ["ln_vac_lag", "ln_vac_lead"], {}),
        ("international enrolments (comparison)", "ln_int", ["ln_vac_lag"], {}),
        ("apprentices (trade fields)", "ln_app", ["ln_vac_lag"], {}),
        ("apprentices, same-year vacancies", "ln_app", ["ln_vac"], {}),
    ]
    rows = []
    for name, y, xs, kw in specs:
        m, d = fe_reg(p, y, xs, **kw)
        for x in xs:
            rows.append(dict(spec=name, outcome=y, regressor=x, b=m.params[x], se=m.bse[x],
                             lo=m.params[x] - 1.96 * m.bse[x], hi=m.params[x] + 1.96 * m.bse[x],
                             n=int(m.nobs), fields=d.field.nunique()))
    # trades vs non-trades
    for flag, lab in [(True, "trade fields"), (False, "non-trade fields")]:
        m, d = fe_reg(p[p.trade == flag], "ln_dom", ["ln_vac_lag"])
        rows.append(dict(spec=f"domestic enrolments, {lab}", outcome="ln_dom", regressor="ln_vac_lag", b=m.params["ln_vac_lag"],
                         se=m.bse["ln_vac_lag"], lo=m.params["ln_vac_lag"] - 1.96 * m.bse["ln_vac_lag"],
                         hi=m.params["ln_vac_lag"] + 1.96 * m.bse["ln_vac_lag"], n=int(m.nobs), fields=d.field.nunique()))
    R = pd.DataFrame(rows)
    R.to_csv(OUT / "estimates.csv", index=False)
    pr("\n== Elasticity of NZ training in a field to last year's Australian vacancies in matching occupations")
    pr(R.round(3).to_string(index=False))

    # raw picture: biggest swings
    sw = p[p.year.isin([2019, 2023])].pivot_table(index="field", columns="year", values=["domestic", "au_vac"])
    sw = sw.dropna()
    sw["d_ln_dom"] = np.log(sw[("domestic", 2023)] / sw[("domestic", 2019)])
    # vacancies for 2023 enrolments = 2022 average vs 2018 average
    vv = p.pivot_table(index="field", columns="year", values="ln_vac_lag")
    sw["d_ln_vac_lag"] = (vv[2023] - vv[2019]).reindex(sw.index)
    sw = sw[["d_ln_dom", "d_ln_vac_lag"]]
    sw.columns = ["d_ln_domestic_2019_23", "d_ln_au_vac_2018_22"]
    sw.to_csv(OUT / "long_difference_2019_2023.csv")
    pr("\n== Long difference: domestic enrolments 2019->2023 vs Australian vacancies 2018->2022 (log points)")
    pr(sw.sort_values("d_ln_au_vac_2018_22").round(2).to_string())
    pr("corr:", round(sw.corr().iloc[0, 1], 2))
    (OUT / "run_log.txt").write_text("\n".join(log), encoding="utf-8")


if __name__ == "__main__":
    main()
