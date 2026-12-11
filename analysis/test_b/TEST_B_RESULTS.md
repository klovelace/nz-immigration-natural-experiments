# Test B: Jobs and wages when the border shut and reopened (H2)

**Question.** Do migrant workers take jobs and pay from locals, or fill gaps that locals don't fill?

**Natural experiment.** The 2020–22 border closure cut off new working-holiday makers, international students and post-study workers. Other temporary visas were extended instead. Industries that relied on the drained visa types lost a large share of their workforce, for reasons that had nothing to do with their own labour demand. Then the border reopened (from mid-2022) and migrants returned fast, mostly on the new Accredited Employer Work Visa.

If migrants displace locals, the industries that lost migrants should have hired more locals and paid more during the closure, then reversed both after reopening.

**H2, as stated in the proposal:** migrants don't lower locals' wages or employment, and temporary workers mostly fill gaps. The pattern the proposal named as evidence *against* H2: wages in migrant-heavy industries rise when the border shuts and fall when it reopens.

**Short answer.**
- **Closure: locals did not take the jobs migrants left.** Per migrant job lost, local employment changed by **+0.15** (95% robust interval −0.33 to +0.54). Full replacement would be −1, and every specification but one rejects it. Total employment fell by about 1.15 jobs per migrant job lost, so the jobs went unfilled.
- **Wages: the pattern H2 named as evidence against did appear, but it was small and temporary.**
  - Wage rates for the same job rose by **0.28%** for each 1% of an industry's workforce it lost in migrants (interval 0.12 to 0.51).
  - For the most exposed industries, such as accommodation and food, that comes to roughly +3% relative to other industries by late 2022.
  - It had faded by 2024, after migrants returned.
- **Reopening: mixed.**
  - Comparing broad industries, those that took in the most migrants saw local employment fall by about one job per migrant job (−0.94, interval −1.71 to +0.05).
  - That comparison is confounded by the 2023–25 recession and by record emigration of New Zealanders, which hit the same industries.
  - Comparing subdivisions within the same broad sector, the effect disappears (−0.02, interval −1.08 to +0.78).
  - **The regional extension (section 6) removes the apparent displacement.** Comparing the *same industry* across 16 regions removes every national industry shock. On that comparison, locals' jobs did not fall as migrants arrived: **−0.07** per migrant job (interval −0.33 to +0.44). Adding region fixed effects, which also absorb each region's emigration, gives +0.05 (−0.18 to +0.50). Whole regions that took in more migrants didn't lose local jobs or see unemployment rise either. The intervals still allow displacement of up to about a third of a local job per migrant job, so this is "no displacement detected", not proof of none.
- **Average earnings overstate the wage effect about 3.5 times.** Average hourly earnings rose much more than wage rates during the closure (0.97% vs 0.28% per 1% of workforce). That gap comes from low-paid migrants leaving the average, not from anyone getting a raise.

**Verdict on H2.** Partly supported.
- The "fill gaps" half holds for the closure: removing migrants did not pull locals into those jobs.
- The "no effect on wages" half holds only approximately. There was a measurable but small, temporary wage-rate effect: a 10% cut in an industry's labour supply raised its wage rates by about 3% for two years.
- The reopening displacement seen across broad industries came from national industry slumps. Within the same industry across regions, and across whole regional labour markets, it disappears.
- Within-industry regional comparisons do show some gap-filling during the closure: in a given industry, regions that lost more migrants gained about 0.2–0.3 local jobs per migrant job lost. That is partial replacement, and full replacement is firmly rejected.

---

## 1. Data

| Series | Source | Coverage |
|---|---|---|
| Employees by industry subdivision × visa type, monthly | MBIE Migrant Employment Data (MED): Immigration NZ visa records linked to PAYE tax data in the Stats NZ IDI (`raw/mbie_med/`) | Jan 2012 – Sep 2026 (provisional from Jun 2026) |
| Wage rates for fixed job descriptions, private sector, 28 industry groups | Stats NZ Labour Cost Index (salary and ordinary-time wage rates) | 2009 – 2026Q3 |
| Average ordinary-time hourly earnings, 16 industries | Stats NZ Quarterly Employment Survey | 1989 – 2026Q3 |
| Real output by industry group, seasonally adjusted | Stats NZ GDP (production measure) | 1987 – 2026Q2 |

**Definitions.**
- *Locals:* MED's "NZ Citizen" group, which covers NZ citizens and anyone who has been a resident for five years or more.
- *Migrants:* temporary visa holders plus residents of under five years. Counting the two together means the 2021 Resident Visa, which moved about 100,000 employed temporary workers into residence, doesn't show up as migrants leaving.

**Units.** Wages and output: 28 private-sector industry groups, which line up across all three sources. Employment: also 84 ANZSIC subdivisions.

**Seasonality.** MED headcounts are not seasonally adjusted. Each industry's 2015–19 seasonal pattern is removed in the event studies, and long differences compare four-quarter averages.

Code: [`build_panel.py`](build_panel.py), [`models.py`](models.py), [`charts.py`](charts.py). Data in `data/`, estimates in `results/`, console output in `results/run_log.txt`.

> MED disclaimer (required by Stats NZ): these results are not official statistics. They were created for research purposes from the Integrated Data Infrastructure (IDI), managed by Stats NZ.

## 2. The shock

![Migrant employees by visa group](fig_national_migrant_workers.png)

- **What drained.** Employees on working-holiday, student and post-study visas fell from **83,000 in mid-2019 to 32,000 in the September 2022 quarter**.
- **What didn't.** Other temporary work visas (Essential Skills, partner, seasonal) actually rose during the closure, because the government extended them automatically. They fell in 2022–23 only because the 2021 Resident Visa converted those workers to residents.
- **The reopening surge.** Migrant employees rose by about 110,000, or 5% of total employment, between mid-2022 and mid-2024. Most came on the Accredited Employer Work Visa.

**Exposure.** Each industry's 2019 share of employees on temporary visas:

| Most exposed | 2019 temporary share | Least exposed | 2019 temporary share |
|---|---|---|---|
| Fishing, aquaculture & farm support | 24.6% | Mining | 1.4% |
| Accommodation & food services | 24.1% | Forestry & logging | 2.7% |
| Administrative & support (incl. labour hire) | 19.4% | Financial & insurance | 3.1% |
| Agriculture | 16.5% | Education & training | 3.5% |
| Construction / Retail trade | 8.8% | Electricity, gas, water & waste | 3.6% |

The instrument for the closure is each industry's 2019 share of working-holiday, student and post-study workers, the visa types that drained away. Each point of that share cost the industry 0.75% of its workforce in migrants (first-stage F = 90).

## 3. Event study

![Event study](fig_event_study.png)

Each line is the extra change, relative to 2019Q4, in an industry with 10 more points of its 2019 workforce on temporary visas. The models include industry and quarter fixed effects, weight by 2019 employment and cluster by industry (28 groups).

| Per 10 points of migrant reliance | 2018Q4 | 2021Q4 | 2022Q4 | 2024Q4 | 2026Q2 |
|---|---|---|---|---|---|
| Migrant employees (%) | +3.2 (0.7) | **−17.2** (2.8) | −17.4 (3.3) | −10.9 (4.0) | −14.5 (4.6) |
| Local employees (%) | −0.2 (0.4) | +0.8 (1.2) | +2.0 (1.8) | **−6.5** (3.4) | −8.6 (3.2) |
| Wage rates, LCI (%) | −0.4 (0.2) | **+1.1** (0.4) | **+1.6** (0.6) | +0.2 (1.4) | +0.1 (1.6) |
| Average hourly earnings, QES (%) | −0.9 (1.5) | +3.6 (1.1) | +5.2 (1.4) | +2.6 (1.2) | +2.2 (1.2) |
| All employees (%) | −0.1 (0.4) | −3.9 (1.3) | −3.4 (1.4) | −5.5 (2.8) | −6.1 (2.9) |
| Real output (%) | +1.7 (0.7) | −4.1 (3.5) | −0.4 (2.4) | −0.1 (2.6) | −0.8 (3.0) |

**Pre-trends.** Local employment and wage rates were flat relative to exposure before 2020. Migrant employment was already growing more slowly in the most exposed industries. Removing each industry's own 2015–19 trend leaves the local-employment and wage results essentially unchanged (`results/event_study.csv`, `detrended = True`).

## 4. Long differences: locals' jobs per migrant job

![Industry scatter](fig_industry_scatter.png)

Both changes are measured as a % of the industry's 2019 workforce. The estimator is 2SLS, with the change in migrants instrumented by 2019 exposure. Brackets are Anderson–Rubin 95% sets, which stay valid even with a weak instrument.

- **Closure:** calendar 2019 → year to June 2022.
- **Reopening:** year to June 2022 → year to June 2024.

| Outcome (28 industry groups) | Closure | Reopening |
|---|---|---|
| Local employees per migrant job | **+0.15** [−0.33, 0.54] | **−0.94** [−1.71, 0.05] |
| All employees per migrant job | +1.15 [0.67, 1.54] | +0.06 [−0.71, 1.05] |
| Wage rates (LCI), % per migrant job of 1% of workforce | **−0.28** [−0.51, −0.12] | −0.13 [−0.51, 0.31] |
| Average hourly earnings (QES), same units | −0.97 [−1.83, −0.41] | −0.17 [−0.38, 0.01] |
| Real output, same units | +0.39 [−0.58, 1.52] | +0.42 [−0.78, 1.31] |
| First-stage F | 90 | 51 |

**Reading the table.**
- *Locals' row:* −1 means each migrant job lost was taken by a local (full displacement). 0 means locals didn't respond. Above 0 means locals' jobs moved with migrants'.
- *Wage rows:* the sign is negative when wages move opposite to migrant numbers. During the closure, migrants fell, so a negative coefficient means wages rose.

![Robustness](fig_robustness.png)

**Robustness: locals' jobs per migrant job.**

| Specification | Closure | Reopening |
|---|---|---|
| Baseline, 28 groups | +0.15 | −0.94 |
| Net of each industry's 2017–19 change | +0.02 | −1.00 |
| Controlling for industry output growth | +0.07 | −1.03 |
| Dropping tourism industries (accommodation & food, arts & recreation, transport) | +0.36 | −1.47 |
| Dropping administrative & support (labour hire) | +0.11 | −0.74 |
| Unweighted | −0.28 | −0.75 |
| 84 subdivisions | +0.27 | −1.04 |
| 84 subdivisions, within division (division fixed effects) | +0.10 | **−0.02** |
| 84 subdivisions, within division, net of trend | +0.12 | **+0.10** |

**Placebo.** Over 2017–19, before COVID, 2019 exposure does not predict changes in local employment or wage rates. The coefficients range from 0.005 to 0.17 in absolute value per point, and none is significant at 5% (`results/placebo_pre.csv`).

## 5. How to read this

1. **The closure is the cleaner experiment, and it shows gap-filling.**
   - The drop in working-holiday and student workers came from border policy, not from what the industries were doing.
   - Locals did not move into those jobs. Every specification rejects full replacement except subdivisions compared within the same division, whose interval reaches −1.25.
   - Industries that lost migrants simply had fewer workers, and their real output didn't fall measurably. This matches what employers reported at the time: unfilled vacancies, not a hiring boom for locals.
   - The labour market was also very tight in 2021–22 (unemployment 3.2–3.4%), so there were few idle locals to hire.
2. **Wages responded, but modestly.**
   - Fixed-job wage rates rose 0.28% per 1% of workforce lost. For an industry that lost 10% of its workers, that's about 3% higher wage rates relative to other industries.
   - The gain had unwound by 2024 once migrants returned.
   - This is the pattern the proposal named as evidence against H2. Its size, an implied inverse labour-supply elasticity of about 0.3, sits in the small range most immigration studies find.
   - It counts as a real but small, temporary cost for incumbent workers in the most exposed industries.
3. **Average earnings are misleading here.** Average hourly earnings rose 3.5 times as much as wage rates. The departing working-holiday makers and students were low-paid, so the average rose without anyone's pay changing. Headlines about hospitality pay jumping during the closure mostly reflect this composition effect.
4. **The reopening result is not good evidence of displacement.** Industries that took in more migrants did see local employment fall, roughly one-for-one. Four things make that hard to read as displacement:
   - **It vanishes within sectors.** Comparing subdivisions within the same division (for example, cafés vs accommodation, or residential care vs hospitals), the coefficient is about 0. The broad-sector comparison picks up which sectors the 2023–25 recession hit.
     - Forestry lost 12.6% of its local workforce with almost no migrant inflow.
     - Most manufacturing groups lost 1–8% locally with small inflows.
     - Health, education and finance gained locals.
   - **It's asymmetric.** If migrants and locals were one-for-one substitutes, the closure should have pulled locals in just as reopening pushed them out. It didn't.
   - **New Zealanders left at record rates in 2023–25** (net NZ-citizen departures of about 40,000–44,000 a year), mostly young workers, the group that staffs hospitality, retail and farm work. Locals leaving and migrants back-filling looks the same in these data as migrants pushing locals out.
   - **Wages didn't fall** in the industries with the largest inflows (−0.13, not significant).
5. **Over the full cycle**, by 2026 the most exposed industries have both fewer locals and fewer migrants than their 2019 path implied. That points to those industries shrinking, not to one group replacing the other. The 2019 exposure doesn't predict the net migrant change from 2019 to 2026, so there's no instrumental-variable estimate for the full cycle.

## 6. Regional extension: the same industry in different regions

**Why.** The industry comparison can't tell displacement apart from national industry cycles, such as the 2023–25 recession hitting forestry, manufacturing and construction. It also can't show whether locals pushed out of one industry found work in another. A regional design addresses both:
- **Region × industry cells** (16 regional councils × 19 ANZSIC divisions, 276 cells with 300+ employees in 2019). Industry fixed effects compare, say, Otago hospitality with Waikato hospitality, so any national shock to an industry cancels out. Region fixed effects also absorb anything that hit a whole region, including its emigration to Australia.
- **Whole regions** (16). If locals displaced from one industry moved to another in the same region, the regional total captures it.
- **Unemployment** from the Household Labour Force Survey (12 regional areas, because some small regions are grouped).

**Method.** Same as section 4: four-quarter-average long differences, changes as % of the unit's 2019 employment, 2SLS with the 2019 working-holiday/student/post-study share (closure) or temporary share (reopening) as instrument. Cell estimates cluster by region. The region-level industry-mix control is the change in locals each region would have had if each of its industries had followed the rest of the country. Code: [`build_regional.py`](build_regional.py), [`models_regional.py`](models_regional.py), [`charts_regional.py`](charts_regional.py); console output in `results/run_log_regional.txt`.

**Exposure varies a lot across regions.** The 2019 temporary share ranged from 12.1% (Auckland) and 11.6% (Otago) to 2.8% (Taranaki) and 2.1% (Gisborne). In the reopening, Auckland's migrant employees grew by 5.5% of its 2019 workforce, Gisborne's by 3.5% and Manawatū-Whanganui's by 1.7%.

![Regional event study](fig_regional_event_study.png)

**Event study (cells, industry × quarter fixed effects; per 10 points of 2019 temporary share).**

| | 2018Q4 | 2021Q4 | 2022Q4 | 2024Q4 | 2026Q2 |
|---|---|---|---|---|---|
| Migrant employees (%) | +5.3 (0.8) | **−16.7** (2.7) | −13.8 (2.2) | −16.7 (4.0) | −20.5 (4.6) |
| Local employees (%) | −0.0 (0.2) | **+1.3** (0.5) | **+2.5** (0.5) | +0.2 (1.4) | −0.7 (1.9) |
| All employees (%) | −0.1 (0.2) | **−3.7** (0.7) | −2.5 (0.8) | +0.8 (1.1) | +0.7 (1.7) |

Across industries (section 3), locals in exposed industries fell 6.5% by 2024Q4 and 8.6% by 2026Q2. Within the same industry across regions that decline is gone. The one clear local response is a small *gain* while migrants were away.

![Designs compared](fig_regional_designs.png)

**Long differences: locals' jobs per migrant job.**

| Specification | Closure | Reopening |
|---|---|---|
| Cells, no fixed effects (reproduces the industry result) | +0.11 [−0.11, 0.36] | **−0.77** [−1.08, −0.55] |
| Cells, industry fixed effects | **−0.19** [−0.33, −0.07] | **−0.07** [−0.33, 0.44] |
| Cells, industry FE, net of each cell's 2017–19 trend | −0.34 [−0.49, −0.21] | +0.14 [−0.23, 1.30] |
| Cells, industry + region fixed effects | −0.25 [−0.38, −0.14] | +0.05 [−0.18, 0.50] |
| Cells, industry + region FE, net of trend | −0.32 [−0.55, −0.12] | −0.01 [−0.30, 0.98] (F = 7) |
| Cells, industry FE, unweighted | −0.02 [−0.37, 0.26] | +0.33 [−0.17, 1.78] |
| Cells, industry FE, excluding Auckland | −0.15 [−2.26, 0.32] (F = 7) | +1.15 [0.29, 3.15] |
| Whole regions (16) | +0.00 [−0.27, 0.26] | +0.01 [−0.43, 0.69] |
| Whole regions, industry-mix control | −0.04 [−0.39, 0.28] | +0.13 [−0.26, 0.88] |

Brackets are Anderson–Rubin 95% sets. First-stage F is 12–330 except where shown.

**Unemployment (12 HLFS areas, industry-mix control).** Per migrant job equal to 1% of an area's employment, the unemployment rate changed by −0.10 points in the closure (interval −0.51 to +0.22) and −0.07 points in the reopening (−0.40 to +0.12). Areas that took in more migrants did not see more unemployment. Their employment rate rose (+0.75 points), but that is mostly the migrants themselves, who have high employment rates.

**Reading it.**
1. **The reopening "displacement" was a national industry effect.** With no fixed effects the cells reproduce the industry result (−0.77). Once each industry is compared with itself in other regions, it goes to about zero in every weighted specification. Adding region fixed effects, which absorb each region's emigration and its overall slowdown, doesn't change that. Excluding Auckland, the point estimate turns positive (+1.15): outside Auckland, cells that took in more migrants gained locals.
2. **Locals displaced in one industry weren't hidden in another.** The whole-region estimates are about zero in both windows. Total regional employment moved roughly one-for-one with migrants (+1.0 to +1.1 per migrant job), so the arrivals added to employment rather than replacing locals.
3. **The closure shows some local gap-filling within industries.** Within the same industry, regions that lost more working-holiday and student workers gained 0.2–0.3 local jobs per migrant job lost. The industry comparison (+0.15) missed this. Full replacement (−1) is still rejected decisively. At the whole-region level the gain nets out to zero, which fits locals switching between industries within a region rather than extra locals entering work.
4. **The emigration control can't be separated cleanly at region level.** Auckland had both the most migrant inflow and the most NZ-citizen emigration (4.6% of its workforce over the two years to February 2024). Adding emigration as a control drops the first stage to F = 7–12 and the estimates become uninformative (+1.44, interval −0.04 to +5.66). The cell design with region fixed effects is the better answer to the emigration problem, because it absorbs each region's emigration completely.

**Caveats.**
- **Pre-trend.** Over 2017–19, cells with a higher 2019 temporary share were already gaining locals slightly more slowly within their industry: −0.09 points of employment per point of exposure (SE 0.04). That would bias the reopening toward finding displacement and the closure toward finding none. The trend-adjusted rows correct for it, and they move the estimates in exactly those directions (reopening +0.14, closure −0.34).
- **Within-industry comparisons absorb national effects.** If migrants lowered wages or local hiring nationwide, the industry × quarter fixed effects remove that. This design rules out *relative* displacement where migrants landed, not a uniform national one. The industry-level wage results (section 4) speak to the national margin.
- **Locals moving between regions.** If migrants pushed locals in Auckland hospitality to move to Waikato hospitality, cells would *overstate* displacement. The near-zero estimates suggest this didn't happen on any scale.
- **The reopening first stage is weaker within industries** (F = 13–27). Migrant inflows went back to the highest-exposure regions only partly. Auckland carries about a third of the weight. Excluding it shifts estimates up but makes the closure first stage weak (F = 7).
- **Data.** Cell sums are 3–4% above MED's own regional totals, probably because people with jobs in two industries are counted in each. Regions coded "Area Outside Region" or "Unknown" are excluded. NZ-citizen migration by region comes from Stats NZ territorial-authority data (years ended February, to 2024), aggregated to regional councils.

## 7. Threats to validity

1. **COVID demand shocks.**
   - Tourism-reliant industries lost international demand at the same time as their migrant workers. Dropping tourism industries strengthens rather than weakens the closure result (+0.36).
   - Controlling for industry output changes little.
   - Australian industry employment, the proposal's other suggested control, wasn't used because it needs another download (ABS Labour Force, detailed).
2. **Industry coding of labour-hire workers.** Migrants placed through labour-hire agencies are coded to administrative & support services, not the industry they actually work in. Dropping that group changes little.
3. **The "local" group isn't fixed.** Residents move into MED's "NZ Citizen" group five years after gaining residence, so the local count rises mechanically in industries with many residents who arrived five years earlier. That roll-over is steady over time, so it is absorbed by the trend-adjusted specifications, which give the same answers.
4. **Few units.** 28 groups for wages, 84 subdivisions for jobs. Industry-level effects can't show whether displaced locals found work in other industries. Section 6 addresses this with a regional design.
5. **Rounding and suppression.** MED cells are rounded and small cells are suppressed. Sums of subdivisions match MED's own division totals within 2%, except public administration (91%, outside the wage sample). Subdivisions with under 1,000 employees are dropped.
6. **Not done:** the Australian industry-employment control (needs an ABS download), and wages by region (MED has no earnings, and the LCI isn't published by region).

## Files

| File | Content |
|---|---|
| `data/group_quarterly.csv`, `data/subdivision_quarterly.csv` | Industry × quarter panels: locals, migrants by visa group, LCI, GDP, QES, 2019 exposure |
| `data/med_national_by_visa_monthly.csv` | National MED headcount by visa type, monthly |
| `results/event_study.csv` | Event-study coefficients, 7 outcomes × 2 levels × with and without trend removal |
| `results/long_differences.csv` | 2SLS, OLS, first stage, reduced form and Anderson–Rubin sets for every specification |
| `results/industry_windows.csv` | Each industry's changes over the pre-COVID, closure, reopening and full-cycle windows |
| `results/placebo_pre.csv` | 2017–19 placebo |
| `data/region_division_quarterly.csv`, `data/region_quarterly.csv` | Region × division and region × quarter panels from MED, with 2019 exposure |
| `data/hlfs_region_quarterly.csv` | HLFS employed, unemployed, not in labour force and rates, 12 regional areas |
| `data/region_migration_citizenship_yefeb.csv` | Net migration by region and citizenship, years ended February 2014–2024 |
| `results/regional_event_study.csv` | Cell event study: migrants, locals, total |
| `results/regional_long_differences.csv` | Cell, region and HLFS-area 2SLS with first stages and Anderson–Rubin sets |
| `results/region_windows_*.csv`, `results/hlfs_area_windows_*.csv` | Each region's / area's changes, industry-mix prediction and emigration per window |
