# Test O: Are migrants' children strong contributors? (11 Dec 2026)

**Question:** US research finds the children of immigrants are among the strongest net contributors to the public purse (National Academies 2017). Is that true in NZ?

**Short answer:** For most migrant groups, very likely yes. For Pacific families, not on current attainment.
- **School results:**
  - **65%** of Asian school leavers gain University Entrance, against **41%** of all leavers and 45% of European/Pākehā leavers (2015–25 average). Asian leavers are overwhelmingly migrants' children, born here or arrived young.
  - Middle Eastern, Latin American and African leavers: 47%.
  - **Pacific leavers: 24%,** mostly NZ-born descendants of earlier Pacific migration. Māori: 20%.
- **What that's worth:** if the attainment gaps carry into earnings, an Asian child is worth about **+$35k** more to the Crown over their lifetime than the average NZ child. The range is +$23k to +$46k, depending on how much more people with UE earn. A Pacific child is worth about **−$25k** less.
- **For your hypothesis:** this supports the long-run case. The children of today's main migrant streams (Asian, skilled) are likely to be strong net contributors. It also sharpens the Test E finding: the Pacific ballot families' lifetime cost isn't offset by their children's attainment on current trends.

![Test O](fig_second_generation.png)

## 1. Data and design

- **Attainment:** domestic school leavers gaining the University Entrance award, by ethnic group (total response), 2015–2025 (Education Counts, downloaded by the user).
  - Students with more than one ethnicity count in each of their groups.
  - International fee-paying students are not included.
- **Why ethnicity stands in for migrants' children:**
  - About three-quarters of Asian and MELAA residents were born overseas, and most of the rest are children of migrants.
  - Pacific school leavers are now mostly NZ-born, the second and third generation.
  - European and Māori leavers are mostly children of NZ-born parents.

  Ethnicity is not generation, so this is a partial test only.
- **Pricing:** the Test C lifetime model values a child from birth. It uses the NZ-born age profiles of taxes, transfers, health and education, r = 3%, g = 1%, average-cost public spending, and no emigration. The child's lifetime earnings are scaled by a multiplier *m* taken from the group's UE rate:
  - m = (1 + P·UE_group) / (1 + P·UE_all), where P is the assumed earnings premium of leaving school with UE;
  - P = 0.5 in the central case, with a range of 0.3–0.7.

  **P is an assumption, not an estimate.** Benefits and family support are held at the NZ average, so the figures show only the tax side of the gap.

## 2. Results

**% of school leavers with University Entrance** (`results/ue_by_ethnicity.csv`):

| Group | 2015 | 2019 | 2023 | 2025 | 2015–25 average |
|---|---|---|---|---|---|
| Asian | 65.4 | 64.5 | 61.4 | 63.7 | **65.3** |
| MELAA | 46.7 | 47.0 | 44.5 | 47.1 | 47.4 |
| European/Pākehā | 46.6 | 44.9 | 42.2 | 45.1 | 45.0 |
| Pacific | 21.9 | 23.8 | 22.5 | 27.3 | 24.0 |
| Māori | 18.9 | 19.7 | 18.5 | 21.7 | 19.8 |
| All leavers | 41.1 | 40.5 | 38.9 | 42.8 | 41.0 |

**Lifetime fiscal value at birth relative to the average child** (2018/19 $; `results/priced_by_group.csv`):

| Group | Earnings multiplier (central) | Premium 30% | **Premium 50%** | Premium 70% |
|---|---|---|---|---|
| Asian | 1.10 | +$23k | **+$35k** | +$46k |
| MELAA | 1.03 | +$6k | **+$9k** | +$12k |
| European/Pākehā | 1.02 | +$4k | **+$6k** | +$8k |
| Pacific | 0.93 | −$16k | **−$25k** | −$32k |
| Māori | 0.91 | −$20k | **−$31k** | −$40k |

- **Scale:** in the Test C model, each extra 10% of lifetime earnings adds about $35k to a child's value at birth.
- **Starting point:** the average NZ-born child, with no emigration, comes to −$26k at birth, because childhood costs come first and are discounted least. An Asian child moves to about +$9k.

## 3. What this means

- **The skilled and Asian streams' children** leave school with much higher attainment than the average. If it carries into earnings, as overseas evidence suggests, they add to the fiscal gain Test C credits to their parents. Test C's central case assumed migrants' children earn the NZ average (child_mult = 1), so on this evidence **Test C understates** the value of skilled migrant families.
- **Pacific families:** Pacific children do better than Māori children, but well below the average. The Pacific ballot and quota streams (Test E) therefore can't count on the second generation to repay the first. Better Pacific attainment is the lever that would change this.

## 4. Caveats

- **Ethnicity isn't generation.** The Asian group includes children who arrived as teenagers. A true second-generation measure needs parents' birthplace, available in the IDI or the census by custom request.
- **UE isn't earnings.** The earnings premium is assumed. Children of migrants may also face discrimination or lower returns in the labour market.
- **Emigration is ignored.** Highly qualified children are more likely to leave for Australia or elsewhere, which Test H shows is costly. If Asian NZ-born graduates emigrate at higher rates, part of the +$35k goes abroad with them.
- **Only taxes vary.** Benefits and family support are held at the average, so the negative values for low-attainment groups are probably understated.

## Files

- `second_gen.py` produces `results/ue_by_ethnicity.csv`, `npv_by_earnings_multiplier.csv`, `priced_by_group.csv` and `run_log.txt`.
- The chart is drawn by `../charts_lo.py`.
