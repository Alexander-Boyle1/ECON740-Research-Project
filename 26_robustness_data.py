# =============================================================================
# DATA FOR THE ROBUSTNESS CHECKS (run after 17_global_data.py)
# =============================================================================
#   CELL 1  heatwaves against a detrended baseline (removes slow warming)   Raw Data/mhw_country_year_global_detrended.csv
#   CELL 2  coastal rainfall, NOAA GPCP v2.3 monthly (2.5 degrees)          Raw Data/rain_country_year_global.csv
#   CELL 3  country centre points for spatial (Conley) standard errors      Raw Data/country_centroids_global.csv
# =============================================================================

#%% CELL 0: setup
import importlib.util
from pathlib import Path
import numpy as np
import pandas as pd
import requests
import xarray as xr

DATA_DIR = Path(r"G:\My Drive\ECON740 Research Project")   # change only this line on a new computer
RAW_DIR = DATA_DIR / "Raw Data"
NC_DIR = Path.home() / "Downloads"
OUT = NC_DIR / "oisst_global"                                # daily SST saved by 17_global_data.py cell 3
trop = pd.read_csv(RAW_DIR / "coords_tropical_nearcoast.csv").reset_index(drop=True)


#%% CELL 1: detrended marine heatwaves
# Same Hobday definition as 17 cell 4, but first each point's linear warming trend over
# 1982-2023 is removed and the climatology/threshold uses the whole period. A heatwave then
# means "hot for that point at that time", not "hot relative to the cooler 1980s".
def leap_doy(dates):
    doy = dates.dayofyear.values.copy()
    doy[(~dates.is_leap_year) & (dates.month > 2)] += 1
    return doy


def circular_smooth(arr, width=31):
    half = width // 2
    padded = np.concatenate([arr[-half:], arr, arr[:half]])
    return np.apply_along_axis(lambda c: np.convolve(c, np.ones(width) / width, mode="valid"), 0, padded)


def mhw_mask(above, min_days=5, max_gap=2):
    d = np.diff(np.concatenate([[0], above.astype(np.int8), [0]]))
    starts, ends = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    keep = (ends - starts) >= min_days
    starts, ends = starts[keep], ends[keep]
    out = np.zeros(len(above), bool)
    if len(starts) == 0:
        return out
    s0, e0 = [starts[0]], [ends[0]]
    for s, e in zip(starts[1:], ends[1:]):
        if s - e0[-1] <= max_gap:
            e0[-1] = e
        else:
            s0.append(s); e0.append(e)
    for s, e in zip(s0, e0):
        out[s:e] = True
    return out


vals = np.concatenate([np.load(OUT / f"sst_{y}.npy") for y in range(1982, 2024)]).astype("float32")
dates = pd.DatetimeIndex(np.concatenate([np.load(OUT / f"dates_{y}.npy") for y in range(1982, 2024)]))
t = ((dates - dates[0]).days.values / 3652.5).astype("float32")      # decades since 1982
tc = t - t.mean()
ok = ~np.isnan(vals)
v0 = np.where(ok, vals, 0)
n = ok.sum(0)
mean_t = (ok * t[:, None]).sum(0) / n
mean_v = v0.sum(0) / n
slope = ((ok * (t[:, None] - mean_t)) * (v0 - mean_v)).sum(0) / ((ok * (t[:, None] - mean_t) ** 2).sum(0))
del v0
vals -= np.outer(tc, slope).astype("float32")                       # remove each point's trend
pd.DataFrame({"Country": trop.Country, "trend_c_per_decade": slope}).groupby("Country").mean().round(4) \
  .to_csv(RAW_DIR / "sst_trend_country_global.csv")
doy = leap_doy(dates)
thresh = np.full((366, vals.shape[1]), np.nan, "float32"); clim = np.full_like(thresh, np.nan)
for dd in range(1, 367):
    dist = np.abs(doy - dd); dist = np.minimum(dist, 366 - dist)
    window = vals[dist <= 5]
    thresh[dd - 1] = np.nanpercentile(window, 90, axis=0)
    clim[dd - 1] = np.nanmean(window, axis=0)
thresh, clim = circular_smooth(thresh), circular_smooth(clim)
above = vals > thresh[doy - 1]
anom = vals - clim[doy - 1]
in_mhw = np.zeros_like(above)
for j in range(vals.shape[1]):
    in_mhw[:, j] = mhw_mask(above[:, j])
rows = []
for y in np.unique(dates.year):
    r = dates.year == y
    rows.append(pd.DataFrame({"pt": np.arange(vals.shape[1]), "year": y, "mhw_days_dt": in_mhw[r].sum(0),
                              "mhw_cum_int_dt": np.where(in_mhw[r], anom[r], 0.0).sum(0)}))
pt_year = pd.concat(rows).merge(trop.reset_index(names="pt")[["pt", "Country"]], on="pt")
pt_year.groupby(["Country", "year"], as_index=False)[["mhw_days_dt", "mhw_cum_int_dt"]].mean().round(3) \
       .to_csv(RAW_DIR / "mhw_country_year_global_detrended.csv", index=False)
del vals, above, anom, in_mhw


#%% CELL 2: coastal rainfall (GPCP), nearest 2.5-degree cell to each near-coast point
f = NC_DIR / "gpcp_precip.mon.mean.nc"
if not f.exists():
    f.write_bytes(requests.get("https://downloads.psl.noaa.gov/Datasets/gpcp/precip.mon.mean.nc", timeout=600).content)
with xr.open_dataset(f, drop_variables=["time_bnds"]) as ds:          # time_bnds has non-standard units
    p = ds["precip"].sel(lat=xr.DataArray(trop.latitude.values, dims="pt"),
                         lon=xr.DataArray(trop.longitude.values % 360, dims="pt"), method="nearest").load()
r = p.to_dataframe(name="precip").reset_index()
r["year"] = pd.to_datetime(r.time).dt.year
r = r[r.year.between(1980, 2023)].merge(trop.reset_index(names="pt")[["pt", "Country"]], on="pt")
r = r.groupby(["Country", "year"], as_index=False).precip.mean()                 # mm per day, annual mean
r["rain_z"] = r.groupby("Country").precip.transform(lambda x: (x - x.mean()) / x.std())
r.round(4).to_csv(RAW_DIR / "rain_country_year_global.csv", index=False)


#%% CELL 3: country centre points (longitude averaged on the circle, for Pacific countries on the dateline)
lon = np.radians(trop.longitude)
c = trop.assign(cx=np.cos(lon), sx=np.sin(lon)).groupby("Country").agg(lat=("latitude", "mean"), cx=("cx", "mean"), sx=("sx", "mean"))
c["lon"] = np.degrees(np.arctan2(c.sx, c.cx))
c[["lat", "lon"]].round(3).reset_index().to_csv(RAW_DIR / "country_centroids_global.csv", index=False)


#%% CELL 4: distance between countries = shortest distance between their near-coast EEZ points (km)
# Centre points are misleading for big or spread-out countries (Indonesia, Brazil, Kiribati), so
# we use the closest pair of sea points. Used to drop neighbours and to build neighbours' heat.
from scipy.spatial import cKDTree
la, lo = np.radians(trop.latitude.values), np.radians(trop.longitude.values)
xyz = np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]      # points on the unit sphere
names = sorted(trop.Country.unique())
trees = {c: cKDTree(xyz[trop.Country.values == c]) for c in names}
rows = []
for i, a in enumerate(names):
    pa = xyz[trop.Country.values == a]
    for b in names[i + 1:]:
        chord = trees[b].query(pa, k=1)[0].min()
        d = 2 * 6371.0 * np.arcsin(min(chord / 2, 1.0))                          # straight-line to great-circle km
        rows += [(a, b, d), (b, a, d)]
pd.DataFrame(rows, columns=["Country", "other", "km"]).round(1).to_csv(RAW_DIR / "country_distance_global.csv", index=False)


#%% CELL 5: World Bank population (for the long-difference controls; GDP and tourism are in wb_panel.csv from 08)
j = requests.get("https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL",
                 params={"format": "json", "per_page": 20000, "date": "1980:2023"}, timeout=300).json()
pop = pd.DataFrame([(r["countryiso3code"], int(r["date"]), r["value"]) for r in j[1]], columns=["iso3", "year", "pop"]).dropna()
pop.to_csv(RAW_DIR / "wb_population.csv", index=False)
