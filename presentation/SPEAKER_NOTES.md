# Speaker notes (about 15 minutes)

Build the slides with `latexmk -pdf slides.tex` in this folder (figures come from `../figures`).
Every estimate and standard error on the slides comes from `36_presentation_numbers.Rmd`
(`Final Data/results_presentation.csv`). The slides are short on purpose: the explanations below are what you say.

| # | Slide | Time |
|---|---|---|
| 1 | Title | 0:10 |
| 2 | Motivation | 0:45 [0:55] |
| 3 | Research questions | 0:25 [1:20] |
| 4 | Literature: climate econometrics | 0:45 [2:05] |
| 5 | Literature: oceans, fisheries and food | 0:45 [2:50] |
| 6 | Contribution | 0:35 [3:25] |
| 7 | Data | 0:30 [3:55] |
| 8 | Variables | 0:40 [4:35] |
| 9 | Identification: the problem | 0:45 [5:20] |
| 10 | Identification: diagram | 0:35 [5:55] |
| 11 | The instrument (Bartik shift-share) | 0:45 [6:40] |
| 12 | Relevance | 0:40 [7:20] |
| 13 | Exclusion | 0:50 [8:10] |
| 14 | Result 1 | 0:50 [9:00] |
| 15 | Result 2 | 0:35 [9:35] |
| 16 | Result 3 | 0:35 [10:10] |
| 17 | Mechanism: heat reduces fish on reefs | 0:40 [10:50] |
| 18 | Robustness (1): holds | 0:40 [11:30] |
| 19 | Robustness (2): weakens | 0:40 [12:10] |
| 20 | Robustness (3): other heat measures | 0:40 [12:50] |
| 21 | Limitations | 0:30 [13:20] |
| 22 | Conclusion | 0:40 [14:00] |
| 23 | Thank you | |

## What to say

**2. Motivation.** In the 1980s tropical coasts had about 15 heatwave days a year; recently over 100. The spikes are El Nino years (1998, 2010, 2016, 2023), which is the variation I use. Heat bleaches coral, and reefs are where most small-scale tropical fishing happens.

**3. Questions.** Four questions; the first is the main causal one.

**4. Literature: climate econometrics.** Deschênes and Greenstone use year-to-year weather shocks in US counties to estimate effects on agricultural profits: weather as a natural experiment. Dell, Jones and Olken do the same for countries: a 1°C hotter year lowers GDP per capita growth by about 1.3 percentage points in poor countries. Burke and Emerick compare one-year and 20-year effects of heat on US corn yields and find similar losses, so little adaptation: that is my long-difference comparison. Hsiang, Meng and Cane show El Nino years double civil-conflict risk in countries El Nino affects: the same "El Nino times exposure" idea I use. Bartik and Borusyak, Hull and Jaravel give the econometrics of this "shift-share" design.

**5. Literature: oceans, fisheries and food.** Free et al. show warming has already cut the maximum sustainable yield of 235 fish stocks by about 4%. Cheung et al. use ocean models to show heatwaves cut fish biomass and catch potential beyond slow warming, especially in the tropics. Smith et al. review fishery and aquaculture losses from heatwaves, event by event. Golden et al. show why it matters: falling catch puts about 845 million people at risk of nutrient deficiencies. Burgess and Donaldson show railroads in colonial India weakened the link from bad rainfall to famine: trade as insurance, which is what I find for food security.

**6. Contribution.** The main contribution is a quasi-experimental, multi-country estimate for tropical coastal catch; most fisheries evidence is from models or single events. The design itself is not new: I apply the El Nino shift-share approach to fisheries. Two supporting pieces: following the shock to food security, and bringing in a different kind of data: economics studies of fisheries usually only use catch, which mixes up how many fish there are with how much people fish and report. I add divers' fish counts from reef surveys, which measure the fish directly and do not depend on fishing; they show fewer fished species on reefs after heatwaves.

**7. Data.** Read the rows quickly; the next slide defines the variables.

**8. Variables.** A heatwave day is any day in a run of at least five days when the sea is hotter than 90% of past days at that place and time of year (Hobday et al. 2016, 1982–2011 baseline). I count these at 17,000 coastal points and average them by country and year; one unit is 30 days, about a month. Catch is tonnes landed, in logs, so coefficients are roughly percent changes. Coastal fish & shellfish is reef and coastal fish plus shellfish. The Nino 3.4 index is the average sea-temperature anomaly in the central tropical Pacific, in °C. Food security outcomes are from FAO Food Balance Sheets and price indices.

**9. Identification: the problem.** A regression with country and year fixed effects compares each country's hot and cool years. But heat trends up almost everywhere, together with overfishing and coastal development, so heat is endogenous. Evidence: when heat is measured against each place's own warming trend, the simple-regression effect disappears.

**10. Diagram.** Blue: El Nino times sensitivity moves local heat (relevance), and heat moves catch (the effect). Purple: trends and fishing pressure affect both, which is the bias. Green dotted: El Nino must reach catch only through heat (exclusion).

**11. The instrument.** It is a Bartik shift-share: exposure times a common shock. Exposure is each country's sensitivity, estimated only on 1982–2000. The shock is El Nino strength. Their product is predicted heatwave days. Then 2SLS with country and year fixed effects. Year fixed effects absorb El Nino itself, so the comparison is between countries El Nino heats more vs. less in the same year.

**12. Relevance.** First-stage F of 127, far above 10. One predicted heatwave day means 0.97 actual days (SE 0.09). Out of sample: the sensitivities were estimated using only 1982–2000, so 2001–2023 is data the instrument never saw; it still predicts heat there (F = 23.5), so it is not just fitting noise in the years used to build it. A test that stays valid even with a weak instrument rejects zero (p = 0.001). Shuffling sensitivities across countries 1,000 times never gives an effect as large. Using a second ocean climate cycle in the Indian Ocean as an extra instrument gives the same answer.

**13. Exclusion.** El Nino also changes rain, storms, waves and wind-driven upwelling. Controlling for each, the estimate stays at about −7% with similar standard errors. Satellite plankton (chlorophyll) is only available from 1998, so that row uses 1999–2023: the estimate is −10.6% for those years and −11.0% with plankton controlled, so it does not shrink. Placebo: next year's predicted heat does not predict this year's catch. The caveat: El Nino heat does lower plankton (about 6.5% per 30 predicted days), and the catch effect is bigger where plankton also falls, so heat and food supply cannot be fully separated. I call it a warm-ocean shock.

**14. Result 1.** All sea catch (no tuna) falls 6.8% per 30 extra heatwave days (SE 2.5, p = 0.007). Including tuna (all sea catch including tuna) the effect is −2.7% (SE 3.1), not significant: tuna is caught far offshore by industrial, often foreign-flagged fleets that follow tuna across oceans and is recorded under the boat's flag, so it is not a good measure of a country's coastal fishery and it adds a lot of noise. Coastal fish −8.6% (SE 4.1). The lines are 95% confidence intervals: estimate ± about 2 standard errors. Light lines cross zero, so they are not significant at 5%: coastal fish & shellfish is significant at 10% (p = 0.07). The intervals are wide because 2SLS uses only El Nino-driven heat, so there is less variation to learn from; the ordinary regression is more precise but biased (backup slide).

**15. Result 2.** Comparing 1995–2004 with 2014–2023, countries whose coasts gained 30 more heatwave days a year lost 0.37 log points (about 31%) more coastal fish & shellfish catch (SE 0.13). It holds with controls for income, population, governance, tourism and fishers. It compares countries, so it is an association. For all sea catch without tuna, the long-run change is zero (−0.00, SE 0.11): faster-warming countries lost coastal species but not total catch. That suggests adaptation, with fishers shifting over 20 years to open-water fish, squid and other species. I can't prove that with this data, so present it as a likely interpretation. In a single El Nino year there is no time to adjust, which is why even the broad total drops in Result 1.

**16. Result 3.** Every food-security effect is under 1%, with small standard errors, so these are precise zeros, not just insignificant. Fish imports have a bigger standard error than production (1.2 vs. 0.8) because imports swing more from year to year, not because the effect is different. Food prices are marginally lower (p = 0.08), not higher.

**17. Mechanism.** Why does catch fall? Because heat reduces the fish themselves. Catch data alone could also move for other reasons (reporting, fishing pressure), so I use divers' fish counts, which measure fish on the reef directly. One year after a heatwave, fished species are 6.6% scarcer (SE 2.5) and herbivores 9.1% (SE 2.2); small fish nobody targets do not change; counts recover within about two years, which looks like fish moving to cooler water and returning rather than dying. Heat also bleaches coral: +2.3 percentage points per 30 heatwave days (SE 0.65).

**18. Robustness (1).** Weather and sea-state controls, heat measured against each place's trend, spatial standard errors, the extra instrument, dropping any single country or any single year: the estimate stays between −5% and −8%. Dropping the five most influential countries at once (Ecuador, Marshall Islands, Peru, Northern Mariana Islands, Solomon Islands) still leaves −5.1% (SE 1.9) for all sea catch (no tuna); the coastal fish & shellfish estimate is more fragile (−3.4%, n.s.).

**19. Robustness (2).** Be upfront: without the East Pacific, with region-by-year fixed effects, or with only the cleanest FAO data, the estimate is smaller and not significant, though still negative. Splitting countries by whether El Nino lowers their plankton: −7.9% where it does, −2.0% where it does not, but the difference between the two is not statistically significant. Dropping the three strongest El Nino years (1983, 1998, 2016) leaves the size unchanged (−6.7%) but less precise (SE 4.0), as expected: those years carry much of the El Nino variation. The effect is concentrated where El Nino hits hardest. The placebo is not significant.

**20. Robustness (3).** Same El Nino design with other ways to measure heat, each with its own instrument, scaled per one standard deviation so they are comparable. Heatwave days: −11% per SD (49 days). The strongest is average heatwave length: one SD longer heatwaves (about 9 days) cut catch 16%. Total heat (cumulative intensity) and peak temperature also matter. The number of separate heatwaves matters least. So long, intense heatwaves do the damage, not many short ones.

**21. Limitations.** Heat vs. El Nino's nutrient effect; catch is not fish stocks; FAO data quality; the long run is cross-country; community costs are inferred.

**22. Conclusion.** Marine heat causes coastal catch to fall, about 7% per month of extra heatwave days; faster-warming coasts lost more over 20 years; national food supply is protected; the cost lands on fishing communities.

## Likely questions (short answers)

- **"Is it really heat, or El Nino's other effects?"** Rain, storms, rough seas, upwelling and plankton are controlled and change nothing. But the effect is larger where plankton also falls, so I call it a warm-ocean shock rather than pure temperature.
- **"Isn't the El Nino instrument just one global shock?"** Year fixed effects absorb it. Identification comes from countries' different exposure, learned before 2001.
- **"Your confidence interval crosses zero."** For coastal fish & shellfish, yes (p = 0.07). For all sea catch (no tuna), the main outcome, it does not (p = 0.007), and it survives every control.
- **"Why isn't the long-run result causal?"** It compares countries; anything else that changed differently in fast- vs. slow-warming countries could explain part of it.
- **"So heat doesn't matter for food security?"** It matters for fishing communities; the national average hides them.
- **"Is it driven by a few countries or years?"** No single country or year: dropping any one keeps it between −5% and −8%. Dropping the five most influential countries still gives −5.1% (SE 1.9). Without the strongest El Nino years it is the same size, just less precise.
- **"Why FAO data?"** The only source consistent across 130 countries and 40 years.
