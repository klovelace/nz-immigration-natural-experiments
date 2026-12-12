# Test R: Instruments from the literature review (11 Dec 2026)

**Status:** exploratory. Builds the top two candidates from [`LITERATURE_INSTRUMENTS.md`](../LITERATURE_INSTRUMENTS.md).

**Question:** Test D's GDP-per-person estimate rests on Australian unemployment, and Test Q's alternatives fell short. Do the two instruments the literature review ranked highest identify the same effect?

**Short answer:** No. Neither is usable, and Test D stays **unresolved**. Both failures are informative, though.
- **A leave-out outflow push (Burchardi, Chaney & Hassan style).** This measures how many people left NZ's source countries for 14 *other* rich countries each year.
  - The raw index does track NZ's inflows: annual changes correlate 0.69 with the next year's change in NZ net migration.
  - **But the correlation comes from the common rich-world intake cycle, not from origin push.** Those countries' *total* intake of all nationalities correlates even more closely (0.80; 0.65 without the COVID years).
  - **Once that common cycle is removed, the push goes the wrong way.** When NZ's source countries send relatively more emigrants elsewhere, NZ gets *fewer* (first stage −4 to −7, F 2–5). This looks like rich countries competing for the same migrants, not a supply shock to NZ.
  - So the variation that moves NZ's inflows is the global demand for migrants, which also moves NZ's economy. The exclusion restriction fails for the same reason it is in doubt for Test D.
- **Australian rule changes for NZ citizens (2001, 2016, 2023).**
  - **2001 (welfare cut for new arrivals):** NZ-citizen departures to Australia fell from 32,500 in 2001 to 22,000 in 2002. Net migration was 1.0% of the working-age population higher in 2001–02 than unemployment in both countries predicts. Most of that, though, came from non-NZ arrivals (the student boom), not New Zealanders.
  - **2016 (residence pathway):** went the wrong way. Net migration was *higher*, not lower, in 2016–17.
  - **2023 (citizenship after four years):** NZ-citizen net migration was 0.34% of the working-age population *lower* than predicted (se 0.13), as expected. But this coincides with NZ's recession.
  - **As instruments:** pooled, they are far too weak (F 0.05–1.7). Used separately (F 6–29), the weak-instrument-robust test rejects every value. The three changes don't imply a common effect. Added to Australian unemployment, the point estimates barely move, but the test again rejects every value for GDP per person.
- **For your hypothesis:** this closes off the two strongest public-data routes the review found. The "GDP per person" leg can't be settled with national time series. The remaining routes need the IDI (firm and person outcomes) or are benchmarks, not instruments (cross-country gravity IVs, the RBNZ's sign-restricted VAR).

![Test R](fig_new_instruments.png)

## 1. Leave-out outflow push

**Design** (`leaveout_push.py`):
- **Emigration by origin.** O_c,t = inflows of citizens of country c into 14 OECD destinations with complete nationality detail for 2000–24: Austria, Canada, Germany, Denmark, Finland, France, Netherlands, Norway, Sweden, the US, Luxembourg, Korea, Hungary and Iceland. Source: OECD International Migration Database, measure B11 (inflows of foreign population by nationality).
  - NZ and Australia are excluded as destinations. Flows into a country by its own citizens are dropped.
  - The UK is not in the set: its nationality detail starts only in 2012 (complete from 2020).
- **Predicted arrivals.** pred_t = Σ_c A_c × O_c,t ÷ mean(O_c,2000–04), as % of NZ's 2004 working-age population.
  - A_c = NZ's average annual non-NZ-citizen arrivals from c in 2002–06, by country of last residence. Australia and "not stated" excluded.
  - Origins need at least 200 emigrants a year to the 14 destinations in 2000–04. 151 origins qualify, covering 95% of the base arrivals. Largest: UK 20%, China 15%, Korea 8%, India 8%, South Africa 6%, Fiji 5%, US 5%.
  - Country of last residence (NZ data) is matched to nationality (OECD data). For most origins these coincide; for the UK they don't fully.
- **Relative version.** Each origin's ratio is divided by the destinations' total-intake ratio T_t ÷ mean(T_2000–04). This removes the common "pull" of the 14 destinations, the main threat to exclusion.
- **Excluding top export markets.** Drops China, the US, Japan, Korea and the UK as origins.
- **Estimator.** Test Q's local-projection IV (`push_iv.lp`): annual index placed at Q3 and interpolated, lag 4 or 8 quarters, 2002–26, 84–90 quarterly observations.

**Annual diagnostic.** Correlation of annual changes with the change in NZ's net migration the next year (`results/leaveout_push_log.txt`):

| Index | All years | Excl. 2019–22 |
|---|---|---|
| Leave-out push (raw) | +0.69 | +0.51 |
| Destinations' total intake | +0.80 | +0.65 |
| Relative push (raw ÷ intake) | −0.48 | −0.21 |

**IV results,** % change per 1% of population added (`results/leaveout_push_estimates.csv`):

| Specification (8 quarters unless stated) | GDP per person | GDP per hour | First stage | F |
|---|---|---|---|---|
| Raw push, lag 4 | +20.6 (se 81) | +0.5 | +0.44 | 0.1 |
| Raw push, AU unemployment controlled | −3.3 (se 3.5) | −5.0 | −1.40 | 0.9 |
| Relative push, lag 4 | +0.5 [AR −0.1, 4.2] | −1.1 [−6.6, 0.2] | **−7.3** | 4.6 |
| Relative push, AU controlled | +0.0 (unbounded) | −0.8 | **−5.8** | 3.0 |
| Relative push, lag 8, AU controlled | +1.2 [0.6, unbounded] | +0.5 | **−4.3** | 3.6 |
| Relative, excl. export markets, AU controlled | +5.6 (se 15) | n/a | −1.1 | 0.2 |
| Relative push + AU unemployment | +1.3 [0.8, 2.1] | −1.4 [−2.5, −1.0] | | 25 |
| Test D baseline, same sample | +1.6 [0.9, 3.2] | −1.6 [−2.6, −1.1] | +1.05 | 26 |

- **No specification has the expected positive first stage with useful strength.** The raw push has the right sign only without controls, where F is 0.1.
- **The relative push's negative first stage is the main finding.** A positive origin shock (more people leaving) should raise NZ's inflows. It lowers them, relative to the common cycle. Two readings fit:
  - **Destination competition:** when the rich world is absorbing more migrants from NZ's source countries, those migrants are going elsewhere.
  - **Composition of the intake cycle:** the 2015–16 and 2022–23 surges in European intake were refugees from origins that rarely come to NZ (Syria, Afghanistan, Ukraine). That inflates the denominator.
  - Either way, it is not a push.
- **Combined with Australian unemployment,** the result is essentially Test D's, because Australian unemployment does all the work.

## 2. Australian rule changes for NZ citizens

**Design** (`tasman_policy.py`). Quarterly net migration starts only in 2001, so this uses Test D's annual panel (1980–2025; permanent and long-term migration to 2000, outcomes-based after).

| Announcement | Change | Expected effect on NZ net migration |
|---|---|---|
| 26 Feb 2001 | NZ citizens arriving after this date lose most Australian social security and the automatic path to permanent residence | + (fewer leave) |
| 19 Feb 2016 | Pathway to permanent residence for NZ citizens who arrived 2001–16 (opened July 2017) | − (fewer return) |
| 22 Apr 2023 | Direct Australian citizenship after four years (from 1 July 2023) | − (more leave) |

The instrument is the signed two-year window starting in each announcement year.

**(a) Shifts in net migration** during each window, beyond what Australian and NZ unemployment, lagged migration, a trend and COVID predict. Sign-adjusted, so positive means in the expected direction; % of working-age population a year (`results/tasman_policy_shifts.csv`):

| Change | NZ citizens | All migrants |
|---|---|---|
| 2001 | +0.18 (se 0.11) | **+0.99 (0.23)** |
| 2016 | −0.17 (0.14) | −0.45 (0.31) |
| 2023 | **+0.34 (0.13)** | −0.83 (0.67) |

- **2001:** NZ-citizen departures to Australia dropped by a third, from 32,500 to 22,000 (figure.nz PLT series). The shift in *total* net migration is large, but most of it is non-NZ arrivals in the 2002–03 student boom. That makes it a poor instrument for total migration.
- **2016:** wrong sign for both.
- **2023:** NZ citizens left in larger numbers than the cycle predicts (net −1.0% a year in 2023–24). But total net migration was dominated by the post-border non-NZ surge, and the window coincides with NZ's recession.

**(b) As instruments** for cumulative net migration in Test D's annual long-difference IV (k = 2 and 3 years, 1988–2024, 33–37 observations; `results/tasman_policy_estimates.csv`):

| Specification (k = 3) | GDP per person | GDP per hour | F |
|---|---|---|---|
| All three (one signed instrument), AU unemployment controlled | +12 (se 27) | +4.1 (se 10) | 0.2 |
| Each separately (3 instruments), AU controlled | +0.7; **AR set empty** | −0.4; **empty** | 13 |
| 2001 and 2016 only, AU controlled | +4.1 (se 3.9) | +1.8 (se 2.3) | 0.8 |
| All three + Australian unemployment | +1.0; **empty** | −2.6 [−15, −1.9] | 5.4 |
| Test D annual baseline | +0.8 [−1.1, 2.3] | −3.0 [−15, −2.0] | 10 |

- **Pooled, the policy window is far too weak.** Three events in 35 years, one with the wrong sign.
- **Separately, the overidentification test rejects every value.** The three changes move migration in ways that imply different effects on GDP. That is what you'd expect if 2001 picks up the student boom and 2023 the recession.
- **Annual design note:** Test D's own annual baseline has a positive but insignificant effect on GDP per person (+0.8 [−1.1, 2.3]). Test D's significant result comes from the quarterly design.

## 3. What this rules out, and what is left

- **Ruled out with public data:** origin push (Tests Q and R), the border closure (Test Q), and Australian rule changes (Test R) as clean, independent instruments for NZ's national migration.
- **What the push exercise shows:** NZ's inflows move with how many migrants the rich world as a whole is taking in. Any instrument built on that shares Test D's exclusion problem, because world demand for migrants rises with the world economy, which also drives NZ's.
- **Still open** (from the literature review):
  - Narrative origin-crisis event studies (Fiji, Ireland and the UK after 2008, South Africa, Hong Kong). These identify the effect of specific waves, not a national IV.
  - Shift-share fixes for the local tests: lagged-inflow controls, Rotemberg weights, AKM standard errors.
  - IDI-based designs (visa lotteries, refugee placement, firm-level effects).
  - Benchmarks: cross-country gravity IV; replication of the RBNZ's sign-restricted VAR.

## Files

| File | Contents |
|---|---|
| `leaveout_push.py` | Builds the leave-out and relative push indices; diagnostics; LP-IV |
| `tasman_policy.py` | Policy windows; shifts in net migration; annual IV |
| `results/leaveout_push_annual.csv`, `_quarterly.csv` | Indices |
| `results/leaveout_push_estimates.csv`, `_log.txt` | All specifications, h = 4, 8, 12 |
| `results/tasman_policy_shifts.csv`, `_estimates.csv`, `_log.txt` | Shifts; all specifications, k = 2, 3 |
| `fig_new_instruments.png` | Chart (from `analysis/charts_r.py`) |
| `raw/oecd_imd/oecd_imd_inflows_by_citizenship_B11.csv` | OECD inflows by nationality, all OECD destinations, 1995–2024 (10.7 MB) |
| `raw/oecd_imd/oecd_area_codes.csv` | OECD area codes and English names, from the dataflow structure |
