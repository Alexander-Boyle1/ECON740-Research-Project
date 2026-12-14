# Project notes: marine heatwaves, reef fisheries and food security

*Consolidated 30 Nov 2026. Replaces the earlier running notes. All numbers below come from the scripts in this repo (branch `claude/confident-tesla-of983t`); script numbers are given in brackets, e.g. [18].*

---

## 0. One-page summary

**Question.** How do marine heatwaves (and hurricanes, waves, wind) affect fisheries in tropical coastal and island economies, and does that reach national food security?

**Proposed paper framing:**
> *Marine heatwaves damage coral reefs, and nearshore fisheries have declined most where coastal waters warmed most, but national food supply and prices in tropical coastal economies are insulated; the costs are concentrated on fishing communities.*

**Evidence behind that framing, strongest first:**

| Claim | Strength | Key number | Script |
|---|---|---|---|
| National diets, fish supply and food prices do not respond to marine heat | **Strong** (precise nulls, ~100 countries) | kcal per person −0.1% per 30 heatwave days, n.s.; relative food price n.s. | [11], [18] |
| Heatwaves cause coral bleaching at reef sites | **Strong** (field data, dose-response, same year) | +2.3 pp bleached per 30 heatwave days (p < 0.001); +7.5 pp at 120+ days | [22] |
| Faster-warming countries saw larger long-run nearshore catch declines | **Moderate** (99 countries, passes pre-trend check, cross-country) | −0.37 log points per 30 extra heatwave days a year, 1995–2004 → 2014–23 (p = 0.008; Conley p = 0.005–0.018; −0.50 to −0.54 with income, population, governance and tourism controls) | [16], [18], [27] |
| A short dip in nearshore catch after hot years | **Weak** (several designs, but disappears when heat is measured against each place's own warming trend) | about −5% the next year; detrended ≈ −1%, n.s. | [04], [18], [20], [23], [27] |
| Heat driven by El Nino lowers coastal catch in the same year | **Moderate** (instrument strong, first-stage F = 79 in the main 2SLS; clean placebo for total ex tuna; robust to rain/storm, rough-sea, upwelling and plankton controls, Conley SEs and detrended heat; imprecise with region-by-year FE) | total ex tuna −6.8% per 30 days (p = 0.007); nearshore −7.0% (p = 0.07) | [25] |
| The decline is specific to reef fish | **Not supported** (reef and non-reef families fall alike within the same country-year) | reef x heat +0.002 (p = 0.89) | [25] |
| Extreme heatwaves (120+ days) go with ~30% lower nearshore catch | **Descriptive only** (fails placebo) | −0.31 (102 countries) | [18] |
| Policy channels (parrotfish bans, FADs, fishers leaving for tourism) | **Suggestive** (few countries) | see §4.6 | [15] |
| Bleaching reduces national catch | **Not detected** | −0.2% per 10 pp bleaching, n.s. | [22] |

**What not to claim:** a reef-specific effect (§4.3b), a lagged effect through reef damage, a sudden threshold effect, or "cumulative damage with no adaptation" as established fact. Those are interpretations, not results.

---

## 1. Research question, contribution and literature

### 1.1 Question
1. Do marine heatwaves reduce fish catch in tropical coastal and island economies, and which fisheries (reef vs. offshore)?
2. Through what channel (reef damage)?
3. Does the shock reach national food security (imports, exports, fish supply, diets, prices)?
4. Who bears the cost, and do conservation or management policies help?

### 1.2 Contribution (where this fits)
- **Climate econometrics** (Dell, Jones & Olken 2012, 2014; Deschênes & Greenstone 2007): same identification idea (weather variation within units), applied to the ocean.
- **Nonlinear heat damage** (Schlenker & Roberts 2009, crops): we find a similar *pattern* for reef fisheries (only extreme heatwaves associated with losses), but it is not separately identified from trends.
- **Short vs. long run / adaptation** (Burke & Emerick 2016): long differences show larger long-run associations than short-run effects; within-country designs do not show accumulation. We report both and the tension.
- **Market integration as insurance** (Burgess & Donaldson 2010; Costinot, Donaldson & Smith 2016): our clearest finding — national food supply and prices are insulated from marine heat shocks.
- **Labor reallocation after weather shocks** (Colmer 2021; Jessoe, Manning & Taylor 2018; Oremus 2019 for New England fisheries employment): suggestive evidence that fishers in tourism economies exit after heat.
- **Fisheries and climate** (Free et al. 2019; Cheung et al. 2021; Smith et al. 2021): few econometric, multi-country estimates of *marine heatwave* effects on catch; our panel of 130 tropical countries partly fills that.
- **Nutrition** (Golden et al. 2016; Hicks et al. 2019): calories are unaffected; diet *quality* (fresh reef fish vs. imported processed fish) is not observable in national data.
- **Caribbean** (Hsiang 2010): temperature and cyclone effects on Caribbean output; our paper adds the marine-heat/fisheries channel.

*(References cited from memory of the literature; check details before quoting.)*

---

## 2. Data

### 2.1 Samples
| Sample | Countries | Heat measure | Years |
|---|---|---|---|
| Caribbean (original) | 27 countries/territories (22–25 in catch models) | all EEZ grid points (`swh_coordinates.csv`) | 1983–2023 (short panel 2010–2023) |
| SIDS tier 1 / tier 2 | 16 island states / 10 island territories | all EEZ points (`coords_sids_tier*.csv`) | 1983–2023 |
| **Global tropical** | **130** coastal countries/territories (102 with usable nearshore catch) | EEZ points within 200 km of a coastline (17,047 points) | 1983–2023 |

"Usable" catch series: no zero years, at most 9 of 13 repeated year-to-year values, and ≥ 20 t/yr over 2010–2023.

### 2.2 Variables and sources
| Variable | Source | Notes |
|---|---|---|
| Marine heatwave days, events, intensity | NOAA OISST v2.1 daily (0.25°), 1982–2023 | Hobday et al. (2016): 5+ days above the 90th percentile for the calendar day, 1982–2011 baseline, 11-day window, 31-day smoothing, gaps ≤ 2 days joined; computed per grid point, averaged by country. Caribbean refresh: no missing days, identical to the Drive file (the "gaps" note was outdated). |
| Hurricane / cyclone hits | IBTrACS (NA basin, then all basins) | Days with a 64 kt+ fix within 150 km of a grid point, per grid point |
| Waves, wind | ERA5 | Caribbean 2010–2023 (scripts 01–03); all 130 countries 1982–2023 as rough days (scripts 30, 33) |
| Catch | FAO FishStat global capture, 2026.1.0 | Reproduces the original Caribbean files to within 0.03 t [05]. Split by ISSCAAP group (judgment call): **nearshore** (conch, lobster, crab, coastal and demersal fish, molluscs, echinoderms), **offshore pelagic** (tunas, herrings/sardines, misc. pelagics), **total marine**; robustness outcomes **reef finfish**, **shellfish**, **nearshore + unidentified**, **total minus tuna** |
| Trade | FAO FishStat trade 2026.1.0 | Food-fish imports/exports by product and species group, tonnes and USD [10] |
| Fish supply, diets | FAOSTAT Food Balance Sheets (historic to 2009, new method 2010+) | kg/capita, protein, kcal; country FE split by method [10] |
| Food prices | FAOSTAT consumer price indices | Annual mean of monthly food and general CPI; relative food price = food / general [10] |
| Fishers | FAO FishStat employment | Marine fishers, 1995+; many series estimated or flat [14] |
| Coral bleaching (field) | Global Coral Bleaching Database (NOAA NCEI 0228498) | 15,091 site-years, 10,346 sites, 88 countries [21] |
| Bleaching stress | NOAA Coral Reef Watch DHW | 1985–2023 [08] |
| Sargassum | NOAA NCEI 0190272 (USF), July coverage 2011–2018 | Caribbean [08] |
| Lionfish arrival | GBIF records | Year of 3rd record [08] |
| Economy, governance | World Bank WDI, WGI | GDP per capita, tourism, remittances, government effectiveness [08], [12] |
| MPAs | WDPA (Protected Planet), Nov 2026 | Counts, no-take counts, management-plan share, area share [12] |
| Parrotfish bans | FAO Fisheries Circular 1240, Table A2 | Hand-coded: `data/parrotfish_policy.csv` [14] |
| EEZs, coastlines | Marine Regions | EEZ v12 polygons; `world_countries_coasts` (includes small islands) [05], [17] |

### 2.3 Is FAO the best catch source?
- **Keep FAO as the main source:** consistent across all countries, 1950+, species detail, public and reproducible.
- **Its weaknesses, measured:** FAO-imputed tonnes in Caribbean nearshore catch rose from 4% (1983–2009) to 16% (2010–2023), 45% for SIDS tier 1 (BVI and Haiti 100% imputed). About 20% of year-to-year values are repeats. Catch is attributed to the boat's flag (Pacific "total catch" is mostly foreign-fleet tuna). Much reef catch is "unidentified". **Results survive dropping imputed values.**
- **Alternatives:** Sea Around Us (catch by EEZ, artisanal/industrial split; smoothed; to ~2019) — best robustness check; CRFM / national statistics (hand collection); Global Fishing Watch (industrial effort, 2012+); RFMO tuna data.
- **Filling gaps** with other sources: only by splicing to FAO levels in overlap years, with a source indicator and a "drop filled values" check; main results should use FAO with imputed values dropped. Don't fill near-100%-imputed series.

---

## 3. Empirical designs

| Design | Specification | Script |
|---|---|---|
| Annual panel | ln(catch) on heatwave days this year and last year; country + year FE (region-by-year in pooled samples); SE clustered by country; wild cluster bootstrap | [04], [06], [07], [18] |
| Heatwave-size bins | last year 0–30 (ref) / 30–60 / 60–120 / 120+ days | [06], [18] |
| Long differences | Δ mean ln(catch) on Δ mean heatwave days between periods (1995–2004 → 2014–23; 1985–99 → 2009–23), region FE, robust SE; pre-trend check with 1985–94 → 1995–2004 change | [16], [18] |
| Distributed lag | heatwave days at lags 0–10 and leads 1–3; running total = effect of sustained heat | [20] |
| Event study (first crossing) | Sun–Abraham around the first 120+ day year | [19] |
| Stacked event study | isolated extreme heatwaves (120+ after 5 calm years) vs. calm same-region neighbors; country- and year-by-stack FE | [23] |
| Mechanism | site-level % bleached on heatwave days at the nearest grid point; country-year bleaching → next-year catch | [22] |
| Insulation | same panel designs with imports, exports, fish supply, diets and prices as outcomes; heterogeneity by import dependence and fish share of diet | [11], [18] |
| Policy heterogeneity | heat × pre-2010 MPA measures, catch-portfolio measures, tourism dependence; parrotfish bans as staggered policy with randomization inference | [13], [15] |

Original Caribbean models (scripts 03–04): c1–c7 (waves, storms, wind, SST anomaly, lags), h3 (degree-months), d1 (direct hurricane hits), f1 (heat + hits + waves + wind), **m1** (heatwave days now + lag), **f2** (m1 + hits + waves + wind), h2 (m1 + hits, long panel).

---

## 4. Results

### 4.1 Mechanism: heat → bleaching (confirmed) → catch (not detected) [22]
| Sample | Per 30 heatwave days | 30–60 | 60–120 | 120+ |
|---|---|---|---|---|
| All sites (country + region-year FE) | **+2.3 pp (p < 0.001)** | +3.9 | +6.6 | **+7.5 (p < 0.001)** |
| Sites with 3+ survey years (site FE) | +1.3 (p = 0.08) | +1.2 (p = 0.02) | +2.4 (p = 0.01) | +3.3 (n.s.) |
| Reef Check only (site FE) | +0.4 (n.s.) | +0.4 | +1.4 (p = 0.02) | −0.2 (n.s.) |
- Same-year effect; last year's heat adds nothing; next year's heat does not "predict" bleaching. Caveat: surveys are often triggered by visible bleaching, so levels are inflated; within-site estimates are smaller.
- **Bleaching → next-year nearshore catch:** −0.2% per 10 pp (p = 0.62), 70 countries. Not detected in national statistics.

### 4.2 Heat and catch: year-to-year
**Caribbean, short panel (2010–2023)** [04]: last year's heatwaves (per SD ≈ 69 days) → nearshore −0.092 (p = 0.015, bootstrap 0.021); no_breaks −0.116 (p = 0.002); f2 −0.089 (p = 0.016). Per 30 days ≈ −4%. Nothing for offshore pelagic, total, total minus tuna, or nearshore + unidentified. Hurricanes, waves and wind not significant.

**Caribbean, long panel (1983–2023)** [06]: −0.080 (p = 0.011); all of it from 2010–2023 (1983–2009 ≈ 0).

**Reef finfish vs. shellfish (Caribbean)** [06]: finfish −0.166 (p = 0.055), survives trends (−0.094, p = 0.051) and placebo (lead ≈ 0); shellfish (conch, lobster: quota-managed) fails trends and placebo.

**Pooled with SIDS** [07]: finfish −0.159 (p = 0.016, Caribbean + tier 1); −0.106 (p = 0.047, all 33 countries). SIDS alone: too noisy.

**Global tropical (102 countries)** [18]:
| Nearshore | Estimate |
|---|---|
| Last year, per 30 days | −0.046 (p = 0.033; bootstrap 0.040) |
| Last-year bins 30–60 / 60–120 | +0.01 / −0.095 (n.s.) |
| **Last year 120+** | **−0.309 (p = 0.002; bootstrap 0.004)**; finfish −0.268 (p = 0.008) |
| Leave one ocean region out | −0.22 to −0.37 every time; without the Caribbean region −0.34 (p = 0.007) |
| Placebo: next year's 120+ | **−0.31 (p = 0.003) — fails** |
| Country trends | −0.09 (n.s.) |
| 1983–2009 / 2010–2023 | +0.07 (33 events, n.s.) / −0.16 (p = 0.034) |
Total catch: no effect anywhere.

**Reading:** a consistent negative association, concentrated in extreme heatwaves and nearshore/reef species, but the timing of individual hot years does not cleanly identify it — countries that are heating up are also losing catch over time.

### 4.3 Heat and catch: long run
**Long differences** [16], [18]:
| Nearshore, per 30 heatwave days | Caribbean | Global |
|---|---|---|
| Short run (annual, now + lag) | −0.081 (p = 0.007) | −0.098 (p = 0.014) |
| 5-year averages | −0.134 (p = 0.008) | −0.198 (p = 0.011) |
| **Long diff 1995–04 → 2014–23** | −0.327 (p = 0.065) | **−0.366 (p = 0.008), 99 countries** |
| Long diff 1985–99 → 2009–23 | −0.542 (p = 0.10) | −0.450 (p = 0.046) |
- **Pre-trend check passes for nearshore:** earlier catch change does not predict later warming (global −0.10, p = 0.43); controlling for it: −0.39 (p = 0.009). Fails for reef finfish (placebo −0.26, p = 0.027). Total catch: nothing at any horizon.
- Interpretation: **cross-country long-run association** — faster-warming coasts lost more nearshore catch, not explained by earlier declines.

**Distributed lag (within countries)** [20]: sustained +30 heatwave days → nearshore −5.8% after 1 year (p = 0.023), back to ≈ 0 after 5–10 years (10-year 95% CI ≈ −27% to +29%). Leads negative (joint p = 0.033). Within countries: a short dip that fades; no visible accumulation, but imprecise.

### 4.3b Causal tightening [25]
**Reef vs. non-reef families (triple difference).** Catch by country x fish family x year (FAO, families from ASFIS), with country-by-year FE (absorb every national factor: effort, economy, management, reporting), family-by-year FE and country-family FE.
- Extra effect on reef families: last-year heat x reef +0.002 (p = 0.89; wild bootstrap p = 0.83); this-year −0.011 (p = 0.50). **No reef-specific effect.**
- Each group on its own (country + region-by-year FE): reef families −4.2% (p = 0.04); soft-bottom coastal fish (croakers, catfish, mullets) −7.7% (p = 0.004), −38% at 120+ days (p = 0.006); offshore pelagics −4.7% same year (p = 0.03); small pelagics not negative.
- Reading: the drop is **broad across coastal fish**, not concentrated where the bleaching mechanism predicts. Either heat hits whole coastal ecosystems (oxygen, plankton, fish moving away), or something national that moves with heat lowers all reported catch. The triple difference cannot separate these, because both are absorbed by country-by-year FE.

**El Nino instrument (shift-share).** Each country's sensitivity of heatwave days to the Nino 3.4 index is estimated on 1982–2000 only; predicted heat = sensitivity x El Nino index. El Nino oscillates and does not trend, so it cannot pick up slow declines.
- First stage strong. In the main 2SLS sample (all except tuna, 114 countries, heat now and last year): 0.96 (SE 0.09), Kleibergen-type F = 79; out of sample (2001–2023) 0.89 (SE 0.19), F = 14.7. Simple first stage on all 130 countries: 0.97, F = 127 (country + year FE); 1.01, F = 146 (region-by-year FE). 2SLS on 2001–2023 only: all except tuna −0.057 (SE 0.032), nearshore −0.087 (0.056), finfish −0.042 (0.044).
| 2SLS, per 30 heatwave days | Country + region-by-year FE | Country + year FE | Placebo (next year's predicted heat), year FE |
|---|---|---|---|
| Nearshore | −0.046 (p = 0.30) | −0.070 (p = 0.073) | −0.049 (p = 0.15) |
| Reef finfish | n.s. | −0.086 (p = 0.039) | −0.054 (p = 0.036), fails |
| Nearshore shellfish | −0.086 (p = 0.15) | — | — |
| Total ex tuna | −0.043 (p = 0.14) | **−0.068 (p = 0.007)** | −0.015 (p = 0.58), passes |
| Total marine | ≈ 0 | −0.027 (n.s.) | — |
- Effects are **same year**; last year's predicted heat does not lower catch (no lagged reef channel).
- Region-by-year FE remove most of the El Nino variation (neighbors share it), so those estimates are imprecise rather than zero. With only year FE, the exclusion restriction is weaker: El Nino also changes rain, storms and fish movement directly.
- Reading: **as-good-as-random heat lowers coastal catch by roughly 5–7% in the same year**, which matches the size of the panel estimates. It is the cleanest causal number in the project, but it reflects all El Nino-driven ocean change, not heatwaves through reefs alone.

### 4.3c Robustness of the causal results [27]
**(a) Rain and storms in the El Nino instrument.** El Nino-predicted heat goes with wetter coasts (+0.36 SD rainfall, p = 0.02) but not with cyclone hits (p = 0.92). Adding this-year and last-year rainfall and cyclone hits as controls leaves the 2SLS estimates unchanged or slightly larger (year FE: total ex tuna −0.071, p = 0.009; nearshore −0.076, p = 0.06; finfish −0.097, p = 0.03). Rain itself has no effect on catch. **Weather channels do not explain the El Nino result.** (Other El Nino channels, such as fish moving or plankton changes, remain; they are part of "warm-ocean shock".)

**(b) Spatial (Conley) standard errors** at 500/1,000/2,000 km, two-way country + year clusters, and ocean-region clusters (only 8, unreliable). Main results keep their significance:
| Estimate | Country clusters | Conley 500 / 1,000 / 2,000 km |
|---|---|---|
| Panel nearshore, last-year heat (region-yr FE) −0.046 | p = 0.033 | 0.028 / 0.023 / 0.056 |
| El Nino 2SLS total ex tuna −0.068 | p = 0.007 | 0.008 / 0.009 / 0.024 |
| El Nino 2SLS nearshore −0.070 | p = 0.073 | 0.075 / 0.058 / 0.029 |
| Long difference nearshore −0.366 | p = 0.008 | 0.005 / 0.007 / 0.018 |
**Neighbouring countries sharing heat does not drive the significance.**

**(c) Detrended heatwaves.** Each point's linear SST trend is removed before applying the heatwave definition (raw and detrended heat days correlate 0.50).
- **Ordinary panel results disappear:** nearshore last-year heat −0.009 (p = 0.67), now −0.013 (p = 0.55); 120+ bin −0.15 (p = 0.37). The "dip after hot years" in raw heat was largely carried by places that warmed steadily while catch fell, not by surprise hot years.
- **El Nino 2SLS survives:** detrended heat, year FE: total ex tuna −0.078 (p = 0.003), nearshore −0.077 (p = 0.07), finfish −0.097 (p = 0.04). Big, ocean-wide shocks matter; ordinary local fluctuations do not show up (or are too noisy).
- **Long differences:** change in detrended heat days does not explain the long-run nearshore decline (−0.10, p = 0.74); the warming trend in °C per decade alone is negative but imprecise (−2.0, p = 0.20). The long-run result is about **warming relative to each place's normal variability** (what raw heatwave days measure), which is also what matters for coral stress, but it is a cross-country association with slow warming, not evidence about shocks.

**(d) Spillovers: fish moving into neighbours' waters.** If heat pushed fish across borders, neighbours' catch would rise and comparisons with them would exaggerate the loss. Distance = shortest distance between two countries' near-coast EEZ points (EEZs that touch are about 50 km apart on the 0.5° grid).
- *Far-apart countries only* (100 random draws; no two countries within 100 / 500 / 1,000 km; 43 / 29 / 21 countries for nearshore):
| Estimate | All countries | None within 100 km | 500 km | 1,000 km |
|---|---|---|---|---|
| El Nino 2SLS, nearshore | −0.070 | −0.060 | −0.061 | −0.058 |
| El Nino 2SLS, total ex tuna | −0.068 | −0.056 | −0.064 | −0.072 |
| Panel, nearshore last-year heat | −0.046 | −0.060 | −0.049 | −0.045 |
| Long difference, nearshore | −0.366 | −0.340 | −0.263 | −0.190 |
(medians across draws). Short-run sizes barely change; significance is lost because samples are 20–45 countries. The long difference shrinks with distance (noisy; 10–90% range at 1,000 km −0.50 to +0.11).
- *Neighbours' heat as a control* (countries within 500 km): neighbours' heat has a **negative** sign (e.g. nearshore, last year −0.039, n.s.), not the positive sign that fish moving in would produce. Own heat shrinks when it is added because own and neighbours' heat are highly correlated (shared regional shocks).
- Reading: **no sign of fish moving into neighbours.** If anything, heat hurts whole regions, so comparisons with neighbours would understate the loss. Main caveat: own and neighbours' heat cannot be separated well, so the national estimate is best read as "a country and its region getting hot".

**(e) Long difference with controls for how countries changed** (1995–2004 → 2014–23; World Bank GDP per capita, population, tourism arrivals per person, WGI government effectiveness; FAO fishers). Sample with all controls: 72 countries (tourism and governance missing for some small territories).
| Nearshore, per 30 extra heatwave days | Estimate | p |
|---|---|---|
| No controls, all 99 countries | −0.366 | 0.008 |
| No controls, same 72 countries | −0.504 | 0.007 |
| + change in income / population / governance / tourism (one at a time) | −0.47 to −0.53 | 0.004–0.019 |
| + all four changes | −0.504 | 0.019 |
| + all four + starting levels | −0.544 | 0.023 |
| + all four + change in fishers (possible channel) | −0.499 | 0.024 |
- **The nearshore result does not shrink** with any control; none of the controls is significant itself. Finfish (−0.27, n.s.) and total ex tuna (≈ 0) unchanged; shellfish shrinks with controls (−0.31 → −0.10, n.s.).
- Reading: the long-run nearshore decline is **not explained by countries getting richer, more populous, better or worse governed, more touristy, or changing fisher numbers.** Still cross-country (unmeasured changes possible), but the main candidate confounders are now ruled out.

**(f) More checks on the El Nino result and the long difference** [31]
| Check | El Nino 2SLS, total ex tuna | El Nino 2SLS, nearshore | Long difference, nearshore |
|---|---|---|---|
| Main | −0.068 (p = 0.007) | −0.070 (p = 0.073) | −0.366 (p = 0.008) |
| Anderson–Rubin p (valid even with a weak instrument) | 0.001 | 0.14 (joint), 0.077 (one instrument) | — |
| Permutation (sensitivities shuffled across countries 1,000×): share as negative | 0.000 | 0.041 | — |
| Drop East Pacific | −0.025 (p = 0.36) | −0.036 (p = 0.46) | −0.341 (p = 0.016) |
| Drop any other single region | −0.061 to −0.097, all p < 0.02 | −0.063 to −0.098 | −0.30 to −0.54, all p ≤ 0.05 |
| Drop any single country | −0.051 to −0.077 (Ecuador most influential) | −0.043 to −0.084 | — |
| Add Indian Ocean Dipole as a second instrument | −0.074 (p = 0.004; Sargan p = 0.16) | −0.069 (p = 0.063; Sargan p = 0.29) | — |
| Better-quality FAO series only (≤4 repeated years, ≤2 big jumps) | −0.042 (p = 0.084), 87 countries | +0.021 (p = 0.59), 50 countries | −0.376 (p = 0.059), 50 countries |
- **The El Nino result rests heavily on the East Pacific** (Ecuador, Central American Pacific coasts), where El Nino is strongest and also collapses upwelling and nutrients, not just warms the water. Without that region the estimate shrinks to −2.5% and is not significant. This sharpens the exclusion-restriction caveat: in the East Pacific, "El Nino heat" includes a productivity shock.
- **Nearshore El Nino effect is fragile to data quality**; total ex tuna survives (−4%, p = 0.08) with weaker precision.
- **The long difference is robust** to dropping any region and to the cleaner-data sample (point estimate unchanged).
- Revised reading: the cleanest causal statement is *"El Nino-driven warm-ocean shocks reduce coastal catch, about 4–7%, concentrated in the strongly affected East Pacific"*; the long-run nearshore decline in fast-warming countries is the most robust pattern in the project, though cross-country.

**(g) Rough seas (ERA5 waves and wind, all 130 countries, 1982–2023)** [30], [33]
Rough day = daily maximum wave height > 2.5 m or wind > 10 m/s at the near-coast EEZ points (country average: mean 49 days a year; within-country SD 11; correlation with heatwave days 0.02).
- *Does El Nino change sea state?* El Nino-predicted heat goes with slightly **calmer** coasts: about 2 fewer rough days a year per 30 predicted heatwave days (p = 0.009; 2.6 fewer with region-by-year FE, p = 0.001). Calmer seas would make fishing easier, so this channel would push catch up, not down.
- *Do rough seas lower annual catch?* Not detectably at the country-year level (nearshore: this year −0.03, last year −0.05 per 30 rough days, both n.s.; finfish −0.09, p = 0.08). Fishers can shift trips within the year, and a country average is a coarse measure.
- *El Nino 2SLS with rough-sea controls:*
| Outcome | Main | + rough days (this and last year) | + rough days, rain, cyclones |
|---|---|---|---|
| Total ex tuna (114 countries) | −0.068 (p = 0.007) | −0.071 (p = 0.016) | −0.075 (p = 0.019) |
| Nearshore (102) | −0.070 (p = 0.073) | −0.079 (p = 0.082) | −0.085 (p = 0.076) |
| Nearshore finfish (85) | −0.086 (p = 0.039) | −0.101 (p = 0.029) | −0.111 (p = 0.024) |
- Panel: nearshore last-year heat unchanged with rough-sea controls (−0.049, p = 0.028).
- Reading: **the El Nino catch drop is not "fishers stayed home because of bad weather".** El Nino years are, if anything, calmer, and controlling for rough days leaves the estimate the same or slightly larger. This closes the weather-and-effort channel for the instrument; currents and nutrients remain (see f).

**(h) Nutrients: upwelling and plankton (chlorophyll)** [34], [35]
Upwelling index = offshore wind-driven (Ekman) transport from ERA5 monthly wind stress, 1982–2023 (positive = upwelling; checks out: Peru, Namibia, Western Sahara, Senegal, Oman, Somalia strongly positive). Plankton = satellite chlorophyll (ESA Ocean Colour CCI v6, monthly 4 km, averaged over each 0.5° coastal cell; log10), 1998–2023.
- *Does El Nino heat change them?* Upwelling: no (−0.29 mN/m², SE 0.37). Chlorophyll: **yes**, −6.5% per 30 predicted heatwave days (log10 −0.029, SE 0.007, p < 0.001); not significant in the East Pacific alone (small sample).
- *El Nino 2SLS with controls:*
| Outcome | Main | + upwelling | Main, 1999–2023 | + chlorophyll, 1999–2023 | + both |
|---|---|---|---|---|---|
| All except tuna | −0.068 (0.025) | −0.069 (0.025) | −0.106 (0.047) | −0.110 (0.051) | −0.113 (0.051) |
| Nearshore | −0.070 (0.038) | −0.071 (0.038) | −0.100 (0.049) | −0.112 (0.056) | −0.114 (0.056) |
| Nearshore finfish | −0.086 (0.041) | −0.091 (0.041) | −0.126 (0.050) | −0.128 (0.055) | −0.133 (0.055) |
(SEs in parentheses.) Controlling for this year's and last year's plankton does **not** shrink the estimate.
- *Split by each country's plankton response to El Nino (1998–2023):* where El Nino lowers chlorophyll (55 countries) all-except-tuna −0.079 (0.036, p = 0.03); where it does not (59) −0.020 (0.038, n.s.). Nearshore: −0.084 (p = 0.13) vs −0.037 (n.s.). The gap is not statistically significant (difference ≈ 0.06, SE ≈ 0.05). Split by upwelling response: similar in both groups.
- Reading: **El Nino heat does lower coastal plankton, but the plankton level does not absorb the catch effect**, so the drop is not simply "less food". The effect is larger where heat and plankton loss come together, so heat and nutrients cannot be fully separated; keep "warm-ocean shock". Caveat: chlorophyll is itself partly caused by heat (a "bad control"), and a country-year average is coarse.

**(i) A few countries or years?** [36] Dropping any single year: all except tuna −0.058 to −0.082, nearshore −0.057 to −0.093. Drop the three strongest El Nino years (1983, 1998, 2016): −0.067 (SE 0.040) / −0.088 (0.071); drop all seven El Nino peak years: −0.071 (0.052) / −0.127 (0.067). 1983–2002 only −0.050 (0.030), 2003–2023 only −0.080 (0.034). Drop the five most influential countries at once: all except tuna −0.051 (0.019, p = 0.009); nearshore −0.034 (0.029, n.s.). Reading: not driven by one year or country; the size holds without the big El Nino years but precision falls; nearshore depends more on a few East Pacific and Pacific-island countries.

**Bottom line after all causal checks:** the cleanest causal statement is that **large, El Nino-driven warm-ocean shocks reduce coastal catch by about 7% in the same year** (robust to rain, storm and rough-sea controls, spatial SEs and detrending). Long-run nearshore declines are larger where coasts warmed faster relative to their normal range, but this is cross-country. The earlier "dip the year after" is not robust and should go in the appendix.

### 4.3d Reef fish surveys: fewer fish, or less fishing? [28], [29]
Divers' fish counts do not depend on how much people fished that year. Data: Reef Life Survey (fixed sites, resurveyed; tropical realms) and NOAA reef fish surveys (Puerto Rico, USVI, Florida, Hawaii, American Samoa, Guam/CNMI, Pacific Remote Islands, 2013–2024; NCCOS Caribbean 2001–2012). Heat at each site's 0.5° cell (same heatwave definition). Estimation sample: 3,943 unit-years, 2,142 units, 45 countries/territories, 2001–2025; 88% Reef Life Survey, mostly Australian reefs. Unit + area-by-year FE (ecoregion or survey program), SEs clustered by heat cell.
| Fish group (log density per 100 m²), per 30 heatwave days | Same year | 1 year later | 2 years later | Placebo (next year) |
|---|---|---|---|---|
| All fish | −1.4% (n.s.) | +1.2% (n.s.) | +0.3% | +0.6% (n.s.) |
| Fished families (snappers, groupers, parrotfish, surgeonfish, jacks…) | −4.4% (p = 0.12) | **−5.7% (p = 0.017)** | +4.1% (n.s.) | +0.6% (n.s.) |
| Herbivores (parrotfish, surgeonfish, rabbitfish) | −0.2% | **−8.3% (p < 0.001)** | +4.0% (p = 0.12) | +4.6% (n.s.) |
| Butterflyfish (coral feeders) | −1.3% | +0.3% | −3.6% (p = 0.10) | −1.6% |
| Small non-target fish (damselfish, wrasses, gobies…) | −0.6% | +2.1% | −1.1% | 0.0% |
- Same place and year: fished families fall 7.8% more than small non-target fish the year after heat (p = 0.006); herbivores 10.4% more (p = 0.001).
- Fragile to the comparison: with only year FE (comparisons across the world, not within region) everything is ≈ 0. The El Nino instrument at site level is weak-ish (F = 12) and gives no effect. NOAA sites alone: no effect (small sample); the result comes from Reef Life Survey sites.
- Reading: **after a local heatwave, larger, mobile, fished species thin out on that reef the next year and recover within about two years; small resident fish do not change.** This fits fish moving away from hot reefs (or dying) temporarily rather than permanent collapse, and matches the short national catch dip that fades. It suggests part of the catch drop is "fewer fish on the reef", not only "less fishing", but it is suggestive (within-region comparisons, mostly Australian sites).
- Biomass (kg per 100 m²) moves the same way but is not significant.

**Tension:** long differences (between countries) are larger than what the distributed lag (within countries) allows. Either country characteristics that go with faster warming explain part of the long-run gap, or within-country designs absorb slow damage into fixed effects. The data cannot separate these. Report both.

**Event studies:**
- **First 120+ day year** [19]: 96 of 102 countries are eventually treated; pre-period flat, **no drop after** (nearshore ATT +0.07, n.s.); finfish trends upward through the event. The design fits poorly (continuous, near-universal, trending treatment). Appendix only.
- **Stacked event study** [23] (43 isolated extreme heatwaves after 5 calm years vs. calm same-region neighbors; 19 from the 2005 eastern Caribbean): nearshore pre flat (+0.04, p = 0.63), post −0.09 to −0.14 (n.s.); reef finfish post about −0.22 (p = 0.04 average) but noisy pre unless 2005 is dropped (then pre +0.02, post −0.20, p = 0.12). Consistent direction and size, underpowered.


### 4.3e Timing: why catch falls "in the El Nino year" but reef fish "the year after" [37], [38]
Daily heatwave flags were rebuilt for all 17,047 points (identical to the published yearly totals) to (a) measure heat in the months before each dated reef survey and (b) see when in the calendar year El Nino heat arrives.
- **El Nino heat straddles two calendar years.** In the 33 most exposed countries, strong El Ninos (1983, 1998, 2016) add about 27 heatwave days in Jul–Dec of the year *before* (rising to +7 days in December) and about 55 days in the El Nino year itself, concentrated in Jan–May (+7 to +8 days a month), fading by October. The year after is normal. So the catch drop "in the El Nino year" comes roughly 6–18 months after the heat starts.
- **The reef delay is not a calendar artifact.** 5,796 dated Reef Life Survey surveys, 1,731 sites (65% surveyed Jul–Dec). With heat measured relative to each survey's date:
| Heat window before survey | Fished species | Herbivores | Non-target |
|---|---|---|---|
| Last 12 months | −2.8% (3.7) | +2.2% (3.1) | −1.9% (4.3) |
| 12–24 months before | **−6.5% (3.2)\*\*** | **−8.5% (2.5)\*\*\*** | +2.4% (3.3) |
| 24–36 months before | **+9.4% (2.1)\*\*\*** | **+10.2% (2.2)\*\*\*** | −4.0% (3.4) |
| Placebo: next 12 months | −4.2% (3.4) | +1.9% (3.4) | −0.2% (2.6) |
  Calendar-year version on the same surveys: fished −6.6% (3.3) same year, −8.2% (2.7) year before, +7.8% (3.8) two years before. Splitting by survey timing, last year's heat lowers counts for surveys early *and* late in the year (fished −9.5% and −7.6%; herbivores −15.3% and −6.9%), so the delay does not come from survey dates.
- **Reading.** Both datasets point to a lag of roughly a year between heat and fewer fish: reef counts fall 12–24 months after the heat; El Nino heat begins in the second half of the year before the catch drop. The "same year" label on the catch result is relative to the El Nino year, not to when the heat started. The significant rebound 24–36 months later (+9–10%) fits fish moving away and returning, or a recruitment pulse, rather than lasting losses. Remaining differences: catch includes non-reef species that react faster, the simple catch regression shows effects in both years (−5.1% now, −4.6% next year), and reef sites are mostly Australia and the US.


### 4.3f Paper robustness round [39], [40]
**(a) Food security with the El Nino instrument** (per 30 heatwave days; this year / last year; SEs clustered by country)
| Outcome | This year | Last year |
|---|---|---|
| Fish production (balance sheets) | −5.5% (2.1)\*\*\* | −5.9% (1.8)\*\*\* |
| Fish exports (balance sheets, t) | −6.2% (2.7)\*\* | −10.3% (2.3)\*\*\* |
| Fish imports (balance sheets, t) | −5.5% (2.9)\* | −4.3% (6.5) |
| Fish supply per person | −0.6% (1.0) | −1.8% (1.8) |
| Fish protein per person | −0.1% (1.0) | −2.0% (1.9) |
| Total protein per person | +0.3% (0.4) | −0.8% (0.3)\*\*\* |
| Calories per person | +0.3% (0.2) | −0.0% (0.2) |
| Food prices relative to CPI | −0.8% (0.5)\* | +1.7% (1.1) (F = 13) |
| Export value, USD (trade data) | +5.0% (5.7) | +5.5% (3.8) |
| Export volume, t (trade data) | −1.8% (3.7) | +1.6% (4.5) |
| Export price, USD per t | +2.0% (2.1) | +5.1% (1.8)\*\*\* |
| Nearshore-species exports, t | −9.9% (8.2) | −11.4% (7.9) |
| Import value, USD | −7.4% (4.7) | +2.6% (3.8) |
Reading: with the instrument, domestic fish **production falls** (matching the catch result) while supply per person, protein and calories stay flat, so national food security is protected. Balance-sheet exports fall strongly, which fits "countries export less to keep domestic supply", **but FAO trade data (product weight) do not show a fall in export volume or value**; export prices rise about 5% a year later. The export story is suggestive, not settled: the two FAO sources disagree (balance sheets convert to live weight and include re-estimation). Imports do not rise.

**(b) Freshwater placebo fails, because of El Nino drought, not sea heat.** El Nino-driven heat predicts lower inland (lake and river) catch: −6.0% (2.8), 51 countries; with coastal rain controls −6.6% (2.9). But local sea heat alone (simple regression, no El Nino) has no effect on inland catch (−2.3%, 2.9); rainfall raises inland catch (+5.7% per SD); and the largest inland fisheries are monsoon countries where El Nino brings drought (India, Bangladesh, Myanmar, Cambodia, Indonesia). So El Nino reaches freshwater fisheries through drought. For the marine result: controlling for inland catch moves it only from −7.3% (3.4) to −6.0% (3.2) in the 51 countries with both. Implication for the paper: El Nino has non-heat effects on fisheries on land; rain controls do not change the marine estimate, but this strengthens the case for calling it an El Nino warm-ocean shock and for the rain/storm/sea-state controls.

**(c) FAO data quality.** FAO estimated or imputed some catch in 40% of country-years (mean 28% of tonnes).
| | All, no tuna | Coastal | Coastal fish |
|---|---|---|---|
| Main | −6.8% (2.5)\*\*\* | −7.0% (3.8)\* | −8.6% (4.1)\*\* |
| Official FAO values only | +0.4% (5.2); last year −8.4% (4.3)\* | −6.7% (5.8) | −10.3% (5.8)\* |
| Drop country-years with any imputation | −6.3% (3.9) | −2.3% (4.2) | −4.2% (3.6) |
| Drop country-years more than half imputed | −7.0% (2.9)\*\* | −7.5% (4.3)\* | −10.3% (4.7)\*\* |
Point estimates mostly hold but precision drops; the official-only series has holes wherever FAO filled in values, so it is noisy. Dropping heavily imputed country-years leaves the result intact.

**(d) Inference.** Two-way clusters (country and year): −6.8% (1.6)\*\*\*; Driscoll–Kraay: −6.8% (2.6)\*\*. But the first-stage F falls to about 9 (two-way) and 8 (Driscoll–Kraay): when errors are allowed to be correlated within years, the instrument is borderline weak. Weak-IV-robust inference (Anderson–Rubin) under all three error structures:
| | SEs | Main estimate (F) | AR joint p | Just-identified estimate (F) | AR 95% set |
|---|---|---|---|---|---|
| All, no tuna | Country clusters | −6.8% (2.5), F 79 | 0.0007 | −7.5% (2.5), F 109 | [−13.2%, −3.0%] |
| All, no tuna | Two-way | −6.8% (1.6), F 9.4 | < 0.001 | −7.5% (1.6), F 17.5 | [−13.5%, −5.2%] |
| All, no tuna | Driscoll–Kraay | −6.8% (2.6), F 8.4 | 0.054 | −7.5% (2.9), F 16.6 | [−15.0%, −1.8%] |
| Coastal | Country clusters | −7.0% (3.8), F 69 | 0.14 | −6.5% (3.8), F 97 | [−14.8%, +0.5%] |
| Coastal | Two-way | −7.0% (3.2), F 9.1 | 0.005 | −6.5% (3.5), F 16.9 | [−16.0%, +0.3%] |
| Coastal | Driscoll–Kraay | −7.0% (3.3), F 7.6 | 0.19 | −6.5% (3.8), F 15.1 | [−15.3%, +2.7%] |
The low F comes from the second instrument (last year's exposure) and the two-endogenous-variable setup; with one instrument the F stays above 15 under every error structure. The Anderson–Rubin 95% set for all sea catch without tuna excludes zero under all three, so the main result does not depend on a strong first stage. Coastal: same size, the set just includes zero, as with the standard 2SLS test.

**(e) Event study around the three strongest El Ninos** (reduced form, stacked, per 30 days of predicted exposure, reference = 2 years before): k = −4: +2.2% (9.4); −3: +3.1% (7.3); −1: +0.4% (5.8); **0: −12.0% (8.3), p = 0.15**; +1: +0.1% (8.1); +2: +9.8% (10.0); +3: +7.4% (10.0). No pre-trend, a drop in the El Nino year and recovery afterwards; imprecise with only three events.


**(g) Long run: was the coastal loss offset?** [40] Long differences 1995–2004 → 2014–23, region FE, same countries. Coastal catch −0.355 (0.134)\*\*\*, 99 countries; **non-coastal catch (no tuna) +0.015 (0.141)**; coastal share of catch −0.049 (0.024)\*\*; all sea catch no tuna on the same countries −0.097 (0.119); **marine fishers +0.072 (0.084)**; **coastal catch per fisher −0.430 (0.165)\*\***; all catch per fisher −0.165 (0.141). Reading: neither species switching (other catch did not rise) nor more efficient fishing (catch per fisher fell) offset the coastal loss. The earlier "total catch unchanged" (−0.00, 113 countries) was on a broader sample; on matched countries the total falls about 10%, roughly what a one-third coastal share implies, but imprecisely.

### 4.4 Alternative explanations (Caribbean) [09]
The heat effect is unchanged or larger after controlling for coral bleaching stress (DHW), sargassum (2010–2018), lionfish establishment, and dropping conch-dominated fisheries; it holds in 2010–2018 before coral disease (SCTLD) reached the Caribbean; it survives dropping FAO-imputed values. Lionfish has its own effect (≈ −6% per year since arrival, p ≈ 0.05). Economy controls: uninformative (small sample).

### 4.5 Insulation: national food security [11], [18]
| Outcome | Result |
|---|---|
| Food-fish imports (tonnes, USD; fresh/frozen; staples) | No response (−4% to +3% per 30 days, n.s.). Can't rule out full substitution: local nearshore catch ≈ half of import tonnage, so full replacement ≈ +2%. |
| Exports (value) | −8% to −10% after heat, but **fails placebo** and trends; nearshore-species exports (lobster, conch) no effect; tuna exports −16% (p = 0.021, Caribbean + tier 1), trend-sensitive. |
| Fish supply per person | No decline (Caribbean, pooled, global); slight rise in import-dependent countries (+1.9%, p = 0.023) |
| Total kcal, protein, animal protein, meat | No response; total kcal −0.1% per 30 days (n.s.) |
| Relative food price | No response (−0.1% to −0.5%, n.s.; 22–105 countries) |
| By import dependence (global) | Even the most self-supplied countries (Myanmar, Senegal, Bangladesh, Tanzania, India, Sierra Leone…) show no decline in fish supply or diets |
**Why:** nearshore catch is a small slice of national fish supply (fish ≈ 13.5% of Caribbean animal protein; a 4% nearshore drop ≈ 1% of fish supply ≈ 0.1% of animal protein).

### 4.6 Who bears the cost, and what helps [13], [15]
| Channel | Result | Status |
|---|---|---|
| MPAs (counts, no-take, management plans, area; pre-2010) | No protective effect; apparent "bigger loss with management plans" disappears with country trends (driven by NW Caribbean geography and reporting quality) | Null |
| Diversification of catch portfolio | No buffering of total catch (low power) | Null |
| Switching to pelagics (FAD-type fisheries) | After heat, catch shifts toward pelagics where FAD-type fisheries already existed (+0.098 per SD, bootstrap p = 0.008), but placebo also positive and trends remove it | Suggestive |
| Parrotfish bans (Bermuda 1993, Belize 2009, TCI 2011, Aruba 2017, DR 2017–20, SVG 2019) | After a ban the reef-finfish heat effect is offset (+0.113, p = 0.04); randomization inference p = 0.19; bans followed declines | Suggestive |
| Fishers (FAO employment) | No average effect; in tourism-dependent economies fishers fall 2 years after heat (−0.036 per SD, p = 0.001, 7 Caribbean countries; −0.028, p = 0.084, 39 global) | Suggestive |
| Insurance (COAST), social protection | Not testable (too few, too recent) | Discussion only |

---

## 5. Paper framing

### 5.1 Working title options
- *Hot Water, Full Plates: Marine Heatwaves, Reef Fisheries, and Food Security in Tropical Economies*
- *Local Damage, National Insulation: Marine Heatwaves and Fisheries in 130 Tropical Countries*

### 5.2 Draft abstract
> Marine heatwaves have become longer and more frequent across the tropics. Using daily satellite sea-surface temperatures for 17,000 coastal grid points in 130 tropical countries (1982–2023), I construct country-level marine heatwave measures and link them to fisheries, trade and food-supply data. Field surveys of 10,000 reef sites confirm that heatwaves cause coral bleaching in a dose-response pattern. Countries whose coastal waters warmed most between 1995–2004 and 2014–2023 experienced the largest declines in nearshore (reef and coastal) catch — about 30% per additional 30 heatwave days a year — a pattern not explained by earlier catch trends, while total catch shows no relationship. Year-to-year designs show a short-lived dip after hot years but cannot cleanly separate shocks from trends. National fish supply, diets and food prices do not respond, even in countries that rely on their own catch, because nearshore fisheries are a small share of national fish supply. The costs of marine heat are therefore local — borne by fishing communities — rather than national, and suggestive evidence points to herbivore protection, offshore fish-aggregating devices and exit into tourism as margins of adjustment.

### 5.3 Paper structure
1. **Introduction:** heatwaves, reef dependence, food-security concern; question; preview: damage at reefs and nearshore fisheries, insulation at the national level.
2. **Background:** coral bleaching biology; Caribbean and tropical reef fisheries; trade dependence of small islands.
3. **Data:** OISST heatwaves (definition, grid, near-coast rule); FAO catch and the nearshore split (with data-quality discussion); trade, Food Balance Sheets, CPI; bleaching surveys.
4. **Empirical strategy:** panel with region-year FE; heatwave-size bins; long differences; why event studies fit poorly (continuous, near-universal, trending treatment) and the stacked design.
5. **Results I — mechanism:** heat → bleaching (Table/Figure).
6. **Results II — catch:** long differences (main table), short-run panel and bins, finfish vs. shellfish, stacked event study; robustness and alternative explanations.
7. **Results III — insulation:** imports, exports, fish supply, diets, prices; by import dependence.
8. **Results IV — who bears the cost and what helps:** fishers and tourism; parrotfish bans; FADs; MPAs (null).
9. **Discussion:** identification limits, data quality (rising FAO imputation), policy (reef protection, FADs, insurance like COAST, social protection, trade).
10. **Conclusion.**

### 5.4 Suggested tables and figures
| # | Content | Source |
|---|---|---|
| Fig 1 | Map of change in heatwave days 1995–2004 → 2014–23 (130 countries) | to make |
| Fig 2 | Bleaching by heatwave-size bin (site level) | [22], to plot |
| Fig 3 | Long-difference scatter: Δ nearshore catch vs. Δ heatwave days | to make |
| Fig 4 | Heatwave-size bins for nearshore / finfish / total | [18], to plot |
| Fig 5 | Stacked event study | [23] `fig_stacked_event_study.png` |
| Fig A | First-crossing event study; distributed lag | [19], [20] |
| Table 1 | Summary statistics | to make |
| Table 2 | Long differences (Caribbean, global; pre-trend check) | [16], [18] |
| Table 3 | Short-run panel, bins, finfish/shellfish, with placebo and trends | [06], [18] |
| Table 4 | Insulation outcomes | [11], [18] |
| Table 5 | Alternative explanations | [09] |
| Table 6 | Policy / who bears the cost | [13], [15] |

### 5.5 Wording to use and avoid
- **Use:** "associated with", "consistent with cumulative reef degradation", "national food supply is insulated", "suggestive evidence".
- **Avoid:** "heatwaves cause a 30% drop in catch", "no adaptation", "threshold effect" (say "losses concentrated in years after extreme heatwaves, descriptively").

---

## 6. Limitations
1. **Identification of catch effects:** heat trends upward almost everywhere; year-to-year designs fail placebo tests; long differences rely on cross-country variation.
2. **Event studies:** treatment is continuous and near-universal (96 of 102 countries eventually cross 120 days); the stacked design has only 43 events.
3. **Few clusters** in Caribbean and policy analyses (15–25 countries); inference relies on bootstrap / randomization inference.
4. **Catch ≠ fish stocks:** no effort data; biology vs. fisher behavior not separated.
5. **FAO data quality:** imputation (rising), flag-state attribution, unidentified species, repeated values, reporting breaks.
6. **Nearshore/offshore split** is a judgment call.
7. **Fixed heatwave baseline** (1982–2011) builds a trend into heatwave days (standard practice, but it ties "heatwave" to "warming").
8. **Waves and wind** are country-year averages of rough days (ERA5, §4.3c g); no data on actual fishing trips.
9. **Bleaching surveys** are partly response-driven.
10. **Many tests:** report the number of estimated coefficients; emphasize consistency across designs.
11. **Community costs are inferred,** not measured (no household or fishing-town data).

---

## 7. Gaps and next steps (priority order)
0. **Causal tightening still open** (rain/storm controls, Conley SEs and detrended heat done, §4.3c): synthetic control for the 2005 Caribbean event; sub-national catch; reef fish surveys (separate "fish fell" from "fishers fished less").
1. **Paper tables and figures** (§5.4).
2. ~~Spatially robust (Conley) standard errors~~ — done, §4.3c.
3. **Long-difference robustness:** income, population, governance, tourism and fisher controls done (§4.3c e); still open: other periods, catch weights.
4. **Sea Around Us artisanal catch by EEZ** as an alternative outcome (flag-state and under-reporting).
5. **Reef fish surveys** for the middle link (heat → reef fish): NOAA Puerto Rico / USVI fish surveys (open), MERMAID (Indo-Pacific, open API), Reef Life Survey; AGRRA and Reef Check by request.
6. **Sub-national catch** (landings by port/region) for within-country spatial variation.
7. **Fishing effort** (fleet size, trips) to separate fish from effort.
8. **SCTLD country dates** (AGRRA) and **conch quota / closure data** (CITES).
9. **Scripts 02–03** (Caribbean ERA5 waves and wind) were not re-run in the cloud; the global rough-sea data (30, 33) replace them for the main analysis.

---

## 8. Discussion points and policy
- **Insulation through trade** protects national food supply, but makes small islands' fishing communities the ones exposed — a distributional, not aggregate, problem.
- **Reef protection:** parrotfish (herbivore) protection is the one conservation measure with suggestive evidence; MPAs as designated show none (designation ≠ enforcement; MPAs can't stop warming).
- **Adaptation tools:** moored FADs (shift effort offshore), parametric insurance (CCRIF COAST: Grenada and Saint Lucia since 2019; Anguilla, Barbados, Saint Vincent, Turks and Caicos later), shock-responsive social protection (cash top-ups after hurricanes in Jamaica and Dominica).
- **Data quality as a finding:** rising FAO imputation means official statistics increasingly cannot see shocks.
- **Nutrition:** stable calories may hide a shift from fresh local fish to imported processed fish.

---

## 9. Reproducibility

### 9.1 Run order (all scripts set `data_dir` / `DATA_DIR` at the top)
| Step | Script | What it does |
|---|---|---|
| 01–04 | original pipeline | Caribbean weather data (ERA5, OISST), panel, wave/wind and heat/hurricane models |
| 05 | `05_extensions_data.py` | FAO catch files and robustness outcomes; SIDS EEZ points; cyclone hits; SIDS OISST and heatwaves |
| 06 | `06_robustness_and_extensions.Rmd` | Caribbean short/long panel checks, trends, intensity |
| 07 | `07_sids_models.Rmd` | SIDS and pooled models |
| 08–09 | `08_confounders_data.py`, `09_confounder_checks.Rmd` | Bleaching stress, sargassum, lionfish, economy, conch; alternative explanations |
| 10–11 | `10_trade_data.py`, `11_trade_models.Rmd` | Trade, fish supply, total diet, food prices; insulation |
| 12–13 | `12_mpa_data.py`, `13_mpa_models.Rmd` | MPAs and governance |
| 14–15 | `14_policy_data.py`, `15_policy_models.Rmd` | Diversification, fishers, parrotfish bans |
| 16 | `16_long_differences.Rmd` | Caribbean long differences |
| 17–18 | `17_global_data.py`, `18_global_models.Rmd` | Global tropical panel: heat, catch, insulation, long differences, fishers |
| 19 | `19_event_study.Rmd` | First-crossing event study |
| 20 | `20_distributed_lag.Rmd` | Distributed lag |
| 21–22 | `21_reef_bleaching_data.py`, `22_reef_bleaching_models.Rmd` | Bleaching surveys; mechanism |
| 23 | `23_stacked_event_study.Rmd` | Stacked event study |
| 24–25 | `24_causal_data.py`, `25_causal_designs.Rmd` | Reef vs. non-reef families within country-year; El Nino instrument |
| 26–27 | `26_robustness_data.py`, `27_robustness_checks.Rmd` | Rain/storm controls for the instrument; Conley SEs; detrended heatwaves |
| 28–29 | `28_reef_fish_data.py`, `29_reef_fish_models.Rmd` | Reef fish surveys (NOAA, Reef Life Survey): heat and fish on reefs |
| 30, 33 | `30_rough_sea_data.py`, `33_rough_sea_models.Rmd` | ERA5 rough-sea days; El Nino and sea state, catch and rough seas |
| 31 | `31_more_robustness.Rmd` | Anderson-Rubin, permutation, leave-one-out, Indian Ocean Dipole, data-quality sample |

### 9.2 Data on Google Drive
- **Uploaded (30 Nov 2026):** global files — `Raw Data`: `coords_tropical_nearcoast.csv`, `country_region_global.csv`, `mhw_country_year_global.csv`, `hits_global.csv`, `fishers_panel.csv`, `wb_panel.csv`, `coords_sids_tier1/2.csv`; `Final Data`: `fish_*_global*.csv`, `trade_panel_global.csv`, `fish_supply_panel_global.csv`, `food_total_panel.csv`, `food_prices_panel.csv`, `results_global_*.csv`.
- **Not uploaded (regenerate by running the scripts):** Caribbean/SIDS outputs of 05, 08, 10, 12, 14 (e.g. `fish_*_carib*.csv`, `fish_*_sids_tier*.csv`, `mhw_country_year_sids_tier*.csv`, `hits_carib.csv`, `dhw_country_year.csv`, `sargassum_july_country_year.csv`, `lionfish_gbif.csv`, `mpa_country_year.csv`, `gov_eff.csv`, `trade_panel.csv`, `fish_supply_panel.csv`), point-level heatwaves and bleaching site-years from 21.
- **Big downloads** (OISST global files, FAO zips, EEZ and coastline files) go to `Downloads`; script 17 cell 3 needs ~1.5 GB memory per worker.
