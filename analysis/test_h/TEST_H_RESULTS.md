# Test H: Is moving to Australia a fiscal transfer from New Zealand? (11 Dec 2026)

**Question:** New Zealand pays to raise and educate people, and many of them then pay their taxes in Australia. How much does the NZ Crown lose when an NZ-born person moves there? And how does that compare with what immigrants bring in?

**Short answer:**
- **Yes, it's a real transfer.** NZ loses about **$150,000** (present value, 2018/19 dollars) when a 25-year-old moves to Australia. At any age from 18 to 45 the loss is about $100,000–160,000.
- **Per leaver:** across the actual age mix of leavers, including children and older people, the average loss is **$83,000**.
- **Per year:** about 40,000 New Zealanders move to Australia each year, so one year's leavers cost the Crown about **$3.3bn** over their lifetimes.
- **Older leavers save NZ money.** From their early 50s on, NZ is better off when someone leaves, because it then pays only a partial pension abroad.
- **Immigration more than makes up for it.** One year's residence approvals are worth about **+$4.4bn** under the Test C model after the Test E correction (+$4.6bn before it). About 42,700 approvals, roughly 75% of a normal year, would offset one year's loss to Australia. These are model outputs and inherit all of Test C's assumptions.
- **What this means for your hypothesis:** the people NZ loses are fiscally valuable, which is the mirror image of your claim. Immigration is what keeps that loss from showing up in the books.

![Test H](fig_transtasman.png)

## 1. How it works

I used the Test C generational-accounting model with the profile of an average NZ-born person:
- Treasury AN 24/09 taxes and spending by age, scaled to Crown totals for 2018/19.
- 3% discount rate and 1% productivity growth.
- Spending that isn't tied to a person is costed at its average, as in Test C.

For someone who moves to Australia at age *a*, I compare two futures:

| | If they stay | If they move to Australia |
|---|---|---|
| Taxes and spending | Ordinary NZ resident for life | Zero while they are in Australia |
| Coming back | – | Each year some return. Calibrated so about one-third eventually come back, mostly in the first five years. 1979–2017 data: NZ-citizen arrivals from Australia were 36% of departures to Australia |
| Pension if they retire in Australia | – | NZ pays a pro-rata NZ Super: months in NZ aged 20–65 ÷ 540 × 85% of the rate. It pays this only to people who qualify for an Australian Age Pension (assumed 60%) |
| Pension if they come back | Full NZ Super | Full NZ Super, but Australia pays a pro-rata Age Pension for their years there, and NZ deducts it |

The pension rules come from the 2017 NZ–Australia Social Security Agreement, as described on Work and Income's pages for people [living in Australia](https://www.workandincome.govt.nz/eligibility/social-security-agreements/australia/living-in-australia.html) and [living in NZ](https://www.workandincome.govt.nz/eligibility/social-security-agreements/australia/living-in-nz.html).

**Flows:**
- NZ-citizen departures averaged **64,800 a year** (YE September 2023–26).
- Australia's share of NZ-citizen departures was 62% in 2014–17, the last years that data exist. That gives about **40,000 a year** to Australia.
- NZ-citizen arrivals from Australia averaged **9,500 a year**, 24% of departures. That fits a one-third eventual return rate, since returns lag departures.
- The ages of leavers come from all migrant departures in 2023–25; there's no age breakdown for NZ citizens alone. 55% were aged 20–39 and 15% were under 15.

## 2. Results

**What NZ loses per person, by age when they leave** ($000, present value at that age; `results/loss_by_age_central.csv`)

| Age when they leave | 0 | 10 | 18 | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Value to NZ if they stay | −26 | 51 | 127 | 147 | 167 | 162 | 133 | 93 | 28 | −52 | −145 | −238 |
| Value to NZ if they move to Australia | 15 | 25 | 29 | 29 | 18 | 2 | −17 | −40 | −66 | −95 | −126 | −161 |
| **NZ's loss** | **−41** | **26** | **97** | **118** | **149** | **160** | **150** | **133** | **94** | **43** | **−19** | **−77** |
| *Already spent on them, net of tax paid (not discounted)* | 0 | 74 | 136 | 151 | 155 | 134 | 91 | 40 | −31 | −109 | −193 | −267 |

- **The loss peaks at $150,000–160,000 for people who leave at 25–35.** By then NZ has paid for their schooling and tertiary study, and their tax-paying years are ahead of them.
- **Babies and young children are the exception.** When a family takes a toddler, NZ saves on schooling. Some of those children come back as adults, so NZ is slightly ahead.
- **People who leave after about 52 save NZ money,** because most of their remaining fiscal life is pension and health costs. NZ still pays a pro-rata pension to those who get an Australian Age Pension, but that is well below the full NZ Super and health costs it avoids.
- **The bottom row is the "NZ paid to raise them" argument.** By 25, an average New Zealander has received about $155,000 more in education, health and other spending than they paid in tax. That cost is sunk whether they stay or go. The loss that matters going forward is the future tax, shown in bold.

**Scenarios** (average loss per leaver at the 2023–25 age mix, and at age 25; `results/scenarios.csv`)

| Scenario | Average loss per leaver ($000) | Loss at 25 ($000) |
|---|---|---|
| Central | **83** | **149** |
| 2% discount rate | 67 | 136 |
| 5% discount rate | 85 | 138 |
| Spending not tied to a person costed at the margin (excludes defence and debt interest) | 115 | 183 |
| No one comes back | 96 | 175 |
| 20% come back | 89 | 161 |
| 50% come back | 75 | 132 |
| People who come back pay 20% more income tax (Australian experience) | 71 | 134 |
| NZ pays the pro-rata pension to every retiree in Australia | 94 | 144 |
| NZ pays no pension abroad | 68 | 157 |

The average loss stays between **$67,000 and $115,000** per leaver in every scenario.

**Scale** (`results/annual_scale.csv`)

| One year's flow | People | Lifetime value per person | Total |
|---|---|---|---|
| NZ citizens leaving for Australia | 40,000 | −$83k | **−$3.3bn** |
| Residence approvals, 2017–25 average (Test C central) | 56,800 | +$81k | **+$4.6bn** |

Test E's household-by-household pricing of the Pacific ballot lowers the average approval from $81k to $78k. That changes the total by about $0.2bn.

## 3. What this means

- **The NZ version of the brain-drain worry is right in direction.** Each New Zealander who leaves for Australia in their working prime takes about $150,000 of future net tax with them. Nearly all of that benefits Australia instead. Australia also restricts welfare for NZ citizens who arrived after 2001, which makes them even more valuable to it.
- **It's a net loss, not a disaster.** Year by year, immigration has replaced the people *and* the money. At recent levels, residence approvals bring in about $1.40 of lifetime value for every $1 lost to Australia.
- **For your hypothesis:** this is a second angle on Test C. People are fiscally valuable mainly in their working years, wherever they were born. NZ loses that value when New Zealanders leave and gains it when skilled migrants arrive, so the same accounting that makes emigration costly makes immigration pay. Cutting immigration while young New Zealanders keep leaving would leave NZ with an older, more costly population.

## 4. Caveats

- **The average profile assumes leavers are typical New Zealanders.** If leavers earn more than average (Gibson & McKenzie's studies of top NZ students found high emigration among the best), the loss is larger. If they are drawn more from lower-income groups (Māori and Pacific New Zealanders are over-represented in Australia), it is smaller.
- **Some departing citizens weren't born in NZ.** They include naturalised migrants moving on to Australia. For those people, Test C already priced in the chance of leaving.
- **Australia's share of departures and the return rate rest on 2014–17 data,** which were based on stated intentions and are no longer published. The ages of leavers are for all departures, not just NZ citizens.
- **Not counted:**
  - remittances;
  - Australian experience that makes returners more productive (one scenario only);
  - business and trade links through the diaspora;
  - the fact that open access to Australia's labour market is itself valuable to New Zealanders.

  These are economic gains, mostly to the people who leave. They aren't fiscal flows to the NZ Crown.
- **Australia's gain isn't measured.** Australian Treasury's FIONA estimates (Varela et al. 2021) exclude NZ citizens on Special Category visas.

## Files

- `transtasman.py`: the model, which imports `../test_c/lifetime_model.py`. Outputs `results/loss_by_age_central.csv`, `scenarios.csv`, `annual_scale.csv`, `nz_citizen_flows.csv` and `run_log.txt`.
- `charts.py`: draws `fig_transtasman.png`.
