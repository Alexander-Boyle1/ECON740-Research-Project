# =============================================================================
# ROUGH-SEA DAYS FROM ERA5 (run after 17_global_data.py)
# =============================================================================
# Days too rough for small boats, at the same near-coast EEZ points as the heatwave measure.
# Needs a free Copernicus Climate Data Store account: put your API token in ~/.cdsapirc as
#   url: https://cds.climate.copernicus.eu/api
#   key: <your token>
# and accept the ERA5 licence on the dataset page. pip install cdsapi
#   CELL 1  ERA5 hourly waves and 10 m wind, 4 times a day, 0.5 degrees, 1982-2023 -> point-day maxima
#   CELL 2  rough days per point-year and country-year           Raw Data/rough_sea_country_year_global.csv
# Rough day: daily maximum significant wave height > 2.5 m, or daily maximum wind > 10 m/s (~20 knots).
# =============================================================================

#%% CELL 0: setup
import zipfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
import xarray as xr
import cdsapi

DATA_DIR = Path(r"G:\My Drive\ECON740 Research Project")   # change only this line on a new computer
RAW_DIR = DATA_DIR / "Raw Data"
NC_DIR = Path.home() / "Downloads"
E5 = NC_DIR / "era5_rough"; E5.mkdir(exist_ok=True)
trop = pd.read_csv(RAW_DIR / "coords_tropical_nearcoast.csv").reset_index(drop=True)
WAVE_M, WIND_MS = 2.5, 10.0
LOCK = threading.Lock()                     # downloads run in parallel, processing one year at a time (memory)


#%% CELL 1: download one year at a time, keep daily maxima at the near-coast points, delete the big file
def one_year(y):
    out = E5 / f"daily_max_{y}.npz"
    if out.exists():
        return
    f = E5 / f"era5_{y}.zip"
    if not f.exists():
        cdsapi.Client(quiet=True).retrieve("reanalysis-era5-single-levels", {
            "product_type": ["reanalysis"],
            "variable": ["significant_height_of_combined_wind_waves_and_swell", "10m_u_component_of_wind", "10m_v_component_of_wind"],
            "year": [str(y)], "month": [f"{m:02d}" for m in range(1, 13)], "day": [f"{d:02d}" for d in range(1, 32)],
            "time": ["00:00", "06:00", "12:00", "18:00"], "area": [41, -180, -46, 180], "grid": [0.5, 0.5],
            "data_format": "netcdf", "download_format": "zip"}, str(f) + ".part")
        Path(str(f) + ".part").rename(f)      # only a finished download gets the final name
    with LOCK:
        d = E5 / f"x_{y}"; d.mkdir(exist_ok=True)
        zipfile.ZipFile(f).extractall(d)
        out_ = {}                                  # nearest grid cell to each point, read with numpy (fast)
        for p in sorted(d.glob("*.nc")):
            with xr.open_dataset(p) as ds:
                ilat = np.abs(ds.latitude.values[:, None] - trop.latitude.values).argmin(0)
                ilon = np.abs(ds.longitude.values[:, None] - trop.longitude.values).argmin(0)
                tname = "valid_time" if "valid_time" in ds.dims else "time"
                day = ds[tname].values.astype("datetime64[D]")
                for v in [v for v in ["u10", "v10", "swh"] if v in ds]:
                    out_[v] = ds[v].values[:, ilat, ilon]
        days, inv = np.unique(day, return_inverse=True)
        def daymax(a):
            m = np.full((len(days), a.shape[1]), np.nan, "float32"); np.fmax.at(m, inv, a.astype("float32")); return m
        wmax = daymax(np.hypot(out_["u10"], out_["v10"])); hmax = daymax(out_["swh"])
        np.savez_compressed(out, wind=wmax, swh=hmax, days=days)
        del out_
        for p in d.glob("*"): p.unlink()
        d.rmdir(); f.unlink()
    print(y, "done", flush=True)


with ThreadPoolExecutor(4) as ex:              # the Copernicus queue runs a few requests at once
    list(ex.map(one_year, range(1982, 2024)))


#%% CELL 2: rough days per point-year, averaged by country
rows = []
for y in range(1982, 2024):
    z = np.load(E5 / f"daily_max_{y}.npz")
    wind, swh = z["wind"], z["swh"]                  # days x points
    rw = (swh > WAVE_M).sum(0); rd = (wind > WIND_MS).sum(0)
    ra = ((swh > WAVE_M) | (wind > WIND_MS)).sum(0)
    rows.append(pd.DataFrame({"pt": np.arange(len(trop)), "year": y, "rough_wave_days": rw, "rough_wind_days": rd, "rough_days": ra,
                              "mean_max_swh": np.nanmean(swh, 0), "mean_max_wind": np.nanmean(wind, 0)}))
pt = pd.concat(rows).merge(trop.reset_index(names="pt")[["pt", "Country"]], on="pt")
pt.groupby(["Country", "year"], as_index=False)[["rough_wave_days", "rough_wind_days", "rough_days", "mean_max_swh", "mean_max_wind"]].mean() \
  .round(3).to_csv(RAW_DIR / "rough_sea_country_year_global.csv", index=False)
