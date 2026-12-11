# Migration vs the economy: first pass (9 Dec 2026)

**Inputs:** `inputs/*_vs_economy.csv`, made by `prepare_inputs.py` from `processed/panel_quarterly.csv`.
- 99 quarters, 2001 Q4 → 2026 Q2.
- Outcomes are year-ended totals (sum of the last four quarters).
- 15 predictors: 14 economic plus the share of the year with the border closed.

**Reports:** `reports/<outcome>_vs_economy/report.html`, from `run_analysis.py --time quarter_end`.

## What the data says

| Outcome | Strongest link | r | Holds without COVID quarters? |
|---|---|---|---|
| **Departures** (mostly NZ citizens) | Australia minus NZ unemployment rate | **−0.79** | Yes (−0.78) |
| Net migration | NZD per AUD; filled-jobs growth | −0.53; +0.41 | Weak overall (gap r = 0.31 → 0.46) |
| Non-NZ arrivals | Real house price growth (−); wage growth (+) | −0.57; +0.47 | No economic link to the gap (r = 0.00) |

1. **New Zealanders leave when Australia's job market is tighter than NZ's.** Each 1-point swing in the unemployment gap in Australia's favour goes with about **12,000 more departures a year** (11,600 excluding COVID quarters). For scale, departures average 92,000 a year. This single variable explains about 60% of the variation in departures.
2. **Arrivals of non-New Zealanders don't follow the economy.** Their biggest moves line up with policy and border events instead:
   - the 2020–22 closure;
   - the 2022 reopening and the new employer-sponsored work visa (AEWV), followed by the 2023 surge;
   - the 2024 tightening.

   This fits the island framing: inflows are gated by visa settings, while outflows have an open exit to Australia.
3. **Net migration is therefore mostly a policy story on the inflow side,** with an Australian labour-market story layered on top through departures.

## How much to trust it

- **Out-of-sample prediction is poor for the full 15-predictor models.** Forward-in-time cross-validation (train on earlier quarters, test on later ones) gives R² well below zero for all three. The tool's later "improvements" start from that broken baseline and should be ignored. The interaction and curvature p-values shouldn't be trusted either: they treat 99 overlapping, autocorrelated quarters as independent.
- **The one-variable departures model holds up better than the full model.** Out-of-sample R² is 0.21 for 2010–13 and 0.54 for 2022–26. It fails when trained on only the first four years, when the gap barely varied, and it also misses badly in 2014–18 (R² −10).
- **The 15 predictors are really about three factors.** The tool groups them into an NZ-boom cycle (the gap, job growth, GDP growth, house prices), a slow trend (participation, NZD/AUD, dwelling consents) and labour tightness/inflation. With about 25 years of data, there are only a handful of independent cycles to learn from.
- **These are correlations, not causes.** For example, house prices and migration feed each other.

## Suggested next steps

1. **Departures:** use annual NZ-citizen departures (`flows_annual.csv`, from figure.nz), add the gap lagged by 1–4 quarters, and fit a small time-series model with autocorrelation-robust errors.
2. **Arrivals:** model non-NZ arrivals against policy events (an event study around 2003-12, 2020-03, 2022-07 and 2024-04) instead of economic drivers. Use the visa-type split in `flows_monthly.csv`.
3. **Rerun with fewer predictors:** the tool on three composite scores, or a hand-picked set of 3–4 predictors.
