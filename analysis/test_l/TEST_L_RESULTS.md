# Test L: Do migrants strain public services? Schools (11 Dec 2026)

**Question:** Do schools get more crowded where migrants arrive? This is the most common "strain on services" claim that public data can test, using the ratio of pupils to teachers by district.

**Short answer:** No lasting strain. Teacher numbers keep up with the roll.
- **Rolls rise where migrants arrive,** as expected: about +1.5% per extra arrival per 100 residents, weighted by population.
- **Teacher numbers rise by the same amount** (+1.6%), so **pupils per teacher don't change**: −0.1% (95% CI −0.6% to +0.3%), weighted.
- **During the 2022–25 surge,** the most-exposed third of districts added 6% more pupils and 7.5% more teachers. Pupils per teacher *fell* there, from 11.6 to 11.4, though by a little less than in other districts.
- **There is a small, short-lived lag.** Using recorded arrivals for 2015–24, pupils per teacher rise about 0.5% per arrival per 100 residents (SE 0.2%), or about 0.05 more pupils per teacher. Teacher numbers catch up within a year or two.
- **For your hypothesis:** at least for schools, migrants don't strain services in a way that persists. School funding follows the roll, so the system adds teachers as children arrive. Hospitals can't be tested: waiting-time data by district aren't public before 2023.

![Test L](fig_schools.png)

## 1. Data and design

- **School rolls:** by district, July each year, 1996–2026. Teacher headcount in state and state-integrated schools by district, 2004–2025. Both from Education Counts, downloaded by the user. Auckland's local-board figures are summed to Auckland.
- **Exposure:** Test A's predicted non-NZ arrivals per 100 residents, for the year ended February before each July roll. Also recorded arrivals for 2015–24, instrumented with predicted arrivals (first-stage F = 47).
- **Comparison:** district and year fixed effects, 66 districts, 2010–25, with standard errors clustered by district. Also long differences across the border shock, and districts in thirds for the 2022–25 surge.

## 2. Results (`results/estimates.csv`)

**% change per extra arrival per 100 residents:**

| Outcome | Predicted arrivals, 2010–25 | …weighted by population | Recorded arrivals (instrumented), 2015–24 | Excl. Auckland and Queenstown |
|---|---|---|---|---|
| Pupils (roll) | +4.2 (1.6) | +1.5 (0.5) | +0.3 (0.4) | +3.9 (2.1) |
| Teachers | +3.9 (1.6) | +1.6 (0.5) | −0.2 (0.4) | +3.8 (2.4) |
| **Pupils per teacher** | **+0.3** (0.6) | **−0.1** (0.2) | **+0.5** (0.2) | +0.1 (0.9) |

- **Dynamics:** with the current year and two lags of predicted arrivals, pupils per teacher rise +1.1% in the first year (SE 0.5%), then fall back −1.1% (SE 1.0%) in the second, as teachers catch up.
- **Border shock** (`results/long_differences.csv`): change in pupils per teacher per unit of 2015–19 exposure:
  - closure (2019→2022): +0.12 (SE 0.11);
  - reopening (2022→2025): +0.24 (SE 0.09). That is a temporary lag of about a quarter of a pupil per teacher in the most-exposed districts.

**The 2022–25 surge by thirds** (`results/thirds_2022_2025.csv`):

| Districts | Predicted arrivals per 100 | Pupils | Teachers | Pupils per teacher, 2022 → 2025 |
|---|---|---|---|---|
| Fewest arrivals | 1.5 | +1.8% | +5.5% | 9.8 → 9.5 |
| Middle | 2.1 | +1.8% | +4.9% | 10.5 → 10.2 |
| Most arrivals | 6.1 | +6.1% | +7.5% | 11.6 → 11.4 |

## 3. What this means

- **Funding follows the roll.** State schools are staffed by formula from their roll, so a migrant child brings a teacher with them, after a lag of a year or so. That's what the data show: brief, small strain, then catch-up.
- **The fiscal cost is already counted.** The cost of those extra teachers appears in Test C's lifetime accounts as education spending for migrant children.

## 4. Caveats

- **Pupils per teacher is a crude measure.** Overcrowding could show up instead in classroom space, school zoning, or teacher quality and turnover.
- **The counts don't quite match.** The roll includes private schools and international fee-paying students, but teacher counts cover state and state-integrated schools only. District fixed effects absorb level differences between districts, but not changes in the private-school share.
- **Some district-years are missing** in Test A's panel, so the thirds use the 55 districts with both 2022 and 2025 data.
- **Hospitals, GPs and housing assistance aren't covered.** Health NZ publishes emergency-department six-hour results by district only from 2023, which is too short to test.

## Files

- `schools.py` produces `results/estimates.csv`, `district_school_panel.csv`, `long_differences.csv`, `thirds_2022_2025.csv` and `run_log.txt`.
- The chart is drawn by `../charts_lo.py`.
