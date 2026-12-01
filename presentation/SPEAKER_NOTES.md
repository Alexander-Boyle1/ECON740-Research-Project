# Speaker notes (about 15 minutes)

Build the slides with `latexmk -pdf slides.tex` in this folder (figures come from `../figures`).
Every estimate and standard error on the slides comes from `36_presentation_numbers.Rmd`
(`Final Data/results_presentation.csv`). The slides are short on purpose: the explanations below are what you say.

| # | Slide | Time |
|---|---|---|
| 1 | Title | 0:10 |
| 2 | The ocean is getting hotter, fast | 0:45 [0:55] |
| 3 | Research questions | 0:30 [1:25] |
| 4 | Literature: climate econometrics | 0:50 [2:15] |
| 5 | Literature: oceans, fisheries and food | 0:50 [3:05] |
| 6 | Contribution | 0:35 [3:40] |
| 7 | Data | 0:30 [4:10] |
| 8 | Variables | 0:40 [4:50] |
| 9 | Identification: the problem | 0:45 [5:35] |
| 10 | Identification: El Nino decides which years are hot | 0:40 [6:15] |
| 11 | The instrument: a Bartik shift-share | 0:50 [7:05] |
| 12 | Assumption 1: relevance | 0:35 [7:40] |
| 13 | Assumption 2: exclusion | 0:50 [8:30] |
| 14 | Result 1: heat cuts coastal catch | 0:55 [9:25] |
| 15 | Result 2: faster-warming coasts lost more | 0:45 [10:10] |
| 16 | Result 3: national food security is protected | 0:35 [10:45] |
| 17 | Mechanism: heat reduces fish on reefs | 0:45 [11:30] |
| 18 | Robustness (1): the estimate holds | 0:40 [12:10] |
| 19 | Robustness (2): where it weakens | 0:45 [12:55] |
| 20 | Limitations | 0:35 [13:30] |
| 21 | Conclusion | 0:40 [14:10] |
| 22 | Thank you | |

## What to say

**2. The ocean is getting hotter, fast.** In the 1980s tropical coasts had about 15 heatwave days a year; recently over 100. The spikes are El Nino years (1998, 2010, 2016, 2023), which is the variation I use. Heat bleaches coral, and reefs are where most small-scale tropical fishing happens.

**3. Research questions.** Four questions. The first is the main causal one. The second asks whether it is a one-year shock or a lasting decline. The third asks whether it reaches national food supply. The fourth asks whether heat reduces the fish themselves on reefs.

**4. Literature: climate econometrics.** Deschênes and Greenstone use year-to-year weather shocks in US counties to estimate effects on agricultural profits: weather as a natural experiment. Dell, Jones and Olken do the same across 125 countries: a 1°C hotter year lowers GDP per capita growth by about 1.3 percentage points in poor countries. Burke and Emerick compare one-year and 20-year effects of heat on US corn yields and find similar losses, so little adaptation: that is my long-run comparison. Hsiang, Meng and Cane show El Nino years double civil-conflict risk in countries El Nino affects: the same "El Nino times exposure" idea I use. Bartik and Borusyak, Hull and Jaravel give the econometrics of this shift-share design.

**5. Literature: oceans, fisheries and food.** Free et al. show warming has already cut the maximum sustainable yield of 235 fish stocks by about 4%. Cheung et al. use ocean models to predict that heatwaves cut fish biomass and catch potential beyond slow warming, especially in the tropics; I measure this in real catch data. Smith et al. review fishery and aquaculture losses from heatwaves, event by event. Golden et al. show why it matters: falling catch puts about 845 million people at risk of nutrient deficiencies. Burgess and Donaldson show railroads in colonial India weakened the link from bad rainfall to famine: trade as insurance, which is what I find for food security.

**6. Contribution.** The main contribution is a quasi-experimental, multi-country estimate of how marine heatwaves affect tropical coastal catch; most fisheries evidence is from models or single events. Two supporting pieces. First, I follow the shock from catch to trade, diets and prices. Second, a new data source: studies of fisheries usually only use catch, which mixes up how many fish there are with how much people fish and report. I pair it with divers' fish counts from reef surveys, which measure the fish directly. The method itself is not new: I apply the established El Nino shift-share design to fisheries.

**7. Data.** Three groups. Heat and instrument: daily satellite sea temperature turned into heatwave days, and the El Nino index. Outcomes: FAO catch by species group, and the food-security outcomes from the FAO Food Balance Sheets and price indices. Controls and mechanism: rain, cyclones, waves and upwelling; satellite plankton; coral bleaching and divers' fish counts.

**8. Variables.** A heatwave day is any day in a heatwave: a run of at least five days when the sea is hotter than 90% of past days at that place and time of year (Hobday et al. 2016, 1982–2011 baseline). All days of the run count, from day one. I count these at about 17,000 coastal points and average them by country and year. HWdays is that number divided by 30, so the effect is per 30 extra heatwave days, about one extra month, in a year. Catch is tonnes landed, in logs, so coefficients are roughly percent changes. Coastal is reef and coastal fish plus shellfish such as lobster, crab, conch and clams. All sea catch without tuna adds open-water fish such as sardines, plus shrimp, squid and unidentified fish, but leaves out tuna. The Nino index is the sea-temperature anomaly in the central tropical Pacific, in °C.

**9. Identification: the problem.** A regression with country and year fixed effects compares each country's hot and cool years. But heatwave days trend up in 129 of 130 countries, at different speeds. Catch may have slow trends of its own: overfishing, coastal development, and changes in how FAO records catch. I can't observe these directly across 130 countries. Year fixed effects remove what is common to all countries, but not country-specific trends, so if these trends move with heat, heat is endogenous. The test: when I measure heat against each place's own warming trend, the simple-regression effect disappears, so it was picking up trends.

**10. El Nino decides which years are hot.** Walk through the arrows. Blue: El Nino times sensitivity moves local heat (relevance), and heat moves catch (the effect). Purple: trends and fishing pressure affect both heat and catch, which is the bias. Green dotted: the assumption that El Nino reaches catch only through heat (exclusion). El Nino is set in the tropical Pacific, not by any country's fishing, and it goes up and down rather than trending.

**11. The instrument: a Bartik shift-share.** Exposure times a common shock. Exposure is each country's sensitivity to El Nino, estimated only on 1982–2000. The shock is El Nino strength each year. Their product is predicted heatwave days. Then 2SLS with country and year fixed effects. Year fixed effects absorb El Nino itself, so the comparison is between countries El Nino heats more versus less in the same year. (Full explanation with real numbers: see "How the Bartik instrument works" below.)

**12. Assumption 1: relevance.** First-stage F of 79, from the first stage of the main 2SLS (all sea catch without tuna, 114 countries). One predicted heatwave day means 0.96 actual days (SE 0.09). Out of sample: the sensitivities come from 1982–2000 only, so 2001–2023 is data the instrument never saw; the coefficient is nearly the same there (0.89, SE 0.19). Adding a second ocean cycle in the Indian Ocean as another instrument gives the same answer (−7.4%, SE 2.5).

**13. Assumption 2: exclusion.** El Nino also changes rain, storms, waves, wind-driven upwelling and plankton. The table adds each as a control: the effect of heatwave days on catch stays at about −7% (plankton data start in 1998, so the bottom block uses 1999–2023 only: for those years the effect is −10.6% without the plankton control and −11.0% with it, so plankton does not explain it; the number is larger than −6.8% only because the later years have a bigger effect). Placebo: next year's heat does not predict this year's catch (−1.5%, SE 2.7). The caveat: El Nino heat itself also lowers plankton, so heat and food supply for fish cannot be fully separated. I call it a warm-ocean shock.

*If asked "so does the plankton test settle it?"* Mostly, but not fully. If El Nino hurt catch mainly by cutting plankton, controlling for plankton should shrink the effect, and it doesn't (−10.6% to −11.0%; the 0.4-point change is noise next to SEs of about 5). But it does not fully settle it: (1) plankton is partly caused by heat itself, so it is a "bad control" and cannot cleanly separate El Nino's nutrient effect from heat; (2) a yearly country average of satellite chlorophyll is coarse and can miss sharp local collapses like the upwelling shutdown off Ecuador and Peru; (3) the effect still leans on the East Pacific, where heat and nutrient loss are strongest, and it is larger where plankton falls (−7.9% vs −2.0%, difference not significant). So rain, storms, rough seas and upwelling are ruled out; plankton levels don't explain the drop; but heat and nutrient loss come together, which is why I call it a warm-ocean shock. Line to say: "Controlling for plankton doesn't change the estimate, so plankton levels don't explain the drop. But heat and nutrient loss go together, especially in the East Pacific, so I describe the effect as a warm-ocean shock rather than pure temperature."

**14. Result 1: heat cuts coastal catch.** One extra month of heatwave days in a year cuts that year's catch: all sea catch without tuna by 6.8% (SE 2.5), coastal fish by 8.6% (SE 4.1), coastal fish and shellfish by 7.0% (SE 3.8, significant at 10%). The lines are 95% confidence intervals, roughly the estimate plus or minus two standard errors; the stars give significance. The intervals are wide because 2SLS uses only El Nino-driven heat, so the size is uncertain (roughly −2% to −12% for the main estimate), but the direction is clear. Including tuna, the effect is −2.7% (SE 3.1), not significant: tuna is caught far offshore by industrial, often foreign fleets and recorded under the boat's flag, so it says little about a country's coastal fishery.

**15. Result 2: faster-warming coasts lost more.** For each country I compare average coastal catch in 1995–2004 with 2014–2023, about 20 years apart, within the same ocean region. Countries whose coasts gained 30 more heatwave days a year than their neighbours had 0.37 log points, about 31%, less coastal catch by the later period (SE 0.13). It holds with controls for income, population, governance, tourism and fishers, and passes a pre-trend check, but it compares countries, so it is an association. For all sea catch without tuna, the long-run change is zero (−0.00, SE 0.11): those countries lost coastal species but not total catch. Fleets might have adapted by shifting to other species over 20 years; that is an interpretation, not tested. In a single El Nino year there is no time to adjust, which is why the broad total drops in Result 1.

*How Result 2 was computed (if asked):*
1. Yearly data per country: coastal catch (FAO FishStat), heatwave days (NOAA satellite sea temperature, averaged over coastal points), and ocean region.
2. Keep usable countries (no zero years, few repeated values, at least 20 t a year): 99 countries.
3. Two 10-year averages per country, 1995–2004 and 2014–2023: average log catch and average heatwave days. A country needs at least 7 years in each window, so one odd year can't drive it.
4. Differences: change in catch = later minus earlier average log catch; change in heat = (later minus earlier average heatwave days) / 30. Each country becomes one row.
5. One regression across the 99 countries: `feols(change_in_catch ~ change_in_heat | region, vcov = "hetero")`. Region fixed effects mean countries are only compared within the same ocean region; robust standard errors. Result: −0.37 (SE 0.13), about −31%. No country fixed effects are needed: taking the difference already removes anything permanent about a country.
6. Checks: adding 20-year changes in income, population, government quality, tourism and number of fishers leaves it at about −0.50; the pre-trend check (1985–94 to 1995–2004 catch change on later warming) shows no earlier decline; the same steps for all sea catch without tuna give 0 (the green box).
7. The chart plots each country's change in heat against its change in catch, both relative to its region's average, with group averages (dark dots) and the fitted line.

One sentence: "For each country, I average coastal catch and heatwave days over 1995–2004 and 2014–2023, take the change in each, and regress the catch change on the heat change across 99 countries, comparing only within ocean regions."

**16. Result 3: national food security is protected.** Every effect is under 1%, with small standard errors, so these are precise zeros, not just insignificant: for example, imports can be ruled out from changing by more than about 3%. Food prices relative to all prices are not higher; if anything slightly lower (p = 0.08). Coastal catch is a small part of national fish supply and fish a small part of the diet, so the loss is concentrated on fishing communities.

**17. Mechanism: heat reduces fish on reefs.** Divers count fish directly, so the counts do not depend on fishing or catch reporting. Each estimate is the effect of a heatwave at a different delay. A year after a heatwave, divers count 6.6% fewer of the species people usually target (SE 2.5) and 9.1% fewer herbivores (SE 2.2); small fish nobody targets do not change. Two years later the gap is gone, so a single heatwave's effect is temporary, consistent with fish moving to cooler water and returning. Heat also bleaches coral in the same year: +2.3 percentage points per 30 heatwave days (SE 0.65).

**18. Robustness (1): the estimate holds.** Weather, sea-state, upwelling and plankton controls (plankton only from 1999), heat measured against each place's own trend, the extra Indian Ocean instrument, and dropping any single country or year: the estimate stays between −5% and −8%. Dropping the five most influential countries at once (Ecuador, Marshall Islands, Peru, Northern Mariana Islands, Solomon Islands) still leaves −5.1% (SE 1.9) for all sea catch without tuna; the coastal estimate is more fragile (−3.4%, n.s.).

**19. Robustness (2): where it weakens.** Be upfront: without the East Pacific, with region-by-year fixed effects, or with only the cleanest FAO series, the estimate is smaller and not significant, though still negative. Without the three strongest El Nino years it is the same size (−6.7%) but less precise, as expected since those years carry much of the variation. Using only 2001–2023, years the instrument never saw, it is −5.7% (SE 3.2), similar size, less precise. The effect is concentrated where El Nino hits hardest. The placebo is not significant.

**20. Limitations.** Heat versus El Nino's nutrient effect. Catch is not fish stocks, and there is no data on fishing effort. FAO data quality: estimated and repeated values, catch recorded by boat flag. The long-run result compares countries, so other differences between fast- and slow-warming countries could explain part of it. Costs to fishing communities are inferred, not measured.

**21. Conclusion.** Marine heat causes coastal catch to fall, about 7% for an extra month of heatwave days. Faster-warming coasts lost more coastal catch over 20 years. National food supply is protected. The cost lands on fishing communities: a local livelihood shock, not yet a national food crisis.

## How the Bartik instrument works (background for slides 10–12)

**The pieces**

| Piece | What it is | How many values |
|---|---|---|
| Heatwave days (HWdays) | Actual heatwave days per country per year: the treatment | one per country per year |
| Share (exposure, "who") | Each country's sensitivity to El Nino: extra heatwave days per 1°C of El Nino | one per country, fixed |
| Shift (common shock, "when") | El Nino strength each year | one per year, same for every country |
| Instrument Z | Share × shift = predicted heatwave days | one per country per year |

The upward trend in heatwaves is not part of the instrument. El Nino goes up and down rather than trending, so the instrument picks up year-to-year jumps in heat, not the slow rise that may line up with overfishing and other trends.

**The shift: how El Nino strength is measured.** NOAA's Nino 3.4 index: the monthly sea-surface temperature anomaly (°C, versus normal for that month) in the central-eastern tropical Pacific (5°N–5°S, 170°W–120°W). Positive = El Nino, negative = La Nina. The code downloads it from NOAA PSL and makes two yearly numbers: the December–February average (December of the previous year, around El Nino's usual peak) and the calendar-year average. Every year has a value, including neutral and La Nina years; it is continuous, not a dummy. Real values (Dec–Feb): 2016 +2.42, 1998 +2.22, 1983 +2.12; 1999 −1.50 and 2011 −1.35 (La Nina).

**The share: how each country's sensitivity is measured.** For each country separately, using only its 19 years from 1982 to 2000 (all years, including neutral and La Nina ones):

heatwave days_t = a + b_DJF × Nino(Dec–Feb)_t + b_cal × Nino(calendar)_t + error

The two slopes are the share. Two slopes because timing matters: some coasts respond to El Nino's winter peak, others to the whole year. In the code: `lm(mhw_days ~ nino_djf + nino_cal)` run `by = Country` on `year <= 2000`. The slide shows a single slope to keep it simple.

**The instrument:** predicted extra heatwave days = b_DJF × Nino(Dec–Feb) + b_cal × Nino(calendar), divided by 30 to match HWdays. Last year's value is used for last year's heat. Real examples for 2016 (Dec–Feb +2.42, calendar +0.51):

| Country | b_DJF | b_cal | Predicted extra heatwave days, 2016 |
|---|---|---|---|
| Ecuador | 28.1 | 16.9 | about 77 |
| Peru | 20.4 | 35.6 | about 68 |
| Sri Lanka | 10.3 | −2.6 | about 24 |
| Maldives | 9.4 | −0.5 | about 23 |
| Indonesia | 10.5 | −12.2 | about 19 |
| Jamaica | 8.4 | −7.0 | about 17 |
| Bahamas | 6.1 | −0.1 | about 15 |
| Fiji | 0.9 | −6.8 | about −1 (no extra heat) |

Across all 130 countries the 2016 prediction ranges from about −25 to +77 days (median about 10). East Pacific countries are most exposed, which is why the result leans on the East Pacific; Indian Ocean countries are moderately exposed; the Caribbean less; some western Pacific countries get fewer heatwaves in El Nino years. Predictions are relative to each country's normal level (country fixed effects handle that).

**Why only 1982–2000 for the share (the base period).**
1. Exposure is fixed before most of the outcome years, so it is not tuned to later catch (standard for Bartik shares).
2. It avoids overfitting: sensitivities estimated on all years would partly copy each year's actual heat, including noise, making the first stage look stronger than it is and pulling 2SLS toward the biased simple regression.
3. It allows an out-of-sample check: the sensitivities still predict heat in 2001–2023 (0.89 actual days per predicted day, F = 14.7).
4. Before 2000 the warming trend was weaker, so the slopes mostly capture the response to El Nino. The window includes the huge 1982–83 and 1997–98 El Ninos.

The main 2SLS still uses all years 1983–2023; using only 2001–2023 gives −5.7% (SE 3.2).

**How it identifies the effect.** Year fixed effects remove everything common to all countries in a year, including El Nino's global effect, world fish prices and recessions. Country fixed effects remove anything permanent about a country. What is left: in the same El Nino year, countries El Nino heats a lot (Ecuador) are compared with countries it barely heats (Fiji). If catch falls more where predicted heat is higher, that is the effect. It works like a difference-in-differences: El Nino versus normal years, crossed with high versus low exposure.

**Why it is called Bartik.** Bartik (1991): a city's predicted job growth = its industry shares (fixed exposure) × national industry growth (common shock). Here: country sensitivity (exposure) × El Nino strength (shock). Borusyak, Hull and Jaravel (2022) show such instruments are valid when the shocks are as good as random; El Nino is set by Pacific ocean physics, not by any country's fishing.

**The two assumptions.** Relevance: the instrument predicts real heat (F = 79; F = 14.7 in unseen years). Exclusion: El Nino affects catch only through heat; rain, storms, rough seas, upwelling and plankton are tested, and the East Pacific nutrient channel is the honest caveat.

**30-second version.** "I can't just regress catch on heat, because heat trends up along with other pressures on fisheries. So I use a Bartik-style instrument: I measure how strongly each country's coast heats up when El Nino hits, using only 1982 to 2000, and multiply that by El Nino's strength each year. That gives predicted heat driven by the Pacific, not by anything a country does. With year fixed effects absorbing El Nino's global effect, the comparison is between countries El Nino heats a lot versus a little in the same year."

## Likely questions (short answers)

- **"Is it really heat, or El Nino's other effects?"** Rain, storms, rough seas, upwelling and plankton are controlled and change nothing. But the effect is larger where plankton also falls, so I call it a warm-ocean shock rather than pure temperature.
- **"Isn't El Nino just one global shock?"** Year fixed effects absorb it. Identification comes from countries' different exposure, learned before 2001.
- **"What does out of sample mean?"** The sensitivities were estimated on 1982–2000 only; they still predict heat in 2001–2023 with nearly the same coefficient (0.89 vs 0.96; F = 14.7), so the instrument captures real exposure, not noise. The main estimate uses all years; using only 2001–2023 gives −5.7% (SE 3.2).
- **"Your confidence interval crosses zero."** For coastal fish and shellfish, yes (p = 0.07). For all sea catch without tuna, the main estimate, it does not (p = 0.007), and it survives every control.
- **"Is the 7% per month or per year?"** It is the drop in a year's total catch when that year has 30 extra heatwave days.
- **"Is it driven by a few countries or years?"** No single country or year: dropping any one keeps it between −5% and −8%. Dropping the five most influential countries still gives −5.1% (SE 1.9). Without the strongest El Nino years it is the same size, just less precise.
- **"Why isn't the long-run result causal?"** It compares countries; anything else that changed differently in fast- versus slow-warming countries could explain part of it. El Nino cannot help because it does not trend.
- **"Why does total catch not fall in the long run?"** Possibly adaptation: fleets shifting to open-water species. I cannot test that here.
- **"So heat doesn't matter for food security?"** It matters for fishing communities; the national average hides them.
- **"What is the Indian Ocean instrument?"** The Indian Ocean Dipole, a see-saw in Indian Ocean temperatures, built the same way as the El Nino instrument. It heats different coasts and gives the same answer; the overidentification test does not reject (p = 0.16).
- **"Why FAO data?"** The only source consistent across 130 countries and 40 years.
