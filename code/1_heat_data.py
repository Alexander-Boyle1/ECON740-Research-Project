# Sample of coastal points, marine heatwaves, El Nino and Indian Ocean Dipole indices, rain and cyclones

#%% Setup
import json
import os

import numpy as np
import pandas as pd
import requests
import xarray as xr
from scipy.spatial import cKDTree

from functions import NC_DIR, RAW_DIR, SST_DIR, download, fao_countries, heatwaves, km, oisst_cells, xyz

YEARS = range(1982, 2024)


#%% Ocean points on a 0.5-degree grid inside each exclusive economic zone, with distance to the coast
import geopandas as gpd
from shapely.affinity import translate
from shapely.ops import unary_union

os.environ["OGR_GEOJSON_MAX_OBJ_SIZE"] = "0"
co = fao_countries()
iso2name = dict(zip(co.ISO3_Code, co.Country))
WFS = ("https://geo.vliz.be/geoserver/MarineRegions/wfs?service=WFS&version=1.0.0&request=GetFeature"
       "&outputFormat=application/json&typeName=MarineRegions:")
eez = gpd.read_file(download(WFS + "eez&propertyName=mrgid,pol_type,territory1,iso_ter1,the_geom", NC_DIR / "eez_all.json"))
eez = eez[eez.iso_ter1.isin(iso2name)].copy()
eez["Country"] = eez.iso_ter1.map(iso2name)
lsmask = xr.open_dataset(download("https://downloads.psl.noaa.gov/Datasets/noaa.oisst.v2.highres/lsmask.oisst.nc",
                                  NC_DIR / "lsmask.oisst.nc"))["lsmask"].squeeze(drop=True)
rows = []
for (country, terr), grp in eez.groupby(["Country", "territory1"]):
    geom = unary_union(grp.geometry.values)
    minx, miny, maxx, maxy = geom.bounds
    if maxx - minx > 180:
        parts = getattr(geom, "geoms", [geom])
        geom = unary_union([translate(p, xoff=360) if p.bounds[2] < 0 else p for p in parts])
        minx, miny, maxx, maxy = geom.bounds
    lats = np.arange(np.ceil(miny * 2) / 2, maxy + 1e-9, 0.5)
    lons = np.arange(np.ceil(minx * 2) / 2, maxx + 1e-9, 0.5)
    if len(lats) * len(lons) == 0:
        continue
    grid = gpd.GeoSeries(gpd.points_from_xy(np.tile(lons, len(lats)), np.repeat(lats, len(lons))))
    for p in grid[grid.within(geom)]:
        l360 = p.x % 360
        cells = lsmask.sel(lat=[p.y - 0.125, p.y + 0.125], lon=[(l360 - 0.125) % 360, (l360 + 0.125) % 360], method="nearest")
        if float(cells.max()) == 1:
            rows.append((country, terr, p.y, ((p.x + 180) % 360) - 180))
pts = pd.DataFrame(rows, columns=["Country", "territory", "latitude", "longitude"]).drop_duplicates(["latitude", "longitude"])

coasts = json.load(open(download(WFS + "world_countries_coasts", NC_DIR / "coasts.json")))
verts = []
for f in coasts["features"]:
    g = f["geometry"]
    for line in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
        verts.extend(line)
verts = np.array(verts)[:, :2]
dist, _ = cKDTree(xyz(verts[:, 1], verts[:, 0])).query(xyz(pts.latitude.values, pts.longitude.values))
pts["coast_km"] = km(dist)
pts.to_csv(RAW_DIR / "all_eez_points.csv", index=False)


#%% Sample: points within 200 km of the coast, in countries whose median point is within 30 degrees of the equator
pts = pd.read_csv(RAW_DIR / "all_eez_points.csv")
near = pts[pts.coast_km <= 200]
med = near.groupby("Country").latitude.apply(lambda s: np.median(np.abs(s)))
trop = near[near.Country.isin(med[med <= 30].index)].reset_index(drop=True)
trop.to_csv(RAW_DIR / "coords_tropical_nearcoast.csv", index=False)


def ocean_region(lat, lon):
    if -77 > lon > -120 and (lat < 8.5 or lon < -86) and not (lon > -98 and lat > 18):
        return "EPacific"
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


trop["region"] = [ocean_region(a, b) for a, b in zip(trop.latitude, trop.longitude)]
trop.groupby("Country").region.agg(lambda s: s.value_counts().index[0]).reset_index() \
    .to_csv(RAW_DIR / "country_region_global.csv", index=False)

lon = np.radians(trop.longitude)
c = trop.assign(cx=np.cos(lon), sx=np.sin(lon)).groupby("Country").agg(lat=("latitude", "mean"), cx=("cx", "mean"), sx=("sx", "mean"))
c["lon"] = np.degrees(np.arctan2(c.sx, c.cx))
c[["lat", "lon"]].round(3).reset_index().to_csv(RAW_DIR / "country_centroids_global.csv", index=False)
print(len(trop), "points,", trop.Country.nunique(), "countries")


#%% Marine heatwaves at each point (daily satellite sea temperature)
trop = pd.read_csv(RAW_DIR / "coords_tropical_nearcoast.csv")
sst, dates = oisst_cells(trop.latitude.values, trop.longitude.values, YEARS, SST_DIR, "")
flags, anom = heatwaves(sst, dates)
starts = flags & ~np.vstack([np.zeros((1, flags.shape[1]), bool), flags[:-1]])
rows = []
for y in YEARS:
    r = dates.year == y
    a = np.where(flags[r], anom[r], 0.0)
    rows.append(pd.DataFrame({"pt": np.arange(len(trop)), "year": y, "mhw_days": flags[r].sum(0),
                              "mhw_events": starts[r].sum(0), "mhw_cum_int": a.sum(0), "mhw_max_int": a.max(0)}))
pt_year = pd.concat(rows)
pt_year[["pt", "year", "mhw_days"]].to_csv(RAW_DIR / "mhw_point_year_global.csv", index=False)
pt_year.assign(Country=trop.Country.values[pt_year.pt]).groupby(["Country", "year"], as_index=False)[
    ["mhw_days", "mhw_events", "mhw_cum_int", "mhw_max_int"]].mean().round(3).to_csv(RAW_DIR / "mhw_country_year_global.csv", index=False)
np.save(NC_DIR / "mhw_daily_flags.npy", np.packbits(flags, axis=0))
np.save(NC_DIR / "mhw_daily_dates.npy", dates.values.astype("datetime64[D]"))
del flags, anom, starts


#%% Heatwaves measured against each point's own warming trend
sst = sst.astype("float32")
t = ((dates - dates[0]).days.values / 3652.5).astype("float32")
ok = ~np.isnan(sst)
v0 = np.where(ok, sst, 0)
mean_t = (ok * t[:, None]).sum(0) / ok.sum(0)
mean_v = v0.sum(0) / ok.sum(0)
slope = ((ok * (t[:, None] - mean_t)) * (v0 - mean_v)).sum(0) / (ok * (t[:, None] - mean_t) ** 2).sum(0)
del v0
sst -= np.outer(t - t.mean(), slope).astype("float32")
flags, _ = heatwaves(sst, dates, base=None)
dt = pd.DataFrame(np.array([flags[dates.year == y].sum(0) for y in YEARS]), index=list(YEARS), columns=trop.Country.values)
dt.T.groupby(level=0).mean().stack().round(3).rename("mhw_days_dt").rename_axis(["Country", "year"]).reset_index() \
    .to_csv(RAW_DIR / "mhw_country_year_global_detrended.csv", index=False)
del sst, flags


#%% El Nino (Nino 3.4) and Indian Ocean Dipole indices
def psl_table(url, missing):
    txt = requests.get(url, timeout=120).text.splitlines()
    rows = [[int(p[0])] + [float(x) for x in p[1:]] for p in (l.split() for l in txt[1:]) if len(p) == 13 and p[0].isdigit()]
    d = pd.DataFrame(rows, columns=["year"] + list(range(1, 13))).replace(missing, np.nan)
    return d.mask(d < -90)


n = psl_table("https://psl.noaa.gov/data/correlation/nina34.anom.data", -99.99)
n["nino_cal"] = n[list(range(1, 13))].mean(axis=1)
n["nino_djf"] = (n[12].shift(1) + n[1] + n[2]) / 3
n[["year", "nino_cal", "nino_djf"]].to_csv(RAW_DIR / "nino34_annual.csv", index=False)
d = psl_table("https://psl.noaa.gov/gcos_wgsp/Timeseries/Data/dmi.had.long.data", -9999.0)
d["dmi_cal"] = d[list(range(1, 13))].mean(axis=1)
d["dmi_son"] = d[[9, 10, 11]].mean(axis=1)
d[["year", "dmi_cal", "dmi_son"]].to_csv(RAW_DIR / "dmi_annual.csv", index=False)


#%% Coastal rainfall (GPCP)
f = download("https://downloads.psl.noaa.gov/Datasets/gpcp/precip.mon.mean.nc", NC_DIR / "gpcp_precip.mon.mean.nc")
with xr.open_dataset(f, drop_variables=["time_bnds"]) as ds:
    p = ds["precip"].sel(lat=xr.DataArray(trop.latitude.values, dims="pt"),
                         lon=xr.DataArray(trop.longitude.values % 360, dims="pt"), method="nearest").load()
r = p.to_dataframe(name="precip").reset_index()
r["year"] = pd.to_datetime(r.time).dt.year
r = r[r.year.between(1980, 2023)].assign(Country=lambda x: trop.Country.values[x.pt])
r = r.groupby(["Country", "year"], as_index=False).precip.mean()
r["rain_z"] = r.groupby("Country").precip.transform(lambda x: (x - x.mean()) / x.std())
r.round(4).to_csv(RAW_DIR / "rain_country_year_global.csv", index=False)


#%% Cyclone hits: days a storm of 64 knots or more passes within 150 km of a point, averaged over the country's points
f = download("https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/"
             "v04r01/access/csv/ibtracs.ALL.list.v04r01.csv", NC_DIR / "ibtracs_ALL.csv")
tc = pd.read_csv(f, usecols=["ISO_TIME", "LAT", "LON", "USA_WIND"], skiprows=[1], low_memory=False)
tc["wind"] = pd.to_numeric(tc.USA_WIND, errors="coerce")
tc["date"] = pd.to_datetime(tc.ISO_TIME).dt.normalize()
tc = tc[(tc.wind >= 64) & tc.date.dt.year.between(1980, 2023)].dropna(subset=["LAT", "LON"])
lat2, lon2 = np.radians(tc.LAT.astype(float).values), np.radians(tc.LON.astype(float).values)
rows = []
for c, lat, lon in trop[["Country", "latitude", "longitude"]].itertuples(index=False):
    la, lo = np.radians(lat), np.radians(lon)
    a = np.sin((lat2 - la) / 2) ** 2 + np.cos(la) * np.cos(lat2) * np.sin((lon2 - lo) / 2) ** 2
    hit = tc[12742 * np.arcsin(np.sqrt(a)) <= 150]
    rows += [(c, y, n) for y, n in hit.groupby(hit.date.dt.year).date.nunique().items()]
h = pd.DataFrame(rows, columns=["Country", "year", "hit64"]).groupby(["Country", "year"]).hit64.sum()
h = h.div(trop.groupby("Country").size(), level="Country")
full = pd.MultiIndex.from_product([sorted(trop.Country.unique()), range(1980, 2024)], names=["Country", "year"])
h.reindex(full, fill_value=0).round(4).rename("hit64").reset_index().to_csv(RAW_DIR / "hits_global.csv", index=False)
