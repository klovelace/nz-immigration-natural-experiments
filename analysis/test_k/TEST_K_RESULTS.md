# Test K: Do migrants start firms? (11 Dec 2026)

**Question:** Skilled migrants are often credited with starting businesses and boosting innovation. Do districts that receive more migrants see more new businesses?

**Short answer:** No effect on business formation detected beyond population scaling, but the interval (−1.5% to +2.4% per arrival per 100) is compatible with sizeable positive or negative effects. The point estimate is roughly **in proportion to the people migrants add, not more**.
- **Overall:** one extra arrival per 100 residents (about +1% population) raises new business locations by about **+0.5%** (95% CI −1.5% to +2.4%). That is in line with the +1% expected if new businesses simply scale with population. The interval rules out a large entrepreneurial boost.
- **By industry:** the new businesses are in **transport and delivery (+10%), accommodation and food (+6%) and administrative services (+4%)**. There are **fewer** new professional and technical firms (−3%, not quite significant).
- **What this can't test:** the innovation half of the hypothesis (patents, R&D, high-growth firms) needs firm-level data in Stats NZ's secure research data system (the IDI).
- **For your hypothesis:** migrants aren't a drain on business formation, but there's no sign of the startup dividend sometimes claimed. In NZ they mainly start small service businesses.

![Test K](fig_firms.png)

## 1. Data and design

- **Outcome:** births of "geographic units" (new business locations) by district, industry and year ended February, 2001–2025. Source: Stats NZ business demography, via figure.nz. Only economically significant businesses are counted (roughly, GST turnover over $30k or with employees), so very small sole traders may be missed.
- **Exposure:** Test A's district panel (66 districts):
  - recorded non-NZ arrivals per 100 residents, 2015–24, scaled to national totals;
  - instrumented with predicted arrivals, i.e. each district's 2013 share of residents from each origin × national arrivals from that origin. First-stage F = 47.
- **Comparison:** district and year fixed effects, so each district is compared with others in the same year. Standard errors are clustered by district.
- **Benchmark:** if business formation just scales with population, the coefficient should be about +1% per arrival per 100 residents, or less, since many arrivals leave again.

## 2. Results (`results/estimates.csv`)

| Specification | % change in new business locations per extra arrival per 100 residents | SE |
|---|---|---|
| **2SLS, arrivals instrumented (2015–24)** | **+0.45** | 1.00 |
| OLS, recorded arrivals (2015–24) | +0.73 | 0.50 |
| Reduced form, predicted arrivals (2010–25) | +2.2 | 2.8 |
| …weighted by population | +0.6 | 0.7 |
| …excluding Auckland and Queenstown-Lakes | −1.3 | 2.9 |
| Employees in new business locations (reduced form) | +8.1 | 5.5 |

**By industry (2SLS):**

| Industry | Estimate (%) | SE |
|---|---|---|
| Transport, postal and warehousing | **+10.4** | 3.1 |
| Accommodation and food | **+5.6** | 2.7 |
| Administrative and support | +4.4 | 2.4 |
| Health care and social assistance | +2.1 | 1.9 |
| Construction | +0.7 | 2.1 |
| Agriculture, forestry and fishing | 0.0 | 1.8 |
| Manufacturing | −0.7 | 2.5 |
| Rental, hiring and real estate | −1.1 | 1.9 |
| Retail trade | −1.1 | 2.5 |
| Professional, scientific and technical | −3.1 | 2.0 |

**Border shock (long differences in log new business locations against 2015–19 predicted exposure):**
- 2019→2022, closure: −2.0% per arrival per 100 (SE 3.1);
- 2022→2025, reopening: +4.9% (SE 8.3).

Both are imprecise and neither is significant.

## 3. What this means

- **Small service firms:** the pattern of new businesses fits migrants, and the extra demand they bring, feeding small service businesses: courier and rideshare drivers registering as businesses, cafés and restaurants, cleaning and labour-hire firms.
- **No high-skill startup surge:** professional and technical start-ups don't rise. If anything they fall slightly where migrants arrive, perhaps because skilled migrants usually come in as employees of existing firms.
- **Matches overseas evidence:** this agrees with the US H-1B visa lotteries, where firms that won extra visas didn't patent more (Doran, Gelber & Isen 2022). It does not rule out a few high-impact migrant founders, which district totals can't see.

## 4. Caveats

- **Who started the firm isn't known.** New businesses are counted by location, so a positive effect could reflect locals responding to migrant demand rather than migrant founders.
- **Small firms are missed.** The economic-significance threshold drops the smallest sole traders, where migrant self-employment may be concentrated.
- **District-by-industry counts are noisy.** Stats NZ warns that the business register is not designed for fine regional-by-industry detail.
- **Year ended February:** the data year runs from March to February, and the arrivals data use the same year, so the two line up.

## Files

- `firms.py` produces `results/estimates.csv`, `long_differences.csv`, `long_diff_*.csv`, `national_births.csv` and `run_log.txt`.
- The chart is drawn by `../charts_jkmn.py`.
