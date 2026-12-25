# Test W plan: the April 2024 work-visa tightening (written 23 Dec 2026, before any post-policy estimate)

Implements Research Protocol 07-A as far as public data allow. Departures are listed so they can be judged.

**Already known, so not blind:** Test B's industry event study to 2026, which showed local jobs falling in migrant-reliant industries after 2022;
MBIE's statement that skill level 4-5 applications fell from 2,406 a month (Jan-Mar 2024) to 736 (from 7 April to June 2024); and sector approvals to March 2024.
Not seen: post-policy sector approvals, and occupation wages or employment lined up against exposure.

## Treatment (official INZ notice, 7 April 2024)
| Rule | Who |
|---|---|
| 3 years' experience or level 4 qualification | **All skill levels**, except Green List or twice the median wage |
| English; 21-day advertising; Work and Income | Skill levels 4-5 |
| 2-year visa, 3-year maximum stay | Levels 4-5, except Green List, 1.5x median wage, care and transport agreements |

- So levels 1-3 are partly treated. The estimate is the *extra* restriction on levels 4-5, not policy against no policy.
- **Coverage** of a group = share of its AEWV approvals at levels 4-5. Strict version: care and transport count as zero.
- Skill levels of the 100 largest occupations (80% of approvals) are hand-coded from ANZSCO in `crosswalk.csv`; not checked against INZ's own list.
- Weights are INZ approvals for Jul 2022-Nov 2026, because no pre-policy occupation split is public. They include post-policy months: a departure from the protocol.
- **Exposure** = covered inflow a year (2,406 x 12, split by group) as % of the group's 2019-2023 employment.

## Units and outcomes
1. First stage: people approved for skilled work visas, 17 INZ sectors, by month (MBIE W3).
2. Wages: Labour Cost Index, 8 occupation groups. 3. Total employment: HLFS, 8 occupation groups.
4. Extension: NZ citizens and 5+ year residents' jobs, and migrant jobs, 84 industries (MBIE Migrant Employment Data). NZ-born by occupation is not public.

## Estimate
Change in log outcome, 2024 Q3-Q4 against 2023 Q3-Q4, on exposure, weighted by 2019-23 employment. Transition quarter dropped; same quarters compared, so no seasonality.
First stage: log approvals, 2024 Q3-Q4 against 2023 Q4-2024 Q1, on coverage, unweighted; p-value by reshuffling coverage.

## Gates, in order
1. **Power (pre-policy data only).** Run the same comparison at every earlier date (2014 to 2024 Q1). The spread of those placebo estimates is the noise.
   Detectable effect = 2.8 x spread (80% power, 5% two-sided). Shown with and without comparisons touching 2020-22.
   Largest plausible effect: every lost application is a lost worker for 9 months (69% fall x 0.75 = 0.52% of jobs per 1% exposure).
   Full replacement by locals = +0.52; wages, at Test B's 0.28, = +0.15. **Pass if the detectable effect without COVID is no larger than these.**
2. **First stage.** Pass if covered sectors fell more than others (reshuffling p < 0.05) and by more than in both earlier placebo windows.
3. **Pre-trends.** Pass if the 2023 Q3-Q4 against 2022 Q3-Q4 estimate is within 1.96 spreads of zero.
4. **Overlap.** 2023-25 recession and December 2024 changes cannot be separated by these data alone; reported, not tested.

Causal reading only if all pass. If power fails, outcome estimates are still reported, but as descriptive only.
No IV estimate unless all pass. Not possible with data on hand: triple difference by birthplace, vacancies, time-to-fill, benefits by occupation.
