# Test I: Does immigration trigger a political backlash where migrants arrive? (11 Dec 2026)

**Question:** In Denmark and Austria, areas that received more refugees or immigrants swung toward anti-immigration parties. Did NZ First, the party most associated with cutting immigration, gain more in electorates that received more migrants?

**Short answer:** No clear local NZ First vote response detected. Vote share is not a direct measure of attitudes to immigration, and predicted exposure fails its census validation for 2020–23 (section 1).
- **NZ First gained least where the most migrants arrived.** Between 2020 and 2023 its vote rose 5.7 points in the third of electorates with the fewest predicted arrivals, but only 1.6 points in the third with the most. The same pattern holds in 2014→2017, when NZ First fell nationally.
- **This doesn't separate new arrivals from existing communities.** The places that got the most new migrants are the places that already had the most migrants (correlation 0.97). Holding the 2013 migrant population fixed, new arrivals have **no detectable effect** either way. The 95% intervals run from about −0.2 to +0.3 points per extra arrival per 100 residents.
- **What the evidence does show:** NZ First's vote grew least in electorates that already had large migrant communities, before any new arrivals are counted.
- **For your hypothesis:** this isn't an economic test. But a common objection is that "even if it pays, it causes a political backlash", and NZ's electorate vote data show no sign of it locally, with upper bounds of about +0.3 points per arrival per 100. Attitudes and national politics are not measured.

![Test I](fig_nzfirst_vs_arrivals.png)

## 1. Data and design

- **Votes:** Electoral Commission party votes by electorate, including special votes, for 2014, 2017, 2020 and 2023.
- **Fixed boundaries:** I compare elections only within the same boundary set:
  - 2014 → 2017 on the 2014 boundaries (64 general electorates);
  - 2020 → 2023 on the 2020 boundaries (65 general electorates).

  Māori electorates are left out because they overlap the general ones.
- **Migrant exposure:** predicted non-NZ migrant arrivals between the two elections, per 100 residents. This is the same idea as Test A, but at a much finer level:
  - Each of about 2,300 small areas (SA2) gets a share of national arrivals from each world region. The share equals its share of NZ's 2013 population born in that region (census birthplace from Stats NZ's public map service).
  - Small areas are then added up into electorates using Stats NZ's electorate boundaries.
- **Outcome:** change in party-vote share, in points.
- **Controls:**
  - Auckland;
  - the party's starting share in that electorate;
  - growth in the NZ-born population (from the census);
  - in the key check, the 2013 overseas-born share itself.

  Estimates are weighted by votes, with robust standard errors.
- **Exposure check:**
  - For 2014–17, predicted arrivals line up with the census rise in overseas-born residents (correlation 0.56).
  - For 2020–23 they don't (−0.22). The March 2023 census came after the COVID departures and before most of the surge, so the census can't confirm the 2020–23 exposure, and that period relies on predicted arrivals alone, as Test A did.
  - With the Auckland control added, the census-based first stage is too weak to use (F = 1–2), so I report reduced forms.

## 2. Results

**Change in NZ First vote (points) per extra predicted arrival per 100 residents** (`results/estimates.csv`)

| Specification | 2014 → 2017 | 2020 → 2023 |
|---|---|---|
| No controls | +0.01 (0.02) | −0.35 (0.04) |
| Auckland + starting share | **−0.12** (0.05) | **−0.20** (0.05) |
| + NZ-born population growth | −0.09 (0.06) | −0.14 (0.06) |
| Unweighted | −0.12 (0.05) | −0.18 (0.05) |
| Outside Auckland only | −0.28 (0.08) | −0.52 (0.06) |
| **+ 2013 overseas-born share (new arrivals vs existing communities)** | **+0.08** (0.10) | **+0.07** (0.14) |
| *…the 2013 overseas-born share itself, per point* | *−0.09* (0.05) | *−0.13* (0.06) |

Standard errors are in brackets.

**In plain numbers** (vote-weighted NZ First share, %; `results/exposure_thirds.csv`)

| Electorates by predicted arrivals | Arrivals per 100 residents | NZ First 2014 → 2017 | Arrivals per 100 residents | NZ First 2020 → 2023 |
|---|---|---|---|---|
| Fewest third | 3.1 | 10.1 → 9.0 | 2.5 | 3.0 → **8.7** |
| Middle third | 5.7 | 8.8 → 7.1 | 4.8 | 2.5 → 6.0 |
| Most third | 12.1 | 6.1 → 4.9 | 11.4 | 2.0 → **3.6** |

**Other parties** (Auckland + starting-share controls):
- **NZ First plus small conservative and fringe-right parties:**
  - −0.09 in 2014–17 and −0.19 in 2020–23 per extra arrival per 100 residents;
  - +0.12 and +0.22 with the 2013 overseas-born share held fixed, neither significant. That is a faint hint that some voters in the most-exposed places moved toward the fringe parties.
- **National + ACT:**
  - roughly no relationship in 2014–17;
  - +0.27 in 2020–23. That mainly reflects Auckland's Asian-heavy electorates swinging back to National after Labour's 2020 landslide.
- **Labour + Greens:** no clear relationship.

## 3. What this means

- **There's no evidence that where migrants arrive, voters turn against immigration.** This matches much of the research on "contact": hostility tends to be strongest where people have little day-to-day contact with migrants, and weaker where migrants are part of the community. The European backlash studies mostly concern sudden refugee arrivals in places with no previous migrant population, which is a different situation from NZ's steady skilled and family inflow.
- **Political cost is national, not local.** NZ First's 2023 recovery happened everywhere, but most of all where migrants were scarce. Any political cost of immigration appears to come from national debate and from places that see little of it, not from places dealing with arrivals.

## 4. Caveats

- **This test can't tell new arrivals from established migrant communities** (correlation 0.97). An electorate-level design can't fix that; it would need individual survey data, such as the NZ Election Study.
- **Composition:** migrants who have been here a year or more can vote, and few vote NZ First. This mechanically lowers NZ First's share where they live. New arrivals between two elections are too few to explain the size of the effect, but the existing migrant population does part of the work.
- **Urban–provincial divide:** the most-exposed electorates are mostly in Auckland, and NZ First's base is provincial. The Auckland control and the outside-Auckland run (where the relationship is even more negative) help, but don't remove this completely.
- **2026 isn't covered.** The 2023–26 surge period is the cleanest test. Its voting-place results aren't published yet, and the electorate boundaries changed in 2025. `build_exposure.py` already computes predicted arrivals for 2023–26, and Stats NZ's 2025 electorate boundaries are available, so this can be added once the results by voting place are out.

## Files

- `build_exposure.py`:
  - inputs: census birthplace by SA2, SA2 centroids, electorate and district boundaries, and national arrivals by region;
  - outputs: `data/sa2_exposure.csv` and `data/electorate_exposure.csv`.
- `models.py`: estimates, outputs `results/estimates.csv`, `electorate_panel.csv`, `exposure_thirds.csv` and `run_log.txt`.
- `charts.py`: draws `fig_nzfirst_vs_arrivals.png`.
