# Test J: Does immigration raise crime? (11 Dec 2026)

**Question:** Do areas that receive more migrants see more crime?

**Short answer:** No relative increase detected. During the 2023–25 migrant surge, recorded victimisations **did not rise faster** where more migrants arrived. The outcome is recorded victimisations in approximately mapped police areas, not offending by migrant status.
- **Overall:** −0.5% per extra predicted arrival per 100 residents (95% CI −1.3% to +0.3% with HC1 errors). With only 28 units, small-sample inference is wider: HC3 CI −2.7% to +1.8%, permutation p = 0.66 (`../small_sample_inference.py`). That interval still includes the roughly +1% expected if crime simply scaled with population.
- **By thirds:** areas in the most-exposed third saw victimisations **fall 1%** between 2022 and 2025. The least-exposed third saw a **rise of 3%**.
- **No offence type** rises significantly with arrivals. Burglary falls (−2.9%, SE 0.7).
- **A simpler year-by-year comparison** shows a small positive link (+3.8%). That comes entirely from a 2022 crime spike in Auckland and other big cities, when the border was still closed. The placebo test shows this: crime rose more in 2021→22 in the areas that would later get more migrants, before any of those migrants arrived.
- **For your hypothesis:** no relative increase in recorded victimisations is detected in the surge period; larger increases, above about +2% per arrival per 100, are ruled out. This matches the international evidence for economic migrants (Bell, Fasani & Machin 2013, for the UK).

![Test J](fig_crime.png)

## 1. Data and design

- **Victimisations:** NZ Police recorded victimisations by police area and calendar year, 2021–2025 (via figure.nz). Top-level offence groups:
  - assault;
  - sexual offences;
  - robbery, blackmail and extortion;
  - harm or endanger persons;
  - abduction;
  - burglary;
  - theft.
- **Geography:**
  - 37 police areas are matched by hand to the 66 districts (the mapping is in `crime.py`).
  - Auckland's ten areas are combined into one Auckland unit, because Test A's arrivals measure covers the Auckland district as a whole.
  - This gives **28 area units**.
- **Exposure:** predicted non-NZ arrivals per 100 residents, from Test A's district panel. The year ending February 2023 is treated as calendar 2022.
- **Designs:**
  - **Long difference:** change in log victimisations 2022→2025 against predicted arrivals 2023–25.
  - **Placebo:** change 2021→2022, when the border was still mostly closed, against the same later arrivals.
  - **Panel:** log victimisations with area and year fixed effects.

  Weighted by population.

## 2. Results (`results/estimates.csv`)

**Log-point change per extra predicted arrival per 100 residents** (multiply by 100 for %):

| Offence | Surge: 2022→2025 | Placebo: 2021→2022 | Panel 2021–25, area and year fixed effects |
|---|---|---|---|
| **All victimisations** | **−0.005** (0.004) | +0.016 (0.004) | +0.038 (0.013) |
| Violent | +0.002 (0.005) | +0.008 (0.005) | +0.024 (0.016) |
| Property | −0.005 (0.005) | +0.016 (0.006) | +0.035 (0.014) |
| Burglary | −0.029 (0.007) | +0.030 (0.007) | +0.032 (0.014) |
| Theft | +0.001 (0.006) | +0.008 (0.006) | +0.023 (0.018) |
| Assault | +0.002 (0.006) | +0.009 (0.005) | +0.025 (0.017) |
| Sexual | −0.010 (0.006) | −0.003 (0.005) | −0.056 (0.017) |
| Robbery | +0.021 (0.012) | +0.007 (0.013) | +0.020 (0.039) |

**Robustness of the surge estimate for all victimisations:** unweighted −0.007 (SE 0.008); excluding Auckland −0.016 (SE 0.008).

**Thirds of exposure** (`results/thirds.csv`):

| Areas by predicted arrivals 2023–25 | Arrivals per 100 residents | Victimisations 2022→2025 |
|---|---|---|
| Fewest | 1.6 | +2.7% |
| Middle | 2.2 | +1.4% |
| Most | 5.5 | −1.1% |

## 3. What this means

- **The surge didn't raise crime.** The 2023–25 surge was the largest inflow in NZ history, about 5 arrivals per 100 residents in the most-exposed areas. The places that received it saw no relative rise in crime of any kind.
- **The positive panel estimate isn't about migrants.** It comes from crime rising in 2022 in the big cities, which are also the places migrants go. The placebo picks this up because it happened before the arrivals.

## 4. Caveats

- **Short series:** five years and 28 area units. The 2015–2020 period could be added from the full policedata.nz download, which needs a manual download.
- **Victims, not offenders:** these are victimisations, not offences committed. Police data don't record offenders' visa or citizenship status, so this measures the effect on *local crime*, not migrants' own offending.
- **Rough geography:** Auckland is a single unit, and the area-to-district matching is approximate.
- **Recording:** recorded crime depends on reporting. Migrants may report crime at different rates.

## Files

- `crime.py` produces `results/estimates.csv`, `long_diff_total.csv`, `thirds.csv` and `run_log.txt`.
- The chart is drawn by `../charts_jkmn.py`.
