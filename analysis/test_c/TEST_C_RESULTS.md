# Test C: Lifetime fiscal balance by age at arrival and visa type (H4, H5)

**Question.** Over the rest of their lives, do migrants to New Zealand pay more in tax than they use in public spending? If not, which migrants, and from what age at arrival?

> **Revised 11 Dec 2026 after external review.** These figures are outputs of a model, not measurements. They depend on earnings gaps by visa taken from Australian data, average-cost allocation of shared spending, and assumptions on mortality, onward emigration, discounting and NZ Super eligibility. Matching Treasury's aggregate tax share checks the total, not the visa-specific profiles. A fiscal balance is not a person's net value to New Zealand. The average after the Test E correction is **+$78k**; +$81k below is the pre-correction figure.

**Short answer.**
- **Under the central assumptions, the typical residence migrant is a lifetime net fiscal contributor.**
  - On average, a residence approval since mid-2016 is worth **+$81,000** (present value, 2018/19 dollars). Across all scenarios the range is **+$51k to +$131k**.
  - An NZ-born newborn under the same accounting comes to **−$26,000**.
- **Net fiscal costs exist, and age and visa type predict them.**
  - Two groups are net negative at every adult age at arrival: **Parent-category** migrants and adult **refugee-quota** arrivals.
  - Family-stream and secondary arrivals turn negative if they arrive after about **40–45**. Skilled principals turn negative after about **60**.
  - Together these cover **about 11% of approved people** (6–30% depending on the scenario).
- **The cut-off is an age effect, not a migrant effect.** The same accounting shows an NZ-born person aged 47 or over has a negative remaining lifetime balance.
  - After about age 50, a migrant arriving is *less* costly than an NZ-born person of the same age. The NZ Super residency rule delays their pension, and some leave again.

So **H4 is supported under the model's assumptions**: most migrants are lifetime net fiscal contributors in every scenario tried. **H5 is supported only in its weaker form.** Becoming a drain is not "very hard" for every migrant. It is confined to identifiable groups, chiefly late-age family arrivals and humanitarian intake. Those are deliberate non-economic choices, and the cost per person is known in advance.

> **Revised by Test E (Pacific ballot).** The Pacific-quota row below assumes each adult earns 0.75 × the NZ average. Lottery evidence puts ballot migrants at about 0.47 × (principal) and much less for spouses, and a household model with Working for Families and housing support makes a typical ballot family a net cost of about −$350k (−$88k per person) at every age. With that correction the average residence approval falls from +$81k to +$78k, and the share of approved people in net-negative groups rises from 11% to 13%. See `../test_e/TEST_E_RESULTS.md`.

> These are model estimates, not observed lifetimes. The earnings and employment gaps by visa type come from Australian Treasury data (FIONA), because the NZ equivalent sits in the IDI. The NZ-calibrated scenario fixes the average gap so that it matches NZ Treasury's tax-share finding.

---

## 1. How the model works

| Piece | Source | Notes |
|---|---|---|
| Tax and spending by 5-year age group, 2018/19 | NZ Treasury AN 24/09 (IDI), published outputs on GitHub (`raw/treasury_an24_09/data.csv`, CC0) | Direct tax, GST/excise, NZ Super, other income support, health, education per person |
| Everything not allocated by age | Core Crown revenue (30.1% of GDP) and expenses by function, YE June 2019 (figure.nz) | Residual revenue (company tax, etc.) = $7,505 per person; residual spending = $5,754 per person, of which $1,259 is pure public goods (defence, debt interest) |
| Calibration check | — | Summing all residents gives a Crown balance of **+$6.8bn**, against an actual of **+$6.7bn** |
| Mortality | Gompertz–Makeham, calibrated to NZ life expectancy (81.8) | |
| Onward emigration | 4%/yr for the first 5 years, then 1.5%/yr | Calibrated to Treasury AN 26/02: about 68% of the 2010 residence cohort was still in NZ in 2024 |
| NZ Super eligibility | Residence since age 20: 10 years before July 2024; then phased +1 year per two-year birth cohort, up to 20 for those born from July 1977; plus 5 years since age 50 | No main benefit at 65+ before eligibility |
| Benefit stand-down | 2 years for residence migrants (none for refugees); 10-year sponsorship for parents | |
| Migrant multipliers (relative to an NZ person of the same age) | Australian Treasury FIONA (Varela et al. 2021): Chart 11 employment gaps by years since arrival, Table 6 income quintiles | See the table below. Gaps narrow over about 5 years |
| Discounting | Real 3% central, real productivity growth 1%/yr | |

**Central multipliers for adult arrivals** (long-run values; first-year values are lower):

| Type | Employment | Earnings | Benefit use | Health |
|---|---|---|---|---|
| Skilled principal | 1.11 | 1.25 | 0.3 | 1.0 |
| Skilled secondary (partner) | 0.86 | 0.75 | 0.8 | 1.0 |
| Partnership | 0.87 | 0.75 | 1.0 | 1.0 |
| Pacific quota (Samoan Quota, PAC) | 1.00 | 0.75 | 1.2 | 1.0 |
| Parent | 0.40 | 0.60 | 1.0 (after 10 years) | 1.0 |
| Refugee quota | 0.75 | 0.65 | 1.6 (3.0 at arrival) | 1.2 |

How the multipliers feed through:
- Direct tax scales with employment × earnings^1.2, because the tax scale is progressive.
- GST scales with income^0.6.
- Children who arrive aged under 18 are given NZ-raised outcomes.
- Residence approvals by substream and age band (MBIE, July 2016 – 2026) weight the cohort averages. Approvals in the skilled stream aged 20–59 are split 50/50 between principal and secondary applicants.

Code: [`lifetime_model.py`](lifetime_model.py), [`charts.py`](charts.py). The full grid (7 types × ages 0–80 × 11 scenarios) is in `results/npv_grid_all_scenarios.csv`.

## 2. The map: where the balance turns negative

![Lifetime balance by age at arrival](fig_lifetime_npv_by_age.png)

**Lifetime net fiscal balance, $000 present value, central scenario:**

| Age at arrival | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 | 70 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Skilled principal | 290 | 324 | 328 | 306 | 270 | 203 | 143 | 67 | −9 | −82 | −122 |
| Skilled secondary | 27 | 44 | 44 | 31 | 10 | −27 | −53 | −83 | −118 | −145 | −159 |
| Partnership | 12 | 29 | 30 | 19 | −1 | −37 | −61 | −90 | −122 | −147 | −160 |
| Pacific quota | 25 | 45 | 49 | 39 | 20 | −17 | −44 | −76 | −111 | −139 | −156 |
| Parent | | | | | | | −118 | −126 | −151 | −169 | −173 |
| Refugee quota | −132 | −124 | −120 | −126 | −136 | −154 | −171 | −184 | −208 | −193 | −200 |
| *NZ-born, same age* | *147* | *167* | *162* | *133* | *93* | *28* | *−52* | *−145* | *−238* | *−331* | *−339* |

Children arriving with any visa type come to about −$39k at age 0 and +$24k at age 10. A newborn counts as negative because childhood education and health costs come first and are discounted least.

**Last adult arrival age with a positive lifetime balance:**

| Scenario | Skilled principal | Skilled secondary | Partnership | Pacific quota | NZ-born |
|---|---|---|---|---|---|
| Central | 59 | 41 | 39 | 43 | 46 |
| NZ-calibrated earnings | 61 | 47 | 45 | 49 | 46 |
| Marginal cost of public goods | 60 | 44 | 43 | 47 | 48 |
| Real discount 2% | 57 | 35 | 31 | 37 | 42 |
| Real discount 5% | 61 | 48 | 47 | 50 | 51 |
| Health costs +1%/yr faster | 57 | 35 | never | 37 | 42 |
| Migrant earnings gaps 50% worse | 60 | 32 | never | 32 | 46 |
| No onward emigration | 56 | 29 | never | 31 | 46 |

Parent and refugee-quota arrivals are negative at every adult age in every scenario.

What the map says:
1. **Skilled principals are strongly positive up to their mid-50s**: about +$300k if they arrive at 25–35. That is roughly twice an NZ-born person of the same age, because the person arrives already educated and earns more.
2. **For family and secondary migrants, the balance depends on age.** They are modestly positive if they arrive young (+$10k to +$50k) and negative from about 40.
   - At 20–35 they are well below an NZ-born person of the same age, because of the earnings gap.
   - From about 50 they are well above, because of the delayed NZ Super and onward emigration.
3. **Refugee-quota adults cost about $120k–$200k each over their lifetime.** Their children come out roughly break-even (+$2k on average for the 0–19 group).
4. **Emigration helps the fiscal balance.** Without onward migration, family-stream balances fall, because more people stay into retirement. Leaving early cuts both taxes and costs, but the costs are concentrated late in life.

## 3. The approval cohort as a whole

![Cohort by scenario](fig_cohort_by_scenario.png)

**Residence approvals, July 2016 onward (central):**

| Type | People | Share | Mean lifetime balance |
|---|---|---|---|
| Skilled stream (incl. secondary and children) | 406,176 | 72% | +$118,000 |
| Partnership | 113,151 | 20% | +$7,000 |
| Pacific quota | 14,439 | 3% | +$23,000 |
| Refugee quota and family support | 15,987 | 3% | −$72,000 |
| Parent | 14,598 | 3% | −$158,000 |
| **All** | **564,351** | | **+$81,000** |

The average stays positive in every scenario: from +$51k (health costs growing 1% a year faster) to +$131k (NZ-calibrated earnings). The share of people in negative age × visa cells ranges from 6% to 30%. It is most sensitive to health-cost growth, the size of the earnings gap, and whether migrants leave again.

## 4. Checks against Treasury and BERL

**Treasury AN 26/02 says foreign-born people were 32% of the population and paid 38% of market-income tax in 2024.**
- Using only the 2023 census age mix (28.8% overseas-born) and Treasury's age profiles, the foreign-born would pay **34.6%** of direct tax.
- Age structure alone therefore explains about two-thirds of the gap. The rest implies the foreign-born pay **about 16% more tax than NZ-born people of the same age**. This matches Treasury's own conclusion that age explains part of the gap but not all.
- The Australian-based multipliers, weighted by NZ approvals, imply 10% *less* than the NZ-born. So the central scenario is conservative.
- The "NZ-calibrated earnings" scenario scales all migrant work multipliers by 1.28 to close that gap. It is the upper bound of the shaded bands.

**BERL / MBIE 2013 found migrants were a +$2.9bn annual net fiscal contribution, about $2,653 per migrant.**
- Applying 2018/19 profiles to the 2013 census stock gives **+$3.2bn** using age alone, or **+$4.7bn** with the Treasury-implied tax uplift. Per migrant that is about $3,200–$4,700, against about $870 per NZ-born resident.
- Scaled for nominal GDP growth from 2013 to 2019 (about ×1.35), BERL's figure becomes about $3.9bn, or about $3,600 per migrant. That sits inside the range.

**Australian Treasury FIONA (2021) ranks the streams the same way:** Skill > Family > Humanitarian, and Parent visas strongly negative.
- FIONA's dollar figures are larger: Parent −A$394k and Humanitarian −A$400k.
- The model here gives Parent −$158k and Refugee quota −$72k as cohort means, which include children.
- FIONA uses a 5% nominal discount rate and includes state spending such as aged care. NZ residence rules also limit pension access for late arrivals more tightly than Australia's do.

## 5. Natural-experiment angles

**Parent Category closure (October 2016 – October 2022).**
- Parent approvals by calendar year (Jul–Dec only for 2016): 2016: 1,599; 2017: 612; 2018: 1,641 (pipeline); 2019: 192; 2020: 60; 2021: 51; 2022: 171; 2023: 1,257; 2024: 4,494; 2025: 1,938; 2026: 2,583.
- Against a counterfactual of about 2,000 a year, the 2019–22 closure kept out about 7,500 parents. At −$158k each, that is an illustrative **~$1.2bn of avoided lifetime net cost** in present value.
- The model does not count what the closure cost:
  - grandparent childcare that frees migrant parents to work;
  - any loss of skilled migrants who left, or never came, because they could not bring parents.

  Testing that second effect, using skilled-migrant retention before, during and after the closure, needs IDI movement data. It is confounded by COVID in public data.

**NZ Super residency rule, phased from 10 to 20 years (July 2024).**

![Parent NZS rule](fig_parent_nzs_rule.png)

- For Parent-category arrivals aged 50–65, the new rule delays NZ Super by 1–6 years and improves the lifetime balance by **$9k–$49k per person** (largest at 55). It does not change arrivals aged 66 and over: anyone born before July 1959 keeps the 10-year rule.
- Across the whole approval mix the change is small: +$2,500 per approval, and +$12k per parent.
- The change narrows the drain cases but does not remove them.

## 6. What this does and does not show

- **Static accounting only.** The model leaves out any effect of migrants on productivity, wages, housing costs or business formation (Tests A, B and D cover those). It also leaves out second-generation outcomes beyond children who arrive with the family, and immigration fees.
- **Temporary migrants are excluded.** Students, working-holiday makers and work-visa holders pay tax with limited access to benefits and NZ Super, so they are very likely strongly positive. Including them would raise the overall migrant figure.
- **Average-cost treatment of public goods is the conservative default.** If defence and debt interest do not grow with population, every type looks better: the "marginal cost" scenario adds about $27k per person.
- **The migrant multipliers are the weakest link.** They come from Australia's administrative data, checked against one NZ aggregate. NZ-specific estimates would settle this:
  - MBIE's IDI-based Parent-category fiscal study;
  - IDI earnings by visa type and years since residence.

  Both sit on sites that block automated download (mbie.govt.nz and treasury.govt.nz use bot protection). Reading them in a browser and adding their figures is the obvious next refinement.
- **Refugee and Parent intake are policy choices with non-fiscal aims.** Humanitarian protection and family reunification exist for reasons other than revenue. The point of the map is that their fiscal cost is bounded and predictable. Together they were about 5% of approvals in this period.

## Files

| File | Content |
|---|---|
| `results/npv_grid_all_scenarios.csv` | NPV for each type × age at arrival (0–80) × scenario |
| `results/scenarios.csv` | NPV at selected ages and the last positive age, by scenario and type |
| `results/scenario_cohort_summary.csv` | Approval-weighted means and share in negative cells, by scenario |
| `results/cohort_by_type_age_central.csv` | Approvals and mean NPV by type × age band |
| `results/parent_nzs_rule.csv`, `results/parent_approvals_by_year.csv` | Parent-category analysis |
| `results/validation_tax_share.csv`, `results/annual_stock_contribution_2013.csv` | Checks against Treasury and BERL |
| `results/annual_net_by_age_nz.csv` | Annual net contribution by single year of age, NZ average |
| `results/run_log.txt` | Full console output of the model run |
