"""Test J: does immigration raise crime? Police victimisations by area vs migrant arrivals, 2021-2025.

Victimisations (NZ Police, via figure.nz) by police area and calendar year, 2021-2025: this spans the
closed border (2021-22) and the 2023-24 arrival surge. Police areas are matched to territorial
authorities (TAs) by hand (MAP below; Auckland's ten areas are combined into one Auckland unit, because
Test A's exposure is for the Auckland TA as a whole). Population and arrivals come from Test A's TA panel
(years ended February: YE Feb t+1 ~ calendar year t).

Models (28 area units):
  Panel: log victimisations on predicted non-NZ arrivals per 100 residents, unit and year fixed effects.
  Long difference: change in log victimisations 2022 -> 2025 vs predicted arrivals 2023-2025 per 100.
  Placebo: change 2021 -> 2022 (border still closed) vs the same later arrivals.
Benchmark: if victimisations scale with population, +1 arrival per 100 residents adds about +0.01 log
points (or less, since many arrivals leave again). Larger coefficients would mean migrants raise crime.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)

AKL = ["Auckland Central Area", "Auckland East Area", "Auckland West Area", "Counties Manukau Central Area",
       "Counties Manukau East Area", "Counties Manukau South Area", "Counties Manukau West Area",
       "Waitemata East Area", "Waitemata North Area", "Waitemata West Area", "Auckland Motorways Area"]
MAP = {
    "Far North Area": ["Far North"], "Whāngārei Area": ["Whangārei", "Kaipara"], "Hamilton City Area": ["Hamilton"],
    "Waikato West Area": ["Waikato", "Waipā", "Ōtorohanga", "Waitomo"],
    "Waikato East Area": ["Thames-Coromandel", "Hauraki", "Matamata-Piako", "South Waikato"],
    "Taupō Area": ["Taupō"], "Rotorua Area": ["Rotorua"], "Western Bay Of Plenty Area": ["Tauranga", "Western Bay of Plenty"],
    "Eastern Bay Of Plenty Area": ["Whakatāne", "Kawerau", "Ōpōtiki"], "Tairāwhiti Area": ["Gisborne"],
    "Hawkes Bay Area": ["Napier", "Hastings", "Wairoa", "Central Hawke's Bay"],
    "Taranaki Area": ["New Plymouth", "Stratford", "South Taranaki"],
    "Whanganui Area": ["Whanganui", "Rangitīkei", "Ruapehu"],
    "Manawatū Area": ["Palmerston North", "Manawatū", "Tararua", "Horowhenua"],
    "Wairarapa Area": ["Masterton", "Carterton", "South Wairarapa"], "Kāpiti-Mana Area": ["Kāpiti Coast", "Porirua"],
    "Hutt Valley Area": ["Lower Hutt", "Upper Hutt"], "Wellington Area": ["Wellington"],
    "Nelson Bays Area": ["Nelson", "Tasman"], "Marlborough Area": ["Marlborough"],
    "West Coast Area": ["Buller", "Grey", "Westland"], "Canterbury Metro Area": ["Christchurch"],
    "Canterbury Rural Area": ["Waimakariri", "Selwyn", "Hurunui", "Kaikōura"],
    "Mid-South Canterbury Area": ["Ashburton", "Timaru", "Mackenzie", "Waimate"],
    "Otago Coastal Area": ["Dunedin", "Waitaki", "Clutha"], "Otago Lakes Central Area": ["Queenstown-Lakes", "Central Otago"],
    "Southland Area": ["Southland", "Gore", "Invercargill"],
}
for a in AKL:
    MAP[a] = ["Auckland"]
TOP = {"Assault": "assault", "Burglary": "burglary", "Theft": "theft", "Sexual offences": "sexual",
       "Robbery, blackmail, and extortion": "robbery", "Harm or endanger persons": "harm",
       "Abduction or kidnapping": "abduction"}


def unit_of(area):
    return "Auckland" if area in AKL else area


def main():
    log = []

    def pr(*s):
        line = " ".join(str(x) for x in s)
        print(line)
        log.append(line)

    v = pd.read_csv(ROOT / "raw/figurenz_jn/police_victimisations_area_2021_2025.csv")
    v = v[v["Offence type"].isin(TOP) & v["Police area"].isin(MAP)]
    v["unit"] = v["Police area"].map(unit_of)
    v["cat"] = v["Offence type"].map(TOP)
    w = v.pivot_table(index=["unit", "Year"], columns="cat", values="Value", aggfunc="sum").fillna(0)
    w["total"] = w[list(TOP.values())].sum(1)
    w["violent"] = w[["assault", "sexual", "robbery", "harm", "abduction"]].sum(1)
    w["property"] = w[["burglary", "theft"]].sum(1)
    w = w.reset_index()

    p = pd.read_csv(ROOT / "analysis/test_a/district_annual.csv")
    ta2unit = {ta: unit_of(a) for a, tas in MAP.items() for ta in tas}
    miss = sorted(set(p.ta) - set(ta2unit))
    pr("Test A TAs not mapped to a police area:", miss)
    p["unit"] = p.ta.map(ta2unit)
    p["Year"] = p.year - 1  # YE Feb t+1 ~ calendar year t
    u = p.dropna(subset=["unit"]).groupby(["unit", "Year"])[["pop", "pred_nonnz_arrivals", "nonnz_arr_scaled"]].sum().reset_index()
    u["pop_prev"] = u.groupby("unit")["pop"].shift(1)
    u["pred_pc"] = 100 * u.pred_nonnz_arrivals / u.pop_prev
    d = w.merge(u, on=["unit", "Year"], how="left")
    pr(f"{d.unit.nunique()} area units; national victimisations by year:")
    pr(d.groupby("Year")[["total", "violent", "property"]].sum().to_string())

    rows = []
    for y in ["total", "violent", "property", "assault", "theft", "burglary", "sexual", "robbery"]:
        d["ln"] = np.log(d[y].clip(lower=1))
        d["ln_rate"] = np.log(d[y].clip(lower=1) / d["pop"] * 1000)
        X = pd.get_dummies(d[["unit"]], drop_first=True, dtype=float).join(
            pd.get_dummies(d.Year.astype(str), prefix="y", drop_first=True, dtype=float))
        for out, lab in [("ln", "panel: log victimisations"), ("ln_rate", "panel: log rate per 1000")]:
            m = sm.WLS(d[out], sm.add_constant(pd.concat([d[["pred_pc"]], X], axis=1)), weights=d["pop"]).fit(
                cov_type="cluster", cov_kwds={"groups": pd.factorize(d.unit)[0]})
            rows.append(dict(offence=y, model=lab, b=m.params["pred_pc"], se=m.bse["pred_pc"], n=int(m.nobs)))
        x = d.pivot(index="unit", columns="Year", values=y)
        expo = d[d.Year.between(2022, 2024)].groupby("unit").pred_nonnz_arrivals.sum() / \
            d[d.Year == 2021].set_index("unit")["pop"] * 100
        pop = d[d.Year == 2021].set_index("unit")["pop"]
        for (a, b), lab in [((2022, 2025), "long diff 2022->2025"), ((2021, 2022), "placebo 2021->2022")]:
            ch = np.log(x[b].clip(lower=1) / x[a].clip(lower=1)).rename("dln").to_frame().join(expo.rename("expo")).join(pop)
            m = sm.WLS(ch.dln, sm.add_constant(ch[["expo"]]), weights=ch["pop"]).fit(cov_type="HC1")
            rows.append(dict(offence=y, model=lab, b=m.params["expo"], se=m.bse["expo"], n=int(m.nobs)))
            if y == "total" and a == 2022:
                ch.to_csv(OUT / "long_diff_total.csv")
    R = pd.DataFrame(rows)
    R.to_csv(OUT / "estimates.csv", index=False)
    pr("\n== Log points per extra predicted arrival per 100 residents (benchmark ~ +0.01 if crime scales with population)")
    pr(R.round(4).to_string(index=False))
    ld = pd.read_csv(OUT / "long_diff_total.csv")
    ld["third"] = pd.qcut(ld.expo, 3, labels=["fewest", "middle", "most"])
    t = ld.groupby("third").apply(lambda g: pd.Series({"arrivals_per100": np.average(g.expo, weights=g["pop"]),
                                                      "change_pct": 100 * (np.exp(np.average(g.dln, weights=g["pop"])) - 1),
                                                      "units": len(g)}))
    t.to_csv(OUT / "thirds.csv")
    pr("\n== Victimisations 2022 -> 2025 by thirds of predicted arrivals 2023-25")
    pr(t.round(2).to_string())
    (OUT / "run_log.txt").write_text("\n".join(log), encoding="utf-8")


if __name__ == "__main__":
    main()
