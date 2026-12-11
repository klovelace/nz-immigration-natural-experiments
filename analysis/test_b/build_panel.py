"""Test B panel: industry x quarter, 2012Q1-2026Q3.

Sources
- MBIE Migrant Employment Data (MED), standard output, Sept 2026 release
  (raw/mbie_med/migrant-employment-data-standard-output.zip): monthly PAYE headcount by
  ANZSIC subdivision x visa type. Quarterly value = mean of the 3 months.
- Stats NZ Labour Cost Index (LCI), private sector, salary and ordinary-time wage rates by
  industry group (fixed job descriptions, so not affected by who fills the jobs).
- Stats NZ GDP(P), chain volume, seasonally adjusted, by ANZSIC06 industry group.
- Stats NZ QES average ordinary-time hourly earnings (composition-affected, secondary).

Worker groups (MED visa types)
- citizen : 'NZ Citizen' = NZ citizens and anyone resident for 5+ years ("locals")
- recent  : Recent Resident - Skilled / Other (resident < 5 years)
- temp    : all work visas, Student, Other
- temp_flow : Working Holiday, Student, Post-study work -- the visa types that depend on a
  steady stream of new arrivals, so they drained away when the border shut
- migrant = temp + recent (a temp worker granted residence, e.g. the 2021 Resident Visa,
  stays a migrant, so conversions do not show up as a fall)
"""
import sys, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "raw"
OUT = Path(__file__).resolve().parent / "data"
OUT.mkdir(exist_ok=True)

# ---------------------------------------------------------------- industry groups
# group code -> (label, ANZSIC2 codes, QES group)
GROUPS = {
    "AA1": ("Agriculture", ["A01"], None),
    "AA2": ("Forestry and logging", ["A03"], "Forestry and Mining"),
    "AA3": ("Fishing, aquaculture & farm support", ["A02", "A04", "A05"], None),
    "BB1": ("Mining", ["B06", "B07", "B08", "B09", "B10"], "Forestry and Mining"),
    "CC1": ("Food & beverage manufacturing", ["C11", "C12"], "Manufacturing"),
    "CC2": ("Textile & clothing manufacturing", ["C13"], "Manufacturing"),
    "CC3": ("Wood & paper manufacturing", ["C14", "C15"], "Manufacturing"),
    "CC4": ("Printing", ["C16"], "Manufacturing"),
    "CC5": ("Petroleum, chemical & plastics mfg", ["C17", "C18", "C19"], "Manufacturing"),
    "CC6": ("Non-metallic mineral mfg", ["C20"], "Manufacturing"),
    "CC7": ("Metal product mfg", ["C21", "C22"], "Manufacturing"),
    "CC8": ("Machinery & transport equipment mfg", ["C23", "C24"], "Manufacturing"),
    "CC9": ("Furniture & other mfg", ["C25"], "Manufacturing"),
    "DD1": ("Electricity, gas, water & waste", ["D26", "D27", "D28", "D29"],
            "Electricity, Gas, Water and Waste Services"),
    "EE1": ("Construction", ["E30", "E31", "E32"], "Construction"),
    "FF1": ("Wholesale trade", ["F33", "F34", "F35", "F36", "F37", "F38"], "Wholesale Trade"),
    "GH1": ("Retail trade", ["G39", "G40", "G41", "G42", "G43"], "Retail Trade"),
    "GH2": ("Accommodation & food services", ["H44", "H45"], "Accommodation and Food Services"),
    "II1": ("Transport, postal & warehousing", ["I46", "I47", "I48", "I49", "I50", "I51", "I52", "I53"],
            "Transport, Postal and Warehousing"),
    "JJ1": ("Information media & telecoms", ["J54", "J55", "J56", "J57", "J58", "J59", "J60"],
            "Information Media and Telecommunications"),
    "KK1": ("Financial & insurance", ["K62", "K63", "K64"], "Financial and Insurance Services"),
    "LL1": ("Rental, hiring & real estate", ["L66", "L67"], "Rental, Hiring and Real Estate Services"),
    "MN1": ("Professional, scientific & technical", ["M69", "M70"],
            "Professional, Scientific, Technical, Administrative and Support Services"),
    "MN2": ("Administrative & support", ["N72", "N73"],
            "Professional, Scientific, Technical, Administrative and Support Services"),
    "PP1": ("Education & training", ["P80", "P81", "P82"], "Education and Training"),
    "QQ1": ("Health care & social assistance", ["Q84", "Q85", "Q86", "Q87"], "Health Care and Social Assistance"),
    "RS1": ("Arts & recreation", ["R89", "R90", "R91", "R92"], "Arts, Recreation and Other Services"),
    "RS2": ("Other services", ["S94", "S95", "S96"], "Arts, Recreation and Other Services"),
}
A2G = {a: g for g, (_, codes, _) in GROUPS.items() for a in codes}
# LCI private-sector series suffix for each group (LCIQ.SG41xx)
LCI_CODE = {"AA1": "A1", "AA2": "A2", "AA3": "A3", "BB1": "B9", "CC1": "C0", "CC2": "C1", "CC3": "C2",
            "CC4": "C3", "CC5": "C4", "CC6": "C5", "CC7": "C6", "CC8": "C7", "CC9": "C8", "DD1": "D9",
            "EE1": "E9", "FF1": "F9", "GH1": "G1", "GH2": "G2", "II1": "I9", "JJ1": "J9", "KK1": "K9",
            "LL1": "L9", "MN1": "M1", "MN2": "M2", "PP1": "P9", "QQ1": "Q9", "RS1": "R1", "RS2": "R2"}
TOURISM = ["GH2", "RS1", "II1"]  # accommodation & food, arts & recreation, transport (air travel)

# ---------------------------------------------------------------- MED
z = zipfile.ZipFile(RAW / "mbie_med" / "migrant-employment-data-standard-output.zip")
m = pd.read_csv(z.open("base_anzsic2_visa.csv"))
m["n"] = m.Number_of_People.fillna(0.0)  # suppressed cells (<6 people or <3 employers) -> 0
v = m.Visa_Type
m["grp"] = np.select(
    [v.eq("NZ Citizen"), v.str.startswith("Recent Resident"),
     v.isin(["Work - WHS", "Student", "Work - PSW"])],
    ["citizen", "recent", "temp_flow"], default="temp_other")
m["date"] = pd.to_datetime(m.Date)
m["q"] = m.date.dt.to_period("Q")
prov_from = m.loc[m.Status.eq("Provisional"), "date"].min()

wide = (m.groupby(["ANZSIC2_Code", "ANZSIC2_Description", "date", "q", "grp"]).n.sum()
          .unstack("grp", fill_value=0.0).reset_index())
wide["temp"] = wide.temp_flow + wide.temp_other
wide["migrant"] = wide.temp + wide.recent
wide["total"] = wide.citizen + wide.migrant
# visa-type detail for the national picture
nat_visa = m.groupby(["date", "Visa_Type"]).n.sum().unstack()
nat_visa.to_csv(OUT / "med_national_by_visa_monthly.csv")

cols = ["citizen", "recent", "temp_flow", "temp_other", "temp", "migrant", "total"]
sub_q = (wide.groupby(["ANZSIC2_Code", "ANZSIC2_Description", "q"])[cols].mean().reset_index())
sub_q = sub_q[~sub_q.ANZSIC2_Code.str.startswith(("Z", "O76", "S96"))]
sub_q["group"] = sub_q.ANZSIC2_Code.map(A2G)
sub_q["division"] = sub_q.ANZSIC2_Code.str[0]
grp_q = sub_q.dropna(subset=["group"]).groupby(["group", "q"])[cols].sum().reset_index()

# check: subdivision sums vs MED's own division totals (rounding/suppression loss)
d1 = pd.read_csv(z.open("base_anzsic1_visa.csv"))
d1 = d1[d1.Date.str[:4] == "2019"].groupby("ANZSIC1_Code").Number_of_People.sum() / 12
s2 = sub_q[sub_q.q.astype(str).str[:4] == "2019"].groupby("division").total.sum() / 4
chk = pd.DataFrame({"division_file": d1, "sum_of_subdivisions": s2}).dropna()
chk["ratio"] = chk.sum_of_subdivisions / chk.division_file
print("MED check, 2019 average headcount: sum of subdivisions / division file")
print(chk.round(3).to_string())

# ---------------------------------------------------------------- LCI, GDP, QES
def q_from_period(p):
    p = pd.Series(p).astype(float)
    y = p.astype(int)
    mth = ((p - y) * 100).round().astype(int)
    return pd.PeriodIndex.from_fields(year=y, quarter=(mth - 1) // 3 + 1, freq="Q")

lz = zipfile.ZipFile(RAW / "statsnz_economy" / "labour-market-statistics-september-2026-quarter.zip")
lci = pd.read_csv(lz.open("labour-market-statistics-september-2026/lci-sep26qtr-csv.csv"), low_memory=False)
rows = []
for g, c in LCI_CODE.items():
    s = lci[lci.Series_reference == f"LCIQ.SG41{c}"]
    rows.append(pd.DataFrame({"group": g, "q": q_from_period(s.Period).values, "lci": s.Data_value.values}))
lci_q = pd.concat(rows)

gdp = pd.read_csv(RAW / "statsnz_economy" / "gross-domestic-product-june-2026-quarter.csv", low_memory=False)
gdp = gdp[gdp.Group == "Series, GDP(P), Chain volume, Seasonally adjusted, ANZSIC06 industry groups"]
gdp_q = pd.DataFrame({"group": gdp.Series_reference.str[-3:].values,
                      "q": q_from_period(gdp.Period).values, "gdp": gdp.Data_value.values})

qes = pd.read_csv(lz.open("labour-market-statistics-september-2026/qes-sep26qtr-csv.csv"), low_memory=False)
qes = qes[(qes.Group == "Average Hourly Earnings by Industry (ANZSIC06) and Sex")
          & (qes.Series_title_2 == "Total Both Sexes") & (qes.Series_title_3 == "Ordinary Time Hourly")]
qes_q = pd.DataFrame({"qes_group": qes.Series_title_1.values, "q": q_from_period(qes.Period).values,
                      "qes_ahe": qes.Data_value.values})

# ---------------------------------------------------------------- assemble group panel
panel = (grp_q.merge(lci_q, on=["group", "q"], how="left")
              .merge(gdp_q, on=["group", "q"], how="left"))
panel["label"] = panel.group.map(lambda g: GROUPS[g][0])
panel["qes_group"] = panel.group.map(lambda g: GROUPS[g][2])
panel = panel.merge(qes_q, on=["qes_group", "q"], how="left")
panel["tourism"] = panel.group.isin(TOURISM).astype(int)
panel["provisional"] = (panel.q.dt.end_time >= prov_from).astype(int)
panel = panel[(panel.q >= pd.Period("2012Q1", "Q"))]


def add_exposure(df, unit):
    base = df[df.q.astype(str).str[:4] == "2019"].groupby(unit)[cols].mean()
    e = pd.DataFrame({
        "emp2019": base.total,
        "temp_share2019": 100 * base.temp / base.total,
        "flow_share2019": 100 * base.temp_flow / base.total,
        "migrant_share2019": 100 * base.migrant / base.total,
    })
    return df.merge(e, left_on=unit, right_index=True, how="left")


panel = add_exposure(panel, "group")
sub_q = add_exposure(sub_q, "ANZSIC2_Code")
for df in (panel, sub_q):
    df["quarter"] = df.q.astype(str)
panel.drop(columns="q").to_csv(OUT / "group_quarterly.csv", index=False)
sub_q.drop(columns="q").to_csv(OUT / "subdivision_quarterly.csv", index=False)

# ---------------------------------------------------------------- summary
print(f"\nProvisional MED data from {prov_from:%Y-%m}")
print(f"group panel: {panel.group.nunique()} groups x {panel.quarter.nunique()} quarters "
      f"({panel.quarter.min()}-{panel.quarter.max()}); LCI non-missing {panel.lci.notna().mean():.0%}, "
      f"GDP {panel.gdp.notna().mean():.0%}")
print(f"subdivision panel: {sub_q.ANZSIC2_Code.nunique()} subdivisions")
ex = (panel[panel.quarter == "2019Q4"][["group", "label", "emp2019", "temp_share2019", "flow_share2019",
                                         "migrant_share2019"]].sort_values("temp_share2019", ascending=False))
print("\n2019 exposure by industry group (% of employees):")
print(ex.round(1).to_string(index=False))
nat = panel.groupby("quarter")[cols].sum()
print("\nNational headcount (000s), Q2 each year:")
print((nat[nat.index.str.endswith("Q2")] / 1000).round(0).to_string())
