"""Test N(a): does immigration lower trust? Stats NZ General Social Survey, 2016 and 2023 (YE April 2024).

Data (figure.nz copies of the GSS well-being tables): share of people 15+ rating generalised trust in
"people in New Zealand" 0-4, 5-6, 7-8, 9-10, by region and by migrant status.

Three checks:
 1. Who trusts: NZ-born vs long-term vs recent migrants, 2016 and 2023.
 2. 2023 cross-section of 12 regions: trust vs overseas-born share (census 2023). Because migrants report
    higher trust, the regional average is also converted to an implied NZ-born figure by removing
    migrants at the national migrant trust level.
 3. 2016 -> 2023 change for 5 region groups comparable across the two surveys, vs non-NZ arrivals
    2016-2023 per 100 residents (Test A district panel), using the implied NZ-born figure.
Only 12 and 5 data points: this can rule out a strong pattern, not a modest one.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)
RAW = ROOT / "raw/figurenz_jn"

REGION = {  # TA -> 2023 GSS region
    "Far North": "Northland", "Whangārei": "Northland", "Kaipara": "Northland", "Auckland": "Auckland",
    "Thames-Coromandel": "Waikato", "Hauraki": "Waikato", "Waikato": "Waikato", "Matamata-Piako": "Waikato",
    "Hamilton": "Waikato", "Waipā": "Waikato", "Ōtorohanga": "Waikato", "South Waikato": "Waikato",
    "Waitomo": "Waikato", "Taupō": "Waikato", "Western Bay of Plenty": "Bay of Plenty",
    "Tauranga": "Bay of Plenty", "Rotorua": "Bay of Plenty", "Whakatāne": "Bay of Plenty",
    "Kawerau": "Bay of Plenty", "Ōpōtiki": "Bay of Plenty", "Gisborne": "Gisborne, Hawke's Bay",
    "Wairoa": "Gisborne, Hawke's Bay", "Hastings": "Gisborne, Hawke's Bay", "Napier": "Gisborne, Hawke's Bay",
    "Central Hawke's Bay": "Gisborne, Hawke's Bay", "New Plymouth": "Taranaki", "Stratford": "Taranaki",
    "South Taranaki": "Taranaki", "Ruapehu": "Manawatū-Whanganui", "Whanganui": "Manawatū-Whanganui",
    "Rangitīkei": "Manawatū-Whanganui", "Manawatū": "Manawatū-Whanganui",
    "Palmerston North": "Manawatū-Whanganui", "Tararua": "Manawatū-Whanganui",
    "Horowhenua": "Manawatū-Whanganui", "Kāpiti Coast": "Wellington", "Porirua": "Wellington",
    "Upper Hutt": "Wellington", "Lower Hutt": "Wellington", "Wellington": "Wellington",
    "Masterton": "Wellington", "Carterton": "Wellington", "South Wairarapa": "Wellington",
    "Tasman": "Nelson, Tasman, Marlborough, West Coast", "Nelson": "Nelson, Tasman, Marlborough, West Coast",
    "Marlborough": "Nelson, Tasman, Marlborough, West Coast", "Buller": "Nelson, Tasman, Marlborough, West Coast",
    "Grey": "Nelson, Tasman, Marlborough, West Coast", "Westland": "Nelson, Tasman, Marlborough, West Coast",
    "Kaikōura": "Canterbury", "Hurunui": "Canterbury", "Waimakariri": "Canterbury", "Christchurch": "Canterbury",
    "Selwyn": "Canterbury", "Ashburton": "Canterbury", "Timaru": "Canterbury", "Mackenzie": "Canterbury",
    "Waimate": "Canterbury", "Waitaki": "Otago", "Central Otago": "Otago", "Queenstown-Lakes": "Otago",
    "Dunedin": "Otago", "Clutha": "Otago", "Southland": "Southland", "Gore": "Southland", "Invercargill": "Southland",
}
GROUP5 = {"Auckland": "Auckland", "Wellington": "Wellington", "Canterbury": "Canterbury",
          "Northland": "Rest of North Island", "Waikato": "Rest of North Island",
          "Bay of Plenty": "Rest of North Island", "Gisborne, Hawke's Bay": "Rest of North Island",
          "Taranaki": "Rest of North Island", "Manawatū-Whanganui": "Rest of North Island",
          "Nelson, Tasman, Marlborough, West Coast": "Rest of South Island", "Otago": "Rest of South Island",
          "Southland": "Rest of South Island"}
G16 = {"Northland, Bay of Plenty, Gisborne": "Rest of North Island",
       "Rest of North Island": "Rest of North Island"}


def gss():
    a = pd.read_csv(RAW / "gss_wellbeing_2016.csv")
    a = a[(a["Measured variable"] == "Generalised Trust for people") & (a.Unit == "Estimated percent of population")]
    b = pd.read_csv(RAW / "gss_wellbeing_YEApr2024.csv")
    b = b[(b["Measured variable"] == "Trust held for people in New Zealand") & (b.Unit == "Estimate")]
    out = []
    for yr, d in [(2016, a), (2023, b)]:
        w = d.pivot_table(index=["Cross analysis variable", "Category"], columns="Response category", values="Value")
        w["high"] = w["7 to 8"] + w["9 to 10"]
        w["low"] = w["0 to 4"]
        w["year"] = yr
        out.append(w[["low", "high", "year"]].reset_index())
    return pd.concat(out)


def main():
    log = []

    def pr(*s):
        line = " ".join(str(x) for x in s)
        print(line)
        log.append(line)

    t = gss()
    mig = t[t["Cross analysis variable"].isin(["Migrant status", "Total"])]
    pr("== Trust by migrant status (% of people 15+)")
    pr(mig.pivot_table(index="Category", columns="year", values=["high", "low"]).round(1).to_string())

    # census overseas-born shares by TA, 2013/2018/2023
    c = pd.read_csv(ROOT / "raw/figurenz_district/census_birthplace_age_TA_2013_2018_2023.csv")
    c = c[(c.Unit == "Count") & (c["Age group"] == "total") & c.Birthplace.isin(["Overseas", "Total people stated"])]
    c = c.pivot_table(index=["Territorial authority", "Year"], columns="Birthplace", values="Value").reset_index()
    c["region"] = c["Territorial authority"].map(REGION)
    pr("TAs without region:", sorted(set(c[c.region.isna()]["Territorial authority"])))
    reg_os = c.dropna(subset=["region"]).groupby(["region", "Year"])[["Overseas", "Total people stated"]].sum()
    reg_os["os_share"] = reg_os.Overseas / reg_os["Total people stated"]
    reg_os = reg_os.os_share.unstack()

    # arrivals 2016-2023 per 100 residents (Test A panel; YE Feb, scaled recorded arrivals and predicted)
    p = pd.read_csv(ROOT / "analysis/test_a/district_annual.csv")
    p["region"] = p.ta.map(REGION)
    pr("Test A TAs without region:", sorted(set(p[p.region.isna()].ta)))
    win = p[p.year.between(2017, 2024)]  # YE Feb 2017 .. YE Feb 2024 ~ 2016 survey to 2023 survey
    arr = win.groupby("region")[["nonnz_arr_scaled", "pred_nonnz_arrivals"]].sum()
    pop16 = p[p.year == 2016].groupby("region")["pop"].sum()
    arr = arr.div(pop16, axis=0) * 100
    arr.columns = ["arr_actual_per100", "arr_pred_per100"]

    # national migrant trust (2023) to back out implied NZ-born trust by region
    m23 = t[(t.year == 2023) & (t["Cross analysis variable"] == "Migrant status")].set_index("Category")
    m16 = t[(t.year == 2016) & (t["Cross analysis variable"] == "Migrant status")].set_index("Category")
    nat_mig = {2023: (m23.loc[["Long-term migrant", "Recent migrant"], "high"]).mean(),
               2016: (m16.loc[["Long-term migrant", "Recent migrant"], "high"]).mean()}

    r23 = t[(t.year == 2023) & (t["Cross analysis variable"] == "Region")].set_index("Category")[["low", "high"]]
    r23 = r23.join(reg_os[2023].rename("os_share")).join(arr)
    r23["high_nzborn_implied"] = (r23.high - r23.os_share * nat_mig[2023]) / (1 - r23.os_share)
    r23.to_csv(OUT / "regions_2023.csv")
    pr("\n== 2023 regions: trust (% rating 7-10), overseas-born share, arrivals 2016-23 per 100")
    pr(r23.round(2).to_string())
    cs = {}
    for y in ["high", "high_nzborn_implied", "low"]:
        for x in ["os_share", "arr_actual_per100"]:
            b = np.polyfit(r23[x], r23[y], 1)[0]
            cs[f"{y}~{x}"] = (round(b, 3), round(np.corrcoef(r23[x], r23[y])[0, 1], 2))
    pr("slope, correlation:", cs)

    # 5-group panel 2016 -> 2023
    r16 = t[(t.year == 2016) & (t["Cross analysis variable"] == "Region")].copy()
    pop16_g = p[p.year == 2016].assign(r=lambda d: d.region.map(GROUP5))
    # population weights for the two 2016 groups that merge into "Rest of North Island"
    rni16 = {"Northland, Bay of Plenty, Gisborne": p[(p.year == 2016) & p.region.isin(
        ["Northland", "Bay of Plenty"]) | ((p.year == 2016) & (p.ta == "Gisborne"))]["pop"].sum()}
    rni16["Rest of North Island"] = pop16_g[pop16_g.r == "Rest of North Island"]["pop"].sum() - rni16[
        "Northland, Bay of Plenty, Gisborne"]
    r16["g"] = r16.Category.map(lambda s: G16.get(s, s))
    r16["w"] = r16.Category.map(lambda s: rni16.get(s, 1.0))
    g16 = r16.groupby("g").apply(lambda d: pd.Series({k: np.average(d[k], weights=d.w) for k in ["high", "low"]}))
    pop23_reg = c[c.Year == 2023].groupby("region")["Total people stated"].sum()
    r23g = r23.join(pop23_reg.rename("pop")).assign(g=lambda d: d.index.map(GROUP5))
    g23 = r23g.groupby("g").apply(lambda d: pd.Series({k: np.average(d[k], weights=d["pop"]) for k in ["high", "low"]}))
    os_g = c.assign(g=c.region.map(GROUP5)).groupby(["g", "Year"])[["Overseas", "Total people stated"]].sum()
    os_g = (os_g.Overseas / os_g["Total people stated"]).unstack()
    arr_g = win.assign(g=win.region.map(GROUP5)).groupby("g")["nonnz_arr_scaled"].sum() / pop16_g.groupby("r")["pop"].sum() * 100
    panel = pd.DataFrame({"high16": g16.high, "high23": g23.high, "low16": g16.low, "low23": g23.low,
                          "os13": os_g[2013], "os23": os_g[2023], "arr_per100_2016_23": arr_g})
    os16 = panel.os13 + (panel.os23 - panel.os13) * 0.3  # 2016 interpolated between censuses
    panel["nzb16"] = (panel.high16 - os16 * nat_mig[2016]) / (1 - os16)
    panel["nzb23"] = (panel.high23 - panel.os23 * nat_mig[2023]) / (1 - panel.os23)
    panel["d_high"] = panel.high23 - panel.high16
    panel["d_nzb"] = panel.nzb23 - panel.nzb16
    panel.to_csv(OUT / "region_groups_2016_2023.csv")
    pr("\n== 5 region groups, 2016 -> 2023 (high trust = % rating 7-10)")
    pr(panel.round(2).to_string())
    for y in ["d_high", "d_nzb"]:
        b = np.polyfit(panel.arr_per100_2016_23, panel[y], 1)[0]
        pr(f"{y}: slope per arrival per 100 = {b:.3f}, corr = {np.corrcoef(panel.arr_per100_2016_23, panel[y])[0, 1]:.2f}")
    (OUT / "run_log.txt").write_text("\n".join(log), encoding="utf-8")


if __name__ == "__main__":
    main()
