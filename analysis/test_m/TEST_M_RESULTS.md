# Test M: Do locals move up when migrants arrive? (11 Dec 2026)

**Question:** When migrants take lower-skilled jobs, do locals move into better ones? In Denmark, refugee arrivals moved low-skilled locals into less manual work (Foged & Peri 2016).

**Short answer:** It can't be answered cleanly with public NZ data.
- **What would be needed:** occupation by birthplace, by district, over time. No public table has that.
- **The closest substitute** is census qualifications by ethnic group and district, for 2013, 2018 and 2023.
- **That gives mixed signals.** In districts with more predicted migrant arrivals:
  - European residents gained degrees faster: +0.15 points per arrival per 100 residents, or about +1.8 points more in the most-exposed third of districts.
  - But the share with **no qualification also rose** there, in every ethnic group.
  - Māori and Pacific residents show no gain in degrees.
- **Why it can't be read as locals moving up:**
  - The European rise in degrees partly reflects European-born *migrants*: UK, South African and other degree holders cluster in the same districts.
  - The rise in "no qualification" in every group fits known problems with the 2018 and 2023 census data. There was more non-response and more filling-in from administrative records, especially in migrant-heavy districts.
- **For your hypothesis:** there's no evidence either way. Test B's finding that locals' jobs weren't displaced remains the best evidence on this question.

![Test M](fig_qualifications.png)

## 1. Data and design

- **Qualifications:** highest qualification of people aged 15+, by ethnic group and district, censuses 2013/2018/2023 (Stats NZ via figure.nz). Three outcomes, in percentage points of people with a stated qualification:
  - bachelor's degree or higher;
  - post-school qualification (level 4 and above);
  - no qualification.
- **Why ethnic groups stand in for "locals":** Māori are almost all NZ-born, and most Europeans are. Asian residents, about three-quarters overseas-born, are included for contrast.
- **Exposure:** predicted non-NZ arrivals per 100 residents over each period between censuses, from Test A's shift-share.
- **Design:** changes 2013→2018 and 2018→2023 are stacked, with a period effect. Estimates are weighted by group size, with standard errors clustered by district. Variants control for the starting 2013 share (catch-up) or drop Auckland.

## 2. Results (`results/estimates.csv`)

**Points per extra predicted arrival per 100 residents, controlling for the starting share:**

| Group | Degree | Post-school (level 4+) | No qualification |
|---|---|---|---|
| European | **+0.15** (0.03) | +0.04 (0.03) | **+0.10** (0.03) |
| Māori | −0.03 (0.03) | −0.26 (0.05) | +0.28 (0.06) |
| Pacific Peoples | +0.03 (0.02) | −0.15 (0.04) | +0.31 (0.05) |
| Asian | +0.05 (0.06) | −0.05 (0.06) | +0.16 (0.05) |

Using *recorded* arrivals for 2018–23 instead, the European degree effect disappears: +0.02 (SE 0.02).

**European residents by thirds of districts:**

| Districts | Degree share change, 2013→2018 | Degree share change, 2018→2023 |
|---|---|---|
| Fewest arrivals | +2.7 | +1.8 |
| Middle | +3.3 | +2.3 |
| Most arrivals | +4.5 | +2.6 |

## 3. What this means

- **No clean measure of locals moving up.** The share with no qualification rising for *every* group in exposed districts, including Asian residents, who are mostly migrants themselves, points to how the census data were collected rather than to real change. In 2018 Stats NZ imputed qualifications for a large share of people from administrative records, and coverage was worst in Auckland and among Māori and Pacific people.
- **The European degree gain doesn't survive** the switch to recorded arrivals. It also mixes NZ-born and migrant Europeans.
- **A proper test needs occupation by birthplace over time.** That's available in the IDI, or in Stats NZ census tables by request, by district for 2013/2018/2023.

## 4. Caveats

- Qualifications aren't occupations. People can move to better jobs without gaining new qualifications.
- Ethnic groups are only a rough stand-in for "locals".
- The 2018 census had a 90% response rate (83% for some groups), with gaps filled from administrative data. Comparisons with 2013 and 2023 therefore have breaks.

## Files

- `upgrading.py` produces `results/estimates.csv`, `long_differences.csv`, `european_thirds.csv` and `run_log.txt`.
- The chart is drawn by `../charts_jkmn.py`.
