# Speaker notes (about 15 minutes)

Build the slides with `latexmk -pdf slides.tex` in this folder (figures come from `../figures`).
Times are targets; the cumulative clock is in brackets. Put your name on the title slide (`\author{...}` in `slides.tex`).

| # | Slide | Time |
|---|---|---|
| 1 | Title | 0:15 |
| 2 | Motivation | 1:15 [1:30] |
| 3 | Literature and contribution | 1:00 [2:30] |
| 4 | Research questions | 0:45 [3:15] |
| 5 | Data | 1:00 [4:15] |
| 6 | Identification: why not a simple regression | 1:15 [5:30] |
| 7 | The El Nino instrument | 1:15 [6:45] |
| 8 | Relevance | 0:45 [7:30] |
| 9 | Exclusion | 1:15 [8:45] |
| 10 | Result 1: El Nino-driven heat | 1:15 [10:00] |
| 11 | Result 2: long run | 0:50 [10:50] |
| 12 | Result 3: food security | 0:50 [11:40] |
| 13 | Result 4: reef mechanism | 0:50 [12:30] |
| 14 | Other robustness | 0:45 [13:15] |
| 15 | Limitations | 0:45 [14:00] |
| 16 | Conclusion | 0:45 [14:45] |
| 17–19 | Thank you; backup slides (only for questions) | |

## What to say

**2. Motivation.** A marine heatwave is at least five days when the sea is hotter than 90% of past days at that place and time of year. In the 1980s tropical coasts had 10–20 such days a year; recently 100–170. The peaks are El Nino years (1998, 2010, 2016, 2023), which is the variation I will use. Coral reefs are the habitat for most small-scale tropical fisheries, so the question is whether this heat shows up in what fishers catch, and in national food security.

**3. Literature.** I borrow the climate-econometrics approach (compare each place with itself in hotter vs. cooler years) and apply it to the ocean. Fisheries science has mostly ecological or single-fishery evidence; I bring a 130-country panel. I use El Nino as a natural experiment, which has been done for conflict (Hsiang, Meng and Cane). And I connect to the trade-as-insurance literature: national food supply turns out to be protected.

**4. Questions.** Four questions; the first is the main causal one.

**5. Data.** Daily satellite sea temperature at 17,000 points near tropical coasts, turned into heatwave days per country and year. FAO catch by species group; "nearshore" is reef and coastal fish plus shellfish. Food security outcomes from FAO. Weather controls from rainfall, cyclone and ERA5 wave and wind data. Reef surveys for the mechanism. Heat is measured in blocks of 30 heatwave days, about a month.

**6. Identification problem.** A simple regression with country and year fixed effects compares each country's hot and cool years. The problem: heat trends up almost everywhere, and so do overfishing and coastal development, so "hot" is mixed up with "later". Evidence that this matters: when I measure heat against each place's own warming trend, the simple-regression effects disappear. So I need heat that arrives for reasons unrelated to fishing: El Nino.

**7. The instrument.** El Nino is set by the tropical Pacific. It heats some coasts a lot (East Pacific, Indian Ocean) and others little. Step 1: using only 1982–2000, I learn how strongly each country's heatwave days respond to El Nino. Step 2: the instrument is that sensitivity times El Nino strength in each year: a prediction of heatwave days. Step 3: two-stage least squares. Year fixed effects absorb El Nino itself, so the comparison is between countries that El Nino heats more vs. less in the same year. It is not a dummy for El Nino years; it is a continuous, country-specific prediction.

**8. Relevance.** First-stage F of 146; anything above 10 is strong. The sensitivities learned before 2001 still predict heat after 2001 (F = 30), so it is not overfitting. The Anderson–Rubin test, which stays valid even with a weak instrument, rejects zero. Shuffling the sensitivities across countries 1,000 times never gives an effect this large. Adding the Indian Ocean Dipole as a second instrument gives the same answer.

**9. Exclusion.** The key assumption: El Nino affects catch only through heat. I go through the other channels. Rain and storms: controlled, no change. Rough seas keeping boats in port: El Nino years are actually slightly calmer, and controlling for rough-sea days changes nothing. Wind-driven upwelling: no change. Placebo: next year's predicted heat does not predict this year's catch. The remaining threat, said honestly: in the East Pacific, El Nino also cuts off nutrients, and without that region the estimate is smaller and not significant. So I call it a warm-ocean shock.

**10. Result 1.** Per 30 extra heatwave days, catch except tuna falls about 7% in the same year, reef finfish about 9%, nearshore about 7% (marginally significant). The El Nino estimates are larger than the ordinary panel, consistent with the noisy heat measure pulling the simple regression toward zero.

**11. Result 2.** Over 20 years, countries whose coasts warmed more lost more nearshore catch: about 31% per 30 extra heatwave days a year. It survives controls for income, population, governance, tourism and fisher numbers and passes a pre-trend check. But it compares countries, so it is an association, not causal; El Nino cannot help because it does not trend.

**12. Result 3.** National fish supply, protein, calories and food prices do not move, and the confidence intervals are tight. Nearshore fish are a small part of national supply and trade fills the gap. So the cost lands on fishing communities, not the national average.

**13. Result 4.** Is it fewer fish, or fishers staying home? Two pieces: heat bleaches coral (about 2 percentage points more bleaching per 30 days at 10,000 sites), and divers' fish counts, which do not depend on fishing, show fished species and herbivores thinning out the year after a heatwave and recovering within two years, while small non-target fish do not change. Suggestive, since most sites are Australian.

**14. Other robustness.** Spatial standard errors, using only far-apart countries, heat measured against each place's own trend, dropping any single country: all keep the result. Weak spots, stated up front: region-by-year fixed effects and the cleanest FAO series give smaller, imprecise estimates.

**15. Limitations.** The East Pacific nutrient channel; catch is not fish stocks; FAO data quality; the long run is cross-country; community costs are inferred, not measured. Also what did not hold up: a reef-specific effect, a tipping point, a lagged dip from ordinary hot years.

**16. Conclusion.** One sentence: marine heat is a local livelihood shock, not (yet) a national food crisis, so policy should target fishing communities.

## Likely questions (short answers)

- **"Is it really heat, or El Nino's other effects?"** Rain, storms, rough seas and wind-driven upwelling are ruled out. Nutrients in the East Pacific are not, so I call it a warm-ocean shock, strongest there.
- **"Why is El Nino a valid instrument if it affects the whole world?"** Year fixed effects absorb the global shock. What identifies the effect is that El Nino heats some coasts much more than others, and that pattern was learned before 2001.
- **"Why not just use the heatwave days?"** They trend with everything else that changed; once the trend is removed, the simple regression finds nothing, which is why the instrument matters.
- **"Why isn't the long-run result causal?"** It compares countries; anything that changed differently in fast- vs. slow-warming countries could explain it. I control for the obvious candidates, but not everything.
- **"So heat doesn't matter for food security?"** It matters for fishing communities; the national average hides them.
- **"Why FAO data?"** Only source consistent across 130 countries and 40 years; results hold dropping imputed values and with cleaner series for the long run.
