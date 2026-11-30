# Speaker notes (about 15 minutes)

Build the slides with `latexmk -pdf slides.tex` in this folder (figures come from `../figures`).
Times are targets; the cumulative clock is in brackets. Put your name on the title slide (`\author{...}` in `slides.tex`).

| # | Slide | Time |
|---|---|---|
| 1 | Title | 0:15 |
| 2 | Motivation | 1:00 [1:15] |
| 3 | Research questions | 0:35 [1:50] |
| 4 | Literature: climate econometrics | 0:55 [2:45] |
| 5 | Literature: oceans, fisheries and food | 0:55 [3:40] |
| 6 | Contribution | 0:40 [4:20] |
| 7 | Data | 0:45 [5:05] |
| 8 | Identification: the problem | 0:50 [5:55] |
| 9 | Identification: the diagram | 0:45 [6:40] |
| 10 | The instrument | 0:55 [7:35] |
| 11 | Relevance | 0:40 [8:15] |
| 12 | Exclusion | 1:00 [9:15] |
| 13 | Result 1: El Nino-driven heat | 0:55 [10:10] |
| 14 | Result 2: long run | 0:45 [10:55] |
| 15 | Result 3: food security | 0:45 [11:40] |
| 16 | Result 4: reef mechanism | 0:45 [12:25] |
| 17 | Other robustness | 0:40 [13:05] |
| 18 | Limitations | 0:40 [13:45] |
| 19 | Conclusion | 0:45 [14:30] |
| 20–22 | Thank you; backup slides (only for questions) | |

The slides are deliberately short: the numbers and explanations below are what you say, not what the audience reads.

## What to say

**2. Motivation.** A marine heatwave is at least five days when the sea is hotter than 90% of past days at that place and time of year. In the 1980s tropical coasts had 10–20 such days a year; recently 100–170. The peaks are El Nino years (1998, 2010, 2016, 2023), which is the variation I will use. Coral reefs are the habitat for most small-scale tropical fisheries, so the question is whether this heat shows up in what fishers catch, and in national food security.

**3. Questions.** Four questions; the first is the main causal one.

**4. Literature (1).** The method comes from climate econometrics. Deschênes and Greenstone used random year-to-year weather within US counties to estimate effects on farm profits. Dell, Jones and Olken did the same across countries and found hot years lower growth in poor countries. Burke and Emerick compared short-run and 20-year effects, which is my long-difference design. Hsiang, Meng and Cane used El Nino as a natural experiment for conflict, comparing countries El Nino affects with those it does not, which is the idea behind my instrument. Borusyak, Hull and Jaravel explain when this kind of "common shock times exposure" instrument is valid.

**5. Literature (2).** On the ocean side: Free et al. show warming has already cut sustainable fish yields; Cheung et al. use models to show heatwaves add extra losses, especially in the tropics; Smith et al. review the economic damage, mostly single events. Golden et al. show why it matters for nutrition. And Burgess and Donaldson, and Costinot, Donaldson and Smith, show trade and market access cushion local weather shocks, which is what I find for food security.

**6. Contribution.** Four things: a causal multi-country estimate where the fisheries literature has mostly models or single events; econometric tools applied to the ocean; following the shock all the way to food security, where it turns out to be a distributional problem; and a mechanism check with ecological data that does not depend on fishing.

**7. Data.** Daily satellite sea temperature at 17,000 points near tropical coasts, turned into heatwave days per country and year. FAO catch by species group; "nearshore" is reef and coastal fish plus shellfish. Food security outcomes from FAO. Weather controls from rainfall, cyclone and ERA5 wave and wind data. Reef surveys for the mechanism. Heat is measured in blocks of 30 heatwave days, about a month.

**8. Identification: the problem.** A simple regression with country and year fixed effects compares each country's hot and cool years. The problem: heat trends up almost everywhere, and so do overfishing and coastal development, so "hot" is mixed up with "later". Evidence that this matters: when I measure heat against each place's own warming trend, the simple-regression effects disappear. So I need heat that arrives for reasons unrelated to fishing: El Nino.

**9. Diagram.** Walk through the arrows. Blue: El Nino times sensitivity moves local heat (relevance), and heat moves catch (the effect we want). Grey: trends and fishing pressure affect both heat and catch, which is the bias in the simple regression. Green dotted: the assumption that El Nino reaches catch only through heat (exclusion). The next three slides build the instrument and test these two arrows.

**10. The instrument.** El Nino is set by the tropical Pacific. It heats some coasts a lot (East Pacific, Indian Ocean) and others little. Step 1: using only 1982–2000, I learn how strongly each country's heatwave days respond to El Nino. Step 2: the instrument is that sensitivity times El Nino strength in each year: a prediction of heatwave days. Step 3: two-stage least squares. Year fixed effects absorb El Nino itself, so the comparison is between countries that El Nino heats more vs. less in the same year. It is not a dummy for El Nino years; it is a continuous, country-specific prediction.

**11. Relevance.** First-stage F of 146; anything above 10 is strong. The sensitivities learned before 2001 still predict heat after 2001 (F = 30), so it is not overfitting. The Anderson–Rubin test, which stays valid even with a weak instrument, rejects zero. Shuffling the sensitivities across countries 1,000 times never gives an effect this large. Adding the Indian Ocean Dipole as a second instrument gives the same answer.

**12. Exclusion.** The key assumption: El Nino affects catch only through heat. I go through the other channels. Rain and storms: controlled, no change. Rough seas keeping boats in port: El Nino years are actually slightly calmer, and controlling for rough-sea days changes nothing. Wind-driven upwelling: no change. Placebo: next year's predicted heat does not predict this year's catch. The remaining threat, said honestly: in the East Pacific, El Nino also cuts off nutrients, and without that region the estimate is smaller and not significant. So I call it a warm-ocean shock.

**13. Result 1.** Per 30 extra heatwave days, catch except tuna falls about 7% in the same year, reef finfish about 9%, nearshore about 7% (marginally significant). The El Nino estimates are larger than the ordinary panel, consistent with the noisy heat measure pulling the simple regression toward zero.

**14. Result 2.** Over 20 years, countries whose coasts warmed more lost more nearshore catch: about 31% per 30 extra heatwave days a year. It survives controls for income, population, governance, tourism and fisher numbers and passes a pre-trend check. But it compares countries, so it is an association, not causal; El Nino cannot help because it does not trend.

**15. Result 3.** National fish supply, protein, calories and food prices do not move, and the confidence intervals are tight. Nearshore fish are a small part of national supply and trade fills the gap. So the cost lands on fishing communities, not the national average.

**16. Result 4.** Is it fewer fish, or fishers staying home? Two pieces: heat bleaches coral (about 2 percentage points more bleaching per 30 days at 10,000 sites), and divers' fish counts, which do not depend on fishing, show fished species and herbivores thinning out the year after a heatwave and recovering within two years, while small non-target fish do not change. Suggestive, since most sites are Australian.

**17. Other robustness.** Spatial standard errors, using only far-apart countries, heat measured against each place's own trend, dropping any single country: all keep the result. Weak spots, stated up front: region-by-year fixed effects and the cleanest FAO series give smaller, imprecise estimates.

**18. Limitations.** The East Pacific nutrient channel; catch is not fish stocks; FAO data quality; the long run is cross-country; community costs are inferred, not measured. Also what did not hold up: a reef-specific effect, a tipping point, a lagged dip from ordinary hot years.

**19. Conclusion.** One sentence: marine heat is a local livelihood shock, not (yet) a national food crisis, so policy should target fishing communities.

## Likely questions (short answers)

- **"Is it really heat, or El Nino's other effects?"** Rain, storms, rough seas and wind-driven upwelling are ruled out. Nutrients in the East Pacific are not, so I call it a warm-ocean shock, strongest there.
- **"Why is El Nino a valid instrument if it affects the whole world?"** Year fixed effects absorb the global shock. What identifies the effect is that El Nino heats some coasts much more than others, and that pattern was learned before 2001.
- **"Why not just use the heatwave days?"** They trend with everything else that changed; once the trend is removed, the simple regression finds nothing, which is why the instrument matters.
- **"Why isn't the long-run result causal?"** It compares countries; anything that changed differently in fast- vs. slow-warming countries could explain it. I control for the obvious candidates, but not everything.
- **"So heat doesn't matter for food security?"** It matters for fishing communities; the national average hides them.
- **"Why FAO data?"** Only source consistent across 130 countries and 40 years; results hold dropping imputed values and with cleaner series for the long run.
