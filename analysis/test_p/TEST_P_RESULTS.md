# Test P: Housing demand versus the ability to build (11 Dec 2026)

**Status:** exploratory. Follow-up proposal 3 from the external review.

**Question:** Do migrants raise housing costs mainly because they add demand, or because some places can't build fast enough? The proposal was to look at small areas and to compare districts that find it easy or hard to add homes, looking at rents, house prices, building and crowding.

**Short answer:** Using small areas did not resolve the question.
- **Comparing different areas gives the wrong sign.** Small areas with more predicted arrivals had *slower* rent growth (−0.4% per extra predicted arrival per 100 residents). This holds even within the same district (−0.2%). Areas with many migrants, mainly central Auckland and the inner cities, were on weaker rent trends for reasons unrelated to new arrivals.
- **Following the same area over time gives the expected sign, but it doesn't hold up.** Rents rise +1.4% [0.9, 1.9] over three years per extra predicted arrival per 100 residents, which is close to Test A's district figure.
  - Without Auckland it falls to +0.2% [−2.3, +2.6].
  - Next window's arrivals also "predict" this window's rents (−1.5%, should be zero). The design can't separate new arrivals from slower-moving trends in the same places.
- **Districts show the same pattern.** Within the same district over time, house prices rise +5.2% [1.3, 9.0] and consents rise +2.0 [1.0, 3.0] per 1,000 residents a year, per extra arrival per 100 residents. Both lose significance without Auckland. District rents show nothing (−0.7% [−3.6, +2.1]).
- **Supply constraints: no consistent answer.** Districts with more land-constrained prices show a larger small-area rent response (+0.20 per SD, p < 0.001 within district and window). The more robust within-area version, though, is imprecise (+1.1 [−0.6, +2.9]). District house prices respond *more* where building historically kept up (+15 per SD [1, 30]), the opposite of the supply-constraint story. The other interactions are imprecise.
- **Crowding is the one outcome that survives dropping Auckland.** District crowding rose more where more migrants were predicted to arrive between censuses: +0.23 points [0.07, 0.38] per arrival per 100 in households with more than two people per bedroom. Without Auckland it is +0.31 [−0.03, +0.65], and persons per bedroom +0.026 [0.006, 0.046]. It rests on two census changes and a crude crowding measure.
- **For your hypothesis:** this test adds little. It neither shows that migrants push local housing costs up through a supply bottleneck nor rules it out. The working conclusion stands: housing costs from migration are probably national, and this kind of public area data can't measure them. The crowding result is a modest sign that some of the adjustment happens through people sharing homes.

![Test P](fig_housing_supply.png)

## 1. Data

| Source | What | Geography, period |
|---|---|---|
| Tenancy Services rental bond data, detailed quarterly (`raw/tenancy_bonds_sa2/`) | New bonds lodged, geometric-mean weekly rent, by dwelling type × bedrooms | SA2 (2019), 1993Q1–2026Q3 |
| HUD Urban Development dashboard data (`raw/hud_urban_dev/`, downloaded by the user; CC BY 3.0 NZ) | Real median sale price, real rent, mean land value / capital value, consents, new households | 72 districts, 1993–2026 |
| Stats NZ census via Figure.NZ (`raw/figurenz_crowding/`) | Households by number of usual residents × bedrooms | District, 2013, 2018, 2023 |
| Test I SA2 exposure (`analysis/test_i/data/sa2_exposure.csv`) | 2013 birthplace counts by region × national non-NZ arrivals by region | SA2 (2023), four three-year windows |
| Test A district panel | Predicted non-NZ arrivals | District, years ended Feb |

**Predicted arrivals** are the same shift-share as Tests A and I. An SA2's share of NZ's 2013 overseas-born from each world region, times national non-NZ arrivals from that region in the window, per 100 residents in 2013. The windows are 2014–17, 2017–20, 2020–23 and 2023–26. Mean exposure is 7–9 arrivals per 100 residents per window, with an SD of 5–7.

**Like-for-like rents.** The rent change for each SA2 is a bond-weighted average of the change in log geometric-mean rent within each dwelling type × bedrooms cell. It compares the first and last calendar year of the window and needs at least 3 bonds in each year. SA2-windows with fewer than 10 bonds are dropped. This leaves 936 SA2s and 2,953 SA2-windows in 63 districts.

**Supply constraints**, measured before the windows and standardised across districts:
- **Land share:** mean land value as a share of capital value, 2008–14. A high share means land is scarce relative to buildings, the usual sign of binding supply constraints. Available for 72 districts.
- **Building response:** dwellings consented per new household, years to June 2004–13. A high value means building kept up. Available for 51 districts; Auckland is missing because the series breaks at the 2010 amalgamation. The two measures correlate at −0.22.

**Crowding.** I counted households with more than two usual residents per bedroom, from the residents × bedrooms table. This is cruder than Stats NZ's Canadian National Occupancy Standard, which needs household composition by age and sex. The national share of households crowded on this measure is 1.5% (2013), 1.9% (2018) and 2.0% (2023).

## 2. Results

All estimates are per extra predicted arrival per 100 residents, weighted by bonds (SA2) or population (district), with SEs clustered by district (`results/estimates.csv`).

**Small-area rents (% over three years):**

| Comparison | Estimate | 95% CI | n |
|---|---|---|---|
| Different areas, window effects only | −0.38 | [−0.59, −0.17] | 2,953 |
| Different areas, same district and window | −0.16 | [−0.24, −0.09] | 2,953 |
| …by window: 2014–17 / 2017–20 / 2020–23 / 2023–26 | +0.07 / −0.70 / −0.25 / +0.15 | | |
| **Same area over time** (area + district × window effects) | **+1.41** | [0.93, 1.88] | 2,840 |
| …unweighted | +0.77 | [0.43, 1.10] | 2,840 |
| …excluding Auckland | +0.16 | [−2.30, +2.62] | 1,914 |
| Placebo: next window's arrivals (current window's also included) | −1.55 | [−2.04, −1.06] | 2,309 |
| Placebo: 2014–17 rents on 2023–26 arrivals (district effects) | +0.06 | [0.00, +0.11] | 854 |

The cross-sectional sign changes from window to window, most strongly in 2017–20, when inner-city and central Auckland rents lagged. This is what you'd expect if the long-standing migrant areas were on different trends.

The within-area design uses the swings in national arrivals by region against fixed settlement shares. With fixed shares, one window's exposure is close to collinear with the next window's. The failed lead placebo shows the design can't tell one window's arrivals from a persistent pattern.

**Districts, district and window fixed effects:**

| Outcome | All districts | Unweighted | Excl. Auckland |
|---|---|---|---|
| Real house prices, % over 3 years | **+5.17** [1.32, 9.01] | +2.73 [−9.7, 15.1] | +5.37 [−16.9, 27.6] |
| Real rents, % over 3 years | −0.74 [−3.62, 2.14] | −3.26 [−11.4, 4.8] | −4.13 [−18.6, 10.3] |
| Dwellings consented per 1,000 residents a year | **+2.01** [1.00, 3.03] | −0.11 [−2.7, 2.5] | +0.47 [−2.9, 3.8] |
| Crowded households, percentage points (2 census changes) | **+0.23** [0.07, 0.38] | | +0.31 [−0.03, 0.65] |
| Persons per bedroom (2 census changes) | **+0.021** [0.014, 0.027] | | +0.026 [0.006, 0.046] |

Comparing districts *across* each other, without district effects, again gives negative rent and price associations (rents −1.05, prices −1.07). The pattern matches the small areas.

**Supply-constraint interactions** (interaction coefficient per SD of the constraint):

| Outcome, design | × land share (high = constrained) | × building response (high = responsive) |
|---|---|---|
| Small-area rents, district × window effects | +0.20 [0.12, 0.29] | +0.05 [−0.18, 0.27] |
| Small-area rents, same area over time | +1.13 [−0.59, 2.86] | — |
| District rents, district effects | +3.98 [−5.9, 13.8] | +6.49 [−3.9, 16.9] |
| District prices, district effects | −1.38 [−16.4, 13.6] | +15.4 [1.0, 29.9] |
| District consents, district effects | +0.43 [−2.2, 3.1] | +3.63 [−1.9, 9.2] |

The supply-constraint story predicts a positive land-share interaction and a negative building-response one for prices and rents. Only the first small-area row fits. The district price row has the wrong sign. The rest can't be told apart from zero.

## 3. What this means and what it can't show

- **Finer geography didn't fix the identification problem.** It made it more visible. Where migrants settle is tied to persistent local trends (central Auckland, inner cities, apartment markets), and a shift-share with fixed 2013 shares can't separate those from new arrivals.
- **The positive within-place estimates sit close to Test A** (+0.5% per arrival per 100, SE 0.8, ruling out local effects above about +2%). They are consistent with a modest local effect. But Auckland drives them and the placebo fails, so they can't be read as one.
- **Crowding is the most robust signal.** It is also the outcome most likely to show adjustment when supply doesn't respond. It rests on two census changes, a crude measure, and the 2018 census, which had known coverage problems.
- **Not tested:**
  - the Auckland Unitary Plan or the 2021 medium-density rules as a supply shock (this needs parcel-level consent data);
  - house prices below district level (HUD publishes these only by district and urban area);
  - rent burdens by tenure or income.

## 4. Files

- [`housing_supply.py`](housing_supply.py): builds the panels and runs all regressions.
  - `results/estimates.csv`, `run_log.txt`.
  - `results/sa2_rent_changes.csv`, `district_changes.csv`, `crowding_changes.csv`, `district_constraints.csv`.
- `../charts_pq.py` → `fig_housing_supply.png`.
