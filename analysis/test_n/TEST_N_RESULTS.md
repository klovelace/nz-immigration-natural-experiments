# Test N: Does immigration lower trust? (11 Dec 2026)

**Question:** Putnam (2007) argued that diversity lowers trust, at least in the short run. Did trust fall more in the parts of NZ that received the most migrants?

**Short answer:** No diversity penalty detected, but the data have almost no power to detect one: five comparable region groups, two survey waves and a changed question. The exact permutation p-value for the slope is 0.53 (`../small_sample_inference.py`). Treat this as descriptive.
- **Trust fell everywhere between 2016 and 2023,** and it fell least in Auckland and Canterbury, two of the regions with the most arrivals.
  - Auckland, with 29 arrivals per 100 residents, fell 7 points.
  - The rest of the South Island, with 14 per 100, fell 13 points.
  - The rest of the North Island, with 11 per 100, fell 11 points.
- **Migrants themselves trust other people more than the NZ-born do:**
  - 76% of recent migrants rate trust 7–10, against 55% of the NZ-born (2023).
  - Even after allowing for that, the implied trust of NZ-born residents fell no more where migrants arrived.
- **Across 12 regions in 2023,** the share of people with *low* trust is lower where more residents were born overseas (correlation −0.73).
- **Limits:** with 5 to 12 regional data points, this can rule out a strong negative link, not a small one.
- **For your hypothesis:** there's no sign that immigration erodes social trust in NZ. The national fall in trust after 2016 (after COVID, and with some change in the question) happened everywhere.

![Test N](fig_trust.png)

## 1. Data and design

- **Trust:** Stats NZ General Social Survey well-being tables, 2016 and 2023 (fieldwork May 2023 – April 2024), via figure.nz. Each gives the share of people aged 15+ rating "generalised trust" in people (2016) or "trust held for people in New Zealand" (2023) on a 0–10 scale. Results are published by region and by migrant status (NZ-born / long-term migrant / recent migrant).
- **Regions:**
  - 2023 has 12 regions; 2016 has 6 grouped regions.
  - Five groups can be compared in both years: Auckland, Wellington, Canterbury, rest of the North Island and rest of the South Island.
  - Where 2016 groups had to be merged, they are weighted by population.
- **Exposure:** non-NZ arrivals per 100 residents (years ended February 2017–2024), from Test A's district panel. The overseas-born share comes from census 2013/2023.
- **Allowing for migrants' own trust:** migrants report higher trust, so a regional average rises just because more migrants live there. To remove that, the national migrant trust level is backed out of each regional average, giving an implied NZ-born figure.

## 2. Results

**Trust by migrant status** (% rating 7–10; `results/run_log.txt`):

| | 2016 | 2023 |
|---|---|---|
| Born in NZ | 65.0 | 55.1 |
| Long-term migrant | 73.1 | 65.7 |
| Recent migrant | 81.2 | 76.1 |

**Five region groups, 2016 → 2023** (`results/region_groups_2016_2023.csv`):

| Region | Arrivals 2016–23 per 100 | High trust 2016 | High trust 2023 | Change | Implied NZ-born change |
|---|---|---|---|---|---|
| Auckland | 29.0 | 68.4 | 61.0 | −7.4 | −8.9 |
| Canterbury | 15.1 | 68.5 | 63.5 | −5.0 | −5.1 |
| Rest of South Island | 14.3 | 71.4 | 58.4 | −13.0 | −15.1 |
| Wellington | 13.9 | 73.0 | 63.8 | −9.2 | −10.5 |
| Rest of North Island | 11.0 | 64.0 | 53.2 | −10.8 | −12.3 |

- **Slope:** +0.17 points of high trust per arrival per 100 (correlation 0.39), or +0.16 for the implied NZ-born figure (correlation 0.30). Both are the opposite sign to a diversity penalty.
- **2023 cross-section of 12 regions** (`results/regions_2023.csv`): the share with high trust rises with the overseas-born share (correlation 0.54), and so does the implied NZ-born figure (0.32). The share with low trust falls with it (−0.73).

## 3. What this means

- **The predicted pattern isn't there.** If diversity lowered trust, the regions that diversified fastest, above all Auckland, would show the biggest falls. They show the smallest.
- **Migrants' own trust lifts the average.** In a survey of people living in NZ, adding migrants raises measured trust directly, because migrants report high trust in New Zealanders.

## 4. Caveats

- **Very few data points,** and regions are large. Diversity effects, if any, may work at the neighbourhood level, which isn't measured here.
- **The question changed** between 2016 and 2023, and the 2023 survey ran after COVID. The national fall is common to all regions and drops out of the comparison, but question wording could interact with region.
- **The implied NZ-born figure is approximate.** It assumes migrants' trust is the same in every region.
- **Not causal:** this is a descriptive comparison over time with no instrument. GSS microdata, available through the IDI or Stats NZ's data lab, would allow individual-level analysis by neighbourhood diversity.

## Files

- `trust.py` produces `results/regions_2023.csv`, `region_groups_2016_2023.csv` and `run_log.txt`.
- The chart is drawn by `../charts_jkmn.py`.
