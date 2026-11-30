# =============================================================================
# GLOBAL TROPICAL PANEL (run after 05_extensions_data.py and 10_trade_data.py)
# =============================================================================
# Extends the analysis from the 53 Caribbean / small-island economies to every
# tropical coastal country (130 countries and territories).
#
#   CELL  WHAT IT DOES                                               WRITES
#   1     EEZ grid points for all countries (Marine Regions), with   Raw Data/all_eez_points.csv
#         distance to the coast (Marine Regions coastlines)
#   2     Tropical near-coast sample + ocean region per country      Raw Data/coords_tropical_nearcoast.csv,
#                                                                    Raw Data/country_region_global.csv
#   3     NOAA OISST daily SST at those points (whole-year global    Downloads/oisst_global/sst_<year>.npy
#         files, ~480 MB each, deleted after extraction)
#   4     Marine heatwaves, same definition as notebook cell 9       Raw Data/mhw_country_year_global.csv
#   5     Cyclone hits, catch files, trade and fish supply panels    Raw Data/hits_global.csv, Final Data/
#         for the "global" group (same code as 05 and 10)            fish_<outcome>_global*.csv, ..._global.csv
#
# Sample rules
# * EEZ grid: 0.5-degree points inside each EEZ (200 NM zones plus joint / overlapping-claim
#   areas assigned to the first-named territory), land points dropped (as in 05 cell 2).
# * Near coast: within 200 km of a coastline (Marine Regions world_countries_coasts, which
#   includes small islands; the 0.25-degree OISST land mask misses atolls).
# * Tropical: the median |latitude| of a country's near-coast points is <= 30 degrees.
# * Country = ISO territory code matched to FAO country names.
# Memory: cell 3 holds one year of global SST (~1.5 GB) per worker; run at most 2-3 in parallel.
# =============================================================================

#pip install xarray netCDF4 pandas numpy geopandas shapely scipy requests

#%% CELL 0: setup
import os, subprocess, sys, time
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import xarray as xr

DATA_DIR = Path(r"G:\My Drive\ECON740 Research Project")   # change only this line on a new computer
RAW_DIR = DATA_DIR / "Raw Data"
FINAL_DIR = DATA_DIR / "Final Data"
NC_DIR = Path.home() / "Downloads"
os.environ["OGR_GEOJSON_MAX_OBJ_SIZE"] = "0"      # the global EEZ file has very large features

fao_dir = NC_DIR / "FAO_FI_Trade_2026.1.0"          # country codes, unpacked by 10_trade_data.py
co = pd.read_csv(fao_dir / "CL_FI_COUNTRY_GROUPS.csv", usecols=["ISO3_Code", "Name_En"])
co["Country"] = co.Name_En.replace({"Réunion": "Reunion", "Wallis and Futuna Islands": "Wallis and Futuna"})
ISO2NAME = dict(zip(co.ISO3_Code, co.Country))


def download(url, path, timeout=3600):
    path = Path(path)
    if not path.exists():
        print("downloading", url, flush=True)
        with requests.get(url, stream=True, timeout=timeout) as r:
            r.raise_for_status()
            with open(path, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
    return path


def xyz(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]


#%% CELL 1: EEZ grid points for every country, with distance to coast
import geopandas as gpd
from scipy.spatial import cKDTree
from shapely.affinity import translate
from shapely.ops import unary_union

WFS = ("https://geo.vliz.be/geoserver/MarineRegions/wfs?service=WFS&version=1.0.0&request=GetFeature"
       "&outputFormat=application/json&typeName=MarineRegions:")
eez = gpd.read_file(download(WFS + "eez&propertyName=mrgid,pol_type,territory1,iso_ter1,the_geom", NC_DIR / "eez_all.json"))
eez = eez[eez.iso_ter1.isin(ISO2NAME)].copy()
eez["Country"] = eez.iso_ter1.map(ISO2NAME)
lsmask = xr.open_dataset(download("https://downloads.psl.noaa.gov/Datasets/noaa.oisst.v2.highres/lsmask.oisst.nc",
                                  NC_DIR / "lsmask.oisst.nc"))["lsmask"].squeeze(drop=True)
rows = []
for (country, terr), grp in eez.groupby(["Country", "territory1"]):
    geom = unary_union(grp.geometry.values)
    minx, miny, maxx, maxy = geom.bounds
    if maxx - minx > 180:                                   # crosses the date line
        parts = getattr(geom, "geoms", [geom])
        geom = unary_union([translate(p, xoff=360) if p.bounds[2] < 0 else p for p in parts])
        minx, miny, maxx, maxy = geom.bounds
    lats = np.arange(np.ceil(miny * 2) / 2, maxy + 1e-9, 0.5)
    lons = np.arange(np.ceil(minx * 2) / 2, maxx + 1e-9, 0.5)
    if len(lats) * len(lons) == 0:
        continue
    pts = gpd.GeoSeries(gpd.points_from_xy(np.tile(lons, len(lats)), np.repeat(lats, len(lons))))
    for p in pts[pts.within(geom)]:
        l360 = p.x % 360
        cells = lsmask.sel(lat=[p.y - 0.125, p.y + 0.125], lon=[(l360 - 0.125) % 360, (l360 + 0.125) % 360], method="nearest")
        if float(cells.max()) < 1:
            continue
        rows.append((country, terr, p.y, ((p.x + 180) % 360) - 180))
pts = pd.DataFrame(rows, columns=["Country", "territory", "latitude", "longitude"]).drop_duplicates(["latitude", "longitude"])

coasts = requests.get(WFS + "world_countries_coasts", timeout=3600).json() if not (NC_DIR / "coasts.json").exists() \
    else __import__("json").load(open(NC_DIR / "coasts.json"))
verts = []
for f in coasts["features"]:
    g = f["geometry"]
    for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
        verts.extend(ln)
verts = np.array(verts)[:, :2]
dist, _ = cKDTree(xyz(verts[:, 1], verts[:, 0])).query(xyz(pts.latitude.values, pts.longitude.values))
pts["coast_km"] = 2 * 6371 * np.arcsin(np.minimum(dist / 2, 1))
pts.to_csv(RAW_DIR / "all_eez_points.csv", index=False)


#%% CELL 2: tropical near-coast sample and ocean region
pts = pd.read_csv(RAW_DIR / "all_eez_points.csv")
near = pts[pts.coast_km <= 200]
med = near.groupby("Country").latitude.apply(lambda s: np.median(np.abs(s)))
trop = near[near.Country.isin(med[med <= 30].index)].reset_index(drop=True)
trop.to_csv(RAW_DIR / "coords_tropical_nearcoast.csv", index=False)


def basin(lat, lon):
    if -77 > lon > -120 and (lat < 8.5 or lon < -86) and not (lon > -98 and lat > 18):
        return "EPacific"                                   # Pacific coast of the Americas
    if -100 <= lon <= -60:
        return "Caribbean/WAtl"
    if -60 < lon <= -20:
        return "WAtlantic"
    if -20 < lon <= 20:
        return "EAtlantic"
    if 20 < lon <= 78:
        return "WIndian"
    if 78 < lon <= 100:
        return "EIndian"
    if lon > 100 or lon < -140:
        return "WPacific"
    return "EPacific"


trop["basin"] = [basin(a, b) for a, b in zip(trop.latitude, trop.longitude)]
region = trop.groupby("Country").basin.agg(lambda s: s.value_counts().index[0]).rename("region").reset_index()
region.to_csv(RAW_DIR / "country_region_global.csv", index=False)
print(len(trop), "points,", trop.Country.nunique(), "countries")


#%% CELL 3: NOAA OISST daily SST at the tropical near-coast points
# Same values as notebook cell 8b: average of the four 0.25-degree cells around each point.
OUT = NC_DIR / "oisst_global"
OUT.mkdir(exist_ok=True)
URL = "https://downloads.psl.noaa.gov/Datasets/noaa.oisst.v2.highres/sst.day.mean.{y}.nc"
trop = pd.read_csv(RAW_DIR / "coords_tropical_nearcoast.csv")
for y in range(1982, 2024):
    if (OUT / f"sst_{y}.npy").exists():
        continue
    f = OUT / f"global_{y}.nc"
    for attempt in range(6):
        try:
            f.unlink(missing_ok=True)
            download(URL.format(y=y), f)
            break
        except Exception as e:
            print(y, "download failed, retrying:", e, flush=True)
            time.sleep(30 * (attempt + 1))
    with xr.open_dataset(f) as ds:
        lats, lons = ds.lat.values, ds.lon.values
        dates = pd.to_datetime(ds.time.values).normalize()
        arr = ds["sst"].values.astype("float32")
    lat, lon = trop.latitude.values, trop.longitude.values % 360
    acc = np.zeros((len(dates), len(trop))); cnt = np.zeros_like(acc)
    for dla in (-0.125, 0.125):
        for dlo in (-0.125, 0.125):
            i = np.abs(lats[None, :] - (lat + dla)[:, None]).argmin(1)
            j = np.abs(lons[None, :] - ((lon + dlo) % 360)[:, None]).argmin(1)
            v = arr[:, i, j]; ok = ~np.isnan(v)
            acc += np.where(ok, v, 0); cnt += ok
    with np.errstate(invalid="ignore"):
        np.save(OUT / f"sst_{y}.npy", (acc / cnt).astype("float32"))
    np.save(OUT / f"dates_{y}.npy", dates.values.astype("datetime64[D]"))
    f.unlink()
    print(y, "done", flush=True)


#%% CELL 4: marine heatwaves (same definition and steps as notebook cell 9, vectorised)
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


trop = pd.read_csv(RAW_DIR / "coords_tropical_nearcoast.csv").reset_index(drop=True)
vals = np.concatenate([np.load(OUT / f"sst_{y}.npy") for y in range(1982, 2024)]).astype("float64")
dates = pd.DatetimeIndex(np.concatenate([np.load(OUT / f"dates_{y}.npy") for y in range(1982, 2024)]))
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
starts = in_mhw & ~np.vstack([np.zeros((1, in_mhw.shape[1]), bool), in_mhw[:-1]])
rows = []
for y in np.unique(dates.year):
    r = dates.year == y
    a = np.where(in_mhw[r], anom[r], 0.0)
    rows.append(pd.DataFrame({"pt": np.arange(vals.shape[1]), "year": y, "mhw_days": in_mhw[r].sum(0),
                              "mhw_events": starts[r].sum(0), "mhw_cum_int": a.sum(0), "mhw_max_int": a.max(0)}))
pt_year = pd.concat(rows).merge(trop.reset_index(names="pt")[["pt", "Country"]], on="pt")
mhw = pt_year.groupby(["Country", "year"], as_index=False)[["mhw_days", "mhw_events", "mhw_cum_int", "mhw_max_int"]].mean().round(3)
mhw.to_csv(RAW_DIR / "mhw_country_year_global.csv", index=False)


#%% CELL 5: cyclone hits, catch files, trade and fish supply for the "global" group
# Re-uses the code of 05_extensions_data.py (cells 1 and 3) and 10_trade_data.py with the
# country group set to the tropical sample. Run those scripts' cells with:
#   05 cell 1: groups = {"global": GLOBAL}
#   05 cell 3: cyclone_hits(coords_tropical_nearcoast) -> Raw Data/hits_global.csv
#   10 cells 1-2: groups = {"global": GLOBAL}
# (cells 3 and 4 of 10 already cover all countries)
GLOBAL = pd.read_csv(RAW_DIR / "coords_tropical_nearcoast.csv").Country.unique().tolist()
here = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
for script, cells in [("05_extensions_data.py", ["CELL 0", "CELL 1", "CELL 3"]), ("10_trade_data.py", None)]:
    src = open(here / script, encoding="utf-8").read()
    if cells:
        parts = src.split("#%% ")
        src = "\n".join("#%% " + p for p in parts if p.startswith(tuple(cells)))
        src = src.replace('groups = {"carib": carib, "sids_tier1": TIER1, "sids_tier2": TIER2}', 'groups = {"global": GLOBAL}')
        src = src[:src.index("carib_coords =")] + (
            'cyclone_hits(pd.read_csv(RAW_DIR / "coords_tropical_nearcoast.csv")[["Country", "latitude", "longitude"]])'
            '.to_csv(RAW_DIR / "hits_global.csv", index=False)\n')
    else:
        import re
        src = re.sub(r"groups = \{\n.*?\n\}\n", "groups = {'global': GLOBAL}\n", src, flags=re.S)
        src = src.replace('trade_panel.csv', 'trade_panel_global.csv').replace('fish_supply_panel.csv', 'fish_supply_panel_global.csv')
    exec(compile(src, script, "exec"), {"GLOBAL": GLOBAL, "__name__": "__global__"})
