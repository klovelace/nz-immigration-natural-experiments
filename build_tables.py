"""Build analysis-ready tables for the NZ immigration study from the files in raw/.

Run from the project root:
    .venv\\Scripts\\python nz_immigration\\build_tables.py

Writes CSVs to nz_immigration/processed/ and prints reconciliation checks.
Rule used throughout: Stats NZ files carry built-in TOTAL and region-subtotal
rows, so every "leaf" table drops them and every total comes from the
published TOTAL rows, never from summing leaves.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import economy  # noqa: E402

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"
OUT = HERE / "processed"
STATS = RAW / "statsnz_migration_2026-09"
PREFIX = "international-migration-september-2026-"

REGION_SUBTOTALS = {
    "Asia", "Europe", "Africa and the Middle East",
    "Oceania and Antarctica", "The Americas",
}
VISA_COLS = {
    "Resident": "visa_resident",
    "Work": "visa_work",
    "Student": "visa_student",
    "Visitor": "visa_visitor",
    "NZ and Australian citizens": "visa_nz_aus_citizen",
    "Other": "visa_other",
}
VISA_START = "2003-07"  # before this ~70% of arrivals are coded "Other"
COVID_CLOSED = ("2020-03", "2022-07")  # border closed 19 Mar 2020, fully reopened 31 Jul 2022


def log(msg: str) -> None:
    print(msg, flush=True)


def save(df: pd.DataFrame, name: str) -> None:
    path = OUT / name
    df.to_csv(path, index=False)
    log(f"  wrote {name:48s} {len(df):>8,} rows x {df.shape[1]} cols")


# --------------------------------------------------------------------------
# Stats NZ monthly flows
# --------------------------------------------------------------------------
def load_statsnz():
    cit = pd.read_csv(STATS / f"{PREFIX}citizenship-by-visa-by-country-of-last-permanent-residence.csv")
    age = pd.read_csv(STATS / f"{PREFIX}estimated-migration-by-age-and-sex.csv")
    for df in (cit, age):
        df["provisional"] = df["status"].eq("Provisional")
    return cit, age


def build_age_sex(age: pd.DataFrame) -> pd.DataFrame:
    leaf = age[(age.sex != "TOTAL") & (age.age != "TOTAL")].copy()
    leaf["age_lower"] = leaf["age"].str.extract(r"^(\d+)").astype(int)
    leaf = leaf.sort_values(["year_month", "direction", "sex", "age_lower"])
    return leaf[["year_month", "direction", "sex", "age", "age_lower",
                 "estimate", "standard_error", "provisional"]]


def build_country_visa(cit: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    base = cit[(cit.citizenship != "TOTAL") & (cit.visa != "TOTAL")]
    is_region = base.country_of_residence.isin(REGION_SUBTOTALS)
    keep = ["year_month", "citizenship", "visa", "estimate", "standard_error", "provisional"]
    leaf = base[~is_region & (base.country_of_residence != "TOTAL")]
    leaf = leaf[["year_month", "country_of_residence"] + keep[1:]].rename(
        columns={"country_of_residence": "country_last_residence"})
    region = base[is_region | base.country_of_residence.eq("Not Stated")]
    region = region[["year_month", "country_of_residence"] + keep[1:]].rename(
        columns={"country_of_residence": "region_last_residence"})
    return (leaf.sort_values(["year_month", "country_last_residence", "citizenship", "visa"]),
            region.sort_values(["year_month", "region_last_residence", "citizenship", "visa"]))


def build_monthly_panel(cit: pd.DataFrame, age: pd.DataFrame, policy: pd.DataFrame) -> pd.DataFrame:
    tot = age[(age.sex == "TOTAL") & (age.age == "TOTAL")]
    est = tot.pivot(index="year_month", columns="direction", values="estimate")
    se = tot.pivot(index="year_month", columns="direction", values="standard_error")
    p = pd.DataFrame({
        "arrivals": est["Arrivals"], "departures": est["Departures"], "net": est["Net"],
        "arrivals_se": se["Arrivals"], "departures_se": se["Departures"], "net_se": se["Net"],
    })
    p["provisional"] = tot[tot.direction == "Net"].set_index("year_month")["provisional"]

    # arrivals by citizenship (published totals across visa and country)
    c = cit[(cit.visa == "TOTAL") & (cit.country_of_residence == "TOTAL") & (cit.citizenship != "TOTAL")]
    c = c.pivot(index="year_month", columns="citizenship", values="estimate")
    p["arrivals_nz_citizen"] = c.get("NZ")
    p["arrivals_non_nz_citizen"] = c.get("non-NZ")

    # arrivals by visa (all citizenships); blank before the visa coding starts
    v = cit[(cit.citizenship == "TOTAL") & (cit.country_of_residence == "TOTAL") & (cit.visa != "TOTAL")]
    v = v.pivot(index="year_month", columns="visa", values="estimate").rename(columns=VISA_COLS)
    v = v.reindex(columns=list(VISA_COLS.values())).fillna(0)
    v.loc[v.index < VISA_START] = np.nan
    p = p.join(v)

    # arrivals by region of last residence (all citizenships, all visas)
    r = cit[(cit.citizenship == "TOTAL") & (cit.visa == "TOTAL")
            & cit.country_of_residence.isin(REGION_SUBTOTALS | {"Not Stated"})]
    r = r.pivot(index="year_month", columns="country_of_residence", values="estimate").fillna(0)
    r.columns = ["from_" + c.lower().replace(" and the ", "_").replace(" and ", "_")
                 .replace("the ", "").replace(" ", "_") for c in r.columns]
    p = p.join(r)

    # age structure of arrivals and departures (prime working age 20-39)
    leaf = age[(age.sex == "TOTAL") & (age.age != "TOTAL") & (age.direction != "Net")].copy()
    leaf["lo"] = leaf.age.str.extract(r"^(\d+)").astype(int)
    for d, col in (("Arrivals", "arrivals_age20_39_share"), ("Departures", "departures_age20_39_share")):
        sub = leaf[leaf.direction == d]
        prime = sub[sub.lo.between(20, 35)].groupby("year_month").estimate.sum()
        allages = sub.groupby("year_month").estimate.sum()
        p[col] = (prime / allages).round(4)

    p = p.reset_index().rename(columns={"index": "year_month"})
    p["date"] = pd.to_datetime(p.year_month + "-01")
    p["year"] = p.date.dt.year
    p["month"] = p.date.dt.month
    p["covid_border_closed"] = p.year_month.between(*COVID_CLOSED).astype(int)
    p["visa_coded"] = (p.year_month >= VISA_START).astype(int)

    # policy events that took effect in each month (from the starter timeline)
    pol = policy.assign(year_month=policy.date.str[:7])
    ev = pol.groupby("year_month").event.agg(" | ".join)
    p["policy_events"] = p.year_month.map(ev).fillna("")

    first = ["year_month", "date", "year", "month", "provisional"]
    return p[first + [c for c in p.columns if c not in first]]


# --------------------------------------------------------------------------
# figure.nz annual by citizenship (has departures, which Stats NZ CSVs lack)
# --------------------------------------------------------------------------
def build_annual_citizenship() -> pd.DataFrame:
    f = pd.read_csv(RAW / "figurenz" / "migration_by_direction_citizenship_annual_2001_2025.csv",
                    encoding="utf-8-sig")
    f = f[f.Variable.isin(["Estimate", "Standard error of estimate"])]
    f["provisional"] = f["Metadata 1"].eq("Provisional")
    measure = {"Migrant arrivals": "arrivals", "Migrant departures": "departures", "Net migration": "net"}
    f["m"] = f.Measure.map(measure) + np.where(f.Variable.eq("Estimate"), "", "_se")
    w = f.pivot_table(index=["Year", "Country of citizenship"], columns="m", values="Value", aggfunc="first")
    prov = f.groupby(["Year", "Country of citizenship"]).provisional.any()
    w = w.join(prov).reset_index().rename(columns={"Year": "year", "Country of citizenship": "citizenship"})
    w["citizenship_group"] = np.select(
        [w.citizenship.eq("All countries"), w.citizenship.eq("All countries excluding New Zealand"),
         w.citizenship.eq("New Zealand")],
        ["total", "non_nz_total", "nz"], "country")
    cols = ["year", "citizenship", "citizenship_group", "arrivals", "departures", "net",
            "arrivals_se", "departures_se", "net_se", "provisional"]
    return w[[c for c in cols if c in w.columns]].sort_values(["year", "citizenship"])


def build_annual_panel(monthly: pd.DataFrame, annual_cit: pd.DataFrame) -> pd.DataFrame:
    count_cols = ["arrivals", "departures", "net", "arrivals_nz_citizen", "arrivals_non_nz_citizen",
                  *VISA_COLS.values(),
                  *[c for c in monthly.columns if c.startswith("from_")]]
    a = monthly.groupby("year")[count_cols].sum(min_count=1)
    a["months"] = monthly.groupby("year").size()
    a["complete_year"] = (a.months == 12).astype(int)
    a["any_provisional"] = monthly.groupby("year").provisional.any().astype(int)
    vis = monthly[monthly.visa_coded == 1].groupby("year").size()
    a.loc[a.index.isin(vis[vis < 12].index) | ~a.index.isin(vis.index), list(VISA_COLS.values())] = np.nan
    # departures by citizenship from figure.nz (calendar years, through 2025)
    for grp, pre in (("nz", "nz_citizen"), ("non_nz_total", "non_nz_citizen")):
        g = annual_cit[annual_cit.citizenship_group == grp].set_index("year")
        a[f"departures_{pre}"] = g["departures"]
        a[f"net_{pre}"] = g["net"]
    # MBIE visa decisions (flows: annual sum) and migrant stock (level at last month of year)
    if "mbie_covered" in monthly:
        mm = monthly[monthly.mbie_covered == 1]
        dec = [c for c in monthly.columns if c.startswith(("residence_", "work_approved", "work_declined"))]
        sums = mm.groupby("year")[dec].sum(min_count=1)
        sums[mm.groupby("year").size() < 12] = np.nan  # partial years (2016, 2026) left blank
        a = a.join(sums)
        stock = [c for c in monthly.columns if c.startswith("stock_")]
        a = a.join(mm.sort_values("year_month").groupby("year")[stock].last())
    a = a.reset_index()
    first = ["year", "months", "complete_year", "any_provisional"]
    return a[first + [c for c in a.columns if c not in first]]


# --------------------------------------------------------------------------
# INZ formatted Excel reports
# --------------------------------------------------------------------------
def _cell(v):
    """Return (value, suppressed) for an INZ report cell."""
    if isinstance(v, str) and v.strip() == "<=5":
        return np.nan, True
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return 0.0, False  # blank inside a data row = no applications
    return float(v), False


def parse_aewv_sheet(df: pd.DataFrame, label: str) -> pd.DataFrame:
    hdr_row = next(i for i in range(len(df)) if (df.iloc[i].astype(str) == "Submitted Total").any())
    hdr = df.iloc[hdr_row]
    label_col = next(j for j, v in hdr.items() if isinstance(v, str) and v not in ("",) and "Total" not in v
                     and "Offshore" not in v)
    val_cols = {j: v for j, v in hdr.items() if isinstance(v, str) and ("Total" in v or "Offshore" in v)}
    recs = []
    for i in range(hdr_row + 1, len(df)):
        row = df.iloc[i]
        vals = [row[j] for j in val_cols]
        if all(pd.isna(x) for x in vals):
            continue
        name = row[label_col]
        name = "Not recorded" if pd.isna(name) else str(name).strip()
        for j, h in val_cols.items():
            stage, loc = h.split(" ", 1)
            val, sup = _cell(row[j])
            recs.append({label: name, "stage": stage.lower(), "location": loc.lower(),
                         "applicants": val, "suppressed": sup})
    return pd.DataFrame(recs)


def build_aewv() -> dict[str, pd.DataFrame]:
    x = pd.read_excel(RAW / "inz_reports" / "AEWV-Data-Report.xlsx", sheet_name=None, header=None)
    out = {
        "aewv_by_month.csv": parse_aewv_sheet(x["Status and month"], "month"),
        "aewv_by_nationality.csv": parse_aewv_sheet(x["Status and nationality"], "nationality"),
        "aewv_by_sector.csv": parse_aewv_sheet(x["Status and sector"], "sector"),
        "aewv_by_occupation.csv": parse_aewv_sheet(x["Status and occupation"], "occupation"),
    }
    m = out["aewv_by_month.csv"]
    last = m.month.max()
    m["partial_month"] = m.month.eq(last)  # report extracted 3 Nov 2026
    return out


def build_rse() -> pd.DataFrame:
    df = pd.read_excel(RAW / "inz_reports" / "RSE-Website-Stats.xlsx", sheet_name="RSE arrivals", header=None)
    yr_row = next(i for i in range(len(df)) if (df.iloc[i].astype(str) == "2012/13").any())
    years = df.iloc[yr_row].copy()
    sexes = df.iloc[yr_row + 1]
    reg_col = next(j for j, v in years.items() if v == "Region")
    nat_col = next(j for j, v in years.items() if v == "Nationality")
    years = years.where(years.astype(str).str.match(r"^\d{4}/\d{2}$")).ffill()
    cols = [(j, years[j], sexes[j]) for j in df.columns if isinstance(sexes[j], str) and pd.notna(years[j])]
    recs, region = [], None
    for i in range(yr_row + 2, len(df)):
        row = df.iloc[i]
        if pd.notna(row[reg_col]):
            region = str(row[reg_col]).strip()
        if region == "Total" or pd.isna(row[nat_col]):
            continue
        for j, fy, sex in cols:
            val, sup = _cell(row[j])
            recs.append({"financial_year": fy, "region_first_arrival": region,
                         "nationality": str(row[nat_col]).strip(), "sex": sex,
                         "arrivals": val, "suppressed": sup})
    r = pd.DataFrame(recs)
    r["fy_end_year"] = r.financial_year.str[:4].astype(int) + 1
    r["partial_year"] = r.financial_year.eq(r.financial_year.max())
    # published Total row for reconciliation
    tot_i = next(i for i in range(yr_row + 2, len(df)) if str(df.iloc[i][reg_col]).strip() == "Total")
    tot = {(fy, sex): _cell(df.iloc[tot_i][j]) for j, fy, sex in cols}
    r.attrs["published_total"] = tot
    totals = pd.DataFrame([{"financial_year": fy, "sex": sex, "arrivals": v, "suppressed": s}
                           for (fy, sex), (v, s) in tot.items()])
    totals["fy_end_year"] = totals.financial_year.str[:4].astype(int) + 1
    totals["partial_year"] = totals.financial_year.eq(totals.financial_year.max())
    r.attrs["totals_table"] = totals
    return r


# --------------------------------------------------------------------------
# MBIE Migration Data Explorer downloads (people, random-rounded to base 3)
# --------------------------------------------------------------------------
MBIE = RAW / "mbie_explorer"


def _mbie(name: str) -> pd.DataFrame:
    df = pd.read_csv(MBIE / name)
    df.columns = [c.lower().replace(" ", "_") for c in df.columns]
    df = df.rename(columns={"count": "people", "application_substream": "substream",
                            "application_stream": "stream", "decision_type": "decision"})
    df.insert(0, "year_month", df.pop("date").str[:7])
    return df


def build_mbie() -> dict[str, pd.DataFrame]:
    streams = _mbie("R1_residence_decisions_monthly_stream_substream_decision.csv")
    smap = streams.groupby("substream").stream.agg(lambda s: s.mode().iat[0])
    multi = streams.groupby("substream").stream.nunique()
    if (multi > 1).any():
        log(f"  [note] substreams in more than one stream (mapped to most common): {list(multi[multi > 1].index)}")

    def with_stream(df):
        df.insert(1, "stream", df.substream.map(smap))
        return df

    out = {
        "residence_decisions_by_nationality_monthly.csv":
            with_stream(_mbie("R1_residence_decisions_monthly_substream_decision_nationality.csv")),
        "residence_decisions_by_age_gender_monthly.csv":
            with_stream(_mbie("R1_residence_decisions_monthly_substream_decision_age_gender.csv")),
        "work_decisions_by_nationality_monthly.csv":
            _mbie("W1_work_decisions_monthly_substream_decision_nationality.csv"),
        "work_decisions_by_age_gender_monthly.csv":
            _mbie("W1_work_decisions_monthly_substream_decision_age_gender.csv"),
        "migrant_population_by_visa_nationality_monthly.csv":
            _mbie("POP_migrant_population_monthly_visatype_nationality.csv"),
    }
    # explorer pads with zero rows
    return {k: df[df.people.ne(0)].reset_index(drop=True) for k, df in out.items()}


def add_mbie_to_panel(monthly: pd.DataFrame, mb: dict[str, pd.DataFrame]) -> pd.DataFrame:
    res = mb["residence_decisions_by_nationality_monthly.csv"]
    work = mb["work_decisions_by_nationality_monthly.csv"]
    pop = mb["migrant_population_by_visa_nationality_monthly.csv"]
    cols = {}
    ra = res[res.decision == "Approved"]
    cols["residence_approved"] = ra.groupby("year_month").people.sum()
    for st, name in (("Business / Skilled", "skilled"), ("Family", "family"),
                     ("International / Humanitarian", "humanitarian")):
        cols[f"residence_approved_{name}"] = ra[ra.stream == st].groupby("year_month").people.sum()
    cols["residence_approved_2021rv"] = ra[ra.substream == "2021 Resident Visa"].groupby("year_month").people.sum()
    cols["residence_declined"] = res[res.decision == "Declined"].groupby("year_month").people.sum()
    wa = work[work.decision == "Approved"]
    cols["work_approved"] = wa.groupby("year_month").people.sum()
    for sub, name in (("Skilled Work", "skilled_work"), ("Working Holiday", "working_holiday"),
                      ("Relationship", "relationship"), ("Work -RSE", "rse"),
                      ("Job Search", "post_study")):
        cols[f"work_approved_{name}"] = wa[wa.substream == sub].groupby("year_month").people.sum()
    cols["work_declined"] = work[work.decision == "Declined"].groupby("year_month").people.sum()
    for vt, name in (("Work", "work"), ("Student", "student"), ("Recent Resident", "recent_resident"),
                     ("Other", "other")):
        cols[f"stock_{name}_visa"] = pop[pop.visa_type == vt].groupby("year_month").people.sum()
    add = pd.DataFrame(cols)
    covered = add.index.min()
    add = add.reindex(monthly.year_month)
    add.loc[add.index >= covered] = add.loc[add.index >= covered].fillna(0)
    out = monthly.join(add, on="year_month")
    out["mbie_covered"] = (out.year_month >= covered).astype(int)
    return out


# --------------------------------------------------------------------------
# Quarterly panel: migration summed to quarters + quarterly economy
# --------------------------------------------------------------------------
def build_quarterly_panel(monthly: pd.DataFrame, econ_q: pd.DataFrame) -> pd.DataFrame:
    m = monthly.copy()
    m["quarter_end"] = pd.PeriodIndex(m.year_month, freq="M").asfreq("Q").asfreq("M", "end").strftime("%Y-%m")
    sums = ["arrivals", "departures", "net", "arrivals_nz_citizen", "arrivals_non_nz_citizen",
            *VISA_COLS.values(), *[c for c in m.columns if c.startswith("from_")],
            *[c for c in m.columns if c.startswith(("residence_", "work_approved", "work_declined"))]]
    g = m.groupby("quarter_end")
    q = g[sums].sum(min_count=3)
    q[[c for c in VISA_COLS.values()]] = g[list(VISA_COLS.values())].sum(min_count=3)
    stocks = [c for c in m.columns if c.startswith("stock_")]
    q = q.join(g[stocks].last())
    q["months"] = g.size()
    q["provisional"] = g.provisional.any().astype(int)
    q["covid_border_closed"] = g.covid_border_closed.max()
    q["mbie_covered"] = g.mbie_covered.min()
    q = q[q.months == 3].drop(columns="months")
    q = q.join(econ_q.set_index("quarter_end"), how="left")
    q.index.name = "quarter_end"
    q = q.reset_index()
    q.insert(1, "year", q.quarter_end.str[:4].astype(int))
    q.insert(2, "quarter", q.quarter_end.str[5:7].astype(int) // 3)
    return q


# --------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------
def reconcile(cit, age, monthly, annual_cit, cv_leaf, region, aewv, rse, mb) -> list[str]:
    problems = []

    def check(name, ok, detail=""):
        log(f"  [{'ok' if ok else 'FAIL'}] {name}{(' - ' + detail) if detail else ''}")
        if not ok:
            problems.append(name)

    # 1 arrivals: age/sex file TOTAL == citizenship file TOTAL, every month
    ct = cit[(cit.citizenship == "TOTAL") & (cit.visa == "TOTAL") & (cit.country_of_residence == "TOTAL")]
    diff = (monthly.set_index("year_month").arrivals - ct.set_index("year_month").estimate).abs().max()
    check("arrivals agree between the two Stats NZ files (monthly)", diff == 0, f"max abs diff {diff}")
    # 2 net = arrivals - departures
    d = (monthly.arrivals - monthly.departures - monthly.net).abs().max()
    check("net = arrivals - departures", d <= 1, f"max abs diff {d} (rounding)")
    # 3 NZ + non-NZ arrivals == total
    d = (monthly.arrivals_nz_citizen + monthly.arrivals_non_nz_citizen - monthly.arrivals).abs()
    check("NZ + non-NZ arrivals = total", d.max() <= 2, f"max abs diff {d.max()}")
    # 4 visa leaves sum to total from 2003-07
    vs = monthly[monthly.visa_coded == 1][list(VISA_COLS.values())].sum(axis=1)
    d = (vs - monthly[monthly.visa_coded == 1].arrivals).abs()
    check("visa types sum to total arrivals (2003-07 on)", d.max() <= 3, f"max abs diff {d.max()}")
    # 5 regions + Not Stated sum to total
    rc = [c for c in monthly.columns if c.startswith("from_")]
    d = (monthly[rc].sum(axis=1) - monthly.arrivals).abs()
    check("regions + not stated sum to total arrivals", d.max() <= 3, f"max abs diff {d.max()}")
    # 6 country leaves sum to region totals (all months)
    leaf_tot = cv_leaf.groupby("year_month").estimate.sum()
    reg_tot = region.groupby("year_month").estimate.sum()
    rel = ((leaf_tot - reg_tot).abs() / reg_tot).max()
    check("country leaves sum to region subtotals", rel < 0.01, f"max relative diff {rel:.4%}")
    # 7 age/sex leaves sum to TOTAL
    leaf = age[(age.sex != "TOTAL") & (age.age != "TOTAL")].groupby(["year_month", "direction"]).estimate.sum()
    tot = age[(age.sex == "TOTAL") & (age.age == "TOTAL")].set_index(["year_month", "direction"]).estimate
    d = (leaf - tot).abs().max()
    check("age x sex cells sum to TOTAL", d <= 25, f"max abs diff {d}")
    # 8 figure.nz annual vs Stats NZ monthly (different vintages, so revisions expected in recent years)
    fz = annual_cit[annual_cit.citizenship_group == "total"].set_index("year")
    m = monthly.groupby("year")[["arrivals", "departures"]].sum()
    j = fz[["arrivals", "departures"]].join(m.add_suffix("_statsnz")).dropna()
    j["arr_rel"] = (j.arrivals - j.arrivals_statsnz).abs() / j.arrivals_statsnz
    j["dep_rel"] = (j.departures - j.departures_statsnz).abs() / j.departures_statsnz
    # figure.nz is an older vintage: 2001-2021 match exactly; 2022+ were revised by Stats NZ since.
    final_years = j[j.index <= 2021]
    check("figure.nz annual totals match Stats NZ (2001-2021; later years revised since)",
          final_years[["arr_rel", "dep_rel"]].max().max() < 0.005,
          f"max rel diff {final_years[['arr_rel','dep_rel']].max().max():.3%}; "
          f"2024-25 diffs {j.loc[j.index >= 2024, ['arr_rel','dep_rel']].round(4).values.tolist()}")
    # 9 figure.nz: NZ + non-NZ = total
    g = annual_cit.pivot_table(index="year", columns="citizenship_group", values="departures", aggfunc="sum")
    d = (g["nz"] + g["non_nz_total"] - g["total"]).abs().max()
    check("figure.nz NZ + non-NZ departures = total", d <= 3, f"max abs diff {d}")
    # 10 AEWV: monthly submitted sums to report status total (Table 1 total 235,110)
    sub = aewv["aewv_by_month.csv"]
    s = sub[(sub.stage == "submitted") & (sub.location == "total")]
    total = s.applicants.sum()
    check("AEWV monthly submitted sums to published total 235,110",
          abs(total - 235110) <= 6 * s.suppressed.sum() + 5,
          f"sum {total:,.0f}, {s.suppressed.sum()} suppressed cells")
    # 11 RSE: region x nationality cells vs published Total row.
    # The source's cells do not add to its Total exactly (people counted in more than one
    # region row; the Total counts each person once). Expect small gaps, except the
    # COVID border years 2020/21 and 2021/22, where the cells overshoot by 12% and 9%.
    pub = rse.attrs["published_total"]
    COVID_FY = {"2020/21", "2021/22"}
    gaps = []
    for (fy, sex), (val, sup) in pub.items():
        if sup or np.isnan(val) or sex == "(not recorded)":
            continue
        cells = rse[(rse.financial_year == fy) & (rse.sex == sex)]
        lo = cells.arrivals.sum() + cells.suppressed.sum()      # each <=5 cell is 1..5
        hi = cells.arrivals.sum() + 5 * cells.suppressed.sum()
        # gap = how far the published total sits outside the possible range of the cells
        out = max(lo - val, val - hi, 0)
        gaps.append((fy, sex, val, (lo + hi) / 2, out / val))
    normal = [g for g in gaps if g[0] not in COVID_FY]
    worst = max(normal, key=lambda g: abs(g[4]))
    check("RSE cells within 3% of published totals, allowing for suppression (non-COVID years)",
          abs(worst[4]) < 0.03, f"worst {worst[0]} {worst[1]}: total {worst[2]:.0f}, "
          f"cells ~{worst[3]:.0f}, outside range by {worst[4]:.1%}")
    covid = ", ".join(f"{g[0]} {g[1]} {g[4]:+.1%}" for g in gaps if g[0] in COVID_FY)
    # 12 MBIE: two breakdowns of the same dataset give the same totals (base-3 rounding noise only)
    for a, b, lab in (("residence_decisions_by_nationality_monthly.csv", "residence_decisions_by_age_gender_monthly.csv", "residence"),
                      ("work_decisions_by_nationality_monthly.csv", "work_decisions_by_age_gender_monthly.csv", "work")):
        ta, tb = mb[a].people.sum(), mb[b].people.sum()
        check(f"MBIE {lab} decisions: nationality and age/gender files agree", abs(ta / tb - 1) < 0.001,
              f"{ta:,.0f} vs {tb:,.0f}")
    # 13 MBIE vs INZ AEWV report: AEWV approvals sit inside "Skilled Work" work approvals
    sw = mb["work_decisions_by_nationality_monthly.csv"]
    sw = sw[(sw.decision == "Approved") & (sw.substream == "Skilled Work") & sw.year_month.between("2023-07", "2026-06")].people.sum()
    am = aewv["aewv_by_month.csv"]
    av = am[(am.stage == "approved") & (am.location == "total") & am.month.between("2023-07", "2026-06")].applicants.sum()
    check("AEWV approvals <= MBIE Skilled Work approvals (Jul 2023-Jun 2026)", av <= sw * 1.02,
          f"AEWV {av:,.0f} vs Skilled Work {sw:,.0f} people")
    log(f"  [note] RSE COVID-year gaps (known source issue; use rse_arrivals_totals.csv for totals): {covid}")
    return problems


def main() -> int:
    OUT.mkdir(exist_ok=True)
    policy = pd.read_csv(HERE / "policy_timeline.csv")

    log("Loading Stats NZ files...")
    cit, age = load_statsnz()

    log("Building economy tables (streams large Stats NZ files)...")
    econ_q = economy.build_quarterly()
    econ_m = economy.build_monthly(econ_q)
    econ_a = economy.build_annual(econ_q, econ_m)
    save(econ_q, "economy_quarterly.csv")
    save(econ_m, "economy_monthly.csv")
    save(econ_a, "economy_annual.csv")

    log("Building tables:")
    mb = build_mbie()
    monthly = add_mbie_to_panel(build_monthly_panel(cit, age, policy), mb)
    monthly = monthly.merge(econ_m.drop(columns=[c for c in econ_m.columns if c.startswith("oecd_")]),
                            on="year_month", how="left")
    save(monthly, "flows_monthly.csv")
    panel_q = build_quarterly_panel(monthly, econ_q.drop(columns=[c for c in econ_q.columns if c.startswith("oecd_")]))
    save(panel_q, "panel_quarterly.csv")
    for name, df in mb.items():
        save(df, name)
    age_sex = build_age_sex(age)
    save(age_sex, "flows_by_age_sex_monthly.csv")
    cv_leaf, region = build_country_visa(cit)
    save(cv_leaf, "arrivals_by_country_citizenship_visa_monthly.csv")
    save(region, "arrivals_by_region_citizenship_visa_monthly.csv")
    annual_cit = build_annual_citizenship()
    save(annual_cit, "flows_by_citizenship_annual.csv")
    annual = build_annual_panel(monthly, annual_cit)
    econ_cols = [c for c in econ_a.columns if c not in annual.columns or c == "year"]
    annual = annual.merge(econ_a[econ_cols], on="year", how="left")
    save(annual, "flows_annual.csv")
    aewv = build_aewv()
    for name, df in aewv.items():
        save(df, name)
    rse = build_rse()
    save(rse, "rse_arrivals_by_region_nationality.csv")
    save(rse.attrs["totals_table"], "rse_arrivals_totals.csv")

    log("Reconciliation:")
    problems = reconcile(cit, age, monthly, annual_cit, cv_leaf, region, aewv, rse, mb)
    problems += economy.checks(econ_q, log)
    # quarterly panel arrivals equal the monthly sums
    qa = panel_q.set_index("quarter_end").arrivals
    mq = monthly.assign(qe=pd.PeriodIndex(monthly.year_month, freq="M").asfreq("Q").asfreq("M", "end")
                        .strftime("%Y-%m")).groupby("qe").arrivals.sum().reindex(qa.index)
    ok = bool((qa == mq).all())
    log(f"  [{'ok' if ok else 'FAIL'}] quarterly panel arrivals = sum of monthly arrivals ({len(qa)} quarters)")
    if not ok:
        problems.append("quarterly panel arrivals")
    log(f"{len(problems)} check(s) failed" if problems else "All checks passed.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
