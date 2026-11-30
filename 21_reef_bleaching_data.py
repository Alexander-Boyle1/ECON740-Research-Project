# =============================================================================
# REEF BLEACHING SURVEYS (run after 17_global_data.py)
# =============================================================================
# Global Coral Bleaching Database (NOAA NCEI accession 0228498; van Woesik & Kratochwil
# 2022, Scientific Data 9:20): dated, geolocated surveys of % coral bleached.
#   CELL 1  point-year marine heatwaves for the global near-coast grid   Raw Data/mhw_point_year_global.csv
#   CELL 2  surveys matched to the nearest grid point (<= 50 km),        Raw Data/bleaching_site_year.csv
#           averaged by site and year (1983-2023)
# % bleached = PERCENT_BLEACHED, or the midpoint of MIN/MAX when only a range is given.
# Site = survey coordinates rounded to 3 decimals.
# =============================================================================

#%% CELL 0: setup
from pathlib import Path
import numpy as np
import pandas as pd
import requests
from scipy.spatial import cKDTree

DATA_DIR = Path(r"G:\My Drive\ECON740 Research Project")   # change only this line on a new computer
RAW_DIR = DATA_DIR / "Raw Data"
NC_DIR = Path.home() / "Downloads"
SST_DIR = NC_DIR / "oisst_global"                          # written by 17_global_data.py cell 3


#%% CELL 1: point-year heatwaves (same definition and steps as 17 cell 4, kept at point level)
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
    for s_, e_ in zip(starts[1:], ends[1:]):
        if s_ - e0[-1] <= max_gap:
            e0[-1] = e_
        else:
            s0.append(s_); e0.append(e_)
    for s_, e_ in zip(s0, e0):
        out[s_:e_] = True
    return out


vals = np.concatenate([np.load(SST_DIR / f"sst_{y}.npy") for y in range(1982, 2024)]).astype("float64")
dates = pd.DatetimeIndex(np.concatenate([np.load(SST_DIR / f"dates_{y}.npy") for y in range(1982, 2024)]))
doy = leap_doy(dates)
base = (dates.year >= 1982) & (dates.year <= 2011)
thresh = np.full((366, vals.shape[1]), np.nan); clim = np.full_like(thresh, np.nan)
for dd in range(1, 367):
    dist = np.abs(doy - dd); dist = np.minimum(dist, 366 - dist)
    window = vals[base & (dist <= 5)]
    thresh[dd - 1] = np.nanpercentile(window, 90, axis=0)
    clim[dd - 1] = np.nanmean(window, axis=0)
thresh, clim = circular_smooth(thresh), circular_smooth(clim)
anom = vals - clim[doy - 1]
above = vals > thresh[doy - 1]
in_mhw = np.zeros_like(above)
for j in range(vals.shape[1]):
    in_mhw[:, j] = mhw_mask(above[:, j])
rows = []
for y in np.unique(dates.year):
    r = dates.year == y
    a = np.where(in_mhw[r], anom[r], 0.0)
    rows.append(pd.DataFrame({"pt": np.arange(vals.shape[1]), "year": y, "mhw_days": in_mhw[r].sum(0),
                              "mhw_cum_int": a.sum(0), "mhw_max_int": a.max(0)}))
pd.concat(rows).to_csv(RAW_DIR / "mhw_point_year_global.csv", index=False)


#%% CELL 2: bleaching surveys -> site-year, matched to grid points
f = NC_DIR / "Global_Coral_Bleaching_Database.csv"
if not f.exists():
    f.write_bytes(requests.get("https://www.ncei.noaa.gov/data/oceans/archive/arc0196/0228498/1.1/data/0-data/"
                               "Global_Coral_Bleaching_Database.csv", timeout=600).content)
b = pd.read_csv(f, low_memory=False, encoding="latin-1")
for c in ["PERCENT_BLEACHED", "MIN_PERCENT_BLEACHED", "MAX_PERCENT_BLEACHED", "LATITUDE", "LONGITUDE", "YEAR"]:
    b[c] = pd.to_numeric(b[c], errors="coerce")
b["pct"] = b.PERCENT_BLEACHED.fillna((b.MIN_PERCENT_BLEACHED + b.MAX_PERCENT_BLEACHED) / 2)
b = b.dropna(subset=["pct", "LATITUDE", "LONGITUDE", "YEAR"])
b = b[b.YEAR.between(1983, 2023) & b.pct.between(0, 100)]
co = pd.read_csv(RAW_DIR / "coords_tropical_nearcoast.csv").reset_index(drop=True)
co["pt"] = np.arange(len(co))


def xyz(la, lo):
    la, lo = np.radians(la), np.radians(lo)
    return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]


d, i = cKDTree(xyz(co.latitude.values, co.longitude.values)).query(xyz(b.LATITUDE.values, b.LONGITUDE.values))
b["km"] = 2 * 6371 * np.arcsin(np.minimum(d / 2, 1))
b["pt"] = i
b = b[b.km <= 50]
b["site"] = b.LATITUDE.round(3).astype(str) + "_" + b.LONGITUDE.round(3).astype(str)
s = (b.groupby(["site", "pt", "YEAR"], as_index=False).agg(pct=("pct", "mean"), n=("pct", "size"), src=("SOURCE", "first"))
       .rename(columns={"YEAR": "year"}).merge(co[["pt", "Country"]], on="pt"))
s.to_csv(RAW_DIR / "bleaching_site_year.csv", index=False)
print(len(s), "site-years,", s.site.nunique(), "sites,", s.Country.nunique(), "countries")
