"""Test A: build the district (territorial authority) panel.

Outputs (in this folder):
  district_annual.csv   one row per TA x year ended February (YE Feb)
  district_monthly_rent.csv  TA x month rents, plus fixed exposure measures
  shift_share_groups.csv     origin groups used for the instrument, with national sizes

Sources (raw/):
  tenancy_bonds/figurenz_rent_bonds_by_TA_monthly.csv   MBIE bond data via figure.nz, 1993-02..2026-09
  figurenz_district/migration_direction_citizenship_TA_YEFeb2014_2024.csv   Stats NZ, 12/16-month rule
  figurenz_district/census_birthplace_age_TA_2013_2018_2023.csv  census usually resident population
  statsnz_district_extracts/consents_TA_monthly_dwellings.csv    Stats NZ building consents
  processed/arrivals_by_country_citizenship_visa_monthly.csv     national arrivals by country of last residence
  processed/arrivals_by_region_citizenship_visa_monthly.csv      same, by region of last residence

Year convention: "year" = year ended February, so 2024 covers Mar 2023 - Feb 2024.
Census nights (Mar 2013 / Mar 2018 / Mar 2023) line up with the start of a YE Feb year:
the census count is treated as the population at the end of February of that year.
"""
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]           # nz_immigration/
RAW, PROC = ROOT / "raw", ROOT / "processed"
DROP_TA = {"Chatham Islands", "Area Outside Territorial Authority", "New Zealand",
           "Not applicable/not stated"}

# census broad region -> Stats NZ region of last residence (the 5 regions in the arrivals file)
CENSUS_BROAD_TO_REGION = {
    "Australia": "Oceania and Antarctica", "Pacific Islands": "Oceania and Antarctica",
    "Other Oceania and Antarctica": "Oceania and Antarctica",
    "North-West Europe": "Europe", "Southern and Eastern Europe": "Europe",
    "North Africa and the Middle East": "Africa and the Middle East",
    "Sub-Saharan Africa": "Africa and the Middle East",
    "South-East Asia": "Asia", "North-East Asia": "Asia", "Southern and Central Asia": "Asia",
    "Americas": "The Americas",
}
# census birthplace code -> arrivals country name, where they differ
CODE_TO_ARRIVALS = {
    "England": "United Kingdom", "Scotland": "United Kingdom", "Wales": "United Kingdom",
    "Northern Ireland": "United Kingdom", "Channel Islands": "United Kingdom",
    "Czech Republic": "Czech Republic (to Sep 2018), Czechia (from Oct 2018)",
}
NOT_COUNTRIES = {"Total Stated", "Total all countries", "New Zealand", "Overseas", "At sea",
                 "Not elsewhere included"}


def ye_feb(period: pd.Series) -> pd.Series:
    """Map a monthly period (Timestamp) to its year ended February."""
    return period.dt.year + (period.dt.month >= 3).astype(int)


def parse_infoshare_period(s: pd.Series) -> pd.Series:
    """'2026.1' means October (month padded on the right), '2026.01' January."""
    yr, mo = s.str.split(".", expand=True)[0], s.str.split(".", expand=True)[1]
    return pd.to_datetime(yr + "-" + mo.str.ljust(2, "0") + "-01")


# ---------------------------------------------------------------- census
def load_census():
    c = pd.read_csv(RAW / "figurenz_district/census_birthplace_age_TA_2013_2018_2023.csv",
                    low_memory=False)
    c = c[(c.Unit == "Count") & (c["Age group"] == "total")]
    c = c.rename(columns={"Territorial authority": "ta", "Birthplace Code": "bcode",
                          "Birthplace": "bname", "Year": "census", "Value": "n"})
    c["n"] = pd.to_numeric(c.n, errors="coerce").fillna(0)   # confidential cells -> 0 (small)
    # walk the birthplace list in order to attach each country to its census broad region
    order = c[["bname", "bcode"]].drop_duplicates().reset_index(drop=True)
    broad, cur = {}, None
    for name, code in order.itertuples(index=False):
        if name in CENSUS_BROAD_TO_REGION:
            cur = name
        broad[code] = cur
    broad["Zambia"] = "Sub-Saharan Africa"   # listed under South-East Asia in the source table
    broad["Australia"] = "Australia"
    c["broad"] = c.bcode.map(broad)
    return c


def population(c: pd.DataFrame) -> pd.DataFrame:
    """Census usually resident population by TA, interpolated log-linearly to each YE Feb year;
    2024+ extrapolated at each TA's 2018-23 growth rate."""
    p = c[c.bcode == "Total all countries"].pivot_table(index="ta", columns="census", values="n")
    rows = []
    for y in range(2009, 2027):
        if y <= 2018:
            a, b = (2013, 2018) if y >= 2013 else (2013, 2018)
        else:
            a, b = 2018, 2023
        g = np.log(p[b] / p[a]) / (b - a)
        rows.append(pd.DataFrame({"ta": p.index, "year": y, "pop": p[a] * np.exp(g * (y - a))}))
    return pd.concat(rows, ignore_index=True)


# ---------------------------------------------------------------- shift-share instrument
def shift_share(c: pd.DataFrame):
    arr = pd.read_csv(PROC / "arrivals_by_country_citizenship_visa_monthly.csv")
    arr = arr[arr.citizenship == "non-NZ"]
    arr["year"] = ye_feb(pd.to_datetime(arr.year_month))
    by_cty = arr.groupby(["year", "country_last_residence"]).estimate.sum()
    reg = pd.read_csv(PROC / "arrivals_by_region_citizenship_visa_monthly.csv")
    reg = reg[reg.citizenship == "non-NZ"]
    reg["year"] = ye_feb(pd.to_datetime(reg.year_month))
    by_reg = reg.groupby(["year", "region_last_residence"]).estimate.sum()

    s13 = c[(c.census == 2013) & ~c.bcode.isin(NOT_COUNTRIES)].copy()
    s13 = s13[~s13.bcode.str.startswith("Total ")]
    s13["region"] = s13.broad.map(lambda b: CENSUS_BROAD_TO_REGION.get(b, "Oceania and Antarctica"
                                                                       if b == "Australia" else None))
    s13["arr_name"] = s13.bcode.map(lambda k: CODE_TO_ARRIVALS.get(k, k))
    countries = set(by_cty.index.get_level_values(1))
    s13["matched"] = s13.arr_name.isin(countries)
    # group: matched country, else "Other <region>" residual
    s13["group"] = np.where(s13.matched, s13.arr_name, "Other " + s13.region.astype(str))
    stock = s13.groupby(["ta", "group"]).n.sum()
    share = stock / stock.groupby("group").transform("sum")          # TA share of NZ stock, 2013

    # national arrivals by group and year: matched countries directly; residual = region - matched
    matched = sorted(s13.loc[s13.matched, "arr_name"].unique())
    m_region = s13[s13.matched].drop_duplicates("arr_name").set_index("arr_name").region
    A = by_cty.unstack()[matched]
    resid = by_reg.unstack().drop(columns=["Not Stated"], errors="ignore").copy()
    for cty in matched:
        resid[m_region[cty]] -= A[cty]
    resid.columns = ["Other " + r for r in resid.columns]
    A = A.join(resid).stack().rename("arrivals").reset_index().rename(columns={"level_1": "group"})
    A.columns = ["year", "group", "arrivals"]

    z = share.rename("share").reset_index().merge(A, on="group")
    z["pred"] = z.share * z.arrivals
    pred = z.groupby(["ta", "year"]).pred.sum().rename("pred_nonnz_arrivals").reset_index()
    groups = (stock.groupby("group").sum().rename("stock_2013").to_frame()
              .join(A.groupby("group").arrivals.mean().rename("mean_annual_arrivals")))
    resid_neg = (A[A.group.str.startswith("Other ")].arrivals < 0).sum()
    return pred, groups, resid_neg


# ---------------------------------------------------------------- outcomes
def rents():
    r = pd.read_csv(RAW / "tenancy_bonds/figurenz_rent_bonds_by_TA_monthly.csv")
    r = r.rename(columns={"Territorial authority": "ta", "Month": "month"})
    keep = {"Geometric mean rent for residential properties": "rent_gmean",
            "Median rent for residential properties": "rent_median",
            "Lower quartile rent for residential properties": "rent_lq",
            "Upper quartile rent for residential properties": "rent_uq",
            "Lodged bonds for residential properties": "bonds_lodged",
            "Active bonds for residential properties": "bonds_active"}
    r = r[r.Measure.isin(keep)]
    r["Measure"] = r.Measure.map(keep)
    m = r.pivot_table(index=["ta", "month"], columns="Measure", values="Value").reset_index()
    m["month"] = pd.to_datetime(m.month)
    return m


def consents():
    d = pd.read_csv(RAW / "statsnz_district_extracts/consents_TA_monthly_dwellings.csv", dtype=str)
    d = d[(d.Series_title_2 == "Dwelling units") & (d.Series_title_3 == "New")
          & (d.Series_title_4 == "Number")]
    d["month"] = parse_infoshare_period(d.Period)
    d["new_dwellings"] = pd.to_numeric(d.Data_value)
    d = d.rename(columns={"Series_title_1": "ta"})
    d["ta"] = d.ta.str.replace(r" (District|City)$", "", regex=True)
    return d[["ta", "month", "new_dwellings"]]


def strip_accents(s: pd.Series) -> pd.Series:
    import unicodedata
    return s.map(lambda x: "".join(ch for ch in unicodedata.normalize("NFKD", x)
                                   if not unicodedata.combining(ch)))


def migration():
    """District migration. From YE Feb 2019 a large and growing share of arrivals has no district
    ('Not applicable/not stated': 36% of non-NZ arrivals in 2019, 86% in 2020, 66% in 2024), so
    allocated counts understate recent flows. `alloc_share_*` records the allocated share each year
    and `*_scaled` columns gross allocated counts up to the national total, which assumes the
    unallocated arrivals are spread like the allocated ones."""
    m = pd.read_csv(RAW / "figurenz_district/migration_direction_citizenship_TA_YEFeb2014_2024.csv")
    m = m.rename(columns={"Year ended February": "year", "Territorial authority": "ta"})
    key = {("Migrant arrivals", "All countries excluding New Zealand"): "nonnz_arr",
           ("Migrant departures", "All countries excluding New Zealand"): "nonnz_dep",
           ("Net migration", "All countries excluding New Zealand"): "nonnz_net",
           ("Migrant arrivals", "New Zealand"): "nz_arr",
           ("Migrant departures", "New Zealand"): "nz_dep",
           ("Net migration", "New Zealand"): "nz_net",
           ("Net migration", "All countries"): "all_net"}
    m["var"] = [key.get((a, b)) for a, b in zip(m.Measure, m["Country of citizenship"])]
    m = m.dropna(subset=["var"])
    w = m.pivot_table(index=["ta", "year"], columns="var", values="Value").reset_index()
    tas = ~w.ta.isin(DROP_TA)
    for v in ["nonnz_arr", "nz_arr"]:
        nat = w[w.ta == "New Zealand"].set_index("year")[v]
        alloc = w[tas].groupby("year")[v].sum()
        share = (alloc / nat).rename(f"alloc_share_{v}")
        w = w.merge(share, left_on="year", right_index=True, how="left")
        w[f"{v}_scaled"] = w[v] / w[f"alloc_share_{v}"]
    return w


# ---------------------------------------------------------------- build
def main():
    c = load_census()
    pop = population(c)
    pred, groups, resid_neg = shift_share(c)
    rm = rents()
    cons = consents()
    mig = migration()

    # consents names drop macrons ('Whangarei'); map them onto the rent/census names
    unmatched = sorted(set(cons.ta) - set(rm.ta) - {"New Zealand"})
    plain = dict(zip(strip_accents(pd.Series(sorted(rm.ta.unique()))), sorted(rm.ta.unique())))
    plain["Wanganui"] = "Whanganui"
    cons["ta"] = strip_accents(cons.ta).map(lambda x: plain.get(x, x))
    unmatched_after = sorted(set(cons.ta) - set(rm.ta) - DROP_TA - {"Chatham Islands Territory"})

    rm["year"] = ye_feb(rm.month)
    cons["year"] = ye_feb(cons.month)
    ra = rm.groupby(["ta", "year"]).agg(
        rent_gmean=("rent_gmean", "mean"), rent_median=("rent_median", "mean"),
        rent_lq=("rent_lq", "mean"), rent_uq=("rent_uq", "mean"),
        bonds_lodged=("bonds_lodged", "sum"), bonds_active=("bonds_active", "mean"),
        n_months=("rent_gmean", "count")).reset_index()
    ca = cons.groupby(["ta", "year"]).agg(new_dwellings=("new_dwellings", "sum"),
                                         cons_months=("new_dwellings", "count")).reset_index()

    p = (ra.merge(pop, on=["ta", "year"], how="left")
           .merge(ca, on=["ta", "year"], how="left")
           .merge(mig, on=["ta", "year"], how="left")
           .merge(pred, on=["ta", "year"], how="left"))
    p = p[~p.ta.isin(DROP_TA) & p.year.between(2009, 2026)]
    p = p[p.n_months == 12].drop(columns="n_months")      # full YE Feb years only (to Feb 2026)
    p = p[p.cons_months.fillna(12) == 12].drop(columns="cons_months")
    p = p.sort_values(["ta", "year"]).reset_index(drop=True)

    g = p.groupby("ta")
    p["pop_lag"] = g["pop"].shift(1)
    for v in ["nonnz_arr", "nonnz_net", "nz_net", "all_net", "nz_arr", "nonnz_arr_scaled",
              "nz_arr_scaled"]:
        p[f"{v}_pc"] = 100 * p[v] / p.pop_lag                    # per 100 residents
    pop13 = pop[pop.year == 2013].set_index("ta")["pop"]
    p["z_pred_pc"] = 100 * p.pred_nonnz_arrivals / p.ta.map(pop13)
    for v in ["rent_gmean", "rent_median", "rent_lq", "rent_uq"]:
        p[f"dlog_{v}"] = 100 * g[v].transform(lambda s: np.log(s).diff())
    p["dwellings_per_1000"] = 1000 * p.new_dwellings / p.pop_lag
    p["log_bonds_active"] = np.log(p.bonds_active)

    # monthly rents + fixed exposure for the border event study
    base = p[p.year.between(2015, 2019)].groupby("ta")
    expo = pd.DataFrame({"exposure_nonnz_arr_pc_1519": base.nonnz_arr_pc.mean(),
                         "exposure_pred_pc_1519": base.z_pred_pc.mean(),
                         "pop_2018": pop[pop.year == 2018].set_index("ta")["pop"]})
    mm = rm[~rm.ta.isin(DROP_TA)].merge(expo, left_on="ta", right_index=True, how="inner")
    mm = mm.merge(cons[["ta", "month", "new_dwellings"]], on=["ta", "month"], how="left")

    p.to_csv(HERE / "district_annual.csv", index=False)
    mm.to_csv(HERE / "district_monthly_rent.csv", index=False)
    groups.to_csv(HERE / "shift_share_groups.csv")

    # ------------------------------------------------------------ checks
    print(f"annual panel: {len(p)} rows, {p.ta.nunique()} TAs, years {p.year.min()}-{p.year.max()}")
    print(f"monthly rent: {len(mm)} rows, {mm.month.min():%Y-%m}..{mm.month.max():%Y-%m}")
    print(f"consents TA names not in rent data (before/after fix): {unmatched} / {unmatched_after}")
    nz = c[(c.bcode == "Total all countries") & (c.ta == "New Zealand")].set_index("census").n
    print("census NZ total by year:", nz.to_dict(), "| TA sum:",
          c[(c.bcode == "Total all countries") & ~c.ta.isin(DROP_TA)].groupby("census").n.sum().to_dict())
    print(f"shift-share groups: {len(groups)}; residual-year cells < 0: {resid_neg}")
    tot = groups.mean_annual_arrivals.sum()
    print(f"instrument covers {tot:,.0f} non-NZ arrivals/yr on average; "
          f"largest groups: {groups.mean_annual_arrivals.nlargest(6).round(0).to_dict()}")
    mig_nz = mig[mig.ta == "New Zealand"].set_index("year").nonnz_arr
    mig_sum = mig[~mig.ta.isin(DROP_TA)].groupby("year").nonnz_arr.sum()
    print("TA non-NZ arrivals sum / NZ total (district allocation rate):",
          (mig_sum / mig_nz).round(3).to_dict())
    nat = pred.groupby("year").pred_nonnz_arrivals.sum()
    print("predicted arrivals summed over TAs (should equal national matched arrivals):",
          nat.loc[2014:2024].round(0).to_dict())
    print("missing cells in key columns (years 2015-2024):")
    print(p[p.year.between(2015, 2024)][["dlog_rent_gmean", "nonnz_net_pc", "nz_net_pc",
                                         "z_pred_pc", "dwellings_per_1000"]].isna().sum().to_dict())


if __name__ == "__main__":
    main()
