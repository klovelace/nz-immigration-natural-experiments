"""Make focused inputs for run_analysis.py from processed/panel_quarterly.csv.

One file per outcome, each with the same economic drivers:
  net_ye                 year-ended net long-term migration
  departures_ye          year-ended migrant departures (mostly NZ citizens)
  arrivals_non_nz_ye     year-ended arrivals of non-NZ citizens

"Year-ended" = sum of the latest four quarters, which removes seasonality
(migration counts are not seasonally adjusted) and matches Stats NZ reporting.
Migration components are left out of the predictors because they add up to the
outcomes by construction.
"""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
PANEL = HERE.parent / "processed" / "panel_quarterly.csv"
OUT = HERE / "inputs"

DRIVERS = [
    "unemployment_rate",                 # NZ, SA
    "unemployment_gap_au_minus_nz",      # negative = Australia's labour market tighter
    "participation_rate",
    "filled_jobs_growth_yoy",
    "real_gdp_growth_yoy",
    "cpi_inflation_yoy",
    "lci_wage_growth_yoy",
    "real_hourly_earnings_growth_yoy",
    "house_price_growth_yoy",
    "real_house_price_growth_yoy",
    "nz_interest_3m",
    "interest_gap_nz_minus_au",
    "nzd_per_aud",
]


def main() -> None:
    p = pd.read_csv(PANEL).sort_values("quarter_end").reset_index(drop=True)
    for c in ("net", "departures", "arrivals_non_nz_citizen", "dwellings_consented"):
        p[c + "_ye"] = p[c].rolling(4, min_periods=4).sum()
    # share of the last four quarters with the border closed (0 to 1)
    p["covid_closed_share_ye"] = p.covid_border_closed.rolling(4, min_periods=4).mean()
    p = p.rename(columns={"arrivals_non_nz_citizen_ye": "arrivals_non_nz_ye"})
    feats = DRIVERS + ["dwellings_consented_ye", "covid_closed_share_ye"]
    # complete rows only: first full year-ended quarter to the last quarter with GDP and house prices
    keep = p.dropna(subset=["net_ye", "real_gdp_growth_yoy", "house_price_growth_yoy"])
    OUT.mkdir(parents=True, exist_ok=True)
    for target in ("net_ye", "departures_ye", "arrivals_non_nz_ye"):
        df = keep[["quarter_end", target] + feats]
        path = OUT / f"{target.replace('_ye', '')}_vs_economy.csv"
        df.to_csv(path, index=False)
        print(f"{path.name}: {len(df)} quarters {df.quarter_end.min()} -> {df.quarter_end.max()}, "
              f"{len(feats)} drivers, missing cells {int(df[feats].isna().sum().sum())}")


if __name__ == "__main__":
    main()
