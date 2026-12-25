# Immigration in New Zealand: what Tests A–V found (revised 22 Dec 2026)

**The hypothesis tested:** adding people to the economy is a net benefit, and it is very hard for an immigrant to become an economic "drain".

## Bottom line

**The evidence is mixed.** It supports further study more strongly than it supports a general claim that immigration raises New Zealanders' welfare.

What the study finds:
- **Little consistent evidence of large local displacement:**
  - Locals did not fill the jobs migrants left when the border closed (Test B).
  - Teacher numbers kept pace with school rolls where migrants arrived (Test L).
  - Domestic students did not fill the places international students left when the border closed (Test S).
- **Positive lifetime fiscal balances for most residence streams,** under the fiscal model's central assumptions.

Why the conclusion has to stay qualified:
- **The effect on GDP per person is not securely identified.** Test D's quarterly estimate is positive and survives every sample, lag and control variant tried. But its instrument, Australian unemployment, could also reach NZ through trade, tourism, investment and confidence, and controls cannot rule those channels out.
  - The same design finds output per hour falls and residential investment rises sharply.
  - That is a mixed outcome, not a clean gain.
  - Two alternative designs (Test Q) don't settle it. An origin-country "push" instrument either repeats Test D's pattern while riding the same global cycle, or is weak. The 2020–22 border closure, compared with other OECD economies, is too noisy and too confounded by COVID policy to confirm or reject the effect.
  - The two candidates a literature review ranked next (Test R) fail too. A leave-out emigration push tracks the rich world's overall intake cycle, not origin push. Three Australian rule changes for NZ citizens are too few and pull in different directions.
- **Lost customers may explain part of the jobs result (Test B).** The border closure removed customers as well as workers. Sales fell most in the industries that lost the most migrants, and prices did not clearly rise (Test U). The price test was too imprecise to tell the two explanations apart.
- **The fiscal results are model outputs, not measurements.** They depend on:
  - earnings gaps by visa borrowed from Australian data;
  - spreading shared public spending evenly per person;
  - assumptions about mortality, emigration, discounting and pension rules.

  A positive fiscal balance is also not the same as a person's net value to New Zealand.
- **Several local tests are underpowered or measure indirect outcomes:**
  - recorded victimisations, not offending;
  - NZ First vote share, not attitudes;
  - pupils per teacher, not school quality;
  - business locations, not innovation.

  Their nulls are "no effect detected", and some intervals still allow meaningful effects.

**On "very hard to be a drain":**
- **Who comes out negative:** under the model, three streams have negative average lifetime fiscal balances: Parent, refugee, and Pacific ballot families. Together they are about 8% of approvals.
- **The cost comes from age, earnings and family size,** not from being a migrant. An NZ-born person with the same age, earnings and family comes out the same or worse in the same accounting.
- **The hypothesis therefore fails as a general rule.** It holds for the working-age skilled stream under the central assumptions.

---

## 1. Scorecard

**How to read the scorecard:**
- **Design:**
  - **IV** = instrumental variables with a reported first stage.
  - **RF** = reduced form: outcome regressed directly on predicted arrivals, so the result is an *association with predicted arrivals*, not a causal effect.
  - **Model** = lifetime fiscal accounting.
  - **Desc.** = descriptive comparison.
- **Status:**
  - **Planned** = A–E, set out in `STUDY_PROPOSAL.md` before estimation. They were not formally pre-registered.
  - **Exploratory** = F–V, added during the study. P and Q follow the external review's proposals; R follows a literature review of instruments. S–V follow a second literature review and have their own plan, `TEST_PLAN_STU.md`, written before their estimates.
- **Smallest effect ruled out:** what the upper or lower end of the 95% interval excludes.

| | Hypothesis | Test, design, status | Finding | Estimate (95% CI) | Smallest effect ruled out |
|---|---|---|---|---|---|
| H1 | Migration raises GDP per person without lowering productivity | D · IV (Australian unemployment) · Planned | **Unresolved.** Positive short-run GDP per person, conditional on an exclusion restriction that can't be verified; output per hour falls | GDP per person, 8 quarters: +1.7 [AR 0.9, 3.4]; 11 variants +1.2 to +2.8. Output per hour −1.6 [−2.6, −1.1] | Short-run dilution (≤0), *if* the instrument is valid |
| H2 | Migrants don't displace locals' jobs | B · border shock, industry × visa admin data · Planned | Closure: locals did not fill the jobs lost. Reopening: no displacement detected | Closure +0.15 [−0.33, +0.54] local jobs per migrant job (full replacement = −1). Reopening, same industry across regions: −0.07 [−0.33, +0.44] | Locals filling more than about a third of lost jobs; displacement above 0.33 per migrant job |
| H2b | …or lower wages | B · Planned | Small wage rise when migrants left; faded by 2024 | +0.28% [0.12, 0.51] per 1% of workforce lost | — |
| H3 | Rents rise where migrants settle | A · RF and IV (shift-share) · Planned | No reliable *local* rent effect detected; national effect not identified by this design | IV +0.5% (SE 0.8) per arrival per 100 | Local effect above about +2% per arrival per 100 |
| H4 | Most migrants are lifetime net fiscal contributors | C · Model · Planned | Positive under every scenario tried, but model-dependent | Average approval +$78k (+$81k before the Test E correction); scenarios +$51k to +$131k | Not a statistical estimate |
| H5 | Lottery-chosen low-skilled migrants pay their way | E · random ballot + Model · Planned | Not under the model: surveyed Tongan ballot households are net fiscal costs | 130 of 133 surveyed households negative; earnings 45% of break-even | — |
| H6 | Migrant labour slows automation | F · border shock · Exploratory | No evidence of capital substitution over 2–5 years | Capital stock −0.3% [−1.1, +0.5] per 1% of workforce lost | Capital deepening above 1.1% per 1% lost |
| H7 | Australian demand raises NZ training | G · panel of 46 fields · Exploratory | No response detected | +0.14 [−0.03, +0.30] elasticity | Elasticities above 0.30 |
| H8 | Emigration to Australia is a fiscal loss immigration refills | H · Model · Exploratory | Under the model, yes | −$149k per 25-year-old leaver; −$3.3bn a year vs +$4.4bn from a year of approvals | Not a statistical estimate |
| H9 | Arrivals raise the local anti-immigration vote | I · RF · Exploratory | No clear local NZ First vote response detected. Exposure fails census validation for 2020–23 | +0.07 points per arrival per 100 (about −0.2 to +0.3), holding 2013 migrant share fixed | NZ First gains above about 0.3 points per arrival per 100 |
| H10 | Immigration raises crime | J · RF, 28 area units · Exploratory | No relative increase in recorded victimisations detected during the 2023–25 surge | −0.5% per arrival per 100; HC3 CI [−2.7, +1.8]; permutation p = 0.66 | Increases above about 1.8% per arrival per 100. Can't rule out growth in line with population (+1%) |
| H11 | Migrants start firms | K · IV · Exploratory | No effect detected beyond population scaling; innovation not testable | +0.45% [−1.5, +2.4] new business locations per arrival per 100 | Only effects above +2.4% or below −1.5% |
| H12 | Locals move up when migrants arrive | M · RF, census · Exploratory | Inconclusive | European degree share +0.15 points per arrival per 100 with predicted, +0.02 (SE 0.02) with actual arrivals; "no qualification" also rises | — |
| H13 | Diversity lowers trust | N · Desc., 5 region groups · Exploratory | No penalty detected; no power to detect one | Slope +0.17 points per arrival per 100; exact permutation p = 0.53 | Nothing at conventional levels |
| H14 | Migrants strain public services | L · RF and IV · Exploratory | No lasting rise in pupils per teacher; brief lag | RF −0.1% [−0.6, +0.3]; IV +0.5% (SE 0.2) | Lasting rises above 0.3% per arrival per 100 |
| H16 | Housing costs rise most where supply is constrained | P · RF, ~900 small areas and 67 districts · Exploratory | Inconclusive: cross-area comparisons have the wrong sign; within-area estimates are positive but Auckland-driven and fail a lead placebo; constraint interactions inconsistent | Same small area over time +1.4% [0.9, 1.9] rent per arrival per 100 (excl. Auckland +0.2 [−2.3, 2.6]); district crowding +0.23 points [0.07, 0.38] | — |
| H1b | GDP effect survives other sources of variation | Q · IV (origin-country push) + synthetic control (border closure) · Exploratory | Not confirmed or overturned. Push instrument weak or tied to the same global cycle; the two instruments are mutually inconsistent; border closure too noisy | Push (origin unemployment, lag 8): GDP per person +1.8 [AR 0.9, 9.1], F 6. Border closure: population −2.9% vs synthetic, GDP per person +2.4% (placebo range −7.2 to +6.5) | Nothing beyond about ±5% per person from the closure |
| H1c | GDP effect survives instruments from the literature | R · IV (leave-out emigration push; Australian rule changes for NZ citizens) · Exploratory | Neither usable. The push moves with the rich world's intake cycle and has the wrong sign once that is removed; the three policy changes are weak pooled and mutually inconsistent separately | Relative push: first stage −4 to −7, F 2–5. Policy windows: F 0.2 pooled; separately F 13, empty AR sets | — |
| H15 | Migrants' children are strong contributors | O · Desc. + Model · Exploratory | Partial: higher school attainment for Asian and MELAA leavers, lower for Pacific | UE 65% Asian, 24% Pacific, 41% all; priced at +$35k / −$25k vs average child *if* a 30–70% earnings premium is assumed | Not a statistical estimate |
| H17 | International students take domestic students' places | S · border shock, 318 field × level groups · Exploratory | Closure: no displacement detected; full displacement rejected. Reopening: inconclusive | Closure +0.10 [AR −0.26, +0.49] domestic students per international student (full displacement = −1). Reopening +0.54 [−0.04, +1.51] | Closure: domestic students filling more than about a quarter of lost places |
| H18 | Losing migrant workers raises prices (a check on H2) | U · border shock, 26 industries · Exploratory | Inconclusive: no clear price rise; sales fell but fail a placebo | Per 1% of workforce lost: output prices −0.07% [AR −0.60, +0.37]; real sales −1.9% [−3.0, −0.6], permutation p = 0.12 | Price rises above about 0.4% per 1% lost; the rise implied by Test B's wages is about 0.1% |
| H19 | Losing migrant workers closes businesses | V · border shock, same industry across 16 regions · Exploratory | No increase in closures detected | −0.31% [AR −0.91, +0.25] closures per 1% of workforce lost | Increases above about 0.25% per 1% lost |
| H20 | Migrants bring trade with their home countries | T · Association, 66 countries · Exploratory | No link detected in goods trade | Per 1% more residents born there: exports −0.14% [−0.40, +0.12]; imports +0.11% [−0.33, +0.54] | Export gains above about 0.12% per 1% |

**Units and conventions:**
- **"Per arrival per 100"** means per extra predicted migrant arrival per 100 district residents. The 2023–25 surge brought most districts 2–6.
- **Dollars** are lifetime present values in 2018/19 dollars at a 3% real discount rate.

**Multiple testing.** The scorecard reports about 15 headline estimates, and the test write-ups many more (subgroups, horizons, industries). With that many, a few "significant" results are expected by chance, so a single significant subgroup should not be read as a finding on its own. The industry results in Test K and the per-group results in Test M are the most exposed to this. Tests S–V have eight primary estimates, and none is significant after a Holm correction (smallest p = 0.016, corrected 0.13). The headline conclusions above rest on the primary specification of each test, listed in the robustness appendix.

---

## 2. Growth and productivity (Tests D and F)

**What the design does.** Test D uses Australian unemployment as an instrument. When Australia's labour market is slack, more New Zealanders stay home or return.
- It identifies the effect of people added *at the NZ-citizen trans-Tasman margin*, not of all immigration streams.
- It is valid only if Australian slack affects NZ output through migration alone, after controlling for Australian and US GDP growth.

**What it finds (quarterly, 2002–26, 8 quarters after the shock):**
- GDP per person +1.7% per 1% of population added. The weak-instrument-robust (Anderson–Rubin) 95% interval is +0.9 to +3.4; the first-stage F is 26.
- The estimate fades by 12 quarters, to +1.0 [+0.2, +2.1].
- The annual series (1981–2025) is too imprecise to tell: +1.2 [−1.0, +3.1].

**How robust it is** (`test_d/results/sensitivity_quarterly.csv`). At 8 quarters, 11 variants give +1.2 to +2.8, and every Anderson–Rubin interval excludes zero. The variants are:
- instrument lags 0–4;
- 2 or 4 control lags;
- start in 2005;
- end before COVID;
- drop windows starting in the GFC or COVID;
- add Australian interest rates and the NZD/AUD exchange rate;
- add NZ export growth.

Three variants have weak first stages (F about 4): instrument lag 0, two control lags, and ending in 2019. At 12 quarters several intervals reach zero.

**Why it stays unresolved:**
- **The exclusion check fails.** Australian unemployment still predicts lower NZ goods exports eight quarters later, after the controls (−1.15, SE 0.46). The write-up argued this biases the GDP result *down*. That holds only for the export channel. The sign of other channels (tourism, investment, confidence) is unknown.
- **Estimates above +1 are implausibly large for a lasting productivity gain.** They are more consistent with short-run demand from new residents.
- **Mixed composition.** Output per hour falls (−1.6 [−2.6, −1.1]) in every variant. Residential investment rises 11–15%.

**Alternative designs (Test Q):**
- **Origin-country push instrument** (2002–06 arrival shares by country, Australia excluded, × World Bank unemployment or growth):
  - With the expected sign (origin unemployment, 8-quarter lag) it reproduces Test D: GDP per person +1.8 [AR 0.9, 9.1], output per hour −1.3. But it is weak (F 6) and correlates 0.48 with Australian unemployment. It collapses when NZ's main export markets are dropped or Australia is controlled.
  - The strong version (origin GDP growth, F 16) gives +0.5 [0.2, 1.3], but more migrants come when the world grows faster, so it isn't a push.
  - Used together with Australian unemployment, no single effect fits both (empty Anderson–Rubin sets).
- **Border closure 2020–22, synthetic control against 37 OECD economies:** NZ's population fell 2.9% behind the synthetic. GDP per person was +2.4% ahead, not behind, but the placebo range is −7.2% to +6.5%, and NZ's elimination strategy confounds the comparison.
**Instruments from the literature review (Test R):**
- **Leave-out emigration push** (Burchardi, Chaney & Hassan style: emigration from NZ's source countries to 14 other OECD countries, OECD International Migration Database):
  - The raw index tracks NZ's inflows (annual changes correlate 0.69 with next year's), but the destinations' *total* intake tracks them more closely (0.80).
  - Net of that common cycle, the push has the wrong sign (first stage −4 to −7, F 2–5): more emigration from NZ's source countries to elsewhere means fewer arrivals in NZ.
  - NZ's inflows therefore move with rich-world demand for migrants, which shares Test D's exclusion problem.
- **Australian rule changes for NZ citizens** (2001 welfare cut, 2016 residence pathway, 2023 citizenship), annual 1988–2024:
  - 2001 cut NZ-citizen departures to Australia by a third, but the rise in total net migration was mostly the student boom. 2016 went the wrong way. 2023 raised NZ-citizen departures (−0.34% of the working-age population a year beyond the cycle) but coincides with the recession.
  - Pooled they are far too weak (F 0.2); separately the overidentification test rejects every value.
- **Together:** no design gives an independent confirmation of Test D's gain per person. Every estimable design shows output per hour falling in the short run.

**Test F:** industries that lost the most migrants in the 2020–22 closure did not invest more in capital (−0.3% [−1.1, +0.5]). This argues against the idea that cheap migrant labour delays automation, at least over 2–5 years.

---

## 3. Jobs, wages and housing (Tests A and B)

**Jobs (Test B), the closure.** Linked visa–tax records show the jobs went unfilled when temporary migrants left in 2020–22:
- Locals' employment moved +0.15 per migrant job lost [−0.33, +0.54]. Full replacement (−1) is rejected.
- Wage rates rose 0.28% per 1% of the workforce lost, and the rise had faded by 2024.

This is the strongest causal result in the study. It supports "migrants filled roles locals did not take at prevailing wages" for the temporary-migrant industries affected.

**A caution: lost customers (Test U).** The same closure stopped tourism and other demand, so locals may not have taken the jobs partly because the work had gone.
- **What was tested:** a worker shortage should push prices up, and a customer shortage should not.
- **Prices:** no clear rise, −0.07% per 1% of the workforce lost [−0.60, +0.37]. Test B's wage effect implies only about +0.1% if labour is a third of costs, so this test could not have seen it.
- **Sales:** real sales fell 1.9% per 1% lost [−3.0, −0.6]. That fits lost customers at least as well as lost workers. It is not reliable, because sales in these industries were already on a different path before COVID, and reshuffling exposure gives p = 0.12.
- **What still supports the worker explanation:** Test B's comparison of the same industry across regions, which removes national industry slumps, also rejects full replacement (−0.19 [−0.33, −0.07], so locals filled perhaps a fifth of the jobs).

**Business closures (Test V).** Regions where an industry lost more migrant workers did not see more of its businesses close: −0.31% per 1% lost [−0.91, +0.25].
- South Korea's 2020 guest-worker stop did raise firm exits, and firms there did not hire more locals (Lee and others, NBER 2026).
- NZ's wage subsidy may have kept firms open. The comparison also relies on Auckland and Otago, and its placebo is borderline (p = 0.07).

**Jobs (Test B), the reopening.** No displacement detected after 2022, comparing the same industry across 16 regions: −0.07 [−0.33, +0.44].
- The interval allows displacement of up to a third of a local job per migrant job, and also allows gains.
- The reopening coincided with recession and record emigration.

**Housing (Test A):**
- **Local rents:** no reliable local rent effect detected. The only significant estimate (+0.8%, population-weighted) disappears without Auckland or Queenstown.
- **What the design can't see:** shift-share exposure assumes old settlement patterns don't independently predict local rent growth, which is demanding for Auckland. The design is also blind to a national effect.
- **National prices:** Test D finds real house prices rising, but with a weak first stage (F 4.5).

**Housing at finer geography (Test P):**
- **Comparing different small areas** gives *slower* rent growth where more migrants were predicted (−0.4% per arrival per 100), even within districts. Long-standing migrant areas (central Auckland, inner cities) were on weaker rent trends.
- **Following the same area over time** gives +1.4% [0.9, 1.9] per arrival per 100 over three years, close to Test A. It falls to +0.2 [−2.3, +2.6] without Auckland. A lead placebo also fails, because next window's arrivals "predict" this window's rents.
- **Districts over time:** house prices +5.2% [1.3, 9.0] and consents +2.0 per 1,000 a year. Both lose significance without Auckland.
- **Supply constraints:** the interactions with land share and past building response don't line up consistently with the supply-constraint story.
- **Crowding** (households with more than two people per bedroom) rose +0.23 points [0.07, 0.38] per arrival per 100 between censuses. This is the one result that roughly survives dropping Auckland.

The housing cost is therefore *likely* national and borne by renters and buyers generally, perhaps partly through crowding, but this study does not measure its size. Public area data and shift-share exposure can't separate migrant demand from persistent local trends.

---

## 4. The public purse (Tests C, E and H): model results

These are outputs of a lifetime fiscal model, not observed lifetimes. A positive fiscal balance is not a person's net value to New Zealand: it leaves out wages and output, gains to migrants and their families, care work, and social effects.

**Assumptions that drive the results** (Test C):
- **Earnings:** migrant earnings gaps by visa and years since arrival come from Australian linked data (FIONA), not NZ data.
- **Shared spending:** spending on defence, roads and the like is shared out per person at average cost. Counting it at marginal cost instead (near zero for many items) raises every balance.
- **Mortality and emigration:** mortality follows a curve calibrated to NZ life expectancy, and onward emigration follows assumed rates.
- **Discounting:** 3% real discount rate, 1% productivity growth.
- **NZ Super:** the residence test for NZ Super is modelled.

**The calibration check is not validation.** The model matches Treasury's finding that the foreign-born pay 38% of income tax. That checks the aggregate, not the visa-specific age profiles.

**Results, scenario ranges first:**

| Quantity | Central | Scenario range | Note |
|---|---|---|---|
| Average residence approval, July 2016 on | **+$78k** | +$51k to +$131k | Test C reported +$81k; Test E's repricing of Pacific ballot households lowers it to +$78k |
| One year of approvals (56,800, the 2017–25 average) | **+$4.4bn** | about +$2.9bn to +$7.4bn | +$4.6bn at the uncorrected +$81k |
| NZ-born newborn, same accounting | −$26k | | Childhood costs come first and are discounted least |
| Share of approved people in net-negative groups | 13% | | 11% before the Test E correction |

Average lifetime balance by stream, central case, per person:

| Stream | Share of approvals | Balance |
|---|---|---|
| Skilled (incl. secondary applicants and children) | 72% | +$118k |
| Partnership | 20% | +$7k |
| Refugee quota and family support | 3% | −$72k |
| Pacific ballot (repriced in Test E) | 3% | −$88k |
| Parent | 3% | −$158k |

**The Pacific ballot (Test E).**
- **What is measured:** because winners are drawn at random, their NZ *earnings* are a clean measure. The principal earns about $27,300 a year, against about $61,000 that a family of four needs to break even.
- **What is modelled:** the lifetime *balance* still comes from the model: taxes, Working for Families, housing support.
- **The household result is narrow:**
  - 130 of 133 households come out negative.
  - It covers the Tongan households in the World Bank survey, which reached 64% of the winners who migrated.
  - It is not an estimate for all Pacific ballot migrants, nor for family-stream migrants generally.
  - Children drive the result more than earnings do.

**Emigration to Australia (Test H).** Under the same model, a 25-year-old leaver costs about −$149k, and the average over the age mix of leavers is −$83k.
- About 40,000 leavers a year amount to about −$3.3bn.
- About 42,700 approvals at the corrected average offset one year's loss.
- These numbers inherit all of Test C's assumptions. Leavers are assumed to be average NZ-born earners, with a third returning.

**Why net-negative streams don't make migration "the problem":**
- **The same rules apply to everyone.** In the same accounting, an NZ-born family with the ballot family's earnings and children comes out *worse* (−$565k).
- **The places are a policy choice.** Parent, refugee and ballot places are set for family, humanitarian and foreign-policy reasons. The cost per person can be estimated in advance; the Pacific ballot costs about −$122m a year in present value.

---

## 5. Local social outcomes (Tests I–O): associations with predicted arrivals

**How these tests work.** Tests I, J, K, L, M and N compare districts by *predicted* migrant arrivals. Predictions come from where earlier migrants of each nationality settled (shift-share).
- Where no first stage is reported, the results are associations with predicted arrivals, not causal effects.
- The key assumption is demanding for Auckland-heavy outcomes: old settlement patterns must not independently predict changes in rents, crime, voting or trust.
- The outcomes are partial proxies. Together they do not amount to a full assessment of social costs.

**Results by test:**
- **Politics (I).**
  - **Raw pattern:** NZ First's vote grew least in the electorates with the most predicted arrivals. Those are also long-standing migrant areas (correlation 0.97).
  - **Holding the 2013 migrant share fixed:** +0.07 points per arrival per 100 [about −0.2, +0.3].
  - **Validation:** predicted exposure lines up with the census rise in overseas-born for 2014–17 (correlation 0.56), but not for 2020–23 (−0.22).
  - **Conclusion:** no clear local NZ First vote response detected. Vote share is not a measure of attitudes to immigration.
- **Crime (J).**
  - **Measure:** recorded victimisations, mapped approximately from police areas to districts. It does not measure offending by migrant status.
  - **Result:** no relative increase detected during the 2023–25 surge. −0.5% per arrival per 100, HC3 95% CI [−2.7, +1.8], permutation p = 0.66, 28 units.
  - **Placebo warning:** a year-by-year panel shows a *positive* association, driven by a 2022 spike in the big cities before the border reopened. Some confounding is present in the simple design.
- **Firms (K).** New business locations: +0.45% per arrival per 100 [−1.5, +2.4], with a strong first stage (F = 47).
  - The interval allows sizeable positive or negative effects.
  - Industry splits (transport +10%, hospitality +6%) are exploratory.
  - Innovation is not measured.
- **Schools (L).**
  - **Result:** no lasting rise in pupils per teacher (−0.1% [−0.6, +0.3]). Instrumented, there is a short lag (+0.5%, SE 0.2), roughly 0.05 pupils per teacher, before staffing catches up.
  - **Limits:** this measures staffing only, not classroom space, teacher quality or turnover. Hospitals and housing support are not tested.
- **Moving up (M).** Inconclusive.
  - Public census tables give qualifications by ethnicity, not occupation by birthplace.
  - The predicted-arrivals result (+0.15) shrinks to +0.02 with actual arrivals.
- **Trust (N).**
  - **Data:** five comparable region groups over two survey waves, and the question wording changed between them.
  - **Result:** trust fell everywhere and fell least where more migrants arrived, but the exact permutation p-value is 0.53. The data cannot detect a diversity penalty or rule one out.
  - **Migrants' own trust:** migrants report higher trust in other New Zealanders than the NZ-born do (76% vs 55% rating 7–10).
- **Migrants' children (O).** Partial and descriptive.
  - **Attainment:** University Entrance rates are 65% for Asian leavers, 47% for MELAA, 24% for Pacific and 41% for all leavers.
  - **Limits:** ethnicity is not generation. The fiscal pricing assumes a 30–70% earnings premium for UE.
  - **Implication:** if the gaps carry into earnings, Test C understates skilled migrant families and Pacific families' children don't offset Test E.

**Two later tests that don't use predicted arrivals:**
- **International students (S).**
  - **Result:** international enrolments fell from 61,040 in 2019 to 33,910 in 2022. Fields that relied on them most did not gain domestic students: +0.10 domestic per international student [−0.26, +0.49], where −1 would be full displacement.
  - **Checks:** the closure result holds without trades fields, without any single field, and with earlier growth controlled. The reopening estimate (+0.54 [−0.04, +1.51]) is weaker.
  - **Limits:** it compares fields of study, so it cannot see displacement between universities or effects on fees and teaching.
- **Trade (T).**
  - **Result:** goods trade did not grow faster with countries whose NZ-resident population grew faster, 2013–2023.
  - **Limits:** this is an association, and services are not covered. An earlier NZ study using 1981–2006 data (Law, Genç and Bryant 2013) found that migrants raised both exports and imports.

---

## 6. Who gains and who pays (central estimates, with the caveats above)

| Who | Finding | Confidence | Tests |
|---|---|---|---|
| Workers in temporary-migrant industries | Locals didn't fill most of the jobs when migrants left; small, temporary wage rise | Strong on what happened; less so on why, because customers left too | B, U |
| Domestic students | No sign that international students take their places | Moderate; compares fields, not universities | S |
| NZ as a whole | GDP per person up in the short run; output per hour down | Weak: identification unresolved | D |
| Renters and buyers | Likely national house-price pressure; no reliable local rent effect; some sign of more crowding | Weak for national, moderate for local | A, D, P |
| The Crown, per migrant | +$118k per skilled-stream migrant; −$72k to −$158k for the three non-economic streams | Model-dependent | C, E |
| Migrants | Large gains: ballot winners earn about 3.7 times their Tongan income | Strong (random ballot) | E |
| The Crown, from emigration to Australia | About −$3.3bn a year, more than offset by a year of approvals | Model-dependent | H |
| Districts receiving migrants | No detected rise in recorded victimisations, pupils per teacher or the NZ First vote | Moderate to weak; proxies | I, J, L |
| Trust, firm formation and closure, goods trade, upward mobility | Not detected either way | Weak | K, M, N, T, V |

---

## 7. How far to trust each test

| Test | Strength | Main weakness |
|---|---|---|
| B: Jobs and wages | **Strong:** linked visa–tax records, a large sudden shock | Closure removed customers as well as workers (Test U could not separate them); reopening coincided with recession and record emigration; one regional placebo significant |
| E: Pacific ballot earnings | **Strong** on earnings (random ballot) | Lifetime balance is modelled; one cohort of Tongan migrants; 64% survey coverage |
| A: Rents | Good at ruling out large *local* effects | Shift-share assumption demanding in Auckland; blind to the national effect; most arrivals after 2019 have no recorded district |
| D: Growth | Strong first stage, robust across variants | Exclusion restriction can't be verified and the export check fails; identifies the NZ-citizen margin only; horizon 1–3 years |
| C, H: Fiscal model | Transparent, scenario-tested | Earnings gaps from Australian data; calibration checks the aggregate only |
| F: Capital | Same shock as B, 44 industries | Closure known to be temporary; COVID demand losses; annual data |
| G: Brain gain | 46 fields, big occupation-specific shocks | Hand-built crosswalk; 10 years |
| K, L: Firms, schools | Strong first stage, 66 districts | Indirect outcomes; L measures staffing only |
| I: Politics | Many electorates | Exposure fails 2020–23 census validation; new arrivals not separable from established communities |
| J: Crime | Large inflow, placebo test | 28 units; wide small-sample interval; victimisations not offending |
| P: Housing and supply | ~900 small areas, like-for-like rents, constraint measures | Within-place estimates Auckland-driven; lead placebo fails; crude crowding measure |
| Q: Alternative GDP designs | Independent of Australia by construction (push); cross-country comparison (closure) | Push instrument weak or common-cycle; closure confounded by COVID policy, placebo noise ±5% |
| R: Literature instruments | Leave-out emigration flows; dated law changes | Push driven by the common intake cycle, wrong sign net of it; three events, one wrong-signed, mutually inconsistent |
| S: International students | Large shock, 69 fields, earlier-trend placebo passes | Compares fields only; reopening estimate weak |
| U: Prices and sales | Same shock as B, independent price data | 26 industries; too imprecise for the expected price effect; sales fail the placebo |
| V: Business closures | Same industry across regions | Relies on Auckland and Otago; wage subsidy; borderline placebo; added after S and U had run |
| T: Trade | 66 countries, placebo passes | Association only; goods only; two census periods |
| M, N, O | Descriptive | M: census data breaks. N: 5 groups. O: ethnicity ≠ generation, earnings premium assumed |

**What would most change the conclusions:**
- **A test of Test B without a customer shock.** *(Attempted as Test W: public data are too coarse, and visa approvals were already falling before the policy, so it settles nothing. See `test_w/TEST_W_RESULTS.md`.)* The April 2024 visa tightening hit low-skill roles while customers stayed. It needs monthly visa approvals by occupation from MBIE. See `NEW_EFFECTS_AND_TESTS.md` for this and other ranked ideas.
- **Stats NZ IDI data.** Linked tax and benefit records by visa and years since arrival would replace the modelled lifetimes. They would also identify the true second generation and founders' birthplace.
- **A credible second instrument for Test D.** Tests Q and R tried origin push (two ways), the border closure and Australian rule changes; all fell short. What remains needs the IDI (visa lotteries, refugee placement, firm outcomes) or gives only benchmarks (cross-country gravity IV, sign-restricted VARs). See `LITERATURE_INSTRUMENTS.md`.
- **A national housing-supply design,** using upzoning (the Auckland Unitary Plan, the 2021 medium-density rules) with parcel-level consent data. Test P shows area-level shift-share can't do this.
- **Temporary migrants in the fiscal model.**

---

## Appendix: robustness of the primary estimates

Primary specification first, then the alternatives reported in each write-up. Intervals are 95%.

| Test | Primary | Alternatives |
|---|---|---|
| A: rent growth per arrival per 100 | IV +0.5% (SE 0.8) | RF unweighted +1.1 (1.8); population-weighted +0.8 (0.24); excl. Auckland +1.4 (2.5); excl. Queenstown −0.5 (1.2); placebo two years ahead −2.1 (1.4) |
| B: local jobs per migrant job lost, closure | +0.15 [−0.33, +0.54] | Rejects full replacement in all but one specification |
| B: reopening | Same industry across regions −0.07 [−0.33, +0.44] | Region fixed effects +0.05 [−0.18, +0.50]; broad industries −0.94 [−1.71, +0.05]; within-sector −0.02 [−1.08, +0.78] |
| D: GDP per person, 8 quarters | +1.74, AR [0.90, 3.43], F 26 | 11 variants +1.16 to +2.78, all AR sets exclude 0, F 3.8–53; 12 quarters +0.37 to +1.77; annual 2-year +1.18 [−1.01, 3.11]; annual no-trend −0.90 (F ≈ 1) |
| D: GDP per hour, 8 quarters | −1.62 [−2.61, −1.10] | Variants −1.44 to −2.09 |
| F: capital stock per 1% of workforce lost | −0.3 [−1.1, +0.5] | Investment fell; plant and machinery unchanged; reopening −0.2 |
| G: enrolment elasticity | +0.14 [−0.03, +0.30] | Weighted +0.06 [−0.08, +0.19]; field trends +0.11 [−0.03, +0.25]; placebo −0.02 |
| I: NZ First per arrival per 100 | +0.07 (2023), +0.08 (2017), holding 2013 migrant share | Raw −0.20 (2023), −0.12 (2017) |
| J: victimisations per arrival per 100 | −0.5% [HC3 −2.7, +1.8] | HC1 SE 0.4; permutation p 0.66; leave-one-out −1.6 to −0.3; unweighted −0.7 (0.8); excl. Auckland −1.6 (0.8); burglary −2.9 (0.7); placebo 2021–22 +1.6 (0.4); year-by-year panel +3.8 (1.3) |
| K: new business locations per arrival per 100 | IV +0.45 [−1.5, +2.4] | OLS +0.7 (0.5); RF +2.2 (2.8); population-weighted +0.6 (0.7); excl. Auckland and Queenstown −1.3 |
| L: pupils per teacher per arrival per 100 | RF weighted −0.1% [−0.6, +0.3] | Unweighted +0.3 (0.6); IV +0.5 (0.2); excl. Auckland and Queenstown +0.1 (0.9); first-year lag +1.1 (0.5) then −1.1 (1.0) |
| M: European degree share | +0.15 (0.03) with 2013 level | Actual arrivals 2018–23 +0.02 (0.02) |
| P: small-area rent growth per arrival per 100 | Same area over time +1.41 [0.93, 1.88] | Unweighted +0.77 [0.43, 1.10]; excl. Auckland +0.16 [−2.30, 2.62]; lead placebo −1.55 [−2.04, −1.06]; cross-area −0.38, within district −0.16 |
| R: leave-out push and Australian rule changes | Relative push, 8 quarters: GDP per person +0.5 [AR −0.1, 4.2], first stage −7.3, F 4.6 | Raw push F 0.1; AU-controlled F 0.9–3.6, first stage negative; policy windows pooled F 0.2, separately F 13 with empty AR sets |
| Q: GDP per person, push instrument, 8 quarters | Origin unemployment lag 8: +1.77 [AR 0.92, 9.06], F 6 | 12 quarters +1.50 [0.51, 3.75]; excl. export markets F 0.4; Australia controlled F 4 (wrong sign); origin growth +0.51 [0.18, 1.25] F 16 (wrong sign); both instruments: empty AR sets |
| N: change in high trust | Slope +0.17, 5 groups | Exact permutation p 0.53; 12 regions in 2023, low trust vs overseas-born share, correlation −0.73 (cross-section) |
| S: domestic per international student, closure | +0.10 [AR −0.26, +0.49], F 126 | Broad-field effects +0.12 [−0.24, +0.52]; unweighted +0.07 [−0.19, +0.37]; degrees only +0.30 [−0.08, +0.79]; permutation p 0.61; placebo p 0.80; reopening +0.54 [−0.04, +1.51], F 14 |
| U: output prices per 1% of workforce lost, closure | −0.07 [AR −0.60, +0.37], F 108 | Input prices controlled +0.02 [−0.34, +0.30]; without tourism +0.34 [−0.41, +1.02]; reopening, per 1% regained, +0.39 [−0.67, +1.81] |
| U: real sales per 1% of workforce lost, closure | −1.9 [AR −3.0, −0.6], F 105 | Permutation p 0.12; without tourism −2.4 [−4.9, +1.7]; placebo p 0.02–0.08 |
| V: business closures per 1% of workforce lost | −0.31 [AR −0.91, +0.25], F 119 | Without tourism −0.31 [−0.93, +0.24]; unweighted −0.42 [−1.89, +0.60]; permutation p 0.44; excl. Auckland and Otago F 2 (uninformative) |
| T: exports and imports per 1% more residents | Exports −0.14 [−0.40, +0.12]; imports +0.11 [−0.33, +0.54] | Country effects −0.08 and +0.01; placebo p 0.69 and 0.60 |

Small-sample checks: [`small_sample_inference.py`](small_sample_inference.py) → `small_sample_inference.csv`. Test D variants: [`test_d/sensitivity.py`](test_d/sensitivity.py) → `test_d/results/sensitivity_quarterly.csv`.

---

## Files

| Test | Write-up | Main charts |
|---|---|---|
| A: Rents | [`test_a/TEST_A_RESULTS.md`](test_a/TEST_A_RESULTS.md) | `test_a/results/fig_event_study_rents.png`, `fig_exposure_quartiles.png` |
| B: Jobs and wages | [`test_b/TEST_B_RESULTS.md`](test_b/TEST_B_RESULTS.md) | `test_b/fig_event_study.png`, `fig_regional_designs.png` |
| C: Fiscal model | [`test_c/TEST_C_RESULTS.md`](test_c/TEST_C_RESULTS.md) | `test_c/fig_lifetime_npv_by_age.png`, `fig_cohort_by_scenario.png` |
| D: Growth | [`test_d/TEST_D_RESULTS.md`](test_d/TEST_D_RESULTS.md) | `test_d/fig_effects_forest.png`, `fig_mechanism.png` |
| E: Pacific ballot | [`test_e/TEST_E_RESULTS.md`](test_e/TEST_E_RESULTS.md) | `test_e/fig_breakeven_by_earnings.png`, `fig_microdata_households.png` |
| F: Capital | [`test_f/TEST_F_RESULTS.md`](test_f/TEST_F_RESULTS.md) | `test_f/fig_event_study.png`, `fig_long_differences.png` |
| G: Brain gain | [`test_g/TEST_G_RESULTS.md`](test_g/TEST_G_RESULTS.md) | `test_g/fig_brain_gain.png` |
| H: Trans-Tasman loss | [`test_h/TEST_H_RESULTS.md`](test_h/TEST_H_RESULTS.md) | `test_h/fig_transtasman.png` |
| I: Politics | [`test_i/TEST_I_RESULTS.md`](test_i/TEST_I_RESULTS.md) | `test_i/fig_nzfirst_vs_arrivals.png` |
| J: Crime | [`test_j/TEST_J_RESULTS.md`](test_j/TEST_J_RESULTS.md) | `test_j/fig_crime.png` |
| K: Firms | [`test_k/TEST_K_RESULTS.md`](test_k/TEST_K_RESULTS.md) | `test_k/fig_firms.png` |
| L: Schools | [`test_l/TEST_L_RESULTS.md`](test_l/TEST_L_RESULTS.md) | `test_l/fig_schools.png` |
| M: Moving up | [`test_m/TEST_M_RESULTS.md`](test_m/TEST_M_RESULTS.md) | `test_m/fig_qualifications.png` |
| N: Trust | [`test_n/TEST_N_RESULTS.md`](test_n/TEST_N_RESULTS.md) | `test_n/fig_trust.png` |
| O: Migrants' children | [`test_o/TEST_O_RESULTS.md`](test_o/TEST_O_RESULTS.md) | `test_o/fig_second_generation.png` |
| P: Housing and supply | [`test_p/TEST_P_RESULTS.md`](test_p/TEST_P_RESULTS.md) | `test_p/fig_housing_supply.png` |
| Q: Alternative GDP designs | [`test_q/TEST_Q_RESULTS.md`](test_q/TEST_Q_RESULTS.md) | `test_q/fig_push_instrument.png`, `fig_border_synth.png` |
| R: Instruments from the literature | [`test_r/TEST_R_RESULTS.md`](test_r/TEST_R_RESULTS.md); review in [`LITERATURE_INSTRUMENTS.md`](LITERATURE_INSTRUMENTS.md) | `test_r/fig_new_instruments.png` |
| S, T, U, V: Students, trade, prices, closures | [`NEW_EFFECTS_AND_TESTS.md`](NEW_EFFECTS_AND_TESTS.md); plan in [`TEST_PLAN_STU.md`](TEST_PLAN_STU.md) | None; estimates in each test's `results/` folder |
| This synthesis | `SYNTHESIS.md` | `fig_synthesis_fiscal_map.png` |

The original plan is in [`STUDY_PROPOSAL.md`](STUDY_PROPOSAL.md); data sources are in `../DATA_SOURCES.md`.
