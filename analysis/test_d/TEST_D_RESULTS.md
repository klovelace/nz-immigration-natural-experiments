# Test D: Does migration-driven population growth raise or dilute GDP per person? (H1)

**Question.** When migration adds people to New Zealand, does GDP rise one-for-one with population (per-person output unchanged), by less (dilution), or by more?

**Natural experiment.** New Zealanders can live and work in Australia freely. When Australia's labour market is slack, fewer New Zealanders leave and more come home, so NZ's population grows faster for reasons that have little to do with NZ's own economy. Australian unemployment is therefore the instrument for NZ net migration. The models control for Australian and US output growth, a trend and COVID, to absorb the export-demand channel.

> **Revised 11 Dec 2026 after external review.** The headline is now framed as *unresolved*: the GDP-per-person estimate is robust across 11 sample, lag and control variants (section 5, point 6), but the exclusion restriction cannot be verified and the export check in section 5 fails. The instrument identifies people added at the NZ-citizen trans-Tasman margin, not the effect of all immigration streams.

**Short answer.**
- **The mechanism is strong.** Each extra point of Australian unemployment keeps or brings home NZ citizens worth **0.17% of NZ's working-age population a year**, from 1979 to 2017. NZ's own unemployment adds nothing once Australia's is in the model.
- **No dilution detected, if the instrument is valid.** In both designs the point estimates for GDP per person are positive; the quarterly estimate is precise, the annual one is not.

  | Design | Effect on GDP per person, per 1% of population added | 95% robust interval | Excludes no change (0)? | Excludes fixed pie (−1)? |
  |---|---|---|---|---|
  | Quarterly, 2002–2026, after 2 years | about +1.6 to +1.7% | +0.9 to +3.2 | Yes | Yes |
  | Annual, 1981–2025 | +0.3 to +1.2% | about −1 to +3 | No | Borderline |

  The "fixed pie" case (−1) means total GDP doesn't grow, so the extra people only divide it more thinly.
- **The gain comes from more work, not higher productivity.**
  - Hours worked per person rise strongly: the people who arrive or stay are disproportionately in work.
  - **Output per hour falls**, by about 1.5–2.7% per 1% of population, a result that holds across both designs.
  - Investment rises, overwhelmingly in **housing**: residential investment per person is up 11–15% per 1% of population.
  - Real wages show no effect.
  - Real house prices rise, but the instrument is weak for that outcome.

**Verdict on H1.** Unresolved. Conditional on Australian slack reaching NZ output only through migration (after controls for Australian and US growth), GDP per person rises over 1–3 years. That condition cannot be verified (section 5), and the composition is mixed:
1. The gain runs through hours, not productivity. Output per hour falls, which fits the Productivity Commission's concern that population-led growth spreads capital thinner.
2. A large share of the extra investment goes into housing rather than business capital.

---

## 1. Data

| Series | Source | Coverage |
|---|---|---|
| NZ-citizen permanent & long-term (PLT) migration with Australia; total PLT net migration | Stats NZ via figure.nz (`raw/figurenz_longrun/`) | 1979–2017, calendar years |
| Net migration, 12/16-month rule | Stats NZ (`processed/flows_monthly.csv`) | 2001–2026, monthly to quarterly |
| Real GDP, real investment (total, residential, non-residential), goods-export volumes | Stats NZ national accounts | 1987Q2–2026Q2 |
| Working-age population, employment, total actual hours (seasonally adjusted) | Stats NZ HLFS | 1986Q1–2026Q3 |
| GDP per person (total population) | World Bank via FRED | 1960–2025 |
| Australian unemployment; Australian and US real GDP | OECD/FRED | 1978– / 1959– / 1947– |

**Annual net migration** combines two series: PLT up to 2000, then the 12/16-month rule from 2001. They agree closely over 2001–17.

Code: [`build_panel.py`](build_panel.py), [`models.py`](models.py), [`charts.py`](charts.py). Data in `data/`, estimates in `results/`, console output in `results/run_log.txt`.

## 2. The mechanism

![Mechanism](fig_mechanism.png)

| Model | Effect of AU unemployment (pp of working-age pop) | Effect of NZ unemployment | n |
|---|---|---|---|
| NZ-citizen net PLT with Australia ~ AU unemployment + trend, 1979–2017 | **+0.166** (se 0.019) | | 39 |
| … + NZ unemployment, 1986–2017 | +0.157 (se 0.077) | +0.015 (se 0.062) | 32 |

The years with the smallest losses to Australia line up with Australia's slack labour markets: 1983, 1991–93 and 2014–16. The heaviest losses came in tight years: 1979, 2008 and 2011–12.

## 3. Estimates

The coefficient is the % change in the outcome per 1% of working-age population added by net migration. It is estimated by two-stage least squares (2SLS) with Newey–West standard errors. The bracketed interval is the 95% **Anderson–Rubin** confidence set, which stays valid when the instrument is weak.

### 3a. Annual, 1981–2025 (2-year windows)

The first stage gives an F statistic of 10–24 across the 1–3-year windows. Each point of Australian unemployment adds 0.46 pp of working-age population over two years.

| Outcome | 2SLS | se | Robust 95% interval | F | OLS |
|---|---|---|---|---|---|
| GDP per person (World Bank, total pop.) | **+1.18** | 0.95 | [−1.01, 3.11] | 21.6 | +0.89 |
| GDP per working-age person | +0.57 | 0.61 | [−0.87, 1.80] | 18.7 | +0.56 |
| GDP (total) | +1.28 | 0.76 | [−0.45, 2.95] | 16.7 | +1.14 |
| Hours per working-age person | +5.67 | 2.66 | [1.93, ∞) | 6.1 | +1.68 |
| GDP per hour worked | −2.73 | 0.92 | [−13.8, −1.65] | 5.3 | −0.67 |
| Investment per working-age person | +5.75 | 2.90 | [−0.09, 13.2] | 14.7 | +2.51 |
| Residential investment per working-age person | +15.4 | 6.69 | [5.73, ∞) | 8.6 | +3.24 |
| Non-residential investment per working-age person | +2.96 | 3.16 | [−4.29, 10.2] | 14.5 | +2.35 |
| Real hourly earnings | −1.47 | 1.54 | unbounded | 1.9 | +0.07 |
| Real house prices | +4.79 | 3.58 | [−1.97, 13.4] | 24.1 | +2.07 |

**GDP per person over 1-, 2- and 3-year windows**, with robustness checks:

| Specification | 1 yr | 2 yr | 3 yr |
|---|---|---|---|
| Baseline (World Bank per person) | +0.69 | +1.18 | +1.09 |
| Baseline (per working-age person) | +0.78 | +0.57 | +0.78 |
| NZ-citizen net migration as the regressor (World Bank) | +0.85 | +1.57 | +1.37 |
| Pre-COVID, to 2019 (World Bank) | +0.40 | +0.84 | +0.77 |
| Dropping 2019–2023 (World Bank) | +0.62 | +0.97 | +0.77 |
| No trend (World Bank) | −0.71 | −0.90 | −0.05 |

The no-trend estimate is unreliable: its first stage is weak (F ≈ 1), so its interval is unbounded.

### 3b. Quarterly local projections, 2002–2026

![Quarterly responses](fig_lp_iv_quarterly.png)

The first stage builds over time. The F statistic passes 10 from about 6 quarters, and reaches 25 at 8 quarters and 50 at 12. Estimates at 8 quarters:

| Outcome | 2SLS | Robust 95% interval | F |
|---|---|---|---|
| GDP (total) | **+2.74** | [1.90, 4.43] | 25.9 |
| GDP per working-age person | +1.64 | [0.90, 3.20] | 25.5 |
| Hours per person | +3.43 | [2.37, 6.06] | 19.1 |
| GDP per hour worked | **−1.62** | [−2.61, −1.10] | 14.1 |
| Investment per person | +8.05 | [3.00, ∞) | 10.0 |
| Non-residential investment per person | +3.90 | [0.47, 14.0] | 12.3 |
| Residential investment per person | +14.3 | [5.62, ∞) | 11.4 |
| Real hourly earnings | +0.22 | [−0.18, 0.50] | 14.8 |
| Real house prices | +15.4 | [7.22, ∞) | 4.5 (weak) |

At 12 quarters the effects shrink: GDP per person +0.88 [0.14, 1.93], GDP per hour −1.24 [−1.97, −0.77], total GDP +1.97 [1.22, 3.08].

![Both designs](fig_effects_forest.png)

## 4. How to read the magnitudes

- **The cleanest per-person number is "total GDP minus 1".** The HLFS working-age population is a smoothed, model-based series that picks up only part of a migration surge within two years. In the first stage it rises 0.28 pp at 8 quarters, against 1.05 pp of cumulative net migration. So "GDP per working-age person" can overstate the per-person gain.
  - Each 1% of population from net migration adds that population by definition, so the effect on GDP per person is the total-GDP effect minus 1.
  - Quarterly, at 8 quarters, that is **+1.74** (interval +0.9 to +3.4), which rejects dilution.
  - Annual, over 2 years, it is **+0.28** (interval about −1.45 to +1.95), which is positive but imprecise.
  - The World Bank per-person series, which uses total population, gives +1.18 [−1.01, 3.11].
- **Elasticities above 1 are short-run demand effects, not long-run productivity.** New residents need houses and spend on setting up, so construction and demand rise before supply catches up. The effect fades from about +2 at 6 quarters to about +0.9 at 12. With only a handful of independent trans-Tasman cycles, the design cannot pin down the long-run per-person effect.
- **Productivity per hour falls, and the bias runs toward understating the fall.** If the HLFS undercounts the new population, total hours are undercounted too, so the true drop in output per hour would be larger.
- **Hours per person rise** because the people who come or stay are mostly working-age and employed. HLFS hours per person is a survey average and does not depend on the population benchmark.
- **Housing.** Residential investment and real house prices rise strongly. The quarterly house-price elasticity (+15% per 1% of population) is large, and its first stage is weak. It is in the range of earlier NZ evidence (Coleman & Landon-Lane, 2007) that a 1% migration-driven rise in population lifts house prices by roughly 8–10% within a year. Test A found no *local* rent effect, so the housing pressure from migration looks national rather than district-specific.

## 5. Threats to validity

1. **Exclusion restriction (the trade channel).** Australia is NZ's largest export market, so Australian slack could hit NZ GDP directly and not only through migration. The models control for Australian and US GDP growth over each window.
   - The direct check is not clean. Conditional on those controls, Australian unemployment still predicts lower NZ goods-export volumes 8 quarters later: reduced form −1.15 (se 0.46), 2002–26.
   - In that case the instrument pushes migration up and exports down at the same time. That biases the GDP estimates *downward*, so the positive per-person result is, if anything, conservative.
2. **The first stage depends on the trend.** Without a linear trend the annual first stage collapses (F ≈ 1). Over 1979–2025 Australian unemployment trended down while NZ's policy-driven inflows of non-citizens trended up. The identifying variation is therefore Australian slack *relative to trend*.
3. **Composition.** The instrument moves NZ citizens and Australians, not visa migrants. It measures the effect of *adding people* to the economy, which is H1's claim. It does not measure the effect of a particular immigrant mix; Test C covers that.
4. **COVID.** The 2020–22 border closure is controlled for with a dummy. Dropping 2019–23 or ending in 2019 leaves the annual results essentially unchanged.
5. **First attempt, kept for the record.** Using HLFS working-age population growth as the endogenous variable gave a weak first stage: F 0.6–5 at 0–12 quarters. That is why the final design uses actual net migration (`results/quarterly_hlfs_pop_first_attempt.csv`).
6. **Sensitivity (added after review).** `sensitivity.py` re-estimates the quarterly model under 11 variants: instrument lags 0, 1, 2 and 4; 2 or 4 control lags; start 2005; end 2019; dropping windows that start in the GFC (2007–09) or COVID (2018–22); adding Australian interest rates and the NZD/AUD exchange rate; and adding NZ export growth. At 8 quarters GDP per person ranges from +1.16 to +2.78, and every Anderson–Rubin set excludes zero. Three variants have weak first stages (F ≈ 4: instrument lag 0, 2 control lags, end 2019). At 12 quarters several sets reach zero. GDP per hour ranges from −1.44 to −2.09. Results: `results/sensitivity_quarterly.csv`.
   - The export result in point 1 means the exclusion restriction fails for at least one channel. Arguing the bias is downward covers only that channel; tourism, investment and confidence channels have unknown sign.
7. **Not done:** the synthetic-control comparison with OECD countries around the 2020–22 closure, listed in the proposal as supporting evidence. It needs a cross-country quarterly GDP and population panel, and the closure coincides with very different pandemic policies everywhere.

## Files

| File | Content |
|---|---|
| `data/quarterly_panel.csv`, `data/annual_panel.csv` | Analysis panels |
| `results/mechanism.csv`, `results/mechanism_series.csv` | Trans-Tasman mechanism |
| `results/annual_iv.csv` | Annual 2SLS: 5 specifications × 11 outcomes × 1–3-year windows, with OLS, reduced form, first stage and Anderson–Rubin set |
| `results/quarterly_lp_iv_2001.csv` | Quarterly local-projection IV, 9 outcomes × horizons 0–12 |
| `results/exclusion_exports.csv` | Trade-channel check |
| `results/quarterly_hlfs_pop_first_attempt.csv` | Rejected first design |
