# Immigration in New Zealand: long-term effects isolated through natural experiments

Replication files for a study of twenty hypotheses about the economic and social effects of immigration to New Zealand. Each test uses a natural experiment and public data:
- the 2020–22 border closure and 2022 reopening;
- Australian labour-market swings;
- the Pacific Access ballot;
- shift-share predicted arrivals by district;
- a lifetime fiscal model.

**Status:** revised on 11 Dec 2026 after an external review. The synthesis now separates causal designs from associations and model results, reports weak-instrument-robust and small-sample intervals, and labels Tests F–V as exploratory. Test D's identification is treated as unresolved. Tests P (housing and the ability to build) and Q (alternative instruments for GDP) were added later the same day in response to the review's follow-up proposals. On 22 Dec 2026, Tests S–V were added, along with a caution that lost customers may explain part of Test B's jobs result.

- **Findings:** [`analysis/SYNTHESIS.md`](analysis/SYNTHESIS.md).
- **Latest additions (Tests S–V) and ideas for further tests:** [`analysis/NEW_EFFECTS_AND_TESTS.md`](analysis/NEW_EFFECTS_AND_TESTS.md).
- **Original plan and hypotheses:** [`analysis/STUDY_PROPOSAL.md`](analysis/STUDY_PROPOSAL.md).
- **Every data file:** where it came from and its quirks are in [`DATA_SOURCES.md`](DATA_SOURCES.md).

## Tests

| Test | Question | Script(s) | Write-up |
|---|---|---|---|
| A | Do rents rise where migrants settle? | `analysis/test_a/` | [results](analysis/test_a/TEST_A_RESULTS.md) |
| B | Do migrants displace local workers or lower wages? | `analysis/test_b/` | [results](analysis/test_b/TEST_B_RESULTS.md) |
| C | Lifetime fiscal balance by visa type and age at arrival | `analysis/test_c/lifetime_model.py` | [results](analysis/test_c/TEST_C_RESULTS.md) |
| D | Does population growth raise GDP per person? | `analysis/test_d/` | [results](analysis/test_d/TEST_D_RESULTS.md) |
| E | Do lottery-selected low-skilled migrants pay their way? | `analysis/test_e/` | [results](analysis/test_e/TEST_E_RESULTS.md) |
| F | Does migrant labour slow automation? | `analysis/test_f/` | [results](analysis/test_f/TEST_F_RESULTS.md) |
| G | Does Australian demand raise NZ training? | `analysis/test_g/` | [results](analysis/test_g/TEST_G_RESULTS.md) |
| H | Fiscal cost of emigration to Australia | `analysis/test_h/` | [results](analysis/test_h/TEST_H_RESULTS.md) |
| I | Is NZ First's vote associated with local arrivals? | `analysis/test_i/` | [results](analysis/test_i/TEST_I_RESULTS.md) |
| J | Crime | `analysis/test_j/crime.py` | [results](analysis/test_j/TEST_J_RESULTS.md) |
| K | New businesses | `analysis/test_k/firms.py` | [results](analysis/test_k/TEST_K_RESULTS.md) |
| L | School crowding | `analysis/test_l/schools.py` | [results](analysis/test_l/TEST_L_RESULTS.md) |
| M | Do locals move up? | `analysis/test_m/upgrading.py` | [results](analysis/test_m/TEST_M_RESULTS.md) |
| N | Does diversity lower trust? | `analysis/test_n/trust.py` | [results](analysis/test_n/TEST_N_RESULTS.md) |
| O | Migrants' children | `analysis/test_o/second_gen.py` | [results](analysis/test_o/TEST_O_RESULTS.md) |
| P | Housing demand vs the ability to build | `analysis/test_p/housing_supply.py` | [results](analysis/test_p/TEST_P_RESULTS.md) |
| Q | Alternative instruments for the GDP effect | `analysis/test_q/` | [results](analysis/test_q/TEST_Q_RESULTS.md) |
| R | Instruments from the literature (leave-out push; Australian rule changes) | `analysis/test_r/` | [results](analysis/test_r/TEST_R_RESULTS.md), [review](analysis/LITERATURE_INSTRUMENTS.md) |
| S | Do international students take domestic students' places? | `analysis/test_s/` | [results](analysis/NEW_EFFECTS_AND_TESTS.md) |
| T | Do migrants bring goods trade with their home countries? | `analysis/test_t/` | [results](analysis/NEW_EFFECTS_AND_TESTS.md) |
| U | Lost workers or lost customers? Prices and sales | `analysis/test_u/models.py` | [results](analysis/NEW_EFFECTS_AND_TESTS.md) |
| V | Did more businesses close where migrant workers left? | `analysis/test_v/models.py` | [results](analysis/NEW_EFFECTS_AND_TESTS.md) |

## How to replicate

```
python -m venv .venv
.venv/Scripts/activate        # Windows; on macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python replicate.py           # all tests; or e.g. `python replicate.py C E H`
```

- **Run order:** `replicate.py` runs the shared build steps, then each test's scripts in dependency order, then the summary charts. It prints `ok` or `FAIL` for each step.
- **Dependencies between tests:** C feeds E, H and O; A's district panel feeds I and J–P; I's small-area exposure feeds P; D's quarterly panel feeds Q; Q's estimator and D's annual panel feed R; B's panels and estimator feed U and V. S, T and V share `analysis/ivtools.py`.
- **Outputs:** results tables, run logs and charts are written into each test's folder, and the committed copies are the ones behind the write-ups.
- **Run time:** a full run takes about half an hour on a laptop; most of it is the Anderson–Rubin grids in Test R's push step (about 20 minutes).

## Data

- **Included:** all inputs except those listed below, under `raw/`. Tables built from them are in `processed/`. The sources are New Zealand government data released under CC BY 4.0, plus FRED, Jobs and Skills Australia and the Electoral Commission:
  - Stats NZ, via Infoshare, figure.nz and the census;
  - MBIE;
  - Education Counts;
  - NZ Police;
  - NZ Treasury;
  - Tenancy Services rental bonds and the HUD urban development dashboard (Test P);
  - OECD Quarterly National Accounts and World Bank indicators (Test Q, CC BY 4.0);
  - OECD International Migration Database (Test R, CC BY 4.0);
  - Stats NZ business prices and business financial data (Test U), and World Bank real GDP (Test T, CC BY 4.0).

**Not included:**
- **World Bank Long-Term Impacts of Migration Survey 2013–14** (catalogue 3011, `WLD_2013_LTIMS_v01_M`, DOI [10.48529/7vzn-hc41](https://doi.org/10.48529/7vzn-hc41)). Its terms do not allow redistribution.
  - To rerun Test E §5, register at the [World Bank Microdata Library](https://microdata.worldbank.org/index.php/catalog/3011), download the CSV version, and unzip it to `raw/world bank/WLD_2013_LTIMS_v01_M_CSV/`.
  - Without it, `replicate.py` skips the two microdata steps. Every other result, including the main Test E ballot estimate, still runs.
- **UN Comtrade trade files** (Test T). UN Comtrade restricts re-dissemination of its data, so `analysis/test_t/fetch_trade.py` downloads them from its free public service. `replicate.py T` does this for you and needs an internet connection the first time.
- **The full Figure.NZ household × bedrooms table** (90 MB). A 10 MB extract with every row Test P uses is included; the source link is in `DATA_SOURCES.md`.
- **Third-party reports** (PDFs from MBIE, Australian Treasury and others) used for calibration figures. Links are in `DATA_SOURCES.md`.

Some sources (Education Counts, NZ Police, data.govt.nz) block automated downloads, so those files were saved by hand. Download dates are in `DATA_SOURCES.md`.

## Conventions

- **Dollars:** present values in 2018/19 NZ dollars at a 3% real discount rate, unless stated.
- **District effects:** these are per extra *predicted* migrant arrival per 100 residents.
- **Standard errors:** clustered by district, industry or region, as noted in each write-up.

## Caveats

This is an independent analysis using public data. The fiscal model (Test C) is a model, not observed lifetimes. Each write-up's "Caveats" section lists the main weaknesses, and [`analysis/SYNTHESIS.md`](analysis/SYNTHESIS.md) §7 summarises how far to trust each test.

> MED disclaimer (required by Stats NZ): these results are not official statistics. They were created for research purposes from the Integrated Data Infrastructure (IDI), managed by Stats NZ. This applies to Tests B, F, U and V, which use MBIE's Migrant Employment Data.
