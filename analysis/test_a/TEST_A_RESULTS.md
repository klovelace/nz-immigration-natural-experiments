# Test A: Do immigrants push up local rents? (9 Dec 2026)

**Question:** Within New Zealand, did districts that received more immigrants see faster rent growth? And did building respond?

**Short answer:** This test can't detect a meaningful *local* rent effect. The districts that took most of the 2023–24 migration surge (Auckland, Christchurch, Wellington) had the *slowest* rent growth, and they were also building the most homes per person. But that comparison is confounded, and this design is blind to any *nationwide* effect, so it doesn't settle the national question.

## Data (66 districts, year ended February, 2015–2026)

- **Rents:** geometric-mean rent of new bonds by district, monthly 1993–2026 (MBIE bond data, via figure.nz).
- **Migration by district and citizenship, YE Feb 2014–2024** (Stats NZ). **Caveat:** from 2019 onward, most non-NZ arrivals have no district: 64% are allocated in 2019, 14% in 2020 and 34% in 2024. Actual district flows are only usable for 2015–2018.
- **Census 2013 birthplace by district** (78 origin groups) and national non-NZ arrivals by country. Together these give the **predicted arrivals** measure: national arrivals from each country, shared out by where people from that country already lived in 2013. It doesn't use district flow data, so it covers every year.
- **New dwellings consented by district** (Stats NZ building consents).

## Results

**1. Year-by-year comparison** (district and year fixed effects, standard errors clustered by district; `results/annual_models.csv`)

| Model | Effect on rent growth of +1 arrival per 100 residents | Std. error |
|---|---|---|
| Predicted arrivals, each district counted equally, 2015–26 | +1.1% | 1.8 (not significant) |
| Same, weighted by population | **+0.8%** | 0.24 (significant) |
| Same, excluding Auckland | +1.4% | 2.5 |
| Same, excluding Queenstown-Lakes | −0.5% | 1.2 |
| 2SLS using scaled actual arrivals, 2015–24 (first-stage F = 47) | +0.5% | 0.8 |
| OLS using actual non-NZ arrivals, 2015–18 | +4.1% | 1.5 |
| OLS using actual NZ-citizen arrivals, 2015–18 | +2.6% | 3.3 |
| New dwellings per 1,000 residents | +0.35 | 0.36 |
| Placebo: predicted arrivals **two years ahead** | −2.1% | 1.4 (no false signal) |

- **The simple correlation (OLS, +4%) is about 4–8 times larger than the instrumented estimates (+0.5 to +1%).** Migrants move to districts that are already booming. That inflates naive estimates, and correcting for it shrinks the effect toward zero.
- **The only significant estimate is the population-weighted one, at +0.8%.** That is about 0.8% faster rent growth in the year a district gets one extra immigrant per 100 residents. It loses significance when Auckland or Queenstown is dropped, so treat it as an upper bound rather than a finding.
- **Returning New Zealanders have a similar correlation with rents to immigrants.** Their estimate (+2.6%) is too imprecise to compare closely, but there's no sign that immigrants affect rents differently from anyone else who adds to the population.

**2. Border closure and surge, as an event study** (`results/fig_event_study_rents.png`). This compares rent levels each year against 2019, for districts with more versus less migrant exposure.
- Districts one standard deviation more exposed had rents **8.9% lower relative to 2019 by 2026** (95% CI about −11.6% to −6.2%).
- The relative decline continued straight through the record 2023–24 inflow. The result is almost the same without Auckland (−8.5%) or without the four largest cities (−8.0%).
- **But the turn started in 2017–18, before the border closed.** So this is a big-city versus regions cycle, not a clean migration experiment. Likely causes:
  - the building boom after the Auckland Unitary Plan and other upzoning;
  - regional rents catching up from a low base;
  - working from home after COVID.

**3. Quartiles of exposure, in plain numbers** (`results/fig_exposure_quartiles.png`)

| | Least exposed quarter | Most exposed quarter |
|---|---|---|
| Predicted arrivals per 100 residents, 2024 | 0.6 | 2.8 |
| Rent growth 2022–26 | +31% | +11% |
| New dwellings per 1,000 residents, 2010–14 → 2020–25 | 2.6 → 3.7 | 3.7 → 8.9 |

## What this means for the hypothesis

- **Supports it:** there's no robust evidence that districts receiving more immigrants had faster rent growth than other districts in the same year. This matches Hyslop, Le, Maré & Stillman (2019). The districts that absorbed the 2023–24 surge best were the ones that had expanded housing supply most.
- **Doesn't settle it:** year fixed effects remove anything that hits all districts at once. If immigration raises demand nationally, and people and rents then adjust across districts, this design can't see it. The national question needs a national design, such as Test D with Australian unemployment as the instrument, or a model of the national rent series.
- **Building is part of the story but not proven here.** The most-exposed districts more than doubled their building rate. Untangling migration from upzoning would need a district-level upzoning measure; Auckland's Unitary Plan and the 2021 medium-density rules are candidates.

## Files

- `build_panel.py`: builds `district_annual.csv`, `district_monthly_rent.csv` and `shift_share_groups.csv`, with the checks printed.
- `models.py`: annual models and event studies, output to `results/annual_models.csv` and `results/event_study.csv`.
- `supplement.py`: event study without Auckland or the big four cities, and `results/exposure_quartiles.csv`.
- `charts.py`: the two figures.

Run order: `build_panel.py` → `models.py` → `supplement.py` → `charts.py`, using the project venv.
