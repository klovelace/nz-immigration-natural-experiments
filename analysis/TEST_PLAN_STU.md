# Plan for Tests S, T and U (written 22 Dec 2026, before any estimate)

Only file layouts and coverage had been inspected. Test B's published estimates were known, so Test U is a new outcome on a known shock.

**Why these three.** Test B is the study's strongest result: when the border closed, locals did not take the jobs migrants left.
Its main rival explanation is that COVID removed the *customers* of the same industries. Prices separate the two stories.
S and T cover channels the study has not tested: international students, and trade links.

## U. Prices, sales and profits when migrant workers leave (28 industry groups, Test B's shock)
- Regressor: change in migrant jobs, % of the industry's 2019 employment, instrumented by the 2019 working-holiday/student/post-study share
  (closure) or temporary share (reopening). Windows, weights and Anderson-Rubin sets as in Test B.
- Lost workers (supply): output prices rise, so the price coefficient is **negative** in the closure. Lost customers (demand): zero or **positive**.
- Checks: 2017-19 placebo; control for input prices; drop accommodation & food; drop tourism; permutation of exposure; leave-one-out.

## S. Do international students crowd out or subsidise domestic students? (field x level cells)
- Closure 2019->2022, reopening 2022->2025. Change in domestic enrolment on change in international enrolment, both % of the cell's 2019 total,
  instrumented by the 2019 international share. Cells with 200+ students in 2019. Level fixed effects; clustered by field; weighted by size.
- -1 = domestic students take every place (crowding out). 0 = no effect. Positive = international fees support domestic places.
- Checks: 2016->2019 placebo; broad-field effects; unweighted; degree level only.

## T. Do migrants bring trade? (partner countries)
- Growth in NZ goods exports to, and imports from, each country on growth in residents born there: 2013->2018 and 2018->2023 census changes, stacked,
  period effects, trade averaged over 3 years, partner GDP-per-person growth controlled. Clustered by country.
- No instrument, so an association. Placebo: does the *next* period's migrant growth predict this period's trade?

## Primary tests (Holm-corrected together)
1. U closure, output prices  2. U closure, real sales  3. U reopening, output prices  4. S closure  5. S reopening  6. T exports  7. T imports

---
## Addendum: Test V, written after S and U had run but before any business-closure estimate
**Did more businesses close where migrant workers disappeared?** Follows Lee and others (NBER 2026), who found more firm exits in Korea after its 2020 guest-worker stop.
- Region x industry cells (16 regions, 18 industries, public administration dropped). Outcome: log ratio of closures per year,
  years to Feb 2021-22 against years to Feb 2018-20. Regressor: migrant job loss, % of the cell's 2019 employment, instrumented by the cell's 2019
  working-holiday/student/post-study share. **Industry and region effects**, so the comparison is the same industry across regions.
- If losing workers closes firms, the coefficient is **negative**. Cells with 20+ closures a year before; weighted by earlier closures; clustered by region.
- Checks: placebo (2018-20 against 2015-17), openings, jobs in closed firms, no tourism industries, no Auckland/Otago.
- Primary test 8, added to the same Holm family: V closure period, closures.
