# Project notes: marine heatwaves and island fisheries

*Status as of 30 Nov 2026. Covers everything done so far on the catch (fish production) outcome, before moving on to imports.*

---

## 1. Question and design

**Question.** Do ocean shocks (marine heatwaves, hurricanes, waves, wind) reduce fish catch in small island economies, and if so, through what channel?

**Main model** (two-way fixed effects, OLS):

$$\ln(\text{Catch}_{it}) = \beta_1 \text{MHW}_{it} + \beta_2 \text{MHW}_{i,t-1} + \alpha_i + \gamma_t + \varepsilon_{it}$$

- $i$ = country, $t$ = year. $\alpha_i$ = country fixed effects (permanent differences: size, fleet, reporting habits). $\gamma_t$ = year fixed effects (anything hitting the whole region in a year: prices, COVID, basin-wide warm years). In pooled samples with other oceans: year effects by ocean region.
- MHW = marine heatwave days per year (NOAA OISST daily, Hobday definition: 5+ days above the 90th percentile for that calendar day, 1982–2011 baseline), averaged over the country's EEZ grid points.
- Standard errors clustered by country; wild cluster bootstrap (Webb weights) for the key terms because there are only ~20–40 clusters.
- **Identification:** heatwave timing is weather, so it is plausibly as good as random once country and year effects are removed. The comparison is: in a given year, did countries with more heatwave days than usual catch less than usual, relative to countries with fewer? (Dell, Jones & Olken 2014 is the standard reference.)

**Models** (all log catch, country + year FE, clustered by country):

| Model | Variables | Where |
|---|---|---|
| c1–c7 | waves, storm days, max wind, wind components, SST anomaly, lags (c3 = original baseline) | script 03 |
| h3 | heat-stress degree-months (now + lag) | script 04 |
| d1 | direct hurricane hits, 64 kt+ within 150 km (now + lag) | script 04 |
| f1 | h3 + d1 + waves + wind | script 04 |
| **m1** | **heatwave days (now + lag)** | script 04 (main) |
| **f2** | **m1 + hurricane hits + waves + wind** | script 04 (main) |
| h2 | m1 + hurricane hits, no waves/wind | scripts 06, 07 (long panel; ERA5 waves/wind only built for 2010–2023 Caribbean) |

---

## 2. Data built in this session

| Item | Source | Notes |
|---|---|---|
| Heatwave file, Caribbean | NOAA OISST daily, re-downloaded 1982–2023 | **No missing days.** Identical to the Drive file (max change 3 days in any country-year), so the "1992–98 / 2021–23 gaps" note was out of date. |
| Catch files | FAO FishStat global capture, 2026.1.0 release | Script reproduces the original nearshore / offshore / total files to within 0.03 t. The species-group split is now documented in the README. |
| New catch outcomes | same | nearshore finfish, nearshore shellfish, nearshore broad (+ unidentified fish), total minus tuna |
| 26 new island economies | Marine Regions EEZs, OISST, IBTrACS (all basins), FAO | Tier 1: 16 island states (Pacific, Indian Ocean, West Africa). Tier 2: 10 island territories. EEZ points built with the same rules as the Caribbean file (verified: rebuilds all 1,316 Caribbean points). |
| Coral bleaching stress | NOAA Coral Reef Watch, degree heating weeks, 1985–2023 | Matches known events (2005, 2010, 2023). |
| Sargassum | NOAA NCEI 0190272 (USF), July coverage maps 2011–2018 | Big years 2015 and 2018. No country-level data after 2018. |
| Lionfish arrival | GBIF records, Caribbean | Year of 3rd record used as "established" (2006–07 Bahamas → ~2014–16 southern Caribbean). |
| Economy | World Bank API | GDP per capita, tourism receipts and share of exports, remittances. Missing for French territories and a few small islands. |

All code is on GitHub (branch `claude/confident-tesla-of983t`): `05_extensions_data.py`, `06_robustness_and_extensions.Rmd`, `07_sids_models.Rmd`, `08_confounders_data.py`, `09_confounder_checks.Rmd`. **The data files these scripts produce are not on your Google Drive yet:** run 05 and 08 on your laptop (or ask me to upload the files).

---

## 3. Main findings

### 3.1 Headline: heat lowers nearshore catch the following year

| Sample | Effect of last year's heatwaves (per SD ≈ 60–70 days) | p | bootstrap p |
|---|---|---|---|
| m1, Caribbean 2010–2023 | −0.092 | 0.015 | 0.021 |
| m1, no_breaks sample | −0.116 | 0.002 | 0.003 |
| f2 (adds hurricanes, waves, wind) | −0.089 | 0.016 | 0.019 |
| m1, Caribbean 1983–2023 | −0.080 | 0.011 | |

- In words: about **8–12% less nearshore catch the year after** a year with ~60–70 more heatwave days than usual. Per 30 heatwave days: about −4%.
- **No same-year effect.** The lag fits biology: heat → coral bleaching and habitat loss → fewer reef fish the next season.
- **Nothing** for offshore pelagic, total marine, total minus tuna, or broad nearshore. Aggregating species groups hides the effect.
- Hurricanes, waves and wind are not significant once heat is in the model and barely change the heat coefficient.

### 3.2 The effect is a threshold, driven by extreme heatwaves

Effect of last year's heatwave size, relative to a mild year (0–30 days):

| | 30–60 days | 60–120 days | **120+ days** |
|---|---|---|---|
| Caribbean, nearshore | +5% (n.s.) | −9% (n.s.) | **−18% (p = 0.015)** |
| All 41 countries, nearshore | +2% | −15% (n.s.) | **−32% (p = 0.022)** |
| All 33 countries, reef finfish | −3% | −12% (n.s.) | **−34% (p = 0.018)** |

- **Cumulative intensity** (°C × days) predicts losses best (p = 0.003); peak temperature alone does not. Duration matters, as in coral biology.
- Coral Reef Watch's bleaching measure (DHW) does **not** predict catch and does not absorb the heatwave effect (the heat coefficient actually grows when DHW is added). Heatwave *duration* is the better predictor.

### 3.3 Reef finfish versus shellfish

| | Lag effect | With country trends | Placebo (next year's heat) |
|---|---|---|---|
| All nearshore | −0.092 (p = 0.015) | −0.033 (p = 0.38) ✗ | −0.06 (p = 0.17) |
| **Reef finfish** | **−0.166 (p = 0.055)** | **−0.094 (p = 0.051)** ✓ | **−0.008 (p = 0.86)** ✓ |
| Shellfish (conch, lobster, crab) | −0.093 (p = 0.044) | −0.032 (p = 0.49) ✗ | −0.095 (p = 0.10) ⚠ |

- The **finfish** effect is larger, partly survives country trends, and passes the placebo test: the pattern a real biological effect should show.
- **Shellfish** carry the trend problem. Conch is quota- and closure-managed (Jamaica's conch catch goes 3,750 t → 0 → 1,955 t; Bahamas conch 5,273 t → 1,024 t), so shellfish catch partly reflects management and long-run overfishing.

### 3.4 Adding 26 other island economies

| Sample | Nearshore lag | Reef finfish lag |
|---|---|---|
| SIDS alone (tier 1 or 1+2) | −0.05 to −0.07, n.s. | −0.04 to 0.00, n.s. |
| **Caribbean + tier 1 (34 / 26 countries)** | −0.108 (p = 0.072) | **−0.159 (p = 0.016)** |
| **All three groups (41 / 33)** | −0.093 (p = 0.10) | **−0.106 (p = 0.047)** |

- SIDS alone are too noisy: few countries with usable nearshore data, and FAO reef catch for the Pacific is badly reported.
- Pooled, the finfish effect holds and passes the placebo test.
- The new countries did **not** provide extreme pre-2010 heatwaves. 1998 was moderate by this definition (Maldives 70 days, Palau 92). The only extreme pre-2009 heatwave in all 51 countries is the **2005 eastern Caribbean** event.

---

## 4. Robustness evidence

### Survives ✓
| Check | Result |
|---|---|
| Wild cluster bootstrap | p = 0.003–0.021 |
| Use 2009 heat for the 2010 lag (keeps all 14 years) | −0.088 (p = 0.022) |
| Drop countries with unreliable nearshore series | −0.090 (p = 0.024) |
| Drop repeated or straight-line (filled-in) values | −0.088 (p = 0.009) |
| **Drop FAO-imputed values** (status "I") | −0.040 per 30 days, unchanged; finfish 2010–23 −0.091 (p = 0.040) |
| Leave one country out | always −0.068 to −0.103 |
| no_breaks sample | −0.114 (p = 0.003) |
| Control for hurricane hits | unchanged |
| **Bleaching (DHW)** | heat effect unchanged or larger |
| **Sargassum** (2010–2018) | heat −0.037 with or without sargassum |
| **Coral disease (SCTLD)**, 2010–2018 only (before it reached the Caribbean) | −0.037 (p = 0.040), same as with later years |
| **Lionfish** (established / years since arrival) | heat unchanged (−0.050 to −0.060) |
| **Management:** drop conch-dominated countries (Jamaica, Puerto Rico, Saint Kitts and Nevis, Saint Lucia, Turks and Caicos) | −0.042 per 30 days (p = 0.004) |

### Does not survive / warning signs ✗
| Check | Result | Reading |
|---|---|---|
| **Country-specific linear trends** | −0.03 to −0.04, n.s. (all samples) | Effect may partly reflect slow co-movement: countries warming fastest (Cuba, Jamaica, Bahamas, Turks and Caicos, Haiti) also lost catch, while the eastern Caribbean barely warmed and gained catch. Could also be over-controlling with short panels. Finfish survives better (p ≈ 0.05). |
| **1983–2009 only** | ≈ 0 | Extreme heatwaves are almost all after 2009 (99 vs 15 country-years with 120+ days), so "threshold" and "something changed after 2010" can't be separated. Finfish per-day slope is similar before and after 2010 (difference n.s.), which favors the threshold reading. |
| **Placebo**, all nearshore | lead −0.06 (p = 0.17); lag drops to p ≈ 0.13 | Borderline; clean for finfish. |
| **1983–2018 sample** (dropping 2019–23) | −0.012 (n.s.) | Losing 2019–2023 removes many extreme heatwaves; 2010–2018 alone still shows the effect, so SCTLD is not the explanation. |

### Other variables' own effects (independent of heat)
- **Lionfish:** catch about 6% lower per year since establishment (p ≈ 0.05). It supports part of the "catch was falling anyway" story without removing the heat effect.
- **Sargassum:** no effect on finfish; positive for shellfish (probably noise).
- **Economy:** the World Bank sample is smaller (1995+, ~17 countries), and the heat effect is already insignificant there *before* controls. GDP and tourism controls don't change it. Heat × tourism-dependent for finfish: −0.20 (p = 0.047, only 8 countries), meaning more-touristic islands lose more finfish after heat. Interesting but fragile.

---

## 5. Where we stand

**Defensible claim:**
> Across 41 island economies, extreme marine heatwaves (120+ days) are followed by roughly a one-third drop in nearshore catch the next year, concentrated in reef finfish. Moderate heatwaves show no effect. The finfish effect survives controls for hurricanes, bleaching stress, sargassum, coral disease timing, lionfish, conch management and FAO imputation, and passes a placebo test. The aggregate nearshore effect is sensitive to country-specific trends, and because extreme heatwaves are concentrated after 2010, a threshold effect cannot be fully separated from other post-2010 changes.

---

## 6. Limitations

1. **Few clusters** (22–41 countries): low power, inference relies on bootstrap.
2. **Short effective variation:** the identifying extreme events are almost all 2010–2023.
3. **Trend sensitivity:** country-specific trends remove most of the aggregate effect.
4. **Catch ≠ fish stocks.** No effort data (boats, trips, fishers), so biology and fisher behavior can't be separated.
5. **FAO data quality** (see §8): imputation, estimates, flag-state attribution, unidentified species.
6. **Nearshore/offshore split is a judgment call** by ISSCAAP group (herrings are often coastal; small boats also troll for tuna).
7. **Waves and wind** only exist for the Caribbean 2010–2023, so the long and pooled panels drop them (they never mattered in the short panel).
8. **Heatwave baseline is fixed** (1982–2011), so heatwave days trend upward with warming. That's standard (Hobday), but it links "heatwave" and "trend".
9. **Many tests:** report the number of coefficients and emphasize consistency, not single p-values.
10. **Small check samples:** sargassum (2011–2018), economy (1995+, missing territories) and the tourism interaction (8–10 countries) are underpowered.

---

## 7. Gaps not yet filled

- **SCTLD country dates:** AGRRA and UNEP pages refuse automated access. Tested only by sample cut-off (before mid-2018). A country-by-year disease indicator from AGRRA would be better.
- **Management data:** no CITES conch quota or closure dates collected; tested only by dropping conch-dominated countries and the finfish/shellfish split.
- **Fleet size and fishers:** FAO fleet statistics and fisheries employment were not pulled. They would directly test "catch was falling anyway".
- **Sargassum after 2018:** no country-level product found for 2019–2023.
- **Waves and wind for 1983–2009 and for the SIDS:** needs ERA5 downloads on your laptop (Copernicus key).
- **FAO status flags:** the imputation check was run here but is not yet in the repo scripts.
- **Bootstrap p-values** for the new samples (SIDS pooled, finfish) not yet computed.
- **Data files on Drive:** the outputs of scripts 05 and 08 need to be generated or uploaded.

---

## 8. Is FAO the best catch source?

**Why FAO is still the right main source:** it's official, consistent across all 51 countries, covers 1950–2023, has species detail (which made the finfish/shellfish split possible), is fully reproducible from a public download, and is what most fisheries economics papers use.

**Its weaknesses, shown in our data:**
- **Imputation is rising.** FAO fills gaps when countries don't report (status code "I"). In Caribbean nearshore catch, imputed tonnes rose from **4% (1983–2009) to 16% (2010–2023)**; for SIDS tier 1, from 14% to **45%**. British Virgin Islands and Haiti are 100% imputed in 2010–2023, Suriname 76%, Grenada 62%, Antigua 53%. Imputed values are mostly carried forward, so they flatten real shocks toward zero. *Our result survives dropping them.*
- **Flag-state attribution:** catch is credited to the boat's country, not to where it was caught. This is why Pacific "total catch" is mostly tuna and unrelated to local ocean conditions.
- **Small-scale catch is under-reported**, and much reef catch is "marine fishes not identified", especially in the Pacific.
- **Repeated values** (20% of year-to-year changes in 2010–2023) and **reporting breaks** (Belize, Saint Kitts, Saint Vincent).

**Alternatives:**

| Source | What it adds | Drawbacks |
|---|---|---|
| **Sea Around Us** (reconstructed catch) | Catch **by EEZ** (fixes flag-state), split into **artisanal, subsistence, industrial**, includes unreported catch | Reconstruction smooths and interpolates (can hide year-to-year shocks); ends around 2019; built partly from FAO |
| **National / CRFM statistics** | Closer to the source; some countries publish landings by species or site | Inconsistent across countries; hand collection |
| **Global Fishing Watch** | Satellite-tracked fishing **effort** by EEZ, 2012+ | Mostly industrial vessels; little small-scale reef fishing |
| **RFMO tuna data** (WCPFC, ICCAT, IOTC) | Tuna catch by area / EEZ | Tuna only |
| **FAO fleet and employment** | Number of vessels and fishers | Sparse, also imputed |

**Recommendation:** keep FAO as the main source, add the FAO status-flag filter to the main scripts, and use **Sea Around Us artisanal catch by EEZ (1983–2019)** as the key robustness check. If the effect appears in artisanal catch by EEZ, both the flag-state and the under-reporting critiques are answered.

---

## 9. Points to discuss in the paper

- **Threshold:** only extreme heatwaves matter, which ties into coral bleaching thresholds and the fact that extreme heatwaves are becoming common.
- **Finfish versus shellfish:** where the effect is biological (reef fish) versus management-driven (conch, lobster).
- **Geography:** the northwest Caribbean warmed fastest and lost catch; the eastern Caribbean barely warmed.
- **Measurement:** aggregate "total catch" hides real effects; how catch is classified matters.
- **Data quality as a finding in itself:** rising FAO imputation means official statistics increasingly can't see shocks.
- **Policy:** MPAs and reef protection, conch and lobster management, lionfish control, parametric insurance (CCRIF; COAST covers fisheries in Grenada and Saint Lucia), and the trade buffer (next stage).

---

## 10. Next stage: imports as the outcome

- **Question:** after a heatwave cuts local catch, do island economies import more fish (consumption smoothing), and who can't (food security)?
- **Data:** FAO FishStat trade (fish imports by country, quantity and value), same server as the catch data. Optionally UN Comtrade or BACI for trading partners, and FAO Food Balance Sheets for fish supply per person.
- **Design:** same model, imports as the outcome, plus heterogeneity by pre-period trade openness or tourism dependence.

---

## 11. Stage 2 results: imports, exports, fish supply (30 Nov 2026)

Scripts: `10_trade_data.py`, `11_trade_models.Rmd`. Heat in raw units (per 30 heatwave days). Samples: Caribbean (22 countries in trade data, 16 in fish supply), Caribbean + tier 1 (38 / 30), all (46–47).

**Imports: no detectable response.**
- Food-fish imports (tonnes, value, fresh/frozen, staples): lag effects between −4% and +3% per 30 days, none significant, in every sample and check.
- This does **not** show that islands don't substitute: median Caribbean nearshore catch is about half of food-import tonnage, so fully replacing a 4% catch drop would raise imports by only ~2%, inside the confidence interval. The direct link (imports on heat-driven catch) is too weak to estimate (first-stage F = 1–3).

**Exports: fall after heat, but the evidence is weak.**
- Total food-fish export value: lag −8% to −10% per 30 days (bootstrap p = 0.06 Caribbean, 0.029 Caribbean + tier 1, 0.042 all); after 120+ day heatwaves −30% to −38%.
- But it **fails the placebo**: next year's heat also "predicts" lower exports (lead −0.19, p = 0.039 Caribbean; −0.12, p = 0.046 pooled). It also disappears with country trends and weakens when FAO-estimated values are dropped. That points to slow co-movement (exports declining where heat rises), not a clean shock effect.
- **Nearshore-species exports (lobster, conch, crab, reef fish) show no effect**, so the decline is not the reef channel from stage 1.
- **Tuna/pelagic exports**, Caribbean + tier 1: lag −16% (p = 0.021), −78% after 120+ day heatwaves (p = 0.025); the placebo passes (lead p = 0.20) but country trends remove it. Plausibly heat displacing tuna, a different (offshore) mechanism. Suggestive only.
- Composition: Caribbean exports are lobster 37%, shrimp 20%, unidentified fish 22% (Bahamas 89% lobster, Cuba 74%, Jamaica 63%); tier 1 exports are ~92% tuna.

**Fish supply per person (Food Balance Sheets): no decline.**
- kg per person: slightly *positive* (+1.6% same year, p = 0.013), but the placebo lead is also positive and country trends remove it, so this is co-trending (fish supply rising over time), not an effect of heat.
- Live-weight production, imports and exports in the Food Balance Sheets show no heat effect.

**Reading of stage 2:** at the national level, heatwave-driven losses in nearshore catch are too small relative to total fish supply (dominated by imports) to show up in imports, exports or fish available per person. The cost of heat is likely concentrated on **fishers and coastal communities** (income, jobs) rather than on national food supply. National trade data can't see that.

**Next / open:**
- MPA heterogeneity (does more or better protection shrink the catch shock?).
- Fisher-level outcomes: FAO fisheries employment (`FI_Employment` on the FAO server), prices.
- Exports: species-level checks for tuna (where it's caught vs. where it's exported).

---

## 12. MPA / management heterogeneity (30 Nov 2026)

Scripts: `12_mpa_data.py`, `13_mpa_models.Rmd`. Hypothesis: better-protected or better-managed fisheries lose less catch after heatwaves.

**Measures (as of 2009, before the big heatwaves), from WDPA:** number of MPAs, number of no-take MPAs, share of MPAs with a management plan, MPA area / EEZ area. Controls: heat × government effectiveness (WGI) and heat × log GDP per capita, both 2005–09. The MPA measures are essentially uncorrelated with governance and income (|r| < 0.15).

**Result: no evidence that protection shrinks the shock. If anything the raw pattern is the opposite, but it isn't robust.**
- Without trends, the heat effect is *larger* where more MPAs have management plans: reef finfish, Caribbean −0.090 per SD (p = 0.019), −0.128 (p < 0.001) with governance and income controls; all countries −0.064 (p = 0.063) / −0.103 (p = 0.003). MPA counts and no-take counts point the same way, more weakly; MPA area share shows nothing.
- **This does not survive country-specific trends** (Caribbean finfish −0.030, p = 0.26; all −0.031, p = 0.14).
- The countries with the highest management-plan shares (Bahamas, Cuba, Dominican Republic, Puerto Rico, Anguilla) are the northwestern Caribbean group that warmed fastest and lost catch, so the interaction mostly re-captures that geography and trend.
- Data quality is part of it: management-plan share is negatively correlated with "flat" (repeated or straight-line) catch data (r = −0.67, Caribbean finfish). Countries with management plans also report real catch changes, so their drops are visible. Controlling for flatness, Caribbean finfish keeps −0.085 (p = 0.038); all countries −0.056 (p = 0.12).

**Possible stories if a true "bigger loss with MPAs" effect existed** (for discussion, not established): MPAs placed on the most valuable or most stressed reefs; closures remove fishers' option to shift to other grounds after a shock; adaptive closures after bleaching cut catch by rule.

**Limitations specific to this test:** MPAs aren't randomly placed; WDPA records designation, not enforcement ("paper parks"); no-take area is mostly unreported; area share is dominated by large offshore reserves; 15–41 countries; 4 moderators × 2 outcomes × 2 samples × 2 control sets = 32 interaction tests.

**What would make this test sharper:** MPA coverage of **coral reef area** (overlay WDPA polygons with a reef map such as the Allen Coral Atlas or the UNEP-WCMC global coral reef layer), enforcement or protection level from MPAtlas, and MPA *changes* over time (event-study around new reserves).

---

## 13. Policy and resilience beyond MPAs (30 Nov 2026)

Scripts: `14_policy_data.py`, `15_policy_models.Rmd`, `data/parrotfish_policy.csv`. Caribbean focus. Heat per 30 heatwave days.

**Literature takeaways.** Ecological studies of MPAs and heatwaves are mixed and almost never look at catch. Resilience in fisheries comes from flexibility, rights, learning and responsive governance rather than from protection alone. Fisheries economists use before/after designs around policies and stress that fishing effort moves rather than disappears (Lynham and coauthors). The Caribbean offers dated policies aimed at reef resilience (parrotfish bans) and adaptation tools (moored FADs, parametric insurance COAST, shock-responsive social protection).

### B. Diversification as insurance: little support
- Total catch does not respond to heat for the average country, and pre-2010 portfolio measures (nearshore share, reef share incl. unidentified fish, diversity index, offshore share) don't change that. The test has little power: the expected difference is ~1.5% per 30 days.
- Sharper version: does catch shift toward pelagics after heat? On average no; pelagic catch also tends to fall after heat. Where FAD-type pelagic fisheries already existed (misc. pelagic share 2000–09), the pelagic/nearshore ratio rises after heat: +0.098 per SD (p = 0.054; wild bootstrap p = 0.008), no_breaks +0.059 (p = 0.016; bootstrap p = 0.16). It survives income/governance controls, holds in 2010–2023, and every leave-one-out estimate is positive. **But** the placebo lead × FAD is also positive (p = 0.03–0.07) and country trends remove it in the main sample. Reading: *consistent with FAD-enabled adaptation, not robust*.

### A. Parrotfish bans: right direction, not distinguishable from chance
- Bans in the sample: Bermuda 1993, Belize 2009, Turks and Caicos 2011, Aruba 2017, Dominican Republic 2017–2020 (temporary), Saint Vincent 2019. Regulations: Dominica 2004, Cuba 2011, Puerto Rico 2012, Antigua 2013, Martinique and Saint Martin 2019. Source: FAO Circular 1240, Table A2.
- Reef finfish: without a ban, heat lag −0.096 (p = 0.02); after a full ban the heat effect is offset (+0.113, p = 0.040), net ≈ 0, as the herbivore-resilience hypothesis predicts. **Randomization inference p = 0.19**; with country trends +0.078 (p = 0.13). Counting regulations too: no difference.
- Direct effect of bans on catch: negative but not significant (RI p = 0.27–0.37).
- Event study shows **pre-trends**: catch was falling before bans, so governments adopted bans in response to declines and timing is not random.
- Literature on effectiveness is mixed: Belize parrotfish biomass recovered; the Dominican Republic's did not; compliance is a recurring problem (Aruba reports non-compliance).

### C. Fishers and tourism: suggestive exit channel
- FAO marine fisher numbers (1995–2024): no average heat effect (small, positive, n.s.).
- In tourism-dependent economies (tourism receipts / exports, 2005–09), fisher numbers fall two years after heat: −0.036 per SD (p = 0.001; 7 Caribbean countries with good series), −0.032 (p = 0.011; 15 countries pooled). Weaker with official values only (Caribbean −0.016 n.s.; pooled −0.052, p = 0.08).
- Together with the earlier hint that tourism economies lose more reef finfish after heat (−0.20, p = 0.047), this suggests part of the catch drop is **fishers leaving for other work**, not only reef damage. That matters for welfare: lower catch may coexist with stable household income.
- Data caveat: FAO fisher counts are often estimated or flat (Cayman reports one value for 30 years; Barbados two).

### Overall reading for the paper
No policy measure robustly shrinks the heatwave effect, which is unsurprising with ~20 Caribbean countries. But three patterns all point the same way and are worth reporting as suggestive evidence with clear caveats: herbivore protection (parrotfish bans), adaptation through offshore FAD fisheries, and exit to tourism. Policy discussion can bring in what we couldn't test: parametric insurance (COAST: Grenada, Saint Lucia since 2019; Anguilla, Barbados, Saint Vincent, Turks and Caicos later) and shock-responsive social protection.

---

## 14. Total food security (30 Nov 2026)

Block 6 of `11_trade_models.Rmd` (data: `10_trade_data.py` cell 3, FAOSTAT Food Balance Sheets, all foods).

- **No effect of heatwaves on national diets**, estimated tightly: total kcal per person −0.1% per 30 heatwave days (p = 0.58, Caribbean; −0.2%, p ≈ 0.10, pooled), total protein ≈ 0, meat ≈ 0, fish protein ≈ 0 to +2% (n.s.), fish share of animal protein unchanged. Same with country trends and the placebo; 120+ day heatwaves: kcal −1% (p = 0.08, pooled), n.s. elsewhere.
- **Why this isn't "substitution":** substitution would mean fish falls and something else rises. Here fish supply itself doesn't fall. The nearshore shock is too small relative to national fish supply, which is mostly imported (fish ≈ 13.5% of Caribbean animal protein, ~7 g per person per day). A 4% drop in local nearshore catch is roughly a 1% drop in fish supply and ~0.1% of animal protein, below what national data can detect.
- **So what:** national food security in import-dependent islands is insulated from marine heat shocks ("local shock, national insulation", as in the market-integration literature). The cost is concentrated on **fishing households and communities** (income, jobs, exit to tourism) and possibly on **diet quality** (fresh local fish vs imported processed fish), neither of which national aggregates can see.

---

## 15. Short run vs long run (Burke–Emerick long differences) (30 Nov 2026)

Script: `16_long_differences.Rmd`. Per 30 heatwave days, nearshore catch:

| Horizon | Caribbean | All (41) |
|---|---|---|
| Short run (annual, now + lag) | −0.081 (p = 0.007) | −0.089 (p = 0.12) |
| 5-year averages | −0.134 (p = 0.008) | −0.189 (p = 0.08) |
| Long difference 1995–04 → 2014–23 | −0.327 (p = 0.065) | −0.463 (p = 0.016) |
| Long difference 1985–99 → 2009–23 | −0.542 (p = 0.10) | −0.769 (p = 0.15) |

- **No adaptation: the damage grows with the horizon** (long-run effect 4–9× the short-run one). Reef finfish shows the same pattern (fewer countries); shellfish is noisy; total catch shows nothing at any horizon.
- **Check against the trend confound:** earlier catch change (1985–94 → 1995–2004) does not predict later warming (nearshore placebo −0.13 to −0.17, p = 0.43–0.56), and controlling for it leaves the long difference unchanged (−0.51, p = 0.023 all; −0.33, p = 0.08 Caribbean). For reef finfish the placebo is not clean (−0.55, p = 0.11, 16 countries).
- **Reading:** this reframes the earlier "country trends remove the effect" result. The slow, cross-country component of warming is associated with *larger* nearshore losses, not smaller, and it isn't explained by pre-existing declines. That is consistent with cumulative reef degradation (each heatwave leaves lasting damage) rather than with adaptation. Caveat: long differences rely on cross-country variation in warming, so unobserved country trends that coincide with warming after 2004 can't be ruled out.
- **Magnitude caution:** average warming between periods is ~2.7–3 units of 30 days (80–90 more heatwave days a year), so the implied long-run nearshore declines are large. Read these as relative differences between faster- and slower-warming countries, not as forecasts.

---

## 16. Food prices (30 Nov 2026)

`10_trade_data.py` cell 4 (FAOSTAT consumer price indices, monthly, 2000+), block 7 of `11_trade_models.Rmd`. Coverage: 26 of 30 Caribbean countries/territories, 41 countries pooled.

- Relative food price (food CPI / general CPI): −0.2% per 30 heatwave days last year (p = 0.49, Caribbean), −0.1% pooled (n.s.); after 120+ day heatwaves −1% (n.s.). Food CPI itself +0.9–1.0% (p = 0.13–0.38). Nothing survives trends or shows in the placebo.
- **Insulation holds for prices too:** neither national food quantities (section 14) nor national food prices respond to marine heat shocks.
- Limitation: the index covers all food; FAO doesn't publish fish prices. A local fish-price response (e.g. fresh reef fish in fishing towns) could still exist and wouldn't show up here.

---

## 17. Global tropical panel (30 Nov 2026)

Scripts: `17_global_data.py`, `18_global_models.Rmd`. Sample: **130 tropical coastal countries and territories** (median |latitude| of near-coast EEZ points ≤ 30°), 17,047 EEZ grid points within 200 km of a coastline (Marine Regions coastlines, which include small islands; NOAA's land mask misses atolls). Heatwaves computed with the same definition and code as notebook cell 9 (the vectorised version reproduces the Caribbean file exactly). Fixed effects: country + ocean-region-by-year (7 regions). Only Bermuda (32°N) of the earlier 53 falls outside the tropical rule.

### Year-to-year shocks and the threshold
| Nearshore catch (102 countries) | Estimate |
|---|---|
| Linear, last year per 30 days | −0.046 (p = 0.033; bootstrap 0.040) |
| Last year 30–60 / 60–120 days | +0.01 / −0.095 (both n.s.) |
| **Last year 120+ days** | **−0.309 (p = 0.002; bootstrap 0.004)**; reef finfish −0.268 (p = 0.008) |
| Leave one ocean region out | −0.22 to −0.37 every time; without the Caribbean/W. Atlantic −0.34 (p = 0.007) |
| Two-year persistence | lag 2 of 120+: −0.20 (p = 0.055); finfish −0.26 (p = 0.007) |

**But the year-to-year threshold fails the placebo:** next year's 120+ heatwave "predicts" this year's catch as strongly (−0.31, p = 0.003; finfish −0.17, p = 0.047). Country trends shrink it to −0.09 (n.s.). Before 2010 there are only 33 country-years with 120+ days even globally (no effect); after 2010 −0.16 (p = 0.034) for nearshore, n.s. for finfish. **Reading:** the timing of individual hot years does not cleanly identify a shock effect; the threshold pattern largely reflects countries that are both heating up and losing catch over time. Total catch shows nothing.

### Long run (Burke–Emerick), the most robust result
| Nearshore catch, per 30 heatwave days | Estimate | Countries |
|---|---|---|
| Short run (annual, now + lag) | −0.098 (p = 0.014) | 102 |
| 5-year averages | −0.198 (p = 0.011) | 102 |
| **Long difference 1995–04 → 2014–23** | **−0.366 (p = 0.008)** | 99 |
| Long difference 1985–99 → 2009–23 | −0.450 (p = 0.046) | 94 |

- **Pre-trend check passes for nearshore:** earlier catch change (1985–94 → 1995–2004) does not predict later warming (−0.10, p = 0.43); controlling for it: −0.39 (p = 0.009). It fails for reef finfish (placebo −0.26, p = 0.027). Shellfish is noisy; total catch and total ex tuna show nothing at any horizon.
- **Reading:** across tropical countries, faster-warming coastal waters went with larger declines in nearshore catch, growing with the horizon (no sign of adaptation) and not explained by earlier declines. The identifying variation is cross-country differences in warming, so unobserved post-2004 country trends coinciding with warming remain the main caveat.

### Insulation (fish supply, diets, prices; 94–105 countries)
- National fish supply per person, fish protein, animal and total protein, total kcal and relative food prices **do not fall after heat anywhere**, including in the most self-supplied countries (Myanmar, Senegal, Bangladesh, Tanzania, Pakistan, Mauritania, Cambodia, Sierra Leone, India, Guinea).
- In import-dependent countries fish supply per person *rises* slightly after heat (+1.9%, p = 0.023; imports +2.3%, p = 0.11), and the self-supplied difference is −2.1% (p = 0.052), so self-supplied countries see roughly zero change. Production falls more where fish is a bigger share of the diet (−0.017 per SD, p = 0.045). Nothing reaches total protein or calories.
- **Reading:** national food supply is insulated from marine heat even where people feed themselves from their own waters: nearshore catch is a small slice of total fish supply in most countries. The welfare costs are local and distributional.

### Fishers (119 countries)
- No average effect of heat on marine fisher numbers. Tourism interaction in the same direction as the Caribbean but weak (lag 2 × tourism −0.028, p = 0.084, 39 countries with good series; n.s. with official values only).

### Implications for the paper
1. Lead with the **long-run result**: warming and nearshore decline across 99 tropical countries, robust to the pre-trend check, larger than short-run effects (no adaptation).
2. Report the **threshold** (−30% after 120+ day heatwaves) as descriptive, consistent across regions, but say clearly that the year-to-year version fails a placebo and is not identified separately from trends.
3. **Insulation:** national diets and prices don't move, globally.
4. **Costs are local:** fishers and communities; the tourism-exit and policy findings (parrotfish bans, FADs) remain suggestive.

---

## 18. Event study around the first extreme heatwave (30 Nov 2026)

Script: `19_event_study.Rmd` (Sun–Abraham, global tropical sample, country + region-by-year FE, baseline year −1, window −8..+10, never-treated controls).

- **Nearshore (102 countries):** pre-event years flat (average of −8..−2: −0.002, p = 0.99); **no drop after the first 120+ day heatwave** (years 0–5: +0.09, p = 0.53; years 6–10: +0.01, p = 0.98; ATT +0.07, p = 0.76).
- **Reef finfish (85):** catch below baseline before the event (−0.15 to −0.38) and above after (+0.3 to +0.7): a rising trend through the event, not a drop. Not evidence of damage.
- **Thresholds:** 150 days gives similar non-negative estimates; 90 days is not identified (101 of 102 countries treated).
- **Design limits:** 96 of 102 countries cross 120 days by 2023 (most in 2010–2023), so only 6 never-treated countries anchor the comparison; post-event estimates beyond ~5 years rest on the few early cohorts (1983, 1998, 2005).
- **Reading:** catch does not step down when a country first experiences an extreme heatwave. Together with the long differences, the evidence points to a gradual decline that scales with how much warming accumulates (dose), not a discrete break at the first extreme event. A one-time "first extreme heatwave" event is a poor summary of a treatment that keeps intensifying.

---

## 19. Distributed-lag model (30 Nov 2026)

Script: `20_distributed_lag.Rmd`. log(catch) on heatwave days/30 at lags 0–10 and leads 1–3, country + region-by-year FE, 1992–2023. Running total = effect of an extra 30 heatwave days sustained for k years.

| Nearshore catch | After 1 yr | After 5 yrs | After 10 yrs | Leads (joint p) |
|---|---|---|---|---|
| Global (102) | −0.058 (p = 0.023) | −0.007 (p = 0.92) | +0.006 (p = 0.97) | 0.033 |
| + country trends | −0.046 (p = 0.067) | +0.005 | −0.025 | 0.13 |
| Caribbean (22) | −0.058 (p = 0.11) | −0.082 (p = 0.46) | +0.22 (p = 0.40) | 0.36 |

Reef finfish: −0.050 after 1 year (p = 0.07), ≈0 after 5–10 years. Total catch: nothing.

- **Within countries there is a short dip (about −5% to −6% the year after) that fades over the next 4–5 years.** No accumulation is visible, but the 10-year total is imprecise (95% CI roughly −0.27 to +0.29).
- **The placebo leads are negative too** (each ≈ −0.04; jointly p = 0.033), the same co-movement problem as the annual models.
- **Tension with the long differences.** The long difference (−0.37 per 30 days) comes from comparing countries; the distributed lag uses changes within each country over time, net of region-wide years. The long-difference value sits just outside the distributed lag's 10-year confidence interval. Two readings:
  1. the cross-country long-run association partly reflects country characteristics that go with faster warming (the remaining confound), or
  2. within-country designs with country and region-year effects can't see slow, trend-like damage, because it is absorbed by the fixed effects and the lag coefficients are imprecise.
  The data can't separate these. The paper should present the long difference as a **cross-country long-run association** (pre-trend check passed) and the within-country evidence as a **short-lived dip after hot years**, not as proof of cumulative damage.

---

## 20. Mechanism: reef survey data (30 Nov 2026)

Scripts: `21_reef_bleaching_data.py`, `22_reef_bleaching_models.Rmd`. Data: Global Coral Bleaching Database (NOAA NCEI 0228498; van Woesik & Kratochwil 2022), matched to the nearest near-coast grid point within 50 km: 15,091 site-years, 10,346 sites, 88 countries (869 sites with 3+ survey years; Reef Check ≈ 1/3 of records).

**Step 1: heat → bleaching (yes, same year, dose-response).** Percentage points of coral bleached (mean 16%):
| Sample | Per 30 heatwave days | 30–60 | 60–120 | 120+ |
|---|---|---|---|---|
| All sites (country + region-year FE) | +2.3 (p < 0.001) | +3.9 | +6.6 | +7.5 (p < 0.001) |
| Sites with 3+ years (site FE) | +1.3 (p = 0.08) | +1.2 (p = 0.02) | +2.4 (p = 0.01) | +3.3 (n.s.) |
| Reef Check only (site FE) | +0.4 (n.s.) | +0.4 | +1.4 (p = 0.02) | −0.2 (n.s.) |
Last year's heat adds nothing. Placebo (next year's heat) is not positive (−2.7 all sites; ≈0 within sites). Caveat: many surveys are triggered by visible bleaching, so levels are biased upward; within-site and Reef Check estimates are smaller.

**Step 2: bleaching → next-year nearshore catch (not detected).** 486 country-years with 3+ surveys, 70 countries: −0.2% per 10 points of bleaching (p = 0.62); severe-bleaching share −0.13 (p = 0.44).

**Reading:** the first link of the mechanism (marine heat damages reefs) is confirmed with independent field data. The second link (reef damage reduces national catch) is not visible in national FAO statistics, consistent with the weak year-to-year catch results: national catch may be too aggregated, too noisy (imputation), or too slow-moving to register bleaching. Fish-community surveys (reef fish biomass) would test the middle link directly.

**Other reef datasets reviewed (not yet used):**
- NOAA NCCOS/NCRMP fish and benthic surveys, Puerto Rico and USVI, 2001–2012 and 2014+ (NCEI ERDDAP; open) — good within-Caribbean fish data, few sites/countries.
- Reef Life Survey / IMOS National Reef Monitoring Network — global fish biomass, mostly Australia, few repeat tropical sites.
- MERMAID (WCS) — open API, Indo-Pacific fish belt and benthic data, mostly 2015+, sharing policy varies by project.
- AGRRA (Caribbean) and Reef Check global fish data — access by request.

---

## 21. Stacked event study (30 Nov 2026)

Script: `23_stacked_event_study.Rmd`. Event = 120+ heatwave days after five calm years (< 60); controls = same-region countries < 60 days in the event year with no 120+ day year in −5..+5; country-by-stack and year-by-stack FE; events 1988–2018. Main spec: 43 treated country-events in 11 stacks (Caribbean 2005 = 19; also E. Pacific 1997, W. Indian / W. Pacific 1998, 2009–2016 events), median 7 controls per stack.

| | Pre (−5..−2) | Post 0–3 | Post 4–5 | Post 0–5 avg |
|---|---|---|---|---|
| Nearshore (27 treated, 62 controls) | +0.04 (p = 0.63) | −0.09 (p = 0.35) | −0.14 (p = 0.37) | −0.10 (p = 0.33) |
| Reef finfish (24 / 50) | −0.16 (p = 0.21) | −0.22 (p = 0.08) | −0.23 (p = 0.10) | −0.22 (p = 0.04) |
| Total marine | +0.05 | −0.08 | +0.08 | — |

- Stricter controls (< 30 days): nearshore −0.19 / −0.26 (n.s.), finfish −0.42 (p = 0.12). Events at 90+ days: no effect.
- Dropping the 2005 Caribbean event: nearshore pre +0.12 (n.s.), post −0.13 (n.s.); finfish pre +0.02 (clean), post −0.20 (p = 0.12).
- **Reading:** better behaved than the first-crossing design. Nearshore pre-period is flat and post-period estimates are consistently negative (about −10% to −20%), similar in size to the other designs. But nothing is precisely estimated (43 events, a third from one episode). Finfish shows a larger drop (about −20%, p = 0.04 for the average), but its pre-period is noisy unless the 2005 Caribbean event is dropped. Treat as **consistent, underpowered supporting evidence**, not a standalone result.
