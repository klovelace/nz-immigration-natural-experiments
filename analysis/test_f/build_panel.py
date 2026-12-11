"""Test F: build industry x March-year panels of capital, investment, output and migrant employment.

Three levels, because the sources publish at different detail:
  1. ~44 'units' = Stats NZ NZSIOC level-3 industry groups (national accounts detailed groups and AES level 3),
     with a few merged so every unit maps cleanly from ANZSIC subdivisions (MBIE MED employment):
     agriculture (AA11-AA14) and food manufacturing (CC11-CC14) are combined.
  2. 18 productivity-statistics industries (ANZSIC divisions; capital services, hours, MFP, output).
  3. 16 national-accounts high-level industries by asset type (plant, machinery and equipment).

Employment: MED (Test B build), average of the four quarters ending in the March quarter.
Exposure: 2019 calendar-year shares of employees on drained visa types (working holiday, student,
post-study: flow_share2019), on any temporary visa (temp_share2019), migrant share (temp + recent residents).
"""
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "raw" / "statsnz_capital"
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)
LOG = open(DATA / "build_log.txt", "w", encoding="utf-8")


def say(*a):
    m = " ".join(str(x) for x in a)
    print(m)
    LOG.write(m + "\n")


# ------------------------------------------------------------ crosswalk: ANZSIC subdivision -> unit
SUB2UNIT = {"A01": "AA1X", "A02": "AA31", "A04": "AA31", "A03": "AA21", "A05": "AA32",
            **{f"B{i:02d}": "BB11" for i in range(6, 11)},
            "C11": "CC1X", "C12": "CC15", "C13": "CC21", "C14": "CC31", "C15": "CC32", "C16": "CC41",
            "C17": "CC51", "C18": "CC52", "C19": "CC53", "C20": "CC61", "C21": "CC71", "C22": "CC72",
            "C23": "CC81", "C24": "CC82", "C25": "CC91",
            "D26": "DD11", "D27": "DD11", "D28": "DD12", "D29": "DD12",
            "E30": "EE11", "E31": "EE12", "E32": "EE13",
            **{f"F{i}": "FF11" for i in range(33, 39)},
            "G39": "GH11", "G40": "GH11", "G41": "GH12", "G42": "GH13", "G43": "GH13",
            "H44": "GH21", "H45": "GH21",
            "I46": "II11", "I47": "II12", "I48": "II12", "I49": "II12", "I50": "II12",
            "I51": "II13", "I52": "II13", "I53": "II13",
            "J54": "JJ11", "J55": "JJ11", "J56": "JJ11", "J57": "JJ11", "J58": "JJ12", "J59": "JJ12", "J60": "JJ12",
            "K62": "KK11", "K63": "KK12", "K64": "KK13", "L66": "LL11", "L67": "LL12",
            "M69": "MN11", "M70": "MN11", "N72": "MN21", "N73": "MN21",
            "O75": "OO1X", "O77": "OO1X", "P80": "PP11", "P81": "PP11", "P82": "PP11",
            "Q84": "QQ11", "Q85": "QQ11", "Q86": "QQ11", "Q87": "QQ11",
            "R89": "RS11", "R90": "RS11", "R91": "RS11", "R92": "RS11", "S94": "RS21", "S95": "RS21"}
NA2UNIT = {c: "AA1X" for c in ("AA11", "AA12", "AA13", "AA14")} | {c: "CC1X" for c in ("CC11", "CC12", "CC13", "CC14")} \
    | {c: "OO1X" for c in ("OO11", "OO21")}
AES2UNIT = {c: "AA1X" for c in ("AA11", "AA12", "AA13", "AA14")} | {"ZZ11": "CC1X", "BB": "BB11", "FF": "FF11"}
NONMARKET = {"OO1X", "PP11", "QQ11"}

DIV2PROD = {"A": "Agriculture, Forestry and Fishing", "B": "Mining", "C": "Manufacturing",
            "D": "Electricity, Gas, Water and Waste Services", "E": "Construction", "F": "Wholesale Trade",
            "G": "Retail Trade", "H": "Accommodation and Food Services", "I": "Transport, Postal and Warehousing",
            "J": "Information Media and Telecommunication", "K": "Financial and Insurance Services",
            "L": "Rental, Hiring and Real Estate Services", "M": "Professional, Scientific and Technical Services",
            "N": "Administrative and Support Services", "P": "Education and Training",
            "Q": "Health Care and Social Assistance", "R": "Arts and Recreation Services", "S": "Other Services"}
DIV2HIGH = {"A": "Agriculture, Forestry and Fishing", "B": "Mining", "C": "Manufacturing",
            "D": "Electricity, Gas, Water and Waste Services", "E": "Construction", "F": "Wholesale Trade",
            "G": "Retail Trade and Accommodation", "H": "Retail Trade and Accommodation",
            "I": "Transport, Postal and Warehousing", "J": "Information Media and Telecommunications",
            "K": "Financial and Insurance Services", "L": "Rental, Hiring and Real Estate Services",
            "M": "Professional, Scientific, Technical, Administrative and Support Services",
            "N": "Professional, Scientific, Technical, Administrative and Support Services",
            "O": "Public Administration and Safety", "P": "Education and Training",
            "Q": "Health Care and Social Assistance", "R": "Arts, Recreation and Other Services",
            "S": "Arts, Recreation and Other Services"}

# ------------------------------------------------------------ MED employment -> March years
s = pd.read_csv(HERE.parent / "test_b" / "data" / "subdivision_quarterly.csv")
s["unit"] = s.ANZSIC2_Code.map(SUB2UNIT)
s["div"] = s.ANZSIC2_Code.str[0]
missing = sorted(set(s.ANZSIC2_Code) - set(SUB2UNIT))
say("MED subdivisions not mapped:", missing)
q = pd.PeriodIndex(s.quarter, freq="Q")
s["myear"] = np.where(q.quarter == 1, q.year, q.year + 1)
s["cal2019"] = q.year == 2019
COLS = ["citizen", "recent", "temp_flow", "temp_other", "temp", "migrant", "total"]


def med_panel(key):
    d = s.dropna(subset=[key])
    nq = d.groupby([key, "myear"]).quarter.nunique()
    yr = d.groupby([key, "myear", "quarter"])[COLS].sum().groupby(level=[0, 1]).mean()
    yr = yr[nq.reindex(yr.index) == 4]
    e19 = d[d.cal2019].groupby([key, "quarter"])[COLS].sum().groupby(level=0).mean()
    ex = pd.DataFrame({"emp2019": e19.total, "flow_share2019": 100 * e19.temp_flow / e19.total,
                       "temp_share2019": 100 * e19.temp / e19.total, "migrant_share2019": 100 * e19.migrant / e19.total})
    out = yr.reset_index().rename(columns={"myear": "year", "total": "emp"}).merge(ex, left_on=key, right_index=True)
    return out


# ------------------------------------------------------------ national accounts, detailed industry groups
z = zipfile.ZipFile(RAW / "national-accounts-industry-production-and-investment-year-ended-march-2025.zip")
cs = pd.read_csv(z.open("na-nov2025-capital-stocks.csv"), low_memory=False)
gb = pd.read_csv(z.open("na-nov2025-gdp-breakdown.csv"), low_memory=False)
na = pd.concat([cs, gb])
na["year"] = na.Period.round().astype(int)
na["Data_value"] = pd.to_numeric(na.Data_value, errors="coerce")
det = na[na.Group.str.contains("detailed ind", case=False)].copy()
det["code"] = det.Series_reference.str[-4:]
det["unit"] = det.code.map(lambda c: NA2UNIT.get(c, c))
det["meas"] = det.Group.str.contains("Chain volume", case=False).map({True: "real", False: "nom"}) + ":" + det.Series_title_1
VARS = {"real:Net Capital Stock": "K_real", "nom:Net Capital Stock": "K_nom", "nom:Gross Fixed Capital Formation": "gfcf",
        "nom:Consumption of Fixed Capital": "cfc", "nom:Gross Domestic Product - production measure": "gdp_nom",
        "nom:Compensation Of Employees - received": "coe", "nom:Gross operating surplus and gross mixed income": "gos"}
det = det[det.meas.isin(VARS)]
say("NA detailed series per measure (codes):", det.groupby("meas").code.nunique().to_dict())
napan = det.groupby(["unit", "meas", "year"]).Data_value.sum(min_count=1).unstack("meas").rename(columns=VARS).reset_index()

# ------------------------------------------------------------ Annual Enterprise Survey
a = pd.read_csv(RAW / "annual-enterprise-survey-2025-financial-year-provisional.csv", low_memory=False, encoding="utf-8-sig")
a["Value"] = pd.to_numeric(a.Value.astype(str).str.replace(",", ""), errors="coerce")
a = a[(a.Industry_aggregation_NZSIOC == "Level 3") | a.Industry_code_NZSIOC.isin(["BB", "FF"])]
a["unit"] = a.Industry_code_NZSIOC.map(lambda c: AES2UNIT.get(c, c))
av = a.pivot_table(index=["unit", "Industry_code_NZSIOC", "Year"], columns="Variable_code", values="Value", aggfunc="first")
av["aes_emp"] = av.H01 * 1e6 / av.H34
aes = av.rename(columns={"H27": "aes_capex", "H26": "aes_fta", "H11": "aes_dep", "H12": "aes_wages", "H01": "aes_income",
                         "H28": "aes_disposals"})[["aes_capex", "aes_fta", "aes_dep", "aes_wages", "aes_income", "aes_disposals", "aes_emp"]]
aes = aes.groupby(level=["unit", "Year"]).sum(min_count=1).reset_index().rename(columns={"Year": "year"})

# ------------------------------------------------------------ unit panel
med_u = med_panel("unit")
P = med_u.merge(napan, on=["unit", "year"], how="left").merge(aes, on=["unit", "year"], how="left")
names = det.drop_duplicates("unit").set_index("unit").Series_title_2.to_dict()
names.update({"AA1X": "Agriculture (horticulture, sheep/beef, dairy, other livestock)", "CC1X": "Food product manufacturing",
              "OO1X": "Public administration and safety"})
P["name"] = P.unit.map(names)
P["market"] = ~P.unit.isin(NONMARKET)
P = P[(P.year >= 2012) & (P.year <= 2026)].sort_values(["unit", "year"])
P.to_csv(DATA / "unit_panel.csv", index=False)
say(f"\nUnit panel: {P.unit.nunique()} units ({P[P.market].unit.nunique()} market), years {P.year.min()}-{P.year.max()}")
chk = P[P.year == 2020]
say(f"Coverage YE Mar 2020: K_real in {chk.K_real.notna().sum()} units, gfcf {chk.gfcf.notna().sum()}, AES capex {chk.aes_capex.notna().sum()}")
say(f"MED employees YE Mar 2020 (all units): {chk.emp.sum():,.0f}; AES employee count: {chk.aes_emp.sum():,.0f}")
tot = na[(na.Series_reference == "SNEA.SG07RAC05K90ZZ99")].set_index("year").Data_value
say(f"Sum of detailed real K / NA total (2020): {chk.K_real.sum() / tot.get(2020, np.nan):.3f} (owner-occupied housing excluded)")
say(P[P.year == 2020][["unit", "name", "emp2019", "flow_share2019", "temp_share2019", "K_real", "gfcf", "aes_capex"]]
    .sort_values("flow_share2019", ascending=False).round(1).to_string(index=False))

# ------------------------------------------------------------ productivity statistics (18 industries)
p = pd.read_csv(RAW / "productivity-statistics-1978-2025.csv", low_memory=False)
p["year"] = p.Period.round().astype(int)
p = p[p.Group.str.contains("Industry Level") & (p.Series_title_3.isin(["Index", "Gross"]))]
p["v"] = p.Group.str.extract(r"Productivity (.+?) - Industry")[0] + ":" + p.Series_title_1
keep = {"Indexes:Capital": "cap_prod", "Indexes:Labour": "lab_prod", "Indexes:Multifactor": "mfp",
        "Input Series:Capital": "cap_input", "Input Series:Labour": "lab_input", "Input Series:Hours": "hours",
        "Input Series:Ratio (used in the capital-labour ratio)": "kl_ratio", "Output Series:Output": "output"}
p = p[p.v.isin(keep)]
pp = p.pivot_table(index=["Series_title_2", "year"], columns="v", values="Data_value", aggfunc="first").rename(columns=keep).reset_index()
pp = pp.rename(columns={"Series_title_2": "prod_ind"})
s["prod_ind"] = s["div"].map(DIV2PROD)
med_p = med_panel("prod_ind")
PP = med_p.merge(pp, on=["prod_ind", "year"], how="inner")
PP.to_csv(DATA / "prod_panel.csv", index=False)
say(f"\nProductivity panel: {PP.prod_ind.nunique()} industries, {PP.year.min()}-{PP.year.max()}; "
    f"hours present for {PP[PP.year == 2020].hours.notna().sum()}")
say(PP[PP.year == 2020][["prod_ind", "flow_share2019", "temp_share2019", "hours", "kl_ratio", "mfp"]].round(1).to_string(index=False))

# ------------------------------------------------------------ high-level industry x asset (plant, machinery, equipment)
hl = na[na.Group.str.contains("ind grps by asset|industry groups by asset|high-level industry groups by asset", case=False)].copy()
hl["meas"] = np.where(hl.Group.str.contains("Chain volume", case=False), "K_real", np.where(
    hl.Series_title_1 == "Net Capital Stock", "K_nom", "gfcf"))
hl = hl.rename(columns={"Series_title_3": "high_ind", "Series_title_2": "asset"})
hl = hl[hl.asset.isin(["Plant machinery and equipment", "Intangible Fixed Assets", "Transport equipment",
                       "Non residential buildings", "Other construction"])]
hp = hl.pivot_table(index=["high_ind", "year"], columns=["meas", "asset"], values="Data_value", aggfunc="sum")
hp.columns = [f"{m}|{a}" for m, a in hp.columns]
hp = hp.reset_index()
s["high_ind"] = s["div"].map(DIV2HIGH)
med_h = med_panel("high_ind")
HP = med_h.merge(hp, on=["high_ind", "year"], how="inner")
HP["market"] = ~HP.high_ind.isin(["Public Administration and Safety", "Education and Training", "Health Care and Social Assistance"])
HP.to_csv(DATA / "asset_panel.csv", index=False)
say(f"\nAsset panel: {HP.high_ind.nunique()} industries; columns {[c for c in HP.columns if '|' in c]}")
LOG.close()
