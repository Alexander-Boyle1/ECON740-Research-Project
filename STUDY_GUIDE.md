# Study guide for the presentation

Plain-language version of every result worth presenting, with the figure to show and the question
you are most likely to get. Full numbers are in `PROJECT_NOTES.md`; figures are in `figures/`.

## The story in one sentence
Marine heat damages reefs and cuts coastal fish catch, but countries make up the loss with imports and
other food, so national food security is protected and the cost falls on fishing communities.

## 1. Heatwaves are becoming much more common (`fig1`)
- Coastal waters of 130 tropical countries had ~10–20 heatwave days a year in the 1980s and 100–170 in recent years.
- Why it matters: this is the "treatment" of the study, and it is growing fast.

## 2. Heat bleaches coral (no figure; one sentence)
- About 10,000 reef sites: +2.3 percentage points bleached per 30 heatwave days, +7.5 points at 120+ days.
- Use it to show the heat measure captures real ecological damage.

## 3. Main causal result: El Nino-driven heat cuts coastal catch (`fig2`, `fig3`)
- Method: El Nino decides which years are hot, independent of any country's fishing. Each country's
  sensitivity to El Nino (learned from 1982–2000) times El Nino strength gives "as-good-as-random" heat.
  This is an instrumental variable (IV), estimated by two-stage least squares.
- Result: about −7% catch (all catch except tuna) per 30 extra heatwave days, same year (p = 0.007).
- Passes: rain and hurricane controls, rough-sea days (El Nino years are actually slightly calmer, so it
  is not fishers staying home in bad weather), spatial standard errors, heat measured against each place's own
  trend, far-apart countries only, a weak-instrument-proof test, a shuffle (placebo) test, and adding
  the Indian Ocean Dipole as a second instrument.
- Weak spots (say them before you are asked): it shrinks to −2.5% without the East Pacific, where El
  Nino also shuts off nutrient-rich upwelling; it weakens with only the cleanest FAO data (−4%).
- Likely question: "Is it really heat, or El Nino's other effects?" Answer: rain, storms, rough seas
  and upwelling change nothing. El Nino heat does cut plankton (about 6.5%), but controlling for plankton leaves the catch
  effect unchanged; the effect is larger where plankton also falls, so I call it a warm-ocean shock.

## 4. Long run: faster-warming coasts lost more nearshore catch (`fig4`)
- Comparing 1995–2004 with 2014–2023 across ~100 countries: about −37% nearshore catch per 30 extra
  heatwave days a year (p = 0.008); −50% when controlling for changes in income, population,
  governance, tourism and fishers.
- Robust to dropping any ocean region and to cleaner data. Not explained by earlier catch declines.
- Only coastal species: for all sea catch without tuna the long-run change is zero (−0.00, SE 0.11). Faster-warming
  countries lost coastal catch but not total catch, which suggests fleets adapted by shifting to other species (an interpretation, not tested).
- Likely question: "Why isn't this causal?" Answer: it compares countries, and other things that
  changed over the same 20 years could differ between fast- and slow-warming countries. El Nino cannot
  help here because it does not trend.

## 5. National food security is protected (`fig5`)
- Fish supply, imports, protein, calories and food prices do not move after heatwaves (precise zeros).
- Why: nearshore fish are a small share of national fish supply, and fish a small share of the diet.
- Likely question: "So heat doesn't matter?" Answer: it matters for fishing communities, not for the
  national average.

## 6. Reef surveys: fished species thin out the year after a heatwave (`fig6`, suggestive)
- Divers' counts at ~2,100 sites: fished species −5.7%, herbivores (parrotfish) −8.3% the year after,
  recovering about two years later; small non-target fish unchanged.
- Why it matters: divers' counts do not depend on fishing, so part of the catch drop looks like fewer
  fish on the reef, not just less fishing.
- Caveat: mostly Australian sites; holds only when comparing reefs within the same region and year.

## What not to claim
- That the catch loss runs through dying coral (reef fish do not fall more than other coastal fish).
- A year-after "dip" from ordinary hot years (it disappears once slow warming is removed).
- A tipping point, or damage that keeps piling up.
- That marine protected areas soften the blow (no effect found).

## Vocabulary cheat sheet
- **Fixed effects:** compare each country with itself (country FE) and all countries in the same year (year FE).
- **Instrumental variable (IV):** something that moves heat but affects catch only through heat; here El Nino.
- **First stage:** does the instrument predict heat? (F = 79 in the main 2SLS; out of sample 2001–2023: F = 14.7. Above 10 is strong.)
- **Placebo test:** use something that should not matter (next year's heat); it should show no effect.
- **Long difference:** compare averages ten years apart across countries; captures slow change.
- **Clustered / spatial standard errors:** allow observations from the same or nearby countries to be related.
