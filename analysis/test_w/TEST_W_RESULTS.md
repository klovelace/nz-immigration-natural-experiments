# Test W: the April 2024 work-visa tightening

23 December 2026. Implements Research Protocol 07-A as far as public data allow.

## Bottom line

**No-go for a causal reading.** With public data, this design cannot tell whether restricting migrant recruitment helped or hurt New Zealand workers.

- **It is too noisy.** Even if every lost visa had been filled by a local, the tests would usually miss it.
- **The policy's effect on recruitment is not clearly separable.** Approvals fell more in covered sectors, but they had already been falling for a year.
- **Job ads fell more in covered occupations, but that gap was already there.** The extra fall was about 8% in late 2024 and 11% a year earlier.
- **Results from 2024 neither support nor contradict Test B.** This is not evidence that the policy had no effect.

![Approvals over time, and what each test can detect](fig_test_w.png)

## The four gates

| Gate | Result | Evidence |
|---|---|---|
| Rules checked against the official notice | Partly | Rules and exemptions checked. Skill levels hand-coded, not checked against INZ's list |
| Power | **Fail** | Smallest detectable effect is 1.6 to 2.8 times the largest plausible one |
| Recruitment fell because of the rules | **Fail** | Fully covered sectors fell 34% more than uncovered ones (p = 0.20). A comparison wholly before the policy gives 39% (p = 0.06) |
| Earlier trends similar | **Fail** for wages and local jobs | Exposed groups already had faster wage growth and falling local jobs in 2023. Total employment by occupation passes |
| Other changes separable | **No** | The 2023-25 recession overlaps, and only two clean quarters follow the policy |

- Some other versions of the recruitment test are stronger. Weighting by sector size gives a 42% larger fall (p = 0.046), and treating care and transport as exempt as well gives 51% (p = 0.008). I set the unweighted version as the main one beforehand, so these are only suggestive.
- MBIE's own figures do show a sharp drop. Skill level 4-5 applications averaged 2,406 a month in January-March 2024 and 736 from 7 April to June. I saw these figures in search extracts of [MBIE's paper](https://www.mbie.govt.nz/dmsdocument/29641-aewv-review-phase-two-proposals-for-consultation-proactiverelease-pdf), not the full document.

## What happened to outcomes (descriptive only)

Change from 2023 Q3-Q4 to 2024 Q3-Q4, per extra 1% of a group's jobs that the covered visas supplied each year.

| Outcome | After the policy | Approximate 95% range | Same comparison a year earlier |
|---|---|---|---|
| Wages, 8 occupations (%) | +0.02 | -0.14 to 0.18 | +0.20 |
| Total employment, 8 occupations (%) | -0.82 | -1.84 to 0.20 | -0.43 |
| Local jobs, 84 industries (%) | -1.85 | -2.52 to -1.17 | -2.52 |

- **Wages:** no sign that they rose faster in exposed occupations. They had been rising faster before.
- **Local jobs:** the fall looks large, but it was larger the year before the policy. It cannot be credited to the policy.
- Ranges come from how much the same comparison moved at earlier dates.

## Job ads (part 2)

MBIE's Jobs Online data give yearly changes in ads for 84 matched occupations. The extra rules cover 32 of them.

![Yearly change in job ads](fig_vacancies.png)

| Comparison (covered against not covered) | Extra change in ads | 95% range |
|---|---|---|
| **Late 2024 against late 2023 (main)** | **-8%** | -15% to -1% |
| Within the same sector, such as cooks against chefs | -12% | -18% to -6% |
| Care and driving jobs treated as exempt | -9% | -15% to -1% |
| Without construction | -5% | -12% to +3% |
| *Before the policy:* late 2023 against late 2022 | -11% | -18% to -4% |
| *Before the policy:* year to 2023 Q4-2024 Q1 | -14% | -20% to -6% |
| Year to each quarter of 2025 | -6% | -12% to +2% |

- **Power gate: fail.** The two groups' ads often drift apart. The test can only detect gaps of about 22 log points (20-25%), against the 15 I set beforehand.
- **Earlier-trend gate: passes only because the test is so noisy.** The gap before the policy was as large as the one after it.
- **Read against that normal drift, the main estimate cannot be told from zero.** The range runs from about -21% to +7%.
- **No sign of a surge in ads.** Longer compulsory advertising or a labour shortage could have produced one. A recession that hit low-skilled hiring harder explains the pattern at least as well as the policy.
- The data are changes in an index, not counts, so small occupations weigh as much as large ones. Nine matched occupations had no late-2024 figure.

## Corrections to the protocol

1. **There is no untreated group.** The three-year experience or qualification rule covered all skill levels. Skill levels 1-3 are a less-treated comparison, so the design measures only the *extra* rules on levels 4-5.
2. **The two post-policy quarters are too short.** The rules slowed new visas, but people already on visas mostly stayed. Migrant employment moves much more slowly than approvals.
3. **The 2019-2023 exposure average includes the border closure.** AEWV itself only began in July 2022.
4. **The recruitment boom and bust of 2023 is the main threat.** Approvals peaked in early 2023 and had more than halved by the end of the year, before the policy. The protocol does not list this.
5. **The triple difference has a flaw.** It compares locals with migrants, and migrants are the group the policy treats, so it cannot show whether locals gained.

## What would make it work

| Data | From | Why |
|---|---|---|
| Monthly job checks and applications by occupation, 2022-2025, with exemption route | MBIE, by Official Information Act request | Hundreds of occupations instead of 18 sectors, and applications rather than later approvals |
| Jobs and pay by birthplace and occupation | Stats NZ linked data, through an approved researcher | The only direct answer to whether New Zealand-born workers gained |

**A better comparison for the linked data:** the same occupation just above and below the 1.5 times median wage exemption, or skill level 3 against 4 within one industry. Both hold the recession roughly constant.

## Method and departures

- The [plan](PLAN.md) and occupation coding were checksummed before any new post-policy estimate. Test B's industry results to 2026 were already known, so the industry outcome was not blind.
- 115 occupations are coded, covering 82% of approvals. The plan says 100 and 80%. There are 18 sectors, where the plan says 17.
- 49% of coded approvals are at levels 4-5, between MBIE's 52% for 2023 and 40% for 2024.
- Occupation weights include post-policy approvals, because no earlier split is public. This could blur the exposure measure.
- "Largest plausible effect" assumes every lost application is a lost worker for nine months. That is generous, so the true power is worse.
- Local jobs means citizens and residents of five or more years, not New Zealand-born.
- After part 1 was first run I found scaffolders coded to the wrong occupation group. Fixing it moved the estimates slightly and changed no conclusion. `PLAN.sha256` holds the original coding's checksum and `PLAN_VACANCIES.sha256` the corrected one.
- The [job-ad plan](PLAN_VACANCIES.md) was written before the file was obtained, and its addendum before any ad figures were matched. Part 1's results were known by then.
- Not run: time-to-fill, benefits, hours, output, birthplace comparison, instrumental variables and most part 1 robustness checks. The first four and the birthplace comparison lack occupation-level data here; the rest were ruled out once the gates failed.

Code: `make_crosswalk.py`, `models.py` (`power`, then `post`), `chart.py`; for job ads, `make_unit_map.py`, `vacancies.py`, `chart_vacancies.py`. Rule source: [Immigration New Zealand, 7 April 2024](https://www.immigration.govt.nz/about-us/news-centre/changes-to-the-accredited-employer-work-visa-aewv/).

> MED disclaimer (required by Stats NZ): these results are not official statistics. They were created for research purposes from the Integrated Data Infrastructure (IDI), managed by Stats NZ.
