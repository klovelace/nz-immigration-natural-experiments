# Other sources of variation in migration: a literature review for the NZ study (11 Dec 2026)

**Why this review.** Test D's GDP-per-person estimate rests on Australian unemployment. Test Q's two alternatives didn't settle it:
- the origin-unemployment push instrument was weak or moved with the global cycle;
- the border-closure synthetic control was too noisy and confounded by COVID policy.

This note surveys how the literature has found variation in migration that is plausibly unrelated to the destination's economy. It then ranks the options by credibility and by what can be built from public New Zealand data.

**Update (Test R, same day):** candidates #1 and #3 below were built and neither is usable. The leave-out push tracks the rich world's overall intake cycle and has the wrong sign once that is removed. The three Australian rule changes are too weak pooled and mutually inconsistent separately. See [`test_r/TEST_R_RESULTS.md`](test_r/TEST_R_RESULTS.md).

**Bottom line (as written before Test R):**
- **Most promising next step:** a *leave-out outflow* push instrument (Burchardi, Chaney and Hassan). Use each origin country's emigration to *other* rich countries, not its unemployment. The OECD publishes these flows, so it can be built now.
- **Second:** a short narrative series of discrete shocks. Origin-country crises (Fiji's coups, Ireland's and the UK's post-2008 emigration, South Africa) and Australian rule changes for NZ citizens (2001, 2016, 2023).
- **Benchmarks, not instruments:** cross-country gravity IVs and sign-restricted VARs. They are worth replicating for comparison but don't give independent NZ identification.
- **For the local housing questions (Test P):** the main lever is regional visa policy, used as difference-in-differences, plus the newer shift-share methods.

Citations were checked in OpenAlex. Findings described only from secondary summaries are marked as such.

---

## 1. Shift-share and push instruments: what the methods literature says

| Paper | Main point | Implication here |
|---|---|---|
| Jaeger, Ruist & Stuhler (2018), "Shift-Share Instruments and the Impact of Immigration", NBER w24285 | When origin mix and settlement patterns are stable over time, the past-settlement instrument picks up both short-run shocks and long-run adjustment to earlier inflows. They propose controlling for lagged predicted inflows (a "double instrument"). | Fits Test P's failed lead placebo exactly: next-window exposure is nearly collinear with this window's. Re-estimate Tests A, I and P with lagged predicted inflows as a control. |
| Borusyak, Hull & Jaravel (2022, *ReStud*; 2025 *JEP* practical guide) | A shift-share design is valid if the *shocks* (national inflows by origin) are as good as random. Shares may be endogenous. You need many independent shocks. | Our shocks are about 8 world regions, too few for shock-level identification. Country-level origin shocks (§2) would give about 180. |
| Goldsmith-Pinkham, Sorkin & Swift (2020, *AER*) | The alternative view: identification comes from the *shares*. Rotemberg weights show which shares drive the estimate. | Compute Rotemberg weights for the Test A, I and P exposure. Asian and UK shares, mostly Auckland, are likely to dominate. That would match the "Auckland-driven" pattern. |
| Adão, Kolesár & Morales (2019, *QJE*) | Standard errors in shift-share designs are too small when places with similar shares get correlated residuals. | Recompute Test A, K, L and P standard errors with the AKM correction. |

## 2. Better "push" instruments for the national time series

**Burchardi, Chaney & Hassan (2019, *ReStud*, "Migrants, Ancestors, and Foreign Investments") and Burchardi, Chaney, Hassan, Tarquinio & Terry (2020, NBER w27075, "Immigration, Innovation, and Growth"):**
- **Push:** total emigration from origin c to all destinations *except* the one studied.
- **Pull:** the destination's overall attractiveness to migrants from elsewhere.
- They interact the two, with leave-outs, and use the 2020 paper to estimate effects of immigration on innovation and growth in US counties.
- The leave-out removes destination-specific demand from the push term.

**Why it beats what Test Q tried.** Origin unemployment and growth are general macro conditions that also reach NZ through trade. Emigration from India, the Philippines or South Africa to the US, UK, Canada and Australia is a direct measure of how many people are leaving.

**For NZ:**
- **The instrument:** push_t = Σ_c s_c × (outflow from c to OECD countries other than NZ and Australia, in year t).
- **Data:** the OECD International Migration Database gives inflows by nationality to each OECD country, annually since about 2000.
- **Remaining threat:** global pull. If every rich country recruits more when the world economy is strong, the push still moves with world demand. A control for OECD-wide GDP growth, plus dropping NZ's top export markets as in Test Q, deals with part of this.
- **Frequency:** annual only, about 25 observations. Use it as an annual IV, or combine it with the quarterly local projections by interpolation, as in Test Q.

**One large origin-specific shock at a time: Monras (2020, *JPE*, "Immigration and Wage Dynamics: Evidence from the Mexican Peso Crisis").**
- **The idea:** a crisis in one origin country sends an emigration wave that has nothing to do with the destination's economy. Hanson & McIntosh (2010, *REStat*) show how Mexican labour-supply shocks drove emigration. Caruso, Gómez Canon & Mueller (2019, *OEP*) use Venezuela's collapse for Colombia.
- **Older, smaller origin shocks:** Munshi (2003, *QJE*) and Chalfin (2013, *ALER*) use rainfall in Mexico.

  **NZ candidates, to be checked against arrivals by country of last residence:**
  - Fiji's coups (1987, 2000, 2006);
  - Ireland and the UK after 2008, when Irish and British arrivals rose sharply;
  - South Africa (crime and load-shedding waves);
  - the Hong Kong handover (1997) and the 2020 national security law;
  - the Samoa and Tonga tsunami and cyclone years.

  Built as a *narrative series* (dated shocks with a size), as Romer and Romer do for fiscal and monetary policy, this gives a handful of large, plausibly exogenous episodes. With so few events, inference rests on event-study timing, not asymptotics.

## 3. Policy changes as sources of variation

**Australian rule changes for NZ citizens.** These move NZ net migration through *departures* and *returns*. A change in Australian law is plausibly unrelated to NZ output, apart from its effect on who leaves.
- **February 2001:** new arrivals lost access to most Australian social security. Poot & Sanderson (2007, Waikato DP 65) study how this changed mobility.
- **2016–17:** a pathway to permanent residence and citizenship for long-term NZ residents of Australia.
- **July 2023:** direct citizenship eligibility for New Zealanders after four years' residence. This sits in the run-up to NZ's record 2023–25 departures.

These are three dated, sizeable shocks at the same trans-Tasman margin Test D identifies. That makes them a good *overidentifying check*: does the same margin give the same answer when the variation is a law, not the Australian cycle? The risks are anticipation, and that the 2023 change coincided with NZ's recession.

**NZ immigration settings.** Mostly endogenous, because governments tighten in booms and loosen in slumps. Pass-mark changes in the Skilled Migrant Category were used explicitly to manage numbers. A few changes are plausibly exogenous to the cycle:
- the 1987 Immigration Act, which ended source-country preference, mainly changed composition;
- the 2021 one-off Resident Visa changed status, not arrivals;
- the 2023 Green List.

They suit composition questions (skill mix, productivity per hour) better than the total numbers that the GDP-per-person question needs.

**Lotteries and caps.** Doran, Gelber & Isen (2022, *JPE*) and Dimmock, Huang & Weisbenner (2021, *Management Science*) use H-1B lotteries. Kerr & Lincoln (2010, *JOLE*) use changes in the H-1B cap. NZ's analogues are the Pacific Access and Samoan Quota ballots (already used in Test E) and country caps for working holiday schemes. They are clean but far too small to move national GDP. They suit firm and person outcomes, which need the IDI.

**Opening to commuters or neighbours.** Beerli, Ruffner, Siegenthaler & Peri (2021, *AER*) study Swiss border regions after restrictions on EU cross-border workers were lifted, and find gains in firm productivity and innovation. NZ has no land border, but the template carries over to *regional* visa rules:
- Skilled Migrant points tied to jobs outside Auckland;
- regional skill-shortage lists;
- the regionally differentiated Essential Skills rules of 2019–20.

These give within-NZ difference-in-differences variation, best suited to Test P-type local outcomes.

**Quasi-random settlement of refugees.** Damm (2007, *JPopE*) uses Denmark's dispersal policy, and Glitz (2012, *JOLE*) uses Germany's placement of ethnic German repatriates. NZ's quota refugees, about 1,000–1,500 a year, are placed in designated settlement centres, and new centres were added in 2017–20. This is clean for local labour and housing effects but too small for macro effects.

## 4. Large population shocks: evidence on the long run

These aren't NZ instruments. They are evidence on what to expect when a population shock is clearly exogenous.

- **Peters (2022, *Econometrica*):** German expellees after WWII. Places that received more expellees grew faster and gained income *per person* over decades, through market size and the entry of new firms.
- **Braun & Mahmoud (2014, *JEH*), Braun & Kvasnicka (2014, *JIE*), Braun & Weber (2021, *JIE*):** the same shock gives short-run employment losses for natives and faster structural change.
- **Schumann (2014, *AEJ Applied*):** population shocks in occupied West Germany were persistent.
- **Murard & Sakalli (2018, IZA DP 11613):** the Greek resettlement of 1923 raised long-run prosperity in receiving areas.

Read across to NZ: short-run per-person effects can be small or negative, as Test D found for output per hour, while long-run effects through scale and new firms can be positive. A 1–3 year horizon can't capture the long-run channel.

## 5. Cross-country and macro designs: benchmarks

**Cross-country IV using geography and gravity.** Several papers instrument a country's migrant share with predicted bilateral migration based on geography:
- Ortega & Peri (2014, *JIE*), "Openness and income";
- Felbermayr, Hiller & Sala (2010, *Econ Letters*);
- Jaumotte, Koloskova & Saxena (2016, IMF Spillover Note), "Impact of Migration on Income Levels in Advanced Economies".

They generally find a higher migrant share raises GDP per person, mostly through productivity. NZ is one observation among many, so this gives an OECD-average long-run benchmark, not an NZ estimate. Exclusion is disputed: geography affects income through trade, institutions and diffusion. It can be replicated from public data (UN DESA bilateral stocks, CEPII gravity variables, Penn World Table).

**Panel VARs across the OECD.** Boubtane, Coulibaly & Rault (2013, *Labour*) and Boubtane, Dumont & Rault (2016, *OEP*) find immigration raises GDP per person, and NZ is in the panel. d'Albis, Boubtane & Coulibaly (2016, *Annals of Economics and Statistics*) run the same exercise for France. Identification is by timing (Granger ordering).

**Sign-restricted structural VARs.**
- **Norway:** Furlanetto & Robstad (2019, *RED*). Immigration shocks are identified by sign restrictions. They find no rise in unemployment and a positive effect on public finances.
- **New Zealand:** Javed, Power & Richardson (2026, RBNZ Discussion Paper, "Migration and the New Zealand economy"), 1992–2019. Described here from summaries; the paper itself not yet read. Immigration shocks explain about 30% of GDP and unemployment variation at three years. They raise house prices and household credit and non-tradable prices, with *no significant effect on aggregate labour productivity*.
- **Structural model for NZ:** Smith & Thoenissen (2019, *JEDC*, "Skilled migration and business cycle dynamics"). Migration shocks are expansionary per person when migrants have more human capital than locals.
- **Other recent work:** Olovsson, Walentin & Westermark (2025, *JME*), and Engler, MacDonald, Piazza & Sher (2023, IMF WP), "The Macroeconomic Effects of Large Immigration Waves".

**How they compare with Test D.** The RBNZ result (house prices up, productivity flat) is close to what Test D and Test Q find for housing and output per hour. Sign restrictions identify shocks by assumption, though, not by excluded variation. They are a useful cross-check, not an instrument.

**NZ housing and migration specifically.**
- Coleman & Landon-Lane (2007): a long-run time series, 1962–2006.
- Stillman & Maré (2008, Motu WP 08-06): regional estimates. As I recall, local house prices moved with returning New Zealanders more than with foreign arrivals; check this against the paper.
- Hyslop, Le, Maré & Stillman (2019, Motu WP 19-14): an update of that work.
- McDonald (2013, RBNZ AN2013/10).
- Cochrane & Poot (2016): a review for Auckland.
- Fry (2014, Treasury WP 14/10) and Hodgson & Poot (2011): syntheses of NZ macro evidence.

The split between returning New Zealanders and foreign arrivals is directly relevant, because Test D's instrument moves only the first group.

*Findings in this note marked "as I recall", and the one-line findings for Furlanetto & Robstad, Peters and Beerli et al., are from memory of the abstracts. Check them before quoting.*

## 6. Ranking for this study

| # | Source of variation | Identifies | Credibility | Public data? | Effort |
|---|---|---|---|---|---|
| 1 | **Leave-out outflow push** (§2, Burchardi et al.) | National net migration of foreign nationals, annual | Moderate–good; global pull remains | Yes: OECD International Migration Database (needs a download) | 1 day |
| 2 | **Narrative origin-crisis shocks** (Fiji, Ireland/UK 2009–12, South Africa, Hong Kong) | Specific waves; event studies of GDP, hours, output per hour | Good for timing; few events | Yes: arrivals by country already in `processed/` (from 2001; Infoshare back to 1979) | 1–2 days |
| 3 | **Australian rule changes for NZ citizens** (2001, 2016–17, 2023) | The trans-Tasman margin, as Test D | Good exclusion; anticipation and coinciding events | Yes: departures by citizenship and destination | 1 day |
| 4 | Jaeger–Ruist–Stuhler lagged-inflow control; Rotemberg weights; AKM standard errors | Fixes for Tests A, I, J–P | Methods upgrade | Yes, existing data | 1 day |
| 5 | Regional visa rules as difference-in-differences | Local labour and housing effects | Moderate; regional rules partly respond to demand | Partly: needs visa approvals by region and category (MBIE) | 2–3 days |
| 6 | Cross-country gravity IV (Ortega–Peri, Jaumotte et al.) | OECD-average long-run effect of migrant share on GDP per person | Disputed exclusion | Yes: UN DESA, CEPII, PWT | 1–2 days |
| 7 | Sign-restricted SVAR, replicating RBNZ 2026 | Shock decomposition, NZ | By assumption | Yes: Test D panel | 1 day |
| — | Lotteries, refugee placement, quota ballots | Person and firm outcomes | Very good | Need the IDI | — |

**Suggested order:**
1. Build #1 and #3 together. They are independent of Australian unemployment's cyclical channel, and #3 hits the same margin as Test D, so with #1 they give an overidentification test.
2. Then #2 as event studies.
3. Then #4 across the local tests.
4. Treat #6 and #7 as benchmarks in the synthesis, not new identification.

## References

All verified in OpenAlex unless marked.

- Adão, Kolesár & Morales (2019), *QJE*, doi:10.1093/qje/qjz025
- Beerli, Ruffner, Siegenthaler & Peri (2021), *AER*, doi:10.1257/aer.20181779
- Borusyak, Hull & Jaravel (2022), *ReStud*, doi:10.1093/restud/rdab030; (2025), *JEP*, doi:10.1257/jep.20231370
- Boubtane, Coulibaly & Rault (2013), *Labour*, doi:10.1111/labr.12017
- Boubtane, Dumont & Rault (2016), *OEP*, doi:10.1093/oep/gpw001
- Braun & Kvasnicka (2014), *JIE*, doi:10.1016/j.jinteco.2014.03.006
- Braun & Mahmoud (2014), *JEH*, doi:10.1017/s0022050714000035
- Braun & Weber (2021), *JIE*, doi:10.1016/j.jinteco.2020.103416
- Burchardi, Chaney & Hassan (2019), *ReStud*, doi:10.1093/restud/rdy044
- Burchardi, Chaney, Hassan, Tarquinio & Terry (2020), NBER w27075, doi:10.3386/w27075
- Caruso, Gómez Canon & Mueller (2019), *OEP*, doi:10.1093/oep/gpz072
- Chalfin (2013), *ALER*, doi:10.1093/aler/aht019
- Cochrane & Poot (2016), Univ. of Waikato report
- Coleman & Landon-Lane (2007), "Housing Markets and Migration in New Zealand, 1962–2006", RBNZ DP
- d'Albis, Boubtane & Coulibaly (2016), *Annals of Economics and Statistics*, doi:10.15609/annaeconstat2009.121-122.279
- Damm (2007), *JPopE*, doi:10.1007/s00148-007-0148-5
- Dimmock, Huang & Weisbenner (2021), *Management Science*, doi:10.1287/mnsc.2021.4152
- Doran, Gelber & Isen (2022), *JPE*, doi:10.1086/720467
- Engler, MacDonald, Piazza & Sher (2023), IMF WP 2023/259
- Felbermayr, Hiller & Sala (2010), *Economics Letters*, doi:10.1016/j.econlet.2010.01.017
- Fry (2014), Treasury WP 14/10
- Furlanetto & Robstad (2019), *RED*, doi:10.1016/j.red.2019.02.006
- Glitz (2012), *JOLE*, doi:10.1086/662143
- Goldsmith-Pinkham, Sorkin & Swift (2020), *AER*, doi:10.1257/aer.20181047
- Hanson & McIntosh (2010), *REStat*, doi:10.1162/rest_a_00031
- Hodgson & Poot (2011), "New Zealand research on the economic impacts of immigration 2005–2010"
- Hyslop, Le, Maré & Stillman (2019), Motu WP 19-14, doi:10.29310/wp.2019.14
- Jaeger, Ruist & Stuhler (2018), NBER w24285, doi:10.3386/w24285
- Javed, Power & Richardson (2026), RBNZ Discussion Paper, "Migration and the New Zealand economy" (findings from secondary summaries; not yet read)
- Jaumotte, Koloskova & Saxena (2016), IMF Spillover Note, doi:10.5089/9781475545913.062
- Kerr & Lincoln (2010), *JOLE*, doi:10.1086/651934
- McDonald (2013), RBNZ Analytical Note AN2013/10
- Monras (2020), *JPE*, "Immigration and Wage Dynamics: Evidence from the Mexican Peso Crisis" (existence confirmed via a 2026 reproduction report; details not checked)
- Munshi (2003), *QJE*, doi:10.1162/003355303321675455
- Murard & Sakalli (2018), IZA DP 11613
- Olovsson, Walentin & Westermark (2025), *JME*, doi:10.1016/j.jmoneco.2025.103747
- Ortega & Peri (2014), *JIE*, doi:10.1016/j.jinteco.2013.11.008
- Peters (2022), *Econometrica*, doi:10.3982/ecta18002
- Poot & Sanderson (2007), Univ. of Waikato Population Studies Centre DP 65
- Schumann (2014), *AEJ: Applied*, doi:10.1257/app.6.3.189
- Smith & Thoenissen (2019), *JEDC* 109, 103781, doi:10.1016/j.jedc.2019.103781
- Stillman & Maré (2008), Motu WP 08-06, doi:10.29310/wp.2008.06
