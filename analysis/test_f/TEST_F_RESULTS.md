# Test F: Does migrant labour slow automation and capital investment? (H6)

**Question.** Test D found that migration raises GDP per person but lowers output per hour. One explanation, popular in the international debate, is that easy access to migrant workers lets firms hire people instead of buying machines. If that is right, taking migrants away should push firms to invest, and bringing them back should slow investment again.

**Natural experiment.** The same one as Test B. The 2020–22 border closure drained working-holiday makers, international students and post-study workers out of the industries that relied on them, for reasons unrelated to those industries' own plans. The 2022 reopening then refilled them.

**H6, as added to the proposal:** industries that lose access to migrant workers substitute capital for labour: investment and capital per worker rise, and output per hour rises. **Counts against it:** no faster growth in capital or output per hour in the industries that lost the most migrants, or no reversal after reopening.

**Short answer.**
- **No capital substitution.** Industries that lost the most migrants cut jobs and hours, but did **not** build up capital.
  - Real capital stock: **−0.3%** per 1% of the workforce lost in migrants (95% interval −1.1 to +0.5).
  - Investment (GFCF): **−1.0%** (−2.0 to −0.1). The investment rate fell slightly, by 0.2 points.
  - Plant, machinery and equipment: **+0.4%** (−2.8 to +3.5), across 13 broad industries.
  - Capital services, Stats NZ's measure of capital actually used: **−0.8%** (−1.8 to −0.1).
- **Capital per worker rose, but only because workers fell.** Employment fell 1.1% and hours 2.5% per 1% of the workforce lost. The capital stock didn't move, so capital per worker and the capital–labour ratio rose mechanically.
- **Output per hour rose in the exposed industries, but not robustly.** It rose 2.2% per 1% lost (0.8 to 3.9). That jump comes almost entirely from accommodation and food and from arts and recreation, which COVID hit hardest. Without them it shrinks to +1.1% (−1.2 to +3.4) and is no longer distinguishable from zero.
- **Reopening didn't reverse anything on capital.** Industries that regained the most migrants showed no fall in capital stock (−0.2%), investment (−0.6%) or plant and machinery (−1.9%); all intervals include zero. Outside tourism, output per hour actually rose *faster* where migrants returned (+3.5%, 2.2 to 5.5), the opposite of what H6 predicts.

**Verdict on H6: not supported, at least over 2–5 years.** NZ firms that lost migrant workers didn't respond by automating. They produced less, with fewer hours, and invested no more (where demand collapsed, less). When migrants came back, capital didn't fall. So the drop in output per hour that Test D found is not explained by migrant labour crowding out machines industry by industry.

**The main limit:** the closure was known to be temporary. Firms had little reason to buy machines to replace workers they expected back within two years, during a pandemic. The US end of the Bracero programme, where farms did mechanise, was permanent. So this test rules out a quick substitution response to a temporary loss. It can't rule out long-run substitution under permanently lower migration.

---

## 1. Data

| Series | Source | Coverage |
|---|---|---|
| Employees by industry and visa type | MBIE Migrant Employment Data (via Test B), averaged over March years | YE Mar 2013–2026 |
| Real net capital stock, GFCF, consumption of fixed capital, GDP, compensation of employees, by 56 detailed industry groups | Stats NZ, *National accounts (industry production and investment): YE March 2025* (`raw/statsnz_capital/`) | 1972–2025 |
| Net capital stock and GFCF by asset type (plant, machinery and equipment; intangibles; etc.), 16 broad industries | Same release | 1972–2025 |
| Capital services, labour input, hours, output, multifactor productivity, 18 industries | Stats NZ, *Productivity statistics 1978–2025* | 1978–2025 |
| Additions to fixed assets (capex), fixed tangible assets, employee counts, 46 industries | Stats NZ, *Annual Enterprise Survey 2025 (provisional)* | FY 2013–2025 |

**Industry units.** 44 market-sector industry groups (Stats NZ NZSIOC level 3). These are built from the ANZSIC subdivisions in MBIE's data, with agriculture (four groups) and food manufacturing (four groups) merged so the mapping is clean. Public administration, education and health are excluded, because their capital follows government budgets. The AES doesn't publish capex for agriculture, forestry, fishing and some finance groups, so AES results cover 36–38 industries.

**Exposure.**
- **Closure:** each industry's 2019 share of employees on the visa types that drained during the closure (working holiday, student, post-study). It averages 4.3% and runs from 0% (mining) to 14% (accommodation and food).
- **Reopening:** the 2019 share on any temporary visa, as in Test B.

Code: [`build_panel.py`](build_panel.py), [`models.py`](models.py), [`charts.py`](charts.py). Panels in `data/`, estimates in `results/` (`event_study.csv`, `long_differences.csv`, `exposure_thirds.csv`, `run_log.txt`).

## 2. The shock was large and temporary

![Event studies](fig_event_study.png)

**The shock (top-left panel).** For each 10 points of 2019 exposure:
- Migrant employees fell by **6.1% of the 2019 workforce** by YE March 2022 and 7.3% by 2023.
- They were back to baseline by 2025 (−0.4).
- The first stage is strong (F ≈ 100).

**The response.**
- **Total employment and hours fell and stayed lower:**
  - employment −6.7% by 2022 and −5.4% by 2025;
  - hours (16 measured-sector industries) −15% by 2022 and −10% by 2025.
- **Capital stock didn't respond.** It drifted slightly *lower* in exposed industries (−1.7% by 2022, −2.6% by 2025, with wide intervals).
- **The investment rate stayed flat.**

**In plain numbers.** Take the third of industries most exposed to the closure and the least exposed third, and index everything to YE March 2020 = 100:

| YE March 2025 | Least exposed third | Most exposed third |
|---|---|---|
| Real capital stock | 118 | 112 |
| Investment (GFCF, nominal) | 168 | 103 |

The industries that lost the most migrants ended the period with the *least* capital growth and almost no growth in investment.

## 3. Estimates

Long differences, two-stage least squares (2SLS). Coefficients are the % change in the outcome per 1% of 2019 employment lost in migrants (closure, YE Mar 2020→2022) or gained (reopening, 2022→2025). The bracketed interval is the Anderson–Rubin 95% set, which stays valid if the instrument is weak. Estimates are weighted by 2019 employment.

![Long differences](fig_long_differences.png)

**44 market industries**

| Outcome | Closure (per 1% lost) | Reopening (per 1% gained) |
|---|---|---|
| Employees | −1.09 [−1.47, −0.63] | −0.02 [−0.98, +1.05] |
| Real capital stock | −0.27 [−1.14, +0.51] | −0.24 [−1.36, +0.97] |
| Capital per worker | +0.81 [−0.14, +1.61] | −0.21 [−1.39, +0.93] |
| Investment (GFCF, window average) | −0.99 [−1.97, −0.09] | −0.58 [−3.07, +2.14] |
| Investment rate (pp) | −0.22 [−0.38, −0.07] | −0.02 [−0.37, +0.36] |
| AES capex per worker | +0.76 [−0.40, +2.34] | −1.60 [−2.81, −0.51]\* |
| Labour share of income (pp) | −0.41 [−0.95, +0.11] | +0.09 [−0.59, +0.93] |

\* The AES capex series has a pre-trend: exposed industries' capex was already falling relative to others in 2017–20. The reopening estimate shouldn't be read as migrants cutting investment.

**Excluding the three industries hit hardest by COVID tourism losses** (accommodation and food; rail, water and air transport; arts and recreation):
- Closure: capital stock −0.11 [−1.27, +0.96]; investment −0.80 [−2.50, +0.76].
- Reopening: capital stock −0.71 [−2.56, +0.80].

**16 productivity industries (Stats NZ productivity statistics)**

| Outcome | Closure | Closure, excl. tourism-hit | Reopening | Reopening, excl. tourism-hit |
|---|---|---|---|---|
| Hours | −2.45 [−4.78, −0.80] | −0.49 [−1.83, +1.23] | +0.41 [−1.98, +3.06] | −1.79 [−4.38, −0.32] |
| Capital services | −0.84 [−1.77, −0.09] | −0.42 [−1.85, +0.82] | −0.05 [−1.36, +1.43] | −0.89 [−3.50, +1.06] |
| Capital–labour ratio | +1.59 [+0.32, +3.37] | +0.03 [−2.28, +1.75] | −0.43 [−2.25, +1.31] | +0.96 [−0.31, +2.72] |
| Output per hour | +2.15 [+0.84, +3.87] | +1.07 [−1.24, +3.35] | +0.58 [−3.07, +3.74] | +3.48 [+2.19, +5.50] |
| Multifactor productivity | +1.85 [+0.84, +3.12] | +1.29 [−0.73, +3.52] | +0.91 [−2.41, +3.76] | +3.52 [+2.37, +5.18] |

**13 broad market industries, by asset**

| Outcome | Closure | Reopening |
|---|---|---|
| Plant, machinery and equipment stock | +0.41 [−2.75, +3.50] | −1.95 [−6.70, +1.56] |
| Plant, machinery and equipment stock per worker | +1.35 [−2.11, +4.29] | −0.54 [−4.45, +3.08] |
| Intangible assets (software, R&D) | +1.62 [−0.42, +3.85] | +4.14 [−1.87, +8.85] |

**Checks.**
- **Pre-trends.** Regressing 2017→2020 changes on the closure instrument gives no pre-trend in capital stock (reduced form −0.1 per 10 points, se 2.6) or employment (−0.3, se 1.6).
  - Output per hour shows a modest negative pre-trend (−3.6, se 1.5). That runs against the post-closure rise, so it doesn't explain it away.
  - AES capex has a clear pre-trend.
  - Intangible capital was already rising faster in exposed industries before 2020.
- **Investment is noisy.** GFCF by detailed industry moves by ±10% a year. The investment estimates use window averages, but their intervals remain wide.

## 4. What this means

1. **NZ firms didn't automate their way around the closure.** Every capital measure failed to rise in the industries that lost migrant workers: stock, investment, plant and machinery, capital services and AES capex. In those industries the closure meant less output from fewer hours, not more machines. This matches Test B, where jobs left by migrants mostly went unfilled.
2. **The productivity gain was a COVID composition effect.** Output per hour rose where migrants left, but only because of accommodation and food, and arts and recreation. There, the least productive hours disappeared along with demand. Elsewhere there is no clear effect.
3. **Migrants coming back didn't drag productivity down.** Outside the tourism industries, output per hour rose faster where migrants returned. This is the opposite of the "cheap labour makes firms lazy" story, although 14 industries is a small sample.
4. **So what explains Test D's fall in output per hour?** This test points away from industry-level substitution. Two explanations remain, neither tested directly here:
   - **Economy-wide capital shallowing.** When population jumps, the capital stock takes years to catch up, and Test D found extra investment going mostly into housing.
   - **Composition.** Added hours go disproportionately into lower-productivity industries.
5. **What the test can't say.** A temporary, pandemic-era shock is a weak trigger for long-lived investment. The evidence that labour scarcity drives mechanisation comes from permanent changes: the end of the US Bracero programme, and long-run differences across US regions. NZ hasn't had a permanent cut in migration since data at this detail began.

**Verdict on H6: not supported over 2–5 years.** Losing migrant workers didn't make NZ industries invest more or automate, and their return didn't make them invest less. The international hypothesis may hold for permanent changes in migrant supply. In NZ's one large natural experiment, firms absorbed the shock through output and hours, not capital.

## 5. Threats

- **COVID demand.** The most exposed industries were also the most hit by the loss of tourists and by lockdowns. That pushes investment down regardless of labour supply, which biases the test against finding substitution. Excluding the three tourism-hit industries doesn't change the capital results. That exclusion is the reason the productivity results are read as a composition effect.
- **Expectations.** The closure was announced as temporary. A permanent loss of migrant labour might produce a different response.
- **Small samples.** The main panel has 44 industries; the productivity statistics 16; the asset breakdown 13. Annual data covers only 2–3 years after each shock.
- **Measurement.** Capital stock is built by Stats NZ from past investment, so it moves slowly. Capital services and investment are the more responsive measures, and neither rises. AES capex is a book value and has pre-trends.

## Files

| File | Content |
|---|---|
| `data/unit_panel.csv` | 47 industry groups × YE March 2013–2026: employment by visa type, exposure, national-accounts capital and income, AES |
| `data/prod_panel.csv` | 18 productivity industries: hours, capital services, output, MFP, with employment and exposure |
| `data/asset_panel.csv` | 16 broad industries × asset type: real and nominal capital stock, GFCF |
| `results/event_study.csv` | Event-study coefficients for all outcomes |
| `results/long_differences.csv` | 2SLS long differences, all specifications, closure, reopening and 2017–20 placebo |
| `results/exposure_thirds.csv` | Least, middle and most exposed thirds, indexed to 2020 |
| `results/run_log.txt` | Full console output |
