# Test G: Does Australian demand make New Zealanders train more? ("brain gain", 11 Dec 2026)

**Question:** The "brain gain" argument says that the chance to emigrate pushes people at home to train more. If enough of them stay, the sending country ends up with *more* skilled people, not fewer. The best-known case is Philippine nurses: US demand raised nursing enrolments by more than the number who left. New Zealanders can work in Australia with no visa, so if brain gain happens anywhere it should happen here. Do more New Zealanders enrol in a field when Australia is hiring in the matching occupations?

**Short answer:** Barely, and not detectably.
- **The estimate:** a 10% rise in Australian job ads for a field's occupations is followed by about a **1%** rise in NZ domestic enrolments in that field the next year.
- **How precise it is:** the 95% interval runs from −0.3% to +3%, so large responses are ruled out.
- **The placebo** (next year's Australian job ads) is zero.
- **The 2021–22 hiring boom:** Australian job ads rose 20–180% depending on the occupation. NZ enrolment changes across 46 fields were uncorrelated with those rises (correlation 0.01).
- **For your hypothesis:** NZ shouldn't count on emigration paying for itself through extra training. The skills New Zealanders take to Australia have to be replaced some other way, and immigration is the main one (see Test H).

![Test G](fig_brain_gain.png)

## 1. Data and design

- **NZ training:**
  - Domestic students enrolled at tertiary providers, by predominant narrow field of study (NZSCED, 46 fields with a clear occupation match), all levels, 2016–2025. Source: Education Counts, table FOS_ENR.2.
  - Apprentices by narrow field, 2016–2025 (Education Counts ITP.15).
  - Only 2016–2025 is published on the current field definition.
- **Australian demand:** Jobs and Skills Australia's Internet Vacancy Index, by ANZSCO 4-digit occupation, national, monthly from 2006.
  - Each field is matched to the occupations it trains for. For example, Nursing → registered nurses, midwives, nurse managers and enrolled nurses; Building → carpenters, plumbers, bricklayers, tilers, plasterers and construction managers.
  - The full crosswalk is in `brain_gain.py`.
- **Timing:** enrolments in year *t* are compared with the average of Australian job ads over calendar year *t*−1, because students choose a course before they enrol.
- **Comparison:** field fixed effects absorb each field's size, and year fixed effects absorb anything that hit all fields at once:
  - NZ's business cycle;
  - the COVID border closure;
  - fees-free study;
  - shifts in total enrolment.

  What's left is whether a field grew *relative to other fields* when Australia was hiring *relatively more* in its occupations. Standard errors are clustered by field.

## 2. Results

**Elasticity of NZ domestic enrolments to Australian job ads the year before** (`results/estimates.csv`)

| Specification | Estimate | 95% CI | Fields |
|---|---|---|---|
| All fields | **+0.14** | −0.03 to +0.30 | 46 |
| Weighted by field size | +0.06 | −0.08 to +0.19 | 46 |
| With field-specific trends | +0.11 | −0.03 to +0.25 | 46 |
| Fields with 1,000+ students | +0.12 | −0.06 to +0.30 | 41 |
| Same-year job ads | +0.10 | −0.03 to +0.23 | 46 |
| Trade fields only | +0.30 | −0.15 to +0.75 | 13 |
| Non-trade fields only | +0.12 | −0.06 to +0.30 | 33 |
| *Placebo: next year's job ads (with last year's)* | *−0.02* | *−0.14 to +0.11* | 46 |
| Apprentices (trade fields) | −0.62 | −1.78 to +0.54 | 29 |
| *Comparison: international students in NZ* | *+0.27* | *+0.04 to +0.49* | 46 |

- **Every enrolment estimate is small, positive and not significant.** The largest plausible response, at the top of the interval, is about 3% more NZ students for a 10% rise in Australian job ads.
- **To put that in scale:** registered-nurse ads in Australia roughly doubled between 2018 and 2022 (+75 log points). The central estimate implies NZ nursing enrolments would rise about 10% after that; the actual rise was 8%. Teacher education fell 20% while Australian teacher ads more than doubled.
- **The placebo is zero,** so the small positive estimates aren't just fields that were already trending up.
- **The apprentice estimate is noisy and confounded.** Free trades training (the Targeted Training and Apprenticeship Fund, July 2020–2022) affected some trade fields far more than others.
- **International students in NZ respond more than domestic ones.** That fits NZ study being partly a route into the trans-Tasman labour market for foreign students. With 46 fields and COVID-era swings in international enrolment, though, I wouldn't lean on it.

## 3. What this means

- **The brain-gain mechanism is weak in NZ.** Australia's hiring boom was huge and occupation-specific, but it didn't redirect New Zealanders' study choices.
  - One explanation is that New Zealanders choose fields based on NZ wages and interests and treat Australia as a later option.
  - Another is that open access to Australia's labour market is a constant, not news, so a hiring spike there changes little.
  - This contrasts with the Philippines, where a US visa for nurses was a scarce, life-changing prize tied to one qualification.
- **Together with Test H:** each person NZ loses to Australia costs about $83k in net fiscal value. This test finds no offsetting surge in home-grown training, so the replacement comes mainly from immigration.

## 4. Caveats

- **Short panel.** Ten years (2016–2025), including COVID. Estimates are imprecise, but the intervals still rule out large effects.
- **NZ demand in the same occupations isn't controlled for.** When Australia and NZ both want more nurses at once, the estimate picks up NZ demand too, which would push it *up*. That makes the small estimate more likely an upper bound than an underestimate.
- **The field-to-occupation crosswalk is hand-built and coarse.** Errors in it would push estimates toward zero. Field-specific trends and the size-weighted version give similar answers.
- **Enrolments aren't completions,** and they don't show whether the extra students later leave. Graduate outcomes by field and destination would need the IDI.
- **Only the training response is measured.** Other parts of brain gain aren't covered, such as returners bringing skills back (which Test H prices only as a scenario).

## Files

- `brain_gain.py`: builds `data/field_panel.csv` and the estimates. Outputs `results/estimates.csv`, `long_difference_2019_2023.csv` and `run_log.txt`.
- `charts.py`: draws `fig_brain_gain.png`.
