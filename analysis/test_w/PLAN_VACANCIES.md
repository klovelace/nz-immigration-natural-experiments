# Test W, part 2: job ads (written 23 Dec 2026, before the job-ad file was obtained)

**Question.** After 7 April 2024, did job ads change more in occupations where the extra visa rules (skill levels 4-5) applied?

**What it can show.** Whether employers advertised more or less. It cannot show whether locals were hired.
The rules themselves required longer advertising (21 days, not 14) and Work and Income contact for levels 4-5, so ads could rise mechanically.
A rise is therefore not proof of shortage. A fall is evidence of weaker hiring, but the recession is a rival cause.

**Data.** MBIE Jobs Online, detailed occupational data, September 2026 quarter. An index of ads, not a count. If the file is not at 4-digit ANZSCO, use the finest level given and say so.

**Treatment.** Covered = share of the occupation's coded AEWV approvals at levels 4-5 (`crosswalk.csv`, mapped to 4-digit ANZSCO). The mapping is frozen before outcomes are merged.
- Main: occupations in the crosswalk only, coverage from 0 to 1. Strict version: care, truck and bus drivers count as zero.
- Migrant reliance by occupation is not public, so coverage is not scaled by it. This departs from the protocol's exposure measure.

**Estimate.** 100 x change in log index, average of 2024 Q3-Q4 against 2023 Q3-Q4, on coverage. Unweighted, clustered by 3-digit group. 2024 Q2 dropped.

**Gates.**
1. Power: spread of the same estimate at every earlier date, with and without 2020-22. Detectable effect = 2.8 x spread. Pass if 15 log points or less, which I set as the smallest effect worth knowing.
2. Earlier trend: 2023 against 2022 estimate within 1.96 spreads of zero.
Causal reading only if both pass, and even then only for ads, because the first stage failed.

**Checks.** Major-group fixed effects (same broad field, different skill level); strict coverage; drop construction, hospitality, agriculture, tourism in turn; drop occupations with a refused or added Green List place in April 2024;
2024 Q2 in the post period; placebo dates 2022 and 2023; reshuffled coverage; 2025 reported separately because of the March 2025 changes.

---
## Addendum (after seeing the file's layout and titles, before matching any ad figures)
- The file gives **annual % change** by 4-digit occupation and quarter, not the index. Outcome = average of 100 x ln(1 + change/100) for Q3 and Q4 2024, which is the planned comparison. Ad volumes are not given.
- 84 of 95 mapped occupations are in the file. Coverage is 0 or 1 for each, so this is a two-group comparison. Dairy farm workers and fast food cooks are among the missing.
- Major-group effects will compare very little (levels 4-5 sit in different major groups). Added check: **INZ sector effects** (e.g. cooks against chefs).
- Coding error fixed: scaffolders are major group 8, not 7. Part 1 is rerun with this.
