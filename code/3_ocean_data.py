# Rough seas, wind-driven upwelling and plankton (chlorophyll) at the coastal points
# The ERA5 and ocean color downloads need a free Copernicus account (key in ~/.cdsapirc)

#%% Setup
import warnings
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cdsapi
import numpy as np
import pandas as pd
import xarray as xr
from scipy.ndimage import uniform_filter

from functions import NC_DIR, RAW_DIR

trop = pd.read_csv(RAW_DIR / "coords_tropical_nearcoast.csv")
AREA = [41, -180, -46, 180]


def cds(dataset, request, path):
    if not path.exists():
        cdsapi.Client(quiet=True).retrieve(dataset, request, str(path) + ".part")
        Path(str(path) + ".part").rename(path)
    return path


#%% Rough-sea days: daily maximum wave height above 2.5 m or wind above 10 m/s (ERA5)
E5 = NC_DIR / "era5_rough"
E5.mkdir(exist_ok=True)


def rough_year(y):
    out = E5 / f"daily_max_{y}.npz"
    if out.exists():
        return
    f = cds("reanalysis-era5-single-levels", {
        "product_type": ["reanalysis"], "year": [str(y)], "month": [f"{m:02d}" for m in range(1, 13)],
        "day": [f"{d:02d}" for d in range(1, 32)], "time": ["00:00", "06:00", "12:00", "18:00"],
        "variable": ["significant_height_of_combined_wind_waves_and_swell", "10m_u_component_of_wind", "10m_v_component_of_wind"],
        "area": AREA, "grid": [0.5, 0.5], "data_format": "netcdf", "download_format": "zip"}, E5 / f"era5_{y}.zip")
    folder = E5 / f"x_{y}"
    zipfile.ZipFile(f).extractall(folder)
    v = {}
    for p in folder.glob("*.nc"):
        with xr.open_dataset(p) as ds:
            ilat = np.abs(ds.latitude.values[:, None] - trop.latitude.values).argmin(0)
            ilon = np.abs(ds.longitude.values[:, None] - trop.longitude.values).argmin(0)
            day = ds["valid_time" if "valid_time" in ds.dims else "time"].values.astype("datetime64[D]")
            v.update({k: ds[k].values[:, ilat, ilon] for k in ["u10", "v10", "swh"] if k in ds})
    days, inv = np.unique(day, return_inverse=True)

    def daily_max(a):
        m = np.full((len(days), a.shape[1]), np.nan, "float32")
        np.fmax.at(m, inv, a.astype("float32"))
        return m

    np.savez_compressed(out, wind=daily_max(np.hypot(v["u10"], v["v10"])), swh=daily_max(v["swh"]), days=days)
    for p in folder.glob("*"):
        p.unlink()
    folder.rmdir()
    f.unlink()


with ThreadPoolExecutor(4) as ex:
    list(ex.map(rough_year, range(1982, 2024)))
rows = []
for y in range(1982, 2024):
    z = np.load(E5 / f"daily_max_{y}.npz")
    rows.append(pd.DataFrame({"Country": trop.Country.values, "year": y, "rough_days": ((z["swh"] > 2.5) | (z["wind"] > 10)).sum(0)}))
pd.concat(rows).groupby(["Country", "year"], as_index=False).rough_days.mean().round(3) \
    .to_csv(RAW_DIR / "rough_sea_country_year_global.csv", index=False)


#%% Upwelling index: offshore wind-driven transport of surface water, from monthly wind stress (ERA5)
D1 = NC_DIR / "era5_stress"
D1.mkdir(exist_ok=True)
f = cds("reanalysis-era5-single-levels-monthly-means", {
    "product_type": ["monthly_averaged_reanalysis"], "year": [str(y) for y in range(1982, 2024)],
    "month": [f"{m:02d}" for m in range(1, 13)], "time": ["00:00"],
    "variable": ["mean_eastward_turbulent_surface_stress", "mean_northward_turbulent_surface_stress", "land_sea_mask"],
    "area": AREA, "grid": [0.5, 0.5], "data_format": "netcdf", "download_format": "unarchived"}, D1 / "stress.nc")
if zipfile.is_zipfile(f):
    zipfile.ZipFile(f).extractall(D1 / "x")
dsets = [xr.open_dataset(p) for p in sorted((D1 / "x").glob("*.nc"))] if (D1 / "x").exists() else [xr.open_dataset(f)]
get = lambda names: next(d[n] for d in dsets for n in names if n in d)
tx, ty = get(["avg_iews", "metss", "ewss"]), get(["avg_inss", "mntss", "nsss"])
tname = "valid_time" if "valid_time" in tx.dims else "time"
ilat = np.abs(tx.latitude.values[:, None] - trop.latitude.values).argmin(0)
ilon = np.abs(tx.longitude.values[:, None] - trop.longitude.values).argmin(0)
land = uniform_filter(get(["lsm"]).isel({tname: 0}).values, size=5, mode=["nearest", "wrap"])   # land share nearby
gy, gx = np.gradient(land)
off_x, off_y = -gx[ilat, ilon], gy[ilat, ilon]                                                   # direction away from land
norm = np.hypot(off_x, off_y)
norm[norm == 0] = np.nan
off_x, off_y = off_x / norm, off_y / norm
hemi = np.where(trop.latitude.values < 0, -1, 1)
ui = hemi * (ty.values[:, ilat, ilon] * off_x - tx.values[:, ilat, ilon] * off_y)               # Ekman transport offshore
pt = pd.DataFrame(ui, index=pd.DatetimeIndex(tx[tname].values).year).groupby(level=0).mean().T
pt["Country"] = trop.Country.values
up = pt.groupby("Country").mean().stack().rename("upwelling").reset_index().rename(columns={"level_1": "year"})
up["upwelling"] = (up.upwelling * 1000).round(4)
up.to_csv(RAW_DIR / "upwelling_country_year_global.csv", index=False)


#%% Plankton: satellite chlorophyll (ESA ocean color), 1998 onward
D2 = NC_DIR / "oc_cci"
D2.mkdir(exist_ok=True)


def chl_month(ym):
    y, m = ym
    out = D2 / f"chl_{y}{m:02d}.npy"
    if out.exists():
        return
    z = cds("satellite-ocean-colour", {"variable": ["mass_concentration_of_chlorophyll_a"], "projection": "regular_latitude_longitude_grid",
                                       "temporal_resolution": "monthly", "version": "6_0", "year": [str(y)], "month": [f"{m:02d}"],
                                       "day": ["01"]}, D2 / f"oc_{y}{m:02d}.zip")
    with zipfile.ZipFile(z) as zf:
        name = [n for n in zf.namelist() if n.endswith(".nc")][0]
        zf.extract(name, D2 / f"x_{y}{m:02d}")
    p = D2 / f"x_{y}{m:02d}" / name
    with xr.open_dataset(p) as c:
        a = np.log10(c["chlor_a"].values.squeeze().astype("float32"))
    a = np.roll(a, 6, axis=1)
    a = np.vstack([np.full((6, a.shape[1]), np.nan, "float32"), a, np.full((6, a.shape[1]), np.nan, "float32")])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        cell = np.nanmean(a.reshape(361, 12, 720, 12), axis=(1, 3))                              # 0.5-degree cells
    np.save(out, cell[np.rint((90 - trop.latitude.values) * 2).astype(int), np.rint((trop.longitude.values + 180) * 2).astype(int) % 720])
    p.unlink()
    p.parent.rmdir()
    z.unlink()


with ThreadPoolExecutor(4) as ex:
    list(ex.map(chl_month, [(y, m) for y in range(1998, 2024) for m in range(1, 13)]))
rows = []
for y in range(1998, 2024):
    mm = np.array([np.load(D2 / f"chl_{y}{m:02d}.npy") for m in range(1, 13)])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        rows.append(pd.DataFrame({"Country": trop.Country.values, "year": y, "log_chl": np.nanmean(mm, 0), "months": np.isfinite(mm).sum(0)}))
chl = pd.concat(rows)
chl[chl.months >= 6].groupby(["Country", "year"], as_index=False).log_chl.mean().round(4) \
    .to_csv(RAW_DIR / "chlorophyll_country_year_global.csv", index=False)
