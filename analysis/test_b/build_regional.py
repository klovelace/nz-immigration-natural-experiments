"""Test B, regional extension: region x industry and region panels, 2012Q1-2026Q3.

- MED base_anzsic1_region_visa: monthly headcount by region (16) x ANZSIC division (19) x visa type.
  Quarterly = mean of 3 months. Same worker groups as build_panel.py.
- HLFS (Stats NZ) employed / unemployed / not in labour force by regional council (12 areas), quarterly.
- Stats NZ migration by territorial authority and citizenship, years ended February 2014-2024
  (figure.nz), aggregated to MED regions: NZ-citizen net migration controls for locals leaving.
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

TA2REG = {
    "Northland": ["Far North District", "Whangarei District", "Kaipara District"],
    "Auckland": ["Auckland"],
    "Waikato": ["Hamilton City", "Hauraki District", "Matamata-Piako District", "Otorohanga District",
                "South Waikato District", "Thames-Coromandel District", "Waikato District", "Waipa District",
                "Waitomo District", "Taupo District"],
    "Bay of Plenty": ["Kawerau District", "Opotiki District", "Rotorua District", "Tauranga City",
                      "Western Bay of Plenty District", "Whakatane District"],
    "Gisborne": ["Gisborne District"],
    "Hawke's Bay": ["Central Hawke's Bay District", "Hastings District", "Napier City", "Wairoa District"],
    "Taranaki": ["New Plymouth District", "South Taranaki District", "Stratford District"],
    "Manawatu-Wanganui": ["Horowhenua District", "Manawatu District", "Palmerston North City", "Rangitikei District",
                          "Ruapehu District", "Tararua District", "Wanganui District"],
    "Wellington": ["Carterton District", "Kapiti Coast District", "Lower Hutt City", "Masterton District",
                   "Porirua City", "South Wairarapa District", "Upper Hutt City", "Wellington City"],
    "Tasman": ["Tasman District"], "Nelson": ["Nelson City"], "Marlborough": ["Marlborough District"],
    "West Coast": ["Buller District", "Grey District", "Westland District"],
    "Canterbury": ["Ashburton District", "Christchurch City", "Hurunui District", "Kaikoura District",
                   "Mackenzie District", "Selwyn District", "Timaru District", "Waimakariri District",
                   "Waimate District"],
    "Otago": ["Central Otago District", "Clutha District", "Dunedin City", "Queenstown-Lakes District",
              "Waitaki District"],
    "Southland": ["Gore District", "Invercargill City", "Southland District"],
}
TA_MAP = {ta: r for r, tas in TA2REG.items() for ta in tas}
# MED region -> HLFS area (series letter)
HLFS_AREA = {"Northland": "A", "Auckland": "B", "Waikato": "C", "Bay of Plenty": "D", "Gisborne": "E",
             "Hawke's Bay": "E", "Taranaki": "F", "Manawatu-Wanganui": "H", "Wellington": "I", "Tasman": "J",
             "Nelson": "J", "Marlborough": "J", "West Coast": "J", "Canterbury": "L", "Otago": "N",
             "Southland": "O"}
AREA_NAME = {"A": "Northland", "B": "Auckland", "C": "Waikato", "D": "Bay of Plenty", "E": "Gisborne / Hawke's Bay",
             "F": "Taranaki", "H": "Manawatu-Whanganui", "I": "Wellington",
             "J": "Tasman / Nelson / Marlborough / West Coast", "L": "Canterbury", "N": "Otago", "O": "Southland"}

# ---------------------------------------------------------------- MED region x division
z = zipfile.ZipFile(RAW / "mbie_med" / "migrant-employment-data-standard-output.zip")
m = pd.read_csv(z.open("base_anzsic1_region_visa.csv"))
m = m[~m.Region.isin(["Area Outside Region", "Unknown"]) & (m.ANZSIC1_Code != "Z")]
m["region"] = m.Region.str.replace(" Region", "", regex=False)
m["n"] = m.Number_of_People.fillna(0.0)
v = m.Visa_Type
m["grp"] = np.select([v.eq("NZ Citizen"), v.str.startswith("Recent Resident"),
                      v.isin(["Work - WHS", "Student", "Work - PSW"])],
                     ["citizen", "recent", "temp_flow"], default="temp_other")
m["q"] = pd.to_datetime(m.Date).dt.to_period("Q")
w = m.groupby(["region", "ANZSIC1_Code", "Date", "q", "grp"]).n.sum().unstack("grp", fill_value=0.0).reset_index()
w["temp"] = w.temp_flow + w.temp_other
w["migrant"] = w.temp + w.recent
w["total"] = w.citizen + w.migrant
cols = ["citizen", "recent", "temp_flow", "temp_other", "temp", "migrant", "total"]
cell = w.groupby(["region", "ANZSIC1_Code", "q"])[cols].mean().reset_index().rename(columns={"ANZSIC1_Code": "division"})
cell["cell"] = cell.region + "|" + cell.division

# check vs MED's own region totals
rv = pd.read_csv(z.open("base_region_visa.csv"))
rv = rv[rv.Date.str[:4] == "2019"]
rv["region"] = rv.Region.str.replace(" Region", "", regex=False)
chk = pd.DataFrame({"region_file": rv.groupby("region").Number_of_People.sum() / 12,
                    "sum_of_cells": cell[cell.q.astype(str).str[:4] == "2019"].groupby("region").total.sum() / 4}).dropna()
chk["ratio"] = chk.sum_of_cells / chk.region_file
print("MED check, 2019 average headcount: sum of region x division cells / region file")
print(chk.round(3).to_string())


def exposure(df, unit):
    base = df[df.q.astype(str).str[:4] == "2019"].groupby(unit)[cols].mean()
    return pd.DataFrame({"emp2019": base.total, "temp_share2019": 100 * base.temp / base.total,
                         "flow_share2019": 100 * base.temp_flow / base.total,
                         "migrant_share2019": 100 * base.migrant / base.total})


cell = cell.merge(exposure(cell, "cell"), left_on="cell", right_index=True)
reg = cell.groupby(["region", "q"])[cols].sum().reset_index()
reg = reg.merge(exposure(reg, "region"), left_on="region", right_index=True)

# industry-mix control: region's predicted local-employment change if each of its industries followed the
# national (leave-region-out) change for that industry. Stored as national division quarterly totals.
nat_div = cell.groupby(["division", "q"])[cols].sum().reset_index()
nat_div.assign(quarter=nat_div.q.astype(str)).drop(columns="q").to_csv(OUT / "national_division_quarterly.csv", index=False)

# ---------------------------------------------------------------- HLFS regional
def q_from_period(p):
    p = pd.Series(p).astype(float)
    y = p.astype(int)
    mth = ((p - y) * 100).round().astype(int)
    return pd.PeriodIndex.from_fields(year=y, quarter=(mth - 1) // 3 + 1, freq="Q")


lz = zipfile.ZipFile(RAW / "statsnz_economy" / "labour-market-statistics-september-2026-quarter.zip")
h = pd.read_csv(lz.open("labour-market-statistics-september-2026/hlfs-sep26qtr-csv.csv"), low_memory=False)
h = h[h.Group == "Labour Force Status by Sex by Regional Council"]
rows = []
for a in AREA_NAME:
    for code, name in (("A", "employed"), ("B", "unemployed"), ("C", "not_in_lf")):
        s = h[h.Series_reference == f"HLFQ.S2{code}3Q{a}"]
        if len(s):
            rows.append(pd.DataFrame({"area": a, "q": q_from_period(s.Period).values, "var": name,
                                      "value": s.Data_value.values}))
hl = pd.concat(rows).pivot_table(index=["area", "q"], columns="var", values="value").reset_index()
hl["area_name"] = hl.area.map(AREA_NAME)
hl["urate"] = 100 * hl.unemployed / (hl.employed + hl.unemployed)
if "not_in_lf" in hl:
    hl["erate"] = 100 * hl.employed / (hl.employed + hl.unemployed + hl.not_in_lf)

# ---------------------------------------------------------------- TA migration by citizenship -> region
t = pd.read_csv(RAW / "figurenz_district" / "migration_direction_citizenship_TA_YEFeb2014_2024.csv")
t["region"] = t["Territorial authority Code"].map(TA_MAP)
t = t.dropna(subset=["region"])
mig = (t[t.Measure == "Net migration"]
       .pivot_table(index=["region", "Year ended February"], columns="Country of citizenship", values="Value",
                    aggfunc="sum").reset_index())
mig = mig.rename(columns={"Year ended February": "ye_feb", "New Zealand": "net_nz",
                          "All countries excluding New Zealand": "net_non_nz", "All countries": "net_all",
                          "Australia": "net_au"})
unmapped = sorted(set(pd.read_csv(RAW / "figurenz_district" / "migration_direction_citizenship_TA_YEFeb2014_2024.csv")
                      ["Territorial authority Code"]) - set(TA_MAP))
print("\nTAs not mapped to a region (expected: totals, Chatham Islands, not stated):", unmapped)

# ---------------------------------------------------------------- save
for df, f in ((cell, "region_division_quarterly.csv"), (reg, "region_quarterly.csv"), (hl, "hlfs_region_quarterly.csv")):
    df.assign(quarter=df.q.astype(str)).drop(columns="q").to_csv(OUT / f, index=False)
mig.to_csv(OUT / "region_migration_citizenship_yefeb.csv", index=False)
reg_map = pd.DataFrame({"region": list(HLFS_AREA), "hlfs_area": list(HLFS_AREA.values())})
reg_map.to_csv(OUT / "region_to_hlfs_area.csv", index=False)

print(f"\ncells: {cell.cell.nunique()} region x division; regions: {reg.region.nunique()}; HLFS areas: {hl.area.nunique()}")
ex = reg[reg.q == pd.Period("2019Q4", "Q")][["region", "emp2019", "temp_share2019", "flow_share2019"]]
print("\n2019 exposure by region (% of employees):")
print(ex.sort_values("temp_share2019", ascending=False).round(1).to_string(index=False))
print("\nNZ-citizen net migration by region, years ended February:")
print(mig.pivot(index="region", columns="ye_feb", values="net_nz").loc[:, 2019:].round(0).to_string())
