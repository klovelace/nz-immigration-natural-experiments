# Does adding people make New Zealand better off? A study proposal

> **Results:** Tests A–F are done. The combined verdict is in [`SYNTHESIS.md`](SYNTHESIS.md).

*Drafted 9 Dec 2026. This replaces the departures-focused direction in `FINDINGS.md`.*

## The claim, made testable

The working hypothesis is that **adding people to the economy is a net benefit, and it is rare for an immigrant to take out more than they put in.**

As stated, that's hard to test, because "net benefit" can mean several things. Total GDP rises almost automatically when the population does, so that test proves nothing. The questions that matter are about who gains, who pays, and when. The claim is split below into five hypotheses. Each one says what result would count against it.

| # | Hypothesis | Counts against it |
|---|---|---|
| H1 Growth | More immigration raises GDP **per person** and doesn't lower labour productivity. | Per-person GDP or productivity falls, or stays flat, when inflows rise. |
| H2 Jobs and wages | Immigrants don't lower the wages or employment of NZ-born workers; temporary workers mostly fill gaps rather than displace locals. | Wages in migrant-heavy industries rise when the border shuts and fall when it reopens, relative to other industries. |
| H3 Housing | Immigration raises **rents** in the short run because building lags. The effect fades as building consents respond. | Rents rise and keep rising with no supply response. Or, against the "short-run cost" part: no rent effect at all. |
| H4 Fiscal | Most migrants pay more in tax over their lifetime than they cost. Net costs are confined to people who arrive late in life. | A large share of arrivals by age and visa type have a negative lifetime balance. |
| H5 "Hard to be a drain" | Even low-skilled migrants chosen by lottery earn enough to be net contributors. | Lottery winners' earnings in NZ sit below the fiscal break-even point. |

**What the research already says (it mostly supports the claim, with two warnings):**
- **Wages:** Immigration hasn't hurt the average NZ-born worker. Maré & Stillman (2009) found small offsetting effects by skill level. The 2022 Productivity Commission said immigration is "neither the solution to, nor the cause of" NZ's productivity problem. McLeod & Maré (2013) found temporary migrants didn't reduce hiring of beneficiaries. An OECD review (Carey, 2019) found small negative effects on hiring of beneficiaries outside the main cities.
- **Housing is the real fight.**
  - Coleman & Landon-Lane (2007): net migration equal to 1% of the population goes with about 10% higher house prices nationally.
  - Hyslop, Le, Maré & Stillman (2019): within NZ, areas with more new immigrants did **not** see faster price growth, and building responded strongly (supply elasticity about 0.9).
  - van Keulen, Clark & Menclova (2026): each percentage point of immigrant share raised local rents by 0.91%, but the result depends on including the 2018 census.

  The national link is strong and the local link is weak. That gap is the open question.
- **Fiscal:** Studies by the business research firm BERL for MBIE (2013) put migrants' net contribution to central government at **+$2.9bn**, against about +$0.5bn for the NZ-born. A Treasury note (AN 26/02, 2026) found foreign-born people were 32% of the population but paid 38% of personal income tax in 2024. That note covers tax only, not spending.

  Overseas studies show the answer turns on **age at arrival** and how much of the cost of shared public goods (defence, debt) is assigned to each immigrant. In Sweden, a young working-age arrival is worth about +US$23.5k to the public purse, while the *average* arrival costs about −US$20.5k (Storesletten, 2003). So "very hard to be a drain" is probably true for working-age migrants and false for older parents. The study should measure where the line falls.

## Why New Zealand works as a test case

- **Every arrival and departure is counted at the border.** There is no land border and very little undocumented migration, so population shocks are measured unusually well.
- **The border was shut and then reopened.** Non-NZ arrivals almost stopped from March 2020 to July 2022, then hit a record in 2023. Few countries had a migration shock that sharp, both ways, so recently.
- **Australia moves NZ's population for reasons unrelated to NZ.** Our first-pass analysis showed departures closely follow the Australia–NZ unemployment gap (r = −0.79). Australian unemployment *on its own* moves NZ's population without being caused by NZ's housing or wages. That makes it a usable instrument: a variable that shifts the cause without being driven by the outcome.
- **Policy changes on fixed dates:**
  - 2018 foreign-buyer ban, which separates resident immigrants from overseas investors in house prices.
  - 2016–2022 Parent Category closure.
  - 2022 Accredited Employer Work Visa (AEWV) start.
  - April 2024 AEWV tightening.
  - From July 2024, NZ Super residency requirement rising from 10 to 20 years.
- **Lotteries:** the Pacific Access Category and Samoan Quota ballots pick residents at random from applicants.

## Proposed tests, in priority order

### Test A: Rents and the 2020–24 border shock (H3) — **done, see `test_a/TEST_A_RESULTS.md`**
- **Design:** a panel of the 67 territorial authorities (councils), monthly 2014–2026, with three tools:
  1. **Event study:** compare TAs with high and low reliance on migrants before 2020, across the shutdown and then the surge.
  2. **Shift-share instrument:** each TA's 2018-census share of migrants from each origin country × national arrivals from that origin. This predicts where new migrants go from where earlier ones settled.
  3. **Comparison group:** returning NZ citizens. They add the same housing demand without being "immigrants".
- **Outcomes:** mean and lower-quartile new-bond rents; building consents 0–8 quarters later.
- **Data:**
  - Rental bonds by TA, monthly since 1993 (MBIE/Tenancy Services, free).
  - Migration by TA and citizenship, years ending February 2014–2024 (Stats NZ).
  - Census birthplace by TA (Aotearoa Data Explorer API, no key).
  - Building consents by region (Stats NZ).
- **What it adds:** it reconciles the strong national link with the weak local one, using a sharper shock than any census-to-census comparison.

### Test B: Jobs and wages when the border shut and reopened (H2) — **done, see `test_b/TEST_B_RESULTS.md`**
- **Design:** compare industries by how much they relied on temporary migrants before COVID, against how wages and NZ-born employment changed in 2020–22 (shut) and 2023–24 (reopened). If migrants were replacing locals, high-reliance industries should see wages rise in the shutdown and fall back after reopening.
- **Data:**
  - Earnings and filled jobs by industry (Stats NZ Quarterly Employment Survey and Employment Indicators).
  - Work-visa approvals by occupation and industry (MBIE work-visa data and the AEWV report, already downloaded).
- **Main risk:** COVID hit tourism-heavy industries directly. The fix is to control for each industry's demand shock, using domestic spending or Australian results for the same industry.

### Test C: Lifetime fiscal balance by age at arrival and visa type (H4) — **done, see `test_c/TEST_C_RESULTS.md`**
- **Design:** for each visa group and age at arrival, add up expected lifetime tax minus spending (health, education, NZ Super, benefits), discounted to today. Build it from:
  - Treasury's published tax and spending profiles by age (Long-term Fiscal Statement);
  - migrant earnings relative to the NZ-born;
  - years until pension eligibility (10 years before 2024, rising to 20).

  The output is a map of **where the balance turns negative.**
- **Natural-experiment angle:**
  - What the Parent Category closure (2016–22) and the NZ Super residency change did to the fiscal balance of each year's arrivals.
  - Checking the model against the Treasury tax finding (38% of tax from 32% of the population).
- **Data:**
  - Residence approvals by stream, age and gender (MBIE, already downloaded).
  - Treasury age profiles.
  - BERL studies for cross-checking.

  No IDI (Stats NZ's restricted research database) access is needed for a first version.
- **This is the most direct test of "very hard to be a drain".** It shows how large the drain cases are, rather than whether they exist.

### Test D: Per-person growth, using Australia as an instrument (H1) — **done, see `test_d/TEST_D_RESULTS.md`**
- **Design:** quarterly 1990–2026. Use Australian unemployment, interacted with the trans-Tasman travel rules, as an instrument for NZ population growth. Then estimate the effect on NZ GDP per person, labour productivity and investment.
- **Support:** a comparison with OECD countries that stayed open around the 2020–22 closure, using synthetic control (a weighted blend of other countries built to match NZ's pre-2020 path).
- **Data:** the quarterly panel already built (`panel_quarterly.csv`), plus OECD quarterly national accounts.
- **Caveat:** about 35 years of data contains only a few independent cycles. Treat the result as supporting evidence, not proof.

### Test E: The Pacific ballot (H5, optional) — **done, see `test_e/TEST_E_RESULTS.md`**
- **Design:** published lottery estimates already exist: Tongan ballot winners had about 263% higher income in their first year (McKenzie, Gibson & Stillman). We would add the step those studies skip: whether winners' NZ earnings, given their household size, clear the fiscal break-even from Test C.
- **Data:** the Pacific Island–New Zealand Migration Survey (World Bank microdata catalogue). It may require registration, so it isn't on the critical path.

### Test F: Does migrant labour slow automation and capital investment? (H6, added 11 Dec 2026) — **done, see `test_f/TEST_F_RESULTS.md`**
- **Why:** Test D found that migration raises GDP per person but *lowers output per hour*. One explanation is that easy access to migrant workers lets firms use more labour instead of investing in machinery. If so, the productivity cost is a choice firms make, and it should reverse when migrants are taken away.
- **H6:** industries that lose access to migrant workers substitute capital for labour: investment and capital per worker rise, and output per hour rises.
- **Counts against it:** industries that lost most migrants in the 2020–22 closure show no faster growth in capital per worker or output per hour than other industries, or the gap does not reverse after reopening.
- **Evidence elsewhere:** when the US ended the Bracero farm-labour programme in 1964, farms mechanised and native wages didn't rise (Clemens, Lewis & Postel 2018, *AER*). US areas with more low-skilled immigration adopted less manufacturing automation (Lewis 2011, *QJE*).
- **Design:** the same shock as Test B. Exposure is each industry's 2019 share of employees on visa types that drained during the closure (flow share), or on any temporary visa (temp share). Compare industries over 2013–2025 in an event study, with 2019 as the base year and industry and year fixed effects. Then estimate 2019→2022 (closure) and 2022→2025 (reopening) long differences, scaled per migrant job lost or gained, using Test B's employment data.
- **Outcomes:**
  - fixed tangible assets per employee;
  - investment, measured as the change in fixed assets plus depreciation;
  - depreciation per employee;
  - the labour share of income;
  - output per employee and per hour;
  - capital services per hour and multifactor productivity at industry-division level.
- **Data:**
  - Stats NZ Annual Enterprise Survey 2013–2025 (about 100 industries);
  - National accounts industry production and investment (gross fixed capital formation by industry and asset type, to YE March 2025);
  - Productivity statistics 1978–2025 (capital services, labour input and multifactor productivity by industry);
  - employment by industry and visa type from MBIE's migrant-employment data, already downloaded for Test B.
- **Main threats:**
  - COVID hit the same industries through demand (tourism, hospitality) as well as through labour supply. Test B's controls for output and tourism exposure carry over.
  - Annual data and roughly 25–100 industries give limited power.
  - Book values of fixed assets in the AES are nominal, not real.

### Test G: Brain gain from Australian demand (H7, added 11 Dec 2026) — **done, see `test_g/TEST_G_RESULTS.md`**
- **Why:** if the chance to work in Australia encourages more New Zealanders to train, emigration partly replaces itself, as US demand did for Philippine nurses.
- **H7:** NZ domestic enrolments in a field rise after Australian vacancies rise in the matching occupations.
- **Counts against it:** an elasticity near zero, or a placebo (next year's vacancies) as large as the actual effect.
- **Design:** a panel of 46 narrow fields over 2016–2025, matched to Australian occupations with a hand-built crosswalk from field to ANZSCO 4-digit codes. Log enrolments are regressed on log Australian vacancies averaged over the year before, with field and year fixed effects, clustered by field. Robustness: field trends, weighting, same-year vacancies, the placebo, and trade versus other fields.
- **Data:**
  - Education Counts provider-based enrolments by predominant field (FOS_ENR.2) and apprentices by field (ITP.15);
  - Jobs and Skills Australia Internet Vacancy Index, ANZSCO 4-digit.

### Test H: The trans-Tasman fiscal loss (H8, added 11 Dec 2026) — **done, see `test_h/TEST_H_RESULTS.md`**
- **Why:** New Zealanders who move to Australia are the mirror image of the immigrants in Test C. NZ pays for their childhood, and Australia gets their working years.
- **H8:** each young leaver is a large net loss to the Crown, and one year of immigration more than replaces the loss from one year of leavers.
- **Design:**
  - Use the Test C model with the NZ-born profile: the value of staying minus the value of leaving, by age at departure.
  - Assume a third of leavers return, at a higher rate in the first five years.
  - Apply the 2017 NZ–Australia Social Security Agreement: pro-rata NZ Super for those who retire in Australia, and an offset for the Australian Age Pension for those who come back.
  - Scale by flows of NZ citizens to and from Australia.
- **Data:**
  - Stats NZ international migration by citizenship and country;
  - Work and Income's pages on the social security agreement;
  - the Test C model inputs.

### Test I: Local political backlash (H9, added 11 Dec 2026) — **done, see `test_i/TEST_I_RESULTS.md`**
- **Why:** even if immigration pays, a political backlash could limit it. European studies (Dustmann et al. 2019 for Denmark; Halla et al. 2017 for Austria) find that areas receiving more immigrants vote more for anti-immigration parties.
- **H9:** NZ First's vote rises more in electorates that receive more migrants.
- **Design:**
  - Use general electorates on fixed boundaries: 2014→2017 on the 2014 boundaries and 2020→2023 on the 2020 boundaries.
  - Measure exposure as predicted non-NZ arrivals per 100 residents. Each small area's 2013 share of residents born in each world region is multiplied by national arrivals from that region, and small areas are assigned to electorates by their centroids.
  - Controls: Auckland, the starting vote share, NZ-born population growth, and the 2013 overseas-born share.
- **Data:**
  - Electoral Commission party votes by electorate, 2014–2023;
  - Stats NZ census birthplace by small area (SA2), with SA2 centroids and electorate boundaries;
  - national arrivals by region of last residence.
- **Not done yet:** the 2023→2026 change, which needs the 2026 results by voting place and the 2025 boundaries.

### Tests J–O: the remaining receiving-country hypotheses (added 11 Dec 2026)
All of these reuse Test A's district measure of predicted migrant arrivals, with the border closure and the 2023–24 surge as shocks.
- **Test J: crime (H10)** — **done, see `test_j/TEST_J_RESULTS.md`.**
  - Data: police victimisations by police area, 2021–25, matched to districts.
  - Design: a long difference over the surge, a placebo before it, and an area and year fixed-effects panel.
  - Counts against the hypothesis: victimisations rise more than population where migrants arrive.
- **Test K: firms (H11)** — **done, see `test_k/TEST_K_RESULTS.md`.**
  - Data: new business locations by district and industry, 2010–25.
  - Design: two-stage least squares (arrivals instrumented with predicted arrivals), with district and year fixed effects.
  - Benchmark: +1% new businesses per arrival per 100 residents. The innovation half (patents, R&D) needs the IDI.
- **Test L: public services (H14)** — **done, see `test_l/TEST_L_RESULTS.md`.**
  - Data: school rolls and teacher headcount by district, 2010–25.
  - Design: district and year fixed effects, recorded arrivals instrumented with predicted arrivals, and the 2022–25 surge in thirds.
  - Hospital waiting times by district have no public history before 2023, so they aren't tested.
- **Test M: locals move up (H12)** — **done (inconclusive), see `test_m/TEST_M_RESULTS.md`.**
  - Data: census qualifications by ethnic group and district, 2013/18/23, as a stand-in for occupation by birthplace.
- **Test N: trust (H13)** — **done, see `test_n/TEST_N_RESULTS.md`.**
  - Data: General Social Survey trust by region and migrant status, 2016 and 2023.
- **Test O: children of migrants (H15)** — **done, see `test_o/TEST_O_RESULTS.md`.**
  - Data: University Entrance rates of school leavers by ethnicity, 2015–25.
  - Design: price the gap with the Test C lifetime model, assuming a 30–70% earnings premium for leaving school with UE.
  - Partial only, because ethnicity doesn't identify the second generation.

### Tests P–Q: follow-ups proposed by the external review (added 11 Dec 2026)
Both were added after the review, after the main results were known, so they are exploratory.
- **Test P: housing demand vs the ability to build (H16)** — **done (inconclusive), see `test_p/TEST_P_RESULTS.md`.**
  - Data: rental bonds by small area (SA2), 1993–2026; HUD district house prices, rents, land-value shares and consents; census crowding 2013/18/23.
  - Design: small-area and district changes over three-year windows on predicted arrivals, with area and district × window fixed effects, interacted with pre-2014 supply constraints (land share of value, past consents per new household).
  - Would support a supply bottleneck: larger rent and price responses where land is scarce or building lagged.
- **Test Q: alternative instruments for GDP (H1b)** — **done (not confirmed), see `test_q/TEST_Q_RESULTS.md`.**
  - Data: World Bank unemployment and growth by country; OECD quarterly GDP and population; NZ arrivals by country of last residence.
  - Design: (a) an origin-country push instrument in Test D's local-projection IV, excluding Australia; (b) a synthetic control for NZ around the 2020–22 border closure.
  - Would confirm Test D: a valid, strong push instrument giving a similar GDP-per-person effect, and NZ GDP per person falling behind its synthetic when migration stopped.
  - Needs IDI or policy-level data (not done): visa-rule changes by subcategory.

### Test R: instruments from the literature review (added 11 Dec 2026)
Exploratory. Chosen from `LITERATURE_INSTRUMENTS.md` after Test Q.
- **Test R (H1c)** — **done (neither usable), see `test_r/TEST_R_RESULTS.md`.**
  - Data: OECD International Migration Database (inflows by nationality to 14 OECD destinations, 2000–24); Test D's annual panel; figure.nz NZ-citizen flows with Australia.
  - Design: (a) a leave-out emigration push, raw and net of the destinations' common intake, in Test Q's local-projection IV; (b) signed windows after Australia's 2001, 2016 and 2023 rule changes for NZ citizens, in Test D's annual IV.
  - Would confirm Test D: a strong, correctly signed instrument giving a similar GDP-per-person effect, and passing the overidentification test alongside Australian unemployment.

**Data not yet checked:**
- I haven't confirmed that the economy files already downloaded contain the industry and regional breakdowns. A scan of the large Stats NZ files timed out.
- Rental bond data by TA and regional house prices still need to be downloaded. Free house prices by TA are limited; options are the QV house price index or REINZ medians.

## Suggested order

1. **Test A (rents).** All the data is public, the topic is the most contested, and the shock is cleanest.
2. **Test C (fiscal map).** It tests the core of the hypothesis directly, and the inputs are already downloaded or published.
3. **Test B (wages).** It reuses the border event study.
4. **Test D (growth).** It reuses the quarterly panel.
5. **Test E (Pacific ballot)** if the microdata is accessible.

## Honest expectations

- The research suggests H1, H2 and H4 (for working-age migrants) will probably hold.
- H3 will probably show a **real short-run rent cost** that falls mostly on renters. The overall gain can be positive while specific groups pay.
- The best defence of the hypothesis is therefore not "there are no costs". It is that the gains are large, the costs are temporary and fall in identifiable places, and those costs come from slow building more than from immigration itself. Test A's building-consents results decide that last part.

## Key sources

- Hyslop, Le, Maré & Stillman (2019), *Housing markets and migration – Evidence from NZ*, Motu WP 19-14. https://doi.org/10.29310/wp.2019.14
- van Keulen, Clark & Menclova (2026), *Estimating the effect of immigration on rental costs in NZ*, NZ Economic Papers. https://doi.org/10.1080/00779954.2026.2672961
- Coleman & Landon-Lane (2007), *Housing markets and migration in NZ, 1962–2006*.
- Stillman & Maré (2008), *Housing markets and migration: evidence from NZ*, Motu WP 08-06.
- Maré & Stillman (2009), *The impact of immigration on the labour market outcomes of New Zealanders*, Motu WP 09-11.
- McLeod & Maré (2013), *The rise of temporary migration in NZ and its impact on the labour market*.
- Carey (2019), *Improving well-being in NZ through migration*, OECD ECO WP. https://doi.org/10.1787/f80dd3e3-en
- NZ Productivity Commission (2022), *Immigration – fit for the future*. https://www.treasury.govt.nz/publications/final-report-immigration-fit-future
- Treasury Analytical Note AN 26/02 (2026). https://www.treasury.govt.nz/publications/an/an-26-02
- MBIE/BERL, *Fiscal impacts of immigration in 2013*. https://mbie.govt.nz/dmsdocument/4246-fiscal-impacts-of-immigration-in-2013-pdf
- Hodgson & Poot (2011), *NZ research on the economic impacts of immigration 2005–2010: synthesis*.
- Storesletten (2003), *Fiscal implications of immigration – a net present value calculation*, Scand. J. Econ. https://doi.org/10.1111/1467-9442.t01-2-00009
- Orrenius (2017), *New findings on the fiscal impact of immigration in the US*, Dallas Fed WP 1704.
- Peri (2012), *The effect of immigration on productivity: evidence from US states*, REStat. https://doi.org/10.1162/rest_a_00137
- Clemens & Hunt (2019), *The labor market effects of refugee waves*, ILR Review.
- McKenzie, Gibson & Stillman (2010), *How important is selection? Experimental vs non-experimental measures of the income gains from migration*, JEEA.
- Data sources:
  - Rental bond data: https://www.tenancy.govt.nz/about-tenancy-services/data-and-statistics/rental-bond-data/
  - Migration by TA (figure.nz): https://figure.nz/table/eNMZ44VlvPa0X6zD
