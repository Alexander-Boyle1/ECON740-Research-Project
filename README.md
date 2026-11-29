# ECON740 Research Project

How weather shocks (wave height, hurricanes, wind, sea surface temperature)
affect fishing production in Caribbean countries.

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

Step 1 is slow (downloads) and only needs re-running if the weather data changes.
Steps 3 and 4 both start from step 2's output, so run step 2 first.

## Marine heatwaves

`mhw_country_year.csv` comes from NOAA OISST daily SST (0.25°, 1982–2023; notebook cells 8b and 9).
A heatwave is 5+ days in a row above the 90th percentile for that calendar day
(1982–2011 baseline, 11-day window, 31-day smoothing; gaps of 2 days or fewer are joined),
following Hobday et al. (2016). Computed at each grid point, then averaged over a country's points:
`mhw_days` (days in a heatwave), `mhw_events` (heatwaves starting that year),
`mhw_cum_int` (°C × days above normal during heatwaves), `mhw_max_int` (peak °C above normal).

## Notes / to do

- `fish_total_marine.csv`, `fish_nearshore.csv`, `fish_offshore_pelagic.csv` are not created by any script here.
  Record where they came from.
- `old/` holds earlier scripts kept for reference; they are not part of the current workflow.
