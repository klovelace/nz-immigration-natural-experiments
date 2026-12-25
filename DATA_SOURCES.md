# New Zealand immigration: data inventory

Checked 4 December 2026. "Verified" means the file or tool was opened and its structure confirmed. "Not yet checked" means it is a known source that hasn't been opened yet.

## 1. Migration flows (who arrives and leaves, and when)

| Source | What it contains | Coverage | Access | Status |
|---|---|---|---|---|
| **Stats NZ – International migration (monthly release)**, CSV: `citizenship-by-visa-by-country-of-last-permanent-residence` | Long-term migrant arrivals and departures by **citizenship × visa type × country of last residence**, with estimate, standard error, provisional/final status | Monthly, Jan 2001 – Sep 2026 | Direct CSV, 30 MB. [Release page](https://www.stats.govt.nz/information-releases/international-migration-september-2026/) | Verified |
| **Stats NZ – International migration**, CSV: `estimated-migration-by-age-and-sex` | Arrivals and departures by sex × 5-year age group | Monthly, Jan 2001 – Sep 2026 | Direct CSV, 4.7 MB | Verified |
| Stats NZ – International migration, Excel tables | Summary tables for the release | Same | Direct `.xlsx` | Link found, not opened |
| **MBIE Migration Data Explorer** ([app](https://mbienz.shinyapps.io/migration_data_explorer/)) | Admin visa data: **Population** (migrants on a valid visa each month, by visa type and demographics), A1(b) Arrivals, D1(b) Departures, **R1 Residence Decisions**, R4 Residence Occupations, R7 Residence Accepted, R8 On Hand, S1 Student Decisions, S7 First-time Students, V1 Visitor Decisions, **W1 Work Decisions**, W3 Work Occupations, LP1 Limited Purpose | Monthly, financial-year or calendar-year totals. Up to 4 breakdown variables (e.g. nationality, visa substream, occupation, region) | Interactive Shiny app with a "Download Data as CSV" button. No direct file URLs, so pulls need the browser. All counts randomly rounded to base 3 | Verified (dataset list) |
| INZ statistics page ([link](https://www.immigration.govt.nz/about-us/research-and-statistics/statistics/)) | `AEWV-Data-Report.xlsx` (Accredited Employer Work Visa approvals), `RSE-Website-Stats.xlsx` (seasonal workers), refugee statistics pack (PDF), arrivals by month and visa type (PDF), residence decisions by financial year (PDF) | Varies | Direct downloads. The two `.xlsx` files are 131 KB and 71 KB | Verified (links and sizes) |
| figure.nz tables (e.g. [arrivals by visa type 2001–2025](https://figure.nz/table/yqu5ErEiHpCMCeKv), [migration by citizenship](https://figure.nz/table/HHsAm2RdHlRtmhfR), [by territorial authority](https://figure.nz/table/eNMZ44VlvPa0X6zD)) | Repackaged Stats NZ and MBIE series, including regional breakdowns | 2001–2025 | CSV per table | Found in search |
| **Long-run history (pre-2001)** | Permanent and long-term (PLT) migration from 1922 onward. Productivity Commission [historical paper](https://thehub.swa.govt.nz/assets/Uploads/International-migration-to-NZ_historical-themes-and-trends.pdf) (net migration 1923–2016, and as a share of population 1861–2018). Department of Labour [PLT paper](https://mbie.govt.nz/dmsdocument/2749-permanent-and-long-lerm-migration-pdf) (1947–2011). RBNZ table M12 | 1860s–2019 | Mostly PDF charts or Infoshare (being retired). RBNZ blocks scripted downloads | Not yet checked |

### Downloaded 8 Dec 2026 → `raw/`

| File | Rows | Notes from profiling |
|---|---|---|
| `raw/statsnz_migration_2026-09/…-citizenship-by-visa-by-country-of-last-permanent-residence.csv` | 371,194 | **Arrivals only** (no departures). Columns: citizenship (NZ / non-NZ / TOTAL), visa (6 types + TOTAL), country of last residence (individual countries plus region subtotals). |
| `raw/statsnz_migration_2026-09/…-estimated-migration-by-age-and-sex.csv` | 55,043 | Arrivals, Departures and **Net**. Sex (Female / Male / TOTAL) × 20 age groups (incl. TOTAL). |
| `raw/inz_reports/AEWV-Data-Report.xlsx` | 6 sheets | Accredited Employer Work Visa, Jul 2022 → Oct 2026: applications submitted/approved/declined/decided/arrived, by month, nationality, sector, occupation. Formatted report: headers at row ~15; small counts suppressed as `<=5`. |
| `raw/inz_reports/RSE-Website-Stats.xlsx` | 3 sheets | Seasonal workers (RSE) arrivals by region × nationality × sex, financial years 2012/13 → 2026/27; onshore workers now; processing times. Same formatted layout. |

**Gotchas found while profiling:**
- **Total rows are built in.** Every dimension has a `TOTAL` category, and country of residence also has the region subtotals `Asia`, `Europe`, `Africa and the Middle East`, `Oceania and Antarctica`, `The Americas`, plus `Not Stated`. Summing all rows overcounts several times over, so always filter to `TOTAL` or to the leaf categories only.
- The two files agree exactly on annual arrivals (2001–2026), so the filtering is right.
- **Visa type starts July 2003.** Before that, about 70% of arrivals are coded `Other`, so visa-mix analysis starts in 2003-07.
- **Provisional months run 2025-06 → 2026-09.** Stats NZ revises these each month. Standard errors on monthly net migration reach about ±430.
- Departures by citizenship or country aren't in these files. They are in the release's Excel tables (`international-migration-september-2026.xlsx`, not yet downloaded).

**Headline check (net long-term migration, calendar years):** 2016 +62.9k, 2019 +72.6k, 2020 +36.8k, 2021 −15.0k, 2023 **+126.2k** (record), 2024 +23.7k, 2025 +11.0k, Jan–Sep 2026 +20.5k.

### MBIE Migration Data Explorer pulls → `raw/mbie_explorer/` (9 Dec 2026)

These are monthly, July 2016 → October 2026. They count **people** (principal and secondary applicants) and are randomly rounded to base 3.
- `R1_…_substream_decision_nationality.csv`, `R1_…_substream_decision_age_gender.csv`, `R1_…_stream_substream_decision.csv`: residence decisions. There are 3 streams and 27 substreams, including 2021 Resident Visa, Green List, Skilled Migrant, Parent, Partnership, Refugee Quota, Pacific Access and Samoa Quota.
- `W1_…_substream_decision_nationality.csv` and `W1_…_substream_decision_age_gender.csv`: work decisions, 15 substreams (Skilled Work, which includes AEWV; Working Holiday; Relationship; Work-RSE; Job Search, i.e. post-study; and others).
- `POP_…_visatype_nationality.csv`: the stock of migrants in NZ on the last day of each month, by visa type (Work, Student, Recent Resident, Other) and nationality. "Recent resident" means 5 years or less on a resident visa (definition changed Nov 2025).

To re-pull these, open the explorer, choose the dataset and variables, and use "Download Data as CSV". The download link is session-specific, so it can be fetched with curl while the page is open.

### Processed tables (`processed/`, built by `build_tables.py`)

Rebuild with `.venv\Scripts\python nz_immigration\build_tables.py`. It prints 19 checks, all passing as of 9 Dec 2026. The economy code is in `economy.py`.

**Analysis panels (one row per period, numeric columns, ready for `run_analysis.py`):**
- `panel_quarterly.csv`: **recommended for migration-vs-economy work.** 103 quarters, 2001 Q1 → 2026 Q3, 73 columns. Migration is summed to quarters (stocks taken at quarter end), joined to quarterly economy data. GDP and house prices run to 2026 Q2; the rest to Q3.
- `economy_quarterly.csv`, `economy_monthly.csv`, `economy_annual.csv`: economy only, from 1986.
- `flows_monthly.csv` (now 79 columns) and `flows_annual.csv` (now 77 columns) also carry the economy columns.
- `flows_monthly.csv`: 309 months, 2001-01 → 2026-09; 48 migration columns plus the economy columns.
  - Stats NZ flows: arrivals, departures and net, each with standard errors; NZ vs non-NZ arrivals; arrivals by visa (from 2003-07, `visa_coded`=1); arrivals by region of last residence; the 20–39 age share.
  - Flags: `covid_border_closed`, `provisional`, `policy_events`.
  - MBIE (from 2016-07, `mbie_covered`=1): residence approvals by stream (incl. 2021 Resident Visa); work approvals by substream; declines; migrant stock by visa type.
- `flows_annual.csv`: calendar years 2001–2026; 42 migration columns plus the economy columns. Flows are summed; stocks are taken at December (or the last month available); `complete_year` marks partial years.
  - It adds NZ-citizen and non-NZ departures and net from figure.nz (through 2025).

**Detail tables (long format, leaf categories only, no TOTAL rows):**
- Stats NZ: `flows_by_age_sex_monthly`, `arrivals_by_country_citizenship_visa_monthly`, `arrivals_by_region_citizenship_visa_monthly`.
- figure.nz: `flows_by_citizenship_annual` (46 citizenships, with departures).
- MBIE: `residence_decisions_by_nationality_monthly`, `residence_decisions_by_age_gender_monthly`, `work_decisions_by_nationality_monthly`, `work_decisions_by_age_gender_monthly`, `migrant_population_by_visa_nationality_monthly`. Zero rows dropped.
- INZ: `aewv_by_month/nationality/sector/occupation` (stage × location; `suppressed`=True where the source shows `<=5`; `partial_month` marks Nov 2026). `rse_arrivals_by_region_nationality` and `rse_arrivals_totals` (official totals).

**Known issues:**
- **RSE cells don't add to the official totals in the COVID border years.** In 2020/21 and 2021/22 the male region × nationality cells exceed INZ's own Total row by 12% and 9%. Other years match within 1% once suppression is allowed for. This is in the source, not the parser: the columns line up and there are no subtotal rows. The likely cause is workers counted in more than one region-of-arrival row while the Total counts each person once. Use `rse_arrivals_totals.csv` for national totals.
- **figure.nz citizenship data is an older vintage.** It matches Stats NZ exactly for 2001–2021. 2022+ differ, by up to 5% in 2025, because Stats NZ has revised those years since. For 2022 onward, prefer Stats NZ totals; use figure.nz only for the citizenship split.
- **MBIE totals vary slightly between breakdowns** (≤0.04% overall), because each cell is randomly rounded to base 3. Aggregate from the finest table you need rather than mixing tables.
- **AEWV approvals (INZ report) are applications; MBIE counts people.** AEWV approvals are about 93% of MBIE "Skilled Work" approvals for Jul 2023–Jun 2026, which is consistent with AEWV sitting inside that substream.

**Definition break.** Before 2001 (and the legacy series to 2019), the data use the *intention-based* PLT definition: what travellers wrote on their arrival card. The Stats NZ series used here is *outcome-based* (the 12/16-month rule: someone counts as a migrant only if they actually stayed or left for 12 of the following 16 months). The two cannot be spliced without adjustment. Recent months are also provisional and get revised, which is what the `status` and `standard_error` columns track.

## 2. Composition of the migrant population

- Stats NZ flows above, by citizenship, visa, age and sex.
- MBIE Population dataset: the stock of temporary and recent-resident migrants by visa type.
- Census birthplace and years since arrival, 2013, 2018 and 2023, via Aotearoa Data Explorer (Infoshare is being retired). Not yet checked.
- International comparisons: OECD International Migration Database and UN DESA migrant stock. Not yet checked.
- Australia's ABS data on NZ-born people living in Australia, which captures the largest outflow. Not yet checked.

## 3. Economy (downloaded 9 Dec 2026)

**Stats NZ** (`raw/statsnz_economy/`, latest releases from the [CSV downloads page](https://www.stats.govt.nz/large-datasets/csv-files-for-download/)). Only the national headline series are kept, read straight from the zips by series code:

| Series | Code | Frequency | From |
|---|---|---|---|
| Unemployment / employment / participation rate (SA, 15+) | HLFQ.S1F3S / S1H3S / S1E3S | Quarterly | 1986 Q1 |
| Employed, working-age population (000s, SA) | HLFQ.S1A3S / S1D3S | Quarterly | 1986 Q1 |
| Labour Cost Index, all salary & wage rates | LCIQ.SG53Z9 | Quarterly | 1992 Q4 |
| Average hourly earnings, ordinary time (QES) | QEMQ.SAAZ9A | Quarterly | 1989 Q1 |
| Real GDP, production, chain volume, SA ($m) | SNEQ.SG01RSC00B01 | Quarterly | 1987 Q2 |
| Nominal GDP, expenditure, SA ($m) | SNEQ.SG02NSC00B15 | Quarterly | 1987 Q2 |
| Real GDP per capita, December years | SNEA.SG09RAC00B01NZD | Annual | 1991 |
| CPI all groups | CPIQ.SE9A | Quarterly | 1914 (kept from 1986) |
| Filled jobs, earnings (SA) | MEIM.S1ZS / S2ZS | Monthly | 1999-04 |
| New dwellings consented (actual / SA) | BLDM.SFTZ1100A1A / A1S | Monthly | 1965 (kept from 1986) |

**FRED** (`raw/fred/`, fetched as `fredgraph.csv?id=…`):
- BIS residential property prices, nominal and real (QNZN628BIS, QNZR628BIS; 2010=100; quarterly from 1962).
- Australian unemployment (LRUNTTTTAUM156S, monthly).
- NZD/USD and AUD/USD (CCUSMA02NZM618N / AUM618N), which give NZD per AUD.
- NZ and Australian 3-month interest rates (IR3TIB01NZM156N / AUM156N).
- World Bank GDP per capita in constant US$ for NZ and Australia (NYGDPPCAPKD…).
- Two OECD copies of NZ unemployment and CPI, used only to cross-check Stats NZ. Both match exactly.

**Not included:** regional unemployment and house prices; rents (the Stats NZ rental index CSV stops at Sep 2023); Australian wages. These can be added if the analysis needs them.

**Derived columns:**
- Year-on-year growth: CPI, real GDP, LCI, hourly earnings, real hourly earnings (QES ÷ CPI), house prices (nominal and real), filled jobs.
- Real GDP per working-age person.
- Trans-Tasman gaps: `unemployment_gap_au_minus_nz` (negative means Australia's labour market is tighter), `interest_gap_nz_minus_au`, `nzd_per_aud`, `gdp_per_capita_ratio_au_to_nz`.

**Timing:** quarterly values are stamped at the quarter's last month. In `economy_monthly.csv` and `flows_monthly.csv`, quarterly series are repeated across their three months and carry a `_q` suffix. They are not monthly data, so use `panel_quarterly.csv` for anything that leans on them. Annual figures average rates and indices, sum flows, and leave incomplete years blank.

## 4. Policy changes

- [`policy_timeline.csv`](policy_timeline.csv) is a starter list of major policy events, to verify before use in modelling.
- **Systematic sources** to build or verify it:
  - OECD *International Migration Outlook*, New Zealand country notes ([2026](https://www.oecd.org/en/publications/international-migration-outlook-2026_a9eab36b-en/full-report/new-zealand_4bb3d678), [2024](https://www.oecd.org/en/publications/international-migration-outlook-2024_50b0353e-en/full-report/component-38), [2023](https://www.oecd.org/en/publications/2023/10/international-migration-outlook-2023_0faed233/full-report/component-38.html)). Each year's note summarises that year's policy changes.
  - MBIE, [*Immigration policy changes 2001–2008*](https://mbie.govt.nz/dmsdocument/2722-appendix-f-immigration-policy-changes-between-2001-2008-pdf).
  - Te Ara, [*History of immigration*](https://teara.govt.nz/en/history-of-immigration/page-16), for 1840s–2000s context.
  - Migration Policy Institute country profiles ([history](https://www.migrationpolicy.org/article/new-zealand-migration-profile-history), [temporary-migration reliance](https://www.migrationpolicy.org/journal/country-profile/new-zealand-settler-colony-country-reliant-temporary-immigration)).
  - Office of the Auditor-General, [*How the skilled residence system works* (2024)](https://oag.parliament.nz/2024/skilled-residence-visas/part2.htm).
  - INZ news centre for 2025–26 changes, e.g. [SMC changes from August 2026](https://www.immigration.govt.nz/about-us/news-centre/further-changes-to-the-skilled-migrant-category-to-come-into-effect-in-august-2026) and [new National Occupation List occupations and the median wage rise](https://www.immigration.govt.nz/about-us/news-centre/new-occupations-recognised-under-the-national-occupation-list-and-annual-median-wage-increase).
  - MBIE proactive releases on the SMC review (Cabinet papers 27967–27975).

## 5. District (territorial authority) data for Test A (downloaded 9 Dec 2026)

| File | Contents | Source |
|---|---|---|
| `raw/tenancy_bonds/figurenz_rent_bonds_by_TA_monthly.csv` | Bonds lodged/active/closed and median, geometric-mean and quartile rents by TA, monthly Feb 1993 – Sep 2026 | MBIE bond data via [figure.nz table 6eAb5oKICt5UApKE](https://figure.nz/table/6eAb5oKICt5UApKE) |
| `raw/figurenz_district/migration_direction_citizenship_TA_YEFeb2014_2024.csv` | Arrivals, departures and net by TA and citizenship (NZ / Australia / all non-NZ / all), YE Feb 2014–2024 | Stats NZ via [figure.nz](https://figure.nz/table/eNMZ44VlvPa0X6zD) |
| `raw/figurenz_district/census_birthplace_age_TA_2013_2018_2023.csv` | Census usually resident population by TA, birthplace (about 95 countries and groups) and age group | Stats NZ via [figure.nz](https://figure.nz/table/9ana2rUMeYhFhYU8) |
| `raw/statsnz_district_extracts/consents_TA_monthly_dwellings.csv` | Dwelling consents by TA, monthly 1965–2026, extracted from the 760 MB file in `building-consents-issued-october-2026.zip` | Stats NZ |

Gotchas:
- **District allocation of migrants collapses after 2018.** The share of non-NZ arrivals assigned to a TA was 88–91% in YE Feb 2014–2018, 64% in 2019, 14% in 2020 and 28–34% in 2021–2024. The rest are "Not applicable/not stated". Don't sum TA flows for recent years; use the shift-share prediction, or gross up by the allocation rate (a strong assumption).
- **Direct downloads are blocked.**
  - The tenancy.govt.nz CSVs sit behind bot protection, so the figure.nz copy is used. It's one month older.
  - The Stats NZ data API (api.data.stats.govt.nz) serves structure metadata without a key, but every **data** request needs a free subscription key. The figure.nz census table was used instead.
  - The figure.nz `/download` endpoint sometimes returns 503 (retry) or 410 (table replaced: find the new id on any chart page that uses it).
- **Name mismatches.**
  - Building-consent TA names drop macrons ("Whangarei") and use "Wanganui". `build_panel.py` normalises them.
  - The census table lists Zambia under South-East Asia, which is a source error; it's remapped to Africa.
- **Small districts have gaps.** Some (Kaikōura after 2017, Waimate after 2022, Mackenzie, Wairoa and others) have months with no published rent, so they drop out of those years.

## 6. Fiscal data for Test C (downloaded 10 Dec 2026)

| File | What it is | Source |
|---|---|---|
| `raw/treasury_an24_09/data.csv` (+ two figure scripts) | Tax and spending per person by 5-year age group, 2018/19: direct and indirect tax, NZ Super, other income support, health, education, market income; several income-sharing assumptions | NZ Treasury AN 24/09, IDI outputs, GitHub `Treasury-Analytics-and-Insights/analytical-note-24-09-fiscal-incidence-and-inequality-by-age` (CC0) |
| `raw/figurenz_fiscal/core_crown_expenses_by_function.csv` | Core Crown expenses by function (COFOG), YE June 1997–2025, NZD m | figure.nz table MICh0hHa9tR97pI8 (Treasury) |
| `raw/figurenz_fiscal/core_crown_tax_revenue.csv` | Core Crown tax, revenue and balances as % of GDP, YE June | figure.nz table NXR4HQVnsAn4DNYK |
| `raw/figurenz_fiscal/ird_tax_revenue_by_type.csv` | Inland Revenue collections by tax type, to 2017 | figure.nz table o3oqwwSa02nXina4 |
| `raw/au_treasury_varela2021/` | Australian Treasury "Lifetime fiscal impact of the Australian permanent migration program" (2021): PDF, extracted text, chart-data workbook; `Chart_10.csv` (NPV by age at arrival and stream) and `Chart_11.csv` (employment gap by years since arrival) | treasury.gov.au p2021-220773 |

Sources used only as summaries (not downloadable here):
- NZ Treasury AN 26/02, "Transnationalism and tax payments among the foreign-born" (2026). Foreign-born were 32% of the population and paid 38% of market-income tax in 2024. 68% of the 2010 residence cohort was still in NZ in 2024.
- NZ Super residency rule: Work and Income, "Change to residence criteria for NZ Super and Veteran's Pension" (10 years rising to 20 by birth date from July 2024; 5 years since age 50 unchanged).

Gotchas:
- **treasury.govt.nz and mbie.govt.nz block automated downloads** (403 or Incapsula bot pages). The MBIE Parent-visa fiscal study, the MBIE 2013 migrant labour-market report and the BERL 2013 fiscal report need a person to open them in a browser.
  - `raw/mbie_reports/` holds three ~1 KB HTML block pages saved under `.pdf` names. They are not the reports and can be deleted.
- AN 24/09 suppresses some small cells (e.g. education spending at 55+). The model treats these as 0.

## 7. National time series for Test D (downloaded 10 Dec 2026)

| File | What it is | Source |
|---|---|---|
| `raw/figurenz_longrun/plt_departures_by_destination.csv` | Permanent & long-term arrivals, departures and net by country of residence (about 250) and citizenship (NZ / Australian / all), calendar years 1979–2017 | Stats NZ via figure.nz table 0yefQRHlYpyjWp1z |
| `raw/figurenz_longrun/plt_by_citizenship_annual.csv` | PLT migration by citizenship and region, years to June 1979–2015 | figure.nz table TCVMPL5hc8LI8U5V |
| `raw/figurenz_longrun/population_change_components.csv` | Natural increase, net migration and intercensal adjustment, years to June 1961–2015 | figure.nz table MhfAF2DtMDkE95nl |
| `raw/fred/NGDPRSAXDCAUQ.csv`, `GDPC1.csv`, `LRUNTTTTAUQ156S.csv` | Australian real GDP (SA, quarterly from 1959), US real GDP, Australian unemployment (quarterly) | FRED |

Also used, already on disk:
- Stats NZ GDP file: real seasonally adjusted gross fixed capital formation (SNEQ.SG02RSC01P51T4 total; …P51AN1110 residential; …P51AN1199 non-residential) and goods-export volumes by commodity (SNEQ.SG02RSC17P61*).
- HLFS total actual weekly hours (HLFQ.SHC, seasonally adjusted).

Gotchas:
- PLT migration was discontinued after 2017. From 2001 the analysis uses the 12/16-month-rule series. The two agree closely over 2001–17, and the combined series uses PLT up to 2000.
- The HLFS working-age population is smoothed and benchmarked, so it responds to migration with a long lag. Don't use its quarterly changes as a measure of migration.
- The GDP file has no total real exports series in seasonally adjusted chain volumes. The commodity components are summed as an approximation.

## 8. Industry employment and wages for Test B (downloaded 10 Dec 2026)

| File | What it is | Source |
|---|---|---|
| `raw/mbie_med/migrant-employment-data-standard-output.zip` | MBIE Migrant Employment Data, standard output, Sept 2026 release (21.9 MB). Monthly PAYE headcount by ANZSIC division/subdivision × region × visa type (13 types), Jan 2012 – Sep 2026; provisional from Jun 2026. 11 CSVs; the subdivision × region × visa file is 355 MB unzipped. | [MBIE Migrant Employment Data](https://www.mbie.govt.nz/immigration-and-tourism/immigration/migration-research-and-evaluation/migrant-employment-data) |
| `raw/mbie_med/med_standard_data_dictionary.pdf`, `med_dict.txt` | Data dictionary (visa-type definitions, rounding and suppression rules) | MBIE dmsdocument 29572 |
| `raw/mbie_explorer/W3_work_occupations_monthly_substream_decision_submajor.csv` | Work-visa decisions by substream × occupation sub-major group, monthly Jul 2016 – Oct 2026. About 55% of approvals have no occupation recorded (working holiday, partner, post-study). Not used in the final design. | MBIE Migration Data Explorer, dataset W3 |

Also used, already on disk: the Stats NZ Labour Cost Index (private sector, salary and ordinary-time wage rates, `LCIQ.SG41xx`, 28 industry groups), GDP(P) chain volume SA by ANZSIC06 industry group (`SNEQ.SG01RSC04B01xxx`), and QES average ordinary-time hourly earnings by industry.

Gotchas:
- **mbie.govt.nz downloads work with plain curl** for the `/assets/` and `/dmsdocument/` links on this page, unlike the report PDFs that hit the bot wall in section 6.
- **MED "NZ Citizen" means NZ citizens plus anyone resident for 5+ years.** Residents move into it five years after gaining residence, so it is not a fixed group.
- **A person who changes visa, industry or region within a month is counted in both categories** for that month.
- **Cells are rounded** (base 3 below 18 people, coarser above) **and suppressed** below 6 people or 3 employers. Subdivision sums match MED's own division totals within 2%, except public administration (91%).
- **MED counts are not seasonally adjusted**, and migrant-reliant industries (horticulture, tourism) are strongly seasonal.
- **The disclaimer must be published with any MED-based output** (see the README in the ZIP).

### Regional extension of Test B (no new downloads)

Built from files already on disk:
- **MED region × division × visa** (`base_anzsic1_region_visa.csv` in the MED ZIP). Cell sums run 3–4% above MED's own regional totals (`base_region_visa.csv`), consistent with people holding jobs in two industries being counted in each. "Area Outside Region" and "Unknown" are excluded.
- **HLFS by regional council** (`hlfs-sep26qtr-csv.csv` in `raw/statsnz_economy/labour-market-statistics-september-2026-quarter.zip`), series `HLFQ.S2{A,B,C}3Q{area}` = employed / unemployed / not in labour force, both sexes, quarterly, not seasonally adjusted. Only 12 areas: Gisborne + Hawke's Bay and Tasman + Nelson + Marlborough + West Coast are combined. This file uses one column per classification (e.g. `Regional Council`, `Sex`), not `Series_title_1..n`.
- **Net migration by territorial authority × citizenship** (`raw/figurenz_district/migration_direction_citizenship_TA_YEFeb2014_2024.csv`), aggregated to the 16 regional councils with the mapping in `analysis/test_b/build_regional.py` (Taupō assigned to Waikato; Chatham Islands dropped).

## 9. Pacific ballot evidence for Test E (read online, nothing saved to raw/)

| Source | Used for |
|---|---|
| Gibson, McKenzie, Rohorua & Stillman (2015), IZA DP 9492, https://docs.iza.org/dp9492.pdf | Tongan PAC ballot winners' NZ earnings, employment, household size, remittances (Tables 2–4) |
| Sin & Ormsby (2018), Motu WP 18-17 for MBIE, https://www.mbie.govt.nz/assets/1f5b538e9f/settlement-experience-of-pacific-migrants-in-nz.pdf | SQ/PAC employment, benefit receipt and retention (text statements; figures not machine-readable) |
| MSD, Families Package Q&A (2017), https://www.msd.govt.nz/about-msd-and-our-work/newsroom/2017/families-package-qas.html | 2018/19 Family Tax Credit, abatement, Minimum Family Tax Credit, Best Start |
| World Bank Microdata Library, catalogue 3011: Long-Term Impacts of Migration Survey 2013-14 (WLD_2013_LTIMS_v01_M, DOI 10.48529/7vzn-hc41), public-use CSV, downloaded by the user with their own account to `raw/world bank/WLD_2013_LTIMS_v01_M_CSV/` (1.5 MB) | Household-by-household pricing in Test E §5: MIG1 roster (`s1q1` age, `s1q3` sex, `s1q4` relationship 1 = principal, 2 = spouse, 3 = child, 4–9 other relatives/grandchildren; `s1q12` earnings last week, `s1q9` weekly income over past 12 months), MIG1 front cover (interview date), `davidshhdata1.csv` (ballot status, country, remittances `send_total`) |

Gotchas:
- **legislation.govt.nz returns 403 to automated fetches**, so the In-Work Tax Credit and Best Start income test were not checked against the Act.
- **The ageconsearch.umn.edu copy of the Motu paper returns 403**; the MBIE copy works.
- **PDFs fetched through the web tool come back as raw bytes**; run `pdftotext -layout` on the saved file.
- **LTIMS `hh_earnings` = sum of roster `s1q12` × 52**, so it is last week's earnings annualised. Arrival year is not recorded per household; 2002–05 ballot winners are taken to have arrived in mid-2004. Weights are constant within ballot winners, so analysis is unweighted.

## 10. Capital and automation (Test F)

Downloaded 11 Dec 2026 from the Stats NZ CSV page (https://www.stats.govt.nz/large-datasets/csv-files-for-download/) into `raw/statsnz_capital/`:

| File | Size | Used for |
|---|---|---|
| `annual-enterprise-survey-2025-financial-year-provisional.csv` | 9.5 MB | AES by NZSIOC industry, FY 2013–2025: `H27` additions to fixed assets (capex), `H26` fixed tangible assets, `H11` depreciation, `H12` wages, `H01` income; employee count = `H01` / `H34` (income per employee count). Level 3 industries; mining (`BB`) and wholesale (`FF`) only at level 1. Capex not published for agriculture, forestry, fishing and some finance groups |
| `national-accounts-industry-production-and-investment-year-ended-march-2025.zip` | 0.8 MB | `na-nov2025-capital-stocks.csv`: net capital stock (chain volume and nominal), GFCF and consumption of fixed capital by 56 detailed industry groups (`SNEA.SG07RAC05K90<NZSIOC>` etc.), and by 16 high-level industries × asset type (plant, machinery and equipment; intangibles). `na-nov2025-gdp-breakdown.csv`: GDP, compensation of employees and operating surplus by detailed industry group. YE March 1972–2025 |
| `productivity-statistics-1978-2025.csv` | 2.8 MB | Industry-level capital services, labour input, hours, capital–labour ratio, output and multifactor productivity indexes (18 industries; hours for the 16 measured-sector industries), YE March 1978–2025 |

- National-accounts detailed industry codes are NZSIOC level-3 codes and match the AES codes. Test F maps MBIE's ANZSIC subdivisions to them in `analysis/test_f/build_panel.py` (`SUB2UNIT`).
- Agriculture (AA11–AA14) and food manufacturing (CC11–CC14) are merged, because MBIE publishes them as single subdivisions. Summing chain-volume capital stocks across these groups is an approximation.

## 11. Brain gain (Test G)

The user downloaded these by hand on 11 Dec 2026, because both sites block automated downloads:

| File | Source | Used for |
|---|---|---|
| `raw/educationcounts/Provider-based-enrolments-predominant-field-of-study.xlsx` | Education Counts, tertiary participation statistics | Sheet `FOS_ENR.2`: students by predominant narrow NZSCED field, by level and domestic/international, 2016–2025 |
| `raw/educationcounts/Provider-based-enrolments-field-of-study-at-course-level.xlsx` | Education Counts | Course-level field version (not used in the final models) |
| `raw/educationcounts/Participation-workplace-based-learning-2026.xlsx` | Education Counts, workplace-based learning | Sheet `ITP.15`: apprentices by broad, narrow and detailed field, 2016–2025 (ITP.19 new entrants and ITP.6/10 trainees are also available) |
| `raw/jsa_ivi/internet_vacancies_anzsco4_occupations_states_and_territories_-_october_2026.xlsx` | Jobs and Skills Australia, Internet Vacancy Index | Sheet `4 digit 3 month average`: online vacancies by ANZSCO 4-digit occupation × state, monthly from March 2006. `state == "AUST"` is the national series |

Gotchas:
- **FOS_ENR.2 headers:** row 2 = level (forward-fill; use `All levels`), row 3 = Domestic/International (forward-fill), row 4 = years. Broad-field totals are in column 1 and narrow-field names in column 2.
- **Rounding:** counts are rounded to 5, and a student is counted once per field.
- **IVI:** suppressed occupations have the code `.`. Code `0` is the all-occupations total.

## 12. Trans-Tasman loss (Test H; read online, nothing saved to raw/)

- **Work and Income, social security agreement with Australia (2017):**
  - *Retiring in Australia:* NZ pays a pro-rata NZ Super = months of NZ residence aged 20–65 / 540 × rate (85% cap), only if the person qualifies for the Australian Age Pension.
  - *Returning to NZ:* Australian residence counts towards NZ Super, and the Australian pro-rata pension is deducted.
- **Flows:** NZ-citizen departures to and arrivals from Australia come from the processed Stats NZ migration tables already in `processed/` (section 1). Test H also uses the 2014–17 PLT shares to Australia.

## 13. Electorates and voting (Test I)

**Stats NZ public map service** (ArcGIS REST, `services2.arcgis.com/vKb0s8tBIA3bdocZ`), queried as GeoJSON with outSR 2193 and maxAllowableOffset 50, downloaded 11 Dec 2026:

| File | Content |
|---|---|
| `raw/statsnz_boundaries/general_electorates_2014_nztm_gen50m.json` | 64 general electorates (2014 boundaries) |
| `raw/statsnz_boundaries/general_electorates_2020_nztm_gen50m.json` | 65 general electorates (2020 boundaries) |
| `raw/statsnz_boundaries/territorial_authority_2023_nztm_gen50m.json` | Territorial authorities, 2023 |
| `raw/statsnz_census_sa2/census_sa2_birthplace_part0.json`, `_part2000.json` | 2013/2018/2023 census birthplace by broad region for 2,311 SA2s (`VAR_1_86…` fields) |
| `raw/statsnz_census_sa2/sa2_2023_centroids_part0.json`, `_part2000.json` | SA2 2023 centroids |

`General_Electorates_2025` and `Territorial_Authority_2026` are also on the service, but weren't downloaded; they're needed for a 2026 extension.

**Electoral Commission** (electionresults.govt.nz). The user downloaded these by hand, because the site blocks automated downloads:

| File | Content |
|---|---|
| `raw/elections/votes_by_electorate_2014.csv`, `_2017.csv`, `_2020.csv`, `_2023.csv` | Party votes by electorate, including special votes |

Gotchas:
- **2014 header:** the 2014 CSV has a blank first header cell.
- **Electorate names:** these differ in spelling across files; `models.py` normalises them (ASCII, lowercase, "Mount" → "Mt", hyphens removed).
- **Missing centroids:** some SA2 features have no centroid and are skipped.
- **Encoding:** read the JSON as UTF-8.

## 14. Crime, firms, qualifications and trust (Tests J, K, M, N)

All four files were downloaded from figure.nz on 11 Dec 2026 into `raw/figurenz_jn/`:

| File | figure.nz table | Size | Used for |
|---|---|---|---|
| `business_births_deaths_TA_industry_2001_2025.csv` | EnyQ08QUJe57D9zc | 14.7 MB | Test K: geographic-unit births and deaths and employee counts by district × industry, YE Feb 2001–2025 (Stats NZ business demography) |
| `census_qualification_ethnic_TA_2013_2018_2023.csv` | a7oduMOmcjhHsctp | 12.9 MB | Test M: highest qualification by ethnic group × district, people 15+, censuses 2013/2018/2023 |
| `police_victimisations_area_2021_2025.csv` | 8trtnUi5pOvJ8x7Y | 1.7 MB | Test J: NZ Police victimisations by police area × offence × sex, calendar years 2021–2025 |
| `gss_wellbeing_2016.csv` | 8umFMuRs1KwzPnts | 1.2 MB | Test N: General Social Survey well-being measures 2016 (trust bands by region and migrant status, 95% CIs) |
| `gss_wellbeing_YEApr2024.csv` | F0D5bPnAWMVmKwRc | 7.6 MB | Test N: General Social Survey 2023 (fieldwork May 2023 – April 2024), trust in people and institutions by region and migrant status |

Gotchas:
- **Police data:** files list both top-level offence groups (Assault, Burglary, Theft, ...) and their sub-types, so summing every row double-counts. Use the seven top-level groups. Auckland's ten police areas plus "Auckland Motorways" are combined into one unit for Test J. Police area to district matching is by hand (`analysis/test_j/crime.py`).
- **Trust regions:** the 2016 survey uses 6 grouped regions and 2023 uses 12, so Test N compares 5 groups that exist in both. The trust question wording changed slightly between waves.
- **Qualification data:** the 2018 census qualification data were heavily imputed, so changes in "no qualification" between censuses are unreliable.
- **No 2014, 2018 or 2021 well-being tables** were found on figure.nz.
- **Longer crime series:** the full policedata.nz victimisation download (from 2014, by district) would lengthen Test J but has to be downloaded by hand from the Police site.

## 15. Schools and school leavers (Tests L, O)

The user downloaded these from Education Counts on 11 Dec 2026, because the site blocks automated downloads. They were moved from Downloads to `raw/educationcounts_schools/`:

| File | Page | Size | Used for |
|---|---|---|---|
| `1-Time-series-for-trend-analysis-1996-2026.xlsx` | [School rolls](https://www.educationcounts.govt.nz/statistics/school-rolls) | 95 KB | Test L: sheet `Territorial Authority - Board`, July roll by district (Auckland by local board), 1996–2026. Other sheets: age, ethnicity, student type (international fee-paying) |
| `All-Teachers-Headcount-2004-2025.xlsx` | [Teacher numbers](https://www.educationcounts.govt.nz/statistics/teacher-numbers) | 293 KB | Test L: sheet `Territorial Authority`, teacher headcount in state and state-integrated schools; Primary / Secondary / Total blocks (use Total), 2004–2025 |
| `Regular-Teachers-Headcount-2004-2025.xlsx` | Teacher numbers | 288 KB | Same layout, regular teachers only (not used) |
| `Time-series-School-leavers-UE-2025.xlsx` | [School leavers](https://www.educationcounts.govt.nz/statistics/school-leavers) | 53 KB | Test O: sheet `1. Ethnicity`, number and % of leavers with University Entrance by ethnic group (total response), 2015–2025. Also by district, region and Equity Index |

Gotchas:
- **Auckland:** Auckland is split into local boards, written "Auckland- X" in the roll file and "Auckland - X" in the teacher file. Sum them to Auckland to match Test A.
- **Coverage mismatch:** rolls cover all schools, but teacher counts cover only state and state-integrated schools.
- **Ethnicity counts:** school-leaver ethnicity is total response, so a student with several ethnicities is counted in each.

## 16. Housing and the ability to build (Test P)

Downloaded on 11 Dec 2026 with the user's permission, except the HUD file, which the user downloaded because data.govt.nz blocks automated downloads.

| File | Source | Size | Used for |
|---|---|---|---|
| `raw/tenancy_bonds_sa2/detailed_quarterly_2020_2026.csv` | [Tenancy Services rental bond data](https://www.tenancy.govt.nz/about-tenancy-services/data-and-statistics/rental-bond-data/), detailed quarterly tenancy, Q1 2020 to Q3 2026 | 12.8 MB | Small-area rents: bonds lodged, active and closed, and median, geometric-mean and quartile weekly rent by SA2 (2019) × dwelling type × bedrooms |
| `raw/tenancy_bonds_sa2/detailed_quarterly_1993_2019.zip` | Same page, Q1 1993 to Q4 2019 (one 54 MB CSV inside) | 13.9 MB | Same, earlier years |
| `raw/hud_urban_dev/all_dashboard_data_2026q3.zip` | [HUD Urban Development dashboard data](https://catalogue.data.govt.nz/dataset/urban-development) (CC BY 3.0 NZ); `TA.csv` and `Pop_consents.csv` inside | 0.6 MB | District real median sale price, real geometric-mean rent, mean land value / capital value; consents (12-month rolling) and new households (June years) |
| `raw/figurenz_crowding/household_bedrooms_TA_counts_extract.csv` | Extract of Figure.NZ table [6Uz0MWq4aLYiQpn6](https://figure.nz/table/6Uz0MWq4aLYiQpn6): Census household composition by number of usual residents × bedrooms × district, 2013/2018/2023 (Stats NZ) | 9.8 MB (full table 90 MB, not committed) | Crowding. The extract keeps Count rows whose composition names a number of usual residents and whose bedroom category starts with a digit |

Gotchas:
- **Bond file layout:** `Location Id` is the SA2 code. `-99` is the national total and `NULL` is unallocated. Both are dropped. Rents are `NULL` when too few bonds were lodged.
- **Two SA2 vintages:** the bond SA2s are 2019 vintage and the Test I exposure SA2s are 2023 vintage. Codes are joined directly, and SA2s that changed between vintages drop out (936 of about 2,300 remain after the bond-count filters).
- **HUD district names:** these use "Wanganui"; the scripts map it to "Whanganui". HUD also has aggregates (Greater Christchurch and others), which are dropped.
- **Missing Auckland in `Pop_consents.csv`:** the consents series has no usable pre-2010 Auckland values, so Auckland has no building-response measure.

## 17. Alternative instruments for GDP (Test Q)

Downloaded on 11 Dec 2026 with the user's permission.

| File | Source | Size | Used for |
|---|---|---|---|
| `raw/worldbank_wdi/wdi_SL.UEM.TOTL.ZS.json` | World Bank API v2, `country/all/indicator/SL.UEM.TOTL.ZS?format=json&date=1990:2025&per_page=20000` (CC BY 4.0) | 2.4 MB | Unemployment, modelled ILO estimate, by country |
| `raw/worldbank_wdi/wdi_NY.GDP.PCAP.KD.ZG.json` | Same API, `NY.GDP.PCAP.KD.ZG` | 2.2 MB | Real GDP per person growth, by country |
| `raw/oecd_qna/qna_real_gdp_usdppp_all.csv` | OECD SDMX API, `OECD.SDD.NAD,DSD_NAMAIN1@DF_QNA,1.1`, key `Q.Y..S1.S1.B1GQ._Z._Z._Z.USD_PPP.LR.LA.T0102`, from 2000Q1 | 3.2 MB | Real GDP, USD PPP, chain-linked, seasonally adjusted, ~57 economies and aggregates |
| `raw/oecd_qna/qna_population_all.csv` | OECD SDMX API, `DSD_NAMAIN1@DF_QNA_POP_EMPNC,1.1`, key `Q.N..S1.S1.POP._Z._Z._Z.PS._Z.N.T0110` | 2.4 MB | Quarterly population (not seasonally adjusted; smoothed in the script) |
| `raw/oecd_qna/qna_hours_all.csv` | Same dataflow, key `Q.Y..S1.S1.EMP._Z._T._Z.PS._Z.N.T0110` | 1.6 MB | Employment in persons (mostly European coverage). Downloaded but not used; the filename is a misnomer |

Gotchas:
- **Country names:** NZ arrivals use names such as "China, People's Republic of" and "Korea, Republic of". `push_iv.py` maps them to World Bank names (`NAME_FIX`).
- **OECD rate limit:** the API allows about 60 downloads an hour.

## 18. Instruments from the literature (Test R)

Downloaded on 11 Dec 2026 with the user's permission.

| File | Source | Size | Used for |
|---|---|---|---|
| `raw/oecd_imd/oecd_imd_inflows_by_citizenship_B11.csv` | OECD SDMX API, `OECD.ELS.IMD,DSD_MIG@DF_MIG,1.0`, key `..A.B11._T._Z._Z.PS`, from 1995, `format=csv` (CC BY 4.0) | 10.7 MB | Inflows of foreign population by nationality into every OECD country, annual 1995–2024 |
| `raw/oecd_imd/oecd_area_codes.csv` | Extracted from the same dataflow's structure (`?references=all`, codelist `CL_AREA`) | 12 KB | OECD area codes and English names, for matching NZ country names |

Gotchas:
- **Key length:** the dataflow has 8 dimensions (REF_AREA, CITIZENSHIP, FREQ, MEASURE, SEX, BIRTH_PLACE, EDUCATION_LEV, UNIT_MEASURE); shorter keys are rejected.
- **Aggregates in CITIZENSHIP:** `W` (total), `W_X`, `EU15`, `EEA`, `A4`, `STLS` must be dropped before summing by nationality.
- **Coverage is uneven:** only 14 destinations have full nationality detail for 2000–24. The UK's detail starts in 2012 and Spain's stops after 2019.
- **Nationality vs country of last residence:** OECD flows are by nationality; NZ arrivals are by country of last residence. `leaveout_push.py` maps NZ names to OECD codes (`NAME_TO_ISO` plus the codelist).
- **Quarterly NZ net migration starts in 2001,** so the 2001 Australian rule change can only be studied in the annual panel.

## 19. Students, trade, prices and business closures (Tests S–V)

Downloaded on 22 Dec 2026.

| File | Source | Size | Used for |
|---|---|---|---|
| `raw/statsnz_business/business-price-indexes-september-2026-quarter.zip` | Stats NZ [CSV downloads page](https://www.stats.govt.nz/large-datasets/csv-files-for-download/) | 0.6 MB | Test U: producer output and input prices by industry group |
| `raw/statsnz_business/business-financial-data-september-2026-quarter.zip` | Same page | 0.1 MB | Test U: sales and operating profit by industry group (unadjusted) |
| `raw/un_comtrade/nz_{X,M}_{year}.json`, `partnerAreas.json` | [UN Comtrade](https://comtradeplus.un.org/) public preview service, reporter 554 (New Zealand), all goods, annual. **Not committed**; run `analysis/test_t/fetch_trade.py` | about 8 MB | Test T: goods exports (X) and imports (M) by partner country, 2007–2024. Source: UN Comtrade |
| `raw/wdi_gdppc.zip` | World Bank API, `NY.GDP.MKTP.KD` (CC BY 4.0) | 0.1 MB | Test T: partner countries' real GDP |

Already on disk and reused: Education Counts enrolments by field of study (Test S), census birthplace counts (Test T), Test B's industry and region panels (Tests U, V), and business births and deaths by district (Test V).

Gotchas:
- **UN Comtrade terms:** re-dissemination needs permission, with an [exemption for small free extracts](https://uncomtrade.org/docs/re-dissemination-of-data/) that does not clearly cover a public repository, so the raw files are left out.
- **`wdi_gdppc.zip` is misnamed:** it holds total real GDP, not GDP per person. Test T therefore controls for partners' total GDP growth, although `TEST_PLAN_STU.md` says GDP per person.
- **Comtrade returns at most 500 rows per call;** the script stops if a file reaches that limit.
- **Business financial data names industries in words,** so `test_u/models.py` maps them to Test B's groups by order.

## 20. The April 2024 visa tightening (Test W)

| File | Source | Size | Used for |
|---|---|---|---|
| `raw/mbie_jobs_online/jobs-online-detailed-occupational-data-september-2026-quarter.csv` | [MBIE Jobs Online](https://www.mbie.govt.nz/business-and-employment/employment-and-skills/labour-market-reports-data-and-analysis/jobs-online), downloaded by hand on 23 Dec 2026 (the site blocks scripts) | 0.6 MB | Yearly % change in online job ads, 250 occupations (4-digit ANZSCO), quarterly from Dec 2011 |

Already on disk and reused: work-visa approvals by sector (W3), the INZ AEWV report, wage and employment series by occupation, and MBIE's Migrant Employment Data.

Gotchas:
- **Jobs Online gives changes, not levels,** so occupations cannot be weighted by number of ads.
- **W3's sector labels change** from ANZSCO groups to INZ sectors when AEWV starts in July 2022.
