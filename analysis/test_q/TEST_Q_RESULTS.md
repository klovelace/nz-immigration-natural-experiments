# Test Q: Alternative instruments for the GDP effect (11 Dec 2026)

**Status:** exploratory. Follow-up proposal 5 from the external review.

**Question:** Test D's positive effect on GDP per person rests on one instrument, Australian unemployment. Australia's cycle can also reach NZ through trade, tourism and confidence. Do independent sources of variation in migration give the same answer?

**Short answer:** Neither alternative is clean enough to confirm or overturn Test D. Test D stays **unresolved**.
- **Origin-country "push" instrument.** Conditions in the other countries migrants come from, weighted by 2002–06 arrival shares, with Australia excluded.
  - **Origin unemployment** has the expected sign (more migration when origin unemployment is high) only at an 8-quarter lag. There it gives Test D's pattern almost exactly:
    - GDP per person **+1.8** [AR 0.9, 9.1];
    - output per hour **−1.3** [−2.6, −0.1];
    - first-stage F 6 (weak).
  - **But it rides the same global cycle as Australia.** It correlates 0.48 with Australian unemployment. Drop NZ's main export markets (China, the US, Japan, Korea, the UK) or control for Australian unemployment, and the instrument loses its power (F 0–4) or flips sign.
  - **Origin GDP growth,** with Australia controlled, is strong (F 16) and gives a smaller effect: GDP per person **+0.5** [0.2, 1.3], output per hour −0.4 [−1.1, +0.3]. However, its first stage has the *wrong* sign: faster growth abroad goes with *more* migration to NZ. That makes it a global-demand variable, not a push, so its exclusion restriction is no better than Test D's.
  - **The two instruments disagree.** With both Australian and origin unemployment in, the weak-instrument-robust test rejects every value for total GDP and output per hour at 8 quarters (an empty Anderson–Rubin set). They don't identify the same effect.
- **The 2020–22 border closure, cross-country synthetic control.** NZ's population fell 2.9% behind a weighted mix of OECD economies by 2022Q3, well outside the placebo range (±1.3%). GDP per person did not fall behind: it was +2.4% *ahead*, with placebo gaps of −7.2% to +6.5%.
  - **Against Test D at face value:** Test D's +1.6% per 1% of population would predict NZ GDP per person about 4.6% *below* the synthetic.
  - **But the comparison is too noisy, and confounded by NZ's COVID elimination strategy,** to reject that. It is weak evidence against a large positive short-run per-person effect, and no evidence for one.
- **Outcomes reported together** (8 quarters, preferred push specification vs Test D): hours per person +3.0 vs +3.4; real hourly earnings +1.5 vs +0.2; residential investment +17 vs +14; real house prices +18 vs +15. The house-price and investment intervals are unbounded above.
- **For your hypothesis:** the "growth per person" leg remains the weakest part of the case. No design here produces a clean, independent estimate. The two that can be estimated agree on output per hour falling in the short run. The border closure gives no sign that losing migrants raised or lowered GDP per person by more than a few percent.

![Test Q push instrument](fig_push_instrument.png)

![Test Q border closure](fig_border_synth.png)

## 1. Push instrument

**Design** (`push_iv.py`):
- **Shares.** Country c's share s_c of non-NZ-citizen migrant arrivals by country of last residence, 2002–06. Australia and "not stated" are excluded. 184 countries are matched to World Bank names, covering 99% of the remainder.
  - Largest shares: UK 19%, China 14%, Korea 8%, India 7%, South Africa 6%, Fiji 5%, US 5%, Samoa 3%.
- **Shocks.** World Bank WDI modelled-ILO unemployment and real GDP-per-person growth, annual, interpolated to quarters.
- **Push index.** push_t = Σ s_c × shock_c,t. Shares are re-normalised each year over countries with data.
- **Estimator.** Same local-projection IV as Test D:
  - endogenous regressor: cumulative net migration (% of population) over h quarters;
  - controls: 4 lags of Australian and US GDP growth, lags of the outcome and of net migration, a trend, window Australian and US growth, and COVID;
  - Newey–West errors; Anderson–Rubin 95% sets on a grid from −15 to +15;
  - 2002–26, 90 quarterly observations.
- **"Excluding top export markets"** drops China, the US, Japan, Korea and the UK from the shares. This leaves India, South Africa, the Pacific, the Philippines and Europe ex-UK.

**Results at 8 quarters,** % change per 1% of population added (`results/push_iv_estimates.csv`; h = 4 and 12 also there):

| Instrument | First-stage F (sign) | GDP per working-age person | GDP per hour | Real hourly earnings |
|---|---|---|---|---|
| Test D: Australian unemployment | 26 (+) | +1.64 [0.90, 3.20] | −1.62 [−2.61, −1.10] | +0.22 [−0.18, 0.50] |
| Origin unemployment, lag 4 | 0.5 | unbounded | unbounded | unbounded |
| **Origin unemployment, lag 8** | 6 (+) | **+1.77** [0.92, 9.06] | **−1.30** [−2.59, −0.12] | +1.54 [0.52, 8.04] |
| …at 12 quarters | 20 (+) | +1.50 [0.51, 3.75] | −0.65 [−1.53, −0.03] | +1.38 [0.83, 2.44] |
| …excluding top export markets | 0.4 | unbounded | unbounded | unbounded |
| Origin unemployment, Australian unemployment controlled | 4 (−, wrong sign) | +1.38 [0.44, >15] | unbounded | +1.00 [−2.94, 4.65] |
| Origin GDP growth, Australian unemployment controlled | 16 (+, wrong sign for a push) | +0.51 [0.18, 1.25] | −0.42 [−1.06, 0.31] | +1.87 [1.33, 2.94] |
| …also controlling NZ exports | 14 | +0.51 [0.17, 1.32] | −0.41 [−1.05, 0.36] | +1.82 [1.33, 2.81] |
| …excluding top export markets | 3 | unbounded | +0.05 [−1.09, 3.61] | +2.81 [1.77, >15] |
| Both: origin + Australian unemployment | 21 | +1.20 [0.93, 2.29] | empty AR set | +0.16 [−0.30, 0.49] |

**How to read it:**
- **The only push specification with the expected first-stage sign** (origin unemployment, 8-quarter lag) reproduces Test D's pattern: GDP per person up about 1.5–1.8%, output per hour down. But it is weak at 8 quarters. It also correlates with Australian unemployment (0.48) and doesn't survive dropping NZ's export markets. Its variation is largely the same global cycle (GFC, COVID) that drives Australian unemployment, so it isn't an independent check.
- **The strong specification** (origin GDP growth, Australia controlled) has a first stage pointing the wrong way. More migrants come when the world economy is strong. That is a pull, or a common-cycle variable, and its exclusion restriction (world growth affects NZ output only through migration) is implausible for a small open economy. Its smaller GDP-per-person estimate, +0.5, should not be treated as better identified.
- **Empty Anderson–Rubin sets** when both instruments are used mean no single effect fits both. That is direct evidence that at least one of them violates the exclusion restriction, or that they identify different migrant margins (returning New Zealanders vs foreign-born arrivals).

## 2. Border-closure synthetic control

**Design** (`synth_border.py`):
- **Outcome.** Real GDP (OECD QNA, USD PPP, chain-linked volumes, seasonally adjusted) per person (OECD quarterly population, smoothed with a 4-quarter centred mean), in % relative to 2019Q4.
- **Weights.** Non-negative, summing to one, fitted to NZ's 2010Q1–2019Q4 path.
- **Donors.** 37 OECD and partner economies with full data. Australia is excluded because it also closed its border.
- **Inference.** In-space placebos: each donor treated in turn.

**Migration shock.** Net migration fell from 0.37% of population a quarter (2017–19) to −0.03% (2020Q2–2022Q3). That is about 4.1% of population "missing" against the pre-COVID pace. It then surged to 0.76% a quarter in 2023.

| Outcome | Main donors | Pre-2020 fit (RMSPE) | Gap at 2022Q3 | Placebo gaps at 2022Q3 (5th–95th pct) | Mean gap 2024Q1–26Q1 |
|---|---|---|---|---|---|
| Population | Iceland, Luxembourg, Ireland | 0.42% | **−2.85%** | −1.30 to +1.24 | −3.13% |
| GDP per person | Latvia, Luxembourg, Switzerland, Norway, Greece, Belgium, US | 0.58% | +2.38% | −7.23 to +6.52 | −1.98% |
| Total GDP | Hungary, Latvia, Luxembourg, Iceland, Romania | 0.66% | +1.23% | −5.63 to +4.95 | −0.43% |

**How to read it:**
- **The population shock is clearly visible.** It is outside the placebo range.
- **GDP per person and total GDP are not.** NZ's post/pre fit ratio ranks 21st of 38 (p = 0.55) for GDP per person.
- **Total GDP held up while population fell behind,** so GDP per person rose relative to the synthetic. That fits migrants adding roughly proportionally to GDP or less, not more.
- **But the noise is large.** A placebo SD of 5 points means even Test D's implied −4.6% couldn't be detected.
- **The comparison is confounded.** NZ's elimination strategy gave it a shorter 2020 lockdown and a strong 2021 rebound, then a Delta lockdown and an earlier, sharper monetary tightening. All of these move GDP independently of migration.
- **The 2024–26 gap** (−2% per person while migration surged) coincides with NZ's 2023–24 recession. It can't be attributed to migration either.

## 3. Comparison with other New Zealand work

- **Reserve Bank of NZ, McDonald (2013, Analytical Note AN2013/10).** Net migration is strongly associated with NZ house prices over the following years, and about one house is built for every six migrants. That is consistent with Test D's and the push instrument's large house-price and residential-investment responses, whose intervals are open above.
- **Smith and Thoenissen (2018).** Using a structural model, they find migration shocks expansionary in per-capita terms. That is consistent with the sign of Test D, but it rests on model restrictions rather than an external instrument.
- **This study's contribution.** Without a credible instrument, the per-capita sign is not settled. Output per hour falls in every design that can be estimated.

## 4. Not done

- **Visa-rule changes as instruments** (for example the 2016–17 skilled-migrant points increases, the 2021 one-off residence visa, and the 2023 Green List). These need arrivals by visa subcategory tied to policy dates, and each shifts composition more than numbers. The public series in `processed/` gives visa groups only.
- **A cross-country panel IV,** using other small open economies' migration shocks. It would need harmonised migration flows, which the OECD publishes only annually.

## 5. Files

- [`push_iv.py`](push_iv.py):
  - `results/push_index_annual.csv`, `push_index_quarterly.csv`;
  - `results/push_iv_estimates.csv` (all specifications × 7 outcomes × h = 4, 8, 12);
  - `results/push_iv_log.txt`.
- [`synth_border.py`](synth_border.py): `results/synth_border_summary.csv`, `synth_border_paths.csv`, `synth_border_log.txt`.
- `../charts_pq.py` → `fig_push_instrument.png`, `fig_border_synth.png`.
- **Data:**
  - `raw/worldbank_wdi/` (World Bank API, CC BY 4.0);
  - `raw/oecd_qna/` (OECD SDMX API: QNA real GDP, population and employment);
  - `processed/arrivals_by_country_citizenship_visa_monthly.csv`.
