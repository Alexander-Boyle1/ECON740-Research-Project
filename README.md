# ECON740 Research Project

How ocean shocks (marine heatwaves, hurricanes, waves, wind) affect fish catch in
Caribbean and other small island economies and in 130 tropical coastal countries
(stage 1), and fish trade, fish supply, diets and food prices (stage 2). See `PROJECT_NOTES.md` for findings so far.

## Where things live

- **Code** — this GitHub repo.
- **Data** — Google Drive, `My Drive/ECON740 Research Project/`
  - `Raw Data/` — inputs: weather CSVs from the pipeline, `swh_coordinates.csv`, `ibtracs_NA.csv`
  - `Final Data/` — fishing data (`fish_<outcome>.csv`) and files the scripts create
- **Big weather downloads** (`.nc` files) — your computer's `Downloads` folder.

Every script sets the data folder once at the top (`data_dir` in R,
`DATA_DIR` in Python). On a new computer, change only that line.

## Run order

| Step | Script | Reads | Writes |
|---|---|---|---|
| 1 | `01_weather_pipeline.ipynb` (Python) | `swh_coordinates.csv`, ERA5 + NOAA OISST downloads | Raw Data: `daily_significant_wave_height.csv`, `daily_wind_data.csv`, `sst_country_year.csv`, `sst_monthly_cells.csv`, `mhw_country_year.csv` |
| 2 | `02_build_panel.Rmd` | Raw Data CSVs, `Final Data/fish_total_marine.csv`, IBTrACS hurricane tracks | `Final Data/fish_long_base.rds`, `Final Data/coords.rds` |
| 3 | `03_models_waves_wind.Rmd` | `fish_long_base.rds` | regression tables (models c1–c7, wild bootstrap) |
| 4 | `04_models_heat_hurricanes.Rmd` | `fish_long_base.rds`, `coords.rds`, `sst_monthly_cells.csv`, `mhw_country_year.csv`, `ibtracs_NA.csv`, `fish_<outcome>.csv` | `Final Data/results_all_runs.csv` |
| 5 | `05_extensions_data.py` (Python) | FAO FishStat, Marine Regions EEZs, IBTrACS (all basins), NOAA OISST (all downloaded by the script) | Final Data: `fish_<outcome>_<group>[_1980_2023].csv`; Raw Data: `coords_sids_tier1/2.csv`, `hits_<group>.csv`, `mhw_country_year_sids_tier1/2.csv` |
| 6 | `06_robustness_and_extensions.Rmd` | step 2 and step 5 outputs, `mhw_country_year.csv` | Final Data: `robustness_short_panel.csv`, `robustness_long_panel.csv`, `robustness_heat_intensity.csv` |
| 7 | `07_sids_models.Rmd` | step 5 outputs, `mhw_country_year.csv`, `coords.rds` | `Final Data/results_sids_pooled.csv` |
| 8 | `08_confounders_data.py` (Python) | NOAA Coral Reef Watch, NOAA NCEI sargassum maps, GBIF, World Bank, FAO (downloaded by the script) | Raw Data: `dhw_country_year.csv`, `sargassum_july_country_year.csv`, `lionfish_gbif.csv`, `wb_panel.csv`, `conch_share.csv` |
| 9 | `09_confounder_checks.Rmd` | step 5 and 8 outputs | `Final Data/results_confounders.csv` |
| 10 | `10_trade_data.py` (Python) | FAO FishStat trade, FAOSTAT Food Balance Sheets (downloaded by the script) | Final Data: `trade_panel.csv`, `fish_supply_panel.csv` |
| 11 | `11_trade_models.Rmd` | step 5 and 10 outputs | Final Data: `results_imports.csv`, `results_exports.csv`, `results_fish_supply.csv` |
| 12 | `12_mpa_data.py` (Python) | WDPA (Protected Planet), World Bank WGI (downloaded by the script) | Raw Data: `mpa_country_year.csv`, `gov_eff.csv` |
| 13 | `13_mpa_models.Rmd` | step 5, 8 and 12 outputs | `Final Data/results_mpa.csv` |
| 14 | `14_policy_data.py` (Python) | FAO capture (from 05), FAO employment (downloaded), `data/parrotfish_policy.csv` | Raw Data: `diversification_2000_2009.csv`, `fishers_panel.csv`, `parrotfish_policy.csv` |
| 15 | `15_policy_models.Rmd` | steps 5, 8, 12, 14 | `Final Data/results_diversification.csv` + printed results |
| 16 | `16_long_differences.Rmd` | step 5 outputs | `Final Data/results_long_differences.csv` |
| 17 | `17_global_data.py` (Python) | Marine Regions EEZs + coastlines, NOAA OISST, IBTrACS, FAO (downloaded by the script; re-uses 05 and 10) | Raw Data: `coords_tropical_nearcoast.csv`, `country_region_global.csv`, `mhw_country_year_global.csv`, `hits_global.csv`; Final Data: `fish_<outcome>_global*.csv`, `trade_panel_global.csv`, `fish_supply_panel_global.csv` |
| 18 | `18_global_models.Rmd` | steps 8, 10, 14, 17 | Final Data: `results_global_catch.csv`, `results_global_insulation.csv`, `results_global_long_differences.csv` |
| 19 | `19_event_study.Rmd` | step 17 outputs | Final Data: `results_event_study.csv`, `fig_event_study_first_extreme_heatwave.png` |
| 20 | `20_distributed_lag.Rmd` | step 17 outputs | Final Data: `results_distributed_lag.csv`, `fig_distributed_lag_cumulative.png` |
| 21 | `21_reef_bleaching_data.py` (Python) | 17 outputs, NOAA NCEI Global Coral Bleaching Database (downloaded) | Raw Data: `mhw_point_year_global.csv`, `bleaching_site_year.csv` |
| 22 | `22_reef_bleaching_models.Rmd` | steps 17, 21 | printed results |
| 23 | `23_stacked_event_study.Rmd` | step 17 outputs | Final Data: `results_stacked_event_study.csv`, `fig_stacked_event_study.png` |
| 24 | `24_causal_data.py` (Python) | 05 and 17 outputs, FAO ASFIS species list, NOAA PSL Nino 3.4 index (downloaded) | Final Data: `family_catch_global.csv`; Raw Data: `nino34_annual.csv` |
| 25 | `25_causal_designs.Rmd` | steps 17, 24 | printed results (reef vs. non-reef families; El Nino instrument) |
| 26 | `26_robustness_data.py` (Python) | step 17 daily SST, NOAA GPCP monthly rainfall (downloaded) | Raw Data: `mhw_country_year_global_detrended.csv`, `sst_trend_country_global.csv`, `rain_country_year_global.csv`, `country_centroids_global.csv`, `country_distance_global.csv`, `wb_population.csv` |
| 27 | `27_robustness_checks.Rmd` | steps 17, 24, 26 | Final Data: `results_enso_weather_controls.csv`, `results_spatial_se.csv`, `results_detrended_heat.csv`, `results_spillover_thinned.csv`, `results_long_diff_controls.csv` (also needs `wb_panel.csv` from 08, `gov_eff.csv` from 12, `fishers_panel.csv` from 14) |
| 28 | `28_reef_fish_data.py` (Python) | steps 17, 21; NOAA ERDDAP reef fish surveys, Reef Life Survey (AODN), NOAA PSL OISST for off-grid sites (downloaded) | Raw Data: `reef_fish_surveys.csv`, `reef_fish_unit_year.csv`, `mhw_reef_extra_cells.csv` |
| 29 | `29_reef_fish_models.Rmd` | steps 17, 24, 28 | Final Data: `results_reef_fish.csv` |
| 30 | `30_rough_sea_data.py` (Python) | step 17; ERA5 via Copernicus CDS (needs free API token in ~/.cdsapirc) | Raw Data: `rough_sea_country_year_global.csv` (download takes about 6 hours) |
| 31 | `31_more_robustness.Rmd` | steps 17, 24 (incl. cell 3, Indian Ocean Dipole), 26 | Final Data: `results_permutation.csv`, `results_leave_one_out.csv` |
| 32 | `32_paper_figures.Rmd` | steps 10, 17, 24, 26 (28 for figure 6) | Final Data/figures: `fig1`–`fig6` PNGs (copies in the repo folder `figures/`) |
| 33 | `33_rough_sea_models.Rmd` | steps 17, 24, 26, 30 (`rough_sea_country_year_global.csv`) | Final Data: `results_rough_sea.csv` |
| 34 | `34_nutrients_data.py` (Python) | step 17; ERA5 monthly wind stress and ESA Ocean Colour chlorophyll via Copernicus CDS | Raw Data: `upwelling_country_year_global.csv`, `chlorophyll_country_year_global.csv` |
| 35 | `35_nutrient_models.Rmd` | steps 17, 24, 34 | Final Data: `results_nutrients.csv` |
| 36 | `36_presentation_numbers.Rmd` | steps 10, 17, 24, 26, 30, 34 | Final Data: `results_presentation.csv` (every slide number with its standard error) |

Step 1 is slow (downloads) and only needs re-running if the weather data changes.
Steps 3 and 4 both start from step 2's output, so run step 2 first.

## Marine heatwaves

`mhw_country_year.csv` comes from NOAA OISST daily SST (0.25°, 1982–2023; notebook cells 8b and 9).
A heatwave is 5+ days in a row above the 90th percentile for that calendar day
(1982–2011 baseline, 11-day window, 31-day smoothing; gaps of 2 days or fewer are joined),
following Hobday et al. (2016). Computed at each grid point, then averaged over a country's points:
`mhw_days` (days in a heatwave), `mhw_events` (heatwaves starting that year),
`mhw_cum_int` (°C × days above normal during heatwaves), `mhw_max_int` (peak °C above normal).

## Catch data (FAO FishStat)

The catch files come from the FAO global capture production database (FishStat,
2026.1.0 release, tonnes live weight). `05_extensions_data.py` cell 1 rebuilds them;
it reproduces the original `fish_total_marine.csv`, `fish_nearshore.csv` and
`fish_offshore_pelagic.csv` to within 0.03 t. The split is by ISSCAAP species group
(FAO does not classify catch as nearshore or offshore, so this is a judgment call):

- **Nearshore** — abalones/winkles/conchs, lobsters, crabs, misc. coastal fishes,
  misc. demersal fishes, clams/cockles, oysters, sea-urchins/echinoderms,
  misc. marine crustaceans, misc. marine molluscs (plus coastal fishes FAO lists under inland waters)
- **Offshore pelagic** — misc. pelagic fishes, herrings/sardines/anchovies, tunas/bonitos/billfishes
- **Total marine** — the above plus unidentified marine fishes, sharks/rays, shrimps,
  squids/octopuses, flounders/soles, cods/hakes. Freshwater groups, turtles, corals,
  sponges and pearls are excluded.
- Robustness outcomes: `nearshore_broad` (nearshore + unidentified marine fishes),
  `total_ex_tuna`, `nearshore_finfish` (coastal + demersal fishes only),
  `nearshore_shellfish` (the other nearshore groups).

Country groups: `carib` (the original Caribbean countries), `sids_tier1` (16 small
island states: Pacific, Indian Ocean, West Africa), `sids_tier2` (10 island territories).
Their EEZ grid points (`coords_sids_tier*.csv`) follow the same rules as
`swh_coordinates.csv` (0.5° points inside the EEZ, land points dropped).

## Notes / to do

- For many Pacific states FAO reports almost no nearshore catch by species (reef fish
  are lumped into "marine fishes not identified" and most catch is tuna). Block 3 of
  step 6 flags countries whose nearshore series is unusable.
- Waves and wind (ERA5) cover the Caribbean only, so the long 1983–2023 panel and the
  SIDS models use heatwaves and hurricane hits without waves and wind.
- `data/parrotfish_policy.csv` is hand-coded from FAO Fisheries and Aquaculture Circular No. 1240 (Harms-Tuohy 2021), Table A2.
- `old/` holds earlier scripts kept for reference; they are not part of the current workflow.
