# =============================================================================
# NUTRIENTS AND UPWELLING (run after 17_global_data.py)
# =============================================================================
# Is the El Nino catch drop heat itself, or El Nino cutting off nutrients (less upwelling, less plankton)?
# Two measures at the same near-coast EEZ points as the heatwave measure:
#   CELL 1  ERA5 monthly wind stress, 1982-2023 -> coastal upwelling index   Raw Data/upwelling_country_year_global.csv
#   CELL 2  satellite chlorophyll (ESA Ocean Colour CCI v6, monthly, 4 km), 1998-2023
#                                                                            Raw Data/chlorophyll_country_year_global.csv
# Both come from the Copernicus Climate Data Store (free account; token in ~/.cdsapirc as in 30_rough_sea_data.py).
# Accept the licences on the two dataset pages first (ERA5 monthly means; "satellite-ocean-colour").
# =============================================================================

#%% CELL 0: setup
import warnings
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
import xarray as xr
from scipy.ndimage import uniform_filter
import cdsapi

DATA_DIR = Path(r"G:\My Drive\ECON740 Research Project")   # change only this line on a new computer
RAW_DIR = DATA_DIR / "Raw Data"
NC_DIR = Path.home() / "Downloads"
trop = pd.read_csv(RAW_DIR / "coords_tropical_nearcoast.csv").reset_index(drop=True)


#%% CELL 1: coastal upwelling index from wind stress
# Wind blowing along a coast pushes surface water sideways (to the right of the wind north of the equator,
# to the left south of it; "Ekman transport"). When that water moves offshore, cold, nutrient-rich water
# rises to replace it (upwelling). Index = offshore component of that transport direction, in N/m2
# (wind stress; not divided by the Coriolis term, which blows up near the equator). Positive = upwelling.
# "Offshore" = direction away from land, from the ERA5 land-sea mask smoothed over ~2.5 degrees.
D1 = NC_DIR / "era5_stress"; D1.mkdir(exist_ok=True)
f1 = D1 / "stress.nc"
if not f1.exists():
    cdsapi.Client(quiet=True).retrieve("reanalysis-era5-single-levels-monthly-means", {"product_type": ["monthly_averaged_reanalysis"],
        "variable": ["mean_eastward_turbulent_surface_stress", "mean_northward_turbulent_surface_stress", "land_sea_mask"],
        "year": [str(y) for y in range(1982, 2024)], "month": [f"{m:02d}" for m in range(1, 13)], "time": ["00:00"],
        "area": [41, -180, -46, 180], "grid": [0.5, 0.5], "data_format": "netcdf", "download_format": "unarchived"}, str(f1) + ".part")
    Path(str(f1) + ".part").rename(f1)
if zipfile.is_zipfile(f1):                                            # CDS sends a zip of two files (stress; land-sea mask)
    zipfile.ZipFile(f1).extractall(D1 / "x")
dsets = [xr.open_dataset(p) for p in sorted((D1 / "x").glob("*.nc"))] if (D1 / "x").exists() else [xr.open_dataset(f1)]
get = lambda names: next(d[n] for d in dsets for n in names if n in d)
tx_da, ty_da = get(["avg_iews", "metss", "ewss"]), get(["avg_inss", "mntss", "nsss"])
tname = "valid_time" if "valid_time" in tx_da.dims else "time"
lats, lons = tx_da.latitude.values, tx_da.longitude.values
ilat = np.abs(lats[:, None] - trop.latitude.values).argmin(0)
ilon = np.abs(lons[:, None] - trop.longitude.values).argmin(0)
lsm = get(["lsm"]).isel({tname: 0}).values
sm = uniform_filter(lsm, size=5, mode=["nearest", "wrap"])            # land share in a 2.5-degree window
gy, gx = np.gradient(sm)                                              # rows run north -> south
off_x, off_y = -gx[ilat, ilon], gy[ilat, ilon]                       # away from land (east, north components)
norm = np.hypot(off_x, off_y); norm[norm == 0] = np.nan
off_x, off_y = off_x / norm, off_y / norm
tx = tx_da.values[:, ilat, ilon]; ty = ty_da.values[:, ilat, ilon]
hemi = np.sign(trop.latitude.values); hemi[hemi == 0] = 1
ui = hemi * (ty * off_x - tx * off_y)                                # Ekman direction (right of wind in NH) . offshore
yr = pd.DatetimeIndex(tx_da[tname].values).year
pt = pd.DataFrame(ui, index=yr).groupby(level=0).mean().T            # points x years
pt["Country"] = trop.Country.values
up = pt.groupby("Country").mean().stack().rename("upwelling").reset_index().rename(columns={"level_1": "year"})
up["upwelling"] = (up["upwelling"] * 1000).round(4)                  # in mN/m2
up.to_csv(RAW_DIR / "upwelling_country_year_global.csv", index=False)
print(up.describe())


#%% CELL 2: satellite chlorophyll, averaged over each 0.5-degree cell, then by country
# 4 km pixels (1/24 degree) are averaged in 12 x 12 blocks centred on the 0.5-degree points; cloud gaps are skipped.
# Country-year value = mean of log10 chlorophyll over the points with at least 6 months of data. Takes a few hours (~60 GB).
D2 = NC_DIR / "oc_cci"; D2.mkdir(exist_ok=True)


def one_month(ym):                                    # each global monthly file is ~200 MB; keep only the coastal cells
    y, m = ym
    out = D2 / f"chl_{y}{m:02d}.npy"
    if out.exists():
        return
    z = D2 / f"oc_{y}{m:02d}.zip"
    if not z.exists():
        cdsapi.Client(quiet=True).retrieve("satellite-ocean-colour", {"variable": ["mass_concentration_of_chlorophyll_a"],
            "projection": "regular_latitude_longitude_grid", "temporal_resolution": "monthly", "version": "6_0",
            "year": [str(y)], "month": [f"{m:02d}"], "day": ["01"]}, str(z) + ".part")
        Path(str(z) + ".part").rename(z)
    with zipfile.ZipFile(z) as zf:
        name = [n for n in zf.namelist() if n.endswith(".nc")][0]
        zf.extract(name, D2 / f"x_{y}{m:02d}")
    p = D2 / f"x_{y}{m:02d}" / name
    with xr.open_dataset(p) as c:
        a = np.log10(c["chlor_a"].values.squeeze().astype("float32"))            # 4320 x 8640, north -> south, from -180
    a = np.roll(a, 6, axis=1)                                                     # block j = longitude -180 + 0.5 j
    a = np.vstack([np.full((6, a.shape[1]), np.nan, "float32"), a, np.full((6, a.shape[1]), np.nan, "float32")])
    with np.errstate(invalid="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        cell = np.nanmean(a.reshape(361, 12, 720, 12), axis=(1, 3))               # block i = latitude 90 - 0.5 i
    np.save(out, cell[np.rint((90 - trop.latitude.values) * 2).astype(int), np.rint((trop.longitude.values + 180) * 2).astype(int) % 720])
    p.unlink(); p.parent.rmdir(); z.unlink()
    print(y, m, "done", flush=True)


with ThreadPoolExecutor(4) as ex:
    list(ex.map(one_month, [(y, m) for y in range(1998, 2024) for m in range(1, 13)]))

rows = []
for y in range(1998, 2024):
    mm = np.array([np.load(D2 / f"chl_{y}{m:02d}.npy") for m in range(1, 13)])     # months x points
    with np.errstate(invalid="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        rows.append(pd.DataFrame({"Country": trop.Country.values, "year": y, "log_chl": np.nanmean(mm, 0), "months": np.isfinite(mm).sum(0)}))
chl = pd.concat(rows)
chl = chl[chl.months >= 6].groupby(["Country", "year"], as_index=False)["log_chl"].mean().round(4)
chl.to_csv(RAW_DIR / "chlorophyll_country_year_global.csv", index=False)
print(chl.describe())
